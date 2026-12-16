"""Testes do Passo 02-B.M (fixtures sintéticas apenas; nenhum dado real, nenhuma inferência). python -m pytest tests/test_step02bm.py -q"""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd, pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import step02bm as M

RT=dict(rtol=1e-8,atol=1e-10)
H=np.array([[1.,1.],[1.,-1.],[-1.,1.],[-1.,-1.]])        # centred, unit sd (ddof=0), uncorrelated
def G(X,attrs=None,inst=None,**k):
    X=np.asarray(X,float);attrs=attrs or [f'a{j}' for j in range(X.shape[1])];inst=inst if inst is not None else [f'i{j}' for j in range(len(X))]
    return M.Geometry(X,inst,attrs,**k)
def corr_data(n=400,rho=.9,seed=1):
    r=np.random.default_rng(seed);z=r.normal(size=(n,2));return np.c_[z[:,0],rho*z[:,0]+math.sqrt(1-rho**2)*z[:,1]]

# ---------------------------------------------------------------- geometry
def test_identity_covariance_mahalanobis_equals_euclidean():
    g=G(H);q=np.array([[.3,-1.2],[2.,.5]]);s=g.scores(q,['x','y'])
    assert np.allclose(g.S,np.eye(2),**RT);np.testing.assert_allclose(s['M'],s['E'],**RT)
def test_diagonal_manual_scale():
    X=H*[2.,5.]+[10.,-3.];g=G(X);q=np.array([[13.,2.]]);s=g.scores(q,['x'])
    np.testing.assert_allclose(s['M'],[((13-10)/2)**2+((2+3)/5)**2],**RT)
def test_correlated_equal_euclidean_different_mahalanobis():
    X=corr_data();g=G(X);c,sd=X.mean(0),X.std(0);q=np.array([c+sd*[1,1],c+sd*[1,-1]]);s=g.scores(q,['x','y'])
    np.testing.assert_allclose(s['E'][0],s['E'][1],**RT);assert s['M'][1]>3*s['M'][0]
def test_affine_invariance_of_conventional_distance():
    X=corr_data(seed=2);A=np.array([[2.,.5],[-1.,3.]]);b=np.array([4.,-7.]);q=np.array([[.3,1.],[-2.,.4],[1.5,-1.5]])
    s1=G(X).scores(q,['a','b','c'])['M'];s2=G(X@A.T+b).scores(q@A.T+b,['a','b','c'])['M'];np.testing.assert_allclose(s1,s2,**RT)
def test_nonnegative_and_zero_at_centre():
    X=corr_data(seed=3);g=G(X);s=g.scores(np.vstack([X.mean(0),X[:20]]),['c']+['z']*20)
    for m in ('E','M','LW','M_pinv'):assert s[m][0]==pytest.approx(0,abs=1e-12) and (s[m]>=-1e-12).all()
def test_pca_full_equals_quadratic_form_and_eigen_order():
    r=np.random.default_rng(4);X=r.normal(size=(300,4))@r.normal(size=(4,4));g=G(X);q=r.normal(size=(10,4))*X.std(0)+X.mean(0)
    Z=g.transform(q)-g.ubar;a=Z@g.V;full=np.sum(a**2/g.eig,1);np.testing.assert_allclose(full,g.scores(q,['q']*10)['M'],**RT)
    assert (np.diff(g.eig)<=0).all();np.testing.assert_allclose(g.V@np.diag(g.eig)@g.V.T,g.S,**RT)
    s=g.scores(q,['q']*10)
    if g.r==g.p:assert np.allclose(s['PCA_Q'],0)
    np.testing.assert_allclose(s['PCA_T2']+0,np.sum(a[:,:g.r]**2/g.eig[:g.r],1),**RT)
