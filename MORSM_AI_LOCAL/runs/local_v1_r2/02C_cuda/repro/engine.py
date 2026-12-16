"""Local Qwen backend. A stage runs on one immutable backend profile."""
import gc, hashlib, math, platform, time, sys
from collections.abc import Mapping
import numpy as np
MODEL='Qwen/Qwen2.5-Coder-1.5B-Instruct'
REVISION='2e1fd397ee46e1388853d2af2c993145b0f1098a'
TEMPLATE_SHA='cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f'
class BackendUnavailable(RuntimeError):pass

def normalize_ids(x):
    if isinstance(x,Mapping):x=x['input_ids']
    if hasattr(x,'tolist'):x=x.tolist()
    if isinstance(x,tuple):x=list(x)
    if isinstance(x,list) and len(x)==1 and isinstance(x[0],(list,tuple)):x=list(x[0])
    if not isinstance(x,list) or not x or any(type(v)!=int or v<0 for v in x):raise TypeError('Expected nonempty 1D token IDs')
    return x

def encode(tok,s):
    messages=[{'role':'user','content':s}]
    ids=normalize_ids(tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,return_dict=False))
    rendered=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
    other=normalize_ids(tok(rendered,add_special_tokens=False))
    if ids!=other:raise ValueError('Chat template/tokenization mismatch')
    return ids

def entropy(p):
    p=np.asarray(p,dtype=np.float64); p=p[p>0];return float(-np.sum(p*np.log2(p)))+0.0
def softmax(l):
    l=np.asarray(l,dtype=np.float64);v=np.exp(l-np.max(l));return v/v.sum()
def policy(logits,unmapped,T=None,p=1.,k=0):
    return stages(logits,unmapped,T,p,k)['q']

TIE_RULES=('top-k: A_k = {i: l_i/T >= k-th largest scaled logit} (ties at the threshold are ALL kept, as in transformers TopKLogitsWarper; '
           'k=0 or k >= |V_m| disables). top-p (applied to the post-top-k renormalised v): stable descending order (lower ID first on equal '
           'probability); keep the smallest prefix whose cumulative mass reaches p, INCLUDING the crossing token; p=1 disables. '
           'Order of operations: unmapped mask, temperature, top-k, top-p (transformers 4.57 order).')
def stages(logits,unmapped,T=None,p=1.,k=0):
    """MAT-04 stage-by-stage distributions (float64, bits). Returns raw full-head p, mapped p (T=1), u (mask+T), v (+top-k), q (+top-p)
    and scalar diagnostics. Mass removed always names its denominator: top-k relative to u, top-p relative to v, total relative to u."""
    z=np.asarray(logits,dtype=np.float64);full=softmax(z);m=np.ones(len(z),bool);m[list(unmapped)]=False
    l=z.copy();l[~m]=-np.inf;top=np.sort(full)[-2:]
    out=dict(p_raw=full,H_raw=entropy(full),unmapped_mass=float(full[~m].sum()),H_mapped=entropy(softmax(l)),pmax_raw=float(top[1]),margin_raw=float(top[1]-top[0]))
    if T is None:
        q=np.zeros_like(l);q[np.argmax(l)]=1.;out.update(q=q,u=None,v=None,H_T=None,H_k=None,H_policy=0.,support_math=1,support_eff64=1,support_eff32=1,mass_removed_topk=None,mass_removed_topp=None,mass_removed_total=None,pmax_policy=1.,margin_policy=1.);return out
    if not (T>0 and 0<p<=1 and k>=0):raise ValueError('Invalid sampling settings')
    l/=T;u=softmax(l);keepk=np.isfinite(l)
    if k and k<m.sum():thr=np.partition(l,-k)[-k];l[l<thr]=-np.inf;keepk=np.isfinite(l)
    v=softmax(l);q=v.copy();keep=keepk.copy()
    if p<1:
        order=np.argsort(-v,kind='stable');cum=np.cumsum(v[order]);kp=np.r_[True,cum[:-1]<p];keep=np.zeros(len(v),bool);keep[order[kp]]=True;q[~keep]=0;q/=q.sum()
    t2=np.sort(q)[-2:]
    out.update(q=q,u=u,v=v,H_T=entropy(u),H_k=entropy(v),H_policy=entropy(q),support_math=int(keep.sum()),support_eff64=int((q>0).sum()),support_eff32=int((q.astype(np.float32)>0).sum()),
               mass_removed_topk=float(max(0.,1-u[keepk].sum())),mass_removed_topp=float(max(0.,1-v[keep].sum())),mass_removed_total=float(max(0.,1-u[keep].sum())),pmax_policy=float(t2[1]),margin_policy=float(t2[1]-t2[0]))
    return out
