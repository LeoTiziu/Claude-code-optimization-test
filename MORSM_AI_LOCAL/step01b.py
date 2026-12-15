"""Passo 01-B: synthetic estimator study (MAT-03), permutation tests, greedy free generation of 84 texts with
independent evaluation, teacher forcing of the 84 references, original-corpus paired comparisons, reconciliation with
the local Passo 01, 2^3 factorial contrasts (MAT-05), figures, full report, REPORT_FOR_REVIEW and deterministic ZIP.
Part A (synthetic) and Part B (real Qwen inference) are kept in separate sections."""
import json, math, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from analysis_core import empirical, synthetic, summarise_synthetic, factorial, markov_truth, RANGE_TOL
from step01 import (tokenization, md, fmt, summ, boot_ci, paired, family_level, attempts_table, sha, jread, section_file,
                    C1, C2, C3)

ANALYSIS_VERSION='01B-analysis-1.1.0'  # 1.1.0: recommendations of MORSM_AI_PARECER_01_AUTORIZACAO_01B.md
REFERENCE_01='runs/local_v1/01_{device}'  # frozen source for the 24-probe reconciliation (Passo 01 is not repeated)
NUM_WORDS={'PT':{'dois':'2','quatro':'4','cinco':'5','seis':'6','dezessete':'17','dezoito':'18'},
           'EN':{'two':'2','four':'4','five':'5','six':'6','seventeen':'17','eighteen':'18'}}
# Engineer's per-family content review (declared before the campaign; human review still pending).
REVIEW={'F01':('ambiguous_reference','Condicional sem SKU concreto nem estado de duplicação; sem semântica atribuída; fora do denominador.'),
        'F01C':('explicit_instance','Instância explícita (SKU ABC existente, entrada " abc "); condição nova, não substitui F01.'),
        'F02':('preliminary_equivalence','Emitir CONFLITO não prova que o saldo ficou inalterado; avalia só o contrato de saída.'),
        'F10':('mixed_premise','Concise: condicional sem premissa ("se os testes falharam"); detailed: afirma a falha. Sensibilidade sem F10 concise.'),
        'F11':('acknowledgment_only','Confirmação textual sem requisito anterior explícito; não mede retenção; fora do denominador.')}
SENSITIVITY_EXCLUDE={'F10_PT_concise','F10_EN_concise'}  # conditional_without_premise: secondary analysis only
SIM_SEED=20261216;SIM_REPS=100;PERM_SEED=20261216;PERM_B=1000;PERM_M=48
LEVELS={'language':('EN','PT'),'style':('concise','detailed'),'representation':('digits','words')}  # (-1, +1)

# ---------------------------------------------------------------- precompute (no model inference)
def permutations(tok_rows,original_ids,seed=PERM_SEED,B=PERM_B):
    """MAT-03.4: one-sided (lower) permutation test of plug-in Hcond, histogram preserved; p=(1+#{W_b<=W_obs})/(B+1);
    Bonferroni and Holm (both pre-specified) over the m=48 original texts. Single RNG stream in corpus order."""
    rng=np.random.default_rng(seed);rows=[]
    for t in tok_rows:
        if t['id'] not in original_ids:continue
        ids=t['raw_ids'];h=t['Hcond'];v=np.array([empirical(rng.permutation(ids).tolist())['Hcond'] for _ in range(B)])
        p=(1+int(np.sum(v<=h+1e-12)))/(B+1)
        rows.append(dict(id=t['id'],family=t['family'],language=t['language'],style=t['style'],N=t['N'],K=t['K'],H0=t['H0'],
                         Hcond_original=h,Hcond_perm_mean=float(v.mean()),Hcond_perm_sd=float(v.std(ddof=1)),delta=float(v.mean()-h),
                         p_lower=p,p_bonferroni=min(1.,p*len(original_ids))))
    d=pd.DataFrame(rows);m=len(d);o=np.argsort(d.p_lower.to_numpy(),kind='stable');adj=np.empty(m);run=0.
    for r,i in enumerate(o):run=max(run,min(1.,(m-r)*d.p_lower.iloc[i]));adj[i]=run
    d['p_holm']=adj;return d

def precompute(b,folder,tasks):
    from run import freeze  # local import avoids a cycle at module load
    tok=tokenization(b,list(tasks.values()));freeze(folder/'tokenization.json',tok);pd.DataFrame(tok).to_csv(folder/'tokenization.csv',index=False)
    if not (folder/'simulation_raw.csv').exists():
        sim=synthetic(SIM_SEED,SIM_REPS);sim.to_csv(folder/'simulation_raw.csv',index=False);summarise_synthetic(sim).to_csv(folder/'simulation_summary.csv',index=False)
    if not (folder/'permutations.csv').exists():
        orig={t['id'] for t in tasks.values() if t['source']=='original'}
        permutations(tok,orig).to_csv(folder/'permutations.csv',index=False)

def extra(t,v,b):
    """Literal-match diagnostics (never used for success) and reference-probe summaries kept at top level."""
    r=v['response'];tar=b.tok.encode(t['target'],add_special_tokens=False);p=v['reference_probe']
    return dict(exact_literal=r==t['target'],exact_trimmed=r.strip()==t['target'],
                first_matches_reference=bool(v['output_ids'] and tar and v['output_ids'][0]==tar[0]),
                extra_text_or_format_violation=bool(v['eos'] and not v['format_ok']),
                CE=p['CE'],PPL=p['PPL'],S_seq=p['S_seq'],H_pred_mean=p['H_pred_mean'],p_reference=2**(-p['S_seq']),
                p_EOS_after_reference=p['p_EOS_after_reference'],first_surprisal=p['positions'][0]['surprisal'],
                first_p=p['positions'][0]['p_target'],target_tokens=p['target_tokens'],probe_prompt_tokens=p['prompt_tokens'],
                probe_concat_matches_joint=p['concat_matches_joint'],probe_logsoftmax_delta=p['logsoftmax_max_delta_bits'],
                probe_causal_delta=p['causal_prefix_max_delta_prob'],**first_position(p['positions']))

def first_position(pos):
    """Parecer 01 §3.6: separate the first target position from the rest. CE_rest is ND (None) for one-token targets;
    first_share is ND when S_seq = 0. p_max and margin use the stored full-head top-5 at position 1."""
    s=[q['surprisal'] for q in pos];S=float(np.sum(s));tp=pos[0]['top_probs']
    return dict(H_first=pos[0]['H_pred'],pmax_first=tp[0],margin_first=tp[0]-tp[1],S_first=s[0],
                S_rest=float(np.sum(s[1:])) if len(s)>1 else None,CE_rest=float(np.mean(s[1:])) if len(s)>1 else None,
                first_share=s[0]/S if S>0 else None)