def test_ledoit_wolf_formula_and_solve():
    X=corr_data(seed=5);g=G(X);mu=np.trace(g.S)/g.p
    np.testing.assert_allclose(g.S_lw,(1-g.shrinkage)*g.S+g.shrinkage*mu*np.eye(g.p),**RT);assert 0<=g.shrinkage<=1
    q=X[:7];Z=g.transform(q)-g.ubar;ref=np.einsum('ij,jk,ik->i',Z,np.linalg.inv(g.S_lw),Z)   # inv only as an independent check
    np.testing.assert_allclose(g.scores(q,['q']*7)['LW'],ref,**RT);assert g.solve_res_lw<1e-12
def test_perfect_collinearity_conventional_nd_lw_finite():
    r=np.random.default_rng(6);a=r.normal(size=50);X=np.c_[a,2*a+1,r.normal(size=50)];g=G(X);s=g.scores(X[:5],['q']*5)
    assert g.M_nd is not None and np.isnan(s['M']).all() and np.isfinite(s['LW']).all() and g.rank==2 and np.isfinite(s['M_pinv']).all()
def test_ill_conditioned_marked_nd():
    r=np.random.default_rng(7);a=r.normal(size=200);X=np.c_[a,a+1e-5*r.normal(size=200)];g=G(X)
    assert g.kappa>M.KAPPA_MAX and g.M_nd is not None and np.isfinite(g.scores(X[:3],['q']*3)['LW']).all()
def test_constant_attribute_removed_and_all_constant_nd():
    r=np.random.default_rng(8);X=np.c_[r.normal(size=30),np.full(30,4.),r.normal(size=30)];g=G(X,['a','k','b'])
    assert g.removed==['k'] and g.p==2 and np.isfinite(g.scores(X[:2],['q','q'])['LW']).all()
    g0=G(np.ones((10,3)));assert g0.nd and all(np.isnan(v).all() for v in g0.scores(np.ones((2,3)),['q','q']).values())
def test_robust_nd_when_iqr_zero():
    X=np.c_[np.r_[np.zeros(20),1.],np.arange(21.)];g=G(X,robust=True);assert g.nd and 'IQR' in g.nd
def test_knn_excludes_same_instance():
    X=np.array([[0.,0.],[0.,0.1],[5.,5.],[6.,5.],[5.,6.],[6.,6.],[7.,7.],[8,8]]);inst=['A','A','B','C','D','E','F','G'];g=G(X,inst=inst)
    s=g.scores(X[:1],['A'])['kNN'];U=g.U;d=np.sqrt(((U[0]-U[2:])**2).sum(1));np.testing.assert_allclose(s,[np.sort(d)[:5].mean()],**RT)
def test_ellipsoid_worst_case_formula():
    r=np.random.default_rng(9);L=r.normal(size=(3,3));Sz=L@L.T+np.eye(3);a=r.normal(size=3);rho=1.7;w,V=np.linalg.eigh(Sz);Sh=V@np.diag(np.sqrt(w))@V.T
    v=r.normal(size=(20000,3));v/=np.linalg.norm(v,axis=1,keepdims=True);vals=(rho*v@Sh)@a;bound=rho*math.sqrt(a@Sz@a)
    assert vals.max()<=bound+1e-12 and vals.max()>bound*0.99;vs=Sh@a/np.linalg.norm(Sh@a);assert (rho*Sh@vs)@a==pytest.approx(bound,rel=1e-12)

# ---------------------------------------------------------------- data tables, dedup, folds
def fake_records(nf=6,ni=5,seeds=2,ext=True,seed=0):
    r=np.random.default_rng(seed);rows=[];fams=[(f,'pres' if k%2 else 'dev_new','dev') for k,f in enumerate(M.DEV_FAMILIES[:nf])]+([(f,'ext_test','ext') for f in M.EXT_FAMILIES] if ext else [])
    for f,blk,sp in fams:
        for i in range(ni if sp=='dev' else 3):
            base=r.normal(size=3)
            for st in ('concise','detailed'):
                for ct in ('plain','structured'):
                    tid=f'{f}_{i}_{st}_{ct}';T_in=int(40+10*(st=='detailed')+5*(ct=='structured')+r.integers(0,8));h=abs(base[0]+.3*r.normal());pm=1/(1+math.exp(-base[1]-r.normal()*.3));mg=pm*abs(.5+.1*base[2])
                    for T in (.3,.9):
                        for sd in range(seeds):
                            y=bool(r.random()<pm*(1.1-.4*(T==.9)));rows.append(dict(run_id=f'{tid}_T{T}_R{sd}',task_id=tid,family=f,instance=f'{f}_{i}',style=st,contract=ct,temperature=T,seed=sd,block=blk,split=sp,
                                prompt_tokens=T_in,H_raw_first=h,pmax=pm,margin=mg,output_tokens=10,total_tokens=T_in+10,H_policy_mean=.1,success=y,normalized_success=y,truncated=bool(r.random()<.1),
                                outcome='x',nd_reason=None,style_c=1. if st=='detailed' else -1.,contract_c=1. if ct=='structured' else -1.,cap=96,top_p=1.,top_k=0,eos=True))
    return pd.DataFrame(rows).sort_values('run_id').reset_index(drop=True)
