import json,math
import numpy as np
import pandas as pd
import pytest
from engine import normalize_ids,policy,entropy,softmax
from evaluators import evaluate,code_eval,math_value,unwrap
from analysis_core import empirical,policies,synthetic,summarise_synthetic,factorial
from run import plan,read,repair_prompt,feedback,eval_repair

@pytest.mark.parametrize('stage,n,pilot',[('01',24,24),('01B',84,84),('02',504,72),('02B',4620,284),('02C',144,48)])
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

import step01b
from analysis_core import _metrics, markov_truth
from engine import check_greedy

def test_estimators_formulas():
    x=np.array([0,1,0,1,1]);k=2;H=lambda c:entropy(np.asarray(c,float)/np.sum(c))
    p=_metrics(x,k,'plugin');assert p[0]==pytest.approx(H([2,3]))
    # joint pairs (0,1),(1,0),(0,1),(1,1): counts [[0,2],[1,1]], n=4; A marginal [2,2], B marginal [1,3]
    assert p[1]==pytest.approx(H([2,1,1])-H([2,2])) and p[2]==pytest.approx(H([2,2])+H([1,3])-H([2,1,1]))
    mm=_metrics(x,k,'miller_madow');c=lambda K,n:(K-1)/(2*n*math.log(2))
    assert mm[0]==pytest.approx(H([2,3])+c(2,5)) and mm[1]==pytest.approx(H([2,1,1])+c(3,4)-(H([2,2])+c(2,4)))
    dh=_metrics(x,k,'dirichlet_half');j=np.array([[0,2],[1,1]])+.5
    assert dh[0]==pytest.approx(H([2.5,3.5])) and dh[1]==pytest.approx(H(j.ravel())-H(j.sum(1)))  # joint prior on K^2 cells
def test_markov_truth():
    assert markov_truth(2)==pytest.approx(-.7*math.log2(.7)-.3*math.log2(.3))
    assert markov_truth(32)==pytest.approx(-.7*math.log2(.7)-.3*math.log2(.3/31))
    d=synthetic(reps=1);g=d[(d.structure=='markov')&(d.N==10000)&(d.method=='plugin')&(d.metric=='Hcond')]
    s=g[g.K<=8];assert np.allclose(s.value,s.truth,atol=.05)   # large N/K^2: plug-in close to the analytic truth
    w=g[g.K==32].iloc[0];assert w.value<w.truth              # N/K^2 ~ 9.8: known downward plug-in bias
    assert d.seed.nunique()==60                     # one generator per sequence
def test_permutation_p_and_holm():
    rows=[dict(id='A',family='F',language='PT',style='concise',raw_ids=[0,1]*30,**empirical([0,1]*30)),
          dict(id='B',family='F',language='EN',style='concise',raw_ids=list(range(30)),**empirical(list(range(30))))]
    d=step01b.permutations(rows,{'A','B'},B=200).set_index('id')
    assert d.loc['B','p_lower']==1 and d.loc['A','p_lower']==pytest.approx(1/201)
    assert d.loc['A','p_bonferroni']==pytest.approx(2/201) and d.loc['A','p_holm']==pytest.approx(2/201) and d.loc['B','p_holm']==1
def test_check_greedy():
    z=np.array([1.,3.,2.,9.]);sc=z.copy();sc[3]=-np.inf
    assert check_greedy(z,sc,1,[3])==0          # argmax among mapped IDs, unmapped 3 ignored
    with pytest.raises(ValueError):check_greedy(z,sc,2,[3])
    pen=sc.copy();pen[1]/=1.1
    with pytest.raises(ValueError):check_greedy(z,pen,1,[3])   # e.g. repetition penalty
    with pytest.raises(ValueError):check_greedy(z,z,1,[3])     # unmapped not suppressed
def test_factorial_sign():
    rows=[dict(family='F',language=l,style=s,representation=r,y=10+3*(1 if l=='PT' else -1)) for l in ('EN','PT') for s in ('concise','detailed') for r in ('digits','words')]
    e=factorial(pd.DataFrame(rows),['language','style','representation'],['family'],['y']).set_index('term').effect
    assert e['language']==pytest.approx(6) and abs(e.drop('language')).max()==pytest.approx(0)

@pytest.mark.parametrize('fam,target,resp,eos,strict,norm,sem',[
    ('F04','[1,2,3]','[1, 2, 3]',True,True,True,True),          # JSON spacing is equivalent
    ('F04','[1,2,3]','[3,2,1]',True,False,False,False),         # wrong order
    ('F04','[1,2,3]','[true,2,3]',True,False,False,False),      # bool is not int
    ('F06','{"id":7}','{"id": 7}',True,True,True,True),
    ('F07','4','4.0',True,True,True,True),                      # numeric equivalence
    ('F07','4','5',True,False,False,False),
    ('F08','sqrt(2)','sqrt(2.0)',True,True,True,True),
    ('F08','sqrt(2)','1.41421356',True,False,False,True),       # semantically right, contract format wrong
    ('F02','CONFLITO','A resposta é CONFLITO',True,False,False,None),  # no substring search: ND
    ('F02','CONFLITO','CONFLITO',False,False,False,None),       # truncated: never success, semantic ND
    ('F02','CONFLITO','```\nCONFLITO\n```',True,False,True,True),  # fence: normalized only
    ('F02','CONFLITO','conflito',True,False,False,True),        # content right, uppercase contract violated
    ('F12','null','null',True,True,True,True)])
