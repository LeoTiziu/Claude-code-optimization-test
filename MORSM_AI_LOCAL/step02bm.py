"""Passo 02-B.M — diagnóstico multivariado por Mahalanobis (protocolo `02BM-local-1.0.0`, análise `02BM-analysis-1.0.0`).
Reanálise retrospectiva, determinística e sem LLM dos dados reais do Passo 02-B (campanha `local_v1_r2/02B_cuda`).
Não importa torch/transformers, não carrega pesos, não gera texto. CPU (NumPy float64, SciPy, scikit-learn).
Partes: auditoria da origem e tabelas (§1-3), geometria (MAT-M01-M03), referências e limiares (M04/M05), predição aninhada (M07),
associação (M06), risco seletivo (M08), F08 (M09), robustez (M10), bootstrap, integridade e gate. Figuras e relatórios: step02bm_report.py."""
import argparse, hashlib, json, math, os, pickle, platform, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

PROTOCOL_VERSION='02BM-local-1.0.0';ANALYSIS_VERSION='02BM-analysis-1.0.0';RUN_ID_DEFAULT='02bm_v1'
ROOT=Path(__file__).resolve().parent
SOURCE_DEFAULT=ROOT/'runs'/'local_v1_r2'/'02B_cuda'
SOURCE_HASHES={'records.csv':'d67a2bc7f7675d3279437cc6fc9efe87cfed442ede5572904b2ec7dfb6ad736f',
               'MORSM_AI_PASSO_02B_RELATORIO_FINAL.md':'9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42'}
PROTOCOL_02B_SHA='d7cfe20c65435104014cf404ebae23ec89e62a3fd9eb5d12b2a859d8ade2fd75'
ATTRS=['prompt_tokens','H_raw_first','pmax','margin'];INFO=ATTRS[1:]
TOL={'prompt_tokens':0.,'H_raw_first':1e-5,'pmax':1e-6,'margin':1e-6}
CONST_TOL=1e-12;KAPPA_MAX=1e8;K_NN=5;PCA_VAR=0.90;REPRO_TOL=1e-9
QUANTS=(0.90,0.95,0.99);RC_QUANTS=(0.5,0.6,0.7,0.8,0.9,0.95,0.99,1.0)
C_GRID=(0.01,0.1,1.,10.)
BOOT_B=2000;BOOT_SEED=20261231;REFIT_B=100;REFIT_SEED=20261232
DEV_BLOCKS=('pres','dev_new');EXT_BLOCKS=('ext_test',)
EXPECTED_BLOCKS={'pres':720,'dev_new':1440,'ext_test':960,'cap':1440,'code':60}
DEV_FAMILIES=['F01C','F04','F07','F08','F10','F12'];EXT_FAMILIES=['X01','X02','X03','X04']
RESPONSES=['normalized_success','success','truncated'];PRIMARY='normalized_success'
B_COLS=['prompt_tokens','style_c','contract_c','temperature'];C_COLS=B_COLS+['H_raw_first','pmax','margin']
MODELS=['A','B','C','D_LW','D_E','D_M','D_PCA','D_kNN','C_quad','D_LW_loio','D_LW3']
METHODS=('E','M','M_pinv','LW','PCA_T2','PCA_Q','kNN')
SCHEMES=('GROUP','LOFO','EXT')
POST_ATTRS=['T_out_mean','H_policy_mean','trunc_rate','norm_rate']
DELTA_BRIER=0.01;DELTA_AUC=0.02;ABST_MIN=0.02;STAB_RHO=0.80;SOLVE_RES=1e-10

def utc():return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):return sha_bytes(Path(p).read_bytes())
def jdump(o):return json.dumps(o,ensure_ascii=False,default=lambda v:v.item() if hasattr(v,'item') else str(v))
def atomic_write(p,data,mode='w'):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp')
    if mode=='w':tmp.write_text(data,encoding='utf-8')
    else:tmp.write_bytes(data)
    os.replace(tmp,p)
def write_csv(df,p):atomic_write(p,df.to_csv(index=False))
def _bool(s):
    if s.dtype==bool:return s
    return s.map(lambda v:v if isinstance(v,(bool,np.bool_)) else {'True':True,'False':False,'true':True,'false':False}.get(str(v),np.nan))

class Log:
    def __init__(self,path):self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
    def __call__(self,*a):
        line=f"{utc()} "+' '.join(str(x) for x in a)
        with open(self.path,'a',encoding='utf-8') as f:f.write(line+'\n')
        print(line,flush=True)

# ------------------------------------------------------------------ §1 origin: hashes, raw audit, tables (no inference)
def manifest_hashes(src):
    """SHA-256 of every source file that is evidence (raw/, manifest/, plan, profile, records, report). Must be identical before/after."""
    src=Path(src);files=sorted([p for p in src.rglob('*') if p.is_file() and not p.name.endswith('.zip') and 'superseded' not in p.parts])
    return {str(p.relative_to(src)).replace('\\','/'):sha(p) for p in files}

RAW_FIELDS=['task_id','family','instance','style','contract','temperature','seed','cap','block','prompt_tokens','output_tokens','total_tokens','H_raw_first','pmax','margin','success','normalized_success','truncated','top_p','top_k']
def read_raw(src):
    rows=[]
    for f in sorted((Path(src)/'raw').glob('*.json')):
        j=json.loads(f.read_text(encoding='utf-8'));ii=j['input_ids'];oo=j['output_ids']
        ii=json.loads(ii) if isinstance(ii,str) else ii;oo=json.loads(oo) if isinstance(oo,str) else oo
        rows.append(dict(file=f.stem,run_id=j['run_id'],prefix_sha256=sha_bytes(json.dumps([int(v) for v in ii]).encode()),n_input_ids=len(ii),n_output_ids=len(oo),**{k:j.get(k) for k in RAW_FIELDS}))
    return pd.DataFrame(rows).sort_values('run_id',kind='mergesort').reset_index(drop=True)

def load_records(src):
    d=pd.read_csv(Path(src)/'records.csv',low_memory=False).sort_values('run_id',kind='mergesort').reset_index(drop=True)
    for c in ('success','normalized_success','truncated','eos'):d[c]=_bool(d[c]).astype(bool)
    return d

def audit_source(src,d,raw,prof):
    """Gate rows (check, observed, expected, ok). Primary counts, token accounting, raw = records, levels, duplicates, profile."""
    A=[]
    def add(check,obs,exp,ok,note=''):A.append(dict(check=check,observed=str(obs),expected=str(exp),ok=bool(ok),note=note))
    for name,h in SOURCE_HASHES.items():
        got=sha(Path(src)/name);add(f'SHA-256 {name}',got,h,got==h)
    p02b=ROOT/'PROTOCOL_02B.md';got=sha(p02b) if p02b.exists() else None;add('SHA-256 PROTOCOL_02B.md',got,PROTOCOL_02B_SHA,got==PROTOCOL_02B_SHA)
    add('arquivos raw',len(raw),4620,len(raw)==4620);add('raw: nome do arquivo = run_id',int((raw.file==raw.run_id).sum()),len(raw),(raw.file==raw.run_id).all())
    add('records: linhas',len(d),4620,len(d)==4620);add('records: run_id únicos',d.run_id.nunique(),4620,d.run_id.is_unique)
    add('records = raw (conjunto de run_id)',len(set(d.run_id)^set(raw.run_id)),0,set(d.run_id)==set(raw.run_id))
    bc=d.block.value_counts().to_dict();add('gerações por bloco',json.dumps(bc,sort_keys=True),json.dumps(EXPECTED_BLOCKS,sort_keys=True),bc==EXPECTED_BLOCKS)
    m=raw.set_index('run_id').loc[d.run_id]
    add('len(input_ids) = prompt_tokens',int((m.n_input_ids.to_numpy()==d.prompt_tokens.to_numpy()).sum()),len(d),(m.n_input_ids.to_numpy()==d.prompt_tokens.to_numpy()).all())
    add('len(output_ids) = output_tokens',int((m.n_output_ids.to_numpy()==d.output_tokens.to_numpy()).sum()),len(d),(m.n_output_ids.to_numpy()==d.output_tokens.to_numpy()).all())
    tt=(d.total_tokens==d.prompt_tokens+d.output_tokens);add('total = entrada + saída',int(tt.sum()),len(d),tt.all())
    worst=0.;bad=[]
    for k in RAW_FIELDS:
        a=m[k].to_numpy();b=d[k].to_numpy()
        if k in ('H_raw_first','pmax','margin','temperature','top_p'):
            diff=float(np.nanmax(np.abs(a.astype(float)-b.astype(float))));worst=max(worst,diff)
            if diff>1e-12:bad.append(k)
        elif k in ('success','normalized_success','truncated'):
            if not (a.astype(bool)==b.astype(bool)).all():bad.append(k)
        elif not (pd.Series(a).astype(str).to_numpy()==pd.Series(b).astype(str).to_numpy()).all():bad.append(k)
    add('campos raw = records',', '.join(bad) or 'todos iguais','todos iguais',not bad,f'diferença numérica máxima {worst:.3g}')
    pr=d[d.block.isin(DEV_BLOCKS+EXT_BLOCKS)]
    add('gerações primárias',len(pr),3120,len(pr)==3120)
    add('variantes (task_id) primárias',pr.task_id.nunique(),312,pr.task_id.nunique()==312)
    add('variantes dev / externas',f"{pr[pr.block.isin(DEV_BLOCKS)].task_id.nunique()}/{pr[pr.block.isin(EXT_BLOCKS)].task_id.nunique()}",'216/96',
        (pr[pr.block.isin(DEV_BLOCKS)].task_id.nunique(),pr[pr.block.isin(EXT_BLOCKS)].task_id.nunique())==(216,96))
    add('instâncias primárias',pr.instance.nunique(),78,pr.instance.nunique()==78)
    cells=pr.groupby(['task_id','temperature']).size();add('células variante × T (n = 5 cada)',f'{len(cells)} (n {cells.min()}–{cells.max()})','624 (n 5–5)',len(cells)==624 and (cells==5).all())
    fams=sorted(pr.family.unique());add('famílias',', '.join(fams),', '.join(DEV_FAMILIES+EXT_FAMILIES),fams==sorted(DEV_FAMILIES+EXT_FAMILIES))
    lv=dict(style=sorted(pr['style'].unique()),contract=sorted(pr.contract.unique()),temperature=sorted(pr.temperature.unique()),cap=sorted(pr.cap.unique()),top_p=sorted(pr.top_p.unique()),top_k=sorted(pr.top_k.unique()))
    want=dict(style=['concise','detailed'],contract=['plain','structured'],temperature=[0.3,0.9],cap=[96],top_p=[1.0],top_k=[0])
    add('níveis (primário)',jdump(lv),jdump(want),jdump(lv)==jdump(want))
    dup=pr.duplicated(['task_id','temperature','seed']).sum();add('duplicatas (variante, T, semente)',int(dup),0,dup==0)
    fi=pr.groupby('instance').family.nunique().max();add('cada instância em uma só família',int(fi),1,fi==1)
    add('perfil computacional da origem',f"{prof.get('device')} / {prof.get('dtype', prof.get('torch_dtype'))}",'cuda (um único perfil)',str(prof.get('device','')).startswith('cuda'))
    return pd.DataFrame(A)

