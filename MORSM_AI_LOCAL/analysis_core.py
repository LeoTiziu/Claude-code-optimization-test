import math, itertools
from collections import Counter
import numpy as np,pandas as pd
from engine import entropy,softmax,policy

def repeated_ngram(ids,n):
    """Fraction of n-gram occurrences that repeat an earlier n-gram: (count-unique)/count; None if no n-gram."""
    g=[tuple(ids[i:i+n]) for i in range(len(ids)-n+1)]
    return (len(g)-len(set(g)))/len(g) if g else None
def empirical(ids):
    """Plug-in entropies in bits. Hcond and MI use the N-1 adjacent pairs; both marginals are derived
    from those same pairs, so H(A,B)-H(A) and H(A)+H(B)-H(A,B) are consistent identities."""
    ids=list(ids);n=len(ids); counts=np.array(list(Counter(ids).values())); h=entropy(counts/n) if n else None
    a,b=ids[:-1],ids[1:]; m=len(a)
    def hfreq(seq):
        v=np.array(list(Counter(seq).values()));return entropy(v/v.sum())
    k=len(counts);ctx=Counter(a);pairs=Counter(zip(a,b))
    hc=hfreq(list(zip(a,b)))-hfreq(a) if m else None
    sc=sum(v==1 for v in ctx.values())
    return dict(N=n,K=k,H0=h,K_eff=2**h if h is not None else None,H0_norm=h/math.log2(k) if k>1 else None,
                Hcond=hc,MI=hfreq(a)+hfreq(b)-hfreq(list(zip(a,b))) if m else None,
                n_transitions=m,unique_pairs=len(pairs),occupied_pairs=len(pairs),
                singleton_contexts=sc,contexts=len(ctx),singleton_context_fraction=sc/len(ctx) if ctx else None,
                singleton_pairs=sum(v==1 for v in pairs.values()),
                # Plug-in Hcond is structurally 0 when every context occurs once; that is a support limit, not predictability.
                Hcond_support_limited=bool(ctx) and sc==len(ctx),
                repeated_2gram=repeated_ngram(ids,2),repeated_3gram=repeated_ngram(ids,3))
def synthetic(seed=20261216,reps=100):
    rng=np.random.default_rng(seed);rows=[]
    def metrics(x,k,method):
        c=np.bincount(x,minlength=k);j=np.bincount(x[:-1]*k+x[1:],minlength=k*k).reshape(k,k)
        def h(a):
            a=np.asarray(a).ravel();n=a.sum();obs=(a>0).sum();hh=entropy(a/n)
            return hh+(obs-1)/(2*n*np.log(2)) if method=='miller_madow' else hh
        if method=='dirichlet_half':c=c+.5;j=j+.5
        hh=h(j);ha=h(j.sum(1));hb=h(j.sum(0));return h(c),hh-ha,ha+hb-hh
    for n,k,structure in itertools.product([30,120,500,2000,10000],[2,4,8,32],['iid','periodic','markov']):
        # Stationary symmetric Markov chain: probability 0.7 to remain; rest uniform among other states.
        # Actual previous chain used 0.7? infer from known truth, confirm below in report.
        q=.7;truthc=math.log2(k) if structure=='iid' else 0 if structure=='periodic' else entropy([q]+[(1-q)/(k-1)]*(k-1))
        for rep in range(reps):
            if structure=='iid':x=rng.integers(k,size=n)
            elif structure=='periodic':x=(np.arange(n)+rng.integers(k))%k
            else:
                # Generate cyclic increments with the desired transition matrix; stationary uniform initial state.
                steps=rng.integers(1,k,size=n-1);steps[rng.random(n-1)<q]=0;x=(np.r_[rng.integers(k),steps].cumsum())%k
            for method in ['plugin','miller_madow','dirichlet_half']:
                for metric,val,truth in zip(['H0','Hcond','MI'],metrics(x,k,method),[math.log2(k),truthc,math.log2(k)-truthc]):rows.append(dict(N=n,K=k,structure=structure,rep=rep,method=method,metric=metric,value=float(val),truth=truth))
    return pd.DataFrame(rows)