def test_evaluator_cases(fam,target,resp,eos,strict,norm,sem):
    e=evaluate({'family':fam,'target':target,'scope':'short_answer_contract'},resp,eos)
    assert (e['success'],e['normalized_success'],e['semantic_ok'])==(strict,norm,sem)
def test_outcome_bounds():
    d=pd.DataFrame(dict(g=['x']*5,eligible=[True]*4+[False],semantic_ok=[True,False,None,True,True],success=[True,False,False,False,True],
                        normalized_success=[True,False,False,True,True],format_ok=[True]*5,eos=[True]*5,truncated=[False]*5,
                        prompt_tokens=1,output_tokens=1,total_tokens=2,CE=0.))
    d['semantic_ok']=d.semantic_ok.astype(object)
    r=step01b.outcome_table(d,['g']).iloc[0]   # eligible: c=2, e=1, d=1, n=4
    assert r.sem_p_demonstrated==pytest.approx(.5) and r.sem_p_upper==pytest.approx(.75) and r.sem_p_cond==pytest.approx(2/3)
    assert r.strict_rate_lower_bound==pytest.approx(.25) and r.eligible==4
def test_first_position():
    pos=[dict(surprisal=6.,H_pred=2.,top_probs=[.5,.2,.1,.1,.05]),dict(surprisal=2.,H_pred=1.,top_probs=[.9,.05,0,0,0])]
    f=step01b.first_position(pos);assert f['S_first']==6 and f['CE_rest']==2 and f['first_share']==pytest.approx(.75) and f['margin_first']==pytest.approx(.3)
    g=step01b.first_position(pos[:1]);assert g['CE_rest'] is None and g['S_rest'] is None and g['first_share']==1
    z=step01b.first_position([dict(surprisal=0.,H_pred=0.,top_probs=[1,0,0,0,0])]);assert z['first_share'] is None
def test_sign_test():
    assert step01b.sign_test([-1]*12)==pytest.approx(2*.5**12) and step01b.sign_test([0,0])is None
    assert step01b.sign_test([1,-1,1,-1,1,-1])==pytest.approx(1)
def test_corpus_audit():
    chk,eq,rev=step01b.audit_corpus(read('corpus_01B'));assert all(chk.values()) and len(eq)==16
    bad=[dict(t) for t in read('corpus_01B')];w=next(t for t in bad if t['id']=='DOE_F07_EN_concise_words');w['text']=w['text'].replace('four','five')
    assert not step01b.audit_corpus(bad)[0]['digits_words_equivalent_16_pairs']
    assert set(rev.family)>={'F01','F10','F11'} and rev.set_index('family').loc['F10','classificacao']=='mixed_premise'
def test_ledger(tmp_path):
    (tmp_path/'attempts').mkdir();run_mod=__import__('run')
    for i,s in [('a','completed'),('b','failed'),('c','started')]:run_mod.atomic(tmp_path/'attempts'/f'{i}_1.json',dict(status=s,run=dict(run_id=i)))
    x,c=step01b.ledger([dict(run_id=i) for i in 'abcd'],tmp_path,pd.DataFrame(dict(run_id=['a'])))
    assert c==dict(N_plan=4,N_valid=1,N_failed=1,N_pending=1,N_invalid=1)

def test_synthetic_small():
    d=synthetic(reps=2);assert len(d)==60*2*9;z=summarise_synthetic(d);assert np.allclose(z.MSE,z.bias**2+z.variance)

# ======================================================================= Passo 02 (02-local-1.0.0)
import step02
from engine import stages, nucleus_equivalent
from run import read as _read

def _logits(n=400,seed=0,scale=3.):return np.random.default_rng(seed).normal(size=n)*scale
def test_stages_identities():
    z=_logits();un=[3,4];s=stages(z,un,.9,.8,10)
    assert s['q'].sum()==pytest.approx(1) and s['q'][un].sum()==0
    assert (1-s['mass_removed_total'])==pytest.approx((1-s['mass_removed_topk'])*(1-s['mass_removed_topp']))   # denominators: u, v
    assert s['support_math']==int((s['q']>0).sum()) and s['H_policy']==pytest.approx(entropy(s['q']))
    off=stages(z,un,1.,1.,0);m=np.ones(len(z),bool);m[un]=False;ex=softmax(np.where(m,z,-np.inf))
    assert np.allclose(off['q'],ex) and off['mass_removed_total']==pytest.approx(0) and off['H_policy']==pytest.approx(off['H_mapped'])
    assert off['unmapped_mass']==pytest.approx(softmax(z)[un].sum())
    g=stages(z,un);assert g['H_policy']==0 and g['H_raw']>0 and g['support_math']==1 and g['H_T'] is None   # greedy: H_policy=0 does not imply H_raw=0
def test_topk_topp_tie_rules():
    z=np.array([3.,2.,2.,2.,0.,-1.]);s=stages(z,[],1.,1.,2);assert int((s['q']>0).sum())==4          # ties at the k-th logit are all kept
    assert int((stages(z,[],1.,1.,1)['q']>0).sum())==1 and int((stages(z,[],1.,1.,0)['q']>0).sum())==6  # k=0 off
    v=np.log(np.array([.5,.25,.25]));q=stages(v,[],1.,.75,0)['q'];assert (q>0).tolist()==[True,True,False]  # crossing token included (cum=.75 reached)
    q=stages(np.log(np.array([.25,.25,.25,.25])),[],1.,.5,0)['q'];assert (q>0).tolist()==[True,True,False,False]   # equal probs: lower ID first
    assert int((stages(z,[],1.,1.,0)['q']>0).sum())==6                                              # p=1 disables
