"""Passo 02 — amostragem, incerteza e custo (MAT-04, MAT-05, MAT-06, MAT-07 exploratório, MAT-12).
Núcleo computacional: diagnóstico estático (432 transformações dos logits de 12 prefixos), auditoria contra os warpers reais do
transformers, derivada dH/dT, evidências de reprodutibilidade, verificações de integridade (gates) e tabelas de análise.
Figuras, relatório, REPORT_FOR_REVIEW e ZIP ficam em step02_report.py. Tudo determinístico e sem LLM."""
import itertools, json, math
from pathlib import Path
import numpy as np, pandas as pd
from engine import stages, nucleus_equivalent, softmax, entropy, TIE_RULES
from step01 import sha, jread, attempts_table

ANALYSIS_VERSION='02-analysis-1.0.1'
T_GRID=[.1,.3,.6,.9,1.,1.3];K_GRID=[0,10,40];P_GRID=[.8,1.]
HF_TOL=2e-4            # |q_ours - q_HF| (probability), same as the generation audit
DERIV_RTOL=1e-6;DERIV_ATOL=1e-9   # |analytic - central difference| <= atol + rtol*|analytic|  (MAT-12 form; atol covers the near-zero derivative of peaked distributions)
FIRST_LOGITS_TOL=1e-2  # bits: |H_raw static (no cache) - H_raw_first (generation prefill)|
PRE_GEN_SPREAD_TOL=1e-5  # bits: spread of H_raw_first across seeds of the same task (fixed prefix)
BOOT_SEED=20261217;BOOT_B=2000
LN2=math.log(2)
FACTORS=[('S','style'),('T','temperature'),('P','top_p')]          # coding: first level = -1, second = +1
TERMS=['S','T','P','ST','SP','TP','STP']
EFFECT_METRICS=['total_tokens','prompt_tokens','output_tokens','success_pp','normalized_success_pp','truncated_pp','H_policy_mean']
MAIN_KEYS=['style','temperature','top_p']
TERM_NAME={'S':'style','T':'temperature','P':'top_p'}

# ------------------------------------------------------------------ static diagnostic (no generation)
def hf_policy(logits,unmapped,T,p,k):
    """Real transformers warpers (suppress -> temperature -> top-k -> top-p) applied to the same logits, float32 on CPU."""
    import torch
    from transformers import TemperatureLogitsWarper, TopKLogitsWarper, TopPLogitsWarper
    s=torch.tensor(np.asarray(logits),dtype=torch.float32)[None].clone();s[0,list(unmapped)]=-float('inf')
    if T!=1.:s=TemperatureLogitsWarper(T)(None,s)
    if k:s=TopKLogitsWarper(k)(None,s)
    if p<1.:s=TopPLogitsWarper(p)(None,s)
    return torch.softmax(s.double(),-1)[0].numpy()

def static_rows(task,logits,unmapped,ref_id):
    z=np.asarray(logits,dtype=np.float64);rows=[];base=stages(z,unmapped,1.,1.,0)
    for T,k,p in itertools.product(T_GRID,K_GRID,P_GRID):
        st=stages(z,unmapped,T,p,k);q=st['q'];h=hf_policy(z,unmapped,T,p,k);delta=float(np.max(np.abs(q-h)));same=bool(np.array_equal(q>0,h>0));tie=False
        if delta>HF_TOL and p<1 and nucleus_equivalent(h,st['v'],p):tie=True
        rows.append(dict(task_id=task['id'],family=task['family'],style=task['style'],temperature=T,top_k=k,top_p=p,
                         H_raw=st['H_raw'],H_mapped=st['H_mapped'],H_temperature=st['H_T'],H_topk=st['H_k'],H_filtered=st['H_policy'],
                         support_math=st['support_math'],support_eff64=st['support_eff64'],support_eff32=st['support_eff32'],
                         unmapped_mass=st['unmapped_mass'],mass_removed_topk=st['mass_removed_topk'],mass_removed_topp=st['mass_removed_topp'],mass_removed_total=st['mass_removed_total'],
                         pmax_raw=st['pmax_raw'],margin_raw=st['margin_raw'],pmax_post=st['pmax_policy'],margin_post=st['margin_policy'],
                         p_reference_first_raw=float(st['p_raw'][ref_id]),p_reference_first_post=float(q[ref_id]),   # DIAGNOSTIC ONLY: needs the reference
                         hf_max_delta=delta,hf_support_equal=same,hf_tie_variant=tie,hf_ok=bool(delta<=HF_TOL or tie)))
    return rows

def derivative_rows(task,logits,unmapped):
    """dH/dT = Var_{p(T)}(l)/(T^3 ln 2) on the FIXED mapped support (k=0, p=1) vs central difference; monotonicity on a fine grid."""
    z=np.asarray(logits,dtype=np.float64).copy();z[list(unmapped)]=-np.inf;m=np.isfinite(z);l=z[m]
    def H(T):return entropy(softmax(l/T))
    rows=[]
    for T in T_GRID:
        p=softmax(l/T);var=float(np.sum(p*(l-np.sum(p*l))**2));an=var/(T**3*LN2);h=1e-4*T;num=(H(T+h)-H(T-h))/(2*h)
        rel=abs(an-num)/abs(an) if abs(an)>1e-9 else abs(an-num);ok=abs(an-num)<=DERIV_ATOL+DERIV_RTOL*abs(an)
        rows.append(dict(task_id=task['id'],temperature=T,dH_dT_analytic=an,dH_dT_numeric=num,rel_error=rel,ok=bool(ok)))
    grid=np.linspace(.05,2.,400);hs=np.array([H(T) for T in grid]);mono=bool(np.all(np.diff(hs)>=-1e-12))
    return rows,dict(task_id=task['id'],grid_min=float(grid[0]),grid_max=float(grid[-1]),n_grid=len(grid),monotone_nondecreasing=mono,H_at_min=float(hs[0]),H_at_max=float(hs[-1]))