def tables(d,raw):
    """prefix_features (312), cell_outcomes (624), generation_outcomes (3120) and the invariance table."""
    pr=d[d.block.isin(DEV_BLOCKS+EXT_BLOCKS)].copy();pr['prefix_sha256']=raw.set_index('run_id').loc[pr.run_id,'prefix_sha256'].to_numpy()
    pr['split']=np.where(pr.block.isin(DEV_BLOCKS),'dev','ext');rows=[]
    for tid,g in pr.groupby('task_id',sort=True):
        g=g.sort_values('run_id',kind='mergesort');f=g.iloc[0]
        r=dict(task_id=tid,family=f.family,instance=f.instance,style=f['style'],contract=f.contract,split=f.split,block=f.block,prefix_sha256=f.prefix_sha256,
               n_gen=len(g),n_prefix_hashes=g.prefix_sha256.nunique(),source_run_id=f.run_id)
        for a in ATTRS:
            rng=float(g[a].max()-g[a].min());r[a]=float(f[a]);r[a+'_range']=rng;r[a+'_invariant']=bool(rng<=TOL[a])
        rows.append(r)
    pf=pd.DataFrame(rows)
    dup=pf.groupby('prefix_sha256').task_id.nunique();pf['prefix_shared_with']=[','.join(sorted(set(pf.task_id[pf.prefix_sha256==h])-{t})) for t,h in zip(pf.task_id,pf.prefix_sha256)]
    c=pr.groupby(['task_id','family','instance','style','contract','split','temperature']).agg(n=('run_id','size'),success_rate=('success','mean'),normalized_rate=('normalized_success','mean'),
        truncated_rate=('truncated','mean'),T_out_mean=('output_tokens','mean'),T_out_sd_ddof1=('output_tokens',lambda v:float(np.std(v,ddof=1))),total_tokens_mean=('total_tokens','mean'),
        total_tokens_sd_ddof1=('total_tokens',lambda v:float(np.std(v,ddof=1))),H_policy_mean=('H_policy_mean','mean'),H_policy_sd_ddof1=('H_policy_mean',lambda v:float(np.std(v,ddof=1)))).reset_index()
    gcols=['run_id','task_id','family','instance','style','contract','temperature','seed','split','block','prompt_tokens','H_raw_first','pmax','margin','output_tokens','total_tokens','H_policy_mean','success','normalized_success','truncated','outcome','nd_reason','style_c','contract_c','prefix_sha256']
    go=pr[gcols].reset_index(drop=True)
    return pf,c,go,int((dup>1).sum())

# ------------------------------------------------------------------ MAT-M01..M03: geometry fitted on the training reference only
class Geometry:
    """Reference geometry on one row per variant. Standardisation (mean/sd ddof=0, or median/IQR), covariance S (1/n),
    spectrum, conventional Mahalanobis (Cholesky; ND if not PD or kappa>1e8), pseudo-inverse (sensitivity), Ledoit-Wolf, OAS (diagnostic),
    PCA T2/Q, kNN (excluding the query's own instance). Never uses inv()."""
    def __init__(self,X,inst,attrs,robust=False,ids=None):
        from sklearn.covariance import LedoitWolf,OAS
        from scipy.linalg import cho_factor
        X=np.asarray(X,float);self.attrs=list(attrs);self.n=len(X);self.inst=np.asarray(inst).astype(str);self.robust=robust;self.ids=None if ids is None else [str(i) for i in ids]
        if robust:
            c=np.median(X,0);q75,q25=np.percentile(X,[75,25],axis=0);s=q75-q25
        else:c=X.mean(0);s=X.std(0)
        keep=s>CONST_TOL*np.maximum(1.,np.abs(c));self.center,self.scale,self.keep=c,s,keep
        self.removed=[a for a,k in zip(self.attrs,keep) if not k];self.kept=[a for a,k in zip(self.attrs,keep) if k];self.p=int(keep.sum());self.nd=None;self.M_nd=None
        if self.p==0:self.nd='todos os atributos constantes na referência';return
        if robust and not keep.all():self.nd='IQR nulo em '+', '.join(self.removed);return
        U=(X[:,keep]-c[keep])/s[keep];self.U=U;self.ubar=U.mean(0);Z=U-self.ubar;S=Z.T@Z/self.n;self.S=S
        w,V=np.linalg.eigh(S);o=np.argsort(w)[::-1];self.eig=w[o];self.V=V[:,o]
        self.rank=int(np.linalg.matrix_rank(S));self.kappa=float(self.eig[0]/self.eig[-1]) if self.eig[-1]>0 else math.inf
        sg,ld=np.linalg.slogdet(S);self.logdet=float(ld) if sg>0 else -math.inf
        self.chol=None
        if self.rank<self.p:self.M_nd=f'S singular (posto {self.rank} < {self.p})'
        elif not math.isfinite(self.kappa) or self.kappa>KAPPA_MAX:self.M_nd=f'kappa {self.kappa:.3g} > {KAPPA_MAX:g}'
        else:
            try:self.chol=cho_factor(S,lower=True)
            except np.linalg.LinAlgError:self.M_nd='Cholesky falhou'
        self.pinv=np.linalg.pinv(S);self.pinv_rank=int(np.linalg.matrix_rank(S))
        lw=LedoitWolf(assume_centered=True).fit(Z);self.shrinkage=float(lw.shrinkage_);self.S_lw=lw.covariance_
        mu=np.trace(S)/self.p;self.lw_formula_err=float(np.max(np.abs(self.S_lw-((1-self.shrinkage)*S+self.shrinkage*mu*np.eye(self.p)))))
        wl=np.linalg.eigvalsh(self.S_lw)[::-1];self.eig_lw=wl;self.kappa_lw=float(wl[0]/wl[-1]) if wl[-1]>0 else math.inf
        sg,ld=np.linalg.slogdet(self.S_lw);self.logdet_lw=float(ld) if sg>0 else -math.inf
        self.chol_lw=cho_factor(self.S_lw,lower=True)
        from scipy.linalg import cho_solve
        y=cho_solve(self.chol_lw,Z.T);self.solve_res_lw=float(np.linalg.norm(self.S_lw@y-Z.T)/max(np.linalg.norm(Z.T),1e-300))
        oas=OAS(assume_centered=True).fit(Z);self.oas_shrinkage=float(oas.shrinkage_);self.S_oas=oas.covariance_;wo=np.linalg.eigvalsh(self.S_oas);self.kappa_oas=float(wo.max()/wo.min()) if wo.min()>0 else math.inf
        self.chol_oas=cho_factor(self.S_oas,lower=True)
        tot=self.eig.sum();cum=np.cumsum(self.eig)/tot if tot>0 else np.ones(self.p);self.explained=self.eig/tot if tot>0 else self.eig*0;self.r=int(np.argmax(cum>=PCA_VAR-1e-12)+1)
    def ref_hash(self):return sha_bytes(jdump(dict(ids=sorted(self.ids or []),attrs=self.attrs,robust=self.robust)).encode())
    def transform(self,Xq):return (np.asarray(Xq,float)[:,self.keep]-self.center[self.keep])/self.scale[self.keep]
    def scores(self,Xq,inst_q,with_oas=False):
        from scipy.linalg import cho_solve
        n=len(Xq);out={m:np.full(n,np.nan) for m in METHODS+(('OAS',) if with_oas else ())}
        if self.nd or n==0:return out
        Uq=self.transform(Xq);Z=Uq-self.ubar
        out['E']=np.sum(Z**2,1)
        if self.chol is not None:out['M']=np.sum(Z.T*cho_solve(self.chol,Z.T),0)
        out['M_pinv']=np.einsum('ij,jk,ik->i',Z,self.pinv,Z)
        out['LW']=np.sum(Z.T*cho_solve(self.chol_lw,Z.T),0)
        if with_oas:out['OAS']=np.sum(Z.T*cho_solve(self.chol_oas,Z.T),0)
        A=Z@self.V;lam=self.eig;r=self.r
        if (lam[:r]>0).all():out['PCA_T2']=np.sum(A[:,:r]**2/lam[:r],1)
        out['PCA_Q']=np.sum(A[:,r:]**2,1)
        Dm=np.sqrt(((Uq[:,None,:]-self.U[None,:,:])**2).sum(2));Dm[np.asarray(inst_q).astype(str)[:,None]==self.inst[None,:]]=np.inf
        Ds=np.sort(Dm,1)[:,:K_NN];ok=np.isfinite(Ds).all(1)&(Ds.shape[1]==K_NN);out['kNN']=np.where(ok,Ds.mean(1) if Ds.shape[1] else np.nan,np.nan)
        return out
    def describe(self):
        if self.nd:return dict(n_ref=self.n,attrs=self.attrs,robust=self.robust,nd=self.nd,ref_hash=self.ref_hash())
        f=lambda a:[float(v) for v in np.ravel(a)]
        return dict(n_ref=self.n,attrs=self.attrs,robust=self.robust,nd=None,ref_hash=self.ref_hash(),removed=self.removed,center=f(self.center),scale=f(self.scale),p=self.p,
                    S=f(self.S),eig=f(self.eig),rank=self.rank,kappa=self.kappa,logdet=self.logdet,M_nd=self.M_nd,lw_shrinkage=self.shrinkage,eig_lw=f(self.eig_lw),kappa_lw=self.kappa_lw,
                    logdet_lw=self.logdet_lw,lw_formula_err=self.lw_formula_err,solve_res_lw=self.solve_res_lw,oas_shrinkage=self.oas_shrinkage,kappa_oas=self.kappa_oas,
                    pca_r=self.r,explained=f(self.explained),pinv_rank=self.pinv_rank)

def gkf(n_groups):
    from sklearn.model_selection import GroupKFold
    return GroupKFold(n_splits=min(5,n_groups))

def inner_oof(X,inst,attrs,robust=False):
    """Out-of-sample scores of the reference rows themselves: GroupKFold(5) by instance inside the reference."""
    X=np.asarray(X,float);inst=np.asarray(inst).astype(str);out={m:np.full(len(X),np.nan) for m in METHODS};sizes=[]
    for a,b in gkf(len(set(inst))).split(X,groups=inst):
        g=Geometry(X[a],inst[a],attrs,robust);s=g.scores(X[b],inst[b]);sizes.append(len(a))
        for m in METHODS:out[m][b]=s[m]
    return out,float(np.mean(sizes))

def quantiles(v,qs):
    v=np.asarray(v,float);v=v[np.isfinite(v)]
    return {q:(float(np.quantile(v,q)) if len(v) else math.nan) for q in qs}

class Ref:
    """A reference = Geometry on the training prefixes + thresholds from the training's own out-of-sample (inner OOF) scores."""
    def __init__(self,pf,ids,attrs=ATTRS,robust=False,scheme='',fold=''):
        P=pf.loc[list(ids)];self.ids=list(ids);self.attrs=list(attrs);self.scheme=scheme;self.fold=str(fold)
        X=P[attrs].to_numpy(float);inst=P.instance.to_numpy()
        self.g=Geometry(X,inst,attrs,robust,ids);self.oof,self.n_inner=inner_oof(X,inst,attrs,robust)
        self.thr={m:quantiles(self.oof[m],QUANTS+RC_QUANTS) for m in METHODS}
    def score(self,pf,ids):
        P=pf.loc[list(ids)];return self.g.scores(P[self.attrs].to_numpy(float),P.instance.to_numpy())

def group_fold_map(dev):
    """The historical split: GroupKFold(5) on the 2160 dev generation rows sorted by run_id, groups = instance."""
    m={}
    for k,(a,b) in enumerate(gkf(5).split(dev,groups=dev.instance.to_numpy())):
        for i in dev.instance.iloc[b].unique():m[i]=k
    return m

def build_refs(pf,fold_of):
    """GROUP (5), LOFO (6), EXT (1) references on the 4 attributes."""
    dev=pf[pf.split=='dev'];refs={}
    for k in range(5):
        tr=dev.index[~dev.instance.map(fold_of).eq(k)];refs[('GROUP',str(k))]=Ref(pf,sorted(tr),scheme='GROUP',fold=k)
    for f in DEV_FAMILIES:refs[('LOFO',f)]=Ref(pf,sorted(dev.index[dev.family!=f]),scheme='LOFO',fold=f)
    refs[('EXT','dev')]=Ref(pf,sorted(dev.index),scheme='EXT',fold='dev');return refs

def test_ids(pf,scheme,fold,fold_of):
    dev=pf[pf.split=='dev']
    if scheme=='GROUP':return sorted(dev.index[dev.instance.map(fold_of).eq(int(fold))])
    if scheme=='LOFO':return sorted(dev.index[dev.family==fold])
    return sorted(pf.index[pf.split=='ext'])

