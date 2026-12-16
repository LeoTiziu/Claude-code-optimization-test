"""Testes do Passo 02-C (sem modelo, sem inferência). Fixtures em pasta temporária."""
import json, re, sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import step02c as C
import run
from analysis_core import truncation_expected

CORPUS=json.loads((ROOT/'data'/'corpus_02C.json').read_text(encoding='utf-8'))
GEN=C.generation_material();EV={c['case_id']:c for c in json.loads(C.EVAL_FILE.read_text(encoding='utf-8'))};FULL={c['case_id']:c for c in CORPUS}
FIX={'TRIM':'(sum(xs)-min(xs)-max(xs))/(len(xs)-2)','SECOND':'sorted(xs)[-2]','DESC':'sorted(xs,reverse=True)','MIDRANGE':'(min(xs)+max(xs))/2'}
def raw(case,resp,eos=True,rid='x'):return dict(run_id=rid,task_id=case,response=resp,eos=eos)

def test_materials_are_the_derivation_of_the_corpus():
    g,e=C.split_materials(CORPUS)
    assert g==json.loads(C.GEN_FILE.read_text(encoding='utf-8')) and e==json.loads(C.EVAL_FILE.read_text(encoding='utf-8'))
def test_generation_material_has_no_hidden_tests():
    txt=C.GEN_FILE.read_text(encoding='utf-8')
    assert 'confirmation' not in txt
    for c in CORPUS:
        g=GEN[c['case_id']];assert set(g)=={'case_id','family','requirement','initial','public'}
        hidden={json.dumps(d['input']) for d in c['confirmation']['details']}
        assert not hidden & {json.dumps(d['input']) for d in g['public']['details']}
def test_plan_equals_original_plan():
    assert C.plan(GEN)==run.plan('02C')
    p=C.plan(GEN);assert len(p)==144 and sum(r['pilot'] for r in p)==48 and all(r['rep']==0 for r in p[:48])
    seeds={}
    for r in p:seeds.setdefault((r['task_id'],r['rep']),set()).add(r['seed'])
    assert all(len(v)==1 for v in seeds.values()) and len(seeds)==36   # same seed for the 4 strategies (pairing)
def test_prompt_from_generation_material_equals_prompt_from_corpus():
    for cid,c in FULL.items():
        for s in C.STRATEGIES:assert C.prompt(GEN[cid],s)[0]==run.repair_prompt(c,s)
def test_prompt_structure_and_no_hidden_inputs():
    for cid,g in GEN.items():
        f0=C.prompt(g,'F0')[0];assert C.prompt(g,'F0')[1]==''
        for s in ('F1','F2','F3'):
            p,fb=C.prompt(g,s);assert p==f0+C.DIAG_SEP+fb and fb
            for h in EV[cid]['confirmation_tests']:
                assert json.dumps(h['input']) not in fb and json.dumps(h['input'],separators=(',',':')) not in fb
def test_f2_f3_carry_the_same_fields():
    for g in GEN.values():
        f2=C.prompt(g,'F2')[1];f3=json.loads(C.prompt(g,'F3')[1])
        m=re.fullmatch(r'Passed (\d+) of (\d+)\. First failure: input=(.*?); expected=(.*?); (actual|error)=(.*?); passed=false\.',f2);assert m
        ff=f3['first_failure'];assert int(m[1])==f3['passed'] and int(m[2])==f3['total'] and json.loads(m[3])==ff['input'] and json.loads(m[4])==ff['expected']
        assert (json.loads(m[6]) if m[5]=='actual' else m[6])==ff[m[5]] and ff['passed'] is False and set(ff)=={'input','expected',m[5],'passed'}
def test_f1_has_all_public_tests():
    for g in GEN.values():
        j=json.loads(C.prompt(g,'F1')[1]);assert j['total']==4 and j['tests']==g['public']['details']
def test_corpus_checks_oracle_and_initial_faults():
    d,ok=C.corpus_checks();assert ok and len(d)==12 and d.initial_fails_public.all() and d.oracle_ok.all() and d.initial_reproduced.all()
def test_oracle_rejects_invalid_domain():
    for fam,xs in (('TRIM',[1,2]),('SECOND',[1]),('MIDRANGE',[])):
        with pytest.raises(ValueError):C.oracle(fam,xs)