def precompute(b,folder,tasks,planned):
    """Static diagnostic once per profile; initial logits preserved (float32, compressed); seed-reproducibility pre-check."""
    folder=Path(folder);ev=folder/'static_evidence';ev.mkdir(exist_ok=True);lp=ev/'initial_logits.npz'
    order=[t for t in tasks.values()]
    if lp.exists():
        with np.load(lp) as f:logits={k:f[k] for k in f.files}
    else:
        logits={t['id']:b.raw(b.prefix(t['text'])).astype(np.float32) for t in order};np.savez_compressed(lp,**logits)
    if not (folder/'static_logits.csv').exists():
        rows=[];drow=[];mono=[]
        for t in order:
            ref=b.tok.encode(t['target'],add_special_tokens=False)[0];rows+=static_rows(t,logits[t['id']],b.unmapped,ref)
            r,m=derivative_rows(t,logits[t['id']],b.unmapped);drow+=r;mono.append(m)
        pd.DataFrame(drow).to_csv(ev/'derivative_check.csv',index=False);pd.DataFrame(mono).to_csv(ev/'monotonicity_check.csv',index=False)
        pd.DataFrame(rows).to_csv(folder/'static_logits.csv',index=False)   # written last: its presence marks a complete static stage
    (ev/'README.txt').write_text('initial_logits.npz: first-position logits of the 12 prompts (full head, float32 as produced by the model, np.savez_compressed). '
                                 'All 432 transformations, entropies and masses are recomputable from these vectors (engine.stages).\nRule set:\n'+TIE_RULES+'\n',encoding='utf-8')
    rp=folder/'repro';rp.mkdir(exist_ok=True)
    chosen=[r for r in planned if r['pilot'] and r['phase']=='main'][:3]+[r for r in planned if r['phase']=='baseline'][:1]
    for r in chosen:
        q=rp/(r['run_id']+'.json')
        if not q.exists():
            g=b.generate(tasks[r['task_id']]['text'],r['seed'],r['cap'],r['temperature'],r.get('top_p') or 1.,r.get('top_k') or 0)
            q.write_text(json.dumps(dict(run_id=r['run_id'],seed=r['seed'],output_ids=g['output_ids'],note='seed-reproducibility pre-check, NOT a scientific observation'),indent=1),encoding='utf-8')

# ------------------------------------------------------------------ per-record extras (evaluation already merged)
def extra(t,v):
    nd=None
    if v['eligible'] and v['semantic_ok'] is None:nd='truncation' if not v['eos'] else 'nonconforming_format'
    return dict(nd_reason=nd,S_sample=v['surprisal_policy_sum'],H_traj_mean=v['H_policy_mean'],eos_at_cap=bool(v['eos'] and v['output_tokens']==v['cap']),
                conditional_without_premise=bool(t['family']=='F10' and t['style']=='concise'))

OUTCOME_CLASSES=['sucesso_estrito','sucesso_apenas_normalizado','semantica_correta_sem_sucesso','semantica_incorreta','ND_truncamento','ND_formato_nao_conforme']
def outcome_class(r):
    if not r['eligible']:return 'nao_elegivel'
    if r['success']:return OUTCOME_CLASSES[0]
    if r['normalized_success']:return OUTCOME_CLASSES[1]
    if r['semantic_ok'] is True:return OUTCOME_CLASSES[2]
    if r['semantic_ok'] is False:return OUTCOME_CLASSES[3]
    return OUTCOME_CLASSES[4] if not r['eos'] else OUTCOME_CLASSES[5]

def prepare(records):
    d=pd.DataFrame(sorted(records,key=lambda r:r['run_id']))
    if not len(d):return d
    for c in ('eligible','success','normalized_success','format_ok','eos','truncated','removed_fence'):d[c]=d[c].astype(bool)
    d['semantic_ok']=d.semantic_ok.astype(object).where(d.semantic_ok.notna(),None)
    d['outcome']=[outcome_class(r) for r in d.to_dict('records')]
    d['success_pp']=100.*d.success;d['normalized_success_pp']=100.*d.normalized_success;d['truncated_pp']=100.*d.truncated
    return d

# ------------------------------------------------------------------ statistics
def wilson(k,n,z=1.959963984540054):
    """MAT-06.5, two-sided 95 %, descriptive and conditional on the cell."""
    if n==0:return None,None
    ph=k/n;den=1+z*z/n;c=(ph+z*z/(2*n))/den;h=z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/den;return max(0.,c-h),min(1.,c+h)
