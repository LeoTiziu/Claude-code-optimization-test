"""Passo 02-B — tabelas finais, figuras, relatório completo, REPORT_FOR_REVIEW e ZIP determinístico (sem LLM)."""
import json, zipfile
from pathlib import Path
import numpy as np, pandas as pd
import step02b as B, step02 as S2, oracle_02b as O
from step01 import md, sha, jread, attempts_table, C1, C2, C3, section_file
GREY='#8c8c8c';HIST='historico/02B.md'
ANALYSIS_NOTE=('02B-analysis-1.0.1 (pós-campanha, só análise; nenhuma evidência bruta, código de geração ou de avaliação alterado): (i) o intervalo de predição DerSimonian–Laird pré-registrado é marcado como degenerado (ND) quando alguma família tem variância intra nula — na 1.0.0 um piso de 1e−12 dava peso infinito a essa família e produzia intervalos absurdos (±2e−6 p.p.); '
             '(ii) acrescentado o intervalo de predição clássico t(G−1) para uma família nova, média ± t·DP·√(1 + 1/G), usado nas figuras e na comparação com as famílias externas; (iii) a comparação histórica do bloco de código passou a usar T_tot (na 1.0.0 comparava T_out local com tokens totais do Colab). As saídas da 1.0.0 estão preservadas em `superseded/analysis-1.0.0/`.')
FIGS={'G01_tokens_boxplot':'Tokens totais por tratamento (estilo, contrato e temperatura) nos 6 conjuntos de desenvolvimento',
      'G02_success_heatmap':'Taxa de sucesso estrito e normalizado por família e tratamento (desenvolvimento)',
      'G03_contrasts':'Contrastes fatoriais: média entre famílias com bootstrap por instância, famílias individuais e famílias externas',
      'G04_pareto':'Pareto discreto dos 8 tratamentos: média de tokens, 1 − taxa de sucesso e variância intra',
      'G05_style_by_family':'Efeito do estilo (detailed − concise) por família: desenvolvimento e famílias externas',
      'G06_cap_ladder':'Sensibilidade ao teto: truncamento e sucesso sob teto 48, 96 e 192, pareados por semente',
      'G07_spearman':'Correlação de Spearman entre características dos prompts distintos (desenvolvimento)',
      'G08_pca':'PCA exploratória dos prompts distintos: escores por família e cargas',
      'G09_brier':'Brier fora da amostra por modelo e esquema de validação (baselines A, B e C)',
      'G10_calibration':'Calibração do modelo C (pré-geração) por esquema de validação',
      'G11_code':'Bloco de código: sintaxe, estrutura, suporte e sucesso por função e tratamento',
      'G12_outcome_composition':'Composição dos resultados por família e estilo (inclui ND e famílias externas)',
      'G13_variance_components':'Componentes de variância (intra e entre famílias) por tratamento'}
TL=lambda k:f"{'c' if k[0]=='concise' else 'd'}|{k[1][:3]}|T{k[2]:g}"

def stats_section(folder):
    sd=Path(folder)/'analysis'/'stats';rows=[]
    for p in sorted(sd.glob('passo02b_*.json')) if sd.exists() else []:
        j=jread(p);rows.append(dict(analise=j['nome'].replace('passo02b_',''),modo=j['modo'],uso=j['uso'],veredito=j['veredito'],erros=j['n_erros'],avisos=j['n_avisos'],achados='; '.join(f"{a['severidade']} {a['codigo']}" for a in j['achados']) or '—',justificativa=((j.get('justificativa') or {}).get('texto') if isinstance(j.get('justificativa'),dict) else j.get('justificativa')) or '—'))
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ descriptive comparison with the Colab report (never pooled)
def hist_02b(root,d,treat_pres,code):
    import historical as H
    p=Path(root)/HIST;out={}
    if not p.exists():return out
    tabs=H.tables(p)
    def find(cols,n=None):
        for t in tabs:
            if set(cols)<=set(t.columns) and (n is None or len(t)==n):return t.copy()
    def num(t,cs):
        for c in cs:t[c]=pd.to_numeric(t[c].replace({'ND':None,'':None}),errors='coerce')
        return t
    h=find(['style','contract','temperature','mean_total','var_within','var_between','p_success','p_truncated'],8)
    if h is not None and len(treat_pres):
        h=num(h,['temperature','mean_total','var_within','var_between','p_success','p_truncated','successes','success_per_1000'])
        j=treat_pres.merge(h[['style','contract','temperature','mean_total','var_within','var_between','p_success','p_truncated','success_per_1000']].rename(columns={c:'colab_'+c for c in ['mean_total','var_within','var_between','p_success','p_truncated','success_per_1000']}),on=['style','contract','temperature'])
        out['treatments']=j[['style','contract','temperature','mean_tokens','colab_mean_total','V_intra_ddof0','colab_var_within','V_between','colab_var_between','strict_micro','colab_p_success','p_truncated','colab_p_truncated','E1000_strict','colab_success_per_1000']].rename(columns=dict(p_truncated='local_p_truncated',strict_micro='local_strict_micro'))
    h=find(['run_id','response','total_tokens','truncated'],780)
    if h is not None:
        h=num(h,['total_tokens','output_tokens']);m=d[d.block.isin(('pres','code'))][['run_id','response','total_tokens','output_tokens','truncated']].merge(h[['run_id','response','total_tokens','output_tokens','truncated']],on='run_id',suffixes=('','_colab'))
        un=lambda s:str(s).replace('<br>','\n').replace('\\','').strip()
        m['same_total_tokens']=m.total_tokens==m.total_tokens_colab;m['same_response_text']=[un(a)==un(b) for a,b in zip(m.response,m.response_colab)]
        out['runs']=m.drop(columns=['response','response_colab']);out['runs_summary']=pd.DataFrame([dict(execucoes_comuns=len(m),mesmos_tokens_totais=int(m.same_total_tokens.sum()),mesmo_texto_apos_remover_escapes=int(m.same_response_text.sum()),delta_medio_tokens=float((m.total_tokens-m.total_tokens_colab).mean()),delta_abs_max=float((m.total_tokens-m.total_tokens_colab).abs().max()))])
    h=find(['family','style','contract','n','syntax_rate','structure_rate','supported_rate','strict_rate'],12)
    if h is not None and len(code):
        h=num(h,['syntax_rate','structure_rate','supported_rate','strict_rate','mean_tokens']);out['code']=code[['family','style','contract','syntax_ok','structure_ok','supported','strict','T_tot']].merge(h[['family','style','contract','syntax_rate','structure_rate','supported_rate','strict_rate','mean_tokens']].rename(columns=lambda c:c if c in('family','style','contract') else 'colab_'+c),on=['family','style','contract'])
    return out

# ------------------------------------------------------------------ analysis driver
def analyze(d,folder,root,tasks):
    rep=Path(folder)/'analysis';t={}
    t['cells']=B.cell_table(d)
    for g in ('dev','pres','test'):t[f'treat_{g}']=B.treatment_table(d,g)
    t['family_dev']=B.family_table(d,'dev');t['family_test']=B.family_table(d,'test')
    for g in ('dev','pres','test'):
        t[f'fac_inst_{g}'],t[f'fac_fam_{g}'],t[f'fac_mac_{g}']=B.factorial_table(d,g)
    t['replication']=B.replication_table(t['fac_mac_dev'],t['fac_mac_test'])
    t['pareto'],t['pareto_summary'],t['pareto_all']=B.pareto_table(d,'dev')
    t['cap'],t['cap_summary'],t['cap_ladder']=B.cap_table(d);t['code']=B.code_table(d);t['nd']=B.nd_table(d)
    t['pca_ev'],t['pca_load'],t['pca_scores'],t['spearman'],t['text_frame']=B.pca_table(d,'dev');t['pca_ev_pres'],t['pca_load_pres'],_,_,_=B.pca_table(d,'pres')
    t['pred_folds'],t['pred_summary'],t['pred_verdict'],t['pred_reliability']=B.predictive_tables(d)
    t['oracle']=B.oracle_compare(d,tasks);t['nd_sample']=B.nd_review_sample(d)
    a=B.audit_02(root);t['audit02']=a if a is not None else pd.DataFrame()
    if len(t['audit02']):
        t['audit02_sens']=pd.concat([B.style_sensitivity(a,'old_success','old_normalized','avaliação original'),B.style_sensitivity(a,'new_success','new_normalized','reavaliação 02-B')],ignore_index=True)
    t['hist']=hist_02b(root,d,t['treat_pres'],t['code'])
    for k,v in t.items():
        if isinstance(v,pd.DataFrame):v.to_csv(rep/(('audit_02' if k=='audit02' else 'audit_02_sensitivity' if k=='audit02_sens' else k)+'.csv'),index=False)
        elif isinstance(v,dict):
            for kk,vv in v.items():vv.to_csv(rep/(f'historical_{kk}.csv'),index=False)
    return t

