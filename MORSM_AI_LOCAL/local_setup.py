"""Environment inventory, verified model download, isolated smoke test and protocol freeze.
Usage (venv python):
  python local_setup.py inventory
  python local_setup.py download
  python local_setup.py smoke --device cuda|cpu
  python local_setup.py freeze 01
Smoke outputs go to smoke/ and are NEVER scientific evidence."""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent;PROT=ROOT/'protocol'
PROTOCOL_VERSION={'01':'01-local-1.0.0','01B':'01B-local-1.1.0','02':'02-local-1.0.1','02B':'02B-local-1.0.0'}
# Historical Colab file sizes and SHA-256 (historico/01.md, section 2). safetensors hash from the Hub LFS metadata.
HIST_FILES={'config.json':(660,'88f9a17863c05fb313515d2ff74b1098e0c35579f99068e32beda00618508ae0'),
            'generation_config.json':(242,'1a628a5775bc69cde01c6749a531150ca4d3189652c618a174f7077923acf3b1'),
            'merges.txt':(1671839,'599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3'),
            'model.safetensors':(3087467144,None),
            'tokenizer.json':(7031645,'c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539'),
            'tokenizer_config.json':(7305,'959e7f1d9a1b7641a6d6ce05ca97b75c7894fcb66cbe5a040406458fb1128ee4'),
            'vocab.json':(2776833,'ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910')}
def utc():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def sha_file(p,chunk=1<<24):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(chunk),b''):h.update(b)
    return h.hexdigest()
def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def sh(cmd):
    try:return subprocess.run(cmd,capture_output=True,text=True,timeout=60).stdout.strip()
    except Exception as e:return f'ND ({type(e).__name__})'

def model_files(remote=None):
    from huggingface_hub import try_to_load_from_cache
    from engine import MODEL,REVISION
    rows=[]
    for n,(size,h) in HIST_FILES.items():
        p=try_to_load_from_cache(MODEL,n,revision=REVISION);ok=isinstance(p,str) and os.path.exists(p)
        loc=sha_file(p) if ok else None;ref=h or (remote or {}).get(n,{}).get('sha256')
        rows.append(dict(arquivo=n,bytes_historico=size,bytes_local=os.path.getsize(p) if ok else None,sha256_referencia=ref,
                         origem_referencia='Colab histórico' if h else 'Hub LFS (revisão fixa)' if ref else 'ND',sha256_local=loc,
                         confere=bool(ok and os.path.getsize(p)==size and (ref is None or loc==ref))))
    return rows

def inventory(_=None):
    import psutil
    vm=psutil.virtual_memory();du=shutil.disk_usage(ROOT);hw=dict(utc=utc(),os=platform.platform(),machine=platform.machine(),
        cpu=sh(['powershell','-NoProfile','-Command','(Get-CimInstance Win32_Processor).Name']) if os.name=='nt' else platform.processor(),
        cpu_physical=psutil.cpu_count(logical=False),cpu_logical=psutil.cpu_count(),ram_total_bytes=vm.total,ram_available_bytes=vm.available,
        disk_free_bytes=du.free,python=sys.version,executable=sys.executable,
        nvidia_smi=sh(['nvidia-smi','--query-gpu=name,memory.total,memory.used,driver_version,compute_cap','--format=csv,noheader']))
    try:
        import torch;hw.update(torch=torch.__version__,torch_cuda=torch.version.cuda,cuda_available=torch.cuda.is_available(),cpu_threads_torch=torch.get_num_threads())
        if torch.cuda.is_available():
            f,t=torch.cuda.mem_get_info();hw.update(gpu=torch.cuda.get_device_name(0),capability=list(torch.cuda.get_device_capability(0)),vram_free_bytes=f,vram_total_bytes=t,
                                                   cudnn=torch.backends.cudnn.version(),arch_list=torch.cuda.get_arch_list())
    except Exception as e:hw['torch_error']=repr(e)
    git=dict(head=sh(['git','-C',str(ROOT),'rev-parse','HEAD']),dirty_entries=len(sh(['git','-C',str(ROOT),'status','--porcelain']).splitlines()))
    freeze_txt=sh([sys.executable,'-m','pip','freeze']);(PROT/'pip_freeze.txt').parent.mkdir(exist_ok=True);(PROT/'pip_freeze.txt').write_text(freeze_txt+'\n',encoding='utf-8')
    env=dict(hardware=hw,git=git,pip_freeze_sha256=hashlib.sha256(freeze_txt.encode()).hexdigest(),hf_home=os.environ.get('HF_HOME'),model_files=model_files(load_remote()))
    dump(PROT/'ENVIRONMENT.json',env);print(json.dumps(hw,indent=1));print('model files ok:',[r['confere'] for r in env['model_files']])

def load_remote():
    p=PROT/'remote_model_info.json';return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None

def download(_=None):
    from huggingface_hub import HfApi,snapshot_download
    from engine import MODEL,REVISION
    info=HfApi().model_info(MODEL,revision=REVISION,files_metadata=True)
    if info.sha!=REVISION:raise SystemExit(f'Revision mismatch on Hub: {info.sha}')
    remote={s.rfilename:dict(size=s.size,sha256=(s.lfs.sha256 if s.lfs else None)) for s in info.siblings if s.rfilename in HIST_FILES}
    dump(PROT/'remote_model_info.json',remote)
    for n,(size,_) in HIST_FILES.items():
        if remote.get(n,{}).get('size')!=size:raise SystemExit(f'Remote size differs from historical for {n}: {remote.get(n)} vs {size}')
    need=sum(v['size'] for v in remote.values());free=shutil.disk_usage(Path.home()).free
    print(f'remote bytes {need}; free {free}')
    if free<need+15e9:raise SystemExit('Less than 15 GB free beyond the download; aborting')
    if os.name=='nt':
        # Windows without symlink privilege (WinError 1314): use the library's own no-symlink cache layout (files copied
        # into snapshots/<revision>/). Same revision and bytes; verified by size and SHA-256 below.
        import huggingface_hub.file_download as fdl;fdl.are_symlinks_supported=lambda *a,**k:False
    snapshot_download(MODEL,revision=REVISION,allow_patterns=list(HIST_FILES),max_workers=1)
    rows=model_files(remote);print(json.dumps(rows,indent=1))
    if not all(r['confere'] for r in rows):raise SystemExit('Downloaded files do not match references; do not replace model — diagnose')