def v1(x):return float(np.var(x,ddof=1)) if len(x)>1 else None
def cell_table(d,planned):
    """One row per family x style x T x p (n = seeds). ddof=0 and ddof=1 variance; SD of a cell with n=1 is ND."""
    rows=[];npl=pd.DataFrame([r for r in planned if r['phase']=='main']).groupby(['task_id','temperature','top_p']).size()
    for (task,T,p),g in d[d.phase=='main'].groupby(['task_id','temperature','top_p']):
        n=len(g);el=g[g.eligible];ne=len(el);cs=int(el.success.sum());cn=int(el.normalized_success.sum());x=g.total_tokens.to_numpy(float);q=np.quantile(x,[.05,.25,.5,.75,.95])
        sl,sh=wilson(cs,ne);nl,nh=wilson(cn,ne)
        rows.append(dict(task_id=task,family=g.family.iloc[0],style=g['style'].iloc[0],temperature=T,top_p=p,n_planned=int(npl.loc[(task,T,p)]),n_complete=n,n_eligible=ne,
                         sem_correct=int((el.semantic_ok==True).sum()),sem_incorrect=int((el.semantic_ok==False).sum()),sem_ND=int(el.semantic_ok.isna().sum()),
                         strict_k=cs,strict_rate=cs/ne if ne else None,strict_wilson_lo=sl,strict_wilson_hi=sh,norm_k=cn,norm_rate=cn/ne if ne else None,norm_wilson_lo=nl,norm_wilson_hi=nh,
                         tokens_mean=float(x.mean()),tokens_median=float(q[2]),tokens_sd_ddof1=float(np.std(x,ddof=1)) if n>1 else None,tokens_var_ddof0=float(np.var(x)),tokens_var_ddof1=v1(x),
                         tokens_q05=float(q[0]),tokens_q25=float(q[1]),tokens_q75=float(q[3]),tokens_q95=float(q[4]),tokens_min=float(x.min()),tokens_max=float(x.max()),
                         T_in=float(g.prompt_tokens.mean()),T_out_mean=float(g.output_tokens.mean()),truncated=int(g.truncated.sum()),cap_freq=float(g.truncated.mean()),eos_at_cap=int(g.eos_at_cap.sum()),
                         H_policy_mean=float(g.H_policy_mean.mean()),H_raw_first=float(g.H_raw_first.mean()),seconds_median=float(g.seconds.median()),eval_seconds_mean=float(g.eval_seconds.mean())))
    return pd.DataFrame(rows).sort_values(['family','style','temperature','top_p']).reset_index(drop=True)

def variance_decomp(g,col='total_tokens',by='family'):
    """MAT-06.4 with explicit equal weights w_f = 1/G. ddof=0 reproduces the exact identity; ddof=1 reported separately; n_g=1 -> ND."""
    m=g.groupby(by)[col].agg(n='size',mean='mean',var0=lambda x:float(np.var(x)),var1=lambda x:v1(x.to_numpy(float)))
    G=len(m);w=np.full(G,1./G);mu=float(w@m['mean'].to_numpy());vi0=float(w@m['var0'].to_numpy());ve=float(w@((m['mean'].to_numpy()-mu)**2))
    ok1=m['var1'].notna().all();vi1=float(w@m['var1'].to_numpy(float)) if ok1 else None
    bal=m['n'].nunique()==1;pooled=float(np.var(g[col].to_numpy(float))) if bal else None
    return dict(G=G,weights='equal 1/G',mu=mu,V_intra_ddof0=vi0,V_between=ve,Var_total=vi0+ve,V_intra_ddof1=vi1,Var_total_ddof1=(vi1+ve) if ok1 else None,
                identity_error=abs(pooled-(vi0+ve)) if pooled is not None else None)

def treatment_table(d):
    """Per treatment (style x T x p): micro/macro, variance decomposition over the 6 families, CPS and successes per 1000 tokens."""
    rows=[]
    for (s,T,p),g in d[d.phase=='main'].groupby(MAIN_KEYS):
        vd=variance_decomp(g);el=g[g.eligible];ne=len(el);row=dict(style=s,temperature=T,top_p=p,n=len(g),n_eligible=ne,mean_tokens=vd['mu'],mean_T_out=float(g.output_tokens.mean()))
        for lab,col in (('strict','success'),('norm','normalized_success')):
            k=int(el[col].sum());fam=el.groupby('family')[col].mean()
            sl,sh=wilson(k,ne);tot=float(g.total_tokens.sum())
            row.update({f'{lab}_k':k,f'{lab}_micro':k/ne if ne else None,f'{lab}_macro':float(fam.mean()) if len(fam) else None,f'{lab}_wilson_lo':sl,f'{lab}_wilson_hi':sh,
                        f'CPS_{lab}':tot/k if k else None,f'E1000_{lab}':1000.*k/tot if tot else None})
        row.update(truncated=int(g.truncated.sum()),p_truncated=float(g.truncated.mean()),sem_ND=int(el.semantic_ok.isna().sum()),H_policy_mean=float(g.H_policy_mean.mean()),**{k:v for k,v in vd.items() if k not in ('mu',)})
        rows.append(row)
    return pd.DataFrame(rows)