# ------------------------------------------------------------------ figures
def figures(folder,d,t):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.collections import PathCollection
    from matplotlib.lines import Line2D
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'svg.hashsalt':'morsm02b','axes.axisbelow':True})
    fd=Path(folder)/'figures';fd.mkdir(exist_ok=True);made=[]
    def pts(ax):return sum(len(c.get_offsets()) for c in ax.collections if isinstance(c,PathCollection))
    def expect(n,got,want):
        if got!=want:raise AssertionError(f'{n}: {got} marks drawn, expected {want}')
    def save(fig,name):
        fig.tight_layout();fig.savefig(fd/(name+'.png'),dpi=160);fig.savefig(fd/(name+'.svg'),metadata={'Date':None});plt.close(fig);made.append(name)
    dev=B.of(d,'dev');tr=t['treat_dev'];keys=[tuple(r) for r in tr[B.TREAT_KEYS].itertuples(index=False,name=None)];labs=[TL(k) for k in keys];sc={'concise':C1,'detailed':C2}
    # G01
    fig,ax=plt.subplots(figsize=(8,4.2));data=[dev[(dev['style']==k[0])&(dev.contract==k[1])&(dev.temperature==k[2])].total_tokens.to_numpy() for k in keys]
    bp=ax.boxplot(data,patch_artist=True,widths=.6,medianprops=dict(color='#333333'),flierprops=dict(marker='o',markersize=2.5,markerfacecolor=GREY,markeredgecolor='none',alpha=.5))
    for b,k in zip(bp['boxes'],keys):b.set_facecolor(sc[k[0]]);b.set_alpha(.55);b.set_edgecolor('#333333')
    expect('G01',len(bp['boxes']),len(keys));ax.set_xticks(range(1,len(keys)+1));ax.set_xticklabels(labs,rotation=30,ha='right');ax.set_ylabel('tokens totais por geração');ax.legend([Line2D([],[],color=C1,lw=6,alpha=.6),Line2D([],[],color=C2,lw=6,alpha=.6)],['concise','detailed'],frameon=False);save(fig,'G01_tokens_boxplot')
    # G02
    fams=sorted(dev.family.unique());fig,axs=plt.subplots(1,2,figsize=(11,3.8),sharey=True)
    for ax,(col,ttl) in zip(axs,(('success','estrito'),('normalized_success','normalizado'))):
        M=np.array([[dev[(dev.family==f)&(dev['style']==k[0])&(dev.contract==k[1])&(dev.temperature==k[2])][col].mean() for k in keys] for f in fams]);im=ax.imshow(M,vmin=0,vmax=1,cmap='Blues',aspect='auto')
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):ax.text(j,i,f'{M[i,j]:.2f}',ha='center',va='center',fontsize=7,color='white' if M[i,j]>.6 else '#222222')
        ax.set_xticks(range(len(keys)));ax.set_xticklabels(labs,rotation=45,ha='right');ax.set_yticks(range(len(fams)));ax.set_yticklabels(fams);ax.set_title(f'sucesso {ttl}',fontsize=9);ax.grid(False);expect('G02',len(ax.texts),len(fams)*len(keys))
    save(fig,'G02_success_heatmap')
    # G03
    mets=[('total_tokens','tokens totais'),('output_tokens','tokens de saída'),('normalized_success_pp','sucesso normalizado (p.p.)'),('truncated_pp','truncamento (p.p.)')];fig,axs=plt.subplots(1,4,figsize=(13,4.2));md_=t['fac_mac_dev'];ff=t['fac_fam_dev'];mt=t['fac_mac_test'];n_f=0
    for ax,(m,ttl) in zip(axs,mets):
        for i,term in enumerate(B.TERMS):
            y=len(B.TERMS)-1-i;r=md_[(md_.metric==m)&(md_.term==term)].iloc[0];fe=ff[(ff.metric==m)&(ff.term==term)].effect.to_numpy()
            if r.pred_t_lo is not None and not pd.isna(r.pred_t_lo):ax.hlines(y,r.pred_t_lo,r.pred_t_hi,color=GREY,lw=1,alpha=.7)
            ax.hlines(y,r.boot_lo,r.boot_hi,color=C1,lw=3);ax.scatter([r.mean_effect],[y],color=C1,s=34,edgecolor='white',linewidth=.6,zorder=4);ax.scatter(fe,np.full(len(fe),y+.18),color=GREY,s=10,alpha=.8,zorder=3);n_f+=len(fe)+1
            q=mt[(mt.metric==m)&(mt.term==term)]
            if len(q):ax.scatter(q.mean_effect,[y-.18],marker='D',facecolor='none',edgecolor=C2,s=26,linewidth=1.2,zorder=3);n_f+=1
        ax.axvline(0,color='#333333',lw=.8);ax.set_yticks(range(len(B.TERMS)));ax.set_yticklabels(B.TERMS[::-1]);ax.set_title(ttl,fontsize=9)
    expect('G03',sum(pts(a) for a in axs),n_f);fig.legend([Line2D([],[],color=C1,lw=3),Line2D([],[],color=GREY,lw=1),Line2D([],[],color=GREY,marker='o',lw=0,markersize=3),Line2D([],[],color=C2,marker='D',markerfacecolor='none',lw=0)],['média entre famílias (bootstrap por instância)','intervalo de predição t(G−1) (família nova)','famílias de desenvolvimento','famílias externas (média)'],loc='lower center',ncol=4,frameon=False);fig.tight_layout(rect=(0,.08,1,1));fig.savefig(fd/'G03_contrasts.png',dpi=160);fig.savefig(fd/'G03_contrasts.svg',metadata={'Date':None});plt.close(fig);made.append('G03_contrasts')
    # G04
    pr=t['pareto'];fig,axs=plt.subplots(1,2,figsize=(11,4.2));ps=t['pareto_summary']
    for ax,s in zip(axs,('estrito','normalizado')):
        g=pr[pr.success==s]
        for r in g.itertuples():
            ax.scatter(r.mean_tokens,r.one_minus_p,s=30+r.variance*1.2,color=C3 if r.non_dominated else GREY,alpha=.85,edgecolor='white',linewidth=.6);ax.annotate(r.treatment,(r.mean_tokens,r.one_minus_p),fontsize=7,xytext=(4,3),textcoords='offset points')
        expect('G04',pts(ax),len(g));ax.set_xlabel('média de tokens totais');ax.set_ylabel('1 − taxa de sucesso '+s);ax.set_title(f'não dominados (verde): {int(g.non_dominated.sum())} de {len(g)}',fontsize=9)
    save(fig,'G04_pareto')
    # G05
    fig,axs=plt.subplots(1,2,figsize=(11,3.8));fo=pd.concat([t['fac_fam_dev'],t['fac_fam_test']]);nm=0
    for ax,(m,ttl) in zip(axs,(('output_tokens','tokens de saída'),('normalized_success_pp','sucesso normalizado (p.p.)'))):
        g=fo[(fo.metric==m)&(fo.term=='S')].reset_index(drop=True)
        for i,r in enumerate(g.itertuples()):
            c=C1 if r.group=='dev' else C2;ax.hlines(i,r.boot_lo,r.boot_hi,color=c,lw=2);ax.scatter([r.effect],[i],color=c,s=28,edgecolor='white',zorder=3);nm+=1
        ax.axvline(0,color='#333333',lw=.8);ax.set_yticks(range(len(g)));ax.set_yticklabels(g.family);ax.set_xlabel('efeito do estilo: detailed − concise ('+ttl+')')
    expect('G05',sum(pts(a) for a in axs),nm);fig.legend([Line2D([],[],color=C1,marker='o',lw=2),Line2D([],[],color=C2,marker='o',lw=2)],['desenvolvimento','externas'],loc='upper center',ncol=2,frameon=False);fig.tight_layout(rect=(0,0,1,.93));fig.savefig(fd/'G05_style_by_family.png',dpi=160);fig.savefig(fd/'G05_style_by_family.svg',metadata={'Date':None});plt.close(fig);made.append('G05_style_by_family')
    # G06
    cs=t['cap_summary'];lad=t['cap_ladder']
    if len(cs):
        fig,axs=plt.subplots(1,3,figsize=(12.5,3.8))
        for s in ('concise','detailed'):
            g=cs[cs['style']==s].sort_values('cap');xp=g.cap.map({48:0,96:1,192:2});axs[0].plot(xp,100*g.p_truncated,color=sc[s],lw=1.2);axs[0].scatter(xp,100*g.p_truncated,color=sc[s],s=30,edgecolor='white',zorder=3,label=s);axs[1].plot(xp,100*g.normalized,color=sc[s],lw=1.2);axs[1].scatter(xp,100*g.normalized,color=sc[s],s=30,edgecolor='white',zorder=3)
        for a,yl in ((axs[0],'truncamento (%)'),(axs[1],'sucesso normalizado (%)')):a.set_xticks([0,1,2]);a.set_xticklabels(['48','96','192']);a.set_xlabel('teto de tokens gerados (razão 2 entre níveis)');a.set_ylabel(yl)
        expect('G06a',pts(axs[0]),len(cs));expect('G06b',pts(axs[1]),len(cs));axs[0].legend(frameon=False)
        L=lad.groupby(['style','ladder']).size().unstack(fill_value=0);order=['EOS ≤ 48','EOS em (48; 96]','EOS em (96; 192]','sem EOS até 192 (censura > 192)'];L=L.reindex(columns=order,fill_value=0);bot=np.zeros(len(L));cols=[C1,C3,C2,GREY]
        for o,c in zip(order,cols):axs[2].bar(range(len(L)),L[o].to_numpy(),bottom=bot,color=c,label=o,edgecolor='white',linewidth=.6);bot+=L[o].to_numpy()
        axs[2].set_xticks(range(len(L)));axs[2].set_xticklabels(L.index);axs[2].set_ylabel('execuções pareadas');axs[2].legend(frameon=False,fontsize=7,loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2);expect('G06c',int(bot.sum()),int(lad.shape[0]))
        save(fig,'G06_cap_ladder')
    # G07
    rho=t['spearman'];v=rho.variable.tolist();M=rho[v].to_numpy(float);fig,ax=plt.subplots(figsize=(6.4,5.4));im=ax.imshow(M,vmin=-1,vmax=1,cmap='RdBu_r');ax.grid(False)
    for i in range(len(v)):
        for j in range(len(v)):ax.text(j,i,'ND' if np.isnan(M[i,j]) else f'{M[i,j]:.2f}',ha='center',va='center',fontsize=7)
    ax.set_xticks(range(len(v)));ax.set_xticklabels(v,rotation=45,ha='right');ax.set_yticks(range(len(v)));ax.set_yticklabels(v);fig.colorbar(im,ax=ax,shrink=.8);expect('G07',len(ax.texts),len(v)**2);save(fig,'G07_spearman')
    # G08
    sc_=t['pca_scores'];ld=t['pca_load'];ev=t['pca_ev'];fig,ax=plt.subplots(figsize=(6.6,5.4));fcol=dict(zip(sorted(sc_.family.unique()),['#257de0','#f47230','#00b894','#8e44ad','#c0392b','#7f8c8d']))
    for f,g in sc_.groupby('family'):ax.scatter(g.PC1,g.PC2,color=fcol[f],s=14,alpha=.75,edgecolor='none',label=f)
    expect('G08',pts(ax),len(sc_));k=float(np.abs(sc_[['PC1','PC2']].to_numpy()).max()/max(1e-9,np.abs(ld[['PC1','PC2']].to_numpy()).max())*.8)
    for r in ld.itertuples():ax.annotate('',xy=(r.PC1*k,r.PC2*k),xytext=(0,0),arrowprops=dict(arrowstyle='->',color='#333333',lw=.8));ax.text(r.PC1*k,r.PC2*k,r.variable,fontsize=7)
    ax.set_xlabel(f'PC1 ({100*ev.explained.iloc[0]:.1f} %)');ax.set_ylabel(f'PC2 ({100*ev.explained.iloc[1]:.1f} %)');ax.legend(frameon=False,fontsize=7,ncol=2);save(fig,'G08_pca')
    # G09
    ps=t['pred_summary'];fig,axs=plt.subplots(1,3,figsize=(13,3.8),sharey=False);resp=B.PRED_RESPONSES;schemes=list(ps.scheme.unique());nb=0
    for ax,r in zip(axs,resp):
        for i,s in enumerate(schemes):
            g=ps[(ps.response==r)&(ps.scheme==s)].reset_index(drop=True)
            for j,row in enumerate(g.itertuples()):ax.bar(i+(j-1)*.26,row.Brier_pooled,width=.24,color=[GREY,C1,C2][j],edgecolor='white',linewidth=.6);nb+=1
        ax.set_xticks(range(len(schemes)));ax.set_xticklabels([s.split(' (')[0] for s in schemes],rotation=15);ax.set_title(r,fontsize=9);ax.set_ylabel('Brier agrupado')
    expect('G09',sum(len(a.patches) for a in axs),nb);fig.legend([plt.Rectangle((0,0),1,1,color=c) for c in (GREY,C1,C2)],['A prevalência','B operacional','C + pré-geração'],loc='upper center',ncol=3,frameon=False);fig.tight_layout(rect=(0,0,1,.92));fig.savefig(fd/'G09_brier.png',dpi=160);fig.savefig(fd/'G09_brier.svg',metadata={'Date':None});plt.close(fig);made.append('G09_brier')
    # G10
    rl=t['pred_reliability']
    if len(rl):
        fig,axs=plt.subplots(1,2,figsize=(9.6,4.2));nb=0
        for ax,r in zip(axs,('success','normalized_success')):
            ax.plot([0,1],[0,1],color=GREY,ls='--',lw=1)
            for s,c in zip(schemes,(C1,C2,C3)):
                g=rl[(rl.response==r)&(rl.scheme==s)]
                if len(g):ax.plot(g.mean_pred,g.obs_rate,color=c,lw=1);ax.scatter(g.mean_pred,g.obs_rate,color=c,s=22,edgecolor='white',label=s.split(' (')[0]);nb+=len(g)
            ax.set_xlabel('probabilidade prevista (decis)');ax.set_ylabel('taxa observada');ax.set_title(r,fontsize=9);ax.set_xlim(-.02,1.02);ax.set_ylim(-.02,1.02)
        expect('G10',sum(pts(a) for a in axs),nb)
        if axs[0].get_legend_handles_labels()[0]:axs[0].legend(frameon=False,fontsize=7)
        save(fig,'G10_calibration')
    # G11
    cd=t['code']
    if len(cd):
        fig,ax=plt.subplots(figsize=(10,3.8));x=np.arange(len(cd));w=.2
        for j,(c,lab,col) in enumerate((('syntax_ok','sintaxe',GREY),('structure_ok','estrutura',C1),('supported','suportada',C3),('strict','sucesso estrito',C2))):ax.bar(x+(j-1.5)*w,cd[c],width=w,label=lab,color=col,edgecolor='white',linewidth=.5)
        ax.set_xticks(x);ax.set_xticklabels([f"{r.family.replace('C_','')}|{r.style[0]}|{r.contract[:3]}" for r in cd.itertuples()],rotation=45,ha='right');ax.set_ylabel('proporção');ax.set_ylim(0,1.08);ax.legend(frameon=False,ncol=4,loc='upper center');expect('G11',len(ax.patches),4*len(cd));save(fig,'G11_code')
    # G12
    m=d[d.block.isin(('pres','dev_new','ext_test'))];g=m.groupby(['family','style']).outcome.value_counts(normalize=True).unstack(fill_value=0).reindex(columns=S2.OUTCOME_CLASSES,fill_value=0);fig,ax=plt.subplots(figsize=(11,4));bot=np.zeros(len(g));colors=['#1b7f5c',C3,C1,'#c0392b',GREY,C2]
    for o,c in zip(S2.OUTCOME_CLASSES,colors):ax.bar(range(len(g)),g[o].to_numpy(),bottom=bot,color=c,label=o,edgecolor='white',linewidth=.4);bot+=g[o].to_numpy()
    ax.set_xticks(range(len(g)));ax.set_xticklabels([f'{a}|{b[0]}' for a,b in g.index],rotation=60,ha='right');ax.set_ylabel('proporção das execuções');ax.legend(frameon=False,fontsize=7,ncol=3,loc='lower center',bbox_to_anchor=(.5,1.0))
    if not np.allclose(bot,1):raise AssertionError('G12: composition does not sum to 1')
    save(fig,'G12_outcome_composition')
    # G13
    fig,ax=plt.subplots(figsize=(8,4));vi=tr.V_intra_ddof0.to_numpy();vb=tr.V_between.to_numpy();ax.bar(range(len(tr)),vi,color=C1,label='V_intra',edgecolor='white',linewidth=.5);ax.bar(range(len(tr)),vb,bottom=vi,color=C2,label='V_entre famílias',edgecolor='white',linewidth=.5)
    ax.set_xticks(range(len(tr)));ax.set_xticklabels(labs,rotation=30,ha='right');ax.set_ylabel('variância dos tokens totais (tokens²)');ax.legend(frameon=False);expect('G13',len(ax.patches),2*len(tr));save(fig,'G13_variance_components')
    return made