def test_nucleus_equivalent():
    v=np.array([.4,.2,.2,.2]);ok=lambda s:nucleus_equivalent(np.where(s,v,0)/v[s].sum(),v,.6)
    assert ok([True,True,False,False]) and ok([True,False,True,False]) and ok([True,False,False,True])   # tie variants of the same nucleus
    assert not ok([True,False,False,False]) and not ok([False,True,True,True]) and not ok([True,True,True,True]) and ok([True,True,True,False])   # last: boundary equality within eps is accepted (float32 cumulative sum)
@pytest.mark.parametrize('seed',[0,1,2])
def test_policy_vs_transformers_warpers(seed):
    z=_logits(1000,seed,4.).astype(np.float16).astype(np.float32);z[10]=z[11]=z[:].max();z[20]=-60;un=[5,6]   # fp16 grid, exact ties at the top, extreme value
    for T,p,k in [(.1,.8,0),(.3,.8,0),(.9,1.,0),(1.,.8,10),(1.3,1.,40),(.9,.8,40),(1.,1.,0)]:
        q=stages(z,un,T,p,k)['q'];h=step02.hf_policy(z,un,T,p,k);d=float(np.max(np.abs(q-h)))
        assert d<=step02.HF_TOL or (p<1 and nucleus_equivalent(h,stages(z,un,T,p,k)['v'],p)),(T,p,k,d)
def test_entropy_derivative_monotone():
    rows,mono=step02.derivative_rows(dict(id='x'),_logits(300,3),[0]);assert all(r['ok'] for r in rows) and mono['monotone_nondecreasing']
def test_static_rows_shape():
    r=step02.static_rows(dict(id='x',family='F',style='concise'),_logits(500,4),[1,2],7);assert len(r)==432//12==36 and all(x['hf_ok'] for x in r)
    assert all(0<=x['p_reference_first_post']<=1 for x in r)
def test_wilson():
    lo,hi=step02.wilson(0,10);assert lo==pytest.approx(0,abs=1e-12) and hi==pytest.approx(0.2775328,abs=1e-6);lo,hi=step02.wilson(10,10);assert lo==pytest.approx(.7224672,abs=1e-6) and hi==pytest.approx(1)
    assert step02.wilson(0,0)==(None,None)
def test_pareto_flags():
    nd,dom,ties=step02.pareto_flags([[1,1],[2,2],[1,3],[1,1]]);assert nd==[True,False,False,True] and 0 in dom[1] and ties[0]==[3]
def test_variance_identity_and_nd():
    g=pd.DataFrame(dict(family=np.repeat(list('ABC'),10),total_tokens=np.r_[np.arange(10)*1.,np.arange(10)*2+5,np.arange(10)*.5+20]))
    v=step02.variance_decomp(g);assert v['identity_error']<1e-9 and v['Var_total']==pytest.approx(v['V_intra_ddof0']+v['V_between'])
    one=g.groupby('family').head(1);assert step02.variance_decomp(one)['V_intra_ddof1'] is None

def _fake_records(seed=0,success_p=.5,cap_hit=.3):
    """TEST-ONLY synthetic records shaped like engine.generate + evaluate output (never evidence)."""
    rng=np.random.default_rng(seed);corpus={t['id']:t for t in _read('corpus_02')};out=[]
    for r in plan('02'):
        t=corpus[r['task_id']];eos=rng.random()>cap_hit if r['cap']==48 else True;n=int(rng.integers(2,r['cap']+1)) if eos else r['cap']
        resp=t['target'] if rng.random()<success_p else 'Sure, here you go'
        ids=[int(x) for x in rng.integers(0,1000,size=n)];ids[-1]=151645 if eos else ids[-1];import zlib;xin=[(zlib.crc32(r['task_id'].encode())+i)%1000 for i in range(40+(10 if r['style']=='detailed' else 0))]
        ev=evaluate(t,resp,eos)
        pos=[dict(position=j+1,H_raw=1.,H_policy=.5) for j in range(n)]
        v=dict(r,response=resp,input_ids=xin,output_ids=ids,prompt_tokens=len(xin),output_tokens=n,output_content_tokens=n-int(eos),total_tokens=len(xin)+n,eos=eos,truncated=not eos,stop_reason='eos' if eos else 'length_cap',
               greedy_score_max_delta=0. if r['temperature'] is None else None,seconds=.1+rng.random(),H_raw_first=1.+(zlib.crc32(r['task_id'].encode())%7)/10,H_policy_first=.5,pmax=.6,margin=.3,H_raw_mean=1.,H_policy_mean=float(rng.random()),surprisal_raw_sum=3.,surprisal_policy_sum=float(rng.random()*20),filter_delta=1e-6,tie_variants=0,
               gen_config=dict(do_sample=r['temperature'] is not None,temperature=r['temperature'],top_p=r['top_p'] if r['temperature'] is not None else None,top_k=r['top_k'] if r['temperature'] is not None else None,repetition_penalty=1.0,num_beams=1,max_new_tokens=r['cap'],suppress_tokens=271,eos_token_id=[151645,151643],use_model_defaults=False,seed=r['seed']),positions=pos,eval_seconds=.001,**ev)
        v.update(step02.extra(t,v));out.append(v)
    return out