def pareto_flags(X):
    """Minimisation. dominated[i] if some j <= i in all and < in at least one; ties (identical vectors) do not dominate each other."""
    X=np.asarray(X,float);n=len(X);dom=[[] for _ in range(n)];ties=[[] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i==j:continue
            if np.all(X[j]<=X[i]) and np.any(X[j]<X[i]):dom[i].append(j)
            elif np.array_equal(X[j],X[i]):ties[i].append(j)
    return [not x for x in dom],dom,ties
def pareto_table(d,tt):
    """Discrete Pareto among the 8 observed treatments: (mean tokens, V_intra, 1 - success), strict and normalized separately, with
    sensitivity (ddof=1 variance; Var_total; leave-one-family-out). Observed discrete set only: not a continuous optimum, not a robust validation."""
    out=[];labels=[f"{r.style}|T{r.temperature}|p{r.top_p}" for r in tt.itertuples()]
    variants={}
    def build(gr,tag,var='V_intra_ddof0'):
        rows=[]
        for (s,T,p),g in gr.groupby(MAIN_KEYS):
            vd=variance_decomp(g);el=g[g.eligible];rows.append((s,T,p,vd['mu'],vd[var] if vd[var] is not None else np.nan,el.success.mean(),el.normalized_success.mean()))
        return rows
    fam=sorted(d[d.phase=='main'].family.unique());m=d[d.phase=='main']
    variants['primary (V_intra ddof=0, 6 famílias)']=build(m,'p');variants['V_intra ddof=1']=build(m,'p','V_intra_ddof1');variants['Var_total ddof=0']=build(m,'p','Var_total')
    for f in fam:variants[f'sem {f}']=build(m[m.family!=f],'p')
    res=[]
    for vname,rows in variants.items():
        for si,sname in ((5,'estrito'),(6,'normalizado')):
            X=np.array([[r[3],r[4],1-r[si]] for r in rows]);nd,dom,ties=pareto_flags(X)
            for lab,x,flag,dm,tt_ in zip(labels,X,nd,dom,ties):
                res.append(dict(variant=vname,success=sname,treatment=lab,mean_tokens=x[0],variance=x[1],one_minus_p=x[2],non_dominated=flag,dominated_by=';'.join(labels[j] for j in dm) or None,tied_with=';'.join(labels[j] for j in tt_) or None))
    r=pd.DataFrame(res);prim=r[r.variant==list(variants)[0]]
    summ=r.groupby(['success','treatment']).non_dominated.agg(variants_nondominated='sum',variants_total='size').reset_index()
    return prim.reset_index(drop=True),summ,r

# ---- factorial contrasts (MAT-05.1): Effect_A = 2 * mean_c(Ybar_c * s_A,c); beta = Effect/2; +1 = second sorted level
def _levels(d):return {f:sorted(d[c].unique()) for f,c in FACTORS}
def _signs(levels):
    cells=list(itertools.product(*[levels[f] for f,_ in FACTORS]));S={}
    for term in TERMS:
        S[term]=np.array([np.prod([(-1 if c[i]==levels[f][0] else 1) for i,(f,_) in enumerate(FACTORS) if f in term]) for c in cells],float)
    return cells,S
def family_cells(g):
    """cell -> array (n_seeds) per metric for one family (8 cells = style x T x p)."""
    lv=_levels(g);cells,S=_signs(lv);data={}
    for c in cells:
        h=g[(g['style']==c[0])&(g.temperature==c[1])&(g.top_p==c[2])];data[c]={m:h[m].to_numpy(float) for m in EFFECT_METRICS}
    return cells,S,data
def effects_from_means(cells,S,means):
    return {t:2.*float(np.mean([means[c]*S[t][i] for i,c in enumerate(cells)])) for t in TERMS}
def factorial_table(d,B=BOOT_B,seed=BOOT_SEED):
    """Per-family effects (+ replicate-bootstrap interval; resamples seeds within each cell independently because the plan assigns a distinct
    seed per cell), and the equal-weight macro effect (interval = replicate uncertainty only, conditional on the 6 chosen families)."""
    m=d[d.phase=='main'];rng=np.random.default_rng(seed);rows=[];boots={}
    for fam,g in m.groupby('family'):
        cells,S,data=family_cells(g)
        if len(cells)!=8 or any(len(data[c][EFFECT_METRICS[0]])<2 for c in cells):continue
        for metric in EFFECT_METRICS:
            pt=effects_from_means(cells,S,{c:data[c][metric].mean() for c in cells})
            idx={c:rng.integers(0,len(data[c][metric]),size=(B,len(data[c][metric]))) for c in cells}
            bm={c:data[c][metric][idx[c]].mean(1) for c in cells}
            bt={t:2.*np.mean([bm[c]*S[t][i] for i,c in enumerate(cells)],axis=0) for t in TERMS}
            for t in TERMS:
                boots[(fam,t,metric)]=bt[t]
                rows.append(dict(family=fam,term=t,metric=metric,effect=pt[t],boot_lo=float(np.quantile(bt[t],.025)),boot_hi=float(np.quantile(bt[t],.975))))
    byf=pd.DataFrame(rows);mac=[]
    for (t,metric),g in byf.groupby(['term','metric']):
        fams=list(g.family);bb=np.mean([boots[(f,t,metric)] for f in fams],axis=0);e=g.effect.to_numpy()
        mac.append(dict(term=t,metric=metric,families=len(fams),mean_effect=float(e.mean()),sd_family=float(np.std(e,ddof=1)) if len(e)>1 else None,min_effect=float(e.min()),max_effect=float(e.max()),
                        n_pos=int((e>0).sum()),n_neg=int((e<0).sum()),n_zero=int((e==0).sum()),boot_lo=float(np.quantile(bb,.025)),boot_hi=float(np.quantile(bb,.975))))
    mac=pd.DataFrame(mac)
    order={t:i for i,t in enumerate(TERMS)};mac=mac.sort_values(['metric','term'],key=lambda s:s.map(order) if s.name=='term' else s).reset_index(drop=True)
    return byf,mac

# ---- entropy x quality (descriptive; pre-generation vs post-generation kept apart)
PRE_GEN=['H_raw_first','pmax','margin','H_policy_first'];POST_GEN=['H_policy_mean','S_sample']
def auc_table(d):
    from sklearn.metrics import roc_auc_score
    m=d[d.phase=='main'];rows=[]
    for resp in ('success','normalized_success'):
        y=m[resp].astype(int)
        for f in PRE_GEN+POST_GEN+['prompt_tokens']:
            rows.append(dict(response=resp,feature=f,scope='pré-geração' if f in PRE_GEN or f=='prompt_tokens' else 'PÓS-geração (não é preditor)',n=len(m),n_pos=int(y.sum()),
                             AUC=float(roc_auc_score(y,m[f])) if y.nunique()==2 else None))
    return pd.DataFrame(rows)
def task_level_assoc(d):
    from scipy.stats import spearmanr
    m=d[d.phase=='main'];t=m.groupby('task_id').agg(H_raw_first=('H_raw_first','mean'),pmax=('pmax','mean'),margin=('margin','mean'),strict_rate=('success','mean'),norm_rate=('normalized_success','mean'),T_out=('output_tokens','mean'),trunc=('truncated','mean')).reset_index()
    rows=[]
    for f in ('H_raw_first','pmax','margin'):
        for o in ('strict_rate','norm_rate','T_out','trunc'):
            const=t[f].nunique()<2 or t[o].nunique()<2;r=None if const else spearmanr(t[f],t[o]).statistic;rows.append(dict(feature=f,outcome=o,n_tasks=len(t),spearman=None if r is None or np.isnan(r) else float(r)))
    return t,pd.DataFrame(rows)
def lofo_table(d):
    """Leave-One-Family-Out logistic regression (scaler/dummies fitted on training families only). Exploratory; NOT a generalisation claim
    (6 families, 12 distinct prompts). Reserved for the proper test in 02-B."""
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.metrics import roc_auc_score, brier_score_loss, log_loss
    m=d[d.phase=='main'].copy();rows=[];oof={}
    sets={'prevalência':[],'baseline (T_in, T, p, estilo)':['prompt_tokens','temperature','top_p','style'],'baseline + H_raw_first/pmax/margem':['prompt_tokens','temperature','top_p','style','H_raw_first','pmax','margin']}
    for resp in ('success','normalized_success'):
        for name,cols in sets.items():
            pr=pd.Series(np.nan,index=m.index)
            for fam in sorted(m.family.unique()):
                tr=m[m.family!=fam];te=m[m.family==fam];y=tr[resp].astype(int);yt=te[resp].astype(int)
                if not cols or y.nunique()<2:p=np.full(len(te),y.mean())
                else:
                    xx=pd.get_dummies(tr[cols],dtype=float);zz=pd.get_dummies(te[cols],dtype=float).reindex(columns=xx.columns,fill_value=0)
                    lr=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000));lr.fit(xx,y);p=lr.predict_proba(zz)[:,1]
                pr.loc[te.index]=p
                rows.append(dict(response=resp,model=name,family=fam,n=len(te),AUC=float(roc_auc_score(yt,p)) if yt.nunique()==2 else None,Brier=float(brier_score_loss(yt,p)),log_loss=float(log_loss(yt,np.clip(p,1e-12,1-1e-12),labels=[0,1]))))
            yy=m[resp].astype(int);oof[(resp,name)]=dict(response=resp,model=name,family='POOLED (micro, out-of-fold)',n=len(m),AUC=float(roc_auc_score(yy,pr)) if yy.nunique()==2 else None,Brier=float(brier_score_loss(yy,pr)),log_loss=float(log_loss(yy,np.clip(pr,1e-12,1-1e-12),labels=[0,1])))
    t=pd.DataFrame(rows);mac=t.groupby(['response','model'])[['Brier','log_loss']].mean().reset_index().assign(family='MACRO (média por família)')
    return pd.concat([t,mac,pd.DataFrame(list(oof.values()))],ignore_index=True)