# ---------------------------------------------------------------- analyses
def outcome_table(d,keys):
    rows=[]
    for k,g in d.groupby(keys,sort=True,dropna=False):
        k=k if isinstance(k,tuple) else (k,);e=g[g.eligible]
        known=e.semantic_ok.notna();rows.append(dict(zip(keys,k))|dict(
            planned=len(g),completed=len(g),eligible=len(e),EOS=int(g.eos.sum()),truncated=int(g.truncated.sum()),
            semantic_known=int(known.sum()),semantic_correct=int((e.semantic_ok==True).sum()),semantic_ND=int((~known).sum()),
            format_ok=int(e.format_ok.sum()),strict_success=int(e.success.sum()),normalized_success=int(e.normalized_success.sum()),
            strict_rate_lower_bound=e.success.mean() if len(e) else None,   # ND counted as non-success (explicit)
            strict_rate_known=(e.success.sum()/known.sum()) if known.sum() else None,
            # MAT-06.2 semantic: n = c + e + d; p_demonstrated = c/n; logical bound [c/n, (c+d)/n] (not a CI); p_cond = c/(c+e)
            sem_p_demonstrated=(e.semantic_ok==True).sum()/len(e) if len(e) else None,
            sem_p_upper=((e.semantic_ok==True).sum()+(~known).sum())/len(e) if len(e) else None,
            sem_p_cond=(e.semantic_ok==True).sum()/known.sum() if known.sum() else None,
            mean_prompt=g.prompt_tokens.mean(),mean_output=g.output_tokens.mean(),mean_total=g.total_tokens.mean(),mean_CE=g.CE.mean()))
    return pd.DataFrame(rows)

def audit_corpus(corpus):
    """Parecer 01 §3.3: structural audit of the frozen 01-B corpus (no text is changed)."""
    import re
    rows=[];chk={}
    src=pd.Series([t['source'] for t in corpus]).value_counts().to_dict();chk['counts_48_4_32']=src=={'original':48,'factorial':32,'corrected':4}
    fac=[t for t in corpus if t['source']=='factorial'];fams=sorted({t['family'] for t in fac});chk['factorial_families']=fams==['F02','F03','F07','F08']
    cells={(t['family'],t['language'],t['style'],t['representation']) for t in fac};chk['factorial_balanced_32_cells']=len(cells)==32==len(fac)
    chk['target_constant_within_family']=all(len({t['target'] for t in corpus if t['family']==f})==1 for f in {t['family'] for t in corpus})
    by={(t['family'],t['language'],t['style'],t['representation']):t for t in fac}
    for (f,l,s,r),t in sorted(by.items()):
        if r!='words':continue
        w=t['text']
        for word,dig in NUM_WORDS[l].items():w=re.sub(rf'\b{word}\b',dig,w)
        dg=by[(f,l,s,'digits')]['text'];rows.append(dict(family=f,language=l,style=s,words_id=t['id'],digits_id=by[(f,l,s,'digits')]['id'],
                                                       equal_after_numeral_substitution=w==dg,same_target=t['target']==by[(f,l,s,'digits')]['target']))
    eq=pd.DataFrame(rows);chk['digits_words_equivalent_16_pairs']=len(eq)==16 and bool(eq.equal_after_numeral_substitution.all() and eq.same_target.all())
    rev=pd.DataFrame([dict(family=f,classificacao=REVIEW.get(f,('preliminary_equivalence',''))[0],
                           nota=REVIEW.get(f,('','Revisão humana independente pendente.'))[1] or 'Revisão humana independente pendente.',
                           textos=sum(t['family']==f for t in corpus),scope=sorted({t['scope'] for t in corpus if t['family']==f})) for f in sorted({t['family'] for t in corpus})])
    return chk,eq,rev

def sign_test(x):
    """Exact two-sided sign test on paired differences (zeros dropped); exploratory, not confirmatory."""
    from scipy.stats import binomtest
    x=pd.Series(x,dtype=float).dropna();x=x[x!=0]
    return float(binomtest(int((x>0).sum()),len(x),.5).pvalue) if len(x) else None

NO_PCT={'CE','CE_rest','first_surprisal','S_first','H_first','format_ok','success'}  # denominators near zero or binary: no %
def family_contrasts(pairs):
    """family_level + explicit direction, paired sign test; % suppressed where the denominator can be ~0 (parecer §2)."""
    f=family_level(pairs);sp=[]
    for r in f.itertuples():
        g=pairs[(pairs.contrast==r.contrast)&(pairs.metric==r.metric)].groupby('family')['diff'].mean();sp.append(sign_test(g.values))
    f['sign_test_p_two_sided']=sp;f['direction']=f.contrast.str.replace('-',' − ',regex=False)
    for c in ('pct_mean','R_mean_of_ratios','R_ratio_of_totals'):f.loc[f.metric.isin(NO_PCT),c]=None
    return f

def ledger(planned,folder,d):
    """MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid (mutually exclusive per planned run)."""
    att=attempts_table(folder) if (folder/'attempts').exists() else pd.DataFrame();valid=set(d.run_id) if len(d) else set();rows=[]
    for r in planned:
        a=att[att.run_id==r['run_id']] if len(att) else att
        st='valid' if r['run_id'] in valid else 'failed' if len(a) and (a.status=='failed').any() else 'invalid' if len(a) else 'pending'
        rows.append(dict(run_id=r['run_id'],state=st,attempts=len(a)))
    x=pd.DataFrame(rows);c=x.state.value_counts().to_dict()
    return x,dict(N_plan=len(planned),N_valid=c.get('valid',0),N_failed=c.get('failed',0),N_pending=c.get('pending',0),N_invalid=c.get('invalid',0))

def revisit_01(root,device):
    """Parecer 01 §2: versioned re-analysis of the PRESERVED Passo 01 evidence (read-only; no new inference)."""
    src=root/REFERENCE_01.format(device=device)
    if not (src/'tokenization.json').exists():return {}
    tok=pd.DataFrame(jread(src/'tokenization.json'));pr=pd.DataFrame([jread(p) for p in sorted((src/'raw').glob('*.json'))]);out={}
    tot=tok.groupby(['language','style'])[['N','chat_tokens']].sum().reset_index();out['totals']=tot
    def red(a,b,col):return 100*(1-a[col].sum()/b[col].sum())
    T=lambda **k:tok[np.logical_and.reduce([tok[c]==v for c,v in k.items()])]
    out['ratio_of_totals']=pd.DataFrame([dict(comparacao=n,raw_R=red(a,b,'N'),rendered_R=red(a,b,'chat_tokens')) for n,a,b in [
        ('EN vs PT (referência PT)',T(language='EN'),T(language='PT')),('concise vs detailed (referência detailed)',T(style='concise'),T(style='detailed')),
        ('EN concise vs PT detailed',T(language='EN',style='concise'),T(language='PT',style='detailed'))]])
    ov=tok.template_overhead.sum();out['overhead']=dict(overhead_total=int(ov),chat_total=int(tok.chat_tokens.sum()),share=ov/tok.chat_tokens.sum())
    S=[q['surprisal'] for p in pr.positions for q in p];F=[p[0]['surprisal'] for p in pr.positions];M=[p[0]['surprisal'] for p in pr.positions if len(p)>1]
    SM=[q['surprisal'] for p in pr.positions if len(p)>1 for q in p]
    out['first_share']=dict(all_targets=float(np.sum(F)/np.sum(S)),multitoken_targets=float(np.sum(M)/np.sum(SM)),positions=len(S))
    rows=[]
    for metric,df,col in [('N',tok,'N'),('CE',pr,'CE')]:
        for factor,a,b,within in [('style','concise','detailed','language'),('language','PT','EN','style')]:
            p=paired(df,factor,a,b,['family',within],[col],'id' if 'id' in df else 'run_id');g=p.groupby('family')['diff'].mean()
            rows.append(dict(metric=metric,direction=f'{a} − {b}',families=len(g),mean_paired_diff=g.mean(),median=g.median(),n_neg=int((g<0).sum()),n_pos=int((g>0).sum()),
                             sign_test_p_two_sided=sign_test(g.values),pairs=len(p)))
    out['sign_tests']=pd.DataFrame(rows);return out

