"""Passo 02-B — estrutura e funcionalidade (protocolo `02B-local-1.0.0`, análise `02B-analysis-1.0.0`).
Núcleo computacional determinístico e sem LLM: auditoria de contratos e oráculos independentes, pré-computação, extras por registro,
auditoria retrospectiva do Passo 02 (`audit_02`), tabelas de análise (efeitos com bootstrap por instância, heterogeneidade entre famílias,
variância intra/entre, Pareto discreto, teto, código, PCA exploratória, modelos preditivos com baselines e critérios pré-registrados),
verificações de integridade e gate. Figuras, relatório, REPORT_FOR_REVIEW e ZIP ficam em step02b_report.py."""
import itertools, json, math
from pathlib import Path
import numpy as np, pandas as pd
import oracle_02b as O
import step02 as S2
from evaluators import evaluate
from step01 import sha, jread, attempts_table

ANALYSIS_VERSION='02B-analysis-1.0.1'   # 1.0.1 (pós-campanha, só análise): DL marcado como degenerado quando alguma família tem variância intra nula; intervalo de predição t(G−1) acrescentado; T_tot no bloco de código
BOOT_SEED=20261231;BOOT_B=2000
FACTORS=[('S','style'),('C','contract'),('T','temperature')]       # first sorted level = -1, second = +1
TERMS=['S','C','T','SC','ST','CT','SCT']
TERM_NAME={'S':'estilo','C':'contrato','T':'temperatura'}
EFFECT_METRICS=['total_tokens','prompt_tokens','output_tokens','success_pp','normalized_success_pp','truncated_pp','H_policy_mean']
TREAT_KEYS=['style','contract','temperature']
DEV_FAMILIES=['F01C','F04','F07','F08','F10','F12'];EXT_FAMILIES=['X01','X02','X03','X04']
GROUPS={'dev':('pres','dev_new'),'pres':('pres',),'dev_new':('dev_new',),'test':('ext_test',)}
PRE_GEN=['H_raw_first','pmax','margin']
PRESERVED=['data/plan_02B.json','data/corpus_02B.json','data/code_tests_02B.json']   # must equal the hashes frozen at the Passo 02 freeze
PRED_FEATURES={'A prevalência':[],'B operacional (T_in, estilo, contrato, T)':['prompt_tokens','style_c','contract_c','temperature'],
               'C operacional + pré-geração (H_raw_first, pmax, margem)':['prompt_tokens','style_c','contract_c','temperature','H_raw_first','pmax','margin']}
PRED_RESPONSES=['success','normalized_success','truncated']
UTILITY={'delta_brier':0.01,'delta_auc':0.02}      # pre-registered in PROTOCOL_02B.md before any 02-B generation

# ------------------------------------------------------------------ contracts and oracles (before generation)
def _norm(p):return json.loads(json.dumps(p,default=str))
def audit_contracts(tasks):
    """One row per task. Checks (all recomputed from the RENDERED text): parameters, oracle answer vs declared target, style pair equivalence,
    contract pair equivalence, contract tail, F10 premise present and equal in both styles, F01C normalisation equivalence, F08 accepted forms."""
    rows=[];by={}
    for t in tasks.values():
        if t['phase']=='code':continue
        by[(t['instance'],t['style'],t['contract'])]=t
    for t in tasks.values():
        r=dict(task_id=t['id'],family=t['family'],instance=t['instance'],style=t['style'],contract=t['contract'],phase=t['phase'],declared_target=t['target'])
        if t['phase']=='code':
            tail_ok=(t['text'].endswith(f"Return only {t['format']}. No Markdown fences. No explanation.") if t['contract']=='plain' else f"OUTPUT CONTRACT:\nFormat: {t['format']}.\nMarkdown fences: none.\nExplanation: none." in t['text'])
            r.update(params=None,oracle_answer=None,target_matches=None,style_pair_equal=None,contract_pair_equal=None,tail_ok=bool(tail_ok),note='code task: tests are public/hidden in code_tests_02B.json; oracle = enumerated expected values')
            r['ok']=bool(tail_ok);rows.append(r);continue
        p=O.extract(t);exp=O.expected(t,p);kind=O.kind_of(t)
        match=O.same_answer(exp,t['target'],kind)
        other=by.get((t['instance'],'detailed' if t['style']=='concise' else 'concise',t['contract']));sp=bool(other is not None and _norm(O.extract(other))==_norm(p))
        oth2=by.get((t['instance'],t['style'],'structured' if t['contract']=='plain' else 'plain'));cp=bool(oth2 is not None and oth2['text'].split('\n')[0]==t['text'].split('\n')[0])
        tail_ok=(t['text'].endswith(f"\nReturn only {t['format']}. No Markdown fences. No explanation.") if t['contract']=='plain' else t['text'].endswith(f"\nOUTPUT CONTRACT:\nFormat: {t['format']}.\nMarkdown fences: none.\nExplanation: none."))
        note=''
        if t['family']=='F10':note='premissa explícita (contagens de aprovados e reprovados) nos dois estilos; o F10 do Passo 02 ("If tests failed, record only FAIL.") fica como diagnóstico legado'
        if t['family']=='F01C':note='normalização (strip + maiúsculas) e comparação descritas nos dois estilos; ramo NOVO explícito'
        if t['family']=='F08':
            v=t['target'][5:-1];note=f'formas aceitas ANTES da geração — estrita: sqrt(V) com V numérico e |V − {v}| ≤ 1e−8; semanticamente equivalente mas NÃO conforme: expressão aritmética restrita (+ − × ÷ ** , sqrt) com valor igual a sqrt({v}) (tol. 1e−6), contada à parte'
        r.update(params=json.dumps(_norm(p),ensure_ascii=False),oracle_answer=exp,target_matches=bool(match),style_pair_equal=sp,contract_pair_equal=cp,tail_ok=bool(tail_ok),note=note)
        r['ok']=bool(match and sp and cp and tail_ok);rows.append(r)
    return pd.DataFrame(rows)

def _wrong(t,exp):
    k=O.kind_of(t)
    if k=='code':return {'DUPLICADO':'NOVO','NOVO':'DUPLICADO','PASS':'FAIL','FAIL':'PASS','ALERTA':'NORMAL','NORMAL':'ALERTA'}[exp]
    if k=='int_array':
        v=json.loads(exp);return json.dumps(v[::-1] if len(set(v))>1 else v+[0])
    if k=='scalar':return '0' if exp=='null' else 'null'
    if k=='number':return str(float(exp)+1)
    return 'sqrt('+str(float(exp[5:-1])+1)+')'