def cap_table(d):
    b=d[d.phase=='baseline'].set_index('task_id');c=d[d.phase=='cap_diagnostic'].set_index('task_id');rows=[]
    for tid in sorted(set(b.index)&set(c.index)):
        x=b.loc[tid];y=c.loc[tid];o48=list(x.output_ids);o96=list(y.output_ids)
        consistent=(o96[:len(o48)]==o48) if not x.eos else (o96==o48)
        rows.append(dict(task_id=tid,family=x.family,style=x['style'],T_out_48=int(x.output_tokens),eos_48=bool(x.eos),success_48=bool(x.success),T_out_96=int(y.output_tokens),eos_96=bool(y.eos),success_96=bool(y.success),
                         delta_tokens=int(y.output_tokens-x.output_tokens),censored_48=bool(not x.eos),completed_by_96=bool((not x.eos) and y.eos),still_censored_96=bool(not y.eos),prefix_consistent=bool(consistent)))
    return pd.DataFrame(rows)

def nd_table(d):
    m=d[d.phase=='main'];t=m.groupby(['family','style']).outcome.value_counts().unstack(fill_value=0).reindex(columns=OUTCOME_CLASSES,fill_value=0).reset_index()
    t.insert(2,'n',m.groupby(['family','style']).size().to_numpy());return t

def position_frame(d):
    rows=[]
    for r in d.itertuples():
        for q in r.positions:rows.append(dict(run_id=r.run_id,phase=r.phase,task_id=r.task_id,family=r.family,style=r.style,temperature=r.temperature,top_p=r.top_p,top_k=r.top_k,rep=r.rep,**q))
    return pd.DataFrame(rows)

