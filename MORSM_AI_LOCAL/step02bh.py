"""Passo 02-B.H — auditoria dos avaliadores (primário e oráculo) por revisão cega (protocolo `02BH-local-1.0.0`, `PROTOCOL_02BH.md`).
Somente dados existentes: pacote cego, arquivo revisado, chave e registros do 02-B. Sem LLM, sem nova inferência, sem eval/exec
(expressões do modelo só por `ast.parse` e pelo avaliador aritmético restrito `oracle_02b._arith`). CPU; torch não é importado."""
import ast, json, math, re, sys
from pathlib import Path
import numpy as np, pandas as pd
import oracle_02b as O, step02b as B, step02bm as M
from step01 import jread

PROTOCOL_VERSION='02BH-local-1.0.0';ANALYSIS_VERSION='02BH-analysis-1.0.0'
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'runs'/'local_v1_r2'/'02B_cuda';ADD=ROOT/'runs'/'02B_addendum_cpu'/'02b_add_v1'
BLIND=ADD/'revisao_humana'/'REVISAO_CEGA_02B.csv';CORR=ADD/'revisao_humana'/'REVISAO_CEGA_02B_CORRIGIDO.csv';KEY=ADD/'chave_revisao_humana'/'CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv'
SHA={'blind':'16952ffb99204d46efeab0a49f92bebedbb3b82dddede6765bc742e65fb30cfa','corr':'4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10'}
FIXED=['familia','formato_exigido','gabarito','saida_original','terminou_com_EOS']
VOCAB={'formato_conforme':{'sim','não','ND'},'semantica':{'correta','incorreta','ND'},'equivalente_nao_conforme':{'sim','não'}}
EXPECTED={'total':555,'formato sim':133,'formato não':402,'formato ND':20,'semântica correta':129,'semântica incorreta':406,'semântica ND':20,'equivalentes não conformes':58,
          'correta & conforme':71,'correta & não conforme':58,'incorreta & conforme':62,'incorreta & não conforme':344,'F08 total':382,'F08 correta':31,'F08 incorreta':331,'F08 ND':20}
CLASSES=['sucesso_estrito','sucesso_apenas_normalizado','semantica_correta_sem_sucesso','semantica_incorreta','ND_truncamento','ND_formato_nao_conforme']
SEM3={'sucesso_estrito':'correta','sucesso_apenas_normalizado':'correta','semantica_correta_sem_sucesso':'correta','semantica_incorreta':'incorreta','ND_truncamento':'ND','ND_formato_nao_conforme':'ND'}
LAB3=['correta','incorreta','ND'];EVALS={'primario':'avaliador primário','oraculo':'oráculo'}
BOOT_B=2000;BOOT_SEED=20261231;TOL_VAL=1e-6
PRIMARY_BLOCKS=('pres','dev_new','ext_test')

def read(p):return pd.read_csv(p,encoding='utf-8-sig',keep_default_na=False,dtype=str)

# ------------------------------------------------------------------ 1-2. integrity, expected counts, key join
def inputs():
    """-> (merged frame, checks list, raw tables). Raises on any blocking integrity failure."""
    chk=[];add=lambda n,o,e,ok,blk=True:chk.append(dict(verificacao=n,observado=str(o),esperado=str(e),ok=bool(ok),bloqueante=blk))
    hb,hc=M.sha(BLIND),M.sha(CORR);add('SHA-256 do pacote cego original',hb,SHA['blind'],hb==SHA['blind']);add('SHA-256 do arquivo revisado (congelado em decisions/02BH.md)',hc,SHA['corr'],hc==SHA['corr'])
    o,c=read(BLIND),read(CORR)
    add('colunas do revisado = colunas do pacote',list(c.columns),list(o.columns),list(c.columns)==list(o.columns))
    add('555 review_id únicos e iguais aos do pacote',f'{c.review_id.nunique()} únicos de {len(c)}',555,len(c)==555 and c.review_id.is_unique and set(c.review_id)==set(o.review_id))
    m=o.set_index('review_id').loc[c.review_id];cc=c.set_index('review_id')
    for col in FIXED:add(f'coluna fixa idêntica ao pacote: {col}',int((m[col]!=cc[col]).sum()),0,(m[col]==cc[col]).all())
    for col,v in VOCAB.items():bad=sorted(set(c[col])-v);add(f'vocabulário de {col}',bad or 'ok',sorted(v),not bad)
    if not all(x['ok'] for x in chk):raise SystemExit('BLOQUEADO: '+'; '.join(x['verificacao'] for x in chk if not x['ok']))
    k=read(KEY)   # opened only after the revised file passed the checks above (frozen by hash)
    add('chave: review_id únicos',k.review_id.is_unique,True,k.review_id.is_unique)
    j=c.merge(k,on='review_id',how='outer',indicator=True,validate='one_to_one')
    add('junção revisão × chave um a um, sem ausentes',j._merge.value_counts().to_dict(),{'both':555},(j._merge=='both').all() and len(j)==555)
    j=j.drop(columns='_merge')
    if not all(x['ok'] for x in chk):raise SystemExit('BLOQUEADO na chave')
    return j,chk,(o,c,k)

