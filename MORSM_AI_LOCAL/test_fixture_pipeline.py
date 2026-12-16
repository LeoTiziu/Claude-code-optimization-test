import sys,tempfile,types,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
import run
from evaluators import evaluate
from analysis_core import empirical
import numpy as np
class FakeTok:
 def encode(self,s,**kw):return [ord(c) for c in s]
 def decode(self,s,**kw):return ''.join(map(chr,s))
 def convert_ids_to_tokens(self,s):return list(map(chr,s))
class FakeBackend:
 def __init__(self,device,offline):self.device=device;self.tok=FakeTok();self.profile={'kind':'FIXTURE ONLY','device':device};self.unmapped=[]
 def prefix(self,s):return self.tok.encode(s)
 def raw(self,ids):return np.arange(12)/10.
 def probe(self,s,target):return dict(prompt_tokens=len(s),target_tokens=len(target),CE=1.,PPL=2.,S_seq=len(target),H_pred_mean=2.,positions=[])
 def generate(self,s,seed,cap,T,p,k):
  t=next((t for t in tasks if t.get('text')==s),None)
  if t:
   ans=t['target'] or 'def solve(xs):\n    return '+{'C_SORT':'sorted(xs)','C_MEAN':'sum(xs)/len(xs)','C_RANGE':'max(xs)-min(xs)'}[t['family']]
  else:
   c=next(c for c in tasks if c['requirement'] in s);ans='def solve(xs):\n    return '+{'TRIM':'(sum(xs)-min(xs)-max(xs))/(len(xs)-2)','SECOND':'sorted(xs)[-2]','DESC':'sorted(xs,reverse=True)','MIDRANGE':'(min(xs)+max(xs))/2'}[c['family']]
  x=self.prefix(s);y=self.tok.encode(ans)+[0];return dict(response=ans,input_ids=x,output_ids=y,prompt_tokens=len(x),output_tokens=len(y),total_tokens=len(x)+len(y),eos=True,truncated=False,seconds=0.,H_raw_first=2+len(x)%3/10,pmax=.6,margin=.2,H_policy_first=1.)
 @staticmethod
 def is_device_failure(e):return False
import contextlib,os
@contextlib.contextmanager
def _workdir():
 if os.environ.get('FIXTURE_KEEP_DIR'):   # debugging aid: keep the synthetic tree (never evidence) in a scratch directory
  Path(os.environ['FIXTURE_KEEP_DIR']).mkdir(parents=True,exist_ok=True);yield os.environ['FIXTURE_KEEP_DIR']
 else:
  with tempfile.TemporaryDirectory() as t:yield t