def smoke(a):
    """One teacher-forcing probe and one 8-token greedy generation on a NON-corpus prompt, isolated directory."""
    import numpy as np
    from engine import Backend
    out=ROOT/'smoke'/f"{a.device}_{time.strftime('%Y%m%dT%H%M%SZ',time.gmtime())}";out.mkdir(parents=True)
    rec=dict(kind='SMOKE — NOT SCIENTIFIC EVIDENCE',utc=utc(),device=a.device)
    try:
        t=time.perf_counter();b=Backend(a.device,local_only=True);rec['load_seconds']=time.perf_counter()-t;rec['profile']={k:v for k,v in b.profile.items() if k!='unmapped'}
        pr=b.probe('Reply with the single word OK.','OK');rec['probe']={k:v for k,v in pr.items() if k!='positions'}|dict(positions=pr['positions'])
        g=b.generate('Reply with the single word OK.',seed=1,cap=8);rec['generate']={k:v for k,v in g.items() if k!='positions'}
        g2=b.generate('Reply with the single word OK.',seed=1,cap=8,T=.9,p=.8,k=0);rec['generate_sampled']={k:v for k,v in g2.items() if k!='positions'};rec['generate_sampled_positions']=g2['positions'][:3]  # exercises the stage fields + HF policy audit
        if a.device=='cuda':import torch;rec['vram_peak_bytes']=torch.cuda.max_memory_allocated()
        rec['status']='ok'
    except Exception:
        import traceback;rec['status']='failed';rec['traceback']=traceback.format_exc()
    dump(out/'smoke.json',rec);print(out/'smoke.json');print(json.dumps({k:rec.get(k) for k in ('status','load_seconds','vram_peak_bytes')}|({'CE':rec['probe']['CE'],'causal':rec['probe']['causal_prefix_max_delta_prob'],'lsm':rec['probe']['logsoftmax_max_delta_bits'],'gen':rec['generate']['response'],'sampled':rec['generate_sampled']['response'],'sampled_delta':rec['generate_sampled']['filter_delta'],'ties':rec['generate_sampled']['tie_variants']} if rec['status']=='ok' else {'tb':rec.get('traceback','')[-800:]}),ensure_ascii=False))
    return 0 if rec['status']=='ok' else 1

def freeze(a):
    import run
    log=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','tests_local.py'],cwd=ROOT,capture_output=True,text=True)
    (PROT/f'pytest_{a.stage}.log').write_text(log.stdout+log.stderr,encoding='utf-8')
    summary=(log.stdout.strip().splitlines() or ['ND'])[-1]
    smokes=sorted(str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/'smoke').glob('*/smoke.json')) if (ROOT/'smoke').exists() else []
    env=PROT/'ENVIRONMENT.json'
    fz=dict(protocol_version=PROTOCOL_VERSION[a.stage],stage=a.stage,frozen_utc=utc(),source_hashes=run.source_signature(),
            docs={n:sha_file(ROOT/n) for n in ['CLAUDE.md','README.md','PROTOCOL.md','DECISIONS.md','LIMITATIONS.md','CHANGELOG.md','prompts/PASSO_01_E_01B.md','data/source_manifest.json','MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md','decisions/01.md','decisions/01B.md','PROTOCOL_01B.md','PROTOCOL_02.md','prompts/PASSO_02_02B_02C.md','MORSM_AI_PARECER_01_AUTORIZACAO_01B.md','MORSM_AI_PARECER_01B_AUTORIZACAO_02.md','data/corpus_02.json','data/plan_02.json','decisions/02.md','PROTOCOL_02B.md','MORSM_AI_PARECER_02_AUTORIZACAO_02B.md','data/corpus_02B.json','data/plan_02B.json','data/corpus_02B_x.json','data/plan_02B_x.json','data/code_tests_02B.json'] if (ROOT/n).exists()},
            historical_reports={p.name:sha_file(p) for p in sorted((ROOT/'historico').glob('*.md'))},
            environment_sha256=sha_file(env) if env.exists() else None,pytest=dict(exit_code=log.returncode,summary=summary,log=f'protocol/pytest_{a.stage}.log'),
            smoke_files=smokes,plan_size=len(run.plan(a.stage)))
    if log.returncode!=0:print(log.stdout[-3000:]);raise SystemExit('Tests failed: protocol NOT frozen')
    dump(PROT/f'FROZEN_{a.stage}.json',fz);print('Frozen',PROT/f'FROZEN_{a.stage}.json',summary)

if __name__=='__main__':
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True)
    s.add_parser('inventory');s.add_parser('download');q=s.add_parser('smoke');q.add_argument('--device',choices=['cuda','cpu'],required=True)
    q=s.add_parser('freeze');q.add_argument('stage',choices=['01','01B','02','02B'])
    a=p.parse_args();sys.exit({'inventory':inventory,'download':download,'smoke':smoke,'freeze':freeze}[a.cmd](a) or 0)
