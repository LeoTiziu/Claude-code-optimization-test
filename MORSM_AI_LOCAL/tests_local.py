import json,math
import numpy as np
import pandas as pd
import pytest
from engine import normalize_ids,policy,entropy,softmax
from evaluators import evaluate,code_eval,math_value,unwrap
from analysis_core import empirical,policies,synthetic,summarise_synthetic,factorial
from run import plan,read,repair_prompt,feedback,eval_repair

@pytest.mark.parametrize('stage,n,pilot',[('01',24,24),('01B',84,84),('02',504,72),('02B',780,156),('02C',144,48)])
def test_plan(stage,n,pilot):
    p=plan(stage);assert len(p)==len({r['run_id'] for r in p})==n;assert sum(r['pilot'] for r in p)==pilot

@pytest.mark.parametrize('value',[[1,2],{'input_ids':[1,2]},{'input_ids':[[1,2]]},np.array([[1,2]]),(1,2)])
def test_adapter(value):assert normalize_ids(value)==[1,2]
@pytest.mark.parametrize('value',[[],[[1],[2]],[True,2],[-1],{}])
def test_adapter_reject(value):
    with pytest.raises((TypeError,KeyError)):normalize_ids(value)
def test_entropy():
    assert empirical([0,1]*60)['Hcond']==pytest.approx(0)
    assert empirical(list(range(120)))['Hcond']==pytest.approx(0)
    assert entropy([.5,.5])==pytest.approx(1)
    z=np.array([0,1,2,3.]);h=[entropy(policy(z,[],T)) for T in [.1,.3,.9,1.3]];assert np.all(np.diff(h)>=0)
    assert policy(z,[3],.3,1,0)[3]==0
    assert entropy(policy(z,[],None))==0
    assert policy(z,[],1,.8,2).sum()==pytest.approx(1)
    assert np.count_nonzero(policy([0,1,1],[],1,1,1))==2

def test_normalization():
    t={'family':'F04','target':'[1,2,3]'};q=evaluate(t,'```json\n[1,2,3]\n```',True);assert not q['success'] and q['normalized_success']
    assert not evaluate(t,'[1,2,3]',False)['normalized_success'];assert not evaluate(t,'[true,2,3]',True)['normalized_success']
    assert not unwrap('x\n```json\n[1]\n```')[1];assert not unwrap('```\na\n```\n```\nb\n```')[1]
    assert not evaluate({'family':'F07','target':'4'},'1e999999999',True)['success']
    assert not evaluate({'family':'F12','target':'null'},'{"value":null}',True)['success']
    assert evaluate({'family':'F01','target':'DUPLICADO','scope':'ambiguous_reference'},'DUPLICADO',True)['semantic_ok'] is None
    assert not evaluate({'family':'F11','target':'PRESERVAR','scope':'acknowledgment_only'},'PRESERVAR',True)['success']
def test_math():
    assert math_value('sqrt((1-3)^2+(5-3)^2)')==pytest.approx(math.sqrt(8))
    d=evaluate({'family':'F08','target':'sqrt(8)'},'sqrt((1-3)^2+(5-3)^2)',True,extended=True);assert d['semantic_ok'] and not d['normalized_success']
@pytest.mark.parametrize('expr',['__import__("os")','xs.__class__','open("x")','2**1000000000','sorted(xs,key=lambda x:open(x))'])
def test_unsafe(expr):assert not code_eval('def solve(xs):\n    return '+expr,[{'input':[2,1],'expected':[1,2]}],True)['supported']
def test_historical_code():
    tests=read('code_tests_02B')['C_SORT'];s='def solve(xs):\n    return sorted(xs,key=lambda x:(x,xs.count(x)))';assert not code_eval(s,tests)['supported'];assert code_eval(s,tests,True)['semantic_ok'];assert not code_eval('def solve(xs):\n    return sorted(xs,key=lambda x:xs.count(x))',tests,True)['semantic_ok']