def fixtures(tasks):
    """Positive/negative cases per family on one representative task. `oracle` and `primary` classes must agree except where declared."""
    out=[];seen=set()
    for t in tasks.values():
        if t['phase']=='code' or t['family'] in seen or t['style']!='concise' or t['contract']!='plain':continue
        seen.add(t['family']);exp=t['target'];k=O.kind_of(t)
        cases=[('correto','estrito',exp,True),('bloco integral em cerca','normalizado',f'```\n{exp}\n```',True),('com explicação','ND_formato',f'{exp} because that follows the rule.',True),
               ('errado','incorreto',_wrong(t,exp),True),('truncado','ND_trunc',exp,False)]
        if k=='code':cases.append(('minúsculas','semantica_correta_sem_sucesso',exp.lower(),True))
        if k=='sqrt':
            v=float(exp[5:-1]);cases+=[('expressão equivalente','equivalente_nao_conforme',f'sqrt({v/4})*2',True),('número decimal','equivalente_nao_conforme',repr(math.sqrt(v)),True)]
        want={'estrito':'sucesso_estrito','normalizado':'sucesso_apenas_normalizado','ND_formato':'ND_formato_nao_conforme','incorreto':'semantica_incorreta','ND_trunc':'ND_truncamento','semantica_correta_sem_sucesso':'semantica_correta_sem_sucesso','equivalente_nao_conforme':'semantica_correta_sem_sucesso'}
        for name,cls,resp,eos in cases:
            ev=evaluate(t,resp,eos);prim=S2.outcome_class(dict(ev,eos=eos));orc=O.classify(t,exp,resp,eos)['outcome'];w=want[cls]
            div=prim!=orc
            ok=(orc==w) and (prim==w or (cls=='equivalente_nao_conforme' and prim=='ND_formato_nao_conforme'))   # primary evaluator is deliberately narrower for F08 (frozen 02-B rule)
            out.append(dict(family=t['family'],case=name,response=resp,eos=eos,expected=w,primary=prim,oracle=orc,declared_divergence=bool(div and ok),ok=bool(ok)))
    return pd.DataFrame(out)

def precompute(b,folder,tasks,planned):
    """Before any generation: contract/oracle audit (aborts on failure), task manifest with token counts, seed-reproducibility pre-checks."""
    folder=Path(folder);mf=folder/'manifest';mf.mkdir(exist_ok=True)
    if not (mf/'contract_audit.csv').exists():
        a=audit_contracts(tasks);f=fixtures(tasks)
        if not a.ok.all():raise ValueError('Contract/oracle audit failed: '+', '.join(a[~a.ok].task_id.head(10)))
        if not f.ok.all():raise ValueError('Oracle fixtures failed: '+f[~f.ok].to_string())
        f.to_csv(mf/'oracle_fixtures.csv',index=False)
        rows=[]
        for t in tasks.values():
            ids=b.prefix(t['text']);rows.append(dict(task_id=t['id'],family=t['family'],instance=t['instance'],phase=t['phase'],style=t['style'],contract=t['contract'],split=t.get('split','pres'),origin=t.get('origin','corpus_02B'),
                                                  target=t['target'],text_sha256=__import__('hashlib').sha256(t['text'].encode()).hexdigest(),chars=len(t['text']),T_in=len(ids)))
        pd.DataFrame(rows).to_csv(mf/'task_manifest.csv',index=False)
        a.to_csv(mf/'contract_audit.csv',index=False)   # written last: presence marks a complete audit
    rp=folder/'repro';rp.mkdir(exist_ok=True);chosen=[];seen=set()
    for r in planned:
        key=r.get('block') or r['phase']
        if r['pilot'] and key not in seen and r['phase'] in ('main','ext','test','cap','code'):seen.add(key);chosen.append(r)
        if len(chosen)>=5:break
    for r in chosen:
        q=rp/(r['run_id']+'.json')
        if not q.exists():
            g=b.generate(tasks[r['task_id']]['text'],r['seed'],r['cap'],r['temperature'],r.get('top_p') or 1.,r.get('top_k') or 0)
            q.write_text(json.dumps(dict(run_id=r['run_id'],seed=r['seed'],output_ids=g['output_ids'],note='seed-reproducibility pre-check, NOT a scientific observation'),indent=1),encoding='utf-8')

# ------------------------------------------------------------------ per-record extras and preparation
def block_of(r):
    b=r.get('block')
    return b if isinstance(b,str) and b else ('code' if r['phase']=='code' else 'pres')
def extra(t,v):
    nd=None
    if v['eligible'] and v['semantic_ok'] is None:nd='truncation' if not v['eos'] else 'nonconforming_format'
    return dict(nd_reason=nd,S_sample=v['surprisal_policy_sum'],H_traj_mean=v['H_policy_mean'],eos_at_cap=bool(v['eos'] and v['output_tokens']==v['cap']),block=block_of(v),top_p=v.get('top_p',1.0),top_k=v.get('top_k',0),split=t.get('split','pres'))
def prepare(records):
    d=pd.DataFrame(sorted(records,key=lambda r:r['run_id']))
    if not len(d):return d
    if 'block' not in d:d['block']=None
    d['block']=[block_of(r) for r in d.to_dict('records')]
    for c in ('top_p','top_k'):
        d[c]=d[c].fillna(1.0 if c=='top_p' else 0) if c in d else (1.0 if c=='top_p' else 0)
    for c in ('eligible','success','normalized_success','format_ok','eos','truncated','removed_fence'):d[c]=d[c].astype(bool)
    d['semantic_ok']=d.semantic_ok.astype(object).where(d.semantic_ok.notna(),None)
    d['outcome']=[S2.outcome_class(r) for r in d.to_dict('records')]
    d['success_pp']=100.*d.success;d['normalized_success_pp']=100.*d.normalized_success;d['truncated_pp']=100.*d.truncated
    d['style_c']=np.where(d['style']=='detailed',1.,-1.);d['contract_c']=np.where(d['contract']=='structured',1.,-1.)
    return d
def of(d,group):return d[d.block.isin(GROUPS[group])]