# ------------------------------------------------------------------ discussion (data-driven; achado / interpretação / comparação / limitação)
def _eff(mac,term,metric,group='dev'):
    r=mac[(mac.term==term)&(mac.metric==metric)];return r.iloc[0] if len(r) else None
def discussion(d,t):
    dm=t['fac_mac_dev'];tm=t['fac_mac_test'];out=[]
    def ci(r,u=''):return f"{r.mean_effect:+.2f}{u} [{r.boot_lo:+.2f}; {r.boot_hi:+.2f}]" if r is not None else 'ND'
    S_in,S_out,S_tot=_eff(dm,'S','prompt_tokens'),_eff(dm,'S','output_tokens'),_eff(dm,'S','total_tokens');S_n=_eff(dm,'S','normalized_success_pp');S_st=_eff(dm,'S','success_pp');S_tr=_eff(dm,'S','truncated_pp')
    C_tot,C_out,C_n=_eff(dm,'C','total_tokens'),_eff(dm,'C','output_tokens'),_eff(dm,'C','normalized_success_pp');T_tot,T_n=_eff(dm,'T','total_tokens'),_eff(dm,'T','normalized_success_pp')
    ach=[f"**Estilo (detailed − concise), 6 famílias de desenvolvimento:** T_in {ci(S_in)}; T_out {ci(S_out)} (famílias com sinal + / −: {S_out.n_fam_pos}/{S_out.n_fam_neg}); T_tot {ci(S_tot)}; sucesso estrito {ci(S_st,' p.p.')}; normalizado {ci(S_n,' p.p.')} ({S_n.n_fam_pos}/{S_n.n_fam_neg}); truncamento {ci(S_tr,' p.p.')}. Intervalo = bootstrap por instância dentro de cada família, condicional às 6 famílias.",
         f"**Contrato (structured − plain):** T_tot {ci(C_tot)}; T_out {ci(C_out)}; normalizado {ci(C_n,' p.p.')}.",
         f"**Temperatura (0,9 − 0,3):** T_tot {ci(T_tot)}; normalizado {ci(T_n,' p.p.')}."]
    ex=dm[(dm.boot_lo>0)|(dm.boot_hi<0)];ach.append(f"Pares termo × resposta com intervalo bootstrap que exclui zero (desenvolvimento): {len(ex)} de {len(dm)}.")
    rp=t['replication'];ach.append(f"**Famílias externas (4 novas, 24 instâncias):** entre os {int(rp.dev_interval_excludes_zero.sum())} pares com intervalo de desenvolvimento que exclui zero, {int((rp.same_sign&rp.dev_interval_excludes_zero).sum())} mantêm o sinal nas famílias externas e {int(rp.test_inside_dev_prediction[rp.dev_interval_excludes_zero].fillna(False).sum())} caem dentro do intervalo de predição de desenvolvimento.")
    pv=t['pred_verdict'];ach.append('**Modelos preditivos (critério pré-registrado: Brier(C) ≤ Brier(B) − 0,01, Brier(C) < Brier(A) e AUC(C) ≥ AUC(B) + 0,02):** '+'; '.join(f"{r.scheme} / {r.response}: {'ATENDE' if r.pre_geracao_util else 'NÃO atende'}" for r in pv.itertuples())+'.')
    cs=t['cap_summary']
    if len(cs):ach.append('**Teto (pareado por semente):** truncamento por teto e estilo — '+'; '.join(f"{r.cap}/{r.style}: {100*r.p_truncated:.1f} %" for r in cs.sort_values(['cap','style']).itertuples())+'.')
    oc=t['oracle'];ach.append(f"**Oráculo independente × avaliador primário:** {int(oc.agree.sum())}/{len(oc)} execuções com a mesma classe; {int((~oc.agree).sum())} divergências (listadas em `analysis/oracle.csv`).")
    out.append('**Achados.**\n\n'+'\n'.join('- '+a for a in ach))
    inter=[f"- O efeito do estilo em T_out tem sinais divididos entre famílias ({S_out.n_fam_pos} positivas, {S_out.n_fam_neg} negativas; DP entre famílias {S_out.sd_family:.2f}); a média entre famílias não descreve uma família típica, e o intervalo de predição para uma família nova ({S_out.pred_t_lo:+.2f}; {S_out.pred_t_hi:+.2f}, t com {S_out.families-1} g.l.) é a medida de incerteza para tarefas fora da amostra; o efeito do estilo em sucesso normalizado tem intervalo de predição ({S_n.pred_t_lo:+.1f}; {S_n.pred_t_hi:+.1f}) p.p.",
           '- O estilo mistura conteúdo, comprimento e contrato: o detalhado aumenta T_in por construção e muda a redação da tarefa (o contrato de saída é o mesmo nos dois estilos); o fatorial não separa comprimento, clareza e formato (o desenho 02-B tem apenas dois níveis de cada). Nenhum efeito causal sobre "clareza" é afirmado.',
           '- O contrato estruturado acrescenta tokens de entrada fixos; seu efeito em T_out e em sucesso depende da família e deve ser lido com os contrastes por família (`fac_fam_dev.csv`).',
           '- Sucesso estrito e normalizado diferem por envoltórios Markdown integrais; a normalização não conserta conteúdo e não recupera truncamentos. A diferença entre as duas taxas mede conformidade de formato, não correção semântica.',
           '- Modelos com características pré-geração só são úteis se superarem os baselines nos três esquemas pelos critérios fixados antes da campanha; caso contrário, o resultado negativo é o resultado.']
    out.append('**Interpretação.**\n\n'+'\n'.join(inter))
    h=t['hist'];comp=[]
    if 'runs_summary' in h:r=h['runs_summary'].iloc[0];comp.append(f"- Execuções comuns com o 02-B do Colab ({int(r.execucoes_comuns)}; mesmas sementes do plano): {int(r.mesmos_tokens_totais)} com o mesmo T_tot; {int(r.mesmo_texto_apos_remover_escapes)} com o mesmo texto de resposta após remover escapes e `<br>`; diferença média de T_tot {r.delta_medio_tokens:+.2f}; |Δ| máx. {r.delta_abs_max:g}. As fontes históricas são Markdown reconstruído, não bytes originais; igualdade ou diferença reflete versões, hardware e arredondamento, não é exigida.")
    if 'treatments' in h:j=h['treatments'];comp.append(f"- Nos 8 tratamentos do bloco preservado, |Δ média de tokens| máx. = {float((j.mean_tokens-j.colab_mean_total).abs().max()):.2f}; taxa de sucesso estrito local − Colab entre {float((j.local_strict_micro-j.colab_p_success).min()):+.3f} e {float((j.local_strict_micro-j.colab_p_success).max()):+.3f}.")
    if len(t['audit02']):
        a=t['audit02'];comp.append(f"- Reavaliação do Passo 02 (480 principais): {int(a.changed.sum())} reclassificações pelo avaliador do 02-B; {int(a.oracle_disagrees.sum())} divergências do oráculo independente (pendentes de revisão humana).")
    out.append('**Comparação com o histórico e com o Passo 02.**\n\n'+('\n'.join(comp) if comp else '_Sem fonte histórica disponível._'))
    out.append('**Limitações.**\n\n- 6 famílias de desenvolvimento (9 instâncias cada) e 4 famílias externas (6 cada): os intervalos de predição para uma família nova têm poucos graus de liberdade (t com 5 e 3 g.l.) e são amplos por construção.\n- As famílias externas reutilizam os mesmos tipos de saída (e o mesmo avaliador) das famílias de desenvolvimento; é conteúdo de tarefa novo, não formato novo.\n- Instâncias novas escritas pelo mesmo autor dos oráculos; independência de código, não de pessoa.\n- Uma execução, um modelo (1,5 B), um perfil de hardware; reprodutibilidade por semente só neste perfil.\n- Truncamento censura o comprimento latente; o custo observado vale sob o teto declarado.\n- Top-k não foi testado (permanece fator candidato).')
    return '\n\n'.join(out)