def expected_counts(c):
    f8=c[c.familia=='F08'];f,s=c.formato_conforme,c.semantica
    obs={'total':len(c),'formato sim':int((f=='sim').sum()),'formato não':int((f=='não').sum()),'formato ND':int((f=='ND').sum()),'semântica correta':int((s=='correta').sum()),
         'semântica incorreta':int((s=='incorreta').sum()),'semântica ND':int((s=='ND').sum()),'equivalentes não conformes':int((c.equivalente_nao_conforme=='sim').sum()),
         'correta & conforme':int(((s=='correta')&(f=='sim')).sum()),'correta & não conforme':int(((s=='correta')&(f=='não')).sum()),'incorreta & conforme':int(((s=='incorreta')&(f=='sim')).sum()),
         'incorreta & não conforme':int(((s=='incorreta')&(f=='não')).sum()),'F08 total':len(f8),'F08 correta':int((f8.semantica=='correta').sum()),'F08 incorreta':int((f8.semantica=='incorreta').sum()),'F08 ND':int((f8.semantica=='ND').sum())}
    return pd.DataFrame([dict(item=k,esperado=EXPECTED[k],observado=obs[k],confere=EXPECTED[k]==obs[k]) for k in EXPECTED])

def attach_records(j):
    """Adds instance, task, block, treatment and the 02-B labels from the raw records (read-only); checks family and primary class."""
    import addendum_02b as AD
    d,_=AD.load(SRC);tasks={t['id']:t for t in jread(ROOT/'data'/'corpus_02B.json')+jread(ROOT/'data'/'corpus_02B_x.json')}
    r=d.set_index('run_id').loc[j.run_id]
    out=j.copy()
    for col in ('task_id','instance','family','block','eos','success','normalized_success','outcome','response','output_tokens','cap'):out['rec_'+col]=r[col].values
    chk=[dict(verificacao='run_id da chave existem nos registros do 02-B',observado=len(r),esperado=555,ok=len(r)==555,bloqueante=True),
         dict(verificacao='família da chave = família do registro = família do pacote',observado=int((out.rec_family!=out.familia).sum()),esperado=0,ok=bool((out.rec_family==out.familia).all()),bloqueante=True),
         dict(verificacao='classe do avaliador primário na chave = classe recalculada dos registros',observado=int((out.rec_outcome!=out.avaliador_primario).sum()),esperado=0,ok=bool((out.rec_outcome==out.avaliador_primario).all()),bloqueante=True),
         dict(verificacao='saída do pacote = resposta do registro',observado=int((out.rec_response!=out.saida_original).sum()),esperado=0,ok=bool((out.rec_response==out.saida_original).all()),bloqueante=True),
         dict(verificacao='EOS do pacote = EOS do registro',observado=int((out.rec_eos.astype(str)!=out.terminou_com_EOS).sum()),esperado=0,ok=bool((out.rec_eos.astype(str)==out.terminou_com_EOS).all()),bloqueante=True)]
    return out,d,tasks,chk

