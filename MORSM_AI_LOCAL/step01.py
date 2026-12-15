"""Passo 01: tokenization, empirical entropies, symbol controls, teacher-forcing analysis, mixture manifest,
figures, historical side-by-side comparison, full report, REPORT_FOR_REVIEW and evidence ZIP.
Deterministic: the same raw evidence produces byte-identical tables and Markdown (no wall-clock in output)."""
import hashlib, json, math, zipfile
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
from analysis_core import empirical
from engine import normalize_ids, REVISION
import historical

ANALYSIS_VERSION='01-analysis-1.0.2'  # post-campaign, report only. 1.0.1: Figures 2-4 were empty (DataFrame.style is the
                                      # pandas Styler, not the column); layout of Figures 1, 2, 6, 9; per-figure mark-count checks.
                                      # 1.0.2: alignment with MORSM_AI_REFERENCIAL_MATEMATICO_v1_0 (R_g, ratio of totals, N/K^2,
                                      # p_max/margin per position, rank tie policy, MAT traceability table)
WORD_RULE='palavras = len(texto.split()): sequências maximais sem espaço em branco Unicode'
CONTROL_SEED=20261215
BOOT_SEED=20261215;BOOT_B=10000
C1,C2,C3='#257de0','#f47230','#00b894'   # validated categorical slots 1-3 (dataviz reference palette)
FIGS=[('F01_token_anatomy','Anatomia dos tokens: conteúdo cru e overhead do chat template por texto'),
      ('F02_tokens_by_family','Tokens crus por família, idioma e estilo'),
      ('F03_ratios','Razões e densidades: tokens por byte e caracteres por token'),
      ('F04_empirical_entropy','H0 empírica em função do comprimento N'),
      ('F05_transition_matrices','Matrizes de transição dos controles periódico e permutado'),
      ('F06_conditional_entropy','H0 e Hcond dos controles sintéticos'),
      ('F07_next_token_distribution','Distribuição do próximo token na primeira posição-alvo'),
      ('F08_predictive_surprisal','Entropia preditiva e surpresa por posição-alvo'),
      ('F09_paired_CE_PPL','CE pareada: conciso versus detalhado e PT versus EN')]