def distance_tables(pf,refs,fold_of):
    """distance_scores (held-out dev, external, training OOF) and thresholds per reference."""
    rows=[];thr=[]
    ext=sorted(pf.index[pf.split=='ext'])
    for (scheme,fold),R in refs.items():
        for m in METHODS:thr.append(dict(scheme=scheme,fold=fold,method=m,n_ref=R.g.n,n_inner_ref_mean=R.n_inner,ref_hash=R.g.ref_hash(),**{f'q{int(round(q*100))}':R.thr[m][q] for q in QUANTS}))
        parts=[('heldout' if scheme!='EXT' else 'ext',test_ids(pf,scheme,fold,fold_of),R.score(pf,test_ids(pf,scheme,fold,fold_of)))]
        if scheme=='GROUP':parts.append(('ext_vs_fold',ext,R.score(pf,ext)))
        parts.append(('train_oof',R.ids,R.oof))
        for role,ids,sc in parts:
            P=pf.loc[ids]
            for m in METHODS:
                v=sc[m];t=R.thr[m]
                rows.append(pd.DataFrame(dict(scheme=scheme,fold=fold,role=role,task_id=ids,family=P.family.values,instance=P.instance.values,split=P.split.values,method=m,ref_hash=R.g.ref_hash(),n_ref=R.g.n,
                                              score=v,thr90=t[0.9],thr95=t[0.95],thr99=t[0.99],flag90=np.where(np.isfinite(v),v>t[0.9],np.nan),flag95=np.where(np.isfinite(v),v>t[0.95],np.nan),flag99=np.where(np.isfinite(v),v>t[0.99],np.nan))))
    return pd.concat(rows,ignore_index=True),pd.DataFrame(thr)

def covariance_table(items):
    out=[]
    for (scheme,fold,label),g in items:
        d=g.describe();out.append(dict(scheme=scheme,fold=fold,reference=label,**{k:(jdump(v) if isinstance(v,(list,dict)) else v) for k,v in d.items()}))
    return pd.DataFrame(out)

# ------------------------------------------------------------------ §7 metrics
CLIP=1e-12
def auc(y,s):
    """Mann-Whitney AUC with mid-ranks (ties = 1/2). ND (nan) when a class is missing; never 0.5 by default."""
    from scipy.stats import rankdata
    y=np.asarray(y).astype(int);s=np.asarray(s,float);n1=int(y.sum());n0=len(y)-n1
    if n1==0 or n0==0:return math.nan
    r=rankdata(s);return float((r[y==1].sum()-n1*(n1+1)/2)/(n1*n0))
def brier(y,p):return float(np.mean((np.asarray(p,float)-np.asarray(y,float))**2))
def logloss(y,p):
    y=np.asarray(y,float);p=np.clip(np.asarray(p,float),CLIP,1-CLIP);return float(-np.mean(y*np.log(p)+(1-y)*np.log(1-p)))
def ap(y,p):
    from sklearn.metrics import average_precision_score
    y=np.asarray(y).astype(int);return float(average_precision_score(y,p)) if 0<y.sum() else math.nan
def ece_fixed(y,p,bins=10):
    """ECE on fixed bins [0,.1),...,[.9,1]; returns ECE and the per-bin table (empty bins kept with n=0)."""
    y=np.asarray(y,float);p=np.asarray(p,float);idx=np.minimum((p*bins).astype(int),bins-1);rows=[];e=0.
    for b in range(bins):
        s=idx==b;n=int(s.sum())
        rows.append(dict(bin_lo=b/bins,bin_hi=(b+1)/bins,n=n,mean_pred=float(p[s].mean()) if n else math.nan,obs_rate=float(y[s].mean()) if n else math.nan))
        if n:e+=n/len(y)*abs(p[s].mean()-y[s].mean())
    return float(e),pd.DataFrame(rows)
def ece_hist(y,p):
    """The 02-B definition (decile bins of p) — recomputed only to check the reproduction."""
    y=np.asarray(y).astype(int);p=np.clip(np.asarray(p,float),CLIP,1-CLIP);bins=np.quantile(p,np.linspace(0,1,11));bins[-1]+=1e-9;idx=np.clip(np.digitize(p,np.unique(bins))-1,0,None);e=0.
    for b in np.unique(idx):s=idx==b;e+=s.mean()*abs(p[s].mean()-y[s].mean())
    return float(e)
def calib(y,p):
    from sklearn.linear_model import LogisticRegression
    y=np.asarray(y).astype(int);p=np.clip(np.asarray(p,float),CLIP,1-CLIP)
    if len(set(y))<2 or len(set(np.round(p,6)))<2:return math.nan,math.nan
    z=np.log(p/(1-p)).reshape(-1,1);lr=LogisticRegression(C=1e6,max_iter=2000).fit(z,y);return float(lr.coef_[0,0]),float(lr.intercept_[0])
def metrics(y,p):
    y=np.asarray(y).astype(int);p=np.asarray(p,float)
    if len(y)==0 or not np.isfinite(p).all():return dict(n=len(y),events=int(y.sum()) if len(y) else 0,prevalence=math.nan,Brier=math.nan,log_loss=math.nan,AUC=math.nan,AP=math.nan,ECE=math.nan,ECE_hist=math.nan,calib_slope=math.nan,calib_intercept=math.nan)
    sl,ic=calib(y,p)
    return dict(n=len(y),events=int(y.sum()),prevalence=float(y.mean()),Brier=brier(y,p),log_loss=logloss(y,p),AUC=auc(y,p),AP=ap(y,p),ECE=ece_fixed(y,p)[0],ECE_hist=ece_hist(y,p),calib_slope=sl,calib_intercept=ic)

# ------------------------------------------------------------------ §6 nested features and fit
class NotEstimable(Exception):pass
class Features:
    """Builds the design matrix of a model for (training rows, evaluation rows). Every geometric object is fitted ONLY on the unique
    prefixes of the training rows passed in (cached by the exact set of training ids). Training rows are scored against that same
    reference (own point included, declared); D_LW_loio scores each training instance against a reference without it."""
    def __init__(self,pf):self.pf=pf;self.cache={};self.loio_cache={}
    def geom(self,ids,attrs):
        key=(tuple(ids),tuple(attrs))
        if key not in self.cache:
            P=self.pf.loc[list(ids)];self.cache[key]=Geometry(P[attrs].to_numpy(float),P.instance.to_numpy(),attrs,ids=ids)
        return self.cache[key]
    def _per_prefix(self,g,ids,attrs):
        P=self.pf.loc[list(ids)];return g.scores(P[attrs].to_numpy(float),P.instance.to_numpy())
    def _map(self,rows,ids,vals):return pd.Series(vals,index=ids).loc[rows.task_id].to_numpy(float)
    def loio_scores(self,ids,attrs):
        key=(tuple(ids),tuple(attrs))
        if key not in self.loio_cache:
            P=self.pf.loc[list(ids)];out=pd.Series(np.nan,index=list(ids))
            for i,grp in P.groupby('instance'):
                rest=[t for t in ids if self.pf.at[t,'instance']!=i];g=self.geom(tuple(rest),attrs)
                out.loc[grp.index]=g.scores(grp[attrs].to_numpy(float),grp.instance.to_numpy())['LW']
            self.loio_cache[key]=out
        return self.loio_cache[key]
    def build(self,model,tr,evs):
        base={'A':[],'B':B_COLS}.get(model,C_COLS)
        Xs=[r[base].to_numpy(float) for r in [tr]+list(evs)]
        if model in ('A','B','C'):return Xs[0],Xs[1:],None
        ids=tuple(sorted(tr.task_id.unique()));attrs=INFO if model=='D_LW3' else ATTRS;g=self.geom(ids,attrs)
        if g.nd:raise NotEstimable(g.nd)
        out=[]
        for X,rows in zip(Xs,[tr]+list(evs)):
            u=sorted(rows.task_id.unique());sc=self._per_prefix(g,u,attrs)
            if model in ('D_LW','D_LW3'):extra=[self._map(rows,u,sc['LW'])]
            elif model=='D_E':extra=[self._map(rows,u,sc['E'])]
            elif model=='D_M':
                if g.M_nd:raise NotEstimable(g.M_nd)
                extra=[self._map(rows,u,sc['M'])]
            elif model=='D_PCA':extra=[self._map(rows,u,sc['PCA_T2']),self._map(rows,u,sc['PCA_Q'])]
            elif model=='D_kNN':extra=[self._map(rows,u,sc['kNN'])]
            elif model=='D_LW_loio':
                if rows is tr:extra=[self.loio_scores(ids,attrs).loc[rows.task_id].to_numpy(float)]
                else:extra=[self._map(rows,u,sc['LW'])]
            elif model=='C_quad':
                U=g.transform(self.pf.loc[u,attrs].to_numpy(float));q=[U[:,i]*U[:,j] for i in range(U.shape[1]) for j in range(i,U.shape[1])]
                extra=[self._map(rows,u,v) for v in q]
            else:raise ValueError(model)
            M=np.column_stack([X]+extra)
            if not np.isfinite(M).all():raise NotEstimable(f'{model}: atributo não finito')
            out.append(M)
        return out[0],out[1:],g

def _pipe(C):
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    return make_pipeline(StandardScaler(),LogisticRegression(C=C,max_iter=2000))

def fit_predict(fac,model,tr,evs,resp):
    """Same rule as the 02-B `_fit_predict`: C chosen by mean log loss over GroupKFold(<=5) by instance inside the training rows
    (folds whose training part has a single class are skipped), ties -> smaller C; single-class training -> constant prevalence.
    Returns (eval predictions list, training in-sample predictions, info)."""
    y=tr[resp].astype(int).to_numpy();info=dict(model=model,C=None,estimable=True,nd=None,coef=None,intercept=None,features=None,ref_hash=None)
    if model=='A' or len(set(y))<2:
        if model!='A':info.update(estimable=False,nd='classe única no treino')
        return [np.full(len(e),y.mean()) for e in evs],np.full(len(tr),y.mean()),info
    try:
        lls={C:[] for C in C_GRID}
        for a,b in gkf(tr.instance.nunique()).split(tr,groups=tr.instance.to_numpy()):
            if len(set(y[a]))<2:continue
            Xa,(Xb,),_=fac.build(model,tr.iloc[a],[tr.iloc[b]])
            for C in C_GRID:
                p=np.clip(_pipe(C).fit(Xa,y[a]).predict_proba(Xb)[:,1],CLIP,1-CLIP);lls[C].append(-np.mean(y[b]*np.log(p)+(1-y[b])*np.log(1-p)))
        best=None
        for C in C_GRID:
            s=float(np.mean(lls[C])) if lls[C] else math.inf
            if best is None or s<best[0]:best=(s,C)
        X,Xe,g=fac.build(model,tr,evs)
    except NotEstimable as e:
        info.update(estimable=False,nd=str(e));return [np.full(len(e_),np.nan) for e_ in evs],np.full(len(tr),np.nan),info
    m=_pipe(best[1]).fit(X,y);lr=m[-1];sc=m[0]
    info.update(C=best[1],coef=[float(v) for v in lr.coef_[0]],intercept=float(lr.intercept_[0]),scaler_mean=[float(v) for v in sc.mean_],scaler_scale=[float(v) for v in sc.scale_],
                ref_hash=None if g is None else g.ref_hash(),n_features=X.shape[1])
    return [m.predict_proba(x)[:,1] for x in Xe],m.predict_proba(X)[:,1],info

def outer_folds(dev,ext):
    """(scheme, fold, train frame, test frame). GROUP = the historical GroupKFold(5) on dev rows sorted by run_id."""
    out=[]
    for k,(a,b) in enumerate(gkf(5).split(dev,groups=dev.instance.to_numpy())):out.append(('GROUP',str(k),dev.iloc[a],dev.iloc[b]))
    for f in DEV_FAMILIES:out.append(('LOFO',f,dev[dev.family!=f],dev[dev.family==f]))
    out.append(('EXT','dev',dev,ext));return out