# ------------------------------------------------------------------ report
CONFRONTO=[('1','Ler o plano existente, confrontar e não substituir o escopo','CUMPRIDO','`plan_02B.json` (780) e `corpus_02B.json` (84) preservados e executados como bloco `pres`/`code`; ampliações entram como blocos aditivos rotulados (`dev_new`, `ext_test`, `cap`); hashes conferidos no gate'),
 ('2','Preservar corpus, resultados e relatórios; registrar decisão com hash','CUMPRIDO','`decisions/02.md`; nenhuma evidência anterior alterada; auditoria do Passo 02 em arquivo separado (`audit_02.csv`)'),
 ('3','Auditar F01C, F10 e F08; F10 legado; variante com premissa igual; formas aceitas do F08','CUMPRIDO (auditoria automática); revisão humana PENDENTE','`manifest/contract_audit.csv` (324 tarefas): parâmetros recuperados do texto, alvo recalculado, pares de estilo e de contrato equivalentes; F10 do 02-B já traz a premissa nos dois estilos (o F10 do Passo 02 segue como diagnóstico legado); formas aceitas do F08 declaradas antes da geração'),
 ('4','Oráculos independentes, testes positivos/negativos, revisão de ND, reclassificação só em adendo','CUMPRIDO (código); revisão humana PENDENTE','`oracle_02b.py`; `manifest/oracle_fixtures.csv`; `analysis/oracle.csv`; `analysis/nd_sample.csv`; `audit_02.csv` com métricas antigas e novas lado a lado'),
 ('5','Congelar fatores, níveis, unidade experimental, critérios e divisão','CUMPRIDO','`PROTOCOL_02B.md` + `protocol/FROZEN_02B.json` antes do piloto'),
 ('6','Mais instâncias por família, famílias externas, separação por família/instância','CUMPRIDO (escopo declarado)','+6 instâncias por família (9 no total) e 4 famílias externas (24 instâncias) com 4 textos cada; divisão desenvolvimento/teste por família; validação agrupada por instância'),
 ('7','Sensibilidade estocástica ao teto pareada por semente e prefixo','CUMPRIDO','teto 48 e 192 pareados com a execução principal de teto 96 (mesma semente e mesmo prefixo)'),
 ('8','Efeitos por família, interações, incerteza condicional e entre tarefas; métodos para binário e contagens','CUMPRIDO','contrastes fatoriais por instância, bootstrap por instância, DerSimonian–Laird entre famílias com intervalo de predição; resposta binária em escala de probabilidade com Wilson; sem normalidade nem RSM'),
 ('9','Baselines (prevalência, operacional, + pré-geração), treino-apenas, métricas e critérios antes dos resultados','CUMPRIDO','LOFO, CV agrupada por instância e teste externo; AUC por família, AUC agrupada rotulada, Brier, log loss, calibração e cobertura; critérios em `PROTOCOL_02B.md`'),
 ('10','Temperatura/top-p candidatos; top-k separado; não interpolar k = 0','PARCIAL (decisão)','top-k NÃO testado: permanece fator candidato; k = 0 tratado como categoria desativada; nenhum número de candidatos interpolado'),
 ('11','GPU 8 GB, batch 1; CPU só se necessário; escrita fora da pasta sincronizada; exportação com hashes','CUMPRIDO','perfil conforme `profile.json` (device e GPU registrados); campanha escrita em diretório local não sincronizado e exportada com SHA-256 (`EXPORT_MANIFEST.json`)'),
 ('12','Piloto com gate antes da campanha; não avançar ao 02-C','CUMPRIDO','gate do piloto e gate final; encerramento no 02-B')]