def sha_text(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def contiguous(sub,seq):return any(seq[i:i+len(sub)]==sub for i in range(len(seq)-len(sub)+1))

# ---------------------------------------------------------------- precompute (needs tokenizer only)
def tokenization(b,tasks):
    rows=[]
    for t in tasks:
        text=t['text'];ids=normalize_ids(b.tok.encode(text,add_special_tokens=False));pre=b.prefix(text)
        nb=len(text.encode('utf-8'));nc=len(text);nw=len(text.split());n=len(ids)
        rows.append(dict(id=t['id'],family=t['family'],language=t['language'],style=t['style'],text_sha256=sha_text(text),
            bytes=nb,characters=nc,words=nw,raw_ids=ids,pieces=b.tok.convert_ids_to_tokens(ids),chat_tokens=len(pre),
            template_overhead=len(pre)-n,raw_ids_contiguous_in_chat=contiguous(ids,pre),
            roundtrip_exact=b.tok.decode(ids,clean_up_tokenization_spaces=False)==text,
            unmapped_in_raw=len(set(ids)&set(b.unmapped)),tokens_per_byte=n/nb,tokens_per_char=n/nc,tokens_per_word=n/nw,
            characters_per_token=nc/n,bytes_per_token=nb/n,**empirical(ids)))
    return rows

def controls(seed=CONTROL_SEED):
    rng=np.random.default_rng(seed);rows=[];seqs={}
    for k in (2,4,6):
        per=(np.arange(120)%k).tolist();perm=rng.permutation(per).tolist()
        if Counter(per)!=Counter(perm):raise AssertionError('Periodic and permuted histograms differ')
        for s,x in [('periodic',per),('permuted',perm),('repeated',[0]*120),('diverse',list(range(120)))]:
            seqs[f'C{k}_{s}']=x;rows.append(dict(sample_id=f'C{k}_{s}',K_design=k,structure=s,**empirical(x)))
    return rows,seqs

def mixture_manifest(tok_rows):
    blocks=[dict(block_id=r['id']+'_K',family=r['family'],task_id=r['id'],source_hash=r['text_sha256'],category='K',mandatory=True,
                 eligible=False,relevance_label='mandatory_instruction',relevance_label_source='synthetic_corpus_design',
                 tokenizer_revision=REVISION,token_count_standalone=r['N'],bytes=r['bytes'],order_index=0,overlap_group=None,
                 measurement_scope='standalone_not_rendered',status='observed') for r in tok_rows]
    budget=dict(B_supplementary_tokens=0,m_code=None,m_doc=None,m_feedback=None,
                composition='ND: B=0 implica proporções indefinidas (x_i=m_i/B não existe)',
                reserved_categories=['C1 código','C2 documentação','C3 histórico/feedback'],
                checks=dict(all_mandatory=all(x['mandatory'] for x in blocks),none_eligible=not any(x['eligible'] for x in blocks),
                            supplementary_sum_zero=True,nonnegative_counts=all(x['token_count_standalone']>=0 for x in blocks)),
                note='Instrumentação apenas; nenhum DOE de misturas executado. Contagem stand-alone não é consumo renderizado.')
    return blocks,budget

# ---------------------------------------------------------------- statistics
def summ(x):
    x=pd.Series(x,dtype=float).dropna()
    return dict(n=len(x),mean=x.mean() if len(x) else None,median=x.median() if len(x) else None,sd=x.std(ddof=1) if len(x)>1 else None,
                min=x.min() if len(x) else None,max=x.max() if len(x) else None,n_neg=int((x<0).sum()),n_zero=int((x==0).sum()),n_pos=int((x>0).sum()))

def boot_ci(x,seed=BOOT_SEED,B=BOOT_B):
    x=np.asarray(pd.Series(x,dtype=float).dropna());
    if len(x)<2:return None,None
    rng=np.random.default_rng(seed);m=x[rng.integers(len(x),size=(B,len(x)))].mean(1)
    return float(np.quantile(m,.025)),float(np.quantile(m,.975))

def paired(df,factor,a,b,within,metrics,id_col):
    """diff = a - b inside each `within` cell; pct = 100*(a-b)/b (denominator: level b)."""
    rows=[]
    for key,g in df.groupby(within,sort=True):
        key=key if isinstance(key,tuple) else (key,)
        ga,gb=g[g[factor]==a],g[g[factor]==b]
        if len(ga)!=1 or len(gb)!=1:continue
        for m in metrics:
            va,vb=float(ga[m].iloc[0]),float(gb[m].iloc[0])
            rows.append(dict(zip(within,key))|dict(contrast=f'{a}-{b}',metric=m,id_a=ga[id_col].iloc[0],id_b=gb[id_col].iloc[0],
                        value_a=va,value_b=vb,diff=va-vb,pct=100*(va-vb)/vb if vb!=0 else None,
                        R_MAT01=100*(vb-va)/vb if vb!=0 else None))  # MAT-01.2: R>0 = reduction of a relative to b
    return pd.DataFrame(rows)

def family_level(p):
    """The family is the unit: average the within-family pairs, then summarise across families."""
    rows=[]
    for (c,m),g in p.groupby(['contrast','metric'],sort=True):
        f=g.groupby('family')['diff'].mean();fp=g.groupby('family')['pct'].mean()
        sa,sb=g.value_a.sum(),g.value_b.sum();fr=g.groupby('family')['R_MAT01'].mean()
        lo,hi=boot_ci(f.values);rows.append(dict(contrast=c,metric=m,unit='família',**summ(f.values),boot95_lo=lo,boot95_hi=hi,
                                               pct_mean=fp.mean() if fp.notna().any() else None,
                                               R_mean_of_ratios=fr.mean() if fr.notna().any() else None,      # mean of family ratios
                                               R_ratio_of_totals=100*(sb-sa)/sb if sb!=0 else None,            # different estimand
                                               pairs=len(g)))
    return pd.DataFrame(rows)

def by_group(df,keys,metrics):
    rows=[]
    for k,g in df.groupby(keys,sort=True):
        k=k if isinstance(k,tuple) else (k,)
        for m in metrics:rows.append(dict(zip(keys,k))|dict(metric=m,**{q:v for q,v in summ(g[m]).items() if q in('n','mean','median','sd','min','max')}))
    return pd.DataFrame(rows)

# ---------------------------------------------------------------- independent recomputation from stored logits
def recompute(folder,d,eos):
    from scipy.special import log_softmax
    rows=[]
    for r in d.itertuples():
        f=folder/'logits'/(r.run_id+'.npz')
        if not f.exists():rows.append(dict(run_id=r.run_id,logits_file=False));continue
        z=np.load(f)['logits'].astype(np.float64);lp=log_softmax(z,axis=-1)/math.log(2);tar=list(r.target_ids)
        s=np.array([-lp[j,k] for j,k in enumerate(tar)]);p=np.exp2(lp[:len(tar)]);H=-(np.where(p>0,p*lp[:len(tar)],0)).sum(1)
        rows.append(dict(run_id=r.run_id,logits_file=True,rows=z.shape[0],head=z.shape[1],CE_recomputed=float(s.mean()),
                         abs_diff_CE=abs(float(s.mean())-r.CE),abs_diff_Hpred_mean=abs(float(H.mean())-r.H_pred_mean),
                         p_EOS_recomputed=float(np.exp2(lp[-1][list(eos)]).sum()),abs_diff_p_EOS=abs(float(np.exp2(lp[-1][list(eos)]).sum())-r.p_EOS_after_reference)))
    return pd.DataFrame(rows)

# ---------------------------------------------------------------- historical comparison (descriptive only)
def compare_history(hist_path,tok,d,pos,corpus):
    out={}
    if not Path(hist_path).exists():return {'error_tokenization':f'{hist_path} ausente'}
    try:
        ids=historical.table_with(hist_path,['sample_id','ids','pieces','roundtrip_exact'])
        h={r.sample_id:json.loads(r.ids) for r in ids.itertuples()}
        out['ids']=pd.DataFrame([dict(sample_id=r['id'],hist_N=len(h[r['id']]) if r['id'] in h else None,local_N=r['N'],
                                      ids_identical=h.get(r['id'])==r['raw_ids']) for r in tok])
        ht=historical.table_with(hist_path,['sample_id','chat_tokens','template_overhead','H0','H_cond'])
        ht=ht.set_index('sample_id');
        out['tokenization']=pd.DataFrame([dict(sample_id=r['id'],hist_chat_tokens=float(ht.loc[r['id'],'chat_tokens']),local_chat_tokens=r['chat_tokens'],
                                               hist_H0=float(ht.loc[r['id'],'H0']),local_H0=r['H0'],hist_Hcond=float(ht.loc[r['id'],'H_cond']),local_Hcond=r['Hcond'],
                                               hist_words=float(ht.loc[r['id'],'words']),local_words=r['words']) for r in tok if r['id'] in ht.index])
        hc=historical.table_with(hist_path,['sample_id','text','target','reference_units'])
        hc=hc.set_index('sample_id');cm={c['id']:c for c in corpus}
        out['corpus']=pd.DataFrame([dict(sample_id=i,text_identical=hc.loc[i,'text']==cm[i]['text'],target_identical=hc.loc[i,'target']==cm[i]['target']) for i in cm if i in hc.index])
    except KeyError as e:out['error_tokenization']=str(e)
    if len(d):
        try:
            hp=historical.table_with(hist_path,['sample_id','prompt_tokens','target_tokens','CE','PPL']).set_index('sample_id')
            out['probes']=pd.DataFrame([dict(sample_id=r.run_id,hist_prompt_tokens=float(hp.loc[r.run_id,'prompt_tokens']),local_prompt_tokens=r.prompt_tokens,
                hist_target_tokens=float(hp.loc[r.run_id,'target_tokens']),local_target_tokens=r.target_tokens,hist_CE=float(hp.loc[r.run_id,'CE']),local_CE=r.CE,
                diff_CE=r.CE-float(hp.loc[r.run_id,'CE']),hist_H_pred_mean=float(hp.loc[r.run_id,'H_pred_mean']),local_H_pred_mean=r.H_pred_mean,
                hist_concat_matches_joint=hp.loc[r.run_id,'concat_matches_joint'],local_concat_matches_joint=r.concat_matches_joint) for r in d.itertuples() if r.run_id in hp.index])
            hq=historical.table_with(hist_path,['sample_id','position','target_id','surprisal','prob_target'])
            hq['position']=hq.position.astype(int);hq=hq.set_index(['sample_id','position'])
            rows=[]
            for r in pos.itertuples():
                k=(r.run_id,int(r.position))
                if k in hq.index:rows.append(dict(sample_id=r.run_id,position=r.position,target_id_identical=int(hq.loc[k,'target_id'])==r.target_id,
                    hist_surprisal=float(hq.loc[k,'surprisal']),local_surprisal=r.surprisal,diff_surprisal=r.surprisal-float(hq.loc[k,'surprisal'])))
            out['positions']=pd.DataFrame(rows);out['hist_positions_total']=len(hq)
        except KeyError as e:out['error_probes']=str(e)
    return out

# ---------------------------------------------------------------- figures
def figures(folder,tok,ctrl,seqs,d,pos):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,
                         'svg.hashsalt':'morsm01','axes.axisbelow':True})
    fd=folder/'figures';fd.mkdir(exist_ok=True);made=[]
    from matplotlib.collections import PathCollection
    def pts(ax):return sum(len(c.get_offsets()) for c in ax.collections if isinstance(c,PathCollection))  # scatter markers only
    def bars(ax):return sum(1 for p in ax.patches if np.isfinite(p.get_width()) and np.isfinite(p.get_height()) and p.get_width()*p.get_height()!=0)
    def expect(name,got,want):
        # Content check: a figure that silently draws nothing (e.g. an empty filter) must fail, not ship.
        if got!=want:raise AssertionError(f'{name}: {got} marks drawn, expected {want}')
    def save(fig,name):
        fig.tight_layout();fig.savefig(fd/(name+'.png'),dpi=160);fig.savefig(fd/(name+'.svg'),metadata={'Date':None});plt.close(fig);made.append(name)
    t=tok.sort_values(['family','language','style']);lab=t.id.str.replace('_',' ')
    fig,ax=plt.subplots(figsize=(8,9));y=np.arange(len(t))
    ax.barh(y,t.N,color=C1,label='conteúdo cru (N)',height=.7);ax.barh(y,t.template_overhead,left=t.N,color=C2,label='overhead do template',height=.7)
    ax.set_yticks(y,lab,fontsize=6);ax.invert_yaxis();ax.set_xlabel('tokens (chat renderizado)')
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2,frameon=False);expect('F01',bars(ax),int((t.N>0).sum()+(t.template_overhead>0).sum()));save(fig,FIGS[0][0])
    fig,ax=plt.subplots(figsize=(9,4));fams=sorted(t.family.unique());x=np.arange(len(fams));w=.2
    for i,(lg,st) in enumerate([('PT','concise'),('PT','detailed'),('EN','concise'),('EN','detailed')]):
        v=t[(t.language==lg)&(t['style']==st)].set_index('family').N.reindex(fams)
        ax.bar(x+(i-1.5)*w,v,w*.92,color=[C1,C1,C2,C2][i],alpha=[1,.55,1,.55][i],label=f'{lg} {st}')
    ax.set_xticks(x,fams);ax.set_ylabel('tokens crus N');ax.legend(ncol=4,frameon=False,fontsize=8,loc='lower center',bbox_to_anchor=(.5,1.0))
    expect('F02',bars(ax),len(t));save(fig,FIGS[1][0])
    fig,axs=plt.subplots(1,2,figsize=(9,3.6))
    for ax,m,yl in [(axs[0],'tokens_per_byte','tokens por byte'),(axs[1],'characters_per_token','caracteres por token')]:
        for i,(lg,st) in enumerate([('PT','concise'),('PT','detailed'),('EN','concise'),('EN','detailed')]):
            v=t[(t.language==lg)&(t['style']==st)][m];ax.scatter(np.full(len(v),i)+np.linspace(-.15,.15,len(v)),v,s=18,color=C1 if lg=='PT' else C2)
            ax.hlines(v.median(),i-.3,i+.3,color='#191919',lw=1.5)
        ax.set_xticks(range(4),['PT conc.','PT det.','EN conc.','EN det.']);ax.set_ylabel(yl);expect('F03',pts(ax),len(t))
    save(fig,FIGS[2][0])
    fig,ax=plt.subplots(figsize=(6,4.2))
    for lg,c in [('PT',C1),('EN',C2)]:
        for st,mk in [('concise','o'),('detailed','s')]:
            v=t[(t.language==lg)&(t['style']==st)];ax.scatter(v.N,v.H0,color=c,marker=mk,s=26,label=f'{lg} {st}',edgecolor='white',linewidth=.6)
    nn=np.linspace(t.N.min(),t.N.max(),100);ax.plot(nn,np.log2(nn),color='#666666',lw=1,ls='--',label='log2 N (máximo)')
    ax.set_xlabel('N (tokens crus)');ax.set_ylabel('H0 (bits)');ax.legend(frameon=False,fontsize=8);expect('F04',pts(ax),len(t));save(fig,FIGS[3][0])
    fig,axs=plt.subplots(2,3,figsize=(9,5.6))
    for j,k in enumerate((2,4,6)):
        for i,s in enumerate(('periodic','permuted')):
            x=seqs[f'C{k}_{s}'];m=np.zeros((k,k))
            for a,b in zip(x[:-1],x[1:]):m[a,b]+=1
            ax=axs[i,j];im=ax.imshow(m,cmap='Blues',vmin=0);ax.set_title(f'K={k} {s}',fontsize=9);ax.grid(False);ax.set_xticks(range(k));ax.set_yticks(range(k))
            ax.set_xlabel('símbolo seguinte');ax.set_ylabel('símbolo atual');fig.colorbar(im,ax=ax,fraction=.046,label='contagem')
    save(fig,FIGS[4][0])
    fig,axs=plt.subplots(1,2,figsize=(9,3.6),sharey=True);c=ctrl
    for ax,m in [(axs[0],'H0'),(axs[1],'Hcond')]:
        sts=['periodic','permuted','repeated','diverse'];x=np.arange(3);w=.2
        for i,s in enumerate(sts):
            v=c[c.structure==s].set_index('K_design')[m].reindex([2,4,6]);ax.bar(x+(i-1.5)*w,v,w*.92,color=[C1,C2,C3,'#666666'][i],label=s)
        ax.set_xticks(x,['K=2','K=4','K=6']);ax.set_ylabel(m+' (bits)')
    axs[1].legend(*axs[0].get_legend_handles_labels(),loc='upper left',ncol=2,frameon=False,fontsize=8)
    axs[1].text(.5,.6,'Hcond = 0 em periodic, repeated e diverse (sem barra)',transform=axs[1].transAxes,ha='center',va='center',fontsize=7,color='#666666')
    expect('F06',bars(axs[0]),9);save(fig,FIGS[5][0])  # repeated has H0 = 0: 3 structures x 3 K drawn
    if len(pos):
        p1=pos[pos.position==1].sort_values('run_id');fig,ax=plt.subplots(figsize=(9,6));y=np.arange(len(p1))
        for i,r in enumerate(p1.itertuples()):
            left=0
            for j,pv in enumerate(r.top_probs):ax.barh(i,pv,left=left,color=C1 if r.top_ids[j]!=r.target_id else C2,height=.7,edgecolor='white',linewidth=1);left+=pv
            ax.barh(i,r.remaining_mass,left=left,color='#cccccc',height=.7,edgecolor='white',linewidth=1)
            ax.text(1.01,i,f'p(alvo)={r.p_target:.2g}; rank {r.rank}',va='center',fontsize=6,transform=ax.get_yaxis_transform())
        ax.set_yticks(y,p1.run_id.str.replace('_',' '),fontsize=6);ax.invert_yaxis();ax.set_xlim(0,1);ax.set_xlabel('probabilidade (top-5 empilhado; cinza = massa restante; laranja = alvo no top-5)')
        expect('F07',len(ax.texts),len(d));save(fig,FIGS[6][0])
        fig,axs=plt.subplots(1,2,figsize=(9,3.8))
        for rid,g in pos.groupby('run_id'):
            c=C1 if '_PT_' in rid else C2;ls='-' if rid.endswith('concise') else '--'
            axs[0].plot(g.position,g.H_pred,color=c,ls=ls,lw=1,marker='o',ms=3);axs[1].plot(g.position,g.surprisal,color=c,ls=ls,lw=1,marker='o',ms=3)
        axs[0].set_ylabel('H_pred (bits, cabeça completa)');axs[1].set_ylabel('surpresa S (bits)')
        for ax in axs:ax.set_xlabel('posição-alvo')
        from matplotlib.lines import Line2D
        axs[1].legend([Line2D([],[],color=C1),Line2D([],[],color=C2),Line2D([],[],color='k'),Line2D([],[],color='k',ls='--')],['PT','EN','conciso','detalhado'],frameon=False,fontsize=8)
        expect('F08',len(axs[0].lines)+len(axs[1].lines),2*len(d));save(fig,FIGS[7][0])
    if len(d):
        fig,axs=plt.subplots(1,2,figsize=(9,4))
        for (fam,lg),g in d.groupby(['family','language']):
            g=g.set_index('style');
            if {'concise','detailed'}<=set(g.index):axs[0].plot([0,1],[g.loc['concise','CE'],g.loc['detailed','CE']],color=C1 if lg=='PT' else C2,marker='o',ms=4,lw=1)
        for (fam,st),g in d.groupby(['family','style']):
            g=g.set_index('language')
            if {'PT','EN'}<=set(g.index):axs[1].plot([0,1],[g.loc['PT','CE'],g.loc['EN','CE']],color=C1 if st=='concise' else C2,marker='o',ms=4,lw=1)
        axs[0].set_xticks([0,1],['conciso','detalhado']);axs[1].set_xticks([0,1],['PT','EN'])
        for ax in axs:ax.set_ylabel('CE (bits/token); PPL = 2^CE');ax.set_xlim(-.3,1.3)
        from matplotlib.lines import Line2D
        for ax,names in [(axs[0],['PT','EN']),(axs[1],['conciso','detalhado'])]:
            ax.legend([Line2D([],[],color=C1),Line2D([],[],color=C2)],names,frameon=False,fontsize=8,loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2)
        expect('F09',len(axs[0].lines)+len(axs[1].lines),len(d));save(fig,FIGS[8][0])
    return made