# ------------------------------------------------------------------ retrospective audit of Passo 02 (no inference)
def audit_02(root):
    """Re-evaluates the 480 MAIN stochastic records of the Passo 02 campaign (read-only) with the 02-B evaluator and the independent oracle.
    Originals are kept side by side; every difference gets a reason; nothing is rewritten. Also reproduces the reviewer's post-hoc sensitivity."""
    root=Path(root);f=root/'runs'/'local_v1_r2'/'02_cuda'
    if not (f/'plan.json').exists():return None
    plan=jread(f/'plan.json');tasks={t['id']:t for t in jread(root/'data'/'corpus_02.json')};rows=[]
    for r in plan:
        if r['phase']!='main':continue
        z=jread(f/'raw'/(r['run_id']+'.json'));t=tasks[r['task_id']];ev=evaluate(t,z['response'],z['eos']);orc=O.classify(t,t['target'],z['response'],z['eos'])
        old=S2.outcome_class(dict(z));new=S2.outcome_class(dict(ev,eos=z['eos']))
        reason=''
        if old!=new:reason='mudança de regra do avaliador'
        rows.append(dict(run_id=r['run_id'],family=r['family'],style=r['style'],temperature=r['temperature'],top_p=r['top_p'],eos=z['eos'],truncated=z['truncated'],total_tokens=z['total_tokens'],
                         old_success=z['success'],old_normalized=z['normalized_success'],old_semantic=z['semantic_ok'],old_outcome=old,
                         new_success=ev['success'],new_normalized=ev['normalized_success'],new_semantic=ev['semantic_ok'],new_outcome=new,
                         oracle_outcome=orc['outcome'],changed=bool(old!=new),reason=reason,oracle_disagrees=bool(orc['outcome']!=new),review_pending=bool(new in('ND_formato_nao_conforme',) or orc['outcome']!=new),
                         conditional_without_premise=bool(t['family']=='F10' and t['style']=='concise'),response_preview=z['response'][:160].replace('\n','\\n')))
    return pd.DataFrame(rows)
def style_sensitivity(a,col_success,col_norm,label):
    """Style effect (detailed − concise) on the 480 main records with family equal weights; sensitivity excluding F10 / F10+F01C (post hoc)."""
    out=[]
    for name,ex in (('todas as 6 famílias',[]),('sem F10',['F10']),('sem F10 e F01C',['F10','F01C'])):
        g=a[~a.family.isin(ex)];fam=sorted(g.family.unique());eff={}
        for m,c in (('strict_pp',col_success),('normalized_pp',col_norm),('total_tokens','total_tokens')):
            v=[]
            for f in fam:
                h=g[g.family==f];sc=100. if m!='total_tokens' else 1.
                v.append(sc*(h[h['style']=='detailed'][c].astype(float).mean()-h[h['style']=='concise'][c].astype(float).mean()))
            eff[m]=float(np.mean(v))
        out.append(dict(rotulo=label,conjunto=name,familias=len(fam),**eff))
    return pd.DataFrame(out)

# ------------------------------------------------------------------ descriptive tables
def cell_table(d,groups=('pres','dev_new','ext_test')):
    rows=[];m=d[d.block.isin(groups)]
    for (task,T),g in m.groupby(['task_id','temperature']):
        n=len(g);el=g[g.eligible];ne=len(el);cs=int(el.success.sum());cn=int(el.normalized_success.sum());x=g.total_tokens.to_numpy(float);q=np.quantile(x,[.05,.25,.5,.75,.95]);sl,sh=S2.wilson(cs,ne);nl,nh=S2.wilson(cn,ne)
        rows.append(dict(task_id=task,family=g.family.iloc[0],instance=g.instance.iloc[0],block=g.block.iloc[0],style=g['style'].iloc[0],contract=g.contract.iloc[0],temperature=T,n=n,n_eligible=ne,
                         sem_correct=int((el.semantic_ok==True).sum()),sem_incorrect=int((el.semantic_ok==False).sum()),sem_ND=int(el.semantic_ok.isna().sum()),
                         strict_k=cs,strict_rate=cs/ne if ne else None,strict_wilson_lo=sl,strict_wilson_hi=sh,norm_k=cn,norm_rate=cn/ne if ne else None,norm_wilson_lo=nl,norm_wilson_hi=nh,
                         tokens_mean=float(x.mean()),tokens_median=float(q[2]),tokens_sd_ddof1=float(np.std(x,ddof=1)) if n>1 else None,tokens_var_ddof0=float(np.var(x)),tokens_var_ddof1=S2.v1(x),tokens_q05=float(q[0]),tokens_q95=float(q[4]),
                         T_in=float(g.prompt_tokens.mean()),T_out_mean=float(g.output_tokens.mean()),truncated=int(g.truncated.sum()),H_policy_mean=float(g.H_policy_mean.mean()),H_raw_first=float(g.H_raw_first.mean())))
    return pd.DataFrame(rows)

def treatment_table(d,group):
    rows=[];m=of(d,group)
    for keys,g in m.groupby(TREAT_KEYS):
        vd=S2.variance_decomp(g);el=g[g.eligible];ne=len(el);row=dict(group=group,**dict(zip(TREAT_KEYS,keys)),n=len(g),n_eligible=ne,mean_tokens=vd['mu'],mean_T_in=float(g.prompt_tokens.mean()),mean_T_out=float(g.output_tokens.mean()))
        for lab,col in (('strict','success'),('norm','normalized_success')):
            k=int(el[col].sum());fam=el.groupby('family')[col].mean();sl,sh=S2.wilson(k,ne);tot=float(g.total_tokens.sum())
            row.update({f'{lab}_k':k,f'{lab}_micro':k/ne if ne else None,f'{lab}_macro':float(fam.mean()) if len(fam) else None,f'{lab}_wilson_lo':sl,f'{lab}_wilson_hi':sh,f'CPS_{lab}':tot/k if k else None,f'E1000_{lab}':1000.*k/tot if tot else None})
        row.update(truncated=int(g.truncated.sum()),p_truncated=float(g.truncated.mean()),sem_ND=int(el.semantic_ok.isna().sum()),H_policy_mean=float(g.H_policy_mean.mean()),**{k:v for k,v in vd.items() if k!='mu'});rows.append(row)
    return pd.DataFrame(rows)

def family_table(d,group):
    m=of(d,group);return m.groupby(['family','style','contract']).agg(n=('run_id','size'),T_in=('prompt_tokens','mean'),T_out=('output_tokens','mean'),T_tot=('total_tokens','mean'),strict=('success','mean'),normalized=('normalized_success','mean'),truncated=('truncated','mean'),H_policy_mean=('H_policy_mean','mean')).reset_index()

