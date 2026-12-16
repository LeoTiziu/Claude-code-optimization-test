import argparse, hashlib, itertools, json, os, platform, sys, traceback, time, gc, shutil
from pathlib import Path
import numpy as np,pandas as pd
from engine import Backend,BackendUnavailable,entropy,softmax,policy,MODEL,REVISION
from evaluators import evaluate,code_eval
from analysis_core import empirical,synthetic,summarise_synthetic,policies,factorial,multivariate
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'data'
STAGES=['01','01B','02','02B','02C']
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def read(n):return load(DATA/(n+'.json'))
def atomic(p,v):
    """Write-then-replace. Retries a transient PermissionError (a OneDrive/antivirus lock on a file in a synced folder; observed in
    campaign local_v1/02_cuda, protocol 02-local-1.0.0): infrastructure noise, never a reason to lose or alter a record."""
    p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');data=json.dumps(v,ensure_ascii=False,allow_nan=False,indent=2)
    for i in range(10):
        try:tmp.write_text(data,encoding='utf-8');os.replace(tmp,p);return
        except PermissionError:
            if i==9:raise
            time.sleep(.2*2**min(i,4))
def freeze(p,v):
    if p.exists():
        if load(p)!=v:raise ValueError(f'Frozen data changed: {p}; use new campaign ID')
    else:atomic(p,v)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def seed(s):return int(hashlib.sha256(s.encode()).hexdigest()[:8],16)
def plan(stage):
    if stage=='02':return read('plan_02')
    if stage=='02B':
        import random
        allr=read('plan_02B')+read('plan_02B_x');pil=[r for r in allr if r['pilot']];rest=[r for r in allr if not r['pilot']]
        random.Random(20261230).shuffle(rest);return pil+rest   # pilots first (preserved order block + additive blocks), then a fixed random order: blocks never run in sequence
    if stage in ('01','01B'):
        tasks=read('corpus_'+stage);tasks=[t for t in tasks if stage!='01' or t['family'] in ['F01','F02','F04','F05','F07','F10']]
        return [dict(run_id=t['id'],task_id=t['id'],family=t['family'],style=t['style'],language=t['language'],representation=t.get('representation'),source=t.get('source','original'),phase='probe' if stage=='01' else 'generation',seed=seed('local'+stage+t['id']),rep=0,cap=48,pilot=True,temperature=None) for t in tasks]
    cases=read('corpus_02C');out=[]
    for rep in range(3):
        for c in cases:
            for strategy in ['F0','F1','F2','F3']:
                out.append(dict(run_id=f"{c['case_id']}_{strategy}_R{rep}",task_id=c['case_id'],family=c['family'],strategy=strategy,phase='repair',rep=rep,seed=seed('20261220'+c['case_id']+str(rep)),cap=128,pilot=rep==0,temperature=.3))
    import random
    rng=random.Random(20261220);a=[r for r in out if r['pilot']];b=[r for r in out if not r['pilot']];rng.shuffle(a);rng.shuffle(b);return a+b

def feedback(c,s):
    d=c['public']['details'];n=sum(r['passed'] for r in d);f=next(r for r in d if not r['passed']);fields=dict(passed=n,total=len(d),first_failure=f)
    if s=='F0':return ''
    if s=='F1':return json.dumps(dict(passed=n,total=len(d),tests=d),separators=(',',':'),ensure_ascii=False)
    if s=='F2':return f"Passed {n} of {len(d)}. First failure: input={json.dumps(f['input'])}; expected={json.dumps(f['expected'])}; "+('actual='+json.dumps(f['actual']) if 'actual' in f else 'error='+f['error'])+'; passed=false.'
    return json.dumps(fields,separators=(',',':'),ensure_ascii=False)
def repair_prompt(c,s):
    base='Repair this Python function. '+c['requirement']+'\nCurrent code:\n'+c['initial']+'\nReturn only Python source: def solve(xs) with one return expression, no imports, no explanation. You may use sum, len, min, max, sorted, abs, indexing, slicing and arithmetic.'
    fb=feedback(c,s);return base+('\nPublic test diagnostic:\n'+fb if fb else '')