# ---------------------------------------------------------------- Markdown helpers
def fmt(v):
    if v is None:return 'ND'
    if isinstance(v,(bool,np.bool_)):return str(bool(v))
    if isinstance(v,(float,np.floating)):
        if not np.isfinite(v):return 'ND'
        return f'{v:.6g}'
    if isinstance(v,(list,tuple)):return json.dumps(v,ensure_ascii=False)
    return str(v).replace('|','\\|').replace('\n','<br>')
def md(d):
    if d is None or len(d)==0:return '_Sem dados._'
    return '\n'.join(['| '+' | '.join(map(str,d.columns))+' |','| '+' | '.join(['---']*len(d.columns))+' |']+
                     ['| '+' | '.join(fmt(v) for v in r)+' |' for r in d.itertuples(index=False,name=None)])
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def jread(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def section_file(root,name):
    p=root/name;return p.read_text(encoding='utf-8').strip() if p.exists() else f'_{name} ausente._'

def attempts_table(folder):
    rows=[]
    for p in sorted((folder/'attempts').glob('*.json')):
        a=jread(p);rows.append(dict(file=p.name,run_id=a['run']['run_id'],status=a['status'],device=a.get('device'),
                                    error=(a.get('traceback') or '').strip().splitlines()[-1] if a.get('traceback') else None))
    return pd.DataFrame(rows)

def positions_frame(d):
    rows=[]
    for r in d.itertuples():
        for q in r.positions:
            tp=q['top_probs'];rows.append(dict(run_id=r.run_id,family=r.family,language=r.language,style=r.style,**q,
                                               pmax=tp[0],margin=tp[0]-tp[1]))  # MAT-02.3 p_(1) and M_t = p_(1)-p_(2), from the stored full-head top-5
    return pd.DataFrame(rows)

# ---------------------------------------------------------------- full report
def report(folder,records,planned,error,root):
    folder=Path(folder);root=Path(root);rep=folder/'analysis';rep.mkdir(exist_ok=True)
    corpus=jread(root/'data'/'corpus_01.json');tok=jread(folder/'tokenization.json') if (folder/'tokenization.json').exists() else []
    tk=pd.DataFrame(tok);d=pd.DataFrame(sorted(records,key=lambda r:r['run_id']));pos=positions_frame(d) if len(d) else pd.DataFrame()
    ctrl_rows,seqs=controls();ctrl=pd.DataFrame(ctrl_rows);ctrl['N_over_K2']=ctrl.N/ctrl.K**2
    if len(tk):tk['N_over_K2']=tk.N/tk.K**2   # MAT-02.2 support diagnostic, not a universal threshold
    expected=len(planned);complete=len(records)==expected and error is None
    att=attempts_table(folder) if (folder/'attempts').exists() else pd.DataFrame()
    prof=jread(folder/'profile.json') if (folder/'profile.json').exists() else {}
    # ---------- analyses
    M_TOK=['N','chat_tokens','bytes','words','K','H0','Hcond','MI','tokens_per_byte','characters_per_token']
    out={}
    if len(tk):
        out['tok_group']=by_group(tk,['language','style'],['N','chat_tokens','template_overhead','tokens_per_byte','characters_per_token','K','H0','Hcond','MI'])
        ps=paired(tk,'style','concise','detailed',['family','language'],M_TOK,'id');pl=paired(tk,'language','PT','EN',['family','style'],M_TOK,'id')
        out['tok_pairs']=pd.concat([ps,pl],ignore_index=True);out['tok_family']=family_level(out['tok_pairs'])
        out['H0_vs_N']=pd.DataFrame([dict(rho_spearman=tk[['N','H0']].corr(method='spearman').iloc[0,1],n=len(tk),
                                          H0_at_max_log2N=int((np.isclose(tk.H0,np.log2(tk.N))).sum()),support_limited=int(tk.Hcond_support_limited.sum()))])
    if len(d):
        M_CE=['CE','PPL','S_seq','bits_per_target_byte','H_pred_mean','p_EOS_after_reference']
        cs=paired(d,'style','concise','detailed',['family','language'],M_CE,'run_id');cl=paired(d,'language','PT','EN',['family','style'],M_CE,'run_id')
        out['ce_pairs']=pd.concat([cs,cl],ignore_index=True);out['ce_family']=family_level(out['ce_pairs'])
        out['ce_group']=by_group(d,['language','style'],['CE','PPL','H_pred_mean','bits_per_target_byte'])
        out['recompute']=recompute(folder,d,prof.get('eos',[]))
    hist=compare_history(root/'historico'/'01.md',tok,d,pos,corpus)
    blocks,budget=mixture_manifest(tok) if tok else ([],{})
    for k,v in out.items():v.to_csv(rep/(k+'.csv'),index=False)
    for k,v in hist.items():
        if isinstance(v,pd.DataFrame):v.to_csv(rep/('historical_'+k+'.csv'),index=False)
    ctrl.to_csv(rep/'controls.csv',index=False)
    if blocks:pd.DataFrame(blocks).to_csv(rep/'mixture_manifest.csv',index=False);(rep/'mixture_budget.json').write_text(json.dumps(budget,ensure_ascii=False,indent=2),encoding='utf-8')
    if len(pos):pos.to_csv(rep/'positions.csv',index=False)
    if len(d):d.drop(columns=['positions']).to_csv(rep/'probes.csv',index=False)
    made=figures(folder,tk,ctrl,seqs,d,pos) if len(tk) else []
    # ---------- integrity checks (binary)
    chk=[]
    def C(name,ok,detail=''):chk.append(dict(verificacao=name,estado='OK' if ok else 'FALHA',detalhe=detail))
    ident=prof.get('identity',{})
    C('Identidade tokenizer/modelo (cabeça 151936, 271 IDs não mapeados, EOS 151645/151643)',bool(ident.get('ok')),json.dumps({k:ident.get(k) for k in ('vocab_head','unmapped_count','eos')}))
    C('SHA-256 do chat template',prof.get('template_sha')=='cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f',str(prof.get('template_sha')))
    if len(tk):
        C('48 textos tokenizados',len(tk)==48,str(len(tk)));C('Roundtrip exato 48/48',bool(tk.roundtrip_exact.all()),f'{int(tk.roundtrip_exact.sum())}/48')
        C('IDs crus contíguos dentro do prompt renderizado',bool(tk.raw_ids_contiguous_in_chat.all()),f'{int(tk.raw_ids_contiguous_in_chat.sum())}/48')
        C('Nenhum ID não mapeado nos textos',int(tk.unmapped_in_raw.sum())==0,str(int(tk.unmapped_in_raw.sum())))
        from engine import entropy as _H
        idd=max(abs(r['Hcond']+r['MI']-_H(np.array(list(Counter(r['raw_ids'][1:]).values()))/(r['N']-1))) for r in tok if r['N']>1)
        C('Identidade Hcond + MI = H(B) nos N−1 pares (48 textos)',idd<1e-9,f'máx. desvio {idd:.3g} bits')
    C('12 controles; periódico e permutado com histogramas idênticos',len(ctrl)==12,'assert em controls()')
    if len(d):
        C(f'Probes válidos {len(d)}/{expected}',len(d)==expected,'');C('72 posições-alvo (benchmark histórico)',len(pos)==72,str(len(pos)))
        C('Tokenização conjunta = prefixo + alvo separado (todos)',bool(d.concat_matches_joint.all()),f'{int(d.concat_matches_joint.sum())}/{len(d)}')
        tl=prof.get('probe_tolerances',{});t1=tl.get('logsoftmax_bits',1e-4);t2=tl.get('causal_prob',1e-2)
        C(f'log-softmax numpy float64 vs torch: máx. ≤ {t1} bits',float(d.logsoftmax_max_delta_bits.max())<=t1,f'máx. observado {d.logsoftmax_max_delta_bits.max():.3g} bits')
        C(f'Causalidade do prefixo: máx. |Δp| ≤ {t2}',float(d.causal_prefix_max_delta_prob.max())<=t2,f'máx. observado {d.causal_prefix_max_delta_prob.max():.3g}')
        rc=out['recompute'];okr=bool(rc.logits_file.all()) and float(rc.abs_diff_CE.max())<1e-6
        C('Recomputação independente (scipy) de CE e H_pred a partir dos logits armazenados',okr,f'máx. |ΔCE| {rc.abs_diff_CE.max():.3g}; máx. |ΔH| {rc.abs_diff_Hpred_mean.max():.3g}')
        C('Sem intent órfão (toda tentativa iniciada terminou como completed ou failed)',len(att)==0 or not (att.status=='started').any(),'')
    if blocks:C('Manifesto de mistura: 48 blocos K obrigatórios, não elegíveis, B=0, proporções ND',all(budget['checks'].values()) and len(blocks)==48,'')
    C('Nove figuras PNG+SVG',len(made)==9 and all((folder/'figures'/(n+e)).exists() for n in made for e in ('.png','.svg')),f'{len(made)}/9')
    if 'ids' in hist:C('IDs idênticos ao histórico Colab (48 textos)',bool(hist['ids'].ids_identical.all()),f"{int(hist['ids'].ids_identical.sum())}/48")
    chk=pd.DataFrame(chk);chk.to_csv(rep/'integrity_checks.csv',index=False)
    failures=int((chk.estado=='FALHA').sum())
    recommendation='BLOQUEADO' if (not complete or failures) else 'PASS COM RESSALVAS'
    status='COMPUTACIONAL_COMPLETO' if complete and failures==0 else 'PARCIAL' if not complete else 'COMPLETO_COM_FALHAS_DE_VERIFICACAO'
    # ---------- Markdown
    T=[];A=T.append
    A('# MORSM-AI — Passo 01 | Relatório científico final (execução local)')
    A(f'**Campanha:** `{folder.parent.name}` · **Perfil:** `{folder.name}` · **Estado computacional:** **{status}** · **Revisão científica:** PENDENTE · **Versão da análise:** `{ANALYSIS_VERSION}` (step01.py SHA-256 `{sha(Path(__file__))}`)')
    if (folder/'source_hashes.json').exists() and jread(folder/'source_hashes.json').get('step01.py')!=sha(Path(__file__)):
        A('> Código de análise alterado após a campanha (ver CHANGELOG): o relatório foi regenerado por `run.py 01 --report-only` a partir das mesmas evidências brutas; o executor e as evidências não mudaram.')
    A('> Documento para revisão científica humana. Nenhum LLM foi usado para gerar este relatório: ele é produzido deterministicamente a partir das evidências brutas em `raw/`, `logits/` e `tokenization.json`. ND = não disponível ou indefinido. Controles sintéticos e observações reais do Qwen aparecem em seções separadas. Os relatórios em `historico/` (Colab) são referência descritiva e não entram em nenhuma estimativa.')
    A('## 1. Objetivo, hipóteses e protocolo')
    A('Investigar a representação em tokens, a entropia empírica marginal e condicional e a previsibilidade de continuações de referência fixas no Qwen2.5-Coder-1.5B-Instruct, e instrumentar (sem experimentar) o esquema de misturas. Não há geração livre neste passo.')
    A('| hipótese | H0 (nula, descritiva) | H1 |\n| --- | --- | --- |\n| H1 | representações equivalentes (idioma, estilo) têm o mesmo comprimento em tokens | diferem em comprimento |\n| H2 | H0 empírica detecta ordem | H0 é invariante à ordem; só Hcond/MI detectam estrutura sequencial |\n| H3 | entropia empírica do texto e entropia preditiva do modelo são intercambiáveis | são grandezas distintas |\n| H4 | o estilo não altera a previsibilidade da continuação de referência | o estilo altera CE, sem implicar qualidade |')
    A('Todas as hipóteses são avaliadas descritivamente; não há teste de significância nem decisão automática.')
    A('**Fatores e níveis:** família (12; 6 no teacher forcing: F01, F02, F04, F05, F07, F10), idioma (PT, EN), estilo (concise, detailed). **Unidade de comparação:** família; tokens e posições da mesma sequência não são réplicas independentes. **Respostas:** N, bytes, caracteres (code points), palavras, tokens do chat, overhead, K, H0, K_eff, H0/log2 K, Hcond, MI, n-gramas repetidos; CE, PPL, S_seq, bits por byte, H_pred, p(EOS) após a referência.')
    A(f'**Regra de palavras:** {WORD_RULE}. **Semente dos controles:** {CONTROL_SEED}. **Bootstrap descritivo:** {BOOT_B} reamostragens das famílias, semente {BOOT_SEED}, percentis 2,5 % e 97,5 %.')
    A('**Equações (bits):** H0 = −Σ p log2 p; K_eff = 2^H0; H0_norm = H0 / log2 K (K > 1); com os N − 1 pares adjacentes (A, B): H(B|A) = H(A,B) − H(A), I(A;B) = H(A) + H(B) − H(A,B); H_pred = −Σ_v p(v) log2 p(v) sobre a cabeça completa; S = −log2 p(alvo); CE = S_seq / n; S_seq = Σ S; PPL = 2^CE; bits por byte = S_seq / bytes UTF-8 da referência. Alinhamento causal: a linha de logits na posição len(prefixo) − 1 + j prediz o token-alvo j. Rank = 1 + #{i : ℓ_i > ℓ_alvo} (empates contam a favor do alvo). p_max = p_(1) e margem M = p_(1) − p_(2) na cabeça completa. EOS não faz parte da referência (rejeitado se presente); p(EOS) após a referência é relatada à parte. Mistura suplementar: x_i = m_i / B, B = Σ m_i > 0; B = 0 implica composição indefinida.')
    A('**Rastreabilidade com `MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md`:**\n\n'+md(pd.DataFrame([
        dict(codigo='MAT-01.1',equacao='N, L_b, L_c, L_w; D_b = N/L_b, D_c = L_c/N, D_w = N/L_w; T_in, O = T_in − N',implementacao='step01.tokenization',teste='roundtrip, contiguidade no chat, IDs = Colab (48/48)',unidade='tokens, bytes, code points, palavras'),
        dict(codigo='MAT-01.2',equacao='Δ_g = T_A − T_B; R_g = 100·(T_B − T_A)/T_B; média de razões ≠ razão de totais',implementacao='step01.paired, family_level',teste='test_paired_and_family_level',unidade='tokens; %'),
        dict(codigo='MAT-02.1',equacao='H0, K_eff = 2^H0, H_norm = H0/log2 K_obs (ND se K_obs ≤ 1)',implementacao='analysis_core.empirical',teste='test_entropy, test_empirical_extras, controles',unidade='bits/token'),
        dict(codigo='MAT-02.2',equacao='H(B|A) = H(A,B) − H(A); I = H(B) − H(B|A) nos N − 1 pares; r_a; N/K²; singleton',implementacao='analysis_core.empirical',teste='test_mi_identity; identidade Hcond + MI = H(B) nos 48 textos',unidade='bits'),
        dict(codigo='MAT-02.3',equacao='log p = ℓ − LSE(ℓ); H_pred na cabeça completa; p_max; M_t; rank',implementacao='engine.Backend.probe',teste='torch × numpy ≤ 1e−3 bits; recomputação scipy',unidade='bits; adimensional'),
        dict(codigo='MAT-02.4',equacao='s_t = −log2 P(v*_t | s, v*_<t); S_seq = Σ s_t; CE = S_seq/L; PPL = 2^CE; BPB = S_seq/L_b,alvo',implementacao='engine.Backend.probe',teste='test_probe_alignment_ce_ppl; causalidade ≤ 1e−2',unidade='bits/token; bits/byte')])))
    A('## 2. Rastreabilidade, hardware e perfil efetivo')
    fz=root/'protocol'/'FROZEN_01.json'
    if fz.exists():
        f=jread(fz);A(f"Protocolo congelado: `protocol/FROZEN_01.json` (SHA-256 `{sha(fz)}`), versão `{f.get('protocol_version')}`, pytest: código de saída {f.get('pytest',{}).get('exit_code')} — `{f.get('pytest',{}).get('summary')}`.")
    if (folder/'source_hashes.json').exists():A('Hashes de código e dados desta campanha: `source_hashes.json`.\n\n'+md(pd.DataFrame([dict(arquivo=k,sha256=v) for k,v in jread(folder/'source_hashes.json').items()])))
    if prof:
        pv={k:v for k,v in prof.items() if k!='unmapped'};pv['unmapped']=f"{len(prof.get('unmapped',[]))} IDs (lista completa em profile.json)"
        A('Perfil de inferência (`profile.json`):\n\n'+md(pd.DataFrame([dict(campo=k,valor=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in pv.items()])))
    env=root/'protocol'/'ENVIRONMENT.json'
    if env.exists():
        e=jread(env);hw=e.get('hardware',{})
        A('Hardware e ambiente (`protocol/ENVIRONMENT.json`):\n\n'+md(pd.DataFrame([dict(campo=k,valor=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in hw.items()])))
        if 'model_files' in e:A('Arquivos do modelo no cache local versus hashes históricos do Colab:\n\n'+md(pd.DataFrame(e['model_files'])))
    A(f"Dispositivo: perfil `{folder.name}`. Fallback para CPU só ocorre por indisponibilidade/OOM/erro genuíno de GPU, em diretório separado; perfis nunca são combinados.")
    A('## 3. Planejado, concluído, interrompido e rejeitado')
    st=att.status.value_counts().to_dict() if len(att) else {}
    A(md(pd.DataFrame([dict(item='probes de teacher forcing',planejado=expected,concluido_valido=len(d),tentativas_completed=st.get('completed',0),tentativas_failed=st.get('failed',0),intents_orfaos=st.get('started',0)),
                       dict(item='textos tokenizados',planejado=48,concluido_valido=len(tk),tentativas_completed=None,tentativas_failed=None,intents_orfaos=None),
                       dict(item='controles sintéticos',planejado=12,concluido_valido=len(ctrl),tentativas_completed=None,tentativas_failed=None,intents_orfaos=None)])))
    A('Bloqueio/traceback:\n\n```text\n'+(error or 'Nenhum')+'\n```')
    A('## 4. Testes de integridade')
    A(md(chk))
    A('## 5. E01-A — Tokenização real dos 48 textos (observação do tokenizer)')
    if len(tk):
        A('Estatísticas por idioma × estilo (descritivas; DP amostral, ND se n < 2; famílias não são amostra aleatória):\n\n'+md(out['tok_group']))
        A('Contrastes pareados resumidos por família (unidade = família; diff = nível a − nível b; pct = 100·(a − b)/b com denominador no nível b: `detailed` para estilo, `EN` para idioma; `R_mean_of_ratios` e `R_ratio_of_totals` seguem o MAT-01.2, R = 100·(T_b − T_a)/T_b, R > 0 = redução de a em relação a b, e são estimandos diferentes; IC bootstrap descritivo):\n\n'+md(out['tok_family']))
        A('Relação H0 × N (H0 cresce com N por construção do estimador plug-in; não é efeito causal do idioma/estilo):\n\n'+md(out['H0_vs_N']))
        A('Textos individuais:\n\n'+md(tk[['id','bytes','characters','words','N','chat_tokens','template_overhead','roundtrip_exact','raw_ids_contiguous_in_chat','tokens_per_byte','tokens_per_char','tokens_per_word','characters_per_token','K','H0','K_eff','H0_norm','Hcond','MI','n_transitions','unique_pairs','N_over_K2','singleton_context_fraction','Hcond_support_limited','repeated_2gram','repeated_3gram']]))
        A(f"Hcond plug-in com suporte limitado: {int(tk.Hcond_support_limited.sum())}/48 textos têm todos os contextos singleton (Hcond = 0 estrutural); fração média de contextos singleton = {tk.singleton_context_fraction.mean():.3f}. Hcond próximo de zero em textos curtos reflete suporte, não previsibilidade.")
    A('## 6. E01-B — Controles sintéticos (sequências de símbolos; não são inferências do Qwen)')
    A(md(ctrl[['sample_id','K_design','structure','N','K','H0','K_eff','H0_norm','Hcond','MI','n_transitions','unique_pairs','N_over_K2','singleton_context_fraction','Hcond_support_limited','repeated_2gram','repeated_3gram']]))
    A('## 7. E01-C — Teacher forcing de continuações fixas (pontuação, não sucesso funcional)')
    if len(d):
        A('Pontuações por texto (CE em bits/token; PPL adimensional; tempo da passagem conjunta em segundos):\n\n'+md(d[['run_id','family','language','style','prompt_tokens','target_tokens','target_bytes','CE','PPL','S_seq','bits_per_target_byte','H_pred_mean','p_EOS_after_reference','concat_matches_joint','logsoftmax_max_delta_bits','causal_prefix_max_delta_prob','seconds']]))
        A('Por idioma × estilo:\n\n'+md(out['ce_group']))
        A('Contrastes pareados de CE e afins resumidos por família (negativo em concise−detailed = alvo mais previsível com o texto conciso, não melhor desempenho):\n\n'+md(out['ce_family']))
        A('Pares individuais de CE:\n\n'+md(out['ce_pairs'][out['ce_pairs'].metric=='CE'].drop(columns=['metric'])))
        A('Recomputação independente a partir dos logits armazenados:\n\n'+md(out['recompute']))
    A('## 8. Manifesto de componentes de mistura (instrumentação, sem DOE)')
    if blocks:A(md(pd.DataFrame([dict(campo=k,valor=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in budget.items()])))
    A('## 9. Figuras')
    for i,(n,title) in enumerate(FIGS,1):
        if n in made:A(f'Figura {i} - {title}\n\n![Figura {i}](figures/{n}.png)\n\nFonte: elaborada a partir de `{folder.parent.name}/{folder.name}` (PNG e SVG em `figures/`).')
        else:A(f'Figura {i} - {title}: ND (sem dados).')
    A('As Figuras 1 a 4 descrevem a tokenização dos 48 textos; a Figura 5 mostra contagens de transição dos controles; a Figura 6 compara H0 e Hcond dos controles (H0 é idêntica entre periódico e permutado, Hcond não); a Figura 7 mostra a distribuição top-5 do primeiro token-alvo com a massa restante; a Figura 8 traz H_pred e surpresa por posição (cor = idioma, traço = estilo); a Figura 9 mostra a CE pareada; a PPL = 2^CE é transformação monotônica da mesma grandeza e não é plotada em eixo separado.')
    A('## 10. Comparação descritiva com o Colab histórico (lado a lado, sem concatenação)')
    for k,title in [('corpus','Corpus local versus tabela do relatório histórico'),('ids','IDs por texto'),('tokenization','Tokenização'),('probes','Probes'),('positions','Posições-alvo')]:
        v=hist.get(k)
        if isinstance(v,pd.DataFrame):
            A(f'**{title}.**')
            if k=='corpus':A(f'Textos idênticos: {int(v.text_identical.sum())}/{len(v)}; alvos idênticos: {int(v.target_identical.sum())}/{len(v)}.')
            elif k=='ids':A(f'IDs idênticos: {int(v.ids_identical.sum())}/{len(v)}.')
            elif k=='tokenization':A(f"chat_tokens idênticos: {int((v.hist_chat_tokens==v.local_chat_tokens).sum())}/{len(v)}; máx. |ΔH0| = {np.max(np.abs(v.hist_H0-v.local_H0)):.3g}; máx. |ΔHcond| = {np.max(np.abs(v.hist_Hcond-v.local_Hcond)):.3g}; palavras idênticas: {int((v.hist_words==v.local_words).sum())}/{len(v)}.")
            elif k=='probes':A(f"prompt_tokens idênticos: {int((v.hist_prompt_tokens==v.local_prompt_tokens).sum())}/{len(v)}; target_tokens idênticos: {int((v.hist_target_tokens==v.local_target_tokens).sum())}/{len(v)}; |ΔCE| mediana {np.median(np.abs(v.diff_CE)):.3g}, máx. {np.max(np.abs(v.diff_CE)):.3g} bits/token.\n\n"+md(v))
            elif k=='positions':A(f"Posições locais/históricas: {len(v)}/{hist.get('hist_positions_total')}; IDs-alvo idênticos: {int(v.target_id_identical.sum())}/{len(v)}; |ΔS| mediana {np.median(np.abs(v.diff_surprisal)):.3g}, máx. {np.max(np.abs(v.diff_surprisal)):.3g} bits.")
    for k in ('error_tokenization','error_probes'):
        if k in hist:A(f'Erro na extração histórica ({k}): `{hist[k]}`')
    A('Diferenças numéricas pequenas em CE/surpresa são esperadas entre GPUs (Tesla T4 no Colab; GPU local) e entre kernels FP16; os números históricos não foram forçados e não entram em nenhuma estimativa.')
    A('## 11. Interpretação preliminar das hipóteses (descritiva)')
    hp=[]
    if len(tk):
        sp=out['tok_pairs'][out['tok_pairs'].metric=='N'];hp.append(dict(hipotese='H1',evidencia=f"{int((sp['diff']!=0).sum())}/{len(sp)} pares (estilo e idioma) com N diferente",parecer='diferença descritiva de comprimento; equivalência semântica das traduções pendente de revisão humana'))
    c2=ctrl.set_index('sample_id');pairs=[(f'C{k}_periodic',f'C{k}_permuted') for k in (2,4,6)]
    hp.append(dict(hipotese='H2',evidencia=f"H0 igual nos 3 pares: {all(np.isclose(c2.loc[a,'H0'],c2.loc[b,'H0']) for a,b in pairs)}; Hcond difere: {all(not np.isclose(c2.loc[a,'Hcond'],c2.loc[b,'Hcond']) for a,b in pairs)}",parecer='compatível nos controles; não generaliza para linguagem'))
    hp.append(dict(hipotese='H3',evidencia=f'{len(tk)} textos com entropia empírica; {len(d)} alvos com entropia preditiva',parecer='definições, suportes e unidades distintos; não converter uma na outra nem em utilidade'))
    if len(d):
        cp=out['ce_pairs'][(out['ce_pairs'].metric=='CE')&(out['ce_pairs'].contrast=='concise-detailed')]
        hp.append(dict(hipotese='H4',evidencia=f"{len(cp)} pares família×idioma; concise−detailed negativo em {int((cp['diff']<0).sum())}, positivo em {int((cp['diff']>0).sum())}",parecer='exploratório; heterogêneo entre famílias; não avalia qualidade funcional'))
    A(md(pd.DataFrame(hp)))
    A('## 12. Decisões metodológicas\n\n'+section_file(root,'DECISIONS.md'))
    A('## 13. Limitações e possíveis falhas\n\n'+section_file(root,'LIMITATIONS.md'))
    A('## 14. Pendências e recomendação ao avaliador')
    A('- Revisão humana da equivalência semântica das 48 variantes (traduções e restrições de saída); o campo `semantic_review_status` permanece `human_review_pending`.\n- Confirmar se as diferenças de CE se repetem entre famílias sem tratar tokens como réplicas.\n- Não inferir ganho funcional, eficiência de agente ou composição ótima neste passo.\n- O Passo 01-B só começa após decisão registrada em `decisions/01.md` com o hash deste relatório.')
    A(f'**Recomendação proposta:** **{recommendation}** ({failures} verificação(ões) em FALHA; estado {status}). A decisão é do avaliador humano.')
    A('**Perguntas ao avaliador:** (1) Quais resultados são reais, sintéticos ou incompletos? (2) As identidades matemáticas, o alinhamento causal e as unidades estão corretos? (3) Quais hipóteses são sustentadas, refutadas ou inconclusivas? (4) Há teto, confundimento (por exemplo, comprimento × idioma), dependência ou problema de medição? (5) É preciso repetir, ampliar ou alterar o desenho? (6) Avançar ao 01-B, complementar, corrigir ou interromper? (7) O que pode entrar no artigo?')
    A('## 15. Registros individuais')
    if len(pos):A('Evidência por posição-alvo:\n\n'+md(pos[['run_id','position','target_id','token_piece','p_target','surprisal','H_pred','rank','pmax','margin','top_ids','top_pieces','top_probs','remaining_mass','unmapped_mass']]))
    if len(tk):A('IDs e pieces por texto:\n\n'+md(tk[['id','raw_ids','pieces','roundtrip_exact']]))
    if blocks:A('Manifesto de blocos:\n\n'+md(pd.DataFrame(blocks)))
    A('Tentativas (`attempts/`):\n\n'+md(att))
    A('## 16. Inventário de evidências (SHA-256)')
    inv=[dict(arquivo=str(p.relative_to(folder)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(folder.rglob('*')) if p.is_file() and not p.name.startswith(('MORSM_AI_PASSO_','REPORT_FOR_REVIEW','EVIDENCIAS_')) and p.name!='.lock']
    A(md(pd.DataFrame(inv)))
    rp=folder/'MORSM_AI_PASSO_01_RELATORIO_FINAL.md';rp.write_text('\n\n'.join(T)+'\n',encoding='utf-8')
    review(folder,status,recommendation,chk,out,hist,tk,d,ctrl,error,rp)
    z=evidence_zip(folder,root)
    print('Relatório:',rp);print('ZIP:',z)
    return status,recommendation

def review(folder,status,recommendation,chk,out,hist,tk,d,ctrl,error,rp):
    T=[];A=T.append
    A('# REPORT_FOR_REVIEW — MORSM-AI Passo 01 (execução local)')
    A(f'**Estado computacional:** {status} · **Recomendação proposta:** {recommendation} · **Revisão científica:** PENDENTE')
    A(f'Relatório completo: `{rp.name}` (SHA-256 `{sha(rp)}`). Evidências: `EVIDENCIAS_PASSO_01_{folder.parent.name}_{folder.name}.zip`.')
    A('## O que foi feito\n48 textos tokenizados (12 famílias × PT/EN × conciso/detalhado), 12 controles sintéticos de símbolos e 24 pontuações de continuações fixas por teacher forcing no Qwen2.5-Coder-1.5B-Instruct (revisão `2e1fd397…`) local. Sem geração livre, sem API paga, sem Colab.')
    A('## Verificações\n'+md(chk))
    if len(tk):
        f=out['tok_family'];A('## Tokenização — contrastes por família (n = 12)\n'+md(f[f.metric.isin(['N','chat_tokens','H0','Hcond'])][['contrast','metric','n','mean','median','sd','boot95_lo','boot95_hi','pct_mean','n_neg','n_pos']]))
    if len(d):
        f=out['ce_family'];A('## Teacher forcing — CE por família (n = 6)\n'+md(f[f.metric.isin(['CE','bits_per_target_byte','H_pred_mean'])][['contrast','metric','n','mean','median','sd','boot95_lo','boot95_hi','n_neg','n_pos']]))
        A('Os contrastes de CE são heterogêneos entre famílias (ver sinais); o IC bootstrap é descritivo sobre 6 famílias escolhidas, não inferência populacional. CE mede previsibilidade de uma referência fixa, não sucesso funcional.')
    A('## Comparação com o Colab (descritiva)')
    L=[]
    if 'ids' in hist:L.append(f"IDs por texto idênticos: {int(hist['ids'].ids_identical.sum())}/{len(hist['ids'])}")
    if 'probes' in hist:v=hist['probes'];L.append(f"prompt_tokens idênticos {int((v.hist_prompt_tokens==v.local_prompt_tokens).sum())}/{len(v)}; |ΔCE| máx. {np.max(np.abs(v.diff_CE)):.3g} bits/token (mediana {np.median(np.abs(v.diff_CE)):.3g})")
    if 'positions' in hist:v=hist['positions'];L.append(f"posições {len(v)}/{hist.get('hist_positions_total')}; IDs-alvo idênticos {int(v.target_id_identical.sum())}/{len(v)}")
    A('\n'.join('- '+x for x in L) or '_ND_')
    A('## Bloqueio\n```text\n'+(error or 'Nenhum')+'\n```')
    A('## Limitações principais\n- Corpus e alvos reconstruídos do relatório Markdown histórico (não JSON bruto do notebook); verificação textual na seção 10 do relatório completo.\n- Equivalência semântica das traduções pendente de revisão humana.\n- Famílias e textos não são amostra aleatória; n = 12 (tokenização) e n = 6 (teacher forcing) por contraste; nenhum teste de hipótese.\n- CE de alvos curtos (1 a 7 tokens) é dominada pela primeira posição; teacher forcing não mede qualidade.\n- Hcond plug-in em textos curtos é limitado por suporte (contextos singleton).\n- Perfil GPU local (FP16) difere do Tesla T4 histórico; diferenças numéricas pequenas são esperadas.')
    A('## Perguntas ao avaliador\n1. As identidades e o alinhamento causal estão corretos?\n2. Quais hipóteses são sustentadas ou inconclusivas?\n3. Há confundimento comprimento × idioma/estilo que exija redesenho no 01-B?\n4. Decisão: avançar ao 01-B, complementar, corrigir ou interromper?')
    (folder/'REPORT_FOR_REVIEW.md').write_text('\n\n'.join(T)+'\n',encoding='utf-8')

def evidence_zip(folder,root):
    """Deterministic ZIP (fixed timestamps, sorted order). Never weights, cache or credentials."""
    z=folder/f'EVIDENCIAS_PASSO_01_{folder.parent.name}_{folder.name}.zip';files=[]
    for p in sorted(folder.rglob('*')):
        if p.is_file() and p!=z and p.name!='.lock':files.append((p,f'{folder.parent.name}/{folder.name}/'+str(p.relative_to(folder)).replace('\\','/')))
    for pat in ['*.py','CLAUDE.md','README.md','MORSM_AI_REFERENCIAL_MATEMATICO_*.md','PROTOCOL.md','CHANGELOG.md','DECISIONS.md','LIMITATIONS.md','requirements*.txt','prompts/*.md','protocol/*','data/corpus_01.json','data/source_manifest.json']:
        for p in sorted(root.glob(pat)):
            if p.is_file():files.append((p,'projeto/'+str(p.relative_to(root)).replace('\\','/')))
    tmp=z.with_suffix('.zip.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as f:
        for p,a in files:
            if any(s in a.lower() for s in ('.safetensors','huggingface','token.txt','.env')):continue
            i=zipfile.ZipInfo(a,date_time=(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;f.writestr(i,p.read_bytes())
    tmp.replace(z);return z