# ------------------------------------------------------------------ classes
def review_class(row,task):
    s,f,eos=row['semantica'],row['formato_conforme'],row['terminou_com_EOS']=='True'
    if s=='ND':return 'ND_truncamento' if not eos else 'ND_formato_nao_conforme'
    if s=='incorreta':return 'semantica_incorreta'
    if f=='sim':return 'sucesso_estrito'
    return 'sucesso_apenas_normalizado' if frozen_normalizable(task,row['saida_original'],eos) else 'semantica_correta_sem_sucesso'
def frozen_normalizable(task,resp,eos):
    """Frozen rule: removing ONE integral fenced block (allowed tags) makes the output format-conformant (checked by the oracle)."""
    r=O.classify(task,task['target'],resp,eos);return bool(r['fenced'] and r['fmt'])

# ------------------------------------------------------------------ metrics
def kappa(a,b,labels):
    a=np.asarray(a);b=np.asarray(b);n=len(a)
    if n==0:return math.nan
    po=float(np.mean(a==b));pe=sum(float(np.mean(a==l))*float(np.mean(b==l)) for l in labels)
    return math.nan if pe>=1 else (po-pe)/(1-pe)
def binm(ref,pred):
    ref=np.asarray(ref,bool);pred=np.asarray(pred,bool);tp=int((ref&pred).sum());fp=int((~ref&pred).sum());fn=int((ref&~pred).sum());tn=int((~ref&~pred).sum());n=len(ref)
    dv=lambda x,y:x/y if y else math.nan
    pr,rc=dv(tp,tp+fp),dv(tp,tp+fn)
    return dict(n=n,TP=tp,FP=fp,FN=fn,TN=tn,acuracia=dv(tp+tn,n),precisao=pr,recall=rc,especificidade=dv(tn,tn+fp),F1=dv(2*pr*rc,pr+rc) if pr==pr and rc==rc else math.nan,kappa=kappa(ref,pred,[True,False]))
BINARY={'semantica_correta (ND = não correta)':lambda c:c.map(SEM3)=='correta','sucesso_estrito':lambda c:c=='sucesso_estrito','sucesso_normalizado':lambda c:c.isin(['sucesso_estrito','sucesso_apenas_normalizado'])}
def compare(x,label):
    """One row per evaluator × analysis on the subset x."""
    rows=[]
    for ev in EVALS:
        col='avaliador_primario' if ev=='primario' else 'oraculo';ref6=x.classe_revisao;p6=x[col]
        rows.append(dict(recorte=label,avaliador=EVALS[ev],analise='6 classes',n=len(x),concordancia=float(np.mean(ref6==p6)) if len(x) else math.nan,kappa=kappa(ref6,p6,CLASSES)))
        r3,p3=ref6.map(SEM3),p6.map(SEM3);rows.append(dict(recorte=label,avaliador=EVALS[ev],analise='3 classes (correta/incorreta/ND)',n=len(x),concordancia=float(np.mean(r3==p3)) if len(x) else math.nan,kappa=kappa(r3,p3,LAB3)))
        for name,fn in BINARY.items():rows.append(dict(recorte=label,avaliador=EVALS[ev],analise=f'binária: {name}',**binm(fn(ref6),fn(p6))))
        cc=(r3!='ND')&(p3!='ND');rows.append(dict(recorte=label,avaliador=EVALS[ev],analise='binária: semântica correta, só casos completos (sem ND na revisão nem no avaliador)',**binm(r3[cc]=='correta',p3[cc]=='correta')))
    return rows
def confusion(x,col,labels,mapf=None):
    a=x.classe_revisao if mapf is None else x.classe_revisao.map(mapf);b=x[col] if mapf is None else x[col].map(mapf)
    return pd.crosstab(pd.Categorical(a,labels),pd.Categorical(b,labels),rownames=['revisão'],colnames=[EVALS['primario' if col=='avaliador_primario' else 'oraculo']],dropna=False)
def mcnemar(x):
    from scipy.stats import binomtest
    rows=[]
    for name,fn in list(BINARY.items())+[('3 classes',None)]:
        if fn is None:rp=x.avaliador_primario.map(SEM3)==x.classe_revisao.map(SEM3);ro=x.oraculo.map(SEM3)==x.classe_revisao.map(SEM3)
        else:ref=fn(x.classe_revisao);rp=fn(x.avaliador_primario)==ref;ro=fn(x.oraculo)==ref
        b=int((rp&~ro).sum());c=int((~rp&ro).sum())
        rows.append(dict(analise=name,n=len(x),primario_certo_oraculo_errado=b,primario_errado_oraculo_certo=c,p_exato=float(binomtest(b,b+c,.5).pvalue) if b+c>0 else math.nan,aplicavel=b+c>0))
    return rows