NUCLEUS_EPS=1e-5
def nucleus_equivalent(actual,v,p,eps=NUCLEUS_EPS):
    """Secondary, pre-registered check used ONLY when the strict policy differs from the library scores: is the library support a valid
    top-p nucleus of v under SOME tie order / float32 rounding? (cumulative-mass boundary within eps, kept probabilities >= removed ones)."""
    a=np.asarray(actual,dtype=np.float64);v=np.asarray(v,dtype=np.float64);s=a>0
    if not s.any() or np.any(s&(v<=0)):return False
    ms=v[s].sum();kept_min=v[s].min()
    if ms<p-eps or ms-kept_min>=p+eps:return False
    rest=v[(~s)&(v>0)]
    if len(rest) and rest.max()>kept_min*(1+1e-6)+1e-12:return False
    q=np.where(s,v,0.);q/=q.sum();return bool(np.max(np.abs(q-a))<=2e-4)

GREEDY_SCORE_TOL=1e-3  # |processed score - raw logit| on mapped IDs (protocol 01B-local-1.0.0)
def check_greedy(z,sc,kid,unmapped):
    """Greedy policy audit: HF processed scores must equal raw logits on mapped IDs (no repetition penalty or other
    processor), be -inf on unmapped IDs (suppression), and the emitted token must be the masked argmax (first on ties)."""
    z=np.asarray(z,dtype=np.float64);sc=np.asarray(sc,dtype=np.float64);m=np.ones(len(z),bool);m[list(unmapped)]=False
    if not np.all(np.isneginf(sc[~m])):raise ValueError('Unmapped IDs not suppressed in scores')
    d=float(np.max(np.abs(sc[m]-z[m])))
    if d>GREEDY_SCORE_TOL:raise ValueError(f'Processed scores differ from raw logits ({d}): unexpected logits processor')
    zm=np.where(m,z,-np.inf)
    if int(np.argmax(zm))!=int(kid):raise ValueError(f'Greedy token {kid} is not the masked argmax {int(np.argmax(zm))}')
    return d