def factorial_effects(d):
    f=d[d.source=='factorial'].copy()
    for k,(lo,hi) in LEVELS.items():
        if sorted(f[k].unique())!=sorted([lo,hi]):raise AssertionError(f'Factor {k} levels {f[k].unique()}')
    if sorted(LEVELS['language'])!=list(LEVELS['language']) or sorted(LEVELS['style'])!=list(LEVELS['style']) or sorted(LEVELS['representation'])!=list(LEVELS['representation']):
        raise AssertionError('analysis_core.factorial codes the first sorted level as -1; LEVELS must match')
    for c in ('format_ok','success','normalized_success'):f[c]=f[c].astype(float)
    metrics=['prompt_tokens','output_tokens','total_tokens','CE','first_surprisal','H_pred_mean','format_ok','success','normalized_success']
    eff=factorial(f,['language','style','representation'],['family'],metrics)
    cnt=f.groupby('family').size()
    if not (cnt==8).all():raise AssertionError(f'Unbalanced factorial: {cnt.to_dict()}')
    s=eff.groupby(['metric','term']).effect.agg(families='size',mean_effect='mean',sd_between_families=lambda v:v.std(ddof=1),
                                                 min_effect='min',max_effect='max').reset_index()
    return eff,s

def reconcile(root,run_id,device,d):
    src=root/REFERENCE_01.format(device=device)/'raw'  # frozen reference, independent of this campaign's run_id
    if not src.exists():return pd.DataFrame(),f'{src} ausente'
    rows=[]
    for p in sorted(src.glob('*.json')):
        o=jread(p);m=d[d.run_id==o['run_id']]
        if len(m)!=1:continue
        r=m.iloc[0];rows.append(dict(id=o['run_id'],CE_01=o['CE'],CE_01B=r.CE,delta_CE=r.CE-o['CE'],prompt_tokens_01=o['prompt_tokens'],
                                     prompt_tokens_01B=r.probe_prompt_tokens,target_tokens_01=o['target_tokens'],target_tokens_01B=r.target_tokens))
    return pd.DataFrame(rows),str(src.relative_to(root)).replace('\\','/')

# ---------------------------------------------------------------- figures
def figures(folder,ss,perm,d,eff):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.collections import PathCollection
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6',
                         'grid.linewidth':.6,'svg.hashsalt':'morsm01b','axes.axisbelow':True})
    fd=folder/'figures';fd.mkdir(exist_ok=True);made=[]
    def pts(ax):return sum(len(c.get_offsets()) for c in ax.collections if isinstance(c,PathCollection))
    def expect(n,got,want):
        if got!=want:raise AssertionError(f'{n}: {got} marks drawn, expected {want}')
    def save(fig,name):
        fig.tight_layout();fig.savefig(fd/(name+'.png'),dpi=160);fig.savefig(fd/(name+'.svg'),metadata={'Date':None});plt.close(fig);made.append(name)
    cols={'plugin':C1,'miller_madow':C2,'dirichlet_half':C3};mk={2:'o',4:'s',8:'^',32:'D'}
    for name,val,lab in [('S01_bias','bias','viés (bits)'),('S02_RMSE','RMSE','RMSE (bits)')]:
        fig,axs=plt.subplots(3,3,figsize=(10,8),sharex=True)
        for i,st in enumerate(['iid','periodic','markov']):
            for j,me in enumerate(['H0','Hcond','MI']):
                ax=axs[i,j];g=ss[(ss.structure==st)&(ss.metric==me)]
                for m,c in cols.items():
                    for k,s in mk.items():
                        h=g[(g.method==m)&(g.K==k)].sort_values('N');ax.plot(h.N_per_K2,h[val],color=c,lw=.8,alpha=.6)
                        ax.scatter(h.N_per_K2,h[val],color=c,marker=s,s=14,edgecolor='white',linewidth=.4)
                ax.set_xscale('log');ax.set_title(f'{st} · {me}',fontsize=9)
                if val=='bias':ax.axhline(0,color='#666666',lw=.8)
                if i==2:ax.set_xlabel('N/K² (diagnóstico)')
                if j==0:ax.set_ylabel(lab)
        expect(name,sum(pts(a) for a in axs.ravel()),len(ss))
        from matplotlib.lines import Line2D
        h=[Line2D([],[],color=c,lw=2) for c in cols.values()]+[Line2D([],[],color='#666666',marker=s,ls='') for s in mk.values()]
        fig.legend(h,list(cols)+[f'K={k}' for k in mk],loc='upper center',ncol=7,frameon=False,fontsize=8,bbox_to_anchor=(.5,1.0))
        fig.tight_layout(rect=(0,0,1,.96));fig.savefig(fd/(name+'.png'),dpi=160);fig.savefig(fd/(name+'.svg'),metadata={'Date':None});plt.close(fig);made.append(name)
    fig,ax=plt.subplots(figsize=(6,4.5))
    for flag,c,l in [(False,C1,'p Bonferroni > 0,05'),(True,C2,'p Bonferroni ≤ 0,05')]:
        g=perm[(perm.p_bonferroni<=.05)==flag];ax.scatter(g.Hcond_perm_mean,g.Hcond_original,color=c,s=22,label=l,edgecolor='white',linewidth=.5)
    lim=[0,max(perm.Hcond_perm_mean.max(),perm.Hcond_original.max())*1.05];ax.plot(lim,lim,color='#666666',lw=1,ls='--',label='identidade')
    ax.set_xlabel('Hcond médio das permutações (bits)');ax.set_ylabel('Hcond observado (bits)');ax.legend(frameon=False,fontsize=8)
    expect('P01',pts(ax),len(perm));save(fig,'P01_permutations')
    if len(d):
        cats=[('estrito',lambda g:g.success),('só pós-normalização',lambda g:g.normalized_success&~g.success),
              ('semântica incorreta',lambda g:(g.semantic_ok==False)&~g.normalized_success),('ND',lambda g:g.semantic_ok.isna()&g.eligible),
              ('fora do denominador',lambda g:~g.eligible)]
        colors=[C1,C3,C2,'#cccccc','#666666'];grp=d.groupby(['source','language','style'],sort=True);labels=[];fig,ax=plt.subplots(figsize=(9,4.5))
        bottoms=np.zeros(grp.ngroups);vals=[]
        for (s,l,st),g in grp:labels.append(f'{s} {l} {st}')
        for (cname,fn),c in zip(cats,colors):
            v=np.array([int(fn(g).sum()) for _,g in grp]);vals.append(v);ax.bar(range(len(v)),v,bottom=bottoms,color=c,label=cname,width=.7,edgecolor='white',linewidth=1);bottoms+=v
        if int(bottoms.sum())!=len(d):raise AssertionError('G01 categories do not partition the records')
        ax.set_xticks(range(len(labels)),labels,rotation=35,ha='right',fontsize=7);ax.set_ylabel('gerações');ax.legend(frameon=False,fontsize=8,ncol=5,loc='lower center',bbox_to_anchor=(.5,1.0))
        save(fig,'G01_generation_outcomes')
        fig,axs=plt.subplots(1,2,figsize=(9,3.8))
        for s,c in [('original',C1),('corrected',C3),('factorial',C2)]:
            g=d[d.source==s];axs[0].scatter(g.CE,g.output_tokens,color=c,s=18,label=s,edgecolor='white',linewidth=.4)
            axs[1].scatter(g.first_surprisal,g.CE,color=c,s=18,label=s,edgecolor='white',linewidth=.4)
        axs[0].set_xlabel('CE da referência (bits/token)');axs[0].set_ylabel('tokens de saída (cap 48)');axs[0].axhline(48,color='#666666',lw=.8,ls='--')
        axs[1].set_xlabel('surpresa do 1º token-alvo (bits)');axs[1].set_ylabel('CE (bits/token)');axs[0].legend(frameon=False,fontsize=8)
        expect('G02',pts(axs[0])+pts(axs[1]),2*len(d));save(fig,'G02_CE_output')
    if len(eff):
        ms=['total_tokens','output_tokens','CE','success'];terms=sorted(eff.term.unique(),key=lambda t:(t.count('*'),t))
        fig,axs=plt.subplots(1,4,figsize=(11,4),sharey=True);fams=sorted(eff.family.unique());fc=dict(zip(fams,[C1,C2,C3,'#6a4ce2']))
        for ax,m in zip(axs,ms):
            g=eff[eff.metric==m]
            for i,t in enumerate(terms):
                h=g[g.term==t]
                for r in h.itertuples():ax.scatter(r.effect,i,color=fc[r.family],s=18,edgecolor='white',linewidth=.4)
                ax.plot([h.effect.mean()]*2,[i-.3,i+.3],color='#191919',lw=1.5)
            ax.axvline(0,color='#666666',lw=.8);ax.set_title(m,fontsize=9);ax.set_xlabel('efeito (2·média(Y·s))')
        axs[0].set_yticks(range(len(terms)),[t.replace('language','L').replace('style','S').replace('representation','R') for t in terms])
        from matplotlib.lines import Line2D
        fig.legend([Line2D([],[],color=c,marker='o',ls='') for c in fc.values()],fams,loc='upper center',ncol=4,frameon=False,fontsize=8,bbox_to_anchor=(.5,1.0))
        expect('E01',sum(pts(a) for a in axs),len(eff[eff.metric.isin(ms)]))
        fig.tight_layout(rect=(0,0,1,.93));fig.savefig(fd/'E01_factorial_effects.png',dpi=160);fig.savefig(fd/'E01_factorial_effects.svg',metadata={'Date':None});plt.close(fig);made.append('E01_factorial_effects')
    return made