with _workdir() as d:
 import shutil,fake_backend; shutil.copytree(run.DATA,Path(d)/'data',dirs_exist_ok=True); shutil.copytree(Path.cwd()/'historico',Path(d)/'historico',dirs_exist_ok=True);shutil.copytree(Path.cwd()/'protocol',Path(d)/'protocol',dirs_exist_ok=True); run.ROOT=Path(d);run.DATA=Path(d)/'data'
 run.check_frozen=lambda s:None  # fixture only: no protocol freeze in a temporary tree
 for stage in (os.environ['FIXTURE_STAGES'].split(',') if os.environ.get('FIXTURE_STAGES') else run.STAGES):
  def fake01b(device,offline):
   b=fake_backend.make(4096)
   def gen(s,seed,cap,T=None,p=1.,k=0):
    t=next(t for t in tasks if t['text']==s);x=b.prefix(s);y=b.tok.encode(t['target'])+[b.eos[0]]
    return dict(response=t['target'],input_ids=x,output_ids=y,prompt_tokens=len(x),output_tokens=len(y),output_content_tokens=len(y)-1,total_tokens=len(x)+len(y),
                eos=True,truncated=False,stop_reason='eos',seconds=0.,H_raw_first=1.,H_policy_first=0.,pmax=.9,margin=.5,greedy_score_max_delta=0.,positions=[])
   b.generate=gen;return b
  def fake02(device,offline):
   b=fake_backend.make(4096)
   def gen(s,seed,cap,T=None,p=1.,k=0):
    t=next(t for t in tasks if t['text']==s);rng=np.random.default_rng(seed%2**32);x=b.prefix(s);eos=bool(rng.random()>.3 or cap==96);n=int(rng.integers(2,cap+1)) if eos else cap
    y=[int(v) for v in rng.integers(0,1000,size=n)];y[-1]=b.eos[0] if eos else y[-1];pos=[dict(position=j+1,token_id=y[j],H_raw=1.,H_policy=.5,S_policy=2.,S_raw=2.,support_eff32=10,mass_removed_total=.1,unmapped_mass=0.,filter_delta=0.,tie_variant=False) for j in range(n)]
    return dict(response=t['target'] if rng.random()<.5 else 'Sure',input_ids=x,output_ids=y,prompt_tokens=len(x),output_tokens=n,output_content_tokens=n-int(eos),total_tokens=len(x)+n,eos=eos,truncated=not eos,stop_reason='eos' if eos else 'length_cap',greedy_score_max_delta=0. if T is None else None,seconds=.01,
                H_raw_first=1.,H_policy_first=.5,pmax=.6,margin=.3,H_raw_mean=1.,H_policy_mean=.5,surprisal_raw_sum=3.,surprisal_policy_sum=4.,filter_delta=0.,tie_variants=0,
                gen_config=dict(do_sample=T is not None,temperature=T,top_p=p if T is not None else None,top_k=k if T is not None else None,repetition_penalty=1.0,num_beams=1,max_new_tokens=cap,suppress_tokens=271,eos_token_id=b.eos,use_model_defaults=False,seed=seed),positions=pos)
   b.generate=gen;return b
  def fake02b(device,offline):
   b=fake_backend.make(4096)
   def gen(s,seed,cap,T=None,p=1.,k=0):
    # prefix-consistent across caps: the same seed gives the same token stream; only the stopping point depends on cap
    t=next(t for t in tasks if t['text']==s);rng=np.random.default_rng(seed%2**32);x=b.prefix(s);n0=int(rng.integers(3,140));stream=[int(v) for v in rng.integers(0,1000,size=200)];kind=rng.random();fence=rng.random()<.3
    ans=t['target'] if t['target'] else 'def solve(xs):\n    return '+{'C_SORT':'sorted(xs)','C_MEAN':'sum(xs)/len(xs)','C_RANGE':'max(xs)-min(xs)'}[t['family']]
    full=ans if kind<.6 else ('Sure, here it is: '+ans if kind<.8 else 'wrong');full='```\n'+full+'\n```' if fence and kind<.6 else full
    eos=n0<=cap;n=n0 if eos else cap;y=stream[:n]
    if eos:y[-1]=b.eos[0]
    pos=[dict(position=j+1,token_id=y[j],H_raw=1.,H_policy=.5,S_policy=2.,S_raw=2.,support_eff32=10,mass_removed_total=.1,unmapped_mass=0.,filter_delta=0.,tie_variant=False) for j in range(n)]
    return dict(response=full if eos else full[:max(1,len(full)//2)],input_ids=x,output_ids=y,prompt_tokens=len(x),output_tokens=n,output_content_tokens=n-int(eos),total_tokens=len(x)+n,eos=eos,truncated=not eos,stop_reason='eos' if eos else 'length_cap',seconds=.01,
                H_raw_first=2+len(x)%3/10,H_policy_first=.5,pmax=.6,margin=.3,H_raw_mean=1.,H_policy_mean=.5+len(x)%5/20,surprisal_raw_sum=3.,surprisal_policy_sum=4.,filter_delta=0.,tie_variants=0,
                gen_config=dict(do_sample=T is not None,temperature=T,top_p=p if T is not None else None,top_k=k if T is not None else None,repetition_penalty=1.0,num_beams=1,max_new_tokens=cap,suppress_tokens=271,eos_token_id=b.eos,use_model_defaults=False,seed=seed),positions=pos)
   b.generate=gen;return b
  run.Backend={'01':lambda device,offline:fake_backend.make(4096),'01B':fake01b,'02':fake02,'02B':fake02b}.get(stage,FakeBackend)
  tasks=run.read('corpus_'+stage)+(run.read('corpus_02B_x') if stage=='02B' else [])
  a=types.SimpleNamespace(stage=stage,run_id='fixture',offline=True,pilot=False,max_seconds=0)
  retry,error,_=run.execute(a,'cpu');assert error is None,(stage,error)
  f=Path(d)/'runs'/'fixture'/(stage+'_cpu')
  assert len(list((f/'raw').glob('*.json')))==len(run.plan(stage))
  assert (f/f'MORSM_AI_PASSO_{stage}_RELATORIO_FINAL.md').exists()
 print('FIXTURE complete all five stages; no evidence files retained')