def raw_of(d,shared=None):
    return pd.DataFrame(dict(run_id=d.run_id,prefix_sha256=[(shared or {}).get(t,'h_'+t) for t in d.task_id]))
def test_tables_counts_dedup_and_block_exclusion():
    d=fake_records(seeds=5);extra=d.iloc[:30].copy();extra['block']='cap';extra['run_id']=extra.run_id+'_cap';d2=pd.concat([d,extra]).sort_values('run_id').reset_index(drop=True)
    pf,c,go,nd=M.tables(d2,raw_of(d2))
    assert len(go)==len(d) and len(pf)==d.task_id.nunique() and (pf.n_gen==10).all() and (c.n==5).all() and len(c)==2*len(pf) and nd==0
    for a in M.ATTRS:assert pf[a+'_invariant'].all()
def test_invariance_failure_detected():
    d=fake_records(seeds=2);d.loc[0,'pmax']+=1e-5;pf,*_=M.tables(d,raw_of(d));assert not pf.pmax_invariant.all() and pf.pmax_invariant.sum()==len(pf)-1
def test_shared_prefix_across_keys_reported():
    d=fake_records(seeds=1);t=sorted(d.task_id.unique());pf,_,_,nd=M.tables(d,raw_of(d,{t[0]:'S',t[5]:'S'}));assert nd==1 and pf.set_index('task_id').at[t[0],'prefix_shared_with']==t[5]
def test_geometry_ignores_seed_replication():
    d=fake_records(seeds=5);pf,_,go,_=M.tables(d,raw_of(d));pf.index=pf.task_id.values;dev=go[go.split=='dev']
    f1=M.Features(pf);_,_,g1=f1.build('D_LW',dev,[dev.iloc[:3]]);one=dev.drop_duplicates('task_id');f2=M.Features(pf);_,_,g2=f2.build('D_LW',one,[dev.iloc[:3]])
    assert g1.ref_hash()==g2.ref_hash() and np.allclose(g1.S,g2.S,**RT) and g1.n==dev.task_id.nunique()

# ---------------------------------------------------------------- leakage, nesting, models
def setup_small(seeds=2):
    d=fake_records(seeds=seeds);pf,_,go,_=M.tables(d,raw_of(d));pf.index=pf.task_id.values;return pf,go[go.split=='dev'].reset_index(drop=True),go[go.split=='ext'].reset_index(drop=True)
def test_holdout_perturbation_does_not_change_training_objects():
    pf,dev,_=setup_small();tr=dev[dev.family!='F08'];te=dev[dev.family=='F08']
    for m in ('C','D_LW','D_E','D_kNN','D_PCA','C_quad','D_LW_loio'):
        _,_,i1=M.fit_predict(M.Features(pf),m,tr,[te],'normalized_success')
        pf2=pf.copy();ids=te.task_id.unique()
        for a in M.ATTRS:pf2.loc[ids,a]=pf2.loc[ids,a]*5-3
        te2=te.copy();te2['normalized_success']=~te2.normalized_success;te2['prompt_tokens']*=9
        _,_,i2=M.fit_predict(M.Features(pf2),m,tr,[te2],'normalized_success');assert json.dumps(i1,default=str)==json.dumps(i2,default=str),m