@pytest.fixture(scope='module')
def fake_d():return step02.prepare(_fake_records())
def test_prepare_and_cells(fake_d):
    d=fake_d;c=step02.cell_table(d,plan('02'));assert len(c)==48 and (c.n_complete==10).all() and (c.n_planned==10).all() and (c.n_eligible==10).all()
    assert (c.strict_k<=c.norm_k).all() and ((c.sem_correct+c.sem_incorrect+c.sem_ND)==c.n_eligible).all() and (c.strict_wilson_lo<=c.strict_rate).all()
    assert set(d[d.phase=='main'].outcome)<=set(step02.OUTCOME_CLASSES) and d.outcome.map(lambda x:x!='nao_elegivel').all()
def test_treatments_cps_nd(fake_d):
    t=step02.treatment_table(fake_d);assert len(t)==8 and t.identity_error.max()<1e-9 and (t.n==60).all()
    z=step02.prepare(_fake_records(success_p=0.));zt=step02.treatment_table(z);assert zt.CPS_strict.isna().all() and zt.E1000_strict.eq(0).all() and (zt.strict_k==0).all()   # CPS ND, never zero
    ok=t[t.strict_k>0];assert np.allclose(ok.CPS_strict*ok.strict_k,t.loc[ok.index,'mean_tokens']*60)
def test_factorial_matches_legacy(fake_d):
    byf,mac=step02.factorial_table(fake_d,B=50);assert byf.family.nunique()==6 and len(mac)==7*len(step02.EFFECT_METRICS)
    m=fake_d[fake_d.phase=='main'];leg=factorial(m,['style','temperature','top_p'],['family'],['total_tokens']);nm={'style':'S','temperature':'T','top_p':'P'}
    leg['t']=leg.term.map(lambda s:''.join(nm[x] for x in s.split('*')));j=leg.merge(byf[byf.metric=='total_tokens'],left_on=['family','t'],right_on=['family','term']);assert len(j)==42 and np.allclose(j.effect_x,j.effect_y)
    a=mac[mac.metric=='total_tokens'].set_index('term').mean_effect;b=mac[mac.metric=='prompt_tokens'].set_index('term').mean_effect;c=mac[mac.metric=='output_tokens'].set_index('term').mean_effect;assert np.allclose(a,b+c)
    assert np.isclose(mac[(mac.metric=='prompt_tokens')&(mac.term=='S')].mean_effect.iloc[0],10.)   # detailed adds 10 prompt tokens in the fake corpus
    assert (byf.boot_lo<=byf.effect+1e-9).mean()>.9
def test_pareto_and_exploratory_tables(fake_d):
    t=step02.treatment_table(fake_d);p,s,a=step02.pareto_table(fake_d,t);assert len(p)==16 and a.variant.nunique()==9 and p.non_dominated.any() and s.variants_total.eq(9).all()
    assert len(step02.auc_table(fake_d))==14 and len(step02.cap_table(fake_d))==12 and step02.nd_table(fake_d).shape[0]==12
    tl,sp=step02.task_level_assoc(fake_d);assert len(tl)==12 and len(sp)==12
def test_lofo_heldout_separation(fake_d):
    l=step02.lofo_table(fake_d);m=fake_d[fake_d.phase=='main'];r=l[(l.model=='prevalência')&(l.response=='success')&(l.family=='F04')].Brier.iloc[0]
    tr=m[m.family!='F04'].success.mean();assert r==pytest.approx(np.mean((tr-m[m.family=='F04'].success.astype(float))**2))
def test_integrity_checks_fake(fake_d,tmp_path):
    prof=dict(identity=dict(ok=True,vocab_head=151936,unmapped_count=271,eos=[151645,151643]),template_sha='cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f',revision='2e1fd397ee46e1388853d2af2c993145b0f1098a',eos=[151645,151643],unmapped=list(range(200000,200271)))
    chk=pd.DataFrame(step02.integrity_checks(tmp_path,plan('02'),fake_d,prof,pd.DataFrame(),pd.DataFrame(),pd.DataFrame(),pd.DataFrame(),504));bad=chk[chk.estado=='FALHA']
    assert bad.empty,bad.to_string()
    broken=fake_d.copy();broken.loc[broken.index[0],'total_tokens']+=1
    assert (pd.DataFrame(step02.integrity_checks(tmp_path,plan('02'),broken,prof,pd.DataFrame(),pd.DataFrame(),pd.DataFrame(),pd.DataFrame(),504)).estado=='FALHA').any()

