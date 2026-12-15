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
with tempfile.TemporaryDirectory() as d:
 import shutil,fake_backend; shutil.copytree(run.DATA,Path(d)/'data'); shutil.copytree(Path.cwd()/'historico',Path(d)/'historico'); run.ROOT=Path(d);run.DATA=Path(d)/'data'
 run.check_frozen=lambda s:None  # fixture only: no protocol freeze in a temporary tree
 for stage in run.STAGES:
  run.Backend=(lambda device,offline:fake_backend.make(4096)) if stage=='01' else FakeBackend
  tasks=run.read('corpus_'+stage)
  a=types.SimpleNamespace(stage=stage,run_id='fixture',offline=True,pilot=False,max_seconds=0)
  retry,error=run.execute(a,'cpu');assert error is None,(stage,error)
  f=Path(d)/'runs'/'fixture'/(stage+'_cpu')
  assert len(list((f/'raw').glob('*.json')))==len(run.plan(stage))
  assert (f/f'MORSM_AI_PASSO_{stage}_RELATORIO_FINAL.md').exists()
 print('FIXTURE complete all five stages; no evidence files retained')