FIGS={'S01_bias':'Viés dos estimadores de entropia em função de N/K², por estrutura e métrica',
      'S02_RMSE':'RMSE dos estimadores de entropia em função de N/K², por estrutura e métrica',
      'P01_permutations':'Hcond observado versus média das permutações nos 48 textos originais',
      'G01_generation_outcomes':'Classificação das 84 gerações gulosas por fonte, idioma e estilo',
      'G02_CE_output':'CE da referência, tokens de saída e surpresa do primeiro token-alvo',
      'C01_reconciliation':'Reconciliação da CE com o Passo 01 local',
      'E01_factorial_effects':'Efeitos do fatorial 2³ por família (L = idioma, S = estilo, R = representação)'}

# ---------------------------------------------------------------- report
def table(rows):return md(pd.DataFrame(rows))
def report(folder,records,planned,error,root,run_id=None,device=None):
    folder=Path(folder);root=Path(root);rep=folder/'analysis';rep.mkdir(exist_ok=True)
    run_id=run_id or folder.parent.name;device=device or folder.name.split('_',1)[1]
    tk=pd.DataFrame(jread(folder/'tokenization.json')) if (folder/'tokenization.json').exists() else pd.DataFrame()
    sim=pd.read_csv(folder/'simulation_raw.csv') if (folder/'simulation_raw.csv').exists() else pd.DataFrame()
    ss=summarise_synthetic(sim) if len(sim) else pd.DataFrame()
    perm=pd.read_csv(folder/'permutations.csv') if (folder/'permutations.csv').exists() else pd.DataFrame()
    d=pd.DataFrame(sorted(records,key=lambda r:r['run_id']));prof=jread(folder/'profile.json') if (folder/'profile.json').exists() else {}
    expected=len(planned);complete=len(records)==expected and error is None;att=attempts_table(folder) if (folder/'attempts').exists() else pd.DataFrame()
    out={};eff=pd.DataFrame()
    if len(ss):
        ss.to_csv(rep/'simulation_summary.csv',index=False)
        best=ss.loc[ss.groupby(['N','K','structure','metric']).RMSE.idxmin(),['N','K','structure','metric','method','RMSE','bias']]
        out['best_rmse']=best;best.to_csv(rep/'best_rmse_descriptive.csv',index=False)
    if len(d):
        for c in ('eligible','success','normalized_success','format_ok','eos','truncated'):d[c]=d[c].astype(bool)
        d['semantic_ok']=d.semantic_ok.astype(object).where(d.semantic_ok.notna(),None)
        out['outcomes']=outcome_table(d,['source','language','style']);out['outcomes_family']=outcome_table(d,['family'])
        out['outcomes_total']=outcome_table(d.assign(conjunto='primário (congelado)'),['conjunto'])
        out['sensitivity_F10']=outcome_table(d[~d.run_id.isin(SENSITIVITY_EXCLUDE)].assign(conjunto='sensibilidade: sem F10 concise'),['conjunto'])
        out['ledger'],out['ledger_counts']=ledger(planned,folder,d)
        S=d.S_seq.sum();mt=d[d.target_tokens>1]
        out['first_position']=pd.DataFrame([dict(conjunto='84 referências',textos=len(d),share_first_of_total_surprisal=d.S_first.sum()/S if S else None,
                                                 multitoken_targets=len(mt),share_first_multitoken=mt.S_first.sum()/mt.S_seq.sum() if len(mt) and mt.S_seq.sum() else None,
                                                 CE_rest_ND=int(d.CE_rest.isna().sum()),mean_S_first=d.S_first.mean(),mean_CE_rest_multitoken=mt.CE_rest.mean() if len(mt) else None)])
        o=d[d.source=='original'].copy()
        for c in ('format_ok','success','normalized_success'):o[c]=o[c].astype(float)
        M=['prompt_tokens','output_tokens','total_tokens','CE','S_first','CE_rest','H_first','pmax_first']
        pp=pd.concat([paired(o,'style','concise','detailed',['family','language'],M,'run_id'),paired(o,'language','PT','EN',['family','style'],M,'run_id')],ignore_index=True)
        oe=o[o.eligible==1.0] if o.eligible.dtype!=bool else o[o.eligible]
        ps=pd.concat([paired(oe,'style','concise','detailed',['family','language'],['format_ok','success'],'run_id'),paired(oe,'language','PT','EN',['family','style'],['format_ok','success'],'run_id')],ignore_index=True)
        out['orig_pairs']=pd.concat([pp,ps],ignore_index=True);out['orig_family']=family_contrasts(out['orig_pairs'])
        out['reconcile'],rsrc=reconcile(root,run_id,device,d)
        if len(d[d.source=='factorial']):eff,out['factorial_summary']=factorial_effects(d);eff.to_csv(rep/'factorial_effects.csv',index=False)
        d.drop(columns=['reference_probe','input_ids','output_ids','positions'],errors='ignore').to_csv(rep/'generations.csv',index=False)
        pos=pd.DataFrame([dict(run_id=r.run_id,**q) for r in d.itertuples() for q in r.reference_probe['positions']]);pos.to_csv(rep/'probe_positions.csv',index=False)
        out['probe_positions']=pos
    corpus=jread(root/'data'/'corpus_01B.json');audit_chk,out['audit_numerals'],out['family_review']=audit_corpus(corpus)
    rv=revisit_01(root,device)
    for k in ('totals','ratio_of_totals','sign_tests'):
        if k in rv:out['revisit01_'+k]=rv[k]
    for k,v in out.items():
        if isinstance(v,pd.DataFrame) and k not in ('probe_positions',):v.to_csv(rep/(k+'.csv'),index=False)
    made=figures(folder,ss,perm,d,eff) if len(ss) and len(perm) else []
    if len(out.get('reconcile',pd.DataFrame())):
        import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
        r=out['reconcile'];fig,ax=plt.subplots(figsize=(5,4.2));ax.scatter(r.CE_01,r.CE_01B,color=C1,s=22,edgecolor='white',linewidth=.5)
        lim=[0,max(r.CE_01.max(),r.CE_01B.max())*1.05];ax.plot(lim,lim,color='#666666',lw=1,ls='--');ax.set_xlabel('CE Passo 01 local (bits/token)');ax.set_ylabel('CE Passo 01-B local (bits/token)')
        ax.grid(True,color='#e6e6e6',lw=.6);ax.spines[['top','right']].set_visible(False);fig.tight_layout()
        if len(ax.collections[0].get_offsets())!=len(r):raise AssertionError('C01 marks')
        fig.savefig(folder/'figures'/'C01_reconciliation.png',dpi=160);fig.savefig(folder/'figures'/'C01_reconciliation.svg',metadata={'Date':None});plt.close(fig);made.append('C01_reconciliation')
    # ---------- integrity checks
    chk=[]
    def C(n,ok,det=''):chk.append(dict(verificacao=n,estado='OK' if ok else 'FALHA',detalhe=det))
    ident=prof.get('identity',{})
    C('Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643)',bool(ident.get('ok')),json.dumps({k:ident.get(k) for k in ('vocab_head','unmapped_count','eos')}))
    C('SHA-256 do chat template',prof.get('template_sha')=='cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f',str(prof.get('template_sha')))
    if len(sim):
        C('6000 sequências sintéticas',sim.groupby(['N','K','structure','rep']).ngroups==6000,str(sim.groupby(['N','K','structure','rep']).ngroups))
        C('54000 estimativas (3 métricas × 3 métodos)',len(sim)==54000,str(len(sim)))
        dev=float(np.max(np.abs(ss.MSE-(ss.bias**2+ss.variance))));C('Identidade MSE = viés² + Var_pop',dev<1e-9,f'máx. desvio {dev:.3g}')
        tr=sim[(sim.structure=='markov')&(sim.metric=='Hcond')].groupby('K').truth.first()
        C('Verdade Markov H(B|A) = −0,7 log2 0,7 − 0,3 log2(0,3/(K−1))',all(abs(tr[k]-markov_truth(k))<1e-12 for k in tr.index),json.dumps({int(k):round(v,6) for k,v in tr.items()}))
        neg=int(((sim.method=='plugin')&(sim.value<-RANGE_TOL)).sum());C('Estimativas não truncadas; plug-in nunca negativo além da tolerância',neg==0,f'{neg} casos; tolerância {RANGE_TOL}')
    if len(perm):C(f'Permutações: {PERM_M} textos × {PERM_B}',len(perm)==PERM_M,str(len(perm)))
    if len(tk):C('84 textos tokenizados; roundtrip exato',len(tk)==84 and bool(tk.roundtrip_exact.all()),f'{len(tk)}; {int(tk.roundtrip_exact.sum())}')
    if len(d):
        C(f'Gerações válidas {len(d)}/{expected}',len(d)==expected)
        C('Contabilidade: total = entrada + saída; conteúdo = saída − EOS',bool(((d.total_tokens==d.prompt_tokens+d.output_tokens)&(d.output_content_tokens==d.output_tokens-d.eos.astype(int))).all()))
        C('Truncamento (sem EOS) nunca é sucesso',not bool((d.truncated&(d.success|d.normalized_success)).any()),f'{int(d.truncated.sum())} truncadas')
        C('F01 ambígua sem semântica atribuída; F01 e F11 fora do denominador',bool(d[d.family=='F01'].semantic_ok.isna().all()) and not bool(d[d.family.isin(['F01','F11'])].eligible.any()))
        C('Política gulosa: scores = logits crus nos IDs mapeados; não mapeados −∞; token = argmax',float(d.greedy_score_max_delta.max())<=1e-3,f'máx. |Δ| {d.greedy_score_max_delta.max():.3g}')
        C('84 pontuações de referência; concatenação = tokenização conjunta',bool(d.probe_concat_matches_joint.all()),f'{int(d.probe_concat_matches_joint.sum())}/84')
        C('Teacher forcing: log-softmax ≤ 1e−3 bits e causalidade ≤ 1e−2',float(d.probe_logsoftmax_delta.max())<=1e-3 and float(d.probe_causal_delta.max())<=1e-2,f'{d.probe_logsoftmax_delta.max():.3g}; {d.probe_causal_delta.max():.3g}')
        C('Prompt da geração = prompt da pontuação',bool((d.prompt_tokens==d.probe_prompt_tokens).all()))
        C('Sem intent órfão',len(att)==0 or not (att.status=='started').any())
        r=out.get('reconcile',pd.DataFrame())
        if len(r):C('Reconciliação com o 01 local: 24 casos, mesmos tokens de prompt e alvo',len(r)==24 and bool((r.prompt_tokens_01==r.prompt_tokens_01B).all() and (r.target_tokens_01==r.target_tokens_01B).all()),f'{len(r)} casos; máx. |ΔCE| {r.delta_CE.abs().max():.3g}')
    for k,v in audit_chk.items():C(f'Auditoria do corpus: {k}',bool(v))
    if len(d):
        lc=out['ledger_counts'];C('MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid',lc['N_plan']==lc['N_valid']+lc['N_failed']+lc['N_pending']+lc['N_invalid'],json.dumps(lc))
        C('CE_rest = ND exatamente quando o alvo tem 1 token',bool((d.CE_rest.isna()==(d.target_tokens==1)).all()),f'{int(d.CE_rest.isna().sum())} ND')
        C('Decomposição S_seq = S_first + S_rest (multitoken)',bool(np.allclose(d[d.target_tokens>1].S_seq,d[d.target_tokens>1].S_first+d[d.target_tokens>1].S_rest,rtol=0,atol=1e-9)))
        C('Sensibilidade sem F10 concise: 2 textos excluídos só na análise secundária',len(d)-int(out['sensitivity_F10'].planned.iloc[0])==len(SENSITIVITY_EXCLUDE))
    if rv:C('Retomada do Passo 01: evidência preservada lida (24 probes, 48 textos)',len(rv['sign_tests'])==4,REFERENCE_01.format(device=device))
    C('Figuras PNG+SVG com conteúdo verificado',len(made)>=7,f'{len(made)}/7')
    chk=pd.DataFrame(chk);chk.to_csv(rep/'integrity_checks.csv',index=False);failures=int((chk.estado=='FALHA').sum())
    status='COMPUTACIONAL_COMPLETO' if complete and failures==0 else 'PARCIAL' if not complete else 'COMPLETO_COM_FALHAS_DE_VERIFICACAO'
    recommendation='BLOQUEADO' if (not complete or failures) else 'PASS COM RESSALVAS'
    # ---------- Markdown
    T=[];A=T.append
    A('# MORSM-AI — Passo 01-B | Relatório científico final (execução local)')
    A(f'**Campanha:** `{folder.parent.name}` · **Perfil:** `{folder.name}` · **Estado computacional:** **{status}** · **Revisão científica:** PENDENTE · **Versão da análise:** `{ANALYSIS_VERSION}` (step01b.py SHA-256 `{sha(Path(__file__))}`)')
    A('> Documento para revisão científica humana, gerado deterministicamente a partir das evidências brutas, sem LLM. ND = não disponível ou indefinido (nunca zero). A **Parte A** é sintética (simulação e permutações de sequências); a **Parte B** é inferência real do Qwen. Os relatórios em `historico/` são referência descritiva e não entram em estimativas.')
    dec=root/'decisions'/'01.md'
    if dec.exists():A(f'Autorização: `decisions/01.md` (SHA-256 `{sha(dec)}`).')
    A('## 1. Objetivo, hipóteses e protocolo')
    A('- **A (sintético):** o erro dos estimadores plug-in, Miller–Madow e Dirichlet ½ de H0, Hcond e MI depende de N, K e da estrutura do processo; nenhum estimador é escolhido como universal.\n- **B (real):** geração livre gulosa distingue correspondência à referência, formato e acerto semântico; ND não é erro.\n- **C (real):** no fatorial 2³ idioma × estilo × representação numérica, os efeitos sobre tokens, CE e sucesso são heterogêneos entre famílias.\n\nTodas as comparações são descritivas/exploratórias; nenhuma hipótese confirmatória foi pré-registrada.')
    A(f'**Unidades:** sequência sintética (Parte A); geração gulosa de um texto (Parte B); a família é a unidade de comparação; posições não são réplicas. **Plano:** {SIM_REPS} réplicas × 60 condições = 6000 sequências (semente por sequência `default_rng([{SIM_SEED}, condição, réplica])`); {PERM_B} permutações × {PERM_M} textos originais (semente {PERM_SEED}, fluxo único na ordem do corpus); 84 gerações gulosas (cap 48 tokens, EOS 151645/151643, IDs não mapeados suprimidos) e 84 pontuações de referência. **Codificação do fatorial:** EN = −1/PT = +1; concise = −1/detailed = +1; digits = −1/words = +1; efeito = 2·média(Ȳ_c·s), β = efeito/2; sucesso em diferença de proporção (×100 = p.p.).')
    A('**Rastreabilidade com o referencial matemático:**\n\n'+table([
        dict(codigo='MAT-03.1',equacao='plug-in; MM = H + (K_obs − 1)/(2n ln 2) por entropia; Dirichlet ½: p̃ = (n_i + a)/(n + Ka), joint em K² células, marginais do joint',implementacao='analysis_core._metrics',teste='test_estimators_formulas'),
        dict(codigo='MAT-03.2',equacao='verdades IID, periódica, Markov 0,7',implementacao='analysis_core.synthetic, markov_truth',teste='test_markov_truth; verificação no relatório'),
        dict(codigo='MAT-03.3',equacao='viés, Var_pop, MSE = viés² + Var_pop, RMSE, MCSE = s/√R',implementacao='analysis_core.summarise_synthetic',teste='test_synthetic_small; identidade no relatório'),
        dict(codigo='MAT-03.4',equacao='p = (1 + #{W_b ≤ W})/(B + 1); Bonferroni; Holm',implementacao='step01b.permutations',teste='test_permutation_p_and_holm'),
        dict(codigo='MAT-02.4',equacao='S_seq, CE, PPL, P(ref) = 2^−S_seq, BPB',implementacao='engine.Backend.probe',teste='test_probe_alignment_ce_ppl'),
        dict(codigo='MAT-04.3',equacao='geração gulosa: argmax mascarado; H_policy = 0',implementacao='engine.check_greedy',teste='test_check_greedy'),
        dict(codigo='MAT-05.1',equacao='Effect_A = 2·(1/2^k)·Σ Ȳ_c s_A,c',implementacao='analysis_core.factorial',teste='test_factorial_sign'),
        dict(codigo='MAT-06.2',equacao='S_strict, S_norm; n = c + e + d; p_dem = c/n; [c/n, (c+d)/n]; p_cond = c/(c+e)',implementacao='evaluators.evaluate; step01b.outcome_table',teste='test_evaluator_cases; test_outcome_bounds'),
        dict(codigo='MAT-06.1/12',equacao='T_tot = T_in + T_out (EOS incluído); N_plan = N_valid + N_failed + N_pending + N_invalid',implementacao='engine.generate; step01b.ledger',teste='test_ledger; verificação no relatório'),
        dict(codigo='Parecer 01 §3.6',equacao='S_first, S_rest, CE_rest (ND se L = 1), H_first, p_max, M, participação da 1ª posição',implementacao='step01b.first_position',teste='test_first_position')]))
    A('**Divergências registradas antes do congelamento (01B-local-1.1.0 vs histórico e vs 1.0.0):** ver `PROTOCOL_01B.md` §Divergências e `CHANGELOG.md`. Recomendações do parecer incorporadas como análise e validação; plano, corpus, sementes, cap e modelo inalterados.')
    A('## 2. Rastreabilidade, hardware e perfil efetivo')
    fz=root/'protocol'/'FROZEN_01B.json'
    if fz.exists():f=jread(fz);A(f"Protocolo congelado `protocol/FROZEN_01B.json` (SHA-256 `{sha(fz)}`), versão `{f.get('protocol_version')}`; pytest: código {f.get('pytest',{}).get('exit_code')} — `{f.get('pytest',{}).get('summary')}`.")
    if prof:
        pv={k:v for k,v in prof.items() if k!='unmapped'};pv['unmapped']=f"{len(prof.get('unmapped',[]))} IDs"
        A(md(pd.DataFrame([dict(campo=k,valor=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in pv.items()])))
    A('## 3. Planejado, concluído e falhas')
    st=att.status.value_counts().to_dict() if len(att) else {}
    A(table([dict(item='gerações + pontuações',planejado=expected,concluido=len(d),completed=st.get('completed',0),failed=st.get('failed',0),orfaos=st.get('started',0)),
             dict(item='sequências sintéticas',planejado=6000,concluido=sim.groupby(['N','K','structure','rep']).ngroups if len(sim) else 0,completed=None,failed=None,orfaos=None),
             dict(item='textos permutados',planejado=48,concluido=len(perm),completed=None,failed=None,orfaos=None)]))
    if 'ledger_counts' in out:A('Contabilidade MAT-12 por corrida planejada (categorias mutuamente exclusivas): '+', '.join(f'{k} = {v}' for k,v in out['ledger_counts'].items())+'.')
    A('Bloqueio/traceback:\n\n```text\n'+(error or 'Nenhum')+'\n```')
    A('## 4. Verificações de integridade\n\n'+md(chk))
    A('## 4.1 Auditoria do corpus 01-B (parecer §3.3)\n\nEquivalência algarismos ↔ palavras: o texto `words` com os numerais substituídos por algarismos (regra de palavra inteira; dicionário declarado em `step01b.NUM_WORDS`) deve ser idêntico ao texto `digits` da mesma família, idioma e estilo.\n\n'+md(out['audit_numerals'])+'\n\nRevisão de conteúdo por família (revisão do engenheiro, declarada antes da campanha; a revisão humana independente continua pendente; nenhum texto foi alterado ou excluído do plano):\n\n'+md(out['family_review']))
    A('# Parte A — Resultados sintéticos (não são inferências do Qwen)')
    if len(ss):
        A('## 5. Simulação de estimadores')
        A('Melhor RMSE por cenário (**descritivo**; não é seleção de estimador universal, e depende de N, K e estrutura):\n\n'+md(out['best_rmse']))
        cnt=out['best_rmse'].groupby(['metric','method']).size().unstack(fill_value=0).reset_index();A('Contagem de cenários com menor RMSE por método (descritiva):\n\n'+md(cnt))
        A('Resumo completo por condição (R = 100; viés, Var_pop, MSE, RMSE, MCSE, fração fora de [0, log2 K], ocupação média de pares, contextos singleton, N/K²):\n\n'+md(ss[['N','K','structure','method','metric','truth','mean','bias','variance','MSE','RMSE','mcse','out_of_range','K_obs','occupied_pairs','singleton_contexts','N_per_K2']]))
    if len(perm):
        A('## 6. Permutações dos 48 textos originais (Hcond plug-in, alternativa inferior)')
        A(f"Hcond médio observado = {perm.Hcond_original.mean():.6g}; médio permutado = {perm.Hcond_perm_mean.mean():.6g}; p nominal ≤ 0,05: {int((perm.p_lower<=.05).sum())}/48; Bonferroni ≤ 0,05: {int((perm.p_bonferroni<=.05).sum())}/48; Holm ≤ 0,05: {int((perm.p_holm<=.05).sum())}/48. O teste explora a ordem condicionada ao histograma, não semântica nem compreensão do modelo; prompts curtos não permitem generalizar sobre linguagem.\n\n"+md(perm))
    A('# Parte B — Inferência real do Qwen')
    if len(d):
        A('## 7. Revisão dos alvos e elegibilidade')
        A('Denominador primário congelado: F01 (ambígua) e F11 (confirmação) fora; demais famílias elegíveis, incluindo F10. A família F10 concise é condicional sem premissa (parecer §2) e entra apenas na análise de **sensibilidade** abaixo, decidida antes da campanha; nenhum caso desfavorável é removido do conjunto primário.')
        A('## 8. Geração gulosa e pontuação da referência')
        A('Conjunto primário e sensibilidade (MAT-06.2: `sem_p_demonstrated` = c/n; intervalo lógico [c/n, (c+d)/n], não IC; `sem_p_cond` = c/(c+e) exclui ND e pode sofrer seleção; sucesso estrito sobre todos os elegíveis, ND como não demonstrado):\n\n'+md(pd.concat([out['outcomes_total'],out['sensitivity_F10']],ignore_index=True)))
        A('Por fonte × idioma × estilo:\n\n'+md(out['outcomes']))
        A('Por família:\n\n'+md(out['outcomes_family']))
        A('Primeira posição versus restante da referência (parecer §3.6; CE_rest = ND quando o alvo tem 1 token):\n\n'+md(out['first_position']))
        A('Contrastes pareados no corpus original (unidade = família; direção explícita a − b; tokens e métricas da referência nas 12 famílias; formato e sucesso só nas elegíveis; teste de sinais bilateral exato sobre as diferenças por família, exploratório; percentuais suprimidos para CE, surpresa, entropia e taxas, cujos denominadores podem ser próximos de zero; R_MAT01 > 0 = redução de a em relação a b; o δ de Cliff não é usado porque não preserva o pareamento):\n\n'+md(out['orig_family']))
        r=out['reconcile']
        A('## 9. Reconciliação com o Passo 01 local'+(f' (`{rsrc}`)' if len(r) else ''))
        A(md(r) if len(r) else f'_ND: {rsrc}._')
        A('Mesma revisão, mesmo perfil e mesma passagem de teacher forcing: diferenças devem ser nulas ou de arredondamento; registrar, não forçar coincidência.')
        if rv:
            A('## 9.1 Retomada das ressalvas do Passo 01 (reanálise versionada da evidência preservada; sem nova inferência)')
            A(f"Fonte: `{REFERENCE_01.format(device=device)}` (somente leitura). Totais de tokens por idioma × estilo:\n\n"+md(rv['totals'])+'\n\nRazão de totais (R = 100·(1 − ΣT_a/ΣT_b); não é redução de tokens de uma interação nem de custo por sucesso):\n\n'+md(rv['ratio_of_totals']))
            o=rv['overhead'];A(f"Overhead do template: {o['overhead_total']} de {o['chat_total']} tokens de entrada agregados ({100*o['share']:.2f} %); valor deste template, não generalizável a Claude Code.")
            fs=rv['first_share'];A(f"Participação da 1ª posição na surpresa agregada das {fs['positions']} posições: {100*fs['all_targets']:.2f} % (todos os alvos); {100*fs['multitoken_targets']:.2f} % (só alvos multitoken).")
            A('Testes de sinais pareados por família (direção explícita; bilateral exato; exploratório; corrige a ambiguidade de ordem de grupos do adendo anterior, cujo analisador ordenou EN antes de PT):\n\n'+md(rv['sign_tests']))
        if len(eff):
            A('## 10. Fatorial 2³ (4 famílias × 8 células)')
            A('Resumo entre famílias (n = 4; DP entre famílias; descritivo):\n\n'+md(out['factorial_summary']))
            A('Efeitos por família:\n\n'+md(eff))
        A('## 11. Registros individuais')
        A(md(d[['run_id','family','language','style','source','representation','scope','prompt_tokens','output_tokens','output_content_tokens','total_tokens','eos','stop_reason','response','exact_literal','exact_trimmed','first_matches_reference','format_ok','semantic_ok','eligible','success','normalized_success','removed_fence','CE','PPL','S_seq','H_pred_mean','p_reference','p_EOS_after_reference','first_surprisal','first_p','target_tokens','S_first','S_rest','CE_rest','first_share','H_first','pmax_first','margin_first','H_raw_first','pmax','margin','greedy_score_max_delta','seconds']]))
        A('Evidência por posição-alvo da referência:\n\n'+md(out['probe_positions'][['run_id','position','target_id','token_piece','p_target','surprisal','H_pred','rank','top_ids','top_probs','remaining_mass','unmapped_mass']]))
    A('## 12. Figuras')
    for i,n in enumerate([n for n in FIGS if n in made],1):
        A(f'Figura {i} - {FIGS[n]}\n\n![Figura {i}](figures/{n}.png)\n\nFonte: elaborada a partir de `{folder.parent.name}/{folder.name}` (PNG e SVG em `figures/`).')
    A('As figuras S01 e S02 (Parte A) usam N/K² apenas como eixo diagnóstico, não como limiar universal; cores identificam o método e marcadores o K. P01 compara o Hcond observado com a média das permutações. G01 particiona as 84 gerações em classes mutuamente exclusivas. G02 relaciona a CE da referência com a saída livre e com o primeiro token-alvo. C01 confronta a CE com a do Passo 01 local. E01 mostra o efeito de cada termo por família (pontos) e a média (traço).')
    A('## 13. Decisões metodológicas\n\n'+section_file(root,'DECISIONS.md'))
    A('## 14. Limitações e possíveis falhas\n\n'+section_file(root,'LIMITATIONS.md'))
    A('## 15. Pendências e recomendação')
    A('- Revisão humana da equivalência semântica dos 84 textos e da correção F01C.\n- Pendências herdadas do Passo 01 (ver `decisions/01.md`).\n- Não escolher estimador universal por menor RMSE retrospectivo; não generalizar o teste de permutação para linguagem.\n- O Passo 02 só começa após decisão registrada em `decisions/01B.md` com o hash deste relatório.')
    A(f'**Recomendação proposta:** **{recommendation}** ({failures} verificação(ões) em FALHA; estado {status}). A decisão é do avaliador humano.')
    A('**Perguntas ao avaliador:** (1) A separação sintético × real e os denominadores estão claros? (2) Os estimadores e as verdades estão corretos? (3) O fatorial 2³ isola a representação numérica sem confundir idioma? (4) ND foi tratado sem virar erro ou acerto? (5) Avançar ao 02, complementar ou corrigir?')
    A('## 16. Tentativas e inventário (SHA-256)')
    A(md(att))
    inv=[dict(arquivo=str(p.relative_to(folder)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(folder.rglob('*')) if p.is_file() and not p.name.startswith(('MORSM_AI_PASSO_','REPORT_FOR_REVIEW','EVIDENCIAS_')) and p.name!='.lock']
    A(md(pd.DataFrame(inv)))
    rp=folder/'MORSM_AI_PASSO_01B_RELATORIO_FINAL.md';rp.write_text('\n\n'.join(T)+'\n',encoding='utf-8')
    out['_revisit']=rv
    review(folder,status,recommendation,chk,out,ss,perm,d,error,rp)
    z=evidence_zip(folder,root);print('Relatório:',rp);print('ZIP:',z);return status,recommendation

def review(folder,status,recommendation,chk,out,ss,perm,d,error,rp):
    T=[];A=T.append
    A('# REPORT_FOR_REVIEW — MORSM-AI Passo 01-B (execução local)')
    A(f'**Estado computacional:** {status} · **Recomendação proposta:** {recommendation} · **Revisão científica:** PENDENTE')
    A(f'Relatório completo: `{rp.name}` (SHA-256 `{sha(rp)}`).')
    A('## O que foi feito\nParte A (sintética): 6000 sequências, 54 000 estimativas de H0/Hcond/MI por plug-in, Miller–Madow e Dirichlet ½; 48 × 1000 permutações. Parte B (real): 84 gerações gulosas e 84 pontuações de referência no Qwen2.5-Coder-1.5B-Instruct local; fatorial 2³ em 4 famílias.')
    A('## Verificações\n'+md(chk))
    if len(ss):A('## Parte A — menor RMSE por cenário (contagem descritiva)\n'+md(out['best_rmse'].groupby(['metric','method']).size().unstack(fill_value=0).reset_index()))
    if len(perm):A(f"Permutações: p nominal ≤ 0,05 em {int((perm.p_lower<=.05).sum())}/48; Bonferroni {int((perm.p_bonferroni<=.05).sum())}/48; Holm {int((perm.p_holm<=.05).sum())}/48.")
    if len(d):
        q=pd.concat([out['outcomes_total'],out['sensitivity_F10']],ignore_index=True)
        A('## Parte B — conjunto primário e sensibilidade\n'+md(q[['conjunto','planned','eligible','EOS','truncated','semantic_correct','semantic_ND','sem_p_demonstrated','sem_p_upper','sem_p_cond','strict_success','normalized_success']]))
        A('## Primeira posição da referência\n'+md(out['first_position']))
        f=out['orig_family'];A('## Contrastes pareados no corpus original (família = unidade)\n'+md(f[f.metric.isin(['total_tokens','CE','S_first','success'])][['direction','metric','n','mean','median','n_neg','n_pos','sign_test_p_two_sided','R_ratio_of_totals']]))
        o=out['outcomes'];A('## Parte B — por fonte, idioma e estilo\n'+md(o[['source','language','style','planned','eligible','EOS','truncated','semantic_known','semantic_correct','semantic_ND','strict_success','normalized_success','mean_total','mean_CE']]))
        if 'factorial_summary' in out:
            f=out['factorial_summary'];A('## Fatorial 2³ — efeitos médios entre 4 famílias\n'+md(f[f.metric.isin(['total_tokens','CE','success'])]))
        r=out.get('reconcile',pd.DataFrame())
        if len(r):A(f'Reconciliação com o Passo 01 local: {len(r)} casos; máx. |ΔCE| {r.delta_CE.abs().max():.3g} bits/token.')
    rv=out.get('_revisit') or {}
    if rv:A('## Retomada das ressalvas do Passo 01 (somente leitura)\n'+md(rv['ratio_of_totals'])+'\n\n'+md(rv['sign_tests'])+f"\n\nParticipação da 1ª posição na surpresa do 01: {100*rv['first_share']['all_targets']:.2f} % (todos), {100*rv['first_share']['multitoken_targets']:.2f} % (multitoken).")
    A('## Bloqueio\n```text\n'+(error or 'Nenhum')+'\n```')
    A('## Limitações principais\n- Corpus 01-B reconstruído do relatório histórico; equivalência semântica pendente.\n- 4 famílias no fatorial, uma geração gulosa por célula: efeitos descritivos, sem réplica para erro puro.\n- O vencedor de RMSE depende de N, K e estrutura; nenhum estimador universal.\n- ND (resposta com texto extra, truncada ou ambígua) não é erro; o limite inferior conta ND como não sucesso.')
    A('## Perguntas ao avaliador\n1. Os denominadores (elegíveis, ND) estão corretos?\n2. Há confundimento entre representação numérica e idioma/estilo?\n3. Decisão: avançar ao Passo 02, complementar, corrigir ou interromper?')
    (folder/'REPORT_FOR_REVIEW.md').write_text('\n\n'.join(T)+'\n',encoding='utf-8')

def evidence_zip(folder,root):
    z=folder/f'EVIDENCIAS_PASSO_01B_{folder.parent.name}_{folder.name}.zip';files=[]
    for p in sorted(folder.rglob('*')):
        if p.is_file() and p!=z and p.name!='.lock':files.append((p,f'{folder.parent.name}/{folder.name}/'+str(p.relative_to(folder)).replace('\\','/')))
    for pat in ['*.py','CLAUDE.md','README.md','MORSM_AI_REFERENCIAL_MATEMATICO_*.md','PROTOCOL*.md','CHANGELOG.md','DECISIONS.md','LIMITATIONS.md','requirements*.txt','prompts/*.md','protocol/*','decisions/*.md','data/corpus_01B.json','data/source_manifest.json']:
        for p in sorted(root.glob(pat)):
            if p.is_file():files.append((p,'projeto/'+str(p.relative_to(root)).replace('\\','/')))
    tmp=z.with_suffix('.zip.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as f:
        for p,a in files:
            if any(s in a.lower() for s in ('.safetensors','huggingface','token.txt','.env')):continue
            i=zipfile.ZipInfo(a,date_time=(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;f.writestr(i,p.read_bytes())
    tmp.replace(z);return z