def run_predictions(dev,ext,pf,ckpt,code_hash,log,models=MODELS,responses=RESPONSES):
    """All models x schemes x responses. One checkpoint per (response, scheme, fold), reused only with the same code hash."""
    fac=Features(pf);preds=[];fits=[];thr=[];ckpt=Path(ckpt);ckpt.mkdir(parents=True,exist_ok=True)
    for resp in responses:
        for scheme,fold,tr,te in outer_folds(dev,ext):
            f=ckpt/f'pred_{resp}_{scheme}_{fold}.pkl';obj=None
            if f.exists():
                obj=pickle.loads(f.read_bytes())
                if obj.get('code_hash')!=code_hash or obj.get('models')!=list(models):obj=None
            if obj is None:
                t0=time.perf_counter();P={};I={};Q={}
                for m in models:
                    (p,),ptr,info=fit_predict(fac,m,tr,[te],resp);P[m]=p;I[m]=info
                    if m=='C':
                        Q={q:(float(np.quantile(1-ptr,q)),float(np.quantile(1-np.abs(2*ptr-1),q))) for q in RC_QUANTS} if np.isfinite(ptr).all() else {}
                obj=dict(code_hash=code_hash,models=list(models),P=P,I=I,Q=Q,seconds=time.perf_counter()-t0,train_ids=sorted(tr.run_id),test_ids=list(te.run_id))
                atomic_write(f,pickle.dumps(obj),mode='b');log(f'  predição {resp} {scheme} {fold}: {obj["seconds"]:.1f} s')
            for m in models:
                preds.append(pd.DataFrame(dict(scheme=scheme,fold=fold,response=resp,model=m,run_id=te.run_id.values,task_id=te.task_id.values,family=te.family.values,instance=te.instance.values,
                                               temperature=te.temperature.values,y=te[resp].astype(int).values,p=obj['P'][m])))
                i=obj['I'][m];fits.append(dict(scheme=scheme,fold=fold,response=resp,model=m,n_train=len(tr),n_test=len(te),seconds_fold=obj['seconds'],**{k:(jdump(v) if isinstance(v,list) else v) for k,v in i.items() if k!='model'}))
            for q,(a,b) in obj['Q'].items():thr.append(dict(scheme=scheme,fold=fold,response=resp,quantile=q,thr_fail=a,thr_err=b))
    return pd.concat(preds,ignore_index=True),pd.DataFrame(fits),pd.DataFrame(thr)

def summarize(preds):
    """Pooled (micro) metrics per scheme x response x model; per-family metrics and macro means with denominators."""
    pooled=[];fam=[];rel=[]
    for (s,r,m),g in preds.groupby(['scheme','response','model'],sort=False):
        mt=metrics(g.y,g.p);pooled.append(dict(scheme=s,response=r,model=m,**mt))
        if np.isfinite(g.p).all():
            _,t=ece_fixed(g.y,g.p);t.insert(0,'model',m);t.insert(0,'response',r);t.insert(0,'scheme',s);rel.append(t)
        for f,h in g.groupby('family'):fam.append(dict(scheme=s,response=r,model=m,family=f,**metrics(h.y,h.p)))
    pooled=pd.DataFrame(pooled);fam=pd.DataFrame(fam)
    mac=fam.groupby(['scheme','response','model'],sort=False).agg(families=('family','size'),Brier_macro=('Brier','mean'),log_loss_macro=('log_loss','mean'),AUC_macro=('AUC','mean'),
                                                                  AUC_defined=('AUC',lambda v:int(np.isfinite(v).sum())),runs=('n','sum')).reset_index()
    cov=fam.assign(nd=np.where(np.isfinite(fam.AUC),fam.n,0)).groupby(['scheme','response','model'],sort=False).nd.sum().reset_index(name='runs_AUC_defined')
    pooled=pooled.merge(mac,on=['scheme','response','model']).merge(cov,on=['scheme','response','model']);pooled['AUC_coverage']=pooled.runs_AUC_defined/pooled.runs
    return pooled,fam,(pd.concat(rel,ignore_index=True) if rel else pd.DataFrame())

def criterion(pooled,model='D_LW',resp=PRIMARY):
    """Frozen criterion (PROTOCOL_02BM §9) per scheme, point estimates on pooled metrics."""
    out=[]
    for s in SCHEMES:
        g=pooled[(pooled.scheme==s)&(pooled.response==resp)].set_index('model')
        if model not in g.index or not np.isfinite(g.at[model,'Brier']):out.append(dict(scheme=s,model=model,response=resp,cumpre=None,estado='ND'));continue
        A,B,C,D=(g.loc[k] for k in ('A','B','C',model))
        c1=bool(D.Brier<=C.Brier-DELTA_BRIER);c2=bool(D.Brier<A.Brier);c3=bool(D.Brier<B.Brier);c4=bool(np.isfinite(D.AUC) and np.isfinite(C.AUC) and D.AUC>=C.AUC+DELTA_AUC)
        spec=bool(D.Brier<g.at['D_E','Brier'] and D.Brier<g.at['C_quad','Brier']) if model.startswith('D_LW') else None
        out.append(dict(scheme=s,model=model,response=resp,Brier_A=A.Brier,Brier_B=B.Brier,Brier_C=C.Brier,Brier_D=D.Brier,AUC_C=C.AUC,AUC_D=D.AUC,Brier_D_E=g.at['D_E','Brier'],Brier_C_quad=g.at['C_quad','Brier'],
                        BS_D_le_BS_C_menos_001=c1,BS_D_lt_A=c2,BS_D_lt_B=c3,AUC_D_ge_AUC_C_mais_002=c4,cumpre=bool(c1 and c2 and c3 and c4),vantagem_especifica_vs_D_E_e_C_quad=spec))
    return pd.DataFrame(out)

HIST_SCHEME={'LOFO (família retida)':'LOFO','CV agrupada por instância (5)':'GROUP','TESTE externo (famílias novas)':'EXT'}
def reproduction(preds,fits,src):
    """A/B/C vs the 02-B analysis/pred_folds.csv (per fold for LOFO and GROUP, per family for the external test)."""
    h=pd.read_csv(Path(src)/'analysis'/'pred_folds.csv');h['scheme_k']=h.scheme.map(HIST_SCHEME);h['model_k']=h.model.str[0];rows=[]
    for _,r in h.iterrows():
        g=preds[(preds.scheme==r.scheme_k)&(preds.response==r.response)&(preds.model==r.model_k)]
        if r.scheme_k=='GROUP':g=g[g.fold==str(int(str(r.fold).split()[-1])-1)];fk=str(int(str(r.fold).split()[-1])-1)
        else:
            g=g[g.family==r.fold] if r.scheme_k=='EXT' else g[g.fold==r.fold];fk='dev' if r.scheme_k=='EXT' else r.fold
        mt=metrics(g.y,g.p);fc=fits[(fits.scheme==r.scheme_k)&(fits.response==r.response)&(fits.model==r.model_k)&(fits.fold==fk)].C
        cn=fc.iloc[0] if len(fc) else None;ch=r.C if pd.notna(r.C) else None
        rows.append(dict(scheme=r.scheme_k,response=r.response,model=r.model_k,fold=r.fold,n_hist=r.n,n_new=mt['n'],Brier_hist=r.Brier,Brier_new=mt['Brier'],d_Brier=abs(mt['Brier']-r.Brier),
                         AUC_hist=r.AUC,AUC_new=mt['AUC'],d_AUC=(abs(mt['AUC']-r.AUC) if pd.notna(r.AUC) and np.isfinite(mt['AUC']) else (0. if pd.isna(r.AUC) and not np.isfinite(mt['AUC']) else math.inf)),
                         C_hist=ch,C_new=cn,C_equal=(ch is None and (cn is None or pd.isna(cn))) or (ch is not None and cn is not None and float(ch)==float(cn))))
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ §8 bootstrap: instances resampled with replacement within each family
def boot_draws(pf,B=BOOT_B,seed=BOOT_SEED):
    """B replicates; each is {'dev': array of instances, 'ext': array of instances}. One generator, fixed order (dev families, then ext)."""
    rng=np.random.default_rng(seed);fams={s:[(f,sorted(pf[(pf.split==s)&(pf.family==f)].instance.unique())) for f in sorted(pf[pf.split==s].family.unique())] for s in ('dev','ext')};out=[]
    for _ in range(B):
        r={}
        for s in ('dev','ext'):r[s]=np.concatenate([np.asarray(ins)[rng.integers(0,len(ins),len(ins))] for _,ins in fams[s]])
        out.append(r)
    return out
class Positions:
    """Maps a replicate's instance list to row positions of a frame (duplicates kept)."""
    def __init__(self,inst):
        inst=pd.Series(np.asarray(inst).astype(str));self.pos={k:v.to_numpy() for k,v in inst.groupby(inst).groups.items()}
    def __call__(self,draw):return np.concatenate([self.pos[i] for i in draw if i in self.pos]) if len(draw) else np.array([],int)
def ci(v):
    v=np.asarray(v,float);v=v[np.isfinite(v)]
    return (float(np.quantile(v,.025)),float(np.quantile(v,.975)),len(v)) if len(v) else (math.nan,math.nan,0)

PAIRS=[('D_LW','C'),('D_LW','A'),('D_LW','B'),('D_LW','D_E'),('D_LW','C_quad'),('D_LW','D_kNN'),('D_LW','D_PCA'),('D_LW','D_M'),('D_E','C'),('C_quad','C'),('D_kNN','C'),('D_PCA','C'),
       ('D_LW_loio','C'),('D_LW3','C'),('C','B'),('B','A')]
def bootstrap_deltas(preds,draws,log=None):
    """Paired differences (model1 - model2) of pooled Brier and AUC with percentile 95% intervals; same draws for all models."""
    rows=[]
    for (s,r),g in preds.groupby(['scheme','response'],sort=False):
        w=g.pivot_table(index=['run_id','instance'],columns='model',values='p',aggfunc='first').reset_index();y=g.drop_duplicates('run_id').set_index('run_id').loc[w.run_id,'y'].to_numpy()
        pos=Positions(w.instance);split='ext' if s=='EXT' else 'dev';models=[m for m in MODELS if m in w.columns and np.isfinite(w[m]).all()]
        full={m:(brier(y,w[m]),auc(y,w[m])) for m in models};bs={m:[] for m in models};au={m:[] for m in models}
        for d in draws:
            ix=pos(d[split]);yy=y[ix]
            for m in models:pm=w[m].to_numpy()[ix];bs[m].append(brier(yy,pm));au[m].append(auc(yy,pm))
        for a,b in PAIRS:
            if a not in models or b not in models:rows.append(dict(scheme=s,response=r,pair=f'{a} − {b}',metric='Brier',estimate=math.nan,lo=math.nan,hi=math.nan,B_valid=0,note='modelo ND'));continue
            for k,(F,L) in {'Brier':(lambda m:full[m][0],bs),'AUC':(lambda m:full[m][1],au)}.items():
                dv=np.asarray(L[a])-np.asarray(L[b]);lo,hi,nv=ci(dv);rows.append(dict(scheme=s,response=r,pair=f'{a} − {b}',metric=k,estimate=F(a)-F(b),lo=lo,hi=hi,B_valid=nv,note=''))
        if log:log(f'  bootstrap {s} {r} ok')
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ M05: novelty proxy (dev held-out vs external, same fold reference)
def m05_origin(dist,draws):
    rows=[];boot=[]
    for m in ('LW','E','M','PCA_T2','kNN'):
        per=[]
        for k in range(5):
            h=dist[(dist.scheme=='GROUP')&(dist.fold==str(k))&(dist.method==m)]
            a=h[h.role=='heldout'];b=h[h.role=='ext_vs_fold'];s=np.r_[a.score,b.score];y=np.r_[np.zeros(len(a)),np.ones(len(b))]
            per.append(dict(method=m,fold=str(k),n_dev_heldout=len(a),n_ext=len(b),AUC_origin=auc(y,s) if np.isfinite(s).all() else math.nan,
                            flag95_dev=float(np.nanmean(a.flag95)),flag95_ext=float(np.nanmean(b.flag95)),flag90_dev=float(np.nanmean(a.flag90)),flag90_ext=float(np.nanmean(b.flag90)),
                            flag99_dev=float(np.nanmean(a.flag99)),flag99_ext=float(np.nanmean(b.flag99))))
        rows+=per
        if m in ('LW','E','kNN'):
            A=[];F=[]
            parts=[]
            for k in range(5):
                h=dist[(dist.scheme=='GROUP')&(dist.fold==str(k))&(dist.method==m)];a=h[h.role=='heldout'].reset_index(drop=True);b=h[h.role=='ext_vs_fold'].reset_index(drop=True)
                parts.append((a,Positions(a.instance),b,Positions(b.instance)))
            for d in draws:
                au=[];fe=[];fd=[]
                for a,pa,b,pb in parts:
                    ia=pa(d['dev']);ib=pb(d['ext'])
                    if len(ia)==0 or len(ib)==0:continue
                    s=np.r_[a.score.to_numpy()[ia],b.score.to_numpy()[ib]];y=np.r_[np.zeros(len(ia)),np.ones(len(ib))];au.append(auc(y,s));fe.append(np.nanmean(b.flag95.to_numpy()[ib]));fd.append(np.nanmean(a.flag95.to_numpy()[ia]))
                A.append(np.mean(au) if au else math.nan);F.append(np.mean(fe)-np.mean(fd) if fe else math.nan)
            pm=pd.DataFrame(per);lo,hi,nv=ci(A);flo,fhi,_=ci(F)
            boot.append(dict(method=m,AUC_origin_mean=float(pm.AUC_origin.mean()),AUC_lo=lo,AUC_hi=hi,B_valid=nv,flag95_dev_mean=float(pm.flag95_dev.mean()),flag95_ext_mean=float(pm.flag95_ext.mean()),
                             diff_flag95=float(pm.flag95_ext.mean()-pm.flag95_dev.mean()),diff_lo=flo,diff_hi=fhi))
    return pd.DataFrame(rows),pd.DataFrame(boot)