def bootstrap(x,B=BOOT_B,seed=BOOT_SEED):
    """Percentile CI, instances resampled with replacement (all rows of an instance kept together)."""
    rng=np.random.default_rng(seed);inst=x.rec_instance.to_numpy();u=np.unique(inst);pos={i:np.where(inst==i)[0] for i in u}
    r3=x.classe_revisao.map(SEM3).to_numpy();P=x.avaliador_primario.map(SEM3).to_numpy();Q=x.oraculo.map(SEM3).to_numpy()
    stats=lambda ix:dict(conc_p=np.mean(r3[ix]==P[ix]),conc_o=np.mean(r3[ix]==Q[ix]),kap_p=kappa(r3[ix],P[ix],LAB3),kap_o=kappa(r3[ix],Q[ix],LAB3),
                         acc_p=np.mean((r3[ix]=='correta')==(P[ix]=='correta')),acc_o=np.mean((r3[ix]=='correta')==(Q[ix]=='correta')))
    full=stats(np.arange(len(x)));bs={k:[] for k in full}
    for _ in range(B):
        ix=np.concatenate([pos[i] for i in rng.choice(u,len(u))])
        for k,v in stats(ix).items():bs[k].append(v)
    rows=[]
    for name,a,b in (('concordância 3 classes','conc_p','conc_o'),('kappa 3 classes','kap_p','kap_o'),('acurácia binária semântica correta (ND = não correta)','acc_p','acc_o')):
        for lab,k in (('avaliador primário',a),('oráculo',b)):
            v=np.array(bs[k],float);v=v[np.isfinite(v)];rows.append(dict(metrica=name,quem=lab,estimativa=full[k],ic_lo=float(np.quantile(v,.025)),ic_hi=float(np.quantile(v,.975)),B_valid=len(v)))
        d=np.array(bs[a],float)-np.array(bs[b],float);d=d[np.isfinite(d)];rows.append(dict(metrica=name,quem='primário − oráculo',estimativa=full[a]-full[b],ic_lo=float(np.quantile(d,.025)),ic_hi=float(np.quantile(d,.975)),B_valid=len(d)))
    return pd.DataFrame(rows).assign(instancias=len(u),B=B,semente=seed)
def by_group(x,col):
    rows=[]
    for g,h in x.groupby(col):
        r3=h.classe_revisao.map(SEM3)
        for ev,c in (('avaliador primário','avaliador_primario'),('oráculo','oraculo')):
            p3=h[c].map(SEM3);bm=binm(r3=='correta',p3=='correta')
            rows.append({col:g,'avaliador':ev,'n':len(h),'revisao_correta':int((r3=='correta').sum()),'revisao_ND':int((r3=='ND').sum()),'concordancia_6':float(np.mean(h.classe_revisao==h[c])),
                         'concordancia_3':float(np.mean(r3==p3)),'kappa_3':kappa(r3,p3,LAB3),'FP_correta':bm['FP'],'FN_correta':bm['FN']})
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ 5. normalization audit of the 58 equivalent non-conforming
LATEX=re.compile(r'\\\(|\\\)|\\sqrt|\\frac|\\\[|\$')
def needed_rule(task,resp,eos):
    if frozen_normalizable(task,resp,eos):return 'recuperável pela regra congelada (cerca integral)'
    s,fenced=O._unwrap(resp);kind=O.kind_of(task);t=resp.strip()
    if not fenced and t.startswith('```'):return 'regra nova: cerca com tag não permitida ou cerca não integral'
    if not fenced and re.fullmatch(r'`[^`]+`',t):return 'regra nova: crase inline'
    if re.match(r'^\s*[A-Za-z][\w ]*:\s',s):return 'regra nova: texto extra / explicação'
    if LATEX.search(s):return 'regra nova: LaTeX'
    if kind=='sqrt':
        try:O._arith(s);return 'regra nova: equivalência aritmética (não promovida)'
        except Exception:pass
        if O.NUMRE.fullmatch(s.strip()):return 'regra nova: representação decimal'
    if '\n' in s.strip() or len(s.split())>3:return 'regra nova: texto extra / explicação'
    if kind=='code':return 'regra nova: grafia (maiúsculas, acento) ou rótulo'
    if kind in ('scalar','int_array','number'):return 'regra nova: estrutura JSON/representação'
    return 'regra nova: outra'