def summarise_synthetic(d):
    d=d.copy();d['err']=d.value-d.truth;d['sq']=d.err**2;d['outside']=(d.value<0)|(d.value>np.log2(d.K)+1e-10)
    z=d.groupby(['N','K','structure','method','metric','truth']).agg(n=('value','size'),mean=('value','mean'),bias=('err','mean'),MSE=('sq','mean'),variance=('value',lambda v:v.var(ddof=0)),out_of_range=('outside','mean')).reset_index();z['RMSE']=np.sqrt(z.MSE);return z

def policies(d,keys,block):
    rows=[]
    for label,g in d.groupby(keys,dropna=False):
        if not isinstance(label,tuple):label=(label,)
        n=len(g);m=g.groupby(block).total_tokens.agg(['size','mean',lambda x:x.var(ddof=0)]); balanced=len(m)>0 and m['size'].nunique()==1 and m['size'].min()>=2
        within=float(m.iloc[:,2].mean()) if balanced else None;between=float(m['mean'].var(ddof=0)) if balanced else None;s=int(g.normalized_success.sum());strict=int(g.success.sum())
        rows.append(dict(zip(keys,label))|dict(n=n,mean_tokens=g.total_tokens.mean(),strict_success=strict/n,normalized_success=s/n,semantic_known=g.semantic_ok.notna().mean(),truncated=g.truncated.mean(),CPS=g.total_tokens.sum()/s if s else None,strict_CPS=g.total_tokens.sum()/strict if strict else None,var_within=within,var_between=between,var_total=within+between if balanced else None))
    z=pd.DataFrame(rows)
    if len(z) and z.var_within.notna().all():
        v=z[['mean_tokens','var_within','normalized_success']].to_numpy();v[:,2]*=-1;z['pareto_normalized']=[not any((w<=u).all() and (w<u).any() for w in v) for u in v]
    return z

def factorial(d,factors,blocks,metrics):
    rows=[]
    levels={k:sorted(d[k].unique()) for k in factors}
    if any(len(x)!=2 for x in levels.values()):return pd.DataFrame()
    for label,g in d.groupby(blocks):
        if not isinstance(label,tuple):label=(label,)
        a=g.groupby(factors)[metrics].mean().reset_index()
        if len(a)!=2**len(factors):continue
        for size in range(1,len(factors)+1):
            for term in itertools.combinations(factors,size):
                sign=np.prod([np.where(a[k]==levels[k][0],-1,1) for k in term],axis=0)
                for metric in metrics:rows.append(dict(zip(blocks,label))|dict(term='*'.join(term),metric=metric,effect=float(2*np.mean(a[metric]*sign))))
    return pd.DataFrame(rows)
def multivariate(d):
    from sklearn.preprocessing import StandardScaler
    from sklearn.decomposition import PCA
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import brier_score_loss,roc_auc_score,log_loss
    from sklearn.pipeline import make_pipeline
    features=['prompt_tokens','H_raw_first','pmax','margin'];a=d.drop_duplicates('task_id').copy();x=a[features];pca=PCA().fit(StandardScaler().fit_transform(x));scores=pd.DataFrame(pca.transform(StandardScaler().fit_transform(x)),columns=[f'PC{i+1}' for i in range(len(features))]);scores['task_id']=a.task_id.to_numpy();scores['family']=a.family.to_numpy();load=pd.DataFrame(pca.components_,columns=features);load['explained']=pca.explained_variance_ratio_;cv=[]
    for fam in sorted(d.family.unique()):
        tr=d[d.family!=fam];te=d[d.family==fam]
        for response in ['success','normalized_success']:
            y=tr[response].astype(int);yt=te[response].astype(int)
            for model,cols in [('prevalence',[]),('baseline',['prompt_tokens','temperature','style','contract']),('diagnostics',['prompt_tokens','temperature','style','contract','H_raw_first','pmax','margin'])]:
                if not cols or y.nunique()<2:pr=np.full(len(te),y.mean())
                else:
                    xx=pd.get_dummies(tr[cols],dtype=float);zz=pd.get_dummies(te[cols],dtype=float).reindex(columns=xx.columns,fill_value=0);lr=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000));lr.fit(xx,y);pr=lr.predict_proba(zz)[:,1]
                cv.append(dict(family=fam,response=response,model=model,n=len(te),AUC=roc_auc_score(yt,pr) if yt.nunique()==2 else None,Brier=brier_score_loss(yt,pr),log_loss=log_loss(yt,np.clip(pr,1e-12,1-1e-12),labels=[0,1])))
    return x.corr(method='spearman'),load,scores,pd.DataFrame(cv)