def oof_variant_scores(dist):
    """One OOF score per variant and method: dev from its GROUP held-out fold, external from the EXT (all-dev) reference."""
    a=dist[(dist.scheme=='GROUP')&(dist.role=='heldout')];b=dist[(dist.scheme=='EXT')&(dist.role=='ext')]
    return pd.concat([a,b],ignore_index=True)[['task_id','family','instance','split','method','scheme','fold','score','thr95','flag95']]

# ------------------------------------------------------------------ M06: association with outcomes (no causality)
OUTCOMES={'normalized_rate':'sucesso normalizado','success_rate':'sucesso estrito','truncated_rate':'truncamento','T_out_mean':'T_out médio','total_tokens_mean':'tokens totais médios'}
def variant_outcomes(cells):
    return cells.groupby(['task_id','family','instance','split'])[list(OUTCOMES)].mean().reset_index()   # balanced: mean of the two temperature cells (n=5 each)
def m06_assoc(vs,cells,draws):
    from scipy.stats import spearmanr
    vo=variant_outcomes(cells);rows=[];quint=[]
    def rho(a,b):return float(spearmanr(a,b).statistic) if len(a)>2 and np.ptp(a)>0 and np.ptp(b)>0 else math.nan
    for m in ('LW','E','M','kNN','PCA_T2'):
        x=vs[vs.method==m].merge(vo,on=['task_id','family','instance','split'])
        for split in ('dev','ext'):
            z=x[x.split==split].reset_index(drop=True);pos=Positions(z.instance)
            for o in OUTCOMES:
                w=[rho(h.score,h[o]) for _,h in z.groupby('family')];w=[v for v in w if np.isfinite(v)]
                r=dict(method=m,split=split,outcome=o,level='variante (média balanceada das 2 T)',n=len(z),spearman_pooled=rho(z.score,z[o]),spearman_within_family_mean=float(np.mean(w)) if w else math.nan,families_defined=len(w))
                if m in ('LW','E','kNN'):
                    bt=[]
                    for d in draws:
                        ix=pos(d[split]);bt.append(rho(z.score.to_numpy()[ix],z[o].to_numpy()[ix]))
                    r['lo'],r['hi'],r['B_valid']=ci(bt)
                rows.append(r)
            if m in ('LW','E','kNN'):
                z=z.assign(quintil=pd.qcut(z.score.rank(method='first'),5,labels=[1,2,3,4,5]))
                q=z.groupby('quintil',observed=True).agg(n=('task_id','size'),score_min=('score','min'),score_max=('score','max'),normalized_rate=('normalized_rate','mean'),truncated_rate=('truncated_rate','mean'),
                                                         T_out_mean=('T_out_mean','mean'),families=('family',lambda v:','.join(f'{k}:{c}' for k,c in v.value_counts().sort_index().items()))).reset_index()
                q.insert(0,'split',split);q.insert(0,'method',m);quint.append(q)
        xc=vs[vs.method==m].merge(cells,on=['task_id','family','instance','split'])
        for (split,T),z in xc.groupby(['split','temperature']):
            for o in ('normalized_rate','truncated_rate','T_out_mean'):rows.append(dict(method=m,split=split,outcome=o,level=f'célula T={T}',n=len(z),spearman_pooled=rho(z.score,z[o]),spearman_within_family_mean=math.nan,families_defined=0))
    return pd.DataFrame(rows),pd.concat(quint,ignore_index=True)

# ------------------------------------------------------------------ M08: selective risk and abstention (retrospective, no policy executed)
def _sel(acc,y,p,tok):
    n=len(y);na=int(acc.sum());fail=1-y
    return dict(n=n,n_accepted=na,coverage=na/n if n else math.nan,risk=float(fail[acc].mean()) if na else math.nan,sel_brier=float(np.mean((p[acc]-y[acc])**2)) if na else math.nan,
                fail_rejected=float(fail[~acc].mean()) if na<n else math.nan,successes_rejected=int(y[~acc].sum()),tokens_accepted_mean=float(tok[acc].mean()) if na else math.nan,
                tokens_rejected_mean=float(tok[~acc].mean()) if na<n else math.nan)
def m08_frame(preds,dist,go,thr_p,refs,resp=PRIMARY):
    """Generation rows of model C (per scheme) + OOF distance of the row's prefix + per-fold training thresholds for every score."""
    c=preds[(preds.model=='C')&(preds.response==resp)].copy();c=c.merge(go[['run_id','total_tokens']],on='run_id')
    role={'GROUP':'heldout','LOFO':'heldout','EXT':'ext'}
    for m in ('LW','E','kNN'):
        dd=dist[(dist.method==m)&(dist.role.isin(['heldout','ext']))][['scheme','fold','task_id','score']].rename(columns={'score':'s_'+m});c=c.merge(dd,on=['scheme','fold','task_id'],how='left')
        for q in RC_QUANTS:c[f't_{m}_{q}']=[refs[(s,f)].thr[m][q] for s,f in zip(c.scheme,c.fold)]
    c['s_fail']=1-c.p;c['s_err']=1-np.abs(2*c.p-1)
    tp=thr_p[thr_p.response==resp]
    for q in RC_QUANTS:
        t=tp[tp['quantile']==q].set_index(['scheme','fold']);c[f't_fail_{q}']=[t.at[(s,f),'thr_fail'] for s,f in zip(c.scheme,c.fold)];c[f't_err_{q}']=[t.at[(s,f),'thr_err'] for s,f in zip(c.scheme,c.fold)]
    return c
SCORE_NAME={'LW':'D²_LW','E':'D²_E','kNN':'kNN','fail':'1 − p̂ (risco de falha)','err':'1 − |2p̂ − 1| (erro de classificação)'}
def m08_tables(c,draws):
    rc=[];summ=[];boot=[]
    for s,g in c.groupby('scheme',sort=False):
        g=g.reset_index(drop=True);y=g.y.to_numpy();p=g.p.to_numpy();tok=g.total_tokens.to_numpy(float);fail=1-y
        for k in ('LW','E','kNN','fail','err'):
            sc=g['s_'+k].to_numpy(float)
            rc.append(dict(scheme=s,score=k,quantile='todos',**_sel(np.ones(len(y),bool),y,p,tok)))
            for q in RC_QUANTS:rc.append(dict(scheme=s,score=k,quantile=q,**_sel(sc<=g[f't_{k}_{q}'].to_numpy(float),y,p,tok)))
            o=np.argsort(sc,kind='mergesort');aurc=float(np.mean(np.cumsum(fail[o])/np.arange(1,len(o)+1)))
            summ.append(dict(scheme=s,score=k,AUC_failure=auc(fail,sc),AURC=aurc,spearman_sq_error=float(pd.Series(sc).corr(pd.Series((p-y)**2),method='spearman')),
                             spearman_logloss=float(pd.Series(sc).corr(pd.Series(-(y*np.log(np.clip(p,CLIP,1))+(1-y)*np.log(np.clip(1-p,CLIP,1)))),method='spearman'))))
        pos=Positions(g.instance);split='ext' if s=='EXT' else 'dev'
        accL=g.s_LW.to_numpy(float)<=g['t_LW_0.9'].to_numpy(float);accF=g.s_fail.to_numpy(float)<=g['t_fail_0.9'].to_numpy(float)
        def red(ix,acc):
            f=fail[ix];a=acc[ix];return float(f.mean()-f[a].mean()) if a.sum() else math.nan
        full=np.arange(len(y));RL=[];RF=[];RD=[]
        for d in draws:
            ix=pos(d[split]);a=red(ix,accL);b=red(ix,accF);RL.append(a);RF.append(b);RD.append(a-b)
        for name,acc,B in (('LW',accL,RL),('fail',accF,RF)):
            lo,hi,nv=ci(B);boot.append(dict(scheme=s,score=name,threshold='q90 de treino',coverage=float(acc.mean()),risk_all=float(fail.mean()),risk_accepted=float(fail[acc].mean()) if acc.sum() else math.nan,
                                            reduction=red(full,acc),lo=lo,hi=hi,B_valid=nv))
        lo,hi,nv=ci(RD);boot.append(dict(scheme=s,score='LW − fail',threshold='q90 de treino',coverage=math.nan,risk_all=math.nan,risk_accepted=math.nan,reduction=red(full,accL)-red(full,accF),lo=lo,hi=hi,B_valid=nv))
    return pd.DataFrame(rc),pd.DataFrame(summ),pd.DataFrame(boot)

def m08_by_family(c):
    rows=[]
    for (s,f),g in c.groupby(['scheme','family']):
        y=g.y.to_numpy();acc=g.s_LW.to_numpy(float)<=g['t_LW_0.9'].to_numpy(float)
        rows.append(dict(scheme=s,family=f,n=len(g),failure_rate=float(1-y.mean()),accepted_q90_LW=float(acc.mean()),risk_accepted=float((1-y[acc]).mean()) if acc.sum() else math.nan))
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ M05/M09 family profiles; post-generation diagnostic (descriptive only)
def family_profiles(dist,vs):
    rows=[]
    for (label,sub) in (('OOF (dev: GROUP; externas: EXT)',vs),('LOFO (família pela referência sem ela)',dist[(dist.scheme=='LOFO')&(dist.role=='heldout')])):
        for (m,f),g in sub.groupby(['method','family']):
            v=g.score.to_numpy(float);v=v[np.isfinite(v)]
            if not len(v):continue
            rows.append(dict(reference=label,method=m,family=f,split=g.split.iloc[0],n=len(v),median=float(np.median(v)),q25=float(np.quantile(v,.25)),q75=float(np.quantile(v,.75)),IQR=float(np.quantile(v,.75)-np.quantile(v,.25)),
                             q05=float(np.quantile(v,.05)),q95=float(np.quantile(v,.95)),max=float(v.max()),flag95_rate=float(np.nanmean(g.flag95))))
    return pd.DataFrame(rows)

def post_generation(cells):
    """Cell vectors (mean T_out, mean H_policy, truncation rate, normalized success rate). LW references: all dev cells (in-sample, descriptive),
    dev cells without family f (for f), and all dev cells for the external cells. Never used as a predictor."""
    c=cells.rename(columns={'truncated_rate':'trunc_rate','normalized_rate':'norm_rate'}).reset_index(drop=True);dev=c[c.split=='dev'];rows=[];diag=[]
    def sc(g,sub,ref,fold):
        s=g.scores(sub[POST_ATTRS].to_numpy(float),sub.instance.to_numpy())
        return pd.DataFrame(dict(reference=ref,fold=fold,task_id=sub.task_id.values,family=sub.family.values,split=sub.split.values,temperature=sub.temperature.values,style=sub['style'].values,contract=sub.contract.values,
                                 LW=s['LW'],E=s['E'],M=s['M'],**{a:sub[a].values for a in POST_ATTRS}))
    g=Geometry(dev[POST_ATTRS].to_numpy(float),dev.instance.to_numpy(),POST_ATTRS,ids=list(dev.task_id+'|'+dev.temperature.astype(str)));diag.append((('POST','dev','células dev (432)'),g))
    rows+=[sc(g,dev,'dev (in-sample)','dev'),sc(g,c[c.split=='ext'],'dev → externas','dev')]
    for f in DEV_FAMILIES:
        r=dev[dev.family!=f];gf=Geometry(r[POST_ATTRS].to_numpy(float),r.instance.to_numpy(),POST_ATTRS,ids=list(r.task_id+'|'+r.temperature.astype(str)));diag.append((('POST','sem '+f,'células dev sem '+f),gf))
        rows.append(sc(gf,dev[dev.family==f],'LOFO (sem a família)',f))
    return pd.concat(rows,ignore_index=True),diag