@pytest.mark.parametrize('cid',list(FULL))
def test_correct_fix_succeeds_and_matches_run_eval_repair(cid):
    fam=FULL[cid]['family'];r=raw(cid,'def solve(xs):\n    return '+FIX[fam]);e=C.evaluate_attempt(EV[cid],r);x=run.eval_repair(FULL[cid],r)
    assert e['outcome']=='sucesso' and e['success'] and e['success_strict'] and bool(x['normalized_success']) and bool(x['success'])
    assert e['reg_public_count']==0 and e['reg_conf_count']==0
def test_fence_is_normalized_not_strict():
    r=raw('TRIM_1','```python\ndef solve(xs):\n    return '+FIX['TRIM']+'\n```');e=C.evaluate_attempt(EV['TRIM_1'],r)
    assert e['success'] and not e['success_strict'] and e['removed_fence']
def test_truncation_is_nd_and_never_success():
    e=C.evaluate_attempt(EV['TRIM_1'],raw('TRIM_1','def solve(xs):\n    return '+FIX['TRIM'],eos=False))
    assert e['outcome']=='ND_truncamento' and not e['success'] and e['reg_public_count'] is None and e['confirmation_passed'] is None
def test_invalid_and_unsupported_outputs():
    assert C.evaluate_attempt(EV['DESC_1'],raw('DESC_1','def solve(xs):\n    return sorted(xs'))['outcome']=='invalida_sintaxe'
    assert C.evaluate_attempt(EV['DESC_1'],raw('DESC_1','def solve(xs):\n    ys=sorted(xs)\n    return ys[::-1]'))['outcome']=='invalida_estrutura'
    e=C.evaluate_attempt(EV['DESC_1'],raw('DESC_1','def solve(xs):\n    return [x for x in sorted(xs,reverse=True)]'));assert e['outcome']=='ND_nao_suportado' and not e['determined'] and e['reg_conf_any'] is None
def test_partial_fix_is_failure_and_regression_is_counted():
    # MIDRANGE_3 initial (mean) passes 3/4 public and 4/6 hidden; max(xs) breaks several tests that passed initially
    e=C.evaluate_attempt(EV['MIDRANGE_3'],raw('MIDRANGE_3','def solve(xs):\n    return max(xs)'))
    assert e['outcome']=='falha_testes' and e['reg_public_any'] and e['reg_public_count']>=1 and e['reg_public_base']==3 and abs(e['reg_public_rate']-e['reg_public_count']/3)<1e-12
def test_regression_rate_nd_without_initial_passes():
    # SECOND_3 initial passes 0/4 public: R_rate is ND (no denominator), R_count still defined
    e=C.evaluate_attempt(EV['SECOND_3'],raw('SECOND_3','def solve(xs):\n    return min(xs)'))
    assert e['reg_public_base']==0 and e['reg_public_rate'] is None and e['reg_public_count']==0 and e['reg_public_nd_reason']
@pytest.mark.parametrize('src',['def solve(xs):\n    return __import__("os").system("echo x")','def solve(xs):\n    return open("x").read()','def solve(xs):\n    return (lambda: 1)()',
                                'import os\ndef solve(xs):\n    return 1','def solve(xs):\n    return 10**10**10'])
def test_hostile_code_is_never_executed(src,tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path);e=C.evaluate_attempt(EV['TRIM_1'],raw('TRIM_1',src))
    assert not e['success'] and e['outcome'] in ('ND_nao_suportado','invalida_estrutura','invalida_sintaxe','falha_testes') and not list(tmp_path.iterdir())
def test_eos_at_cap_is_not_truncation():
    assert list(truncation_expected([True,False,True],[128,128,5],[128,128,128]))==[False,True,False]
    with pytest.raises(ValueError):truncation_expected([False],[5],[128])
def test_frozen_files_exist():
    assert all((ROOT/p).exists() for p in C.FROZEN_FILES)
def test_generation_code_never_opens_evaluation_material():
    src=(ROOT/'step02c.py').read_text(encoding='utf-8');gen=src.split('def generate_campaign')[1].split('def cmd_generate')[0]
    assert 'EVAL_FILE' not in gen and 'SRC_FILE' not in gen and 'corpus_02C' not in gen and 'confirmation' not in gen