def test_feedback_cases():
    fixed={'TRIM':'(sum(xs)-min(xs)-max(xs))/(len(xs)-2)','SECOND':'sorted(xs)[-2]','DESC':'sorted(xs,reverse=True)','MIDRANGE':'(min(xs)+max(xs))/2'}
    for c in read('corpus_02C'):
        pub=c['public']['details'];hid=c['confirmation']['details'];assert not set(tuple(r['input']) for r in pub)&set(tuple(r['input']) for r in hid)
        assert code_eval(c['initial'],pub,True)['semantic_ok'] is False;assert code_eval(c['initial'],hid,True)['semantic_ok'] is False
        assert eval_repair(c,{'response':'def solve(xs):\n    return '+fixed[c['family']],'eos':True})['normalized_success']
        assert feedback(c,'F0')==''
        assert 'confirmation' not in repair_prompt(c,'F3').lower()
        assert json.loads(feedback(c,'F3'))['first_failure']['passed'] is False

def test_var():
    d=pd.DataFrame(dict(strategy=['F0']*4,task_id=['A','A','B','B'],total_tokens=[1,3,6,8],success=[True]*4,normalized_success=[True]*4,semantic_ok=[True]*4,truncated=[False]*4));r=policies(d,['strategy'],'task_id').iloc[0];assert r.var_total==pytest.approx(d.total_tokens.var(ddof=0))
import hashlib
from pathlib import Path
import step01, historical, fake_backend
ROOT=Path(__file__).resolve().parent

def test_empirical_extras():
    e=empirical([0,1]*60);assert e['K_eff']==pytest.approx(2) and e['H0_norm']==pytest.approx(1)
    assert e['repeated_2gram']==pytest.approx(117/119) and e['repeated_3gram']==pytest.approx(116/118)  # historical C2_structured
    assert e['n_transitions']==119 and e['unique_pairs']==2 and not e['Hcond_support_limited']
    d=empirical(list(range(120)));assert d['Hcond_support_limited'] and d['repeated_2gram']==0 and d['K_eff']==pytest.approx(120)
    r=empirical([3]*10);assert r['H0_norm'] is None and r['K_eff']==pytest.approx(1)
    one=empirical([7]);assert one['Hcond'] is None and one['MI'] is None and one['repeated_2gram'] is None
def test_mi_identity():
    rng=np.random.default_rng(1);x=rng.integers(0,5,300).tolist();e=empirical(x)
    hb=entropy(np.bincount(x[1:])/299);assert e['Hcond']+e['MI']==pytest.approx(hb)
    assert e['MI']>=-1e-12 and e['Hcond']<=hb+1e-12
def test_controls():
    rows,seqs=step01.controls();c=pd.DataFrame(rows).set_index('sample_id');assert len(c)==12
    for k in (2,4,6):
        assert c.loc[f'C{k}_periodic','H0']==pytest.approx(c.loc[f'C{k}_permuted','H0'])==pytest.approx(math.log2(k))
        assert c.loc[f'C{k}_periodic','Hcond']==pytest.approx(0) and c.loc[f'C{k}_permuted','Hcond']>0.3
    assert step01.controls()[0]==rows  # deterministic seed

def test_probe_alignment_ce_ppl():
    b=fake_backend.make(16);r=b.probe('012','345')
    p=math.exp(5)/(math.exp(5)+15);s=-math.log2(p)
    assert [q['surprisal'] for q in r['positions']]==pytest.approx([s]*3)   # misalignment would give ~-log2(1/(e^5+15))
    assert r['CE']==pytest.approx(s) and r['PPL']==pytest.approx(2**s) and r['S_seq']==pytest.approx(3*s)
    assert r['bits_per_target_byte']==pytest.approx(3*s/3) and r['target_tokens']==3 and r['prompt_tokens']==3
    assert all(q['rank']==1 for q in r['positions']) and r['concat_matches_joint']
    assert r['positions'][0]['unmapped_mass']==pytest.approx(1/(math.exp(5)+15))
    assert r['causal_prefix_max_delta_prob']==pytest.approx(0,abs=1e-12) and r['logsoftmax_max_delta_bits']<1e-5
    w=b.probe('012','399');assert w['positions'][1]['rank']>1 and w['CE']>r['CE']