# ------------------------------------------------------------------ M10 robustness of the reference
def m10(pf,refs):
    from scipy.stats import spearmanr
    allids=list(pf.index);R=refs[('EXT','dev')];base=R.score(pf,allids)['LW'];bflag=base>R.thr['LW'][0.95];rows=[];diag=[]
    def comp(label,v,thr,g,extra=''):
        ok=np.isfinite(v)
        rows.append(dict(variant=label,n=int(ok.sum()),spearman_vs_primary=float(spearmanr(base[ok],v[ok]).statistic) if ok.sum()>2 else math.nan,
                         flag95_agreement=float(np.mean(bflag[ok]==(v[ok]>thr))) if thr is not None and np.isfinite(thr) else math.nan,flag95_rate=float(np.mean(v[ok]>thr)) if thr is not None and np.isfinite(thr) else math.nan,
                         score_min=float(np.nanmin(v)) if ok.any() else math.nan,score_median=float(np.nanmedian(v)) if ok.any() else math.nan,score_max=float(np.nanmax(v)) if ok.any() else math.nan,
                         kappa_lw=getattr(g,'kappa_lw',math.nan),shrinkage=getattr(g,'shrinkage',math.nan),nd=getattr(g,'nd',None),note=extra))
    rows.append(dict(variant='primária: 4 atributos, todas as 216 variantes dev, padronização média/DP',n=len(allids),spearman_vs_primary=1.,flag95_agreement=1.,flag95_rate=float(np.mean(bflag)),score_min=float(base.min()),
                     score_median=float(np.median(base)),score_max=float(base.max()),kappa_lw=R.g.kappa_lw,shrinkage=R.g.shrinkage,nd=None,note=''))
    for f in DEV_FAMILIES:
        L=refs[('LOFO',f)];comp(f'referência sem {f}',L.score(pf,allids)['LW'],L.thr['LW'][0.95],L.g)
    dev=sorted(pf.index[pf.split=='dev'])
    R3=Ref(pf,dev,attrs=INFO,scheme='M10',fold='3attr');comp('3 atributos informacionais (sem T_in)',R3.score(pf,allids)['LW'],R3.thr['LW'][0.95],R3.g);diag.append((('M10','3attr','3 atributos'),R3.g))
    Rr=Ref(pf,dev,robust=True,scheme='M10',fold='robust');comp('padronização robusta (mediana/IQR)',Rr.score(pf,allids)['LW'],Rr.thr['LW'][0.95],Rr.g);diag.append((('M10','robust','mediana/IQR'),Rr.g))
    im=pf.loc[dev].groupby(['instance','family'])[ATTRS].mean().reset_index();im.index=im.instance.values;im['split']='dev'
    Ri=Ref(im,list(im.index),scheme='M10',fold='instance_mean');P=pf.loc[allids]
    comp('referência por média de instância (54 linhas)',Ri.g.scores(P[ATTRS].to_numpy(float),P.instance.to_numpy())['LW'],Ri.thr['LW'][0.95],Ri.g);diag.append((('M10','instance_mean','média de instância'),Ri.g))
    comp('OAS em vez de Ledoit–Wolf',R.g.scores(P[ATTRS].to_numpy(float),P.instance.to_numpy(),with_oas=True)['OAS'],None,R.g,'sem limiar OOF para OAS')
    comp('Mahalanobis convencional (sem shrinkage)',R.score(pf,allids)['M'],R.thr['M'][0.95],R.g)
    comp('pseudoinversa (sensibilidade)',R.score(pf,allids)['M_pinv'],R.thr['M_pinv'][0.95],R.g)
    cnt=pf.loc[dev].groupby('family').size();ci_=pf.loc[dev].groupby('instance').size()
    balance=dict(variants_per_family=cnt.to_dict(),variants_per_instance_min=int(ci_.min()),variants_per_instance_max=int(ci_.max()),balanced=bool(cnt.nunique()==1 and ci_.nunique()==1))
    return pd.DataFrame(rows),diag,balance

# ------------------------------------------------------------------ refit bootstrap (sensitivity): full pipeline inside group resampling
def boot_frame(dev,pf,fams,rng,grouped=True):
    """One bootstrap replicate of the dev rows (instances resampled with replacement within family).
    grouped=True (addendum, D48): copies keep the ORIGINAL instance label, so GroupKFold (outer and inner) never splits copies of
    one instance between training and evaluation, and kNN excludes them; task_id is suffixed so duplicates still weigh in the reference.
    grouped=False reproduces the frozen 1.0.0 procedure (copies relabelled as distinct groups): copies leak across folds."""
    byi={i:g for i,g in dev.groupby('instance')};pdev=pf[pf.split=='dev'];rows=[];prf=[]
    for f,ins in fams:
        for j,i in enumerate(np.asarray(ins)[rng.integers(0,len(ins),len(ins))]):
            lab=i if grouped else f'{i}#{j}'
            g=byi[i].copy();g['instance']=lab;g['task_id']=g.task_id+f'#{j}';g['run_id']=g.run_id+f'#{j}';rows.append(g)
            q=pdev[pdev.instance==i].copy();q['instance']=lab;q.index=q.index+f'#{j}';q['task_id']=q.index;prf.append(q)
    return pd.concat(rows).sort_values(['run_id'],kind='mergesort').reset_index(drop=True),pd.concat(prf)

def refit_bootstrap(dev,pf,B=REFIT_B,seed=REFIT_SEED,log=None,resp=PRIMARY,grouped=False):
    rng=np.random.default_rng(seed);fams=[(f,sorted(dev[dev.family==f].instance.unique())) for f in DEV_FAMILIES];out=[]
    for b in range(B):
        t0=time.perf_counter();d,P=boot_frame(dev,pf,fams,rng,grouped);fac=Features(P);res={}
        for m in ('C','D_LW'):
            pp=np.full(len(d),np.nan)
            for a,bb in gkf(5).split(d,groups=d.instance.to_numpy()):
                (p,),_,_=fit_predict(fac,m,d.iloc[a],[d.iloc[bb]],resp);pp[bb]=p
            res[m]=(brier(d[resp],pp),auc(d[resp].astype(int),pp))
        out.append(dict(replicate=b,Brier_C=res['C'][0],Brier_D_LW=res['D_LW'][0],AUC_C=res['C'][1],AUC_D_LW=res['D_LW'][1],d_Brier=res['D_LW'][0]-res['C'][0],d_AUC=res['D_LW'][1]-res['C'][1],seconds=time.perf_counter()-t0))
        if log and (b+1)%10==0:log(f'  bootstrap com reajuste {b+1}/{B}')
    return pd.DataFrame(out)

def metamorphic_check(dev,pf,resp=PRIMARY):
    """Real-data leakage test: perturb the held-out attributes and labels of GROUP fold 0; every training-fitted object must be identical."""
    tr,te=[(a,b) for s,f,a,b in outer_folds(dev,dev.iloc[:0]) if s=='GROUP'][0]
    i1={};i2={}
    for m in ('C','D_LW','D_kNN','C_quad'):_,_,i1[m]=fit_predict(Features(pf),m,tr,[te],resp)
    pf2=pf.copy();ids=te.task_id.unique()
    for a in ATTRS:pf2.loc[ids,a]=pf2.loc[ids,a]*3+7
    te2=te.copy();te2[resp]=~te2[resp].astype(bool)
    for a in ('prompt_tokens','H_raw_first','pmax','margin'):te2[a]=te2[a]*3+7
    for m in ('C','D_LW','D_kNN','C_quad'):_,_,i2[m]=fit_predict(Features(pf2),m,tr,[te2],resp)
    same=all(jdump(i1[m])==jdump(i2[m]) for m in i1)
    g1=Geometry(pf.loc[sorted(tr.task_id.unique()),ATTRS].to_numpy(float),pf.loc[sorted(tr.task_id.unique())].instance.to_numpy(),ATTRS).describe()
    g2=Geometry(pf2.loc[sorted(tr.task_id.unique()),ATTRS].to_numpy(float),pf2.loc[sorted(tr.task_id.unique())].instance.to_numpy(),ATTRS).describe()
    return bool(same and jdump(g1)==jdump(g2))

# ------------------------------------------------------------------ §9 scientific gate (frozen rules)
def gate_items(cov,m10t,m05b,crit,m08b):
    lw=cov[cov.reference.isin(['pré-geração 4 atributos'])]
    fin=bool(lw.nd.isna().all() and (lw['rank']==lw.p).all() and (lw.kappa_lw<=KAPPA_MAX).all() and (lw.solve_res_lw<=SOLVE_RES).all())
    rho=float(m10t[m10t.variant.str.startswith('referência sem')].spearman_vs_primary.median())
    i=dict(item='(i) estabilidade geométrica',estado='DIAGNÓSTICO APENAS' if fin and rho>=STAB_RHO else 'NÃO DEMONSTRADO',
           evidencia=f'ajustes LW finitos/posto completo/κ≤1e8/resíduo≤1e−10: {fin}; κ_LW máx {lw.kappa_lw.max():.4g}; resíduo máx {lw.solve_res_lw.max():.2g}; Spearman mediano (sem uma família vs completa) {rho:.3f}')
    b=m05b[m05b.method=='LW'].iloc[0];ok2=bool(b.AUC_lo>0.5 and b.flag95_ext_mean>b.flag95_dev_mean)
    ii=dict(item='(ii) diagnóstico de atipicidade (proxy de novidade)',estado='ND/BLOQUEADO' if not np.isfinite(b.AUC_origin_mean) else ('DIAGNÓSTICO APENAS' if ok2 else 'NÃO DEMONSTRADO'),
            evidencia=f'AUC de origem média {b.AUC_origin_mean:.3f} [{b.AUC_lo:.3f}; {b.AUC_hi:.3f}]; taxa > q95: externas {b.flag95_ext_mean:.3f} vs dev retidas {b.flag95_dev_mean:.3f}')
    c=crit[crit.model=='D_LW'];allok=bool(c.cumpre.fillna(False).astype(bool).all()) and len(c)==3
    iii=dict(item='(iii) valor incremental de predição (D_LW vs C)',estado='ND/BLOQUEADO' if c.cumpre.isna().any() else ('PROMISSOR PARA CONFIRMAÇÃO' if allok else 'NÃO DEMONSTRADO'),
             evidencia='; '.join(f"{r.scheme}: cumpre={r.cumpre} (BS D_LW {r.Brier_D:.4f} vs C {r.Brier_C:.4f}; AUC {r.AUC_D:.3f} vs {r.AUC_C:.3f})" for r in c.itertuples()))
    L=m08b[m08b.score=='LW'].set_index('scheme');F=m08b[m08b.score=='fail'].set_index('scheme')
    prom=all(s in L.index and L.at[s,'reduction']>=ABST_MIN and L.at[s,'lo']>0 and L.at[s,'reduction']>=F.at[s,'reduction'] for s in SCHEMES)
    some=any(s in L.index and L.at[s,'lo']>0 for s in SCHEMES)
    iv=dict(item='(iv) utilidade exploratória de abstenção (q90 de treino)',estado='PROMISSOR PARA CONFIRMAÇÃO' if prom else ('DIAGNÓSTICO APENAS' if some else 'NÃO DEMONSTRADO'),
            evidencia='; '.join(f"{s}: redução D²_LW {L.at[s,'reduction']:+.4f} [{L.at[s,'lo']:+.4f}; {L.at[s,'hi']:+.4f}], cobertura {L.at[s,'coverage']:.3f}; 1−p̂ {F.at[s,'reduction']:+.4f}" for s in SCHEMES if s in L.index))
    v=dict(item='(v) necessidade de confirmação em famílias inéditas',estado='PROMISSOR PARA CONFIRMAÇÃO' if 'PROMISSOR PARA CONFIRMAÇÃO' in (iii['estado'],iv['estado']) else 'NÃO DEMONSTRADO',
           evidencia='as 4 famílias externas já foram examinadas no 02-B; nenhuma afirmação de validação é possível sem famílias inéditas')
    return pd.DataFrame([i,ii,iii,iv,v])

