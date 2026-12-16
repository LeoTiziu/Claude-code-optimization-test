"""Teste sintético de ponta a ponta da análise do 02-C (fixture em pasta temporária; avaliação pelo avaliador real; sem modelo)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import step02c as C
import step02c_report as RP

FIX={'TRIM':'(sum(xs)-min(xs)-max(xs))/(len(xs)-2)','SECOND':'sorted(xs)[-2]','DESC':'sorted(xs,reverse=True)','MIDRANGE':'(min(xs)+max(xs))/2'}
TOK={'F0':150,'F1':300,'F2':200,'F3':210}
def ok(strategy,rep):return strategy=='F1' or (strategy in ('F2','F3') and rep==0)   # known effects: F1 always, F2/F3 only R0, F0 never

@pytest.fixture(scope='module')
def folder(tmp_path_factory):
    f=tmp_path_factory.mktemp('c02')/'synthetic'/'02C_cpu';(f/'raw').mkdir(parents=True);(f/'eval').mkdir()
    gen=C.generation_material();plan=C.plan(gen);(f/'plan.json').write_text(json.dumps(plan),encoding='utf-8');ev={c['case_id']:c for c in json.loads(C.EVAL_FILE.read_text(encoding='utf-8'))}
    for r in plan:
        resp='def solve(xs):\n    return '+FIX[r['family']] if ok(r['strategy'],r['rep']) else gen[r['task_id']]['initial']
        T=TOK[r['strategy']];tin=T-20
        raw=dict(r,response=resp,eos=True,truncated=False,stop_reason='eos',prompt_tokens=tin,output_tokens=20,total_tokens=T,output_content_tokens=19,feedback_tokens_standalone=0 if r['strategy']=='F0' else T-150,
                 marginal_input_tokens=T-150,f0_prompt_tokens=130,seconds=.5,prompt_sha256='x',device='cpu')
        (f/'raw'/f"{r['run_id']}.json").write_text(json.dumps(raw),encoding='utf-8')
        (f/'eval'/f"{r['run_id']}.json").write_text(json.dumps(C.evaluate_attempt(ev[r['task_id']],raw)),encoding='utf-8')
    return f

@pytest.fixture(scope='module')
def R(folder):return RP.analyse(folder,ROOT/'runs'/'local_v1_r2'/'02C_retro_cpu')

def test_counts_and_success(R):
    s=R['summ'].set_index('strategy');assert len(R['d'])==144
    assert s.loc['F1','S']==36 and s.loc['F0','S']==0 and s.loc['F2','S']==12 and s.loc['B0','S']==0 and s.loc['B0','T_media']==0
    assert np.isnan(s.loc['F0','E_tokens_por_sucesso']) and s.loc['F1','E_tokens_por_sucesso']==300 and np.isnan(s.loc['B0','E_tokens_por_sucesso'])
def test_paired_contrasts_known_effects(R):
    c=R['con'].set_index(['contraste','metrica'])
    assert c.loc[('F1-F0','S'),'delta']==1 and c.loc[('F1-F0','T'),'delta']==150 and c.loc[('F3-F2','S'),'delta']==0 and abs(c.loc[('F3-F2','T'),'delta']-10)<1e-12
    assert abs(c.loc[('F2-F0','S'),'delta']-1/3)<1e-12 and c.loc[('F1-F0','S'),'ic95_inf']==1 and c.loc[('F1-F0','S'),'J_efetivo']==12
    assert abs(c.loc[('F1-F0','S'),'p_inversao_sinais']-2/4096)<1e-12     # constant positive difference: only the 2 all-same-sign flips reach it
    assert np.isnan(c.loc[('F3-F2','S'),'p_inversao_sinais']) or c.loc[('F3-F2','S'),'p_inversao_sinais']==1
def test_variance_identity(R):
    assert R['var'].identidade_ok.all()
    v=R['var'].set_index(['strategy','metrica']);assert v.loc[('F1','T'),'var_total']==0 and abs(v.loc[('F2','S'),'var_dentro_caso']-2/9)<1e-12
def test_pareto_and_baseline(R):
    p=R['par'].set_index('strategy');assert p.loc['F1','nao_dominado']==True and pd.isna(p.loc['B0','nao_dominado']) and p.loc['F3','nao_dominado']==False
    b=R['base'].set_index(['contraste','metrica']);assert b.loc[('F1-B0','T'),'delta']==300 and b.loc[('F1-B0','S'),'delta']==1
def test_regression_and_figures(R):
    s=R['summ'].set_index('strategy');assert s.loc['F1','reg_oc_qualquer']==0 and s.loc['F0','reg_oc_qualquer']==0
    f=R['figc'];assert (f.marcas==f.esperadas).all() and (f.marcas>0).all() and len(f)==9
def test_holm_monotone():
    a=RP.holm([.01,.04,.03,.2,.5]);assert np.all(a>=np.array([.01,.04,.03,.2,.5])) and a.max()<=1 and abs(a[0]-.05)<1e-12