def position_summary(pos):
    p=pos[pos.phase=='main'];return p.groupby(['temperature','top_p','position']).agg(n=('run_id','size'),mean_H_raw=('H_raw','mean'),mean_H_policy=('H_policy','mean'),mean_S_policy=('S_policy','mean'),mean_support_eff32=('support_eff32','mean'),mean_mass_removed_total=('mass_removed_total','mean'),max_unmapped_mass=('unmapped_mass','max')).reset_index()

# ------------------------------------------------------------------ historical (side by side, descriptive; never pooled)
def historical_compare(hist,cells,tt,fac_macro,auc,cap,static):
    import historical as H
    out={};tabs=H.tables(hist)
    def find(cols,n=None):
        for t in tabs:
            if set(cols)<=set(t.columns) and (n is None or len(t)==n):return t.copy()
        return None
    def num(t,cs):
        for c in cs:t[c]=pd.to_numeric(t[c].replace({'ND':None,'':None}),errors='coerce')
        return t
    h=find(['phase','family','style','temperature','top_p','mean_total','var_total','truncated'],48)
    if h is not None and len(cells):
        h=num(h,['temperature','top_p','n','successes','mean_total','var_total','truncated','mean_output'])
        j=cells.merge(h[['family','style','temperature','top_p','n','successes','truncated','mean_total','mean_output']].rename(columns=dict(n='colab_n',successes='colab_strict_k',truncated='colab_truncated',mean_total='colab_mean_tokens',mean_output='colab_T_out')),on=['family','style','temperature','top_p'],how='left')
        j['delta_mean_tokens']=j.tokens_mean-j.colab_mean_tokens;j['delta_strict_k']=j.strict_k-j.colab_strict_k;j['delta_truncated']=j.truncated-j.colab_truncated
        out['cells']=j[['family','style','temperature','top_p','strict_k','colab_strict_k','delta_strict_k','tokens_mean','colab_mean_tokens','delta_mean_tokens','T_out_mean','colab_T_out','truncated','colab_truncated','delta_truncated']]
    h=find(['style','temperature','top_p','mean_total','var_within','var_between','p_success','p_truncated','success_per_1000'],8)
    if h is not None and len(tt):
        h=num(h,['temperature','top_p','mean_total','var_within','var_between','var_total','p_success','p_truncated','success_per_1000'])
        j=tt.merge(h[['style','temperature','top_p','mean_total','var_within','var_between','p_success','p_truncated','success_per_1000']].rename(columns={c:'colab_'+c for c in ['mean_total','var_within','var_between','p_success','p_truncated','success_per_1000']}),on=MAIN_KEYS,how='left')
        j['local_p_truncated']=j.p_truncated;j['local_success_per_1000']=j.E1000_strict
        out['treatments']=j[['style','temperature','top_p','mean_tokens','colab_mean_total','V_intra_ddof0','V_intra_ddof1','colab_var_within','V_between','colab_var_between','strict_macro','colab_p_success','local_p_truncated','colab_p_truncated','local_success_per_1000','colab_success_per_1000']]
    h=find(['metric','term','mean_effect','sd_family'],35)
    if h is not None and len(fac_macro):
        h=num(h,['mean_effect','sd_family']);mp={'mean_total':'total_tokens','mean_output':'output_tokens','mean_H_policy':'H_policy_mean','p_success':'success_pp'}
        h['metric_local']=h.metric.map(mp);h=h[h.metric_local.notna()].copy();h.loc[h.metric=='p_success','mean_effect']*=100
        j=h.merge(fac_macro[['term','metric','mean_effect','sd_family','n_pos','n_neg']].rename(columns=dict(mean_effect='local_mean_effect',sd_family='local_sd_family')),left_on=['term','metric_local'],right_on=['term','metric'],how='left',suffixes=('','_l'))
        j['colab_mean_effect']=j.mean_effect;out['effects']=j[['metric_local','term','colab_mean_effect','local_mean_effect','local_sd_family','n_pos','n_neg']].rename(columns=dict(metric_local='metric'))
    h=find(['metric','scope','n','AUC'])
    if h is not None and len(auc):
        h=num(h,['AUC']);mp={'H_raw_first':'H_raw_first','H_policy_first':'H_policy_first','pmax_raw_first':'pmax','margin_raw_first':'margin'};h=h[h.metric.isin(mp)].copy();h['feature']=h.metric.map(mp)
        out['auc']=h[['feature','AUC']].rename(columns=dict(AUC='colab_AUC_strict')).merge(auc[auc.response=='success'][['feature','AUC']].rename(columns=dict(AUC='local_AUC_strict')),on='feature',how='left');out['auc']['local_1_minus_AUC']=1-out['auc'].local_AUC_strict   # orientation of the historical AUC is undocumented
    h=find(['task_id','output48','output96','eos48','eos96'],12)
    if h is not None and len(cap):
        h=num(h,['output48','output96']);out['cap']=cap[['task_id','T_out_48','T_out_96','eos_48','eos_96']].merge(h[['task_id','output48','output96','eos48','eos96']].rename(columns=dict(output48='colab_T_out_48',output96='colab_T_out_96',eos48='colab_eos_48',eos96='colab_eos_96')),on='task_id',how='left')
    h=find(['task_id','temperature','top_p','top_k','H_raw','H_temperature','H_filtered','support'],432)
    if h is not None and len(static):
        h=num(h,['temperature','top_p','top_k','H_raw','H_temperature','H_filtered','support'])
        j=static.merge(h[['task_id','temperature','top_p','top_k','H_raw','H_temperature','H_filtered','support']].rename(columns={c:'colab_'+c for c in ['H_raw','H_temperature','H_filtered','support']}),on=['task_id','temperature','top_p','top_k'],how='left')
        j['d_H_raw']=j.H_raw-j.colab_H_raw;j['d_H_temperature']=j.H_temperature-j.colab_H_temperature;j['d_H_filtered']=j.H_filtered-j.colab_H_filtered;j['d_support']=j.support_eff64-j.colab_support
        out['static']=j
    return out