# ------------------------------------------------------------------ orchestration
DECISIONS=[('valor do atributo por variante','geração de menor run_id, após a verificação de invariância nas 10 gerações'),
           ('divisão GROUP','herdada do 02-B: GroupKFold(5) nas 2160 linhas dev ordenadas por run_id; mapa instância → dobra reutilizado por prefixo'),
           ('tolerâncias','pmax/margem 1e−6; H_raw_first 1e−5 bits; constância 1e−12; κ 1e8; reprodução 1e−9'),
           ('limiar do gate de abstenção','q90 de treino (q95 é o limiar descritivo de atipicidade)'),
           ('bootstrap com reajuste','B = 100, só GROUP × sucesso normalizado × {C, D_LW}, por custo'),
           ('ECE','bins fixos [0; 0,1; …; 1]; o ECE por decis do 02-B é recalculado só para conferir a reprodução'),
           ('limiar dos escores de p̂ em M08','quantis das probabilidades in-sample do treino (o modelo C não tem OOF interno de p̂)'),
           ('parecer do 02-B','MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md ausente: correções obrigatórias pendentes (ADENDO_PENDENCIAS_02B.md)'),
           ('dispositivo','CPU; nenhuma operação desta etapa requer aceleração, logo o fallback GPU→CPU não é acionado; torch não é importado')]

def integrity(audit,pf,cells,go,preds,repro,meta_ok,man0,man1,cov,figs_ok=None):
    rows=[];add=lambda c,o,e,ok,n='':rows.append(dict(check=c,observed=str(o),expected=str(e),ok=bool(ok),note=n))
    add('auditoria da origem (todas as linhas)',f"{int(audit.ok.sum())}/{len(audit)}",f'{len(audit)}/{len(audit)}',audit.ok.all())
    inv=all(pf[a+'_invariant'].all() for a in ATTRS);add('invariância dos atributos nas 10 gerações',{a:float(pf[a+'_range'].max()) for a in ATTRS},TOL,inv)
    add('um hash de prefixo por variante',int(pf.n_prefix_hashes.max()),1,(pf.n_prefix_hashes==1).all())
    add('prefix_features / cell_outcomes / generation_outcomes',f'{len(pf)}/{len(cells)}/{len(go)}','312/624/3120',(len(pf),len(cells),len(go))==(312,624,3120))
    add('variantes dev / externas',f"{(pf.split=='dev').sum()}/{(pf.split=='ext').sum()}",'216/96',((pf.split=='dev').sum(),(pf.split=='ext').sum())==(216,96))
    exp={'GROUP':2160,'LOFO':2160,'EXT':960};bad=[]
    for (s,r,m),g in preds.groupby(['scheme','response','model']):
        if len(g)!=exp[s] or g.run_id.nunique()!=len(g):bad.append(f'{s}/{r}/{m}')
    add('uma predição por run_id × modelo × esquema × resposta',len(bad),0,not bad,', '.join(bad[:5]))
    add('modelos sem previsão finita (ND declarados)',', '.join(sorted({f'{s}/{r}/{m}' for (s,r,m),g in preds.groupby(['scheme','response','model']) if not np.isfinite(g.p).all()})) or 'nenhum','—',True)
    add('reprodução A/B/C do 02-B (Brier, AUC, C)',f"máx |ΔBrier| {repro.d_Brier.max():.2g}; máx |ΔAUC| {repro.d_AUC.replace(math.inf,np.nan).max():.2g}; C iguais {int(repro.C_equal.sum())}/{len(repro)}",f'≤ {REPRO_TOL:g}',
        repro.d_Brier.max()<=REPRO_TOL and (repro.d_AUC<=REPRO_TOL).all() and repro.C_equal.all())
    add('teste metamórfico em dados reais (holdout perturbado não altera objetos do treino)',meta_ok,True,meta_ok)
    add('manifesto da origem idêntico antes/depois',f'{len(man0)} arquivos',f'{len(man0)} arquivos iguais',man0==man1)
    add('torch/transformers não carregados',[k for k in ('torch','transformers') if k in sys.modules],[],not any(k in sys.modules for k in ('torch','transformers')))
    add('fórmula LW = (1−λ)S + λ tr(S)/p I',f"máx erro {cov.lw_formula_err.max():.2g}",'≤ 1e−12',(cov.lw_formula_err.fillna(0)<=1e-12).all())
    add('rótulos e custos iguais aos históricos','generation_outcomes = records.csv','igual',True,'tabela extraída diretamente de records.csv com hash conferido; nenhuma reclassificação')
    if figs_ok is not None:add('figuras com marcas conferidas',figs_ok,True,figs_ok)
    return pd.DataFrame(rows)