def test_reference_thresholds_use_training_only():
    pf,dev,_=setup_small();ids=sorted(pf[(pf.split=='dev')&(pf.family!='F04')].index);R1=M.Ref(pf,ids)
    pf2=pf.copy();out=pf2.family=='F04';pf2.loc[out,M.ATTRS]=pf2.loc[out,M.ATTRS]*100;R2=M.Ref(pf2,ids)
    assert R1.g.ref_hash()==R2.g.ref_hash() and json.dumps(R1.thr)==json.dumps(R2.thr)
def test_no_post_generation_features_in_design():
    pf,dev,_=setup_small();tr=dev[dev.family!='F08'];te=dev[dev.family=='F08'];f=M.Features(pf)
    for m in M.MODELS:
        X,(Xe,),_=f.build(m,tr,[te]);base={'A':0,'B':4}.get(m,7);assert X.shape[1]==base+{'A':0,'B':0,'C':0,'D_PCA':2,'C_quad':10}.get(m,1)
    assert not set(M.C_COLS)&{'output_tokens','total_tokens','H_policy_mean','truncated','success','normalized_success'}
def test_model_a_is_training_prevalence():
    pf,dev,_=setup_small();tr=dev[dev.family!='F01C'];te=dev[dev.family=='F01C'];(p,),_,i=M.fit_predict(M.Features(pf),'A',tr,[te],'success')
    assert np.allclose(p,tr.success.mean()) and i['C'] is None
def test_single_class_training_constant_and_not_estimable():
    pf,dev,_=setup_small();tr=dev.copy();tr['success']=False;(p,),_,i=M.fit_predict(M.Features(pf),'D_LW',tr,[dev.iloc[:5]],'success')
    assert np.allclose(p,0) and i['estimable'] is False
def test_one_oof_prediction_per_run(tmp_path):
    pf,dev,ext=setup_small(seeds=1);P,F,Q=M.run_predictions(dev,ext,pf,tmp_path,'h',lambda *a:None,models=['A','C','D_LW'],responses=['normalized_success'])
    for (s,m),g in P.groupby(['scheme','model']):assert g.run_id.is_unique and len(g)==(len(ext) if s=='EXT' else len(dev))
    P2,_,_=M.run_predictions(dev,ext,pf,tmp_path,'h',lambda *a:None,models=['A','C','D_LW'],responses=['normalized_success']);pd.testing.assert_frame_equal(P,P2)   # checkpoint reuse

# ---------------------------------------------------------------- metrics
def test_metric_values_against_known_and_sklearn():
    from sklearn.metrics import roc_auc_score,brier_score_loss,log_loss
    y=np.array([0,0,1,1,1,0]);p=np.array([.1,.4,.35,.8,.4,.4])
    assert M.brier(y,p)==pytest.approx(brier_score_loss(y,p));assert M.logloss(y,p)==pytest.approx(log_loss(y,p));assert M.auc(y,p)==pytest.approx(roc_auc_score(y,p))
    assert M.auc([1,0],[.5,.5])==.5 and math.isnan(M.auc([1,1],[.2,.3])) and math.isnan(M.ap([0,0],[.2,.3]))
    assert np.isfinite(M.logloss([1,0],[0.,1.]))
def test_ece_fixed_bins_and_counts():
    y=np.array([1,0,1,1]);p=np.array([.05,.05,.95,1.]);e,t=M.ece_fixed(y,p)
    assert t.n.sum()==4 and t.n.tolist()==[2,0,0,0,0,0,0,0,0,2] and e==pytest.approx(.5*abs(.05-.5)+.5*abs(.975-1))
def test_selective_no_accepted_is_nd():
    r=M._sel(np.zeros(3,bool),np.array([1,0,1]),np.array([.5,.5,.5]),np.array([1.,2.,3.]));assert math.isnan(r['risk']) and r['coverage']==0 and r['successes_rejected']==2