def report(folder,records,planned,error,root):
    folder=Path(folder);root=Path(root);rep=folder/'analysis';rep.mkdir(exist_ok=True);rid=folder.parent.name
    prof=jread(folder/'profile.json') if (folder/'profile.json').exists() else {}
    tasks={t['id']:t for t in jread(root/'data'/'corpus_02B.json')+jread(root/'data'/'corpus_02B_x.json')}
    d=B.prepare(records);att=attempts_table(folder) if (folder/'attempts').exists() else pd.DataFrame();expected=len(planned);complete=len(d)==expected and error is None
    pilot_ids={r['run_id'] for r in planned if r['pilot']};pilot_only=(not complete) and len(d)>0 and set(d.run_id)=={r for r in pilot_ids}
    t={};made=[]
    if len(d):
        d.drop(columns=['positions','input_ids','output_ids','details','details_json','confirmation_details'],errors='ignore').to_csv(folder/'records.csv',index=False)   # name kept for the 02-C interface
        pos=pd.concat([pd.DataFrame([dict(run_id=r.run_id,block=r.block,**q) for q in r.positions]) for r in d.itertuples()],ignore_index=True)
        ps=pos.merge(d[['run_id','temperature']],on='run_id').groupby(['block','temperature','position']).agg(n=('run_id','size'),mean_H_raw=('H_raw','mean'),mean_H_policy=('H_policy','mean'),mean_S_policy=('S_policy','mean'),mean_support_eff32=('support_eff32','mean')).reset_index();ps.to_csv(rep/'positions_summary.csv',index=False)
        if complete:
            t=analyze(d,folder,root,tasks);made=figures(folder,d,t)
    lg,lc=S2.ledger(planned,folder,d) if len(d) else (pd.DataFrame(),dict(N_plan=expected,N_valid=0,N_failed=0,N_pending=expected,N_invalid=0))
    fz=jread(root/'protocol'/'FROZEN_02.json')['source_hashes'];fh={p:fz[p] for p in B.PRESERVED}
    chk=B.integrity_checks(folder,planned,d,prof,att,expected,fh,root)
    if complete:
        chk.append(dict(verificacao='Figuras PNG+SVG com contagem de marcas verificada',estado='OK' if len(made)>=len(FIGS)-1 else 'FALHA',detalhe=f'{len(made)}/{len(FIGS)}'))
        idn=float(t['treat_dev'].identity_error.max());chk.append(dict(verificacao='Identidade de variância total (ddof = 0): V_intra + V_entre = variância agrupada',estado='OK' if idn<1e-9 else 'FALHA',detalhe=f'erro máx. {idn:.3g}'))
        m=t['fac_mac_dev'];tot=m[m.metric=='total_tokens'].set_index('term').mean_effect;a_=m[m.metric=='prompt_tokens'].set_index('term').mean_effect;o_=m[m.metric=='output_tokens'].set_index('term').mean_effect;e=float(np.max(np.abs(tot-a_-o_)))
        chk.append(dict(verificacao='Efeito em T_tot = efeito em T_in + efeito em T_out (7 termos)',estado='OK' if e<1e-9 else 'FALHA',detalhe=f'erro máx. {e:.3g}'))
        from analysis_core import factorial as legacy
        dd=B.of(d,'dev');ok=True;err=0.
        for fam,g in dd.groupby('family'):
            f0=legacy(g,['style','contract','temperature'],['instance'],['total_tokens']);ins,E=B.instance_effects(g,'total_tokens')
            if len(f0)==0:ok=False;break
            nm={'style':'S','contract':'C','temperature':'T'};f0['t']=f0.term.map(lambda s:''.join(nm[x] for x in s.split('*')));x=f0.groupby('t').effect.mean();fam_eff=pd.Series(E.mean(0),index=B.TERMS);err=max(err,float((x.reindex(fam_eff.index)-fam_eff).abs().max()))
        chk.append(dict(verificacao='Contrastes: implementação do 02-B = analysis_core.factorial (efeito = 2·média Ȳ_c s_c)',estado='OK' if ok and err<1e-9 else 'FALHA',detalhe=f'erro máx. {err:.3g}'))
        bl=d.block.value_counts().to_dict();chk.append(dict(verificacao='Composição da campanha: 720 principais preservadas + 60 código + 1440 dev novas + 960 externas + 1440 teto',estado='OK' if bl=={'pres':720,'code':60,'dev_new':1440,'ext_test':960,'cap':1440} else 'FALHA',detalhe=json.dumps(bl)))
    chk=pd.DataFrame(chk);chk.to_csv(rep/'integrity_checks.csv',index=False);fails=int((chk.estado=='FALHA').sum());warns=int((chk.estado=='AVISO').sum())
    status='COMPUTACIONAL_COMPLETO' if complete and fails==0 else 'PARCIAL' if not complete else 'COMPLETO_COM_FALHAS_DE_VERIFICACAO'
    recommendation='BLOQUEADO' if (not complete or fails) else 'PASS COM RESSALVAS'
    T=[];A=T.append;prof_short={k:v for k,v in prof.items() if k!='unmapped'}
    A('# MORSM-AI — Passo 02-B | Estrutura e funcionalidade (relatório científico final, execução local)')
    A(f'**Campanha:** `{rid}` · **Perfil:** `{folder.name}` · **Protocolo:** `02B-local-1.0.0` · **Análise:** `{B.ANALYSIS_VERSION}` (step02b.py `{sha(Path(B.__file__))[:12]}`)')
    A(f'**Estado computacional:** **{status}**{" (somente piloto)" if pilot_only else ""} · **Adequação estatística:** ver §8 (veredito do analisador e ressalvas) · **Recomendação científica proposta:** **{recommendation}** · **Revisão científica humana:** PENDENTE')
    A('> Nota de versão da análise: '+ANALYSIS_NOTE)
    A('> Documento para revisão científica humana, gerado deterministicamente das evidências brutas, sem LLM. ND = não disponível ou indefinido (nunca zero). Os relatórios de `historico/` aparecem lado a lado e nunca entram em estimativas. Estado computacional, adequação estatística e recomendação científica são três julgamentos separados.')
    for n in ('02','01B'):
        q=root/'decisions'/(n+'.md')
        if q.exists():A(f'Decisão `decisions/{n}.md` SHA-256 `{sha(q)}`.')
    A('## 1. Objetivo, hipóteses e plano versus execução')
    A('- **Objetivo:** estimar, com instâncias independentes e famílias externas, o efeito de estilo (concise × detailed), contrato de saída (plain × structured) e temperatura (0,3 × 0,9) sobre tokens, variabilidade e qualidade funcional demonstrada, e testar se características pré-geração (H_raw_first, pmax, margem) predizem sucesso melhor que baselines simples.\n- **H0:** contrastes de S, C, T e interações são nulos em média entre famílias; as características pré-geração não melhoram a predição sobre o baseline operacional. **H1:** existe ao menos um contraste não nulo; o modelo C supera B pelos critérios pré-registrados.\n- **Unidade experimental:** a geração (texto × T × semente); a unidade de inferência dos contrastes é a **instância** (4 textos × 2 T × 5 sementes) dentro da família; a unidade de generalização é a **família**.\n- **Fatores:** estilo, contrato, temperatura (2 níveis cada; top-p = 1,0; top-k = 0). Respostas: T_in, T_out, T_tot, sucesso estrito, sucesso normalizado, truncamento, H_policy médio.')
    A('**Confronto com o parecer do Passo 02 (12 pré-condições):**\n\n'+md(pd.DataFrame(CONFRONTO,columns=['n','pré-condição','estado','como'])))
    st=att.status.value_counts().to_dict() if len(att) else {}
    pl=pd.DataFrame(planned);pl['block']=[B.block_of(r) for r in planned];vb=d.block.value_counts() if len(d) else pd.Series(dtype=int)
    A('**Planejado × concluído:**\n\n'+md(pd.DataFrame([dict(bloco=b,planejado=int((pl.block==b).sum()),concluido=int(vb.get(b,0))) for b in ['pres','code','dev_new','ext_test','cap']]+[dict(bloco='TOTAL',planejado=expected,concluido=len(d))]))+f"\n\nTentativas: completed {st.get('completed',0)}, failed {st.get('failed',0)}, órfãs {st.get('started',0)}. Contabilidade MAT-12: "+', '.join(f'{k} = {v}' for k,v in lc.items())+'.\n\nBloqueio/traceback:\n\n```text\n'+(error or 'Nenhum')+'\n```')
    A('## 2. Protocolo, rastreabilidade e hardware')
    fz2=root/'protocol'/'FROZEN_02B.json'
    if fz2.exists():f=jread(fz2);A(f"Protocolo congelado `protocol/FROZEN_02B.json` (SHA-256 `{sha(fz2)}`), versão `{f.get('protocol_version')}`; pytest: código {f.get('pytest',{}).get('exit_code')} — `{f.get('pytest',{}).get('summary')}`.")
    if prof_short:A(md(pd.DataFrame([dict(campo=k,valor=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in prof_short.items()])))
    A('**Critérios pré-registrados** (fixados em `PROTOCOL_02B.md` antes de qualquer geração do 02-B): ver §7.8.')
    A('## 3. Verificações de integridade\n\n'+md(chk)+f'\n\nGates: {fails} FALHA, {warns} AVISO. AVISO nunca bloqueia e é reportado; a reprodutibilidade por semente é verificada no mesmo perfil e não é promessa bit a bit entre versões ou hardware.')
    mf=folder/'manifest'
    if (mf/'contract_audit.csv').exists():
        a=pd.read_csv(mf/'contract_audit.csv');f=pd.read_csv(mf/'oracle_fixtures.csv')
        A('## 4. Auditoria de contratos e oráculos independentes (antes da geração)\n\n'+f"{int(a.ok.sum())}/{len(a)} tarefas aprovadas: o alvo declarado coincide com o oráculo recalculado a partir do texto renderizado; os textos concise/detailed e plain/structured da mesma instância carregam os mesmos parâmetros e a mesma tarefa; a cauda do contrato confere. Notas por família:\n\n"+md(a[a.note.fillna('')!=''].groupby('family').note.first().reset_index())+f"\n\nFixtures positivos/negativos do oráculo (um por tipo de resposta e família): {int(f.ok.sum())}/{len(f)} aprovados; {int(f.declared_divergence.sum())} divergência(s) declarada(s) (F08: expressão equivalente é ND para o avaliador primário congelado e 'semântica correta sem sucesso' para o oráculo).\n\n"+md(f[f.declared_divergence|(f.case.isin(['correto','errado']))]))
    if complete:
        A('## 5. Auditoria retrospectiva do Passo 02 (adendo versionado; sem nova inferência)')
        a=t['audit02']
        if len(a):
            A(f"As 480 gerações principais de `runs/local_v1_r2/02_cuda` foram reavaliadas (somente leitura) pelo avaliador do 02-B e pelo oráculo independente. Avaliação original e nova lado a lado em `analysis/audit_02.csv`. Reclassificações: **{int(a.changed.sum())}**; divergências do oráculo: {int(a.oracle_disagrees.sum())}; pendentes de revisão humana: {int(a.review_pending.sum())}.\n\n"+md(a.groupby(['old_outcome','new_outcome','oracle_outcome']).size().reset_index(name='n')))
            A('Sensibilidade pós-hoc do efeito de estilo (detailed − concise) no Passo 02, pesos de família iguais (não são exclusões do resultado primário):\n\n'+md(t['audit02_sens']))
        else:A('Campanha do Passo 02 não encontrada: auditoria não executada.')
        A('## 6. Resultados — blocos e células')
        c=t['cells'];A('### 6.1 Resumo por família e tratamento (desenvolvimento)\n\n'+md(t['family_dev'])+'\n\n### 6.2 Famílias externas\n\n'+md(t['family_test']))
        A('### 6.3 Tratamentos (8): micro, macro, variância e custo por sucesso\n\nPesos de família iguais (w = 1/6 em desenvolvimento; 1/4 nas externas). Variância ddof = 0 reproduz a identidade; ddof = 1 à parte. CPS = ΣT_tot/Σ sucessos (ND se Σ = 0). Wilson é descritivo e condicional.\n\n**Desenvolvimento (54 instâncias)**\n\n'+md(t['treat_dev'])+'\n\n**Bloco preservado (18 instâncias)**\n\n'+md(t['treat_pres'])+'\n\n**Famílias externas (24 instâncias)**\n\n'+md(t['treat_test']))
        A('Células instância × tratamento (n = 5 sementes; Wilson 95 %): `analysis/cells.csv` (432 linhas).')
        A('## 7. Resultados — contrastes, Pareto, teto, código, estrutura e predição')
        def mac(g,mets):
            x=t[f'fac_mac_{g}'];return md(x[x.metric.isin(mets)][['term','metric','families','mean_effect','boot_lo','boot_hi','sd_family','n_fam_pos','n_fam_neg','pred_t_lo','pred_t_hi','dl_degenerate','tau2','I2','pred_lo','pred_hi']])
        A('### 7.1 Contrastes fatoriais — desenvolvimento\n\nCodificação: S (concise −1, detailed +1), C (plain −1, structured +1), T (0,3 −1, 0,9 +1). Effect = 2·média_c(Ȳ_c s_c) por instância; média entre instâncias da família; média entre famílias (pesos iguais). Intervalo = bootstrap por instância dentro de cada família (B = 2000), **condicional às famílias escolhidas**. Incerteza entre famílias: intervalo de predição t(G − 1) para uma família nova (`pred_t_lo/hi`, pós-hoc 1.0.1) e o DerSimonian–Laird pré-registrado (τ², I², `pred_lo/hi`, t com G − 2 g.l.), marcado `dl_degenerate` = True e ND quando alguma família tem variância intra nula. Sucesso e truncamento em pontos percentuais. S inclui redação, comprimento e contrato.\n\n'+mac('dev',B.EFFECT_METRICS))
        A('### 7.2 Contrastes — famílias externas (4) e replicação descritiva\n\n'+mac('test',['total_tokens','output_tokens','normalized_success_pp','truncated_pp'])+'\n\nComparação dos contrastes de desenvolvimento com as famílias externas:\n\n'+md(t['replication'][t['replication'].metric.isin(['total_tokens','output_tokens','normalized_success_pp','truncated_pp'])]))
        A('Efeitos por família e por instância: `analysis/fac_fam_dev.csv`, `fac_inst_dev.csv` (e `_test`, `_pres`).')
        A('### 7.3 Pareto discreto dos 8 tratamentos (mínimo: média de tokens, V_intra, 1 − taxa de sucesso)\n\nPareto observado e discreto, condicionado às famílias; não é ótimo contínuo nem validação de robustez. Variantes: V_intra ddof 0 e 1, Var_total, exclusão de cada família, exclusão de F10 e F01C.\n\n'+md(t['pareto'])+'\n\nVariantes (de '+str(t['pareto_all'].variant.nunique())+') em que o tratamento é não dominado:\n\n'+md(t['pareto_summary']))
        A('### 7.4 Sensibilidade ao teto de geração (48, 96, 192), pareada por semente\n\nCada execução do bloco de teto repete a tarefa, T e semente da execução principal de teto 96; só muda max_new_tokens. Sob orçamento fixo, o custo e o sucesso são medidos **sob** esse orçamento; truncamento censura o comprimento latente.\n\n'+md(t['cap_summary'])+'\n\nEscada de comprimento (intervalo-censurado):\n\n'+md(t['cap_ladder'].groupby(['style','ladder']).size().reset_index(name='n')))
        A('### 7.5 Bloco de código (3 funções × 4 textos × 5 sementes; T = 0,3; teto 128)\n\nTestes funcionais exatos (seis por função), oráculo independente, sem executar código candidato. Tamanho do diagnóstico completo é **hipotético** (não reenviado).\n\n'+md(t['code']))
        A('### 7.6 Composição dos resultados e ND\n\n'+md(t['nd'])+'\n\nND não é erro: truncamento (sem EOS) ou formato não conforme tornam a semântica indeterminada; o sucesso demonstrado conta ND como não sucesso. Lista de ND por formato para revisão humana: `analysis/oracle.csv` (todas as execuções) e `analysis/nd_sample.csv` (amostra de até 60, rótulos em branco para revisão cega).')
        oc=t['oracle'];A('**Oráculo independente × avaliador primário (todas as execuções não código):** '+f"{int(oc.agree.sum())}/{len(oc)} concordam.\n\n"+md(oc[~oc.agree].groupby(['family','primary','oracle']).size().reset_index(name='n')))
        A('### 7.7 PCA exploratória de prompts distintos (não é validação preditiva)\n\nUnidade: texto (prompt distinto), não execução (54 instâncias × 4 textos = 216 textos de desenvolvimento). Variáveis padronizadas (z-score); inclui desfechos agregados, portanto descreve estrutura de covariação, não prediz.\n\n'+md(t['pca_ev'])+'\n\nCargas:\n\n'+md(t['pca_load'])+'\n\nSpearman entre características: `analysis/spearman.csv` (Figura 7).')
        A('### 7.8 Modelos preditivos com baselines e critério de utilidade pré-registrado\n\nModelos: **A** prevalência; **B** operacional (T_in, estilo, contrato, T); **C** B + características pré-geração (H_raw_first, pmax, margem). Regressão logística L2; escalonamento e escolha de C (grade 0,01–10, validação cruzada agrupada por instância) **só no treino**; sem calibração posterior; sem referência/CE nem métricas pós-geração como preditores. Esquemas: (a) LOFO (família retida), (b) CV agrupada por instância (5 blocos), (c) teste externo (ajuste no desenvolvimento, predição das 4 famílias novas). AUC por família quando definida; AUC agrupada rotulada; Brier, log loss, ECE e calibração; cobertura = proporção de execuções em dobras com AUC definida.\n\n**Critério (fixado antes da campanha):** C é "útil" se Brier(C) ≤ Brier(B) − 0,01, Brier(C) < Brier(A) e AUC agrupada(C) ≥ AUC agrupada(B) + 0,02, em cada esquema. Falha em qualquer esquema = resultado negativo.\n\n**Veredito por esquema e resposta**\n\n'+md(t['pred_verdict'])+'\n\n**Resumo**\n\n'+md(t['pred_summary'])+'\n\nTabelas por dobra: `analysis/pred_folds.csv`; calibração por decis: `analysis/pred_reliability.csv`.')
        stt=stats_section(folder)
        A('## 8. Análise estatística obrigatória (analisador `analise_estatistica.py`, uso `explicacao`)\n\nComparações pareadas por instância (blocos) e modelo fatorial agrupado; entradas e relatórios completos em `analysis/stats/` e no adendo `ADENDO_ANALISE_ESTATISTICA.md`. Os contrastes por instância com bootstrap e a regressão logística de §7.8 não são ajustes cobertos pelo analisador (declarado).\n\n'+(md(stt) if len(stt) else '_O adendo estatístico é gerado depois da campanha (`stats_addendum_02b.py`) e esta seção é regenerada com `--report-only`._'))
        A('## 9. Comparação histórica (Colab 02-B) lado a lado — descritiva\n\nFonte: `historico/02B.md` (Markdown reconstruído; não são bytes originais). Sem concatenação nem ajuste conjunto. Não se exige reprodução numérica.')
        for k,ttl in (('treatments','Tratamentos (bloco preservado)'),('runs_summary','Execuções comuns (mesmas sementes)'),('code','Bloco de código')):
            if k in t['hist']:A(f'**{ttl}**\n\n'+md(t['hist'][k]))
        A('### 9.1 Discussão: achados, interpretação, comparação e limitações\n\n'+discussion(d,t))
    elif len(d):A('# Parte B — Campanha (PARCIAL)\n\nAs análises completas só são calculadas com a campanha completa; abaixo estão os registros disponíveis.')
    if len(d):
        A('## 10. Registros individuais (compacto; todos os campos em `records.csv` e em `raw/*.json`)\n\n'+md(d[['run_id','block','family','instance','style','contract','temperature','cap','prompt_tokens','output_tokens','total_tokens','eos','truncated','outcome']]))
    A('## 11. Figuras')
    for i,n in enumerate([n for n in FIGS if n in made],1):A(f'Figura {i} - {FIGS[n]}\n\n![Figura {i}](figures/{n}.png)\n\nFonte: elaborada a partir de `{rid}/{folder.name}` (PNG e SVG em `figures/`).')
    A('Cores: C1 (azul) = concise, C2 (laranja) = detailed ou famílias externas conforme a legenda; cinza = referência ou não dominado; nenhuma suavização.')
    A('## 12. Decisões metodológicas não solicitadas\n\n'+section_file(root,'DECISIONS.md'))
    A('## 13. Limitações e possíveis falhas\n\n'+section_file(root,'LIMITATIONS.md'))
    A('## 14. Pendências, perguntas ao avaliador e recomendação')
    A('- Revisão humana dos contratos (F01C, F10, F08), dos oráculos e dos exemplos ND por formato (amostra cega em `analysis/nd_sample.csv`).\n- `reviewer2` (revisão adversarial) não executado.\n- Pendências herdadas (`decisions/01.md`, `decisions/01B.md`, `decisions/02.md`).\n- Top-k permanece fator candidato, não testado.\n- Nenhum avanço ao 02-C, RSM, misturas ou otimização.')
    A(f'**Recomendação proposta:** **{recommendation}** ({fails} verificação(ões) em FALHA; {warns} AVISO; estado {status}). A decisão é do avaliador humano.')
    A('**Perguntas ao avaliador:** (1) As 36 instâncias novas e as 4 famílias externas representam a população-alvo, ou o escopo declarado (mesmos tipos de saída) é estreito demais? (2) O critério de utilidade preditiva fixado (ΔBrier 0,01; ΔAUC 0,02) é adequado? (3) O estilo binário deve ser decomposto em comprimento × conteúdo × formato no 02-C? (4) Autoriza-se o 02-C com a decisão `decisions/02B.md` contendo o hash deste relatório?')
    A('## 15. Tentativas e inventário (SHA-256)')
    A(md(att))
    inv=[dict(arquivo=str(p.relative_to(folder)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(folder.rglob('*')) if p.is_file() and not p.name.startswith(('MORSM_AI_PASSO_','REPORT_FOR_REVIEW','EVIDENCIAS_','ADENDO_')) and p.name!='.lock' and p.parent.name not in ('raw','attempts')]
    A(md(pd.DataFrame(inv))+f"\n\nraw/: {len(list((folder/'raw').glob('*.json')))} arquivos; attempts/: {len(list((folder/'attempts').glob('*.json')))} arquivos (hashes individuais em `EXPORT_MANIFEST.json` e no ZIP).")
    rp=folder/'MORSM_AI_PASSO_02B_RELATORIO_FINAL.md';rp.write_text('\n\n'.join(T)+'\n',encoding='utf-8')
    review(folder,status,recommendation,chk,t,d,error,rp,lc)
    z=evidence_zip(folder,root) if complete else None;print('Relatório:',rp);print('ZIP:',z);return status,recommendation

def review(folder,status,recommendation,chk,t,d,error,rp,lc):
    T=[];A=T.append
    A('# REPORT_FOR_REVIEW — MORSM-AI Passo 02-B (execução local)')
    A(f'**Estado computacional:** {status} · **Adequação estatística:** ver adendo · **Recomendação proposta:** {recommendation} · **Revisão científica:** PENDENTE')
    A(f'Relatório completo: `{rp.name}` (SHA-256 `{sha(rp)}`). Contabilidade: '+', '.join(f'{k} = {v}' for k,v in lc.items())+'.')
    A('## O que foi feito\nBloco preservado do plano 02-B (720 principais + 60 de código), 36 instâncias novas das 6 famílias de desenvolvimento (1440), 4 famílias externas × 6 instâncias (960) e o bloco de teto 48/192 pareado por semente com as execuções de teto 96 (1440), no Qwen2.5-Coder-1.5B-Instruct local (GPU). Auditoria de contratos e oráculos independentes antes da geração; reavaliação retrospectiva (sem inferência) das 480 gerações do Passo 02.')
    A('## Verificações\n'+md(chk))
    if 'fac_mac_dev' in t:
        m=t['fac_mac_dev'];A('## Contrastes (média entre 6 famílias de desenvolvimento; bootstrap por instância)\n'+md(m[m.metric.isin(['total_tokens','output_tokens','normalized_success_pp','truncated_pp'])][['term','metric','mean_effect','boot_lo','boot_hi','n_fam_pos','n_fam_neg','pred_t_lo','pred_t_hi']]))
        A('## Famílias externas × desenvolvimento\n'+md(t['replication'][t['replication'].metric.isin(['total_tokens','output_tokens','normalized_success_pp'])][['term','metric','dev_effect','test_effect','same_sign','test_inside_dev_prediction']]))
        A('## Pareto (variantes em que o tratamento é não dominado)\n'+md(t['pareto_summary']))
        A('## Modelos preditivos (critério pré-registrado)\n'+md(t['pred_verdict']))
        A('## Teto\n'+md(t['cap_summary']))
        oc=t['oracle'];A(f"## Oráculo independente\n{int(oc.agree.sum())}/{len(oc)} execuções com a mesma classe do avaliador primário; divergências por família/classe:\n"+md(oc[~oc.agree].groupby(['family','primary','oracle']).size().reset_index(name='n')))
    A('## Bloqueio\n```text\n'+(error or 'Nenhum')+'\n```')
    A('## Limitações principais\n- 6 famílias de desenvolvimento e 4 externas: poucos graus de liberdade entre famílias; intervalos de predição amplos.\n- Famílias externas reutilizam tipos de saída e avaliador; conteúdo novo, formato não.\n- Estilo mistura redação, comprimento e contrato.\n- Oráculos e instâncias novas têm o mesmo autor do avaliador; revisão humana pendente.\n- Um modelo, um perfil de hardware; reprodutibilidade só neste perfil.\n- Top-k não testado.')
    A('## Perguntas ao avaliador\n1. O escopo das famílias externas é suficiente?\n2. O critério de utilidade preditiva é adequado?\n3. Decompor o estilo no 02-C?\n4. Autorizar o 02-C (`decisions/02B.md` com o hash do relatório)?')
    (folder/'REPORT_FOR_REVIEW.md').write_text('\n\n'.join(T)+'\n',encoding='utf-8')

def evidence_zip(folder,root):
    z=folder/f'EVIDENCIAS_PASSO_02B_{folder.parent.name}_{folder.name}.zip';files=[]
    for p in sorted(folder.rglob('*')):
        if p.is_file() and p!=z and p.name!='.lock' and not p.name.endswith('.zip'):files.append((p,f'{folder.parent.name}/{folder.name}/'+str(p.relative_to(folder)).replace('\\','/')))
    for pat in ['*.py','CLAUDE.md','README.md','MORSM_AI_REFERENCIAL_MATEMATICO_*.md','MORSM_AI_PARECER_*.md','PROTOCOL*.md','CHANGELOG.md','DECISIONS.md','LIMITATIONS.md','requirements*.txt','prompts/*.md','protocol/*','decisions/*.md','data/corpus_02B.json','data/corpus_02B_x.json','data/plan_02B.json','data/plan_02B_x.json','data/code_tests_02B.json','data/corpus_02.json','data/source_manifest.json']:
        for p in sorted(root.glob(pat)):
            if p.is_file():files.append((p,'projeto/'+str(p.relative_to(root)).replace('\\','/')))
    tmp=z.with_suffix('.zip.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as f:
        for p,a in files:
            if any(s in a.lower() for s in ('.safetensors','huggingface','token.txt','.env')):continue
            i=zipfile.ZipInfo(a,date_time=(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;f.writestr(i,p.read_bytes())
    tmp.replace(z);return z