def eval_repair(c,d):
    a=evaluate({'family':c['family'],'target':''},d['response'],d['eos'],c['public']['details'],True);b=code_eval(a['normalized_response'],c['confirmation']['details'],True)
    reg=sum(x['passed'] and not y['passed'] for x,y in zip(c['confirmation']['details'],b['details'])) if d['eos'] and b['supported'] else None
    ok=bool(a['normalized_success'] and b['semantic_ok'] is True);return dict(a,public_pass=a['tests_passed'],confirmation_pass=b['tests_passed'],confirmation_details=b['details'],regression_count=reg,semantic_ok=(a['semantic_ok'] and b['semantic_ok']) if a['semantic_ok'] is not None and b['semantic_ok'] is not None else None,normalized_success=ok,success=ok and not a['removed_fence'])

def precompute(stage,b,folder,tasks,planned=None):
    if stage=='02':
        import step02;return step02.precompute(b,folder,tasks,planned)
    if stage=='02B':
        import step02b;return step02b.precompute(b,folder,tasks,planned)
    if stage=='01B':
        import step01b;return step01b.precompute(b,folder,tasks)
    if stage=='01':
        import step01
        table=step01.tokenization(b,list(tasks.values()));freeze(folder/'tokenization.json',table)
        pd.DataFrame(table).to_csv(folder/'tokenization.csv',index=False)
        rows,_=step01.controls();pd.DataFrame(rows).to_csv(folder/'controls.csv',index=False);return
    if stage in ('01','01B'):
        table=[]
        for t in tasks.values():
            ids=b.tok.encode(t['text'],add_special_tokens=False);prefix=b.prefix(t['text']);table.append(dict(id=t['id'],family=t['family'],language=t['language'],style=t['style'],raw_ids=ids,pieces=b.tok.convert_ids_to_tokens(ids),bytes=len(t['text'].encode()),characters=len(t['text']),chat_tokens=len(prefix),template_overhead=len(prefix)-len(ids),roundtrip_exact=b.tok.decode(ids,clean_up_tokenization_spaces=False)==t['text'],**empirical(ids)))
        atomic(folder/'tokenization.json',table);pd.DataFrame(table).to_csv(folder/'tokenization.csv',index=False)
        if stage=='01':
            rng=np.random.default_rng(20261215);rows=[]
            for k in [2,4,6]:
                base=list(np.arange(120)%k)
                for s,x in [('structured',base),('permuted',rng.permutation(base).tolist()),('repeated',[0]*120),('diverse',list(range(120)))]:rows.append(dict(K_design=k,structure=s,**empirical(x)))
            pd.DataFrame(rows).to_csv(folder/'controls.csv',index=False)
        else:
            sim=synthetic();sim.to_csv(folder/'simulation_raw.csv',index=False);summarise_synthetic(sim).to_csv(folder/'simulation_summary.csv',index=False)
            rng=np.random.default_rng(20261216);rows=[]
            for t in table:
                if t['id'] not in {q['id'] for q in tasks.values() if q['source']=='original'}:continue
                ids=t['raw_ids'];h=t['Hcond'];v=np.array([empirical(rng.permutation(ids).tolist())['Hcond'] for _ in range(1000)]);p=(1+sum(v<=h+1e-12))/1001;rows.append(dict(id=t['id'],Hcond=h,permutation_mean=v.mean(),p_lower=p,p_bonferroni=min(1,p*48)))
            pd.DataFrame(rows).to_csv(folder/'permutations.csv',index=False)

def table_md(d):
    def fmt(v):
        if v is None or isinstance(v,float) and not np.isfinite(v):return 'ND'
        return str(v).replace('|','\\|').replace('\n','<br>')
    if d.empty:return '_Sem dados._'
    return '\n'.join(['| '+' | '.join(map(str,d.columns))+' |','| '+' | '.join(['---']*len(d.columns))+' |']+['| '+' | '.join(fmt(v) for v in r)+' |' for r in d.itertuples(index=False,name=None)])