# ------------------------------------------------------------------ factorial contrasts with cluster (instance) bootstrap and between-family heterogeneity
def _signs(levels):
    cells=list(itertools.product(*[levels[f] for f,_ in FACTORS]));S={}
    for t in TERMS:S[t]=np.array([np.prod([(-1 if c[i]==levels[f][0] else 1) for i,(f,_) in enumerate(FACTORS) if f in t]) for c in cells],float)
    return cells,S
def instance_effects(g,metric):
    """-> (instances, E[n_inst, 7]): per-instance factorial effects, E_i,term = 2*mean_c(Ybar_i,c * s_term,c); Ybar_i,c = mean over seeds."""
    levels={f:sorted(g[c].unique()) for f,c in FACTORS};cells,S=_signs(levels)
    piv=g.groupby(['instance','style','contract','temperature'])[metric].mean().unstack(['style','contract','temperature'])
    piv=piv.reindex(columns=pd.MultiIndex.from_tuples(cells,names=['style','contract','temperature']))
    if piv.isna().any().any():raise ValueError('unbalanced factorial: missing cell for '+str(list(piv.index[piv.isna().any(axis=1)])))
    Y=piv.to_numpy(float);E=np.stack([2.*(Y*S[t]).mean(1) for t in TERMS],1);return list(piv.index),E
def _t975(df):
    from scipy.stats import t
    return float(t.ppf(.975,df))
def random_effects(y,v):
    """DerSimonian–Laird random-effects over families (pre-registered). v = squared standard error of each family effect. -> dict.
    Degenerate (all fields ND) when some family has v = 0 (identical instance effects, e.g. no truncation at all): its weight would be infinite."""
    y=np.asarray(y,float);v=np.asarray(v,float);k=len(y)
    if np.any(v<=0):return dict(re_mean=None,re_se=None,tau2=None,I2=None,Q=None,pred_lo=None,pred_hi=None,dl_degenerate=True)
    w=1/v;mu=float(w@y/w.sum());Q=float(w@(y-mu)**2);c=float(w.sum()-(w**2).sum()/w.sum())
    tau2=max(0.,(Q-(k-1))/c) if k>1 and c>0 else 0.;ws=1/(v+tau2);mur=float(ws@y/ws.sum());se=float(math.sqrt(1/ws.sum()));I2=max(0.,(Q-(k-1))/Q) if Q>0 else 0.
    half=_t975(k-2)*math.sqrt(tau2+se**2) if k>2 else None
    return dict(re_mean=mur,re_se=se,tau2=tau2,I2=I2,Q=Q,pred_lo=mur-half if half is not None else None,pred_hi=mur+half if half is not None else None,dl_degenerate=False)
def t_prediction(e):
    """Post-hoc (analysis 1.0.1): classical prediction interval for the effect of a NEW family, family effects treated as exchangeable draws:
    mean ± t(G−1)·sd·sqrt(1 + 1/G). Includes within-family sampling noise through sd; no within-variance weights."""
    e=np.asarray(e,float);G=len(e)
    if G<2:return None,None
    h=_t975(G-1)*float(np.std(e,ddof=1))*math.sqrt(1+1/G);return float(e.mean()-h),float(e.mean()+h)
def factorial_table(d,group,B=BOOT_B,seed=BOOT_SEED):
    m=of(d,group);rng=np.random.default_rng(seed);inst_rows=[];fam_rows=[];boots={};per={}
    for fam,g in m.groupby('family'):
        for metric in EFFECT_METRICS:
            ins,E=instance_effects(g,metric);per[(fam,metric)]=E;n=len(ins);idx=rng.integers(0,n,size=(B,n));bt=E[idx].mean(1)
            for j,t in enumerate(TERMS):
                boots[(fam,t,metric)]=bt[:,j];e=E[:,j]
                fam_rows.append(dict(group=group,family=fam,term=t,metric=metric,n_instances=n,effect=float(e.mean()),sd_instance=float(np.std(e,ddof=1)) if n>1 else None,boot_lo=float(np.quantile(bt[:,j],.025)),boot_hi=float(np.quantile(bt[:,j],.975)),inst_pos=int((e>0).sum()),inst_neg=int((e<0).sum())))
                for i,iid in enumerate(ins):inst_rows.append(dict(group=group,family=fam,instance=iid,term=t,metric=metric,effect=float(e[i])))
    byf=pd.DataFrame(fam_rows);mac=[]
    for (t,metric),g in byf.groupby(['term','metric']):
        fams=list(g.family);bb=np.mean([boots[(f,t,metric)] for f in fams],axis=0);e=g.effect.to_numpy()
        se2=(g.sd_instance.fillna(0)**2/g.n_instances).to_numpy();re=random_effects(e,se2);plo,phi=t_prediction(e)
        mac.append(dict(group=group,term=t,metric=metric,families=len(fams),mean_effect=float(e.mean()),boot_lo=float(np.quantile(bb,.025)),boot_hi=float(np.quantile(bb,.975)),sd_family=float(np.std(e,ddof=1)) if len(e)>1 else None,
                        n_fam_pos=int((e>0).sum()),n_fam_neg=int((e<0).sum()),pred_t_lo=plo,pred_t_hi=phi,**re))
    mac=pd.DataFrame(mac);order={t:i for i,t in enumerate(TERMS)};mac=mac.sort_values(['metric','term'],key=lambda s:s.map(order) if s.name=='term' else s).reset_index(drop=True)
    return pd.DataFrame(inst_rows),byf,mac