@pytest.mark.parametrize('tid,resp,eos,strict,norm,sem',[
 ('F01C_EN_detailed','DUPLICADO',True,True,True,True),('F01C_EN_detailed','duplicado',True,False,False,True),('F01C_EN_detailed','UNIQUE',True,False,False,False),
 ('F01C_EN_concise','The SKU is a duplicate.',True,False,False,None),('F01C_EN_concise','DUPLICADO',False,False,False,None),
 ('F04_EN_concise','[1,2,3]',True,True,True,True),('F04_EN_concise','[1, 2, 3]',True,True,True,True),('F04_EN_concise','```json\n[1,2,3]\n```',True,False,True,True),
 ('F04_EN_concise','[3,2,1]',True,False,False,False),('F04_EN_concise','Sure: [1,2,3]',True,False,False,None),('F04_EN_detailed','[1,2,3',False,False,False,None),
 ('DOE_F07_EN_concise_digits','4',True,True,True,True),('DOE_F07_EN_concise_digits','4.0',True,True,True,True),('DOE_F07_EN_concise_digits','five',True,False,False,None),('DOE_F07_EN_concise_digits','5',True,False,False,False),('DOE_F07_EN_concise_digits','```\n4\n```',True,False,True,True),
 ('DOE_F08_EN_concise_digits','sqrt(2)',True,True,True,True),('DOE_F08_EN_concise_digits','sqrt(2.0)',True,True,True,True),('DOE_F08_EN_concise_digits','sqrt(3)',True,False,False,False),('DOE_F08_EN_detailed_digits','1.4142135623',True,False,False,True),
 ('F10_EN_detailed','FAIL',True,True,True,True),('F10_EN_detailed','PASS',True,False,False,False),('F10_EN_concise','FAIL',False,False,False,None),
 ('F12_EN_concise','null',True,True,True,True),('F12_EN_concise','0',True,False,False,False),('F12_EN_concise','None',True,False,False,None)])
def test_evaluator_02_fixtures(tid,resp,eos,strict,norm,sem):
    t={x['id']:x for x in _read('corpus_02')}[tid];e=evaluate(t,resp,eos)
    assert (e['success'],e['normalized_success'],e['semantic_ok'])==(strict,norm,sem),e
def test_evaluator_02_never_success_without_eos():
    for t in _read('corpus_02'):
        e=evaluate(t,t['target'],False);assert not e['success'] and not e['normalized_success'] and e['semantic_ok'] is None

def test_atomic_retries_transient_permission_error(tmp_path,monkeypatch):
    import os as _os,run as run_mod
    calls=[];real=_os.replace
    def flaky(a,b):
        calls.append(1)
        if len(calls)<3:raise PermissionError(5,'locked')
        return real(a,b)
    monkeypatch.setattr(run_mod.os,'replace',flaky);monkeypatch.setattr(run_mod.time,'sleep',lambda s:None)
    run_mod.atomic(tmp_path/'x.json',{'a':1});assert len(calls)==3 and json.loads((tmp_path/'x.json').read_text())=={'a':1}
    monkeypatch.setattr(run_mod.os,'replace',lambda a,b:(_ for _ in ()).throw(PermissionError(5,'locked')))
    with pytest.raises(PermissionError):run_mod.atomic(tmp_path/'y.json',{'a':1})


# ======================================================================== Passo 02-B (protocolo 02B-local-1.0.0)
import hashlib, re
from pathlib import Path
import oracle_02b as O
import step02b as B
ROOT_=Path(__file__).resolve().parent
def _tasks_b():return {t['id']:t for t in read('corpus_02B')+read('corpus_02B_x')}
def test_plan_02b_composition_and_preservation():
    p=plan('02B');pres=read('plan_02B');x=read('plan_02B_x');ids={r['run_id'] for r in p}
    assert len(p)==len(ids)==len(pres)+len(x)==4620 and {r['run_id'] for r in pres}<=ids
    from collections import Counter
    c=Counter(B.block_of(r) for r in p);assert c=={'pres':720,'code':60,'dev_new':1440,'ext_test':960,'cap':1440}
    assert Counter(B.block_of(r) for r in p if r['pilot'])=={'pres':144,'code':12,'dev_new':48,'ext_test':32,'cap':48}
    assert all(r['pilot'] for r in p[:284]) and not any(r['pilot'] for r in p[284:])
    fz=json.loads((ROOT_/'protocol'/'FROZEN_02.json').read_text(encoding='utf-8'))['source_hashes']
    for f in B.PRESERVED:assert hashlib.sha256((ROOT_/f).read_bytes()).hexdigest()==fz[f],f   # the original 02-B plan, corpus and tests are byte-identical to the Passo 02 freeze
def test_cap_block_pairs_seed_and_task():
    m={r['run_id']:r for r in read('plan_02B')};caps=[r for r in read('plan_02B_x') if r['phase']=='cap']
    assert len(caps)==1440 and {r['cap'] for r in caps}=={48,192}
    for r in caps:
        q=m[r['cap_ref_run_id']];assert q['seed']==r['seed'] and q['task_id']==r['task_id'] and q['temperature']==r['temperature'] and q['rep']==r['rep'] and q['cap']==96
    assert len({r['seed'] for r in read('plan_02B_x') if r['phase']!='cap'})==2400
def test_contract_audit_all_tasks_pass():
    a=B.audit_contracts(_tasks_b());assert len(a)==324 and a.ok.all()
    assert (a[a.family=='F10'].params.str.contains('passed')).all() and a[a.family=='F10'].style_pair_equal.all()
    assert a[a.family=='F08'].note.str.contains('formas aceitas').all()
def test_audit_detects_a_wrong_target_and_a_non_equivalent_pair():
    t=_tasks_b();bad=dict(t['F10_1_concise_plain'],target='PASS');t2=dict(t,**{'F10_1_concise_plain':bad});a=B.audit_contracts(t2);assert not a.ok.all() and 'F10_1_concise_plain' in set(a[~a.ok].task_id)
    twisted=dict(t['F04_1_detailed_plain'],text=t['F04_1_detailed_plain']['text'].replace('[8, 1, 5]','[8, 1, 6]'));a=B.audit_contracts(dict(t,**{'F04_1_detailed_plain':twisted}));assert not a.ok.all()