def normalization_audit(x,tasks):
    e=x[x.equivalente_nao_conforme=='sim'].copy();rows=[]
    for r in e.itertuples():
        t=tasks[r.rec_task_id];eos=r.terminou_com_EOS=='True'
        rows.append(dict(review_id=r.review_id,run_id=r.run_id,familia=r.familia,bloco=r.rec_block,estrato=r.estrato,classe_revisao=r.classe_revisao,avaliador_primario=r.avaliador_primario,oraculo=r.oraculo,
                         regra=needed_rule(t,r.saida_original,eos),observacao_revisor=r.observacao,saida=r.saida_original[:200]))
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ 6. F08 structural audit (ast only; numeric values via the restricted evaluator)
def _val(node):
    try:return O._arith(ast.unparse(node))
    except Exception:return None
def _is_sqrt(n):return isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='sqrt' and len(n.args)==1
def _terms(n):
    if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add):return _terms(n.left)+_terms(n.right)
    return [n]
def _dev(term):
    """(a, c) if the term is (a − c)**2 or (a − c)*(a − c) with numeric a, c; ('num', v) for a squared number; None otherwise."""
    if isinstance(term,ast.BinOp) and isinstance(term.op,ast.Pow) and _val(term.right)==2.0:base=term.left
    elif isinstance(term,ast.BinOp) and isinstance(term.op,ast.Mult) and ast.dump(term.left)==ast.dump(term.right):base=term.left
    else:return None
    if isinstance(base,ast.BinOp) and isinstance(base.op,ast.Sub):
        a,c=_val(base.left),_val(base.right)
        if a is not None and c is not None:return (a,c)
    v=_val(base);return ('num',v) if v is not None else None