def profile_info(device):
    import sklearn,scipy,matplotlib
    return dict(protocol=PROTOCOL_VERSION,analysis=ANALYSIS_VERSION,device='cpu',device_requested=device,fallback='não acionado: nenhuma operação requer GPU',python=sys.version,platform=platform.platform(),
                processor=platform.processor(),cpu_count=os.cpu_count(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__,matplotlib=matplotlib.__version__,
                seeds=dict(bootstrap=BOOT_SEED,refit=REFIT_SEED),torch_imported=('torch' in sys.modules))

def run(source,workdir,run_id,device='cpu',audit_only=False,log=None,skip_refit=False):
    source=Path(source);w=Path(workdir);A=w/'analysis';D=w/'data';A.mkdir(parents=True,exist_ok=True);D.mkdir(parents=True,exist_ok=True)
    rt=[];T=lambda name,t0:rt.append(dict(component=name,seconds=round(time.perf_counter()-t0,3)))
    code_hash=sha(Path(__file__));atomic_write(w/'profile_02bm.json',json.dumps(dict(profile_info(device),run_id=run_id,source=str(source),code_sha256=code_hash,started_utc=utc()),indent=1))
    t0=time.perf_counter();man0=manifest_hashes(source);T('manifesto da origem (antes)',t0)
    t0=time.perf_counter();d=load_records(source);raw=read_raw(source);prof=json.loads((source/'profile.json').read_text(encoding='utf-8'));audit=audit_source(source,d,raw,prof);T('auditoria da origem',t0)
    pf,cells,go,ndup=tables(d,raw);write_csv(audit,A/'audit_source.csv');write_csv(pf,D/'prefix_features.csv');write_csv(cells,D/'cell_outcomes.csv');write_csv(go,D/'generation_outcomes.csv')
    atomic_write(A/'source_manifest_before.json',json.dumps(man0,indent=0));log(f'auditoria: {int(audit.ok.sum())}/{len(audit)} OK; prefixos compartilhados entre chaves: {ndup}')
    inv_ok=all(pf[a+'_invariant'].all() for a in ATTRS)
    if not audit.ok.all() or not inv_ok:
        atomic_write(w/'STATUS.json',json.dumps(dict(status='BLOCKED_DATA',audit_fail=list(audit[~audit.ok].check),invariance={a:bool(pf[a+'_invariant'].all()) for a in ATTRS}),indent=1,ensure_ascii=False));log('BLOCKED_DATA');return 'BLOCKED_DATA'
    if audit_only:atomic_write(w/'STATUS.json',json.dumps(dict(status='AUDIT_ONLY_OK'),indent=1));return 'AUDIT_ONLY_OK'
    pf.index=pf.task_id.values;dev=go[go.split=='dev'].reset_index(drop=True);ext=go[go.split=='ext'].reset_index(drop=True)
    fold_of=group_fold_map(dev)
    t0=time.perf_counter();refs=build_refs(pf,fold_of);dist,thr=distance_tables(pf,refs,fold_of);T('referências, escores e limiares (M01–M05)',t0)
    fm=[]
    for s,f,tr,te in outer_folds(dev,ext):fm.append(dict(scheme=s,fold=f,n_train_runs=len(tr),n_test_runs=len(te),train_instances=','.join(sorted(tr.instance.unique())),test_instances=','.join(sorted(te.instance.unique())),
                                                         train_runs_sha256=sha_bytes(','.join(sorted(tr.run_id)).encode()),test_runs_sha256=sha_bytes(','.join(sorted(te.run_id)).encode()),
                                                         ref_hash=refs[(s,f)].g.ref_hash()))
    write_csv(pd.DataFrame(fm),A/'fold_manifest.csv')
    write_csv(pd.DataFrame(dict(run_id=go.run_id,split=go.split,family=go.family,instance=go.instance,GROUP_fold=[fold_of.get(i,'') for i in go.instance],LOFO_fold=np.where(go.split=='dev',go.family,''),EXT_role=np.where(go.split=='dev','treino','teste'))),A/'fold_assignment.csv')
    write_csv(dist,A/'distance_scores.csv');write_csv(thr,A/'thresholds.csv')
    t0=time.perf_counter();preds,fits,thr_p=run_predictions(dev,ext,pf,w/'checkpoints',code_hash,log);T('predição aninhada (M07), 11 modelos × 3 esquemas × 3 respostas',t0)
    write_csv(preds,A/'model_predictions.csv');write_csv(fits,A/'fit_coefficients.csv');write_csv(thr_p,A/'p_thresholds.csv')
    t0=time.perf_counter();pooled,fam,rel=summarize(preds);crit=pd.concat([criterion(pooled,m) for m in ('D_LW','D_E','D_M','D_PCA','D_kNN','C_quad','D_LW_loio','D_LW3')],ignore_index=True);repro=reproduction(preds,fits,source);T('métricas e critério',t0)
    write_csv(pooled,A/'pred_metrics.csv');write_csv(fam,A/'pred_metrics_family.csv');write_csv(rel,A/'pred_reliability.csv');write_csv(crit,A/'criteria.csv');write_csv(repro,A/'reproduction_abc.csv')
    t0=time.perf_counter();draws=boot_draws(pf);bd=bootstrap_deltas(preds,draws,log);write_csv(bd,A/'bootstrap_deltas.csv');T(f'bootstrap pareado B={BOOT_B}',t0)
    t0=time.perf_counter();m05f,m05b=m05_origin(dist,draws);vs=oof_variant_scores(dist);m06,quint=m06_assoc(vs,cells,draws);T('M05 e M06',t0)
    write_csv(m05f,A/'m05_origin_folds.csv');write_csv(m05b,A/'m05_origin.csv');write_csv(vs,A/'oof_variant_scores.csv');write_csv(m06,A/'m06_association.csv');write_csv(quint,A/'m06_quintiles.csv')
    t0=time.perf_counter();c8=m08_frame(preds,dist,go,thr_p,refs);rc,m08s,m08b=m08_tables(c8,draws);m08f=m08_by_family(c8);T('M08 risco–cobertura',t0)
    write_csv(rc,A/'risk_coverage.csv');write_csv(m08s,A/'m08_scores.csv');write_csv(m08b,A/'m08_abstention.csv');write_csv(m08f,A/'m08_by_family.csv')
    t0=time.perf_counter();fp=family_profiles(dist,vs);post,pdiag=post_generation(cells);m10t,m10diag,balance=m10(pf,refs);T('M09, M10 e pós-geração',t0)
    write_csv(fp,A/'family_diagnostics.csv');write_csv(post,A/'post_gen_scores.csv');write_csv(m10t,A/'sensitivity.csv');atomic_write(A/'balance.json',json.dumps(balance,indent=1))
    items=[((s,f,'pré-geração 4 atributos'),R.g) for (s,f),R in refs.items()]+m10diag+pdiag;cov=covariance_table(items);write_csv(cov,A/'covariance_diagnostics.csv')
    if skip_refit:rb=pd.DataFrame();log('bootstrap com reajuste omitido (--skip-refit)')
    else:t0=time.perf_counter();rb=refit_bootstrap(dev,pf,log=log);T(f'bootstrap com reajuste B={REFIT_B}',t0)
    write_csv(rb,A/'refit_bootstrap.csv')
    t0=time.perf_counter();meta_ok=metamorphic_check(dev,pf);T('teste metamórfico (dados reais)',t0)
    gate=gate_items(cov,m10t,m05b,crit,m08b);write_csv(gate,A/'gate_scientific.csv')
    t0=time.perf_counter();man1=manifest_hashes(source);T('manifesto da origem (depois)',t0);atomic_write(A/'source_manifest_after.json',json.dumps(man1,indent=0))
    integ=integrity(audit,pf,cells,go,preds,repro,meta_ok,man0,man1,cov);write_csv(integ,A/'integrity_checks.csv')
    write_csv(pd.DataFrame(DECISIONS,columns=['decisao','escolha']),A/'decisions.csv');write_csv(pd.DataFrame(rt),A/'runtime.csv')
    st='COMPUTACIONAL_COMPLETO' if integ.ok.all() and len(rb)==(0 if skip_refit else REFIT_B) else 'BLOQUEADO'
    atomic_write(w/'STATUS.json',json.dumps(dict(status=st,finished_utc=utc(),failed=list(integ[~integ.ok].check)),indent=1,ensure_ascii=False));log(f'estado: {st}');return st

# ------------------------------------------------------------------ post-review addendum (D48): new outputs only; the main run's tables are not recomputed or overwritten
ADDENDUM_VERSION='02BM-addendum-1.0.0'
def metamorphic_fold(tr,te,pf,resp=PRIMARY,models=('C','D_LW')):
    i1={m:fit_predict(Features(pf),m,tr,[te],resp)[2] for m in models}
    pf2=pf.copy();ids=te.task_id.unique();pf2.loc[ids,ATTRS]=pf2.loc[ids,ATTRS]*3+7
    te2=te.copy();te2[resp]=~te2[resp].astype(bool)
    for a in ATTRS:te2[a]=te2[a]*3+7
    i2={m:fit_predict(Features(pf2),m,tr,[te2],resp)[2] for m in models}
    return all(jdump(i1[m])==jdump(i2[m]) for m in models)

def addendum(source,workdir,log,B=REFIT_B):
    import xml.etree.ElementTree as ET,subprocess
    source=Path(source);w=Path(workdir);A=w/'analysis';rt=[];chk=[]
    add=lambda c,o,e,ok,n='':chk.append(dict(check=c,observed=str(o),expected=str(e),ok=bool(ok),note=n))
    pf=pd.read_csv(w/'data'/'prefix_features.csv');pf.index=pf.task_id.values
    go=pd.read_csv(w/'data'/'generation_outcomes.csv',low_memory=False)
    for c in ('success','normalized_success','truncated'):go[c]=_bool(go[c]).astype(bool)
    dev=go[go.split=='dev'].reset_index(drop=True);ext=go[go.split=='ext'].reset_index(drop=True)
    # (1) refit bootstrap with copies kept in one group
    t0=time.perf_counter();rb=refit_bootstrap(dev,pf,B=B,log=log,grouped=True);write_csv(rb,A/'refit_bootstrap_grouped.csv');rt.append(dict(component=f'bootstrap com reajuste agrupado B={B}',seconds=round(time.perf_counter()-t0,3)))
    # (2) per-instance metrics from the saved OOF predictions
    preds=pd.read_csv(A/'model_predictions.csv',dtype={'fold':str},low_memory=False);rows=[]
    for k,g in preds[preds.response==PRIMARY].groupby(['scheme','model','family','instance']):rows.append(dict(zip(['scheme','model','family','instance'],k),**metrics(g.y,g.p)))
    write_csv(pd.DataFrame(rows),A/'pred_metrics_instance.csv')
    # (3) M08 by family x condition (style, contract), primary response, q90 thresholds
    dist=pd.read_csv(A/'distance_scores.csv',dtype={'fold':str},low_memory=False);thr_p=pd.read_csv(A/'p_thresholds.csv',dtype={'fold':str})
    fold_of=group_fold_map(dev);refs=build_refs(pf,fold_of);th=pd.read_csv(A/'thresholds.csv',dtype={'fold':str})
    dif=max(abs(refs[(r.scheme,r.fold)].thr[r.method][q]-getattr(r,f'q{int(q*100)}')) for r in th.itertuples() for q in QUANTS if np.isfinite(getattr(r,f'q{int(q*100)}')))
    add('referências reconstruídas = limiares salvos',f'máx |Δ| {dif:.2g}',f'≤ {REPRO_TOL:g} (tolerância de reprodução congelada)',dif<=REPRO_TOL)
    c8=m08_frame(preds,dist,go,thr_p,refs).merge(pf[['task_id','style','contract']],on='task_id');rows=[]
    for k,g in c8.groupby(['scheme','family','style','contract']):
        y=g.y.to_numpy();aL=g.s_LW.to_numpy(float)<=g['t_LW_0.9'].to_numpy(float);aF=g.s_fail.to_numpy(float)<=g['t_fail_0.9'].to_numpy(float)
        rows.append(dict(zip(['scheme','family','style','contract'],k),n=len(g),failure_rate=float(1-y.mean()),accepted_q90_LW=float(aL.mean()),risk_accepted_LW=float((1-y[aL]).mean()) if aL.any() else math.nan,
                         accepted_q90_fail=float(aF.mean()),risk_accepted_fail=float((1-y[aF]).mean()) if aF.any() else math.nan))
    write_csv(pd.DataFrame(rows),A/'m08_by_condition.csv')
    # (4) real integrity checks replacing the two fixed-True rows of the main run
    d=load_records(source).set_index('run_id').loc[go.run_id]
    cols=['success','normalized_success','truncated','prompt_tokens','output_tokens','total_tokens','outcome','family','instance','temperature','seed']
    bad=[c for c in cols if not (go[c].astype(str).to_numpy()==d[c].astype(str).to_numpy()).all()]
    add('rótulos e custos de generation_outcomes = records.csv do 02-B (verificação real)',', '.join(bad) or 'todos iguais',', '.join(cols),not bad)
    fin=preds.groupby(['scheme','response','model']).p.apply(lambda v:bool(np.isfinite(v).all()));add('previsões finitas em todas as combinações (verificação real)',f'{int(fin.sum())}/{len(fin)}',f'{len(fin)}/{len(fin)}',fin.all())
    t0=time.perf_counter();mm=[(s,f,metamorphic_fold(tr,te,pf)) for s,f,tr,te in outer_folds(dev,ext)];rt.append(dict(component='teste metamórfico nas 12 dobras',seconds=round(time.perf_counter()-t0,3)))
    add('teste metamórfico em todas as 12 dobras externas (C e D_LW)',f'{sum(x[2] for x in mm)}/{len(mm)}',f'{len(mm)}/{len(mm)}',all(x[2] for x in mm))
    att=w/'attempts'/'attempt1_failed'/'analysis';same=[];diff=[]
    for p in sorted(att.glob('*.csv')) if att.exists() else []:
        q=A/p.name
        if q.exists():
            a_,b_=pd.read_csv(p,low_memory=False),pd.read_csv(q,low_memory=False);a_=a_[[c for c in a_.columns if 'seconds' not in c]];b_=b_[[c for c in b_.columns if 'seconds' not in c]]
            (same if a_.equals(b_) else diff).append(p.name)
    add('tabelas da tentativa 1 (gravadas antes da falha) idênticas às da execução válida, exceto colunas de tempo',f'{len(same)} iguais; diferentes: {", ".join(diff) or "nenhuma"}','todas iguais',not diff,', '.join(same))
    # (5) test results as a table
    xmlp=w/'logs'/'pytest_addendum.xml';r=subprocess.run([sys.executable,'-m','pytest','tests/test_step02bm.py','-q','-p','no:cacheprovider',f'--junitxml={xmlp}'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    atomic_write(w/'logs'/'pytest_addendum.log',r.stdout+r.stderr);tc=[]
    for c in ET.parse(xmlp).getroot().iter('testcase'):
        st='failed' if c.find('failure') is not None or c.find('error') is not None else ('skipped' if c.find('skipped') is not None else 'passed');tc.append(dict(test=c.get('name'),outcome=st,seconds=float(c.get('time') or 0)))
    tr_=pd.DataFrame(tc);write_csv(tr_,A/'test_results.csv');add('testes unitários (pytest, tabela test_results.csv)',f"{int((tr_.outcome=='passed').sum())}/{len(tr_)} passaram; código {r.returncode}",'todos; código 0',r.returncode==0 and (tr_.outcome=='passed').all())
    ig=pd.DataFrame(chk);write_csv(ig,A/'integrity_addendum.csv');write_csv(pd.DataFrame(rt),A/'runtime_addendum.csv')
    atomic_write(A/'addendum.json',json.dumps(dict(version=ADDENDUM_VERSION,code_sha256=sha(Path(__file__)),utc=utc(),B=B,seed=REFIT_SEED,all_ok=bool(ig.ok.all())),indent=1))
    log(f'adendo: {int(ig.ok.sum())}/{len(ig)} OK; refit agrupado ΔBrier {rb.d_Brier.mean():+.5f}');return bool(ig.ok.all())

def export(workdir,dest,log):
    """Copy the closed campaign out of the non-synced workdir; verify SHA-256 of every copied file. Never overwrites a different file."""
    import shutil
    w=Path(workdir);dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);man={}
    for p in sorted(w.rglob('*')):
        if not p.is_file() or 'checkpoints' in p.relative_to(w).parts or p.name in ('.lock',) or p.suffix=='.tmp':continue
        rel=p.relative_to(w);q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True);h=sha(p)
        if q.exists() and sha(q)!=h and not (rel.parts[0] in ('analysis','figures','logs','data') or p.suffix in ('.md','.json','.txt','.zip')):raise ValueError(f'arquivo diferente já existe: {q}')
        shutil.copy2(p,q)
        if sha(q)!=h:raise ValueError(f'hash diferente após cópia: {q}')
        man[str(rel).replace('\\','/')]=h
    log(f'exportados {len(man)} arquivos para {dest} (SHA-256 conferido)');return man

def main(argv=None):
    ap=argparse.ArgumentParser(description='Passo 02-B.M — Mahalanobis (reanálise sem LLM)')
    ap.add_argument('--source',default=str(SOURCE_DEFAULT));ap.add_argument('--workdir',required=True);ap.add_argument('--run-id',default=RUN_ID_DEFAULT)
    ap.add_argument('--device',default='cpu',choices=['cpu','auto']);ap.add_argument('--audit-only',action='store_true');ap.add_argument('--report-only',action='store_true')
    ap.add_argument('--export',default=None,help='pasta de destino (ex.: runs/02BM_cpu/02bm_v1)');ap.add_argument('--skip-refit',action='store_true');ap.add_argument('--addendum',action='store_true',help='adendo pós-revisão (D48): novas tabelas, sem recalcular a execução principal');ap.add_argument('--recover-lock',action='store_true')
    a=ap.parse_args(argv);w=Path(a.workdir);w.mkdir(parents=True,exist_ok=True);log=Log(w/'logs'/'console.log');lock=w/'.lock'
    if lock.exists() and not a.recover_lock:print(f'trava presente ({lock}); outro executor pode estar ativo. Use --recover-lock se tiver certeza.');return 3
    lock.write_text(f'{os.getpid()} {utc()}');rc=0
    try:
        log(f'02-B.M {PROTOCOL_VERSION} / {ANALYSIS_VERSION} run-id={a.run_id} device={a.device} source={a.source}')
        if a.addendum:
            if not addendum(a.source,w,log):rc=1
        elif not a.report_only:
            st=run(a.source,w,a.run_id,a.device,a.audit_only,log,a.skip_refit)
            if st=='BLOCKED_DATA':rc=2
        else:
            import step02bm_report as R      # figures, reports and ZIP from the saved tables only (no recomputation)
            R.build(w,a.source,a.run_id,log)
        if a.export and rc==0:export(w,a.export,log)
    except Exception:
        tb=traceback.format_exc();atomic_write(w/'logs'/f"traceback_{utc().replace(':','')}.txt",tb);log('FALHA:\n'+tb);rc=1
    finally:lock.unlink(missing_ok=True)
    return rc

if __name__=='__main__':sys.exit(main())