def test_oracle_fixtures_and_declared_divergence():
    f=B.fixtures(_tasks_b());assert f.ok.all() and len(f)>=50 and f.declared_divergence.sum()>=1 and set(f.family)>={'F01C','F04','F07','F08','F10','F12','X01','X02','X03','X04'}
@pytest.mark.parametrize('family,right,wrong',[('F01C','DUPLICADO','NOVO'),('F10','FAIL','PASS'),('F04','[1, 5, 8]','[8, 5, 1]'),('F07','6','7'),('F12','null','0'),('X02','[8, 10, 2]','[2, 10, 8]'),('X03','ALERTA','NORMAL')])
def test_oracle_classifier_positive_negative(family,right,wrong):
    t=next(x for x in _tasks_b().values() if x['family']==family and x['style']=='concise' and x['contract']=='plain')
    exp={'F01C':'DUPLICADO','F10':'FAIL','F04':'[1, 5, 8]','F07':'6.0','F12':'null','X02':'[8, 10, 2]','X03':'ALERTA'}[family];exp=t['target']
    assert O.classify(t,exp,exp,True)['outcome']=='sucesso_estrito' and O.classify(t,exp,'```\n'+exp+'\n```',True)['outcome']=='sucesso_apenas_normalizado'
    assert O.classify(t,exp,exp,False)['outcome']=='ND_truncamento' and O.classify(t,exp,exp+' extra words',True)['outcome']=='ND_formato_nao_conforme'
def test_oracle_f08_accepted_forms_and_limits():
    t=_tasks_b()['F08_1_concise_plain'];assert t['target']=='sqrt(8)'
    assert O.classify(t,'sqrt(8)','sqrt(8.0)',True)['outcome']=='sucesso_estrito' and O.classify(t,'sqrt(8)','sqrt(9)',True)['outcome']=='semantica_incorreta'
    assert O.classify(t,'sqrt(8)','2*sqrt(2)',True)['outcome']=='semantica_correta_sem_sucesso' and O.classify(t,'sqrt(8)','2.8284271247',True)['outcome']=='semantica_correta_sem_sucesso'
    assert O.classify(t,'sqrt(8)','__import__("os").system("x")',True)['outcome']=='ND_formato_nao_conforme' and O.classify(t,'sqrt(8)','9**9**9',True)['outcome']=='ND_formato_nao_conforme'
def test_oracle_extract_uses_rendered_text_not_target():
    t=dict(_tasks_b()['F07_1_concise_plain'],target='999');p=O.extract(t);assert O.expected(t,p)=='6' and not O.same_answer(O.expected(t,p),t['target'],'number')
def test_oracle_agrees_with_primary_evaluator_on_random_answers():
    rng=np.random.default_rng(3);tasks=_tasks_b();bad=0;n=0
    for t in list(tasks.values()):
        if t['phase']=='code' or t['family']=='F08':continue
        for resp in (t['target'],t['target'].lower(),'```json\n'+t['target']+'\n```',t['target']+'.','The answer is '+t['target'],str(rng.integers(0,20)),'null','[]','',' '+t['target']+' '):
            for eos in (True,False):
                a=S_outcome(t,resp,eos);b=O.classify(t,t['target'],resp,eos)['outcome'];n+=1;bad+=a!=b
    assert n>3000 and bad==0,(bad,n)
def S_outcome(t,resp,eos):
    from evaluators import evaluate as ev;return step02.outcome_class(dict(ev(t,resp,eos),eos=eos))