class Backend:
    def __init__(self,device,local_only=False):
        import torch,transformers,psutil
        from transformers import AutoTokenizer,AutoModelForCausalLM
        self.torch=torch;self.device=device
        if device=='cuda':
            if not torch.cuda.is_available():raise BackendUnavailable('CUDA unavailable')
            try:
                free,total=torch.cuda.mem_get_info()
                if free<5_000_000_000:raise BackendUnavailable(f'Free VRAM insufficient: {free} bytes')
                torch.ones(1,device='cuda').cpu()
            except RuntimeError as e:raise BackendUnavailable(str(e)) from e
        if psutil.virtual_memory().available<(4_500_000_000 if device=='cuda' else 10_000_000_000):raise BackendUnavailable('Available RAM insufficient')
        self.tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,local_files_only=local_only)
        th=hashlib.sha256(self.tok.chat_template.encode()).hexdigest()
        if th!=TEMPLATE_SHA:raise ValueError('Template SHA mismatch; do not replace model or revision')
        dtype=torch.float16 if device=='cuda' else torch.float32
        try:
            self.model=AutoModelForCausalLM.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,use_safetensors=True,local_files_only=local_only,torch_dtype=dtype).to(device).eval()
        except RuntimeError as e:
            if device=='cuda' and self.is_device_failure(e):raise BackendUnavailable(str(e)) from e
            raise
        self.vocab=int(self.model.config.vocab_size);self.unmapped=sorted(set(range(self.vocab))-set(self.tok.get_vocab().values()))
        e=self.model.generation_config.eos_token_id or self.tok.eos_token_id;self.eos=[e] if isinstance(e,int) else list(e)
        self.pad=self.tok.pad_token_id if self.tok.pad_token_id is not None else self.eos[0]
        if set(self.eos)&set(self.unmapped):raise ValueError('Unmapped EOS')
        self.profile=dict(model=MODEL,revision=REVISION,template_sha=th,device=device,dtype=str(dtype),gpu=torch.cuda.get_device_name(0) if device=='cuda' else None,torch=str(torch.__version__),transformers=transformers.__version__,cuda=torch.version.cuda,python=sys.version,platform=platform.platform(),vocab=self.vocab,unmapped=self.unmapped,eos=self.eos,pad=self.pad,cpu_threads=torch.get_num_threads(),
                          tokenizer_class=type(self.tok).__name__,identity=self.identity(),probe_tolerances=dict(logsoftmax_bits=self.LOGSOFTMAX_TOL_BITS,causal_prob=self.CAUSAL_TOL_PROB),
                          sdpa=str(getattr(self.model.config,'_attn_implementation',None)))
        if not self.profile['identity']['ok']:raise ValueError(f"Tokenizer/model identity differs from frozen revision: {self.profile['identity']}")
    @staticmethod
    def is_device_failure(exc):
        s=str(exc).lower();return any(k in s for k in ['out of memory','cuda error','cuda driver','cuda-capable','cublas','cudnn','no kernel image','not compiled with cuda','device-side assert','hip error'])
    def prefix(self,s):
        a=encode(self.tok,s)
        if max(a)>=self.vocab or set(a)&set(self.unmapped):raise ValueError('Invalid input IDs')
        return a
    def sync(self):
        if self.device=='cuda':self.torch.cuda.synchronize()
    def raw(self,ids):
        t=self.torch
        with t.inference_mode():
            out=self.model(input_ids=t.tensor([ids],device=self.device),use_cache=False)
            z=out.logits[0,-1].float().cpu().numpy().copy()
        return z
    # Pre-specified probe tolerances (protocol v1; changing them requires a new protocol version).
    LOGSOFTMAX_TOL_BITS=1e-3   # numpy float64 vs torch float32 log-softmax on the same logits (max over the full head)
    CAUSAL_TOL_PROB=1e-2       # max |p_joint - p_prefix_only| at the last prompt position (fp16 kernels differ by length)
    def probe(self,s,target,return_logits=False):
        """Teacher forcing of a fixed reference continuation; NOT free-generation quality.
        Row j of the joint pass at position len(ids)-1+j predicts target token j (causal shift t-1).
        All probabilities use the full head (vocab incl. unmapped IDs, whose mass is reported)."""
        ids=self.prefix(s);tar=normalize_ids(self.tok.encode(target,add_special_tokens=False))
        if len(ids)+len(tar)>512:raise ValueError('Teacher forcing length')
        if max(tar)>=self.vocab or set(tar)&set(self.unmapped):raise ValueError('Unmapped reference')
        if set(tar)&set(self.eos):raise ValueError('Reference contains EOS')
        t=self.torch;self.sync();start=time.perf_counter()
        with t.inference_mode():
            full=self.model(input_ids=t.tensor([ids+tar],device=self.device),use_cache=False).logits[0,len(ids)-1:len(ids)+len(tar)].float()
            lsm_torch=t.log_softmax(full,dim=-1).cpu().numpy().astype(np.float64)/math.log(2)
            logits=full.cpu().numpy()
        self.sync();elapsed=time.perf_counter()-start
        # Causality check: the joint pass must reproduce the prefix-only next-token distribution.
        causal_delta=float(np.max(np.abs(softmax(logits[0])-softmax(self.raw(ids)))))
        rows=[];lsm_delta=0.
        for j,k in enumerate(tar):
            z=logits[j].astype(np.float64);m=z.max();lse=m+np.log(np.exp(z-m).sum());lp=(z-lse)/np.log(2);p=np.exp2(lp)
            lsm_delta=max(lsm_delta,float(np.max(np.abs(lp-lsm_torch[j]))))
            top=np.argsort(-p,kind='stable')[:5]
            rows.append(dict(position=j+1,target_id=int(k),token_piece=self.tok.convert_ids_to_tokens(int(k)),p_target=float(p[k]),surprisal=float(-lp[k]),H_pred=entropy(p),rank=int(1+np.sum(z>z[k])),top_ids=top.tolist(),top_pieces=self.tok.convert_ids_to_tokens(top.tolist()),top_probs=p[top].tolist(),remaining_mass=float(max(0.,1-p[top].sum())),unmapped_mass=float(p[self.unmapped].sum())))
        if lsm_delta>self.LOGSOFTMAX_TOL_BITS:raise ValueError(f'Independent log-softmax disagreement {lsm_delta} bits')
        if causal_delta>self.CAUSAL_TOL_PROB:raise ValueError(f'Causal prefix disagreement {causal_delta}')
        S=[r['surprisal'] for r in rows];s_seq=float(np.sum(S));ce=s_seq/len(tar);pn=softmax(logits[-1]);nbytes=len(target.encode('utf-8'))
        rendered=self.tok.apply_chat_template([{'role':'user','content':s}],tokenize=False,add_generation_prompt=True)
        joint=normalize_ids(self.tok(rendered+target,add_special_tokens=False))
        out=dict(prompt_tokens=len(ids),target_tokens=len(tar),target_bytes=nbytes,target_ids=tar,input_ids=ids,CE=ce,PPL=2**ce,S_seq=s_seq,bits_per_target_byte=s_seq/nbytes,
                 H_pred_mean=float(np.mean([r['H_pred'] for r in rows])),p_EOS_after_reference=float(pn[self.eos].sum()),
                 concat_matches_joint=(ids+tar==joint),joint_ids_if_different=None if ids+tar==joint else joint,
                 logsoftmax_max_delta_bits=lsm_delta,causal_prefix_max_delta_prob=causal_delta,seconds=elapsed,positions=rows)
        if return_logits:out['_logits']=logits
        return out
    def identity(self):
        """Structural identity of the frozen tokenizer/model pair (historical Colab benchmark values)."""
        return dict(vocab_head=self.vocab,unmapped_count=len(self.unmapped),eos=self.eos,tokenizer_len=len(self.tok),
                    expected=dict(vocab_head=151936,unmapped_count=271,eos=[151645,151643]),
                    ok=self.vocab==151936 and len(self.unmapped)==271 and sorted(self.eos)==[151643,151645])
    def generate(self,s,seed,cap,T=None,p=1.,k=0):
        """HF sampling; store and independently audit true policy scores, not resampled output."""
        from transformers import GenerationConfig
        t=self.torch;ids=self.prefix(s)
        if len(ids)+cap>4096:raise ValueError('Context cap')
        x=t.tensor([ids],device=self.device);t.manual_seed(seed)
        if self.device=='cuda':t.cuda.manual_seed_all(seed)
        cfg=GenerationConfig(max_new_tokens=cap,do_sample=T is not None,num_beams=1,temperature=T,top_p=p if T is not None else None,top_k=k if T is not None else None,eos_token_id=self.eos,pad_token_id=self.pad,suppress_tokens=self.unmapped,use_cache=True,return_dict_in_generate=True,output_logits=True,output_scores=True)
        self.sync();start=time.perf_counter()
        try:
            # use_model_defaults=False: never let the checkpoint's generation_config.json (repetition_penalty 1.1, T 0.7,
            # top_p 0.8, top_k 20) silently replace explicit values; check_greedy/policy checks below would also catch it.
            with t.inference_mode():o=self.model.generate(input_ids=x,attention_mask=t.ones_like(x),generation_config=cfg,use_model_defaults=False)
            self.sync()
        except RuntimeError as e:
            if self.device=='cuda' and self.is_device_failure(e):raise BackendUnavailable(str(e)) from e
            raise
        elapsed=time.perf_counter()-start;y=o.sequences[0,len(ids):].tolist()
        if not y or len(y)>cap or set(y)&set(self.unmapped) or len(o.logits)!=len(y) or len(o.scores)!=len(y):raise ValueError('Invalid output evidence')
        rows=[];gds=[]
        for j,kid in enumerate(y):
            z=o.logits[j][0].float().cpu().numpy();pr=softmax(z);sc=o.scores[j][0].float().cpu().numpy()
            if T is None:gds.append(check_greedy(z,sc,kid,self.unmapped));actual=policy(z,self.unmapped)
            else:actual=softmax(sc)
            st=stages(z,self.unmapped,T,p,k);independent=st['q'];delta=float(np.max(np.abs(actual-independent)));tie=False
            if T is not None and delta>2e-4 and p<1 and nucleus_equivalent(actual,st['v'],p):tie=True  # pre-registered secondary criterion (D21)
            if actual[kid]<=0 or (delta>2e-4 and not tie):raise ValueError(f'Policy disagreement at token {j}: {delta}')
            top5=np.argsort(-pr,kind='stable')[:5]
            rows.append(dict(position=j+1,token_id=kid,H_raw=st['H_raw'],H_mapped=st['H_mapped'],H_T=st['H_T'],H_k=st['H_k'],H_policy=entropy(actual),S_raw=float(-math.log2(pr[kid]))+0.0,S_policy=float(-math.log2(actual[kid]))+0.0,pmax=st['pmax_raw'],margin=st['margin_raw'],pmax_policy=st['pmax_policy'],
                             unmapped_mass=st['unmapped_mass'],support_math=st['support_math'],support_eff64=st['support_eff64'],support_eff32=int((actual.astype(np.float32)>0).sum()),mass_removed_topk=st['mass_removed_topk'],mass_removed_topp=st['mass_removed_topp'],mass_removed_total=st['mass_removed_total'],
                             rank_raw=int(1+np.sum(z>z[kid])),top5_ids=top5.tolist(),top5_p_raw=pr[top5].tolist(),filter_delta=delta,tie_variant=tie))
        eos=y[-1] in self.eos
        if not eos and len(y)!=cap:raise ValueError('Unexpected stop before cap')
        first=rows[0];return dict(response=self.tok.decode(y[:-1] if eos else y,skip_special_tokens=False,clean_up_tokenization_spaces=False),input_ids=ids,output_ids=y,prompt_tokens=len(ids),output_tokens=len(y),output_content_tokens=len(y)-int(eos),total_tokens=len(ids)+len(y),eos=eos,truncated=not eos,stop_reason='eos' if eos else 'length_cap',greedy_score_max_delta=max(gds) if gds else None,seconds=elapsed,H_raw_first=first['H_raw'],H_policy_first=first['H_policy'],pmax=first['pmax'],margin=first['margin'],H_raw_mean=float(np.mean([r['H_raw'] for r in rows])),H_policy_mean=float(np.mean([r['H_policy'] for r in rows])),surprisal_raw_sum=sum(r['S_raw'] for r in rows),surprisal_policy_sum=sum(r['S_policy'] for r in rows),filter_delta=max(r['filter_delta'] for r in rows),tie_variants=sum(r['tie_variant'] for r in rows),gen_config=dict(do_sample=T is not None,temperature=T,top_p=p if T is not None else None,top_k=k if T is not None else None,repetition_penalty=cfg.repetition_penalty,num_beams=cfg.num_beams,max_new_tokens=cap,suppress_tokens=len(self.unmapped),eos_token_id=self.eos,use_model_defaults=False,seed=seed),positions=rows)