def f08_analyse(task,resp,eos):
    xs=O.extract(task)['xs'];n=len(xs);mu=sum(xs)/n;ss=sum((x-mu)**2 for x in xs);V=ss/(n-1);tgt=math.sqrt(V)
    s,fenced=O._unwrap(resp);s=s.strip();F=dict(n=n,media=mu,V=V,alvo=tgt,cerca=fenced,latex=bool(LATEX.search(s)),truncado=not eos,valor=None,valor_correto=False,canonico=False,
                                               denominador_fora=False,termo_extra_fora=False,precedencia=False,erro_media=False,desvios_incorretos=False,divisor=None,divisor_errado=False,N_canonico=None,N_tipo=None,parse_ok=False,forma_alternativa='',valor_independente=None)
    try:tree=ast.parse(s.replace('^','**').replace('−','-'),mode='eval').body;F['parse_ok']=sum(1 for _ in ast.walk(tree))<=200
    except Exception:tree=None
    if tree is not None and F['parse_ok']:
        F['valor']=_val(tree);F['valor_correto']=F['valor'] is not None and abs(F['valor']-tgt)<=TOL_VAL;F['valor_independente']=value_exact(tree)
        m=re.fullmatch(r'sqrt\(\s*('+O.NUMRE.pattern+r')\s*\)',s)
        if m:
            N=float(m.group(1));F['canonico']=True;F['N_canonico']=N
            F['N_tipo']='correto' if abs(N-V)<=1e-8*max(1,V) else 'populacional (SS/n)' if abs(N-ss/n)<=1e-6*max(1,ss) else 'sem divisor (SS)' if abs(N-ss)<=1e-6*max(1,ss) else 'outro valor'
        top=tree
        if isinstance(top,ast.BinOp) and isinstance(top.op,(ast.Add,ast.Sub)) and isinstance(top.left,ast.BinOp) and isinstance(top.left.op,(ast.Div,ast.Mult)) and (_is_sqrt(top.left.left) or _is_sqrt(top.left.right)):
            F['termo_extra_fora']=True;top=top.left   # e.g. sqrt(...)/2 - 1: the division outside the root is still identifiable
        if isinstance(top,ast.BinOp) and isinstance(top.op,(ast.Div,ast.Mult)) and (_is_sqrt(top.left) or _is_sqrt(top.right)):F['denominador_fora']=True;inner=(top.left if _is_sqrt(top.left) else top.right).args[0]
        elif _is_sqrt(top):inner=top.args[0]
        else:inner=None
        if inner is not None and not m:
            num=inner
            if isinstance(inner,ast.BinOp) and isinstance(inner.op,ast.Div):num=inner.left;F['divisor']=_val(inner.right)
            ts=_terms(num)
            if len(ts)>1 and isinstance(ts[-1],ast.BinOp) and isinstance(ts[-1].op,ast.Div) and F['divisor'] is None:F['precedencia']=True;F['divisor']=_val(ts[-1].right);ts=ts[:-1]+[ts[-1].left]
            ds=[_dev(t) for t in ts]
            pair_n2=(n==2 and len(ds)==1 and ds[0] is not None and ds[0][0]!='num' and {ds[0][0],ds[0][1]}=={float(xs[0]),float(xs[1])} and F['divisor'] is not None and abs(F['divisor']-2)<=1e-9)
            if pair_n2:F['forma_alternativa']='n = 2: (x1 − x2)²/2'      # valid closed form of the sample variance for two points
            elif len(ts)==1 and isinstance(ts[0],ast.Constant):
                F['forma_alternativa']='soma de quadrados já calculada (não auditável)'   # e.g. sqrt(16/2): a single number, the deviations are not shown
            elif ds and all(d is not None for d in ds):
                if all(d[0]!='num' for d in ds):
                    cs={round(d[1],9) for d in ds};As=sorted(d[0] for d in ds)
                    if len(cs)==1 and As==sorted(float(x) for x in xs):F['erro_media']=abs(next(iter(cs))-mu)>1e-9
                    else:F['desvios_incorretos']=True
                else:
                    vals=sorted(abs(d[1]) for d in ds if d[0]=='num');F['desvios_incorretos']=vals!=sorted(abs(x-mu) for x in xs)
            elif ds:F['desvios_incorretos']=True
            audit_div=not F['forma_alternativa'] or (F['forma_alternativa'].startswith('soma') and not F['valor_correto'])   # a visible divisor of a precomputed sum is auditable when the value is wrong
            if not F['denominador_fora'] and audit_div:F['divisor_errado']=(abs(F['divisor']-(n-1))>1e-9) if F['divisor'] is not None else (n-1!=1)   # no divisor is valid when n − 1 = 1
    F['erro_estrutural']=bool(F['denominador_fora'] or F['precedencia'] or F['erro_media'] or F['desvios_incorretos'] or F['divisor_errado'] or (F['N_tipo'] not in (None,'correto')))
    F['categoria']=f08_category(F,s)
    F['valor_vs_procedimento']=('valor correto com procedimento fora do padrão (forma alternativa ou compensação)' if F['valor_correto'] and F['erro_estrutural'] else
                                'valor errado com estrutura não reconhecida pelo detector' if (F['parse_ok'] and F['valor'] is not None and not F['valor_correto'] and F['categoria']=='outros') else '')
    return F
def value_exact(node):
    """Second evaluator, written independently of oracle_02b._arith: exact rational arithmetic with fractions.Fraction; sqrt(q) is
    returned as float only at the end. Same whitelist idea (numbers, + − × ÷, integer powers ≤ 6, sqrt), different code path."""
    from fractions import Fraction
    def ev(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float) and abs(n.value)<=1e9:return ('q',Fraction(str(n.value)))
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
            k,v=ev(n.operand);return (k,v if isinstance(n.op,ast.UAdd) else -v)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='sqrt' and len(n.args)==1 and not n.keywords:
            k,v=ev(n.args[0]);v=float(v)
            if v<0:raise ValueError('neg')
            return ('f',math.sqrt(v))
        if isinstance(n,ast.BinOp):
            (ka,a),(kb,b)=ev(n.left),ev(n.right);k='q' if ka==kb=='q' else 'f'
            if k=='f':a,b=float(a),float(b)
            if isinstance(n.op,ast.Add):return (k,a+b)
            if isinstance(n.op,ast.Sub):return (k,a-b)
            if isinstance(n.op,ast.Mult):return (k,a*b)
            if isinstance(n.op,ast.Div):return (k,a/b)
            if isinstance(n.op,ast.Pow) and float(b)==int(float(b)) and abs(float(b))<=6:return (k,a**int(float(b)))
        raise ValueError('unsupported')
    try:k,v=ev(node);return float(v)
    except (ValueError,ZeroDivisionError,OverflowError,TypeError,RecursionError):return None