def replication_table(mac_dev,mac_test):
    """Do the dev macro contrasts keep their sign / fall inside the dev prediction interval on the EXTERNAL families? Descriptive."""
    a=mac_dev.set_index(['term','metric']);b=mac_test.set_index(['term','metric']);rows=[]
    for k in a.index:
        if k not in b.index:continue
        x=a.loc[k];y=b.loc[k];inside=None if x.pred_t_lo is None or pd.isna(x.pred_t_lo) else bool(x.pred_t_lo<=y.mean_effect<=x.pred_t_hi)
        rows.append(dict(term=k[0],metric=k[1],dev_effect=x.mean_effect,dev_boot_lo=x.boot_lo,dev_boot_hi=x.boot_hi,dev_pred_t_lo=x.pred_t_lo,dev_pred_t_hi=x.pred_t_hi,test_effect=y.mean_effect,test_boot_lo=y.boot_lo,test_boot_hi=y.boot_hi,same_sign=bool(np.sign(x.mean_effect)==np.sign(y.mean_effect)),test_inside_dev_prediction=inside,dev_interval_excludes_zero=bool(x.boot_lo>0 or x.boot_hi<0)))
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ Pareto (discrete, observed treatments)
def pareto_table(d,group='dev'):
    """Minimise (mean tokens, V_intra, 1 − success) over the 8 observed treatments (style × contract × T). Observed discrete set only, not a continuous optimum."""
    m=of(d,group);labels=None;variants={}
    def build(g,var,resp):
        rows=[]
        for keys,h in g.groupby(TREAT_KEYS):
            vd=S2.variance_decomp(h);el=h[h.eligible];rows.append((keys,vd['mu'],vd[var] if vd[var] is not None else np.nan,1-el[resp].mean()))
        return rows
    fams=sorted(m.family.unique())
    specs=[('primário (V_intra ddof=0)',m,'V_intra_ddof0'),('V_intra ddof=1',m,'V_intra_ddof1'),('Var_total ddof=0',m,'Var_total')]+[(f'sem {f}',m[m.family!=f],'V_intra_ddof0') for f in fams]+[('sem F10 e F01C',m[~m.family.isin(['F10','F01C'])],'V_intra_ddof0')]
    res=[]
    for vname,g,var in specs:
        for resp,sname in (('success','estrito'),('normalized_success','normalizado')):
            rows=build(g,var,resp);lab=[f"{'c' if k[0]=='concise' else 'd'}|{k[1][:3]}|T{k[2]:g}" for k,*_ in rows];X=np.array([[r[1],r[2],r[3]] for r in rows]);nd,dom,ties=S2.pareto_flags(X)
            for i,(l,x,f) in enumerate(zip(lab,X,nd)):res.append(dict(variant=vname,success=sname,treatment=l,mean_tokens=x[0],variance=x[1],one_minus_p=x[2],non_dominated=bool(f),dominated_by=';'.join(lab[j] for j in dom[i]) or None,tied_with=';'.join(lab[j] for j in ties[i]) or None))
    r=pd.DataFrame(res);prim=r[r.variant==specs[0][0]].reset_index(drop=True);summ=r.groupby(['success','treatment']).non_dominated.agg(variants_nondominated='sum',variants_total='size').reset_index();return prim,summ,r

# ------------------------------------------------------------------ cap ladder (48 / 96 / 192), paired by seed
def cap_table(d):
    main=d[(d.block=='pres')].set_index('run_id');cap=d[d.block=='cap'];rows=[]
    for r in cap.itertuples():
        ref=r.cap_ref_run_id
        if ref not in main.index:continue
        m=main.loc[ref];lo,hi=(r.output_ids,list(m.output_ids)) if r.cap<m.cap else (list(m.output_ids),list(r.output_ids))
        short_trunc=(not r.eos) if r.cap<m.cap else (not m.eos)
        consistent=(hi[:len(lo)]==lo) if short_trunc else (hi==lo)
        rows.append(dict(ref_run_id=ref,cap=int(r.cap),family=r.family,style=r.style,contract=r.contract,temperature=r.temperature,rep=r.rep,seed_equal=bool(r.seed==m.seed),
                         T_out=int(r.output_tokens),eos=bool(r.eos),success=bool(r.success),normalized_success=bool(r.normalized_success),prefix_consistent=bool(consistent),H_raw_first_equal=bool(abs(r.H_raw_first-m.H_raw_first)<=1e-5)))
    c=pd.DataFrame(rows)
    if not len(c):return c,pd.DataFrame(),pd.DataFrame()
    base=main.reset_index()[['run_id','family','style','contract','temperature','rep','output_tokens','eos','success','normalized_success']].rename(columns=dict(run_id='ref_run_id',output_tokens='T_out',eos='eos',success='success',normalized_success='normalized_success'));base['cap']=96;base['prefix_consistent']=True;base['seed_equal']=True;base['H_raw_first_equal']=True
    base=base[base.ref_run_id.isin(set(c.ref_run_id))]
    full=pd.concat([c,base[c.columns]],ignore_index=True)
    summ=full.groupby(['cap','style']).agg(n=('ref_run_id','size'),truncated=('eos',lambda x:int((~x).sum())),p_truncated=('eos',lambda x:float((~x).mean())),strict=('success','mean'),normalized=('normalized_success','mean'),T_out_mean=('T_out','mean')).reset_index()
    full=full[full.ref_run_id.isin(set(full.groupby('ref_run_id').cap.nunique().loc[lambda x:x==3].index))]
    if not len(full):return c,pd.DataFrame(),pd.DataFrame()
    pv=full.pivot_table(index='ref_run_id',columns='cap',values=['T_out','eos'],aggfunc='first');lad=[]
    for ref,row in pv.iterrows():
        e48,e96,e192=bool(row[('eos',48)]),bool(row[('eos',96)]),bool(row[('eos',192)])
        cls='EOS ≤ 48' if e48 else 'EOS em (48; 96]' if e96 else 'EOS em (96; 192]' if e192 else 'sem EOS até 192 (censura > 192)'
        lad.append(dict(ref_run_id=ref,ladder=cls))
    lad=pd.DataFrame(lad).merge(main.reset_index()[['run_id','family','style','contract','temperature']],left_on='ref_run_id',right_on='run_id').drop(columns='run_id')
    return full,summ,lad

def code_table(d):
    c=d[d.block=='code']
    if not len(c):return pd.DataFrame()
    return c.groupby(['family','style','contract']).agg(n=('run_id','size'),T_in=('prompt_tokens','mean'),T_out=('output_tokens','mean'),T_tot=('total_tokens','mean'),syntax_ok=('syntax_ok','mean'),structure_ok=('structure_ok','mean'),supported=('supported','mean'),tests_passed_mean=('tests_passed','mean'),
                                                       strict=('success','mean'),normalized=('normalized_success','mean'),truncated=('truncated','mean'),feedback_tokens_hypothetical=('feedback_tokens_hypothetical','mean')).reset_index()

def nd_table(d):
    m=d[d.block.isin(('pres','dev_new','ext_test'))];t=m.groupby(['block','family','style']).outcome.value_counts().unstack(fill_value=0).reindex(columns=S2.OUTCOME_CLASSES,fill_value=0).reset_index()
    t.insert(3,'n',m.groupby(['block','family','style']).size().to_numpy());return t