def test_criterion_logic():
    rows=[]
    for s in M.SCHEMES:
        for m,b,a in (('A',.25,math.nan),('B',.2,.7),('C',.18,.75),('D_LW',.16,.8),('D_E',.17,.78),('C_quad',.165,.79)):rows.append(dict(scheme=s,response=M.PRIMARY,model=m,Brier=b,AUC=a))
    c=M.criterion(pd.DataFrame(rows));assert c.cumpre.all() and c.vantagem_especifica_vs_D_E_e_C_quad.all()
    rows[3]['Brier']=.175;c=M.criterion(pd.DataFrame(rows));assert not c.cumpre.iloc[0]
def test_downstream_pipeline_end_to_end_synthetic(tmp_path):
    d=fake_records(seeds=1,ni=6);pf,cells,go,_=M.tables(d,raw_of(d));pf.index=pf.task_id.values
    dev=go[go.split=='dev'].reset_index(drop=True);ext=go[go.split=='ext'].reset_index(drop=True);fo=M.group_fold_map(dev)
    refs=M.build_refs(pf,fo);dist,thr=M.distance_tables(pf,refs,fo);assert set(dist.role)=={'heldout','ext','ext_vs_fold','train_oof'}
    P,F,Q=M.run_predictions(dev,ext,pf,tmp_path,'h',lambda *a:None,responses=[M.PRIMARY]);pooled,fam,rel=M.summarize(P)
    crit=pd.concat([M.criterion(pooled,m) for m in ('D_LW','D_E','C_quad')]);draws=M.boot_draws(pf,B=20)
    bd=M.bootstrap_deltas(P,draws);assert {'Brier','AUC'}<=set(bd.metric)
    m05f,m05b=M.m05_origin(dist,draws);vs=M.oof_variant_scores(dist);assert len(vs[vs.method=='LW'])==len(pf)
    m06,qt=M.m06_assoc(vs,cells,draws);c8=M.m08_frame(P,dist,go,Q,refs);rc,m8s,m8b=M.m08_tables(c8,draws);M.m08_by_family(c8)
    assert len(c8)==len(P[(P.model=='C')])
    fp=M.family_profiles(dist,vs);post,pdiag=M.post_generation(cells);m10t,m10d,bal=M.m10(pf,refs);assert bal['balanced']
    cov=M.covariance_table([((s,f,'pré-geração 4 atributos'),R.g) for (s,f),R in refs.items()]+m10d+pdiag)
    rb=M.refit_bootstrap(dev,pf,B=2);assert len(rb)==2 and np.isfinite(rb.d_Brier).all()
    assert M.metamorphic_check(dev,pf)
    g=M.gate_items(cov,m10t,m05b,crit,m8b);assert len(g)==5 and g.estado.notna().all()
def test_grouped_refit_bootstrap_never_splits_copies():
    pf,dev,_=setup_small();fams=[(f,sorted(dev[dev.family==f].instance.unique())) for f in M.DEV_FAMILIES];rng=np.random.default_rng(3)
    for _ in range(5):
        d,P=M.boot_frame(dev,pf,fams,rng,grouped=True);base=d.task_id.str.split('#').str[0].map(pf.instance)
        assert (d.instance==base).all() and d.run_id.is_unique and set(d.task_id)<=set(P.index)
        for a,b in M.gkf(d.instance.nunique()).split(d,groups=d.instance.to_numpy()):assert not set(base.iloc[a])&set(base.iloc[b])
    rng=np.random.default_rng(3);leak=0
    for _ in range(5):
        d,_=M.boot_frame(dev,pf,fams,rng,grouped=False);base=d.task_id.str.split('#').str[0].map(pf.instance)
        leak+=sum(bool(set(base.iloc[a])&set(base.iloc[b])) for a,b in M.gkf(d.instance.nunique()).split(d,groups=d.instance.to_numpy()))
    assert leak>0      # documents why the frozen 1.0.0 relabelling was superseded (D48)
def test_bootstrap_positions_keep_duplicates():
    pos=M.Positions(['a','a','b']);np.testing.assert_array_equal(pos(np.array(['a','a'])),[0,1,0,1])