def f08_category(F,s):
    if F['truncado']:return 'truncamento'
    if F['valor_correto'] and F['canonico'] and not F['cerca']:return 'correta e conforme'
    if F['valor_correto'] and F['canonico']:return 'representação (cerca em torno da forma canônica)'
    if F['valor_correto']:return 'expressão matematicamente equivalente'
    if F['latex']:return 'representação em LaTeX (fora do subconjunto analisável)'
    if not F['parse_ok'] or F['valor'] is None:
        if O.NUMRE.fullmatch(s or ' ') is None:return 'expressão fora do subconjunto analisável (texto, funções, domínio inválido)'
    if F['denominador_fora']:return 'denominador fora da raiz'
    if F['precedencia']:return 'erro de precedência (divisão só do último termo)'
    if F['erro_media']:return 'erro de cálculo da média'
    if F['desvios_incorretos']:return 'desvios incorretos (termos ausentes ou entre pares)'
    if F['divisor_errado'] or F['N_tipo'] in ('populacional (SS/n)','sem divisor (SS)'):return 'erro de cálculo da variância (divisor)'
    if F['N_tipo']=='outro valor':return 'erro de cálculo da variância (aritmético)'
    if F['forma_alternativa'].startswith('soma'):return 'erro de cálculo da variância (soma já calculada errada, divisor correto)'
    if F['valor'] is not None and O.NUMRE.fullmatch(s or ' '):return 'valor decimal incorreto'
    return 'outros'
def f08_audit(x,tasks):
    rows=[]
    for r in x[x.familia=='F08'].itertuples():
        F=f08_analyse(tasks[r.rec_task_id],r.saida_original,r.terminou_com_EOS=='True')
        rows.append(dict(review_id=r.review_id,run_id=r.run_id,bloco=r.rec_block,estrato=r.estrato,semantica_revisao=r.semantica,formato_revisao=r.formato_conforme,classe_revisao=r.classe_revisao,
                         avaliador_primario=r.avaliador_primario,oraculo=r.oraculo,**{k:v for k,v in F.items()},observacao_revisor=r.observacao,saida=r.saida_original[:200]))
    a=pd.DataFrame(rows)
    a['revisao_correta']=a.semantica_revisao=='correta';a['auditoria_valor_correto']=a.valor_correto
    return a

# ------------------------------------------------------------------ 7. impact (sensitivity on reviewed primary-block records only)
def corrected_frame(d,x):
    """Copy of the 02-B records where the review class replaces the primary label ONLY on reviewed records of the primary blocks."""
    dc=d.copy();rv=x[x.rec_block.isin(PRIMARY_BLOCKS)].set_index('run_id').classe_revisao
    m=dc.run_id.isin(rv.index);cls=dc.loc[m,'run_id'].map(rv)
    dc.loc[m,'success']=(cls=='sucesso_estrito').values;dc.loc[m,'normalized_success']=cls.isin(['sucesso_estrito','sucesso_apenas_normalizado']).values;dc.loc[m,'outcome']=cls.values
    for c in ('success','normalized_success'):dc[c]=dc[c].astype(bool)
    dc['success_pp']=100.*dc.success;dc['normalized_success_pp']=100.*dc.normalized_success;return dc,int(m.sum())