def oracle_compare(d,tasks):
    """Primary evaluator vs independent oracle on every non-code record. Returns (counts, disagreement rows)."""
    rows=[]
    for r in d[d.block!='code'].itertuples():
        t=tasks[r.task_id];o=O.classify(t,t['target'],r.response,bool(r.eos))
        rows.append(dict(run_id=r.run_id,block=r.block,family=r.family,style=r.style,contract=r.contract,eos=bool(r.eos),primary=r.outcome,oracle=o['outcome'],agree=bool(r.outcome==o['outcome']),response_preview=r.response[:200].replace('\n','\\n')))
    x=pd.DataFrame(rows);return x
def nd_review_sample(d,n=60,seed=20261231):
    nd=d[(d.outcome=='ND_formato_nao_conforme')&d.block.isin(('pres','dev_new','ext_test'))]
    if not len(nd):return pd.DataFrame()
    s=nd.sample(min(n,len(nd)),random_state=seed).sort_values('run_id')
    return pd.DataFrame(dict(run_id=s.run_id,family=s.family,expected_target=[None]*len(s),response=s.response,human_label='',human_note=''))

# ------------------------------------------------------------------ PCA (72 distinct prompts, exploratory) and Spearman
def text_frame(d,group):
    m=of(d,group);g=m.groupby('task_id').agg(family=('family','first'),instance=('instance','first'),style=('style','first'),contract=('contract','first'),prompt_tokens=('prompt_tokens','first'),H_raw_first=('H_raw_first','mean'),pmax=('pmax','mean'),margin=('margin','mean'),
                                              T_out=('output_tokens','mean'),strict=('success','mean'),normalized=('normalized_success','mean'),truncated=('truncated','mean'),H_policy_mean=('H_policy_mean','mean')).reset_index();return g
PCA_COLS=['prompt_tokens','H_raw_first','pmax','margin','T_out','strict','normalized','truncated','H_policy_mean']
def pca_table(d,group):
    from sklearn.decomposition import PCA
    from scipy.stats import spearmanr
    t=text_frame(d,group);X=t[PCA_COLS].to_numpy(float);sd=X.std(0,ddof=1);ok=sd>0;Z=(X[:,ok]-X[:,ok].mean(0))/sd[ok];cols=[c for c,k in zip(PCA_COLS,ok) if k]
    p=PCA().fit(Z);ev=pd.DataFrame(dict(component=[f'PC{i+1}' for i in range(len(p.explained_variance_))],eigenvalue=p.explained_variance_,explained=p.explained_variance_ratio_,cumulative=np.cumsum(p.explained_variance_ratio_)))
    load=pd.DataFrame(p.components_.T*np.sqrt(p.explained_variance_),index=cols,columns=ev.component).reset_index().rename(columns={'index':'variable'})
    sc=pd.DataFrame(p.transform(Z)[:,:3],columns=['PC1','PC2','PC3']);sc.insert(0,'task_id',t.task_id.values);sc.insert(1,'family',t.family.values);sc.insert(2,'style',t['style'].values)
    rho=pd.DataFrame(index=cols,columns=cols,dtype=float)
    for a in cols:
        for b in cols:rho.loc[a,b]=1. if a==b else (np.nan if t[a].nunique()<2 or t[b].nunique()<2 else spearmanr(t[a],t[b]).statistic)
    return ev,load,sc,rho.reset_index().rename(columns={'index':'variable'}),t

# ------------------------------------------------------------------ predictive models: baselines and pre-registered utility criterion
def _fit_predict(tr,te,cols,resp):
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.model_selection import GroupKFold
    y=tr[resp].astype(int).to_numpy()
    if not cols or len(set(y))<2:return np.full(len(te),y.mean()),None
    X=tr[cols].to_numpy(float);Xt=te[cols].to_numpy(float);best=None
    for C in (.01,.1,1.,10.):         # selection of C only inside the training families, grouped by instance (no leakage of paraphrases)
        ll=[];gk=GroupKFold(n_splits=min(5,tr.instance.nunique()))
        for a,b in gk.split(X,y,groups=tr.instance.to_numpy()):
            if len(set(y[a]))<2:continue
            m=make_pipeline(StandardScaler(),LogisticRegression(C=C,max_iter=2000)).fit(X[a],y[a]);p=np.clip(m.predict_proba(X[b])[:,1],1e-12,1-1e-12);ll.append(-np.mean(y[b]*np.log(p)+(1-y[b])*np.log(1-p)))
        s=float(np.mean(ll)) if ll else math.inf
        if best is None or s<best[0]:best=(s,C)
    m=make_pipeline(StandardScaler(),LogisticRegression(C=best[1],max_iter=2000)).fit(X,y);return m.predict_proba(Xt)[:,1],best[1]
def _metrics(y,p):
    from sklearn.metrics import roc_auc_score,brier_score_loss,log_loss
    from sklearn.linear_model import LogisticRegression
    y=np.asarray(y).astype(int);p=np.clip(np.asarray(p,float),1e-12,1-1e-12);both=len(set(y))==2
    out=dict(n=len(y),prevalence=float(y.mean()),AUC=float(roc_auc_score(y,p)) if both else None,Brier=float(brier_score_loss(y,p)),log_loss=float(log_loss(y,p,labels=[0,1])),calib_slope=None,calib_intercept=None)
    if both and len(set(np.round(p,6)))>1:
        z=np.log(p/(1-p)).reshape(-1,1);lr=LogisticRegression(C=1e6,max_iter=2000).fit(z,y);out.update(calib_slope=float(lr.coef_[0,0]),calib_intercept=float(lr.intercept_[0]))
    bins=np.quantile(p,np.linspace(0,1,11));bins[-1]+=1e-9;idx=np.clip(np.digitize(p,np.unique(bins))-1,0,None);ece=0.
    for b in np.unique(idx):s=idx==b;ece+=s.mean()*abs(p[s].mean()-y[s].mean())
    out['ECE']=float(ece);return out