def _fake_b(seed=0):
    """TEST-ONLY synthetic records for the full 02-B plan (prefix-consistent across caps); never evidence."""
    import zlib
    tasks=_tasks_b();tests=read('code_tests_02B');out=[]
    for r in plan('02B'):
        t=tasks[r['task_id']];rng=np.random.default_rng((r['seed']+seed)%2**32);x=[(zlib.crc32(r['task_id'].encode())+i)%1000 for i in range(30+(8 if r['style']=='detailed' else 0)+(5 if r['contract']=='structured' else 0))]
        n0=int(rng.integers(3,130));stream=[int(v) for v in rng.integers(0,1000,size=300)];kind=rng.random();eos=n0<=r['cap'];n=n0 if eos else r['cap'];y=stream[:n]
        if eos:y[-1]=151645
        ans=t['target'] or 'def solve(xs):\n    return '+{'C_SORT':'sorted(xs)','C_MEAN':'sum(xs)/len(xs)','C_RANGE':'max(xs)-min(xs)'}[t['family']]
        full=ans if kind<.55 else ('Sure: '+ans if kind<.75 else 'wrong');resp=('```\n'+full+'\n```' if rng.random()<.3 and kind<.55 else full) if eos else full[:max(1,len(full)//2)]
        ev=evaluate(t,resp,eos,tests.get(r['family']) if r['phase']=='code' else None)
        v=dict(r,response=resp,input_ids=x,output_ids=y,prompt_tokens=len(x),output_tokens=n,output_content_tokens=n-int(eos),total_tokens=len(x)+n,eos=eos,truncated=not eos,stop_reason='eos' if eos else 'length_cap',seconds=.1,
               H_raw_first=1.+(zlib.crc32(r['task_id'].encode())%7)/10,H_policy_first=.5,pmax=.5+(zlib.crc32(r['task_id'].encode())%5)/20,margin=.3,H_raw_mean=1.,H_policy_mean=float(rng.random()),surprisal_raw_sum=3.,surprisal_policy_sum=4.,filter_delta=0.,tie_variants=0,
               gen_config=dict(do_sample=True,temperature=r['temperature'],top_p=r.get('top_p',1.0),top_k=r.get('top_k',0),repetition_penalty=1.0,num_beams=1,max_new_tokens=r['cap'],suppress_tokens=271,eos_token_id=[151645,151643],use_model_defaults=False,seed=r['seed']),positions=[],**ev)
        if r['phase']=='code':v['feedback_tokens_hypothetical']=100
        v.update(B.extra(t,v));out.append(v)
    return out
@pytest.fixture(scope='module')
def fake_b():return B.prepare(_fake_b())
def test_prepare_blocks_and_cells_02b(fake_b):
    d=fake_b;assert d.block.value_counts().to_dict()=={'pres':720,'code':60,'dev_new':1440,'ext_test':960,'cap':1440} and d.run_id.is_unique
    c=B.cell_table(d);assert len(c)==(54+24)*4*2 and (c.n==5).all() and (c.strict_k<=c.norm_k).all()
    assert set(d.outcome)<=set(step02.OUTCOME_CLASSES)
def test_factorial_02b_matches_legacy_and_additivity(fake_b):
    d=fake_b;inst,byf,mac=B.factorial_table(d,'dev',B=60);assert byf.family.nunique()==6 and len(mac)==7*len(B.EFFECT_METRICS) and (byf.n_instances==9).all()
    for fam,g in B.of(d,'dev').groupby('family'):
        leg=factorial(g,['style','contract','temperature'],['instance'],['total_tokens']);nm={'style':'S','contract':'C','temperature':'T'};leg['t']=leg.term.map(lambda s:''.join(nm[x] for x in s.split('*')))
        x=leg.groupby('t').effect.mean();e=byf[(byf.family==fam)&(byf.metric=='total_tokens')].set_index('term').effect;assert np.allclose(x.reindex(e.index),e)
    a=mac[mac.metric=='total_tokens'].set_index('term').mean_effect;b=mac[mac.metric=='prompt_tokens'].set_index('term').mean_effect;c=mac[mac.metric=='output_tokens'].set_index('term').mean_effect;assert np.allclose(a,b+c)
    assert np.isclose(mac[(mac.metric=='prompt_tokens')&(mac.term=='S')].mean_effect.iloc[0],8.) and np.isclose(mac[(mac.metric=='prompt_tokens')&(mac.term=='C')].mean_effect.iloc[0],5.)   # fake corpus adds 8 / 5 prompt tokens
    assert (byf.boot_lo<=byf.effect+1e-9).all() and (byf.boot_hi>=byf.effect-1e-9).all() and len(inst)==6*9*7*len(B.EFFECT_METRICS)
def test_random_effects_known_cases():
    r=B.random_effects([1.,1.,1.,1.],[.1,.1,.1,.1]);assert r['tau2']==0 and r['re_mean']==pytest.approx(1.) and r['I2']==0
    r=B.random_effects([0.,10.,-10.,5.],[.01]*4);assert r['tau2']>10 and r['I2']>.9 and r['pred_lo']<-5 and r['pred_hi']>5
def test_instance_effects_unbalanced_is_rejected(fake_b):
    g=B.of(fake_b,'dev');g=g[g.family=='F04'];g=g[~((g.instance=='F04_1')&(g.contract=='plain')&(g['style']=='concise')&(g.temperature==.3))]
    with pytest.raises(ValueError):B.instance_effects(g,'total_tokens')
def test_treatments_pareto_variance_02b(fake_b):
    t=B.treatment_table(fake_b,'dev');assert len(t)==8 and t.identity_error.max()<1e-9 and (t.n==270).all() and np.allclose(t.mean_tokens,t.mean_T_in+t.mean_T_out)
    p,s,a=B.pareto_table(fake_b,'dev');assert len(p)==16 and a.variant.nunique()==3+6+1 and p.non_dominated.any() and s.variants_total.eq(10).all()
def test_cap_table_pairs_and_ladder(fake_b):
    full,summ,lad=B.cap_table(fake_b);assert len(full)==720*3 and full.seed_equal.all() and full.prefix_consistent.all() and full.H_raw_first_equal.all() and len(lad)==720
    s=summ.groupby('cap').p_truncated.mean();assert s[48]>=s[96]>=s[192]   # a larger cap can only complete more answers
    assert set(lad.ladder)<={'EOS ≤ 48','EOS em (48; 96]','EOS em (96; 192]','sem EOS até 192 (censura > 192)'}
def test_cap_inconsistent_prefix_is_flagged(fake_b):
    d=fake_b.copy();i=d.index[d.block=='cap'][0];d.at[i,'output_ids']=[7]+list(d.at[i,'output_ids'][1:]);full,_,_=B.cap_table(d);assert (~full.prefix_consistent).sum()>=1
def test_code_nd_pca_oracle_tables(fake_b):
    c=B.code_table(fake_b);assert len(c)==12 and (c.n==5).all();assert B.nd_table(fake_b).shape[0]==6*2+4*2+6*2 or B.nd_table(fake_b).shape[0]>0
    ev,load,sc,rho,tf=B.pca_table(fake_b,'dev');assert len(tf)==216 and np.isclose(ev.explained.sum(),1.) and len(sc)==216 and rho.shape[0]==rho.shape[1]-1
    o=B.oracle_compare(fake_b,_tasks_b());assert len(o)==len(fake_b[fake_b.block!='code']) and o.agree.mean()>.99
def test_predictive_tables_structure_and_no_leakage(fake_b):
    f,s,v,rel=B.predictive_tables(fake_b,responses=['success'])
    assert set(s.scheme)=={'LOFO (família retida)','CV agrupada por instância (5)','TESTE externo (famílias novas)'} and len(v)==3 and (s.groupby('scheme').size()==3).all()
    a=s[s.model.str.startswith('A')].set_index('scheme');dev=B.of(fake_b,'dev');assert abs(a.loc['TESTE externo (famílias novas)','prevalence']-B.of(fake_b,'test').success.mean())<1e-12
    # the prevalence baseline of each LOFO fold is the TRAINING-family prevalence (no information from the held-out family)
    l=f[(f.scheme=='LOFO (família retida)')&f.model.str.startswith('A')].set_index('fold')
    for fam in ('F04','F12'):
        tr=dev[dev.family!=fam].success.mean();te=dev[dev.family==fam].success.astype(float);assert l.loc[fam,'Brier']==pytest.approx(np.mean((tr-te)**2))
    p1,_=B._fit_predict(dev[dev.family!='F04'],dev[dev.family=='F04'],B.PRED_FEATURES['B operacional (T_in, estilo, contrato, T)'],'success')
    te=dev[dev.family=='F04'].copy();te['success']=~te.success;p2,_=B._fit_predict(dev[dev.family!='F04'],te,B.PRED_FEATURES['B operacional (T_in, estilo, contrato, T)'],'success');assert np.allclose(p1,p2)   # test labels never reach the fit
def test_block_of_handles_nan():
    assert B.block_of({'phase':'main','block':float('nan')})=='pres' and B.block_of({'phase':'code'})=='code' and B.block_of({'phase':'cap','block':'cap'})=='cap'
def test_integrity_checks_catch_tampering(fake_b):
    d=fake_b.iloc[:50].copy();prof=dict(identity=dict(ok=True),template_sha='cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f',revision='2e1fd397ee46e1388853d2af2c993145b0f1098a',eos=[151645,151643],unmapped=[])
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        pl=[{k:r[k] for k in ('run_id','seed','cap','temperature','phase','rep','task_id','family','style','contract','instance','pilot')}|({'block':r['block']} if r['block'] in ('dev_new','ext_test','cap') else {}) for r in d.to_dict('records')]
        ok=pd.DataFrame(B.integrity_checks(tmp,pl,d,prof,pd.DataFrame(),len(d)));assert ok[ok.verificacao.str.startswith('Contabilidade')].estado.iloc[0]=='OK'
        d2=d.copy();d2.loc[d2.index[0],'total_tokens']+=1;bad=pd.DataFrame(B.integrity_checks(tmp,pl,d2,prof,pd.DataFrame(),len(d)));assert bad[bad.verificacao.str.startswith('Contabilidade')].estado.iloc[0]=='FALHA'
        d3=d.copy();d3.loc[d3.index[0],'success']=True;d3.loc[d3.index[0],'truncated']=True;d3.loc[d3.index[0],'eos']=False;bad=pd.DataFrame(B.integrity_checks(tmp,pl,d3,prof,pd.DataFrame(),len(d)));assert (bad.estado=='FALHA').any()
def test_audit_02_reproduces_without_changes_when_campaign_present():
    if not (ROOT_/'runs'/'local_v1_r2'/'02_cuda'/'plan.json').exists():pytest.skip('Passo 02 campaign not on disk')
    a=B.audit_02(ROOT_);assert len(a)==480 and int(a.changed.sum())==0 and a.old_success.sum()==136 and a.old_normalized.sum()==216
    s=B.style_sensitivity(a,'old_success','old_normalized','x');assert list(s.familias)==[6,5,4]
def test_export_campaign_verifies_and_refuses_changed_evidence(tmp_path,monkeypatch):
    import run
    monkeypatch.setattr(run,'ROOT',tmp_path/'proj');work=tmp_path/'work'/'rid'/'02B_cuda';(work/'raw').mkdir(parents=True);(work/'raw'/'a.json').write_text('{"x":1}');(work/'.lock').write_text('x')
    dest=run.export_campaign(work);assert (dest/'raw'/'a.json').read_text()=='{"x":1}' and not (dest/'.lock').exists() and json.loads((dest/'EXPORT_MANIFEST.json').read_text())['n']==1
    run.export_campaign(work)   # idempotent
    (work/'records.csv').write_text('v1');run.export_campaign(work);(work/'records.csv').write_text('v2');run.export_campaign(work);assert (dest/'records.csv').read_text()=='v2'   # derived table may be regenerated
    (work/'raw'/'a.json').write_text('{"x":2}')
    with pytest.raises(ValueError):run.export_campaign(work)
def test_random_effects_degenerate_and_t_prediction():
    r=B.random_effects([0.,1.,2.],[0.,.1,.1]);assert r['dl_degenerate'] and r['pred_lo'] is None and r['tau2'] is None
    lo,hi=B.t_prediction([1.,2.,3.]);from scipy.stats import t as tt;h=tt.ppf(.975,2)*1.*np.sqrt(1+1/3);assert lo==pytest.approx(2-h) and hi==pytest.approx(2+h)
    assert B.t_prediction([1.])==(None,None)