def impact(d,x):
    dc,n_sub=corrected_frame(d,x);out={}
    flips=x[x.rec_block.isin(PRIMARY_BLOCKS)].copy()
    flips['estrito_orig']=flips.rec_success.astype(bool);flips['estrito_rev']=flips.classe_revisao=='sucesso_estrito'
    flips['norm_orig']=flips.rec_normalized_success.astype(bool);flips['norm_rev']=flips.classe_revisao.isin(['sucesso_estrito','sucesso_apenas_normalizado'])
    out['flips']=flips.groupby('familia').apply(lambda g:pd.Series(dict(revisados=len(g),estrito_ganho=int((~g.estrito_orig&g.estrito_rev).sum()),estrito_perda=int((g.estrito_orig&~g.estrito_rev).sum()),
                                                                     norm_ganho=int((~g.norm_orig&g.norm_rev).sum()),norm_perda=int((g.norm_orig&~g.norm_rev).sum()))),include_groups=False).reset_index()
    cp=x[x.rec_block=='cap']
    out['flips_cap']=pd.DataFrame([dict(bloco='cap (trajetórias pareadas; fora do primário)',revisados=len(cp),
        estrito_diverge=int((cp.rec_success.astype(bool)!=(cp.classe_revisao=='sucesso_estrito')).sum()),
        normalizado_diverge=int((cp.rec_normalized_success.astype(bool)!=cp.classe_revisao.isin(['sucesso_estrito','sucesso_apenas_normalizado'])).sum()))])
    rates=[]
    for grp in ('dev','test'):
        for lab,frame in (('original',d),('corrigido (só revisados)',dc)):
            m=B.of(frame,grp);rates.append(dict(grupo=grp,versao=lab,n=len(m),sucesso_estrito=float(m.success.mean()),sucesso_normalizado=float(m.normalized_success.mean())))
    out['rates']=pd.DataFrame(rates)
    fac=[]
    for grp in ('dev','test'):
        orig=pd.read_csv(SRC/'analysis'/f'fac_mac_{grp}.csv')
        _,_,mac=B.factorial_table(dc,grp)
        for met in ('success_pp','normalized_success_pp'):
            for t in B.TERMS:
                a=orig[(orig.metric==met)&(orig.term==t)].iloc[0];b=mac[(mac.metric==met)&(mac.term==t)].iloc[0]
                fac.append(dict(grupo=grp,metrica=met,termo=t,efeito_original=a.mean_effect,ic_original=f'[{a.boot_lo:.3f}; {a.boot_hi:.3f}]',efeito_corrigido=b.mean_effect,ic_corrigido=f'[{b.boot_lo:.3f}; {b.boot_hi:.3f}]',
                                excl_zero_original=bool(a.boot_lo>0 or a.boot_hi<0),excl_zero_corrigido=bool(b.boot_lo>0 or b.boot_hi<0),mesmo_sinal=bool(np.sign(a.mean_effect)==np.sign(b.mean_effect))))
    out['factorial']=pd.DataFrame(fac)
    _,_,verd,_=B.predictive_tables(dc,responses=['success','normalized_success']);ov=pd.read_csv(SRC/'analysis'/'pred_verdict.csv')
    v=verd.merge(ov,on=['scheme','response'],suffixes=('_corrigido','_original'))
    out['pred']=v[['scheme','response','Brier_A_original','Brier_A_corrigido','Brier_B_original','Brier_B_corrigido','Brier_C_original','Brier_C_corrigido','AUC_C_original','AUC_C_corrigido','pre_geracao_util_original','pre_geracao_util_corrigido']]
    out['n_substituidos']=n_sub;return out

def build(log=print):
    j,chk,(o,c,k)=inputs();exp=expected_counts(c)
    x,d,tasks,chk2=attach_records(j);chk+=chk2
    if not all(r['ok'] for r in chk2):raise SystemExit('BLOQUEADO: '+'; '.join(r['verificacao'] for r in chk2 if not r['ok']))
    x['classe_revisao']=[review_class(r,tasks[t]) for r,t in zip(x.to_dict('records'),x.rec_task_id)]
    x['divergencia_selecionada']=x.estrato.str.startswith('F08: divergência')
    log(f'{len(x)} itens; classes da revisão: {x.classe_revisao.value_counts().to_dict()}')
    return dict(x=x,checks=pd.DataFrame(chk),expected=exp,d=d,tasks=tasks,raw=(o,c,k))