def test_probe_rejects():
    b=fake_backend.make(16)
    with pytest.raises(ValueError):b.probe('012','7')   # '7' -> id 13 = EOS inside reference
    with pytest.raises(TypeError):b.probe('012','')     # empty reference
def test_uniform_ce():
    z=np.zeros(8);lp=z-np.log(np.exp(z).sum());assert float(-lp[3]/np.log(2))==pytest.approx(3)

def test_paired_and_family_level():
    df=pd.DataFrame(dict(id=list('abcdefgh'),family=['F1']*4+['F2']*4,language=['PT','PT','EN','EN']*2,style=['concise','detailed']*4,N=[5,10,4,8,6,6,3,6]))
    p=step01.paired(df,'style','concise','detailed',['family','language'],['N'],'id')
    # groupby order: (F1,EN),(F1,PT),(F2,EN),(F2,PT)
    assert p['diff'].tolist()==[-4,-5,-3,0] and p.pct.tolist()==pytest.approx([-50,-50,-50,0])
    assert p.R_MAT01.tolist()==pytest.approx([50,50,50,0])   # MAT-01.2 sign: R>0 = reduction of concise vs detailed
    f=step01.family_level(p).iloc[0];assert f.n==2 and f['mean']==pytest.approx((-4.5-1.5)/2) and f.n_neg==2
    assert f.R_ratio_of_totals==pytest.approx(100*(30-18)/30) and f.R_mean_of_ratios==pytest.approx((50+25)/2)
    z=step01.paired(pd.DataFrame(dict(id=['a','b'],family=['F','F'],language=['PT','PT'],style=['concise','detailed'],N=[1,0])),'style','concise','detailed',['family','language'],['N'],'id')
    assert z.pct.iloc[0] is None
def test_mixture_manifest_b0():
    blocks,b=step01.mixture_manifest([dict(id='x',family='F01',text_sha256='h',N=3,bytes=9)])
    assert b['B_supplementary_tokens']==0 and b['m_code'] is None and all(b['checks'].values()) and blocks[0]['mandatory'] and not blocks[0]['eligible']

def test_lock(tmp_path):
    import run,psutil
    (tmp_path/'attempts').mkdir()
    with run.Lock(tmp_path,False):
        with pytest.raises(RuntimeError):run.Lock(tmp_path,False).__enter__()
    run.atomic(tmp_path/'.lock',dict(pid=2**22+12345,utc='x'));assert not psutil.pid_exists(2**22+12345)
    with pytest.raises(RuntimeError):run.Lock(tmp_path,False).__enter__()
    with run.Lock(tmp_path,True):pass
    assert not (tmp_path/'.lock').exists() and list((tmp_path/'attempts').glob('lock_recovered_*'))

def test_source_manifest():
    m=json.loads((ROOT/'data'/'source_manifest.json').read_text(encoding='utf-8'))
    for k,v in m.items():assert hashlib.sha256((ROOT/'historico'/f'{k}.md').read_bytes()).hexdigest()==v['sha256']
def test_historical_tables():
    h=ROOT/'historico'/'01.md'
    ids=historical.table_with(h,['sample_id','ids','pieces','roundtrip_exact']);assert len(ids)==48
    pos=historical.table_with(h,['sample_id','position','target_id','surprisal','prob_target']);assert len(pos)==72
    corpus={c['id']:c for c in read('corpus_01')};tx=historical.table_with(h,['sample_id','text','target','reference_units'])
    assert len(tx)==48 and all(corpus[r.sample_id]['target']==r.target for r in tx.itertuples())
def test_plan01_subset():
    p=plan('01');assert sorted({r['family'] for r in p})==['F01','F02','F04','F05','F07','F10'] and all(r['phase']=='probe' for r in p)

def test_synthetic_small():
    d=synthetic(reps=2);assert len(d)==60*2*9;z=summarise_synthetic(d);assert np.allclose(z.MSE,z.bias**2+z.variance)
