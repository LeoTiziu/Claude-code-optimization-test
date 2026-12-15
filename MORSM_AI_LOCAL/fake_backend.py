"""TEST-ONLY deterministic causal fake model wrapped in the REAL engine.Backend probe/prefix code.
Never used by run.py for evidence. Logit row t puts +5 on id (x_t + 1) mod V, so the correct causal
alignment gives each consecutive target token probability e^5/(e^5+V-1)."""
import numpy as np
from engine import Backend

class FakeTok:
    chat_template='FAKE'
    def __init__(self,V):self.V=V
    def _ids(self,s):return [ord(c)%(self.V-2) for c in s]
    def apply_chat_template(self,msgs,tokenize=True,add_generation_prompt=True,return_dict=False):
        s=msgs[0]['content'];return [self._ids(s)] if tokenize else s
    def __call__(self,s,add_special_tokens=False):return {'input_ids':self._ids(s)}
    def encode(self,s,add_special_tokens=False):return self._ids(s)
    def decode(self,ids,**k):return ''.join(map(chr,ids))
    def convert_ids_to_tokens(self,ids):return chr(ids) if isinstance(ids,int) else [chr(i) for i in ids]
    def __len__(self):return self.V-1

class FakeModel:
    def __init__(self,V,torch):self.V=V;self.t=torch
    def __call__(self,input_ids,use_cache=False):
        x=input_ids[0];z=self.t.zeros((1,len(x),self.V));z[0,self.t.arange(len(x)),(x+1)%self.V]=5.
        class O:pass
        o=O();o.logits=z;return o

def make(V=16):
    import torch
    b=object.__new__(Backend);b.torch=torch;b.device='cpu';b.tok=FakeTok(V);b.model=FakeModel(V,torch)
    b.vocab=V;b.unmapped=[V-1];b.eos=[V-3];b.pad=V-3   # ids are ord(c) % (V-2); with V=16 the char '7' maps to EOS 13
    b.profile=dict(kind='FIXTURE ONLY',device='cpu',eos=b.eos,identity=dict(ok=False,note='fake'),probe_tolerances=dict(logsoftmax_bits=Backend.LOGSOFTMAX_TOL_BITS,causal_prob=Backend.CAUSAL_TOL_PROB))
    return b
