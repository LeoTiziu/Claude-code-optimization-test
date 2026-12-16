"""Testes do encerramento (adendo 02-B, encerramento 02-B.M): regra de EOS corrigida, identidade da variância em três níveis,
recontagem F08, auditoria de menções ao bootstrap superado, aplicação das alterações de texto e não vazamento do OOF interno do M08.
Fixtures sintéticas apenas; nenhuma entra nas tabelas científicas."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from analysis_core import truncation_expected
import addendum_02b as AD, closing_02bm as K, closing_02bm_report as KR, step02 as S2

# ------------------------------------------------------------------ EOS gate (parecer 02-B §3.5)
def test_eos_exactly_at_cap_is_not_truncation():
    assert list(truncation_expected([True],[96],[96]))==[False]
def test_truncation_cases_and_policy_violations():
    assert list(truncation_expected([False,True,True],[96,40,1],[96,96,96]))==[True,False,False]
    with pytest.raises(ValueError):truncation_expected([False],[40],[96])   # stop without EOS before the cap
    with pytest.raises(ValueError):truncation_expected([True],[97],[96])    # beyond the cap
    with pytest.raises(ValueError):truncation_expected([True],[0],[96])     # empty output

# ------------------------------------------------------------------ three-level variance identity
def _frame(rng,balanced):
    rows=[]
    for f in range(3):
        for i in range(3 if balanced else 2+f):
            for s in range(4 if balanced else 2+i):rows.append(dict(family=f'F{f}',instance=f'F{f}_{i}',y=rng.normal(10*f+i,1+s)))
    return pd.DataFrame(rows)
def test_var3_identity_unbalanced_and_vintra_balanced():
    rng=np.random.default_rng(1)
    v=AD.var3(_frame(rng,False),'y');assert abs(v['Var_total_direta']-(v['W_semente']+v['B_instancia']+v['B_familia']))<1e-10
    g=_frame(rng,True);v=AD.var3(g,'y');vi=S2.variance_decomp(g,'y')['V_intra_ddof0']
    assert abs(vi-(v['W_semente']+v['B_instancia']))<1e-10            # balanced: family V_intra = seed + instance parts
    assert abs(v['Var_total_direta']-float(np.var(g.y)))<1e-10        # balanced equal weights = pooled ddof-0 variance

# ------------------------------------------------------------------ F08 recount: counts, not proportions
def test_f08_recount_counts_and_strata_sum():
    pf=pd.DataFrame(dict(task_id=[f't{i}' for i in range(8)],style=['concise']*4+['detailed']*4,contract=['plain','structured']*4));pf.index=pf.task_id.values
    sc=np.array([12.,1,11,2,1,1,9,1]);thr=5.
    dist=pd.DataFrame(dict(scheme='LOFO',role='heldout',method='LW',fold='F08',task_id=pf.task_id,score=sc,flag95=(sc>thr).astype(float)))
    th=pd.DataFrame(dict(scheme=['LOFO'],fold=['F08'],method=['LW'],q95=[thr]))
    fd=pd.DataFrame(dict(reference=['LOFO (família pela referência sem ela)'],method=['LW'],family=['F08'],flag95_rate=[3/8]))
    rd=lambda n:{'distance_scores.csv':dist,'thresholds.csv':th,'family_diagnostics.csv':fd}[n]
    by,chk=K.f08_recount(pf,rd)
    assert int(by.sinalizadas.sum())==3==int(chk.sinalizadas_total.iloc[0]) and bool(chk.ok.iloc[0])
    cp=by[(by['style']=='concise')&(by.contract=='plain')].iloc[0];assert cp.sinalizadas==2 and cp.proporcao==1.0

# ------------------------------------------------------------------ superseded-bootstrap audit and text edits
def test_bootstrap_mentions_flags_only_unmarked(tmp_path):
    p=tmp_path/'r.md'
    p.write_text('a | refit_bootstrap | b\nbootstrap com reajuste agrupado ok\nbootstrap com reajuste congelado, superado\nvazava: bootstrap com reajuste\n| analysis/refit_bootstrap.csv | 1 | x |\nnada aqui\n',encoding='utf-8')
    a=K.bootstrap_mentions([p])
    assert len(a)==5 and list(a.ok)==[False,True,True,True,True] and int(a.linha.iloc[0])==1
def test_apply_requires_single_occurrence():
    t,log=KR.apply('x A y ](figures/a ](figures/b',[('A','B','ESTILO','m','r'),('](figures/','](../f/','EDITORIAL','m','r')],'T')
    assert t=='x B y ](../f/a ](../f/b' and log[1]['ocorrencias']==2
    with pytest.raises(ValueError):KR.apply('A A',[('A','B','ESTILO','m','r')],'T')
    with pytest.raises(ValueError):KR.apply('x',[('A','B','ESTILO','m','r')],'T')

# ------------------------------------------------------------------ M08 inner OOF: an instance's own labels never reach its own predictions
def test_inner_oof_p_metamorphic_no_leakage():
    rng=np.random.default_rng(7);rows=[]
    for i in range(10):
        a=rng.normal(size=3)
        for s in range(12):rows.append(dict(instance=f'I{i}',task_id=f'I{i}_t{s%4}',prompt_tokens=50+i,style_c=(-1)**s,contract_c=(-1)**(s//2),temperature=.3 if s<6 else .9,
                                            H_raw_first=a[0],pmax=a[1],margin=a[2],normalized_success=bool(rng.random()<.5)))
    tr=pd.DataFrame(rows);p1=K.inner_oof_p(tr,None)
    tr2=tr.copy();m=tr2.instance=='I3';tr2.loc[m,'normalized_success']=~tr2.loc[m,'normalized_success'];p2=K.inner_oof_p(tr2,None)
    assert np.isfinite(p1).all() and np.allclose(p1[m.to_numpy()],p2[m.to_numpy()],atol=0,rtol=0)
    assert not np.allclose(p1[~m.to_numpy()],p2[~m.to_numpy()])      # the change does reach the other instances (sanity)