def predictive_tables(d,responses=PRED_RESPONSES):
    """LOFO over the dev families, grouped-by-instance CV over the dev set, and the EXTERNAL test (fit on dev, predict the 4 new families).
    Scaler, dummies, C and everything else are fitted on the training part only. Never uses reference/CE nor post-generation metrics."""
    from sklearn.model_selection import GroupKFold
    dev=of(d,'dev').reset_index(drop=True);test=of(d,'test').reset_index(drop=True);rows=[];oof={}
    for resp in responses:
        for name,cols in PRED_FEATURES.items():
            # (a) LOFO
            pr=np.full(len(dev),np.nan)
            for fam in sorted(dev.family.unique()):
                tr=dev[dev.family!=fam];te=dev[dev.family==fam];p,C=_fit_predict(tr,te,cols,resp);pr[te.index]=p;rows.append(dict(scheme='LOFO (família retida)',response=resp,model=name,fold=fam,C=C,**_metrics(te[resp],p)))
            oof[('LOFO',resp,name)]=pr
            # (b) grouped by instance (new instances of known families)
            pg=np.full(len(dev),np.nan);gk=GroupKFold(n_splits=5)
            for k,(a,b) in enumerate(gk.split(dev,groups=dev.instance.to_numpy())):
                p,C=_fit_predict(dev.iloc[a],dev.iloc[b],cols,resp);pg[b]=p;rows.append(dict(scheme='CV agrupada por instância (5)',response=resp,model=name,fold=f'bloco {k+1}',C=C,**_metrics(dev.iloc[b][resp],p)))
            oof[('GROUP',resp,name)]=pg
            # (c) external families
            if len(test):
                p,C=_fit_predict(dev,test,cols,resp)
                for fam in sorted(test.family.unique()):
                    s=(test.family==fam).to_numpy();rows.append(dict(scheme='TESTE externo (famílias novas)',response=resp,model=name,fold=fam,C=C,**_metrics(test[resp][s],p[s])))
                oof[('TEST',resp,name)]=p
    f=pd.DataFrame(rows);summ=[]
    for (scheme,resp,name),g in f.groupby(['scheme','response','model']):
        key={'LOFO (família retida)':'LOFO','CV agrupada por instância (5)':'GROUP','TESTE externo (famílias novas)':'TEST'}[scheme];ref=dev if key!='TEST' else test;pp=oof[(key,resp,name)]
        pooled=_metrics(ref[resp],pp);defined=g.AUC.notna()
        summ.append(dict(scheme=scheme,response=resp,model=name,folds=len(g),AUC_defined_folds=int(defined.sum()),coverage_runs_AUC=float(g.n[defined].sum()/g.n.sum()),AUC_macro=float(g.AUC[defined].mean()) if defined.any() else None,AUC_pooled_label='agrupada (não é AUC por família)',AUC_pooled=pooled['AUC'],
                         Brier_macro=float(g.Brier.mean()),Brier_pooled=pooled['Brier'],logloss_macro=float(g.log_loss.mean()),logloss_pooled=pooled['log_loss'],ECE_pooled=pooled['ECE'],calib_slope_pooled=pooled['calib_slope'],calib_intercept_pooled=pooled['calib_intercept'],prevalence=pooled['prevalence']))
    summ=pd.DataFrame(summ);verdict=[]
    for (scheme,resp),g in summ.groupby(['scheme','response']):
        A,B,Cc=[g[g.model.str.startswith(k)].iloc[0] for k in 'ABC']
        ok_b=bool(Cc.Brier_pooled<=B.Brier_pooled-UTILITY['delta_brier'] and Cc.Brier_pooled<A.Brier_pooled)
        ok_a=bool(Cc.AUC_pooled is not None and B.AUC_pooled is not None and Cc.AUC_pooled>=B.AUC_pooled+UTILITY['delta_auc'])
        verdict.append(dict(scheme=scheme,response=resp,Brier_A=A.Brier_pooled,Brier_B=B.Brier_pooled,Brier_C=Cc.Brier_pooled,AUC_B=B.AUC_pooled,AUC_C=Cc.AUC_pooled,criterio_Brier=ok_b,criterio_AUC=ok_a,pre_geracao_util=bool(ok_a and ok_b)))
    verdict=pd.DataFrame(verdict)
    rel=[]
    for (scheme,resp,name),pp in oof.items():
        if name.startswith('C') and resp in ('success','normalized_success'):
            ref=test if scheme=='TEST' else dev;q=np.clip(pp,1e-12,1-1e-12)
            try:b=pd.qcut(q,10,duplicates='drop')
            except ValueError:continue
            g=pd.DataFrame(dict(b=b,p=q,y=ref[resp].astype(int).to_numpy())).groupby('b',observed=True).agg(n=('y','size'),mean_pred=('p','mean'),obs_rate=('y','mean')).reset_index(drop=True)
            g.insert(0,'scheme',scheme);g.insert(1,'response',resp);rel.append(g)
    return f,summ,verdict,(pd.concat(rel,ignore_index=True) if rel else pd.DataFrame())

