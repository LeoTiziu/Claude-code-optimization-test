"""Passo 02-C, parte 2 — reparo funcional com feedback F0–F3 (protocolo 02C-local-1.0.0, ver PROTOCOL_02C.md).

Comandos:
  materials   deriva data/corpus_02C_generation.json (sem testes ocultos) e data/corpus_02C_evaluation.json de data/corpus_02C.json
  freeze      roda os testes e grava protocol/FROZEN_02C.json (hashes do código e dos dados de geração e avaliação)
  smoke       NÃO É DADO CIENTÍFICO: adaptador do tokenizer real, 48 prompts renderizados, 1 geração fora do corpus repetida (determinismo)
  generate    executor (GPU preferencial; fallback para CPU em processo novo e pasta separada). Lê SÓ o material de geração
  evaluate    avaliador (CPU, sem torch), em processo separado; lê o material de avaliação
  gate        gate do piloto (--pilot) ou final, congelado no protocolo §9
A geração nunca abre corpus_02C.json nem o material de avaliação: o plano é derivado do material de geração (igual a run.plan('02C'),
verificado em teste). Nenhum código candidato é executado (evaluators: AST restrita)."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time, traceback, random
from pathlib import Path

PROTOCOL_VERSION='02C-local-1.0.0';EVALUATOR_VERSION='02C-eval-1.0.0'
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'data';PROT=ROOT/'protocol'
GEN_FILE=DATA/'corpus_02C_generation.json';EVAL_FILE=DATA/'corpus_02C_evaluation.json';SRC_FILE=DATA/'corpus_02C.json'
STRATEGIES=['F0','F1','F2','F3'];REPS=3;CAP=128;TEMP=.3;TOP_P=1.;TOP_K=0;ORDER_SEED=20261220
FROZEN_FILES=['step02c.py','run.py','engine.py','evaluators.py','analysis_core.py','PROTOCOL_02C.md','data/corpus_02C.json','data/corpus_02C_generation.json','data/corpus_02C_evaluation.json']
DIAG_SEP='\nPublic test diagnostic:\n'
OUTCOMES=['sucesso','falha_testes','ND_nao_suportado','invalida_estrutura','invalida_sintaxe','ND_truncamento']

def jload(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sha_text(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def utc():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def atomic(p,v):
    """Write-then-replace with retry on a transient PermissionError (OneDrive/antivirus); never loses or alters a record."""
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp');data=json.dumps(v,ensure_ascii=False,allow_nan=False,indent=1)
    for i in range(10):
        try:tmp.write_text(data,encoding='utf-8');os.replace(tmp,p);return
        except PermissionError:
            if i==9:raise
            time.sleep(.2*2**min(i,4))
def seed_of(case_id,rep):return int(hashlib.sha256(('20261220'+case_id+str(rep)).encode()).hexdigest()[:8],16)

# ------------------------------------------------------------------ materials (physical separation)
def split_materials(cases):
    gen=[dict(case_id=c['case_id'],family=c['family'],requirement=c['requirement'],initial=c['initial'],
              public=dict(details=[dict(input=d['input'],expected=d['expected'],**({'actual':d['actual']} if 'actual' in d else {'error':d['error']}),passed=d['passed']) for d in c['public']['details']])) for c in cases]
    ev=[dict(case_id=c['case_id'],family=c['family'],public_tests=[dict(input=d['input'],expected=d['expected']) for d in c['public']['details']],
             confirmation_tests=[dict(input=d['input'],expected=d['expected']) for d in c['confirmation']['details']],
             initial_public_passed=[bool(d['passed']) for d in c['public']['details']],initial_confirmation_passed=[bool(d['passed']) for d in c['confirmation']['details']]) for c in cases]
    return gen,ev
def cmd_materials(a):
    gen,ev=split_materials(jload(SRC_FILE))
    for p,v in ((GEN_FILE,gen),(EVAL_FILE,ev)):
        if p.exists():
            if jload(p)!=v:raise SystemExit(f'{p.name} existe e difere do derivado: não sobrescrever (novo protocolo)')
            print('igual',p.name,sha(p))
        else:p.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf-8');print('gravado',p.name,sha(p))
    return 0
def generation_material():
    g=jload(GEN_FILE)
    for c in g:
        if set(c)!={'case_id','family','requirement','initial','public'} or set(c['public'])!={'details'}:raise ValueError('material de geração com campos inesperados')
    return {c['case_id']:c for c in g}

# ------------------------------------------------------------------ independent oracle and static corpus checks (trusted code only)
def oracle(family,xs):
    """Reference written from the requirement text, exact arithmetic (Fraction); shares no code with evaluators or the corpus builder."""
    from fractions import Fraction
    xs=list(xs)
    if family=='TRIM':
        if len(xs)<3:raise ValueError('TRIM exige >= 3 valores')
        s=sorted(xs);return float(Fraction(sum(s[1:-1]),len(xs)-2))
    if family=='SECOND':
        if len(xs)<2:raise ValueError('SECOND exige >= 2 valores')
        return sorted(xs)[-2]
    if family=='DESC':return sorted(xs,reverse=True)
    if family=='MIDRANGE':
        if not xs:raise ValueError('MIDRANGE exige lista não vazia')
        return float(Fraction(min(xs)+max(xs),2))
    raise KeyError(family)
def same_value(a,b):return type(a)==type(b) and a==b if isinstance(b,list) else (type(a) in (int,float) and type(b) in (int,float) and abs(a-b)<=1e-12)
def corpus_checks():
    """Static checks of data/corpus_02C.json: oracle = stored expected; initial code (interpreted by the restricted AST evaluator) reproduces
    the recorded actual/passed and fails at least one public test; public and hidden inputs disjoint; 4 + 6 tests; 4 families x 3."""
    import pandas as pd
    from evaluators import code_eval
    rows=[];cases=jload(SRC_FILE)
    for c in cases:
        pub,conf=c['public']['details'],c['confirmation']['details']
        orc=all(same_value(oracle(c['family'],d['input']),d['expected']) for d in pub+conf)
        disj=not ({json.dumps(d['input']) for d in pub}&{json.dumps(d['input']) for d in conf})
        rep=[]
        for part,det in (('public',pub),('confirmation',conf)):
            e=code_eval(c['initial'],[dict(input=d['input'],expected=d['expected']) for d in det],True)
            rep.append(e['supported'] and all(x['passed']==d['passed'] and same_value(x.get('actual'),d.get('actual')) for x,d in zip(e['details'],det)))
        fails=sum(not d['passed'] for d in pub)
        rows.append(dict(case_id=c['case_id'],family=c['family'],n_public=len(pub),n_hidden=len(conf),oracle_ok=orc,disjoint=disj,initial_reproduced=all(rep),
                         initial_public_passed=sum(d['passed'] for d in pub),initial_hidden_passed=sum(d['passed'] for d in conf),initial_fails_public=fails>0,
                         ok=orc and disj and all(rep) and fails>0 and len(pub)==4 and len(conf)==6))
    d=pd.DataFrame(rows);fam=d.family.value_counts().to_dict()
    return d,bool(d.ok.all() and len(d)==12 and fam=={'TRIM':3,'SECOND':3,'DESC':3,'MIDRANGE':3})

# ------------------------------------------------------------------ plan and prompts (from the generation material only)
def plan(gen):
    """Same rows and order as run.plan('02C') (tested), built without reading the evaluation material."""
    cases=list(gen.values());out=[]
    for rep in range(REPS):
        for c in cases:
            for s in STRATEGIES:out.append(dict(run_id=f"{c['case_id']}_{s}_R{rep}",task_id=c['case_id'],family=c['family'],strategy=s,phase='repair',rep=rep,seed=seed_of(c['case_id'],rep),cap=CAP,pilot=rep==0,temperature=TEMP))
    rng=random.Random(ORDER_SEED);a=[r for r in out if r['pilot']];b=[r for r in out if not r['pilot']];rng.shuffle(a);rng.shuffle(b);return a+b
def prompt(case,strategy):
    import run
    return run.repair_prompt(case,strategy),run.feedback(case,strategy)

# ------------------------------------------------------------------ frozen protocol
def frozen_hashes():return {p:sha(ROOT/p) for p in FROZEN_FILES}
def check_frozen():
    f=PROT/'FROZEN_02C.json'
    if not f.exists():raise RuntimeError('Protocolo 02-C não congelado: rodar `step02c.py freeze`')
    fz=jload(f);cur=frozen_hashes();diff=sorted(k for k in set(cur)|set(fz['source_hashes']) if cur.get(k)!=fz['source_hashes'].get(k))
    if diff:raise RuntimeError(f'Código/dados diferem do congelado: {diff}; novo protocolo e novo run-id')
    if fz['pytest']['exit_code']!=0:raise RuntimeError('Congelamento com testes falhando')
    return fz
def snapshot_repro(folder):
    """Archive the exact bytes of the frozen files in the campaign (D44 lesson). An existing copy must be byte-identical."""
    for p in FROZEN_FILES+['protocol/FROZEN_02C.json']:
        q=folder/'repro'/p
        if q.exists():
            if sha(q)!=sha(ROOT/p):raise RuntimeError(f'repro/{p} difere do arquivo atual')
        else:q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/p,q)
def cmd_freeze(a):
    tests=['tests_local.py','tests/test_step02c.py']
    r=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider',*tests],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (PROT/'pytest_02C.log').write_text(r.stdout+r.stderr,encoding='utf-8');summ=(r.stdout.strip().splitlines() or ['ND'])[-1]
    if r.returncode!=0:print(r.stdout[-4000:]);raise SystemExit('Testes falharam: protocolo NÃO congelado')
    f=PROT/'FROZEN_02C.json'
    if f.exists():raise SystemExit('FROZEN_02C.json já existe: não sobrescrever (nova versão de protocolo)')
    docs={n:sha(ROOT/n) for n in ['decisions/02B.md','decisions/02BH_procedencia.md','MORSM_AI_PROMPT_PASSO_02C_LOCAL.md','prompts/PASSO_02_02B_02C.md','MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md',
                                  'MORSM_AI_PARECER_02BM_ENCERRAMENTO_E_TRANSICAO_02C.md','MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md','CLAUDE.md','tests/test_step02c.py','step02c_retro.py'] if (ROOT/n).exists()}
    fz=dict(protocol_version=PROTOCOL_VERSION,evaluator_version=EVALUATOR_VERSION,stage='02C',frozen_utc=utc(),source_hashes=frozen_hashes(),docs=docs,
            pytest=dict(exit_code=r.returncode,summary=summ,log='protocol/pytest_02C.log',suites=tests),plan_size=len(plan(generation_material())),pilot_size=sum(x['pilot'] for x in plan(generation_material())),
            environment_sha256=sha(PROT/'ENVIRONMENT.json') if (PROT/'ENVIRONMENT.json').exists() else None)
    atomic(f,fz);print('Congelado',f,summ);return 0

# ------------------------------------------------------------------ smoke (not scientific evidence)
def cmd_smoke(a):
    from engine import Backend,normalize_ids,encode
    out=ROOT/'smoke'/f"02C_{a.device}_{time.strftime('%Y%m%dT%H%M%SZ',time.gmtime())}";out.mkdir(parents=True);rec=dict(kind='SMOKE 02-C — NOT SCIENTIFIC EVIDENCE',utc=utc(),device=a.device)
    try:
        import torch
        b=Backend(a.device,local_only=True);rec['profile']={k:v for k,v in b.profile.items() if k!='unmapped'};tok=b.tok;msgs=[{'role':'user','content':'x'}]
        ids=tok.apply_chat_template(msgs,tokenize=True,add_generation_prompt=True,return_dict=False);rd=tok.apply_chat_template(msgs,tokenize=True,add_generation_prompt=True,return_dict=True)
        ad=dict(list=normalize_ids(list(ids))==list(ids),mapping=normalize_ids(rd)==list(ids),tensor_1xn=normalize_ids(torch.tensor([ids]))==list(ids),raw_return_type=type(ids).__name__,dict_return_type=type(rd).__name__)
        rej={}
        for name,v in dict(empty=[],bool_ids=[True,False],batch2=[[1,2],[3,4]],negative=[-1,2],floats=[1.0,2.0],tensor_2xn=torch.tensor([[1,2],[3,4]])).items():
            try:normalize_ids(v);rej[name]=False
            except TypeError:rej[name]=True
        rec['adapter']=dict(accepts=ad,rejects=rej,ok=all(v for k,v in ad.items() if not k.endswith('type')) and all(rej.values()))
        gen=generation_material();rows=[]
        for c in gen.values():
            for s in STRATEGIES:
                p,_=prompt(c,s);x=encode(tok,p);rows.append(dict(case=c['case_id'],strategy=s,tokens=len(x),max_id=max(x),valid=max(x)<b.vocab and not set(x)&set(b.unmapped)))
        rec['prompts']=dict(n=len(rows),all_valid=all(r['valid'] for r in rows),tokens_min=min(r['tokens'] for r in rows),tokens_max=max(r['tokens'] for r in rows))
        q='Write a Python function def f(x): that returns x plus one. Return only code.'
        g1=b.generate(q,seed=7,cap=CAP,T=TEMP,p=TOP_P,k=TOP_K);g2=b.generate(q,seed=7,cap=CAP,T=TEMP,p=TOP_P,k=TOP_K)
        rec['generate']={k:v for k,v in g1.items() if k not in ('positions','input_ids')};rec['determinism_same_seed']=g1['output_ids']==g2['output_ids']
        if a.device=='cuda':rec['vram_peak_bytes']=torch.cuda.max_memory_allocated()
        rec['status']='ok' if rec['adapter']['ok'] and rec['prompts']['all_valid'] and b.profile['identity']['ok'] else 'failed'
    except Exception:rec['status']='failed';rec['traceback']=traceback.format_exc()
    atomic(out/'smoke.json',rec);print(out/'smoke.json');print(json.dumps({k:rec.get(k) for k in ('status','adapter','prompts','determinism_same_seed','vram_peak_bytes')},ensure_ascii=False,default=str))
    if rec.get('traceback'):print(rec['traceback'][-1500:])
    return 0 if rec['status']=='ok' else 1

# ------------------------------------------------------------------ generation
class FallbackToCPU(Exception):pass
def campaign_folder(a,device):return Path(a.workdir).resolve()/a.run_id/f'02C_{device}'
def verify_checkpoint(v,r,gen):
    if any(v.get(k)!=val for k,val in r.items()):raise ValueError(f'Checkpoint com metadados diferentes do plano: {r["run_id"]}')
    if v['total_tokens']!=len(v['input_ids'])+len(v['output_ids']) or v['prompt_tokens']!=len(v['input_ids']) or v['output_tokens']!=len(v['output_ids']):raise ValueError(f'Checkpoint com tokens inconsistentes: {r["run_id"]}')
    p,_=prompt(gen[r['task_id']],r['strategy'])
    if v['prompt_sha256']!=sha_text(p) or v['protocol_version']!=PROTOCOL_VERSION:raise ValueError(f'Checkpoint com prompt/protocolo diferente: {r["run_id"]}')
def generate_campaign(a,device):
    import run
    from engine import Backend,BackendUnavailable
    folder=campaign_folder(a,device);folder.mkdir(parents=True,exist_ok=True);(folder/'attempts').mkdir(exist_ok=True)
    fz=check_frozen();gen=generation_material();planned=plan(gen);run.freeze(folder/'plan.json',planned);snapshot_repro(folder)
    if (folder/'traceback.txt').exists():os.replace(folder/'traceback.txt',folder/'attempts'/f'traceback_previous_session_{time.time_ns()}.txt')
    err=None;fallback=False;n_new=0
    with run.Lock(folder,a.recover_lock):
        try:
            b=Backend(device,local_only=True);run.freeze(folder/'profile.json',dict(b.profile,protocol_version=PROTOCOL_VERSION,frozen_sha256=sha(PROT/'FROZEN_02C.json')))
            f0_tokens={cid:len(b.prefix(prompt(c,'F0')[0])) for cid,c in gen.items()}
            for r in planned:
                p=folder/'raw'/(r['run_id']+'.json')
                if p.exists():verify_checkpoint(jload(p),r,gen);continue
                if a.pilot and not r['pilot']:continue
                text,fb=prompt(gen[r['task_id']],r['strategy']);intent=folder/'attempts'/f"{r['run_id']}_{time.time_ns()}.json";atomic(intent,dict(status='started',run=r,device=device,utc=utc()))
                try:
                    u0=utc();v=dict(r,**b.generate(text,r['seed'],r['cap'],r['temperature'],TOP_P,TOP_K))
                    rendered=b.tok.apply_chat_template([{'role':'user','content':text}],tokenize=False,add_generation_prompt=True)
                    v.update(protocol_version=PROTOCOL_VERSION,device=device,dtype=b.profile['dtype'],utc_start=u0,utc_end=utc(),prompt_text=text,prompt_sha256=sha_text(text),rendered_prompt=rendered,rendered_sha256=sha_text(rendered),
                             feedback_text=fb,feedback_sha256=sha_text(fb),feedback_tokens_standalone=len(b.tok.encode(fb,add_special_tokens=False)) if fb else 0,
                             f0_prompt_tokens=f0_tokens[r['task_id']],marginal_input_tokens=v['prompt_tokens']-f0_tokens[r['task_id']],top_p_used=TOP_P,top_k_used=TOP_K,intent_file=intent.name)
                    atomic(p,v);atomic(intent,dict(status='completed',run=r,device=device,utc=utc()));n_new+=1
                    print(f"02C {device} {r['run_id']} T={v['total_tokens']} eos={v['eos']} {v['seconds']:.2f}s",flush=True)
                except BaseException:atomic(intent,dict(status='failed',run=r,device=device,utc=utc(),traceback=traceback.format_exc()));raise
        except (Exception,KeyboardInterrupt) as e:
            err=traceback.format_exc();(folder/'traceback.txt').write_text(err,encoding='utf-8');print(err,file=sys.stderr)
            fallback=device=='cuda' and (isinstance(e,BackendUnavailable) or (isinstance(e,RuntimeError) and Backend.is_device_failure(e)))
    atomic(folder/'attempts'/f'session_{time.time_ns()}.json',dict(utc=utc(),device=device,pilot=a.pilot,new_records=n_new,error=bool(err),fallback=fallback))
    return folder,err,fallback
def cmd_generate(a):
    device='cuda' if a.device=='auto' else a.device
    folder,err,fallback=generate_campaign(a,device)
    if fallback and a.device=='auto':
        # Fresh process: no retained GPU frames. Separate profile folder; records are never pooled with the GPU campaign.
        print('GPU indisponível ou falha genuína de recurso: reiniciando a etapa INTEIRA em CPU FP32 (perfil 02C_cpu); a campanha GPU parcial fica preservada.',flush=True)
        cmd=[sys.executable,str(Path(__file__).resolve()),'generate','--device','cpu','--run-id',a.run_id,'--workdir',a.workdir]+(['--pilot'] if a.pilot else [])
        return subprocess.call(cmd)
    return 1 if err else 0

# ------------------------------------------------------------------ evaluation (separate process; no torch)
def evaluate_attempt(ev,raw):
    """02C-eval-1.0.0. ev = evaluation material of the case (public + hidden tests, initial passes); raw = generation record."""
    from evaluators import evaluate,code_eval
    t0=time.perf_counter();eos=bool(raw['eos'])
    pub=evaluate({'family':ev['family'],'target':''},raw['response'],eos,ev['public_tests'],True)
    conf=code_eval(pub['normalized_response'],ev['confirmation_tests'],True)
    if not eos:out='ND_truncamento'
    elif not pub['syntax_ok']:out='invalida_sintaxe'
    elif not pub['structure_ok']:out='invalida_estrutura'
    elif not pub['supported']:out='ND_nao_suportado'
    elif pub['semantic_ok'] is True and conf['semantic_ok'] is True:out='sucesso'
    else:out='falha_testes'
    det=eos and pub['syntax_ok'] and pub['structure_ok'] and bool(pub['supported'])
    def regression(initial,details):
        if not det:return dict(count=None,any=None,rate=None,base=sum(initial),reason='saída não determinada')
        c=sum(b and not d['passed'] for b,d in zip(initial,details));base=sum(initial)
        return dict(count=c,any=c>0,rate=(c/base) if base else None,base=base,reason=None if base else 'nenhum teste aprovado inicialmente')
    rp=regression(ev['initial_public_passed'],pub['details']);rc=regression(ev['initial_confirmation_passed'],conf['details'])
    S=out=='sucesso'
    return dict(run_id=raw['run_id'],evaluator_version=EVALUATOR_VERSION,outcome=out,determined=det,success=S,success_strict=bool(S and not pub['removed_fence']),removed_fence=bool(pub['removed_fence']),
                eos=eos,truncated=not eos,syntax_ok=bool(pub['syntax_ok']),structure_ok=bool(pub['structure_ok']),supported=bool(pub['supported']),diagnostic=pub.get('diagnostic',''),
                public_passed=pub['tests_passed'],public_total=len(ev['public_tests']),public_all=pub['semantic_ok'] is True,public_details=pub['details'],
                confirmation_passed=conf['tests_passed'] if det else None,confirmation_total=len(ev['confirmation_tests']),confirmation_all=(conf['semantic_ok'] is True) if det else None,confirmation_details=conf['details'] if det else [],
                technical_errors=sum('error' in d for d in pub['details']+(conf['details'] if det else [])),
                reg_public_count=rp['count'],reg_public_any=rp['any'],reg_public_rate=rp['rate'],reg_public_base=rp['base'],reg_public_nd_reason=rp['reason'],
                reg_conf_count=rc['count'],reg_conf_any=rc['any'],reg_conf_rate=rc['rate'],reg_conf_base=rc['base'],reg_conf_nd_reason=rc['reason'],
                normalized_response=pub['normalized_response'],eval_seconds=time.perf_counter()-t0)
def cmd_evaluate(a):
    import run
    folder=Path(a.folder);fz=check_frozen();evm={c['case_id']:c for c in jload(EVAL_FILE)};full={c['case_id']:c for c in jload(SRC_FILE)};n=0;div=[]
    for p in sorted((folder/'raw').glob('*.json')):
        raw=jload(p);e=evaluate_attempt(evm[raw['task_id']],raw)
        x=run.eval_repair(full[raw['task_id']],raw)   # cross-check with the original plan's evaluator
        if bool(x['normalized_success'])!=e['success'] or bool(x['success'])!=e['success_strict']:div.append(raw['run_id'])
        e['cross_check_run_eval_repair']=raw['run_id'] not in div
        q=folder/'eval'/p.name
        if q.exists() and jload(q)!={**e,'eval_seconds':jload(q)['eval_seconds']}:raise RuntimeError(f'avaliação existente difere: {q.name} (nova versão do avaliador)')
        if not q.exists():atomic(q,e)
        n+=1
    atomic(folder/'analysis'/'eval_summary.json',dict(utc=utc(),evaluator_version=EVALUATOR_VERSION,n=n,cross_check_divergences=div,torch_loaded='torch' in sys.modules))
    print(f'avaliados {n}; divergências com run.eval_repair: {div}; torch carregado: {"torch" in sys.modules}');return 0 if not div else 1

# ------------------------------------------------------------------ operational gate (protocol §9)
def gate_checks(folder,pilot):
    import numpy as np, pandas as pd
    from analysis_core import truncation_expected
    from transformers import AutoTokenizer
    from engine import MODEL,REVISION,TEMPLATE_SHA,normalize_ids
    gen=generation_material();planned=jload(folder/'plan.json');prof=jload(folder/'profile.json');fz=jload(PROT/'FROZEN_02C.json');evm={c['case_id']:c for c in jload(EVAL_FILE)}
    want=[r for r in planned if r['pilot']] if pilot else planned;wid={r['run_id'] for r in want}
    raws={p.stem:jload(p) for p in (folder/'raw').glob('*.json')};evs={p.stem:jload(p) for p in (folder/'eval').glob('*.json')} if (folder/'eval').exists() else {}
    R=[raws[i] for i in sorted(wid) if i in raws];C=[];add=lambda cid,cond,ok,det='':C.append(dict(id=cid,condicao=cond,estado='OK' if ok else 'FALHA',detalhe=str(det)))
    idt=prof.get('identity',{});add('P01','Identidade tokenizer/modelo, template e revisão',idt.get('ok') and prof['template_sha']==TEMPLATE_SHA and prof['revision']==REVISION and prof['model']==MODEL,json.dumps(dict(vocab=prof['vocab'],eos=prof['eos'],unmapped=len(prof['unmapped']))))
    rep_ok=all(sha(folder/'repro'/p)==fz['source_hashes'][p]==sha(ROOT/p) for p in FROZEN_FILES)
    add('P02','Hashes congelados = repro/ = arquivos atuais',rep_ok and sha(folder/'repro'/'protocol'/'FROZEN_02C.json')==sha(PROT/'FROZEN_02C.json'),f'{len(FROZEN_FILES)} arquivos')
    comp=pd.Series([(r['task_id'],r['strategy'],r['rep']) for r in R]).value_counts()
    n_exp=48 if pilot else 144
    add('P03',f'{n_exp}/{n_exp} registros válidos, únicos, do subconjunto, composição completa',len(R)==n_exp and len(set(raws)-{r['run_id'] for r in planned})==0 and (comp==1).all() and len(comp)==n_exp,f'{len(R)} registros; extras fora do plano: {sorted(set(raws)-{r["run_id"] for r in planned})}')
    meta=[r['run_id'] for r in want if r['run_id'] in raws and any(raws[r['run_id']].get(k)!=v for k,v in r.items())];add('P04','Metadados = plano',not meta,meta[:5])
    acc=[v['run_id'] for v in R if v['total_tokens']!=v['prompt_tokens']+v['output_tokens'] or v['prompt_tokens']!=len(v['input_ids']) or v['output_tokens']!=len(v['output_ids'])];add('P05','T = T_in + T_out; contagens = |ids|',not acc,acc[:5])
    eos=set(prof['eos']);bad=[]
    for v in R:
        y=v['output_ids'];pos=[i for i,t in enumerate(y) if t in eos]
        if pos not in ([],[len(y)-1]) or bool(v['eos'])!=(y[-1] in eos) or v['stop_reason']!=('eos' if v['eos'] else 'length_cap'):bad.append(v['run_id'])
    try:te=truncation_expected([v['eos'] for v in R],[v['output_tokens'] for v in R],[v['cap'] for v in R]);tr_ok=bool(np.array_equal(te,np.array([bool(v['truncated']) for v in R])));n_cap_eos=sum(v['eos'] and v['output_tokens']==v['cap'] for v in R)
    except ValueError as e:tr_ok=False;n_cap_eos=str(e)
    add('P06','EOS só no fim; truncamento = analysis_core.truncation_expected; stop_reason coerente',not bad and tr_ok,f'{sum(bool(v["truncated"]) for v in R)} truncadas; EOS exatamente no teto: {n_cap_eos}; incoerentes: {bad[:5]}')
    um=set(prof['unmapped']);ids_bad=[v['run_id'] for v in R if set(v['output_ids'])&um or set(v['input_ids'])&um or max(v['input_ids']+v['output_ids'])>=prof['vocab'] or min(v['input_ids']+v['output_ids'])<0]
    add('P07','Sem IDs não mapeados ou fora da cabeça',not ids_bad,ids_bad[:5])
    fd=max(v['filter_delta'] for v in R) if R else None;pol=[v['run_id'] for v in R if v['filter_delta']>2e-4 and not v['tie_variants']]
    add('P08','Auditoria da política ≤ 2e−4 (ou núcleo equivalente por empate)',bool(R) and not pol,f'máx. filter_delta {fd}; execuções com empate {sum(v["tie_variants"]>0 for v in R)}')
    gc=[v['run_id'] for v in R if not (v['gen_config']['repetition_penalty'] in (1.0,None) and v['gen_config']['num_beams']==1 and v['gen_config']['use_model_defaults'] is False and v['gen_config']['temperature']==TEMP
                                         and v['gen_config']['top_p']==TOP_P and v['gen_config']['top_k']==TOP_K and v['gen_config']['max_new_tokens']==CAP and v['gen_config']['seed']==v['seed'])]
    add('P09','Sem defaults ocultos; T/top-p/top-k/teto/semente = plano',not gc,gc[:5])
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,local_files_only=True);pbad=[]
    for v in R:
        t,fb=prompt(gen[v['task_id']],v['strategy']);msgs=[{'role':'user','content':t}]
        ok=v['prompt_text']==t and v['prompt_sha256']==sha_text(t) and v['feedback_text']==fb and v['rendered_sha256']==sha_text(v['rendered_prompt'])
        ok=ok and v['rendered_prompt']==tok.apply_chat_template(msgs,tokenize=False,add_generation_prompt=True) and v['input_ids']==normalize_ids(tok(v['rendered_prompt'],add_special_tokens=False))==normalize_ids(tok.apply_chat_template(msgs,tokenize=True,add_generation_prompt=True,return_dict=False))
        if not ok:pbad.append(v['run_id'])
    add('P10','Prompt = repair_prompt(material de geração); SHA-256; input_ids = tokenização reconferida',not pbad,pbad[:5])
    f0={cid:prompt(c,'F0')[0] for cid,c in gen.items()};sbad=[]
    for v in R:
        if v['strategy']=='F0':ok=v['prompt_text']==f0[v['task_id']]
        else:ok=v['prompt_text']==f0[v['task_id']]+DIAG_SEP+v['feedback_text']
        if not ok:sbad.append(v['run_id'])
    same=pd.DataFrame([dict(k=(v['task_id'],v['strategy']),h=v['prompt_sha256']) for v in R]).groupby('k').h.nunique().max() if R else 0
    add('P11','F1–F3 = F0 + separador + diagnóstico; prompt igual entre sementes',not sbad and same==1,f'divergentes {sbad[:5]}; máx. prompts distintos por caso×estratégia {same}')
    mb=[v['run_id'] for v in R if v['marginal_input_tokens']!=v['prompt_tokens']-v['f0_prompt_tokens'] or (v['strategy']=='F0')!=(v['marginal_input_tokens']==0) or (v['strategy']=='F0')!=(v['feedback_tokens_standalone']==0) or v['marginal_input_tokens']<0]
    add('P12','Tokens marginais e do feedback isolado coerentes',not mb,mb[:5])
    leak=[]
    for v in R:
        pub={json.dumps(d['input']) for d in gen[v['task_id']]['public']['details']};hid=evm[v['task_id']]['confirmation_tests']
        cited=set()
        if v['strategy'] in ('F1','F3'):
            j=json.loads(v['feedback_text']);cited={json.dumps(d['input']) for d in (j['tests'] if 'tests' in j else [j['first_failure']])}
        elif v['strategy']=='F2':cited={json.dumps(json.loads(m)) for m in re.findall(r'input=(\[[^\]]*\]);',v['feedback_text'])}
        ser=[s for h in hid for s in (json.dumps(h['input']),json.dumps(h['input'],separators=(',',':')))]
        if not cited<=pub or any(s in v['feedback_text'] for s in ser) or (v['strategy']!='F0' and not cited):leak.append(v['run_id'])
    add('P13','Nenhum teste oculto no diagnóstico (entradas citadas ⊆ públicas)',not leak,leak[:5])
    E=[evs.get(v['run_id']) for v in R];ebad=[v['run_id'] for v,e in zip(R,E) if e is None or e['evaluator_version']!=EVALUATOR_VERSION or not e.get('cross_check_run_eval_repair') or e['outcome'] not in OUTCOMES]
    add('P14',f'Avaliador {EVALUATOR_VERSION} em todos; conferência cruzada com run.eval_repair',not ebad and len(E)==n_exp,f'sem avaliação ou divergentes: {ebad[:5]}')
    intents=[jload(p) for p in (folder/'attempts').glob('*.json') if not p.name.startswith(('session_','lock_','traceback'))]
    started={};failed=0
    for i in intents:
        rid=i['run']['run_id'];started.setdefault(rid,[]).append(i['status']);failed+=i['status']=='failed'
    orphan=[k for k,s in started.items() if 'completed' not in s and 'failed' not in s]
    nvalid=len(R);ninv=len(acc)+len(meta);npend=n_exp-nvalid
    add('P15','MAT-12: N_plan = válidos + falhos + pendentes + inválidos (falhos/pendentes/inválidos = 0)',nvalid==n_exp and npend==0 and ninv==0,json.dumps(dict(N_plan=n_exp,N_valid=nvalid,N_failed_attempts=failed,N_pending=npend,N_invalid=ninv)))
    add('P16','Sem intenção órfã',not orphan,orphan[:5])
    dev={(v['device'],v['dtype']) for v in R};add('P17','Um único perfil em todos os registros',len(dev)==1 and dev=={(prof['device'],prof['dtype'])},sorted(dev))
    if not pilot:
        pairs=pd.DataFrame([dict(k=(v['task_id'],v['rep']),s=v['strategy']) for v in R]).groupby('k').s.nunique()
        add('P18','Pareamento completo: cada caso × réplica com os 4 braços',len(pairs)==36 and (pairs==4).all(),f'{int((pairs==4).sum())}/36')
    return pd.DataFrame(C)
def cmd_gate(a):
    import pandas as pd
    folder=Path(a.folder);g=gate_checks(folder,a.pilot);name='gate_pilot' if a.pilot else 'gate_final'
    with open(folder/f'{name}.csv','w',encoding='utf-8',newline='') as f:g.to_csv(f,index=False,lineterminator='\n')
    ok=bool((g.estado=='OK').all());txt=g.to_string()+'\n'+('GATE PILOTO OK' if a.pilot else 'GATE FINAL OK') if ok else g.to_string()+'\nGATE REPROVADO'
    (folder/f'{name}.txt').write_text(txt+'\n',encoding='utf-8');print(txt);return 0 if ok else 1

def cmd_export(a):
    """run.export_campaign: raw/, attempts/, eval/, plan, profile and repro/ are never replaced by different bytes (error); only derived
    deliverables (reports, analysis/, figures/, records.csv) may be regenerated. Every copy is verified by SHA-256."""
    import run
    dest=run.export_campaign(Path(a.folder).resolve());print('exportado para',dest);return 0

def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest='cmd',required=True)
    sp.add_parser('materials');sp.add_parser('freeze')
    q=sp.add_parser('smoke');q.add_argument('--device',choices=['cuda','cpu'],required=True)
    q=sp.add_parser('generate');q.add_argument('--device',choices=['auto','cuda','cpu'],default='auto');q.add_argument('--run-id',default='local_v1_r2');q.add_argument('--workdir',required=True);q.add_argument('--pilot',action='store_true');q.add_argument('--recover-lock',action='store_true')
    q=sp.add_parser('evaluate');q.add_argument('--folder',required=True)
    q=sp.add_parser('gate');q.add_argument('--folder',required=True);q.add_argument('--pilot',action='store_true')
    q=sp.add_parser('export');q.add_argument('--folder',required=True)
    a=ap.parse_args(argv)
    if getattr(a,'run_id',None) and not re.fullmatch('[A-Za-z0-9_-]+',a.run_id):ap.error('run-id inseguro')
    return dict(materials=cmd_materials,freeze=cmd_freeze,smoke=cmd_smoke,generate=cmd_generate,evaluate=cmd_evaluate,gate=cmd_gate,export=cmd_export)[a.cmd](a)
if __name__=='__main__':sys.exit(main())