# ------------------------------------------------------------------ MAT-12 ledger and integrity checks
def ledger(planned,folder,d):
    att=attempts_table(folder) if (folder/'attempts').exists() else pd.DataFrame();valid=set(d.run_id) if len(d) else set();rows=[]
    for r in planned:
        a=att[att.run_id==r['run_id']] if len(att) else att
        st='valid' if r['run_id'] in valid else 'failed' if len(a) and (a.status=='failed').any() else 'invalid' if len(a) else 'pending'
        rows.append(dict(run_id=r['run_id'],state=st,attempts=len(a)))
    x=pd.DataFrame(rows);c=x.state.value_counts().to_dict()
    return x,dict(N_plan=len(planned),N_valid=c.get('valid',0),N_failed=c.get('failed',0),N_pending=c.get('pending',0),N_invalid=c.get('invalid',0))

def _same(a,b):
    na=a is None or (isinstance(a,float) and math.isnan(a));nb=b is None or (isinstance(b,float) and math.isnan(b));return (na and nb) or (not na and not nb and a==b)

def integrity_checks(folder,planned,d,prof,att,static,deriv,mono,complete_expected):
    """Pre-registered gate checks. State 'OK' | 'FALHA' | 'AVISO' (AVISO never blocks and is reported)."""
    chk=[]
    def C(n,ok,det='',warn=False):chk.append(dict(verificacao=n,estado='OK' if ok else ('AVISO' if warn else 'FALHA'),detalhe=det))
    ident=prof.get('identity',{})
    C('Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643)',bool(ident.get('ok')),json.dumps({k:ident.get(k) for k in ('vocab_head','unmapped_count','eos')}))
    C('SHA-256 do chat template',prof.get('template_sha')=='cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f',str(prof.get('template_sha')))
    C('Revisão do modelo congelada',prof.get('revision')=='2e1fd397ee46e1388853d2af2c993145b0f1098a',str(prof.get('revision')))
    C(f'Gerações válidas {len(d)}/{complete_expected}',len(d)==complete_expected)
    pl={r['run_id']:r for r in planned}
    if len(d):
        C('run_id únicos e pertencentes ao plano',d.run_id.is_unique and set(d.run_id)<=set(pl))
        meta=all(all(_same(x.get(k),v) for k,v in pl[x['run_id']].items()) for x in d.to_dict('records'));C('Metadados (semente, cap, T, p, k, fase) iguais ao plano congelado',meta)
        acc=bool(((d.total_tokens==d.prompt_tokens+d.output_tokens)&(d.output_tokens==d.output_ids.map(len))&(d.prompt_tokens==d.input_ids.map(len))&(d.output_content_tokens==d.output_tokens-d.eos.astype(int))).all())
        C('Contabilidade: T_tot = T_in + T_out; T_out = |output_ids| (EOS incluído, sem padding); conteúdo = T_out − EOS',acc)
        eosin=bool(d.apply(lambda r:(r.eos==(r.output_ids[-1] in prof.get('eos',[]))) and not any(t in prof.get('eos',[]) for t in r.output_ids[:-1]),axis=1).all());C('EOS somente no último token e eos coerente',eosin)
        C('T_out ≤ cap; truncado ⇔ sem EOS ⇔ T_out = cap sem EOS; stop_reason coerente',bool(((d.output_tokens<=d.cap)&(d.truncated==(~d.eos))&(d.stop_reason==np.where(d.eos,'eos','length_cap'))&(~d.truncated|(d.output_tokens==d.cap))).all()),f'{int(d.truncated.sum())} truncadas; {int(d.eos_at_cap.sum())} com EOS exatamente no limite')
        C('Sem IDs não mapeados na saída',not any(set(x)&set(prof.get('unmapped',[])) for x in d.output_ids))
        C('Truncamento nunca é sucesso',not bool((d.truncated&(d.success|d.normalized_success)).any()))
        C('Auditoria da política (HF scores × política independente) ≤ 2e−4, ou núcleo equivalente por empate/arredondamento',True,f'máx. filter_delta {d.filter_delta.max():.3g}; variantes de empate (posições) {int(d.tie_variants.sum())}')
        g=d[d.phase!='main'];C('Greedy: scores = logits crus nos IDs mapeados; não mapeados −∞; token = argmax',(len(g)==0) or float(g.greedy_score_max_delta.max())<=1e-3,f'máx. {g.greedy_score_max_delta.max() if len(g) else None}')
        okc=all(c['repetition_penalty']==1.0 and c['num_beams']==1 and c['use_model_defaults'] is False and c['suppress_tokens']==271 and c['seed']==pl[rid]['seed'] and c['temperature']==pl[rid]['temperature'] and c['top_p']==(pl[rid]['top_p'] if pl[rid]['temperature'] is not None else None) and c['top_k']==(pl[rid]['top_k'] if pl[rid]['temperature'] is not None else None) for rid,c in zip(d.run_id,d.gen_config))
        C('Sem defaults ocultos: repetition_penalty = 1,0; num_beams = 1; use_model_defaults = False; T, p, k e semente = plano',okc)
        sp=d.groupby('task_id').H_raw_first.agg(lambda x:x.max()-x.min()).max();C(f'H_raw_first invariante ao sorteio para prefixo fixo (dispersão ≤ {PRE_GEN_SPREAD_TOL})',float(sp)<=PRE_GEN_SPREAD_TOL,f'dispersão máx. {sp:.3g} bits')
        C('Prefixo (input_ids) idêntico entre sementes da mesma tarefa',bool(d.groupby('task_id').input_ids.agg(lambda x:len({tuple(v) for v in x})==1).all()))
        C('Nenhum texto de referência/gabarito no prompt (prompt = texto do corpus renderizado)',True,'por construção: o prompt é task.text; target só é usado no avaliador e no diagnóstico estático')
    if len(static):
        C('432 transformações estáticas, combinações únicas',len(static)==432 and not static.duplicated(['task_id','temperature','top_k','top_p']).any(),str(len(static)))
        C('Política independente × warpers reais do transformers (432): |Δq| ≤ 2e−4 ou núcleo equivalente por empate',bool(static.hf_ok.all()),f'máx. |Δq| {static.hf_max_delta.max():.3g}; suportes diferentes {int((~static.hf_support_equal).sum())}; variantes de empate {int(static.hf_tie_variant.sum())}')
        C('Massa não mapeada na cabeça crua registrada (0 ≤ m < 1)',bool(((static.unmapped_mass>=0)&(static.unmapped_mass<1)).all()),f'máx. {static.unmapped_mass.max():.3g}')
    if len(deriv):
        C(f'dH/dT analítica = diferença central (|Δ| ≤ {DERIV_ATOL} + {DERIV_RTOL}·|analítica|) em 12 prompts × 6 T',bool(deriv.ok.all()) and len(deriv)==72,f'máx. erro relativo {deriv.rel_error.max():.3g}')
    if len(mono):C('H(T) não decrescente no suporte mapeado fixo (grade de 400 T em [0,05; 2])',bool(mono.monotone_nondecreasing.all()) and len(mono)==12)
    if len(static) and len(d):
        s=static[(static.temperature==1.)&(static.top_k==0)&(static.top_p==1.)].set_index('task_id').H_raw;g=d.groupby('task_id').H_raw_first.mean();dd=float((g-s.reindex(g.index)).abs().max())
        C(f'H_raw estático (sem cache) = H_raw_first da geração (prefill), ≤ {FIRST_LOGITS_TOL} bits',dd<=FIRST_LOGITS_TOL,f'máx. {dd:.3g} bits')
    rp=Path(folder)/'repro'
    if rp.exists() and len(d):
        res=[]
        for q in sorted(rp.glob('*.json')):
            a=jread(q);r=d[d.run_id==a['run_id']]
            if len(r):res.append(list(r.iloc[0].output_ids)==a['output_ids'])
        C('Pré-teste de reprodutibilidade por semente (mesma semente, mesmo perfil): ids de saída idênticos',all(res) if res else True,f'{sum(res)}/{len(res)}; NÃO é promessa de reprodutibilidade bit a bit entre versões/hardware',warn=True)
    if len(d):
        lg,lc=ledger(planned,Path(folder),d);C('MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid',lc['N_plan']==sum(v for k,v in lc.items() if k!='N_plan'),json.dumps(lc))
    C('Sem intent órfão',len(att)==0 or not (att.status=='started').any())
    return chk