def report(stage,folder,records,planned,error):
    if stage=='01':
        import step01;return step01.report(folder,records,planned,error,ROOT)
    if stage=='01B':
        import step01b;return step01b.report(folder,records,planned,error,ROOT)
    if stage=='02':
        import step02_report;return step02_report.report(folder,records,planned,error,ROOT)
    if stage=='02B':
        import step02b_report;return step02b_report.report(folder,records,planned,error,ROOT)
    import matplotlib
    matplotlib.use('Agg');import matplotlib.pyplot as plt
    d=pd.DataFrame(records);d.to_csv(folder/'records.csv',index=False);expected=len(planned);complete=len(records)==expected and not error
    texts=[f'# MORSM-AI — Passo {stage} | execução local',f'Campanha: {folder.parent.name}; perfil: {folder.name}; concluídos: {len(records)}/{expected}; estado: {"COMPUTACIONAL_COMPLETO" if complete else "PARCIAL"}; revisão científica: PENDENTE.',f'Bloqueio/traceback: ```text\n{error or "Nenhum"}\n```','Dados históricos estão em historico/ e não entram nas estimativas desta campanha. Protocolos reconstruídos dos relatórios Markdown; verificar equivalência e registrar mudanças. Sem aprovação automática.']
    if (folder/'profile.json').exists():texts.append('## Perfil\n```json\n'+(folder/'profile.json').read_text()+'\n```')
    if len(d) and 'success' in d:
        if stage=='02C':a=d;keys=['strategy'];block='task_id'
        elif stage=='02B':a=d[d.phase=='main'];keys=['style','contract','temperature'];block='instance'
        elif stage=='02':a=d[d.phase=='main'];keys=['style','temperature','top_p'];block='task_id'
        else:a=d[d.eligible==True] if 'eligible' in d else d;keys=['language','style'];block='task_id'
        if stage=='01B' and 'eligible' in d:texts+=['## Elegibilidade',f'Contratos avaliáveis: {int(d.eligible.sum())}/{len(d)}. F01 ambígua e F11 confirmação fora do denominador de sucesso funcional.']
        if len(a):
            z=policies(a,keys,block) if complete else a.groupby(keys,dropna=False).agg(n=('run_id','size'),mean_tokens=('total_tokens','mean'),strict_success=('success','mean'),normalized_success=('normalized_success','mean')).reset_index();z.to_csv(folder/'summary.csv',index=False);texts+=['## Resumo de políticas\n'+table_md(z)]
            if stage in ('02','02B') and complete:
                f=factorial(a,keys,['family']+(['instance'] if stage=='02B' else []),['total_tokens','success','normalized_success']);f.to_csv(folder/'factorial.csv',index=False)
            if stage=='02B' and complete:
                corr,loadings,scores,cv=multivariate(a)
                for n,v in [('spearman',corr),('pca_loadings',loadings),('pca_scores',scores),('cv',cv)]:v.to_csv(folder/(n+'.csv'))
                texts+=['## Validação por família\n'+table_md(cv)]
            if stage=='02C':
                pairs=[]
                for s,ref in [('F1','F0'),('F2','F0'),('F3','F0'),('F3','F2'),('F1','F3')]:
                    u=a[a.strategy==s].set_index(['task_id','rep']);v=a[a.strategy==ref].set_index(['task_id','rep'])
                    for i in u.index.intersection(v.index):pairs.append(dict(task_id=i[0],rep=i[1],contrast=s+'-'+ref,delta_success=int(u.loc[i,'normalized_success'])-int(v.loc[i,'normalized_success']),delta_tokens=u.loc[i,'total_tokens']-v.loc[i,'total_tokens']))
                pp=pd.DataFrame(pairs);pp.to_csv(folder/'paired.csv',index=False)
                if complete:
                    boot=[];rng=np.random.default_rng(20261220)
                    for con,g in pp.groupby('contrast'):
                        x=g.groupby('task_id')[['delta_success','delta_tokens']].mean().to_numpy();v=x[rng.integers(len(x),size=(2000,len(x)))].mean(1)
                        for j,k in enumerate(['delta_success','delta_tokens']):boot.append(dict(contrast=con,metric=k,mean=x[:,j].mean(),lo=np.quantile(v[:,j],.025),hi=np.quantile(v[:,j],.975)))
                    q=pd.DataFrame(boot);q.to_csv(folder/'bootstrap.csv',index=False);texts+=['## Bootstrap descritivo por caso\n'+table_md(q)]
            g=a.groupby('family')[['success','normalized_success']].mean();g.plot.bar(figsize=(9,4));plt.ylim(0,1.05);plt.ylabel('Taxa observada');plt.tight_layout();plt.savefig(folder/'quality.png',dpi=160);plt.savefig(folder/'quality.svg');plt.close()
            a.boxplot(column='total_tokens',by=keys,rot=30,figsize=(10,5));plt.tight_layout();plt.savefig(folder/'tokens.png',dpi=160);plt.savefig(folder/'tokens.svg');plt.close()
        texts+=['## Registros individuais\n'+table_md(d.drop(columns=['positions','input_ids','output_ids','details','confirmation_details'],errors='ignore'))]
    elif len(d):texts+=['## Pontuações de referência (não qualidade funcional)\n'+table_md(d.drop(columns=['positions'],errors='ignore'))]
    for name in ['controls','simulation_summary','permutations','static_logits','factorial']:
        q=folder/(name+'.csv')
        if q.exists():
            z=pd.read_csv(q);texts+=['## '+name,table_md(z)]
    if (folder/'tokenization.csv').exists():
        z=pd.read_csv(folder/'tokenization.csv');z.groupby(['language','style'])[['N','chat_tokens','H0','Hcond','MI']].agg(['mean','std']).to_csv(folder/'tokenization_summary.csv');texts+=['## Tokenização por idioma e estilo',table_md(z.groupby(['language','style'])[['N','chat_tokens','H0','Hcond','MI']].mean().reset_index())]
        for metric in ['N','H0','Hcond']:
            z.boxplot(column=metric,by=['language','style'],figsize=(8,4));plt.tight_layout();plt.savefig(folder/('tokenization_'+metric+'.png'),dpi=160);plt.close()
    if (folder/'retrospective_source.json').exists():texts+=['## Origem da auditoria\n```json\n'+(folder/'retrospective_source.json').read_text()+'\n```']
    if (folder/'retrospective.csv').exists():texts+=['## Auditoria retrospectiva da campanha local 02-B\n'+table_md(pd.read_csv(folder/'retrospective_summary.csv'))]
    texts+=['## Limitações e revisão','Implementação local inicial: análises adicionais e validação de equivalência devem ser concluídas conforme CLAUDE.md. Não interpretar ND como erro semântico; truncamento não é sucesso; não inferir generalização de réplicas. Sem RSM quadrática nesta fase. Não misturar CPU/GPU.','## Inventário\n'+table_md(pd.DataFrame([dict(file=str(p.relative_to(folder)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(folder.rglob('*')) if p.is_file() and not p.name.startswith('MORSM_AI_PASSO_')]))]
    (folder/f'MORSM_AI_PASSO_{stage}_RELATORIO_FINAL.md').write_text('\n\n'.join(texts)+'\n',encoding='utf-8')
    print('Relatório:',folder/f'MORSM_AI_PASSO_{stage}_RELATORIO_FINAL.md')

def source_signature():
    return {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in sorted([*DATA.glob('*.json'),*ROOT.glob('*.py')])}
def check_frozen(stage):
    """A real campaign runs only on the frozen protocol: code/data hashes must equal protocol/FROZEN_<stage>.json."""
    f=ROOT/'protocol'/f'FROZEN_{stage}.json'
    if not f.exists():raise RuntimeError(f'Protocol not frozen: run freeze_protocol.py {stage} first')
    fz=load(f);cur=source_signature()
    diff=sorted(k for k in set(cur)|set(fz['source_hashes']) if cur.get(k)!=fz['source_hashes'].get(k))
    if diff:raise RuntimeError(f'Code/data differ from frozen protocol: {diff}; re-freeze under a new protocol version and campaign ID')
    if fz.get('pytest',{}).get('exit_code')!=0:raise RuntimeError('Frozen protocol has failing tests')
class Lock:
    """One executor per run/profile. A stale lock (dead PID) requires explicit --recover-lock, which is logged."""
    def __init__(self,folder,recover):self.p=folder/'.lock';self.recover=recover
    def __enter__(self):
        import psutil
        if self.p.exists():
            info=load(self.p)
            if psutil.pid_exists(info['pid']):raise RuntimeError(f'Campaign locked by live PID {info["pid"]}')
            if not self.recover:raise RuntimeError(f'Stale lock {info}; rerun with --recover-lock after checking no executor is alive')
            atomic(self.p.parent/'attempts'/f'lock_recovered_{time.time_ns()}.json',dict(stale=info,by_pid=os.getpid()))
            self.p.unlink()
        fd=os.open(self.p,os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.write(fd,json.dumps(dict(pid=os.getpid(),utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))).encode());os.close(fd);return self
    def __exit__(self,*a):self.p.unlink(missing_ok=True)

def execute(args,device):
    stage=args.stage;folder=(Path(args.workdir).resolve() if getattr(args,'workdir',None) else ROOT/'runs')/args.run_id/(stage+'_'+device);folder.mkdir(parents=True,exist_ok=True)
    if stage in ('01','01B','02','02B'):check_frozen(stage)
    (folder/'attempts').mkdir(exist_ok=True)
    with Lock(folder,getattr(args,'recover_lock',False)):return _execute(args,device,stage,folder)
def _execute(args,device,stage,folder):
    planned=plan(stage);freeze(folder/'plan.json',planned)
    if (folder/'traceback.txt').exists():os.replace(folder/'traceback.txt',folder/'attempts'/f'traceback_previous_session_{time.time_ns()}.txt')
    signature=source_signature();freeze(folder/'source_hashes.json',signature)
    if stage in ('01','01B','02','02B'):
        for n in (f'FROZEN_{stage}.json','ENVIRONMENT.json'):
            q=ROOT/'protocol'/n
            if q.exists() and not (folder/('protocol_'+n)).exists():atomic(folder/('protocol_'+n),load(q))  # snapshot at campaign start
    tasks={t.get('id',t.get('case_id')):t for t in read('corpus_'+stage)+(read('corpus_02B_x') if stage=='02B' else [])};records=[];err=None;backend=None;retry_cpu=False;started=time.monotonic()
    try:
        b=Backend(device,args.offline);backend=b;freeze(folder/'profile.json',b.profile)
        # No fabricated outputs: only a successful local inference may produce a real record.
        precompute(stage,b,folder,tasks,planned)
        if stage=='02C':
            old=ROOT/'runs'/args.run_id/('02B_'+device)/'records.csv'
            # Historical re-evaluation is deterministic; it does not pool inference profiles.
            # Prefer same profile, but accept another completed 02B profile if needed.
            def full(q):return q.exists() and all((q.parent/'raw'/(r['run_id']+'.json')).exists() for r in read('plan_02B'))   # the 780 PRESERVED runs of the original 02-B plan
            if not full(old):old=ROOT/'runs'/args.run_id/('02B_'+('cpu' if device=='cuda' else 'cuda'))/'records.csv'
            if not full(old):raise ValueError('02C requires a completed local 02B profile')
            freeze(folder/'retrospective_source.json',dict(profile=old.parent.name,records_sha=sha(old),plan_sha=sha(old.parent/'plan.json')))
            # Re-read raw JSON records, never parse CSV text/booleans to reconstruct outputs.
            olddir=old.parent/'raw';oldplan=read('plan_02B');oldtasks={t['id']:t for t in read('corpus_02B')};tests=read('code_tests_02B');audit=[]
            for r in oldplan:
                z=load(olddir/(r['run_id']+'.json'));t=oldtasks[r['task_id']];ev=evaluate(t,z['response'],z['eos'],tests.get(r['family']) if r['phase']=='code' else None,True);audit.append(dict(run_id=r['run_id'],family=r['family'],phase=r['phase'],old_success=z['success'],old_semantic=z['semantic_ok'],new_success=ev['normalized_success'],new_semantic=ev['semantic_ok'],removed_fence=ev['removed_fence'],total_tokens=z['total_tokens']))
            ad=pd.DataFrame(audit);ad.to_csv(folder/'retrospective.csv',index=False);ad.groupby(['phase','family']).agg(n=('run_id','size'),old_success=('old_success','sum'),new_success=('new_success','sum'),tokens=('total_tokens','sum')).to_csv(folder/'retrospective_summary.csv')
        for r in planned:
            p=folder/'raw'/(r['run_id']+'.json')
            if p.exists():
                v=load(p)
                if any(v.get(k)!=val for k,val in r.items()):raise ValueError('Checkpoint metadata mismatch')
                if stage=='01' and not (folder/'logits'/(r['run_id']+'.npz')).exists():raise ValueError(f"Checkpoint without logits evidence: {r['run_id']}")
                if stage!='01' and (v['total_tokens']!=len(v['input_ids'])+len(v['output_ids']) or v['prompt_tokens']!=len(v['input_ids']) or v['output_tokens']!=len(v['output_ids'])):raise ValueError('Checkpoint token mismatch')
                records.append(v);continue
            if args.pilot and not r['pilot']:continue
            if args.max_seconds and time.monotonic()-started>=args.max_seconds:raise TimeoutError('Session budget; resume same ID')
            t=tasks[r['task_id']];intent=folder/'attempts'/(r['run_id']+'_'+str(time.time_ns())+'.json');atomic(intent,dict(status='started',run=r,device=device,utc=utc()))
            try:
                if stage=='01':
                    v=dict(r,**b.probe(t['text'],t['target'],return_logits=True));z=v.pop('_logits')
                    lp=folder/'logits'/(r['run_id']+'.npz');lp.parent.mkdir(exist_ok=True)
                    # Native model dtype (fp16 on GPU is lossless); never overwrite existing evidence.
                    if lp.exists():os.replace(lp,folder/'attempts'/f"orphan_logits_{r['run_id']}_{time.time_ns()}.npz")  # preserved, never overwritten
                    np.savez_compressed(lp,logits=z.astype(np.float16) if b.device=='cuda' else z)
                else:
                    s=repair_prompt(t,r['strategy']) if stage=='02C' else t['text'];v=dict(r,**b.generate(s,r['seed'],r['cap'],r['temperature'],r.get('top_p') or 1.,r.get('top_k') or 0))
                    if stage=='02C':v.update(eval_repair(t,v));v.update(feedback_tokens=len(b.tok.encode(feedback(t,r['strategy']),add_special_tokens=False)) if r['strategy']!='F0' else 0,marginal_input_tokens=v['prompt_tokens']-len(b.prefix(repair_prompt(t,'F0'))))
                    else:
                        tests=read('code_tests_02B').get(r['family']) if stage=='02B' and r['phase']=='code' else None;t0=time.perf_counter();v.update(evaluate(t,v['response'],v['eos'],tests));v['eval_seconds']=time.perf_counter()-t0
                        if stage=='02':
                            import step02;v.update(step02.extra(t,v))
                        if stage=='02B':
                            import step02b;v.update(step02b.extra(t,v))
                        if tests is not None:
                            diag=json.dumps(dict(diagnostic=v['diagnostic'],tests=v['details']),ensure_ascii=False);v['feedback_text']=diag;v['feedback_tokens_hypothetical']=len(b.tok.encode(diag,add_special_tokens=False))
                        if stage=='01B':
                            import step01b;v['reference_probe']=b.probe(t['text'],t['target']);v.update(step01b.extra(t,v,b),scope=t.get('scope'))
                atomic(p,v);atomic(intent,dict(status='completed',run=r,device=device,utc=utc()));records.append(v)
                print(f'{stage} {len(records)}/{len(planned)} {r["run_id"]}',flush=True)
            except BaseException:atomic(intent,dict(status='failed',run=r,device=device,utc=utc(),traceback=traceback.format_exc()));raise
    except (Exception,KeyboardInterrupt) as e:
        err=traceback.format_exc();(folder/'traceback.txt').write_text(err,encoding='utf-8');print(err,file=sys.stderr);retry_cpu=device=='cuda' and (isinstance(e,BackendUnavailable) or isinstance(e,RuntimeError) and Backend.is_device_failure(e))
    finally:
        # Include any saved valid checkpoints not visited in an interrupted resume.
        seen={r['run_id'] for r in records}
        for r in planned:
            p=folder/'raw'/(r['run_id']+'.json')
            if p.exists() and r['run_id'] not in seen:
                v=load(p)
                if all(v.get(k)==val for k,val in r.items()) and (stage=='01' or v.get('prompt_tokens')==len(v.get('input_ids',[])) and v.get('output_tokens')==len(v.get('output_ids',[])) and v.get('total_tokens')==v['prompt_tokens']+v['output_tokens']):records.append(v)
        report(stage,folder,records,planned,err);del backend;gc.collect()
    return retry_cpu,err,folder

def export_campaign(folder):
    """Copy a campaign folder written outside the synced tree into runs/<run-id>/<profile>; every file is verified by SHA-256 after the copy;
    nothing at the destination is deleted or silently replaced with different content (a differing existing file is an error)."""
    dest=ROOT/'runs'/folder.parent.name/folder.name;rows=[]
    for q in sorted(folder.rglob('*')):
        if not q.is_file() or q.name=='.lock' or q.suffix=='.tmp':continue
        rel=q.relative_to(folder);t=dest/rel;h=sha(q)
        if t.exists():
            if sha(t)!=h:
                if q.name.startswith(('MORSM_AI_PASSO_','REPORT_FOR_REVIEW','EVIDENCIAS_','ADENDO_','gate_','console_')) or q.name=='records.csv' or rel.parts[0] in ('analysis','figures'):pass   # derived deliverables (regenerated from raw/): replaced; raw/, attempts/, manifest/, repro/, plan and profile never
                else:raise ValueError(f'Export would change existing evidence: {t}')
            else:rows.append(dict(file=str(rel).replace('\\','/'),sha256=h,bytes=q.stat().st_size,copied=False));continue
        t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q,t)
        if sha(t)!=h:raise ValueError(f'Hash mismatch after copy: {t}')
        rows.append(dict(file=str(rel).replace('\\','/'),sha256=h,bytes=q.stat().st_size,copied=True))
    atomic(dest/'EXPORT_MANIFEST.json',dict(utc=utc(),source=str(folder),files=rows,n=len(rows)));return dest

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=STAGES);p.add_argument('--run-id',default='local_v1');p.add_argument('--device',choices=['auto','cuda','cpu'],default='auto');p.add_argument('--pilot',action='store_true');p.add_argument('--offline',action='store_true');p.add_argument('--plan-only',action='store_true');p.add_argument('--max-seconds',type=int,default=0);p.add_argument('--recover-lock',action='store_true')
    p.add_argument('--workdir',help='Write the campaign here (a local, non-synced directory) and export to runs/ with SHA-256 verification when the session ends cleanly');p.add_argument('--export-only',metavar='PROFILE_DIR',help='Copy an existing campaign folder to runs/<run-id>/<profile> with hash verification (no model)')
    p.add_argument('--report-only',metavar='PROFILE_DIR',help='Regenerate the report of an existing campaign folder from its raw evidence (no model)');a=p.parse_args()
    import re
    if not re.fullmatch('[A-Za-z0-9_-]+',a.run_id):p.error('Unsafe run ID')
    if a.plan_only:print('Stage',a.stage,'planned',len(plan(a.stage)),'pilot',sum(r['pilot'] for r in plan(a.stage)));return 0
    if a.report_only:
        folder=Path(a.report_only).resolve();planned=load(folder/'plan.json');recs=[load(folder/'raw'/(r['run_id']+'.json')) for r in planned if (folder/'raw'/(r['run_id']+'.json')).exists()]
        err=(folder/'traceback.txt').read_text(encoding='utf-8') if (folder/'traceback.txt').exists() else None
        report(a.stage,folder,recs,planned,err);return 0
    if a.export_only:
        d=export_campaign(Path(a.export_only).resolve());print('Exported to',d);return 0
    device='cuda' if a.device=='auto' else a.device
    fallback,error,folder=execute(a,device)
    if a.workdir and not fallback:
        try:print('Exported to',export_campaign(folder))
        except Exception:print('EXPORT FAILED (campaign preserved in workdir):',traceback.format_exc(),file=sys.stderr);return 1
    if fallback and a.device=='auto':
        # Fresh process prevents retained GPU exception/frame allocations. CPU stage has distinct directory.
        import subprocess
        cmd=[sys.executable,str(Path(__file__).resolve()),a.stage,'--run-id',a.run_id,'--device','cpu'];cmd+=['--pilot'] if a.pilot else [];cmd+=['--offline'] if a.offline else [];cmd+=['--max-seconds',str(a.max_seconds)] if a.max_seconds else []
        print('GPU unavailable. Restarting entire stage in CPU profile; no pooled records.',flush=True);return subprocess.call(cmd)
    return 1 if error else 0
if __name__=='__main__':sys.exit(main())