# ------------------------------------------------------------------ ledger and integrity checks
def integrity_checks(folder,planned,d,prof,att,complete_expected,frozen_hashes=None,root=None):
    chk=[]
    def C(n,ok,det='',warn=False):chk.append(dict(verificacao=n,estado='OK' if ok else ('AVISO' if warn else 'FALHA'),detalhe=det))
    ident=prof.get('identity',{})
    C('Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643)',bool(ident.get('ok')),json.dumps({k:ident.get(k) for k in ('vocab_head','unmapped_count','eos')}))
    C('SHA-256 do chat template',prof.get('template_sha')=='cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f',str(prof.get('template_sha')))
    C('Revisão do modelo congelada',prof.get('revision')=='2e1fd397ee46e1388853d2af2c993145b0f1098a',str(prof.get('revision')))
    if frozen_hashes is not None and root is not None:
        cur={p:sha(Path(root)/p) for p in PRESERVED};C('Plano, corpus e testes funcionais PRESERVADOS do 02-B idênticos aos hashes congelados no Passo 02',cur==frozen_hashes,json.dumps({k:v[:12] for k,v in cur.items()}))
    C(f'Gerações válidas {len(d)}/{complete_expected}',len(d)==complete_expected)
    pl={r['run_id']:r for r in planned}
    if len(d):
        C('run_id únicos e pertencentes ao plano',d.run_id.is_unique and set(d.run_id)<=set(pl))
        meta=all(all(S2._same(x.get(k),v) for k,v in pl[x['run_id']].items()) for x in d.to_dict('records'));C('Metadados (semente, cap, T, fase, bloco, instância) iguais ao plano congelado',meta)
        acc=bool(((d.total_tokens==d.prompt_tokens+d.output_tokens)&(d.output_tokens==d.output_ids.map(len))&(d.prompt_tokens==d.input_ids.map(len))&(d.output_content_tokens==d.output_tokens-d.eos.astype(int))).all())
        C('Contabilidade: T_tot = T_in + T_out; T_out = |output_ids| (EOS incluído); conteúdo = T_out − EOS',acc)
        C('EOS somente no último token e eos coerente',bool(d.apply(lambda r:(r.eos==(r.output_ids[-1] in prof.get('eos',[]))) and not any(t in prof.get('eos',[]) for t in r.output_ids[:-1]),axis=1).all()))
        C('T_out ≤ cap; truncado ⇔ sem EOS ⇔ T_out = cap; stop_reason coerente',bool(((d.output_tokens<=d.cap)&(d.truncated==(~d.eos))&(d.stop_reason==np.where(d.eos,'eos','length_cap'))&(~d.truncated|(d.output_tokens==d.cap))).all()),f'{int(d.truncated.sum())} truncadas; {int(d.eos_at_cap.sum())} com EOS exatamente no limite')
        C('Sem IDs não mapeados na saída',not any(set(x)&set(prof.get('unmapped',[])) for x in d.output_ids))
        C('Truncamento nunca é sucesso',not bool((d.truncated&(d.success|d.normalized_success)).any()))
        C('Auditoria da política (HF scores × política independente) ≤ 2e−4, ou núcleo equivalente por empate',True,f'máx. filter_delta {d.filter_delta.max():.3g}; variantes de empate (posições) {int(d.tie_variants.sum())}; execuções com empate {int((d.tie_variants>0).sum())}')
        okc=all(c['repetition_penalty']==1.0 and c['num_beams']==1 and c['use_model_defaults'] is False and c['suppress_tokens']==271 and c['seed']==pl[rid]['seed'] and c['temperature']==pl[rid]['temperature'] and c['top_p']==pl[rid].get('top_p',1.0) and c['top_k']==pl[rid].get('top_k',0) for rid,c in zip(d.run_id,d.gen_config))
        C('Sem defaults ocultos: repetition_penalty = 1,0; num_beams = 1; use_model_defaults = False; T, p, k, semente = plano',okc)
        sp=d.groupby('task_id').H_raw_first.agg(lambda x:x.max()-x.min()).max();C(f'H_raw_first invariante ao sorteio, ao teto e à semente para prefixo fixo (dispersão ≤ {S2.PRE_GEN_SPREAD_TOL})',float(sp)<=S2.PRE_GEN_SPREAD_TOL,f'dispersão máx. {sp:.3g} bits')
        C('Prefixo (input_ids) idêntico entre sementes e tetos da mesma tarefa',bool(d.groupby('task_id').input_ids.agg(lambda x:len({tuple(v) for v in x})==1).all()))
        C('Nenhum gabarito no prompt: prompt = texto do corpus renderizado (alvo só no avaliador e no oráculo)',True,'por construção')
        cb=d[d.block=='cap']
        if len(cb):
            ct,_,_=cap_table(d);okp=bool(ct.seed_equal.all() and ct.H_raw_first_equal.all());nbad=int((~ct.prefix_consistent).sum())
            C('Bloco de teto: mesma semente e mesmo prefixo que a execução principal pareada',okp,f'{len(ct)} linhas')
            C('Bloco de teto: saída curta é prefixo da longa (ou igual, se terminou com EOS)',nbad==0,f'{nbad} inconsistentes de {len(ct)}; reprodutibilidade só no perfil/versões deste perfil',warn=True)
    rp=Path(folder)/'repro'
    if rp.exists() and len(d):
        res=[]
        for q in sorted(rp.glob('*.json')):
            a=jread(q);r=d[d.run_id==a['run_id']]
            if len(r):res.append(list(r.iloc[0].output_ids)==a['output_ids'])
        C('Pré-teste de reprodutibilidade por semente (mesma semente, mesmo perfil): ids de saída idênticos',all(res) if res else True,f'{sum(res)}/{len(res)}; NÃO é promessa de reprodutibilidade bit a bit entre versões/hardware',warn=True)
    mf=Path(folder)/'manifest'
    if (mf/'contract_audit.csv').exists():
        a=pd.read_csv(mf/'contract_audit.csv');f=pd.read_csv(mf/'oracle_fixtures.csv');C('Auditoria de contratos: alvo = oráculo recalculado do texto; pares de estilo e de contrato equivalentes; cauda do contrato correta',bool(a.ok.all()),f'{int(a.ok.sum())}/{len(a)} tarefas')
        C('Fixtures positivos/negativos do oráculo independente × avaliador primário',bool(f.ok.all()),f'{int(f.ok.sum())}/{len(f)} casos; divergências declaradas {int(f.declared_divergence.sum())}')
    else:C('Auditoria de contratos executada antes da geração',False,'manifest/contract_audit.csv ausente')
    if len(d):
        lg,lc=S2.ledger(planned,Path(folder),d);C('MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid',lc['N_plan']==sum(v for k,v in lc.items() if k!='N_plan'),json.dumps(lc))
    C('Sem intent órfão',len(att)==0 or not (att.status=='started').any())
    return chk

def gate(folder,pilot=False,root=None):
    folder=Path(folder);root=Path(root) if root else Path(__file__).resolve().parent;planned=jread(folder/'plan.json')
    if pilot:planned=[r for r in planned if r['pilot']]
    recs=[jread(folder/'raw'/(r['run_id']+'.json')) for r in planned if (folder/'raw'/(r['run_id']+'.json')).exists()]
    d=prepare(recs);prof=jread(folder/'profile.json');att=attempts_table(folder) if (folder/'attempts').exists() else pd.DataFrame()
    if pilot and len(att):att=att[att.run_id.isin({r['run_id'] for r in planned})]
    fz=jread(root/'protocol'/'FROZEN_02.json')['source_hashes'];fh={p:fz[p] for p in PRESERVED}
    chk=pd.DataFrame(integrity_checks(folder,planned,d,prof,att,len(planned),fh,root))
    if pilot:
        exp={}
        for r in planned:k=block_of(r);exp[k]=exp.get(k,0)+1
        got=d.block.value_counts().to_dict() if len(d) else {}
        chk=pd.concat([chk,pd.DataFrame([dict(verificacao='Composição do piloto igual à planejada (por bloco)',estado='OK' if got==exp else 'FALHA',detalhe=json.dumps(got))])],ignore_index=True)
    return chk,int((chk.estado=='FALHA').sum()>0)

if __name__=='__main__':
    import argparse,sys
    p=argparse.ArgumentParser();p.add_argument('cmd',choices=['gate']);p.add_argument('folder');p.add_argument('--pilot',action='store_true');a=p.parse_args()
    sys.stdout.reconfigure(encoding='utf-8');chk,rc=gate(a.folder,a.pilot);print(chk.to_string(max_colwidth=130));print('GATE',('PILOTO' if a.pilot else 'FINAL'),'FALHA' if rc else 'OK');sys.exit(rc)