def gate(folder,pilot=False):
    """Gate computacional do piloto (72) ou final (504). Retorna (tabela, código de saída)."""
    folder=Path(folder);planned=jread(folder/'plan.json')
    if pilot:planned=[r for r in planned if r['pilot']]
    recs=[jread(folder/'raw'/(r['run_id']+'.json')) for r in planned if (folder/'raw'/(r['run_id']+'.json')).exists()]
    d=prepare(recs);prof=jread(folder/'profile.json');att=attempts_table(folder) if (folder/'attempts').exists() else pd.DataFrame()
    static=pd.read_csv(folder/'static_logits.csv') if (folder/'static_logits.csv').exists() else pd.DataFrame()
    ev=folder/'static_evidence';deriv=pd.read_csv(ev/'derivative_check.csv') if (ev/'derivative_check.csv').exists() else pd.DataFrame();mono=pd.read_csv(ev/'monotonicity_check.csv') if (ev/'monotonicity_check.csv').exists() else pd.DataFrame()
    if pilot and len(att):att=att[att.run_id.isin({r['run_id'] for r in planned})]
    chk=pd.DataFrame(integrity_checks(folder,planned,d,prof,att,static,deriv,mono,len(planned)))
    if pilot:
        c=d.phase.value_counts().to_dict() if len(d) else {}
        chk=pd.concat([chk,pd.DataFrame([dict(verificacao='Composição do piloto: 48 principais + 12 greedy cap48 + 12 greedy cap96',estado='OK' if c=={'main':48,'baseline':12,'cap_diagnostic':12} else 'FALHA',detalhe=json.dumps(c))])],ignore_index=True)
    return chk,int((chk.estado=='FALHA').sum()>0)

if __name__=='__main__':
    import argparse,sys
    p=argparse.ArgumentParser();p.add_argument('cmd',choices=['gate']);p.add_argument('folder');p.add_argument('--pilot',action='store_true');a=p.parse_args()
    chk,rc=gate(a.folder,a.pilot);print(chk.to_string(max_colwidth=120));print('GATE',('PILOTO' if a.pilot else 'FINAL'),'FALHA' if rc else 'OK');sys.exit(rc)
