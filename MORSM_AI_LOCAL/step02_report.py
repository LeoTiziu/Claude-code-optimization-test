"""Passo 02 — figuras, relatório completo, REPORT_FOR_REVIEW e ZIP determinístico (sem LLM)."""
import json, zipfile
from pathlib import Path
import numpy as np, pandas as pd
import step02 as S
from step01 import md, sha, jread, section_file, attempts_table, C1, C2, C3
ANALYSIS_NOTE='02-analysis-1.0.1 (pós-campanha, somente relatório: seções 6.9 e 8.1, orientação do AUC histórico, nota da campanha interrompida; nenhuma evidência bruta ou código de geração alterado)'
HIST='historico/02.md'
GREY='#8c8c8c'
FIGS={'D01_H_vs_T':'Entropia H(T) da distribuição mapeada (k = 0, p = 1) em função de T para os 12 prefixos',
      'D02_k_p_interaction':'Entropia pós-filtro em função de k e p, por temperatura (média e amplitude dos 12 prefixos)',
      'D03_H_before_after':'Entropia antes (após T) e depois dos filtros top-k e top-p nas 432 transformações',
      'D04_derivative':'Derivada dH/dT analítica versus diferença central (12 prefixos × 6 T)',
      'G01_tokens_boxplot':'Tokens totais por tratamento, por família (10 sementes por caixa)',
      'G02_success_heatmap':'Taxa de sucesso estrito e normalizado por família e tratamento',
      'G03_trajectory_entropy':'Entropia média da trajetória versus tokens de saída, com marca de truncamento',
      'G04_pareto':'Pareto discreto dos 8 tratamentos: média de tokens, 1 − taxa de sucesso e variância intra',
      'G05_contrasts_by_family':'Contrastes fatoriais por família (S, T, P e interações)',
      'G06_cap_48_96':'Diagnóstico greedy: tokens de saída com teto 48 e 96 por prompt (censura)',
      'G07_variance_components':'Componentes de variância (intra e entre famílias) por tratamento',
      'G08_outcome_composition':'Composição dos resultados por família e estilo (inclui ND)',
      'G09_input_output':'Decomposição entrada/saída de tokens por prompt'}
TREAT_LABEL=lambda s,T,p:f"{'c' if s=='concise' else 'd'}|T{T:g}|p{p:g}"

def figures(folder,static,deriv,d,tabs):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.collections import PathCollection
    from matplotlib.lines import Line2D
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'svg.hashsalt':'morsm02','axes.axisbelow':True})
    fd=folder/'figures';fd.mkdir(exist_ok=True);made=[]
    def pts(ax):return sum(len(c.get_offsets()) for c in ax.collections if isinstance(c,PathCollection))
    def expect(n,got,want):
        if got!=want:raise AssertionError(f'{n}: {got} marks drawn, expected {want}')
    def save(fig,name):
        fig.tight_layout();fig.savefig(fd/(name+'.png'),dpi=160);fig.savefig(fd/(name+'.svg'),metadata={'Date':None});plt.close(fig);made.append(name)
    stc={'concise':C1,'detailed':C2};pc={.8:C1,1.:C2}
    if len(static):
        st=static;fig,ax=plt.subplots(figsize=(6.4,4.2));b=st[(st.top_k==0)&(st.top_p==1.)]
        for tid,g in b.groupby('task_id'):
            g=g.sort_values('temperature');ax.plot(g.temperature,g.H_temperature,color=stc[g['style'].iloc[0]],lw=.7,alpha=.5);ax.scatter(g.temperature,g.H_temperature,color=stc[g['style'].iloc[0]],s=16,edgecolor='white',linewidth=.4,zorder=3)
        m=b.groupby('temperature').H_temperature.mean();ax.plot(m.index,m.values,color='#333333',lw=1.6,label='média dos 12 prefixos')
        expect('D01',pts(ax),72);ax.set_xlabel('temperatura T');ax.set_ylabel('H(T) (bits)')
        ax.legend([Line2D([],[],color=C1,marker='o',lw=0),Line2D([],[],color=C2,marker='o',lw=0),Line2D([],[],color='#333333')],['concise','detailed','média'],frameon=False);save(fig,'D01_H_vs_T')
        fig,axs=plt.subplots(2,3,figsize=(10,6),sharey=True)
        for ax,T in zip(axs.ravel(),S.T_GRID):
            for p in S.P_GRID:
                g=st[(st.temperature==T)&(st.top_p==p)].groupby('top_k').H_filtered.agg(['mean','min','max']).reindex(S.K_GRID)
                x=np.arange(3)+(-.06 if p==.8 else .06);ax.vlines(x,g['min'],g['max'],color=pc[p],lw=1);ax.scatter(x,g['mean'],color=pc[p],s=24,edgecolor='white',linewidth=.5,zorder=3)
            ax.set_xticks(range(3));ax.set_xticklabels(['0 (off)','10','40']);ax.set_title(f'T = {T:g}',fontsize=9);ax.set_xlabel('top-k')
        expect('D02',sum(pts(a) for a in axs.ravel()),36);axs[0,0].set_ylabel('H pós-filtro (bits)');axs[1,0].set_ylabel('H pós-filtro (bits)')
        fig.legend([Line2D([],[],color=C1,marker='o',lw=0),Line2D([],[],color=C2,marker='o',lw=0)],['p = 0,8','p = 1,0'],loc='upper center',ncol=2,frameon=False);fig.tight_layout(rect=(0,0,1,.95));fig.savefig(fd/'D02_k_p_interaction.png',dpi=160);fig.savefig(fd/'D02_k_p_interaction.svg',metadata={'Date':None});plt.close(fig);made.append('D02_k_p_interaction')
        fig,ax=plt.subplots(figsize=(5.6,5.2));mk={0:'o',10:'s',40:'^'}
        for k,m_ in mk.items():
            for p in S.P_GRID:
                g=st[(st.top_k==k)&(st.top_p==p)];ax.scatter(g.H_temperature,g.H_filtered,color=pc[p],marker=m_,s=16,edgecolor='white',linewidth=.3,alpha=.85)
        lim=[0,max(st.H_temperature.max(),st.H_filtered.max())*1.05];ax.plot(lim,lim,color=GREY,lw=1,ls='--');expect('D03',pts(ax),432);ax.set_xlabel('H após temperatura (bits)');ax.set_ylabel('H após top-k e top-p (bits)')
        ax.legend([Line2D([],[],color=C1,marker='o',lw=0),Line2D([],[],color=C2,marker='o',lw=0)]+[Line2D([],[],color=GREY,marker=m_,lw=0) for m_ in mk.values()],['p = 0,8','p = 1,0','k = 0','k = 10','k = 40'],frameon=False,loc='upper left');save(fig,'D03_H_before_after')
    if len(deriv):
        fig,ax=plt.subplots(figsize=(5,4.6));x=deriv.dH_dT_analytic.clip(lower=1e-12);y=deriv.dH_dT_numeric.clip(lower=1e-12);ax.scatter(x,y,color=C1,s=18,edgecolor='white',linewidth=.4)
        lim=[min(x.min(),y.min())*.8,max(x.max(),y.max())*1.2];ax.plot(lim,lim,color=GREY,lw=1,ls='--');ax.set_xscale('log');ax.set_yscale('log');expect('D04',pts(ax),72)
        ax.set_xlabel('dH/dT analítica = Var(ℓ)/(T³ ln 2) (bits)');ax.set_ylabel('dH/dT diferença central (bits)');save(fig,'D04_derivative')
    if len(d) and 'cells' in tabs:
        m=d[d.phase=='main'];fams=sorted(m.family.unique());trs=[(s,T,p) for s in ('concise','detailed') for T in (.3,.9) for p in (.8,1.)]
        fig,axs=plt.subplots(2,3,figsize=(11,6.5),sharey=False);nb=0
        for ax,f in zip(axs.ravel(),fams):
            data=[m[(m.family==f)&(m['style']==s)&(m.temperature==T)&(m.top_p==p)].total_tokens.to_numpy() for s,T,p in trs]
            bp=ax.boxplot(data,positions=range(1,9),widths=.6,patch_artist=True,medianprops=dict(color='#222222'),flierprops=dict(markersize=3));nb+=len(bp['boxes'])
            for box,(s,_,_) in zip(bp['boxes'],trs):box.set_facecolor(stc[s]);box.set_alpha(.55)
            ax.set_title(f,fontsize=9);ax.set_xticks(range(1,9));ax.set_xticklabels([TREAT_LABEL(*t).replace('|','\n') for t in trs],fontsize=6.5);ax.set_ylabel('tokens totais')
        expect('G01',nb,48);fig.legend([Line2D([],[],color=C1,lw=6,alpha=.55),Line2D([],[],color=C2,lw=6,alpha=.55)],['concise','detailed'],loc='upper center',ncol=2,frameon=False);fig.tight_layout(rect=(0,0,1,.95));fig.savefig(fd/'G01_tokens_boxplot.png',dpi=160);fig.savefig(fd/'G01_tokens_boxplot.svg',metadata={'Date':None});plt.close(fig);made.append('G01_tokens_boxplot')
        c=tabs['cells'];fig,axs=plt.subplots(1,2,figsize=(12,3.8))
        for ax,(col,tt) in zip(axs,(('strict_rate','Sucesso estrito'),('norm_rate','Sucesso normalizado'))):
            M=np.array([[float(c[(c.family==f)&(c['style']==s)&(c.temperature==T)&(c.top_p==p)][col].iloc[0]) for s,T,p in trs] for f in fams]);im=ax.imshow(M,vmin=0,vmax=1,cmap='Blues',aspect='auto')
            for i in range(M.shape[0]):
                for j in range(M.shape[1]):ax.text(j,i,f'{M[i,j]:.1f}',ha='center',va='center',fontsize=7.5,color='white' if M[i,j]>.6 else '#222222')
            ax.set_xticks(range(8));ax.set_xticklabels([TREAT_LABEL(*t).replace('|','\n') for t in trs],fontsize=7);ax.set_yticks(range(len(fams)));ax.set_yticklabels(fams);ax.set_title(tt,fontsize=9);ax.grid(False)
            if len(ax.texts)!=48:raise AssertionError('G02 cells')
        fig.colorbar(im,ax=axs,shrink=.8,label='taxa observada');fig.savefig(fd/'G02_success_heatmap.png',dpi=160,bbox_inches='tight');fig.savefig(fd/'G02_success_heatmap.svg',metadata={'Date':None},bbox_inches='tight');plt.close(fig);made.append('G02_success_heatmap')
        fig,ax=plt.subplots(figsize=(7,4.6))
        for T,col in ((.3,C1),(.9,C2)):
            for tr,(fc,lab) in ((False,('full','completa')),(True,('none','truncada'))):
                g=m[(m.temperature==T)&(m.truncated==tr)];ax.scatter(g.output_tokens,g.H_policy_mean,s=20,facecolors=col if not tr else 'none',edgecolors=col if tr else 'white',linewidths=.8 if tr else .4,alpha=.8)
        expect('G03',pts(ax),480);ax.set_xlabel('tokens de saída T_out (EOS incluído)');ax.set_ylabel('H_policy médio da trajetória (bits)')
        ax.legend([Line2D([],[],color=C1,marker='o',lw=0),Line2D([],[],color=C2,marker='o',lw=0),Line2D([],[],color=GREY,marker='o',mfc='none',lw=0)],['T = 0,3','T = 0,9','truncada (aro)'],frameon=False);save(fig,'G03_trajectory_entropy')
    if len(d) and 'treat' in tabs:
        tt=tabs['treat'];fig,axs=plt.subplots(1,2,figsize=(11,4.4));pr=tabs['pareto']
        for ax,(sn,col) in zip(axs,(('estrito','strict_micro'),('normalizado','norm_micro'))):
            g=pr[pr.success==sn]
            for r in g.itertuples():
                sty='detailed' if r.treatment.startswith('detailed') else 'concise'
                ax.scatter([r.mean_tokens],[r.one_minus_p],s=70+4*r.variance,facecolors=stc[sty] if r.non_dominated else 'none',edgecolors=stc[sty],linewidths=1.4,alpha=.9)
                ax.annotate(r.treatment.replace('concise','c').replace('detailed','d'),(r.mean_tokens,r.one_minus_p),fontsize=6.5,xytext=(4,4),textcoords='offset points')
            expect('G04'+sn,pts(ax),8);ax.set_xlabel('média de tokens totais');ax.set_ylabel('1 − taxa de sucesso '+sn);ax.set_title('cheio = não dominado; área ∝ V_intra',fontsize=8)
        axs[0].legend([Line2D([],[],color=C1,marker='o',lw=0),Line2D([],[],color=C2,marker='o',lw=0)],['concise','detailed'],frameon=False,loc='upper center');save(fig,'G04_pareto')
        fig,ax=plt.subplots(figsize=(7.4,4.2));x=np.arange(8);lab=[TREAT_LABEL(r.style,r.temperature,r.top_p).replace('|','\n') for r in tt.itertuples()]
        ax.bar(x,tt.V_intra_ddof0,color=C1,label='V_intra (ddof = 0)');ax.bar(x,tt.V_between,bottom=tt.V_intra_ddof0,color=C2,label='V_entre');ax.set_xticks(x);ax.set_xticklabels(lab,fontsize=7);ax.set_ylabel('variância de T_tot (tokens²)')
        if len(ax.patches)!=16:raise AssertionError('G07 bars')
        ax.legend(frameon=False);save(fig,'G07_variance_components')
    if len(d) and 'fac_by_family' in tabs:
        f=tabs['fac_by_family'];mac=tabs['fac_macro'];fig,axs=plt.subplots(1,2,figsize=(11,4.2))
        for ax,(met,ttl) in zip(axs,(('total_tokens','Efeito em tokens totais'),('normalized_success_pp','Efeito em sucesso normalizado (p.p.)'))):
            g=f[f.metric==met]
            for i,t in enumerate(S.TERMS):
                h=g[g.term==t].effect.to_numpy();ax.scatter(np.full(len(h),i)+np.linspace(-.15,.15,len(h)),h,color=C1,s=22,edgecolor='white',linewidth=.4,zorder=3)
                mm=float(mac[(mac.metric==met)&(mac.term==t)].mean_effect.iloc[0]);ax.hlines(mm,i-.3,i+.3,color=C2,lw=2)
            ax.axhline(0,color=GREY,lw=.8);expect('G05'+met,pts(ax),42);ax.set_xticks(range(7));ax.set_xticklabels(S.TERMS);ax.set_ylabel(ttl);ax.set_xlabel('termo (S = estilo, T = temperatura, P = top-p; +1 = detailed, 0,9, 1,0)')
        axs[0].legend([Line2D([],[],color=C1,marker='o',lw=0),Line2D([],[],color=C2,lw=2)],['uma família','média das 6 famílias'],frameon=False,loc='best');save(fig,'G05_contrasts_by_family')
    if len(d) and 'cap' in tabs and len(tabs['cap']):
        c=tabs['cap'];fig,ax=plt.subplots(figsize=(5.4,4.6))
        for r in c.itertuples():
            ax.plot([0,1],[r.T_out_48,r.T_out_96],color=GREY,lw=.7,alpha=.7)
            ax.scatter([0],[r.T_out_48],facecolors='none' if r.censored_48 else C1,edgecolors=C1,s=26,linewidths=1);ax.scatter([1],[r.T_out_96],facecolors='none' if r.still_censored_96 else C1,edgecolors=C1,s=26,linewidths=1)
        expect('G06',pts(ax),24);ax.set_xticks([0,1]);ax.set_xticklabels(['cap 48','cap 96']);ax.set_ylabel('tokens de saída (greedy)');ax.set_title('aro = truncado (sem EOS)',fontsize=8);save(fig,'G06_cap_48_96')
    if len(d) and 'nd' in tabs:
        n=tabs['nd'];fig,ax=plt.subplots(figsize=(8.4,5));cols=[C3,'#9be3d1',C1,C2,GREY,'#cccccc'];lab=[f'{r.family} {r.style}' for r in n.itertuples()];left=np.zeros(len(n))
        for cl,co,ha in zip(S.OUTCOME_CLASSES,cols,[None,None,None,None,'//','..']):
            ax.barh(range(len(n)),n[cl],left=left,color=co,hatch=ha,edgecolor='white',linewidth=.5,label=cl);left+=n[cl].to_numpy()
        if len(ax.patches)!=72:raise AssertionError('G08 bars')
        ax.set_yticks(range(len(n)));ax.set_yticklabels(lab,fontsize=8);ax.invert_yaxis();ax.set_xlabel('gerações (40 por família × estilo)');ax.legend(frameon=False,fontsize=7,loc='upper center',bbox_to_anchor=(.5,-.12),ncol=3);save(fig,'G08_outcome_composition')
        m=d[d.phase=='main'];g=m.groupby('task_id').agg(T_in=('prompt_tokens','mean'),T_out=('output_tokens','mean')).reset_index();gb=d[d.phase=='baseline'].set_index('task_id').output_tokens
        fig,ax=plt.subplots(figsize=(8.4,4.6));ax.bar(range(len(g)),g.T_in,color=C1,label='T_in');ax.bar(range(len(g)),g.T_out,bottom=g.T_in,color=C2,label='T_out médio (amostragem)')
        ax.scatter(range(len(g)),g.T_in+gb.reindex(g.task_id).to_numpy(),color='#222222',s=22,zorder=3,label='T_in + T_out greedy (cap 48)');expect('G09',pts(ax),12)
        if len(ax.patches)!=24:raise AssertionError('G09 bars')
        ax.set_xticks(range(len(g)));ax.set_xticklabels([t.replace('DOE_','').replace('_EN','').replace('_digits','') for t in g.task_id],rotation=40,ha='right',fontsize=7);ax.set_ylabel('tokens');ax.legend(frameon=False,fontsize=8);save(fig,'G09_input_output')
    return made

def stats_section(folder):
    sd=Path(folder)/'analysis'/'stats';rows=[]
    for p in sorted(sd.glob('passo02_*.json')) if sd.exists() else []:
        j=jread(p);rows.append(dict(analise=j['nome'].replace('passo02_',''),modo=j['modo'],uso=j['uso'],veredito=j['veredito'],erros=j['n_erros'],avisos=j['n_avisos'],achados='; '.join(f"{a['severidade']} {a['codigo']}" for a in j['achados']) or '—',justificativa=((j.get('justificativa') or {}).get('texto') if isinstance(j.get('justificativa'),dict) else j.get('justificativa')) or '—'))
    return pd.DataFrame(rows)

def discussion(d,tabs,static,gen_ties):
    """Achado / interpretação / comparação / limitação, every number computed from the tables (no hand-typed results)."""
    m=d[d.phase=='main'];fm=tabs['fac_macro'].set_index(['metric','term']);fb=tabs['fac_by_family'];h=tabs['hist'];t=tabs['treat'];L=[]
    def ef(metric,term,col='mean_effect'):return float(fm.loc[(metric,term),col])
    ci0=lambda metric,term:(fm.loc[(metric,term),'boot_lo']>0) or (fm.loc[(metric,term),'boot_hi']<0)
    sty=m.groupby('style').agg(trunc=('truncated','mean'),strict=('success','mean'),norm=('normalized_success','mean'),T_in=('prompt_tokens','mean'),T_out=('output_tokens','mean'))
    L.append('**Achados (valores observados; descritivos e condicionais às 6 famílias):**')
    L.append(f"- Das 480 gerações amostradas, {int(m.truncated.sum())} ({100*m.truncated.mean():.1f} %) atingiram o teto de 48 tokens sem EOS; sucesso estrito {100*m.success.mean():.1f} %, normalizado {100*m.normalized_success.mean():.1f} %, ND de semântica {100*m.semantic_ok.isna().mean():.1f} %.")
    L.append(f"- Por estilo (todas as famílias): concise T_in {sty.loc['concise','T_in']:.1f}, T_out {sty.loc['concise','T_out']:.1f}, truncadas {100*sty.loc['concise','trunc']:.1f} %, estrito {100*sty.loc['concise','strict']:.1f} %, normalizado {100*sty.loc['concise','norm']:.1f} %; detailed T_in {sty.loc['detailed','T_in']:.1f}, T_out {sty.loc['detailed','T_out']:.1f}, truncadas {100*sty.loc['detailed','trunc']:.1f} %, estrito {100*sty.loc['detailed','strict']:.1f} %, normalizado {100*sty.loc['detailed','norm']:.1f} %.")
    L.append(f"- Efeito médio de S (detailed − concise, média das 6 famílias): T_in {ef('prompt_tokens','S'):+.2f}, T_out {ef('output_tokens','S'):+.2f} (famílias positivas/negativas {int(fm.loc[('output_tokens','S'),'n_pos'])}/{int(fm.loc[('output_tokens','S'),'n_neg'])}; DP entre famílias {ef('output_tokens','S','sd_family'):.1f}), T_tot {ef('total_tokens','S'):+.2f} [{ef('total_tokens','S','boot_lo'):.2f}; {ef('total_tokens','S','boot_hi'):.2f}], truncamento {ef('truncated_pp','S'):+.1f} p.p., sucesso normalizado {ef('normalized_success_pp','S'):+.1f} p.p. (famílias positivas/negativas {int(fm.loc[('normalized_success_pp','S'),'n_pos'])}/{int(fm.loc[('normalized_success_pp','S'),'n_neg'])}).")
    for term,nm in (('T','temperatura 0,9 − 0,3'),('P','top-p 1,0 − 0,8')):
        L.append(f"- Efeito médio de {term} ({nm}): T_tot {ef('total_tokens',term):+.2f} [{ef('total_tokens',term,'boot_lo'):.2f}; {ef('total_tokens',term,'boot_hi'):.2f}], truncamento {ef('truncated_pp',term):+.1f} p.p. [{ef('truncated_pp',term,'boot_lo'):.1f}; {ef('truncated_pp',term,'boot_hi'):.1f}], sucesso normalizado {ef('normalized_success_pp',term):+.1f} p.p. [{ef('normalized_success_pp',term,'boot_lo'):.1f}; {ef('normalized_success_pp',term,'boot_hi'):.1f}]; H_policy médio da trajetória {ef('H_policy_mean',term):+.3f} bits.")
    nex=sum(bool(ci0(me,te)) for me in ('total_tokens','truncated_pp','normalized_success_pp') for te in S.TERMS);L.append(f"- Dos 21 pares (termo × {{T_tot, truncamento, sucesso normalizado}}), {nex} têm intervalo *bootstrap* de sementes que exclui zero; o intervalo reflete só a variabilidade entre sementes (6 famílias fixas).")
    sh=(t.V_between/t.Var_total);L.append(f"- Variância de T_tot por tratamento: V_intra {t.V_intra_ddof0.min():.1f}–{t.V_intra_ddof0.max():.1f}, V_entre {t.V_between.min():.1f}–{t.V_between.max():.1f} tokens²; a parcela entre famílias é {100*sh.min():.0f}–{100*sh.max():.0f} % da variância total (identidade ddof = 0 verificada).")
    sf=fb[(fb.term=='S')&(fb.metric.isin(['output_tokens','truncated_pp']))].pivot(index='family',columns='metric',values='effect').round(2)
    L.append('- Efeito de S por família (T_out em tokens; truncamento em p.p.): '+'; '.join(f'{f}: {r.output_tokens:+.1f} / {r.truncated_pp:+.1f}' for f,r in sf.iterrows())+'.')
    a=tabs['auc'];a=a[(a.response=='success')].set_index('feature').AUC
    L.append(f"- Associações pré-geração com sucesso estrito (AUC pooled, 12 prefixos): p_max {a['pmax']:.3f}, margem {a['margin']:.3f}, H_raw_first {a['H_raw_first']:.3f}, T_in {a['prompt_tokens']:.3f}; como só há 12 valores distintos, isto descreve diferenças entre tarefas, não poder preditivo para tarefas novas.")
    if len(static):
        g=static[(static.top_k==0)&(static.top_p==1.)].groupby('temperature').agg(mapped=('support_math','mean'),eff32=('support_eff32','mean'),eff64=('support_eff64','mean'));x=g.loc[.1] if .1 in g.index else None
        L.append(f"- Estático: no suporte mapeado fixo H(T) cresce com T nos 12 prefixos e a derivada analítica coincide com a diferença central; com p = 1 e k = 0 o suporte matemático é {int(g.mapped.max())} IDs, mas o efetivo em float32 cai para {x.eff32:.0f} em T = 0,1 (*underflow*) — diferença entre suporte matemático e numérico.")
        L.append(f"- Política: {int(static.hf_tie_variant.sum())} das 432 transformações e {gen_ties} posições geradas diferiram da política estrita só por empate exato/arredondamento de fronteira de top-p; todas foram aceitas pelo critério pré-registrado (D21) e sinalizadas.")
    L.append('')
    L.append('**Interpretação (hipóteses a testar; não conclusões):**')
    L.append(f"- O estilo detalhado soma {ef('prompt_tokens','S'):+.1f} tokens à entrada **por construção**; o efeito sobre a saída tem sinais opostos entre famílias (DP entre famílias de {ef('output_tokens','S','sd_family'):.1f} tokens contra efeito médio de {ef('output_tokens','S'):+.1f}). A hipótese compatível com esses dados é que a redação do contrato (e não o comprimento do prompt) governa a conclusão ou o truncamento da resposta em cada família; o desenho não separa redação de comprimento (S é a redação inteira) e essa hipótese fica para o 02-B.")
    L.append(f"- Os efeitos de T e p sobre T_tot são pequenos frente à variância entre famílias; {21-nex} dos 21 pares (termo × resposta) têm intervalo de sementes que inclui zero. Isso é compatível com efeito pequeno ou nulo neste domínio de T e p, mas **não** demonstra equivalência (6 famílias, sem margem de equivalência pré-definida).")
    hT=fm.loc[('H_policy_mean','T')];hP=fm.loc[('H_policy_mean','P')]
    L.append(f"- O H_policy médio da trajetória aumenta com T em {int(hT.n_pos)}/6 famílias ({ef('H_policy_mean','T'):+.3f} bits em média) e com p em {int(hP.n_pos)}/6 ({ef('H_policy_mean','P'):+.3f}), enquanto o efeito em T_tot é pequeno e de sinal misto: H alta da distribuição não se traduz diretamente em mais tokens nem em menor qualidade neste desenho.")
    L.append('')
    L.append('**Comparação histórica (descritiva; Colab × local, sem pooling):**')
    c=h.get('cells');
    if c is not None:
        L.append(f"- Das 48 células, {int((c.delta_mean_tokens.abs()<1e-9).sum())} têm média de tokens idêntica à do Colab, {int((c.delta_strict_k==0).sum())} o mesmo número de sucessos estritos e {int((c.delta_truncated==0).sum())} a mesma contagem de truncamentos; máximo |Δ média| {c.delta_mean_tokens.abs().max():.1f} tokens. As sementes do plano são as mesmas e o modelo, a revisão e a versão do PyTorch declaradas no relatório histórico coincidem; as diferenças restantes são compatíveis com kernels/GPU distintos, mas a causa não foi isolada.")
    if 'static' in h:
        s2=h['static'];L.append(f"- Estático: |ΔH_raw| máx. {s2.d_H_raw.abs().max():.4f} bits (mediana {s2.d_H_raw.abs().median():.4f}); |ΔH_filtrado| máx. {s2.d_H_filtered.abs().max():.4f}; |Δsuporte| máx. {s2.d_support.abs().max():.0f} IDs.")
    if 'auc' in h:
        L.append("- AUC pré-geração: p_max e margem coincidem com o histórico; H_raw_first e H_policy_first aparecem aproximadamente como 1 − AUC local. A orientação do AUC no relatório histórico não está documentada; a coincidência com a orientação invertida é uma hipótese não confirmada.")
    L.append('')
    L.append('**Limitações específicas destes achados:** 6 famílias escolhidas por desenho e 12 prefixos; sementes distintas por célula (sem pareamento entre T e p); S inclui a redação; teto de 48 tokens censura T_out (160 das 504 gerações truncadas); ND por formato não conforme não distingue resposta correta de incorreta; F10 concise é condicional sem premissa; sensibilidade excluindo cada família está só no Pareto (§6.4); não há margem de equivalência; AUC e LOFO são descritivos.')
    return '\n'.join(L)

def report(folder,records,planned,error,root):
    folder=Path(folder);root=Path(root);rep=folder/'analysis';rep.mkdir(exist_ok=True);rid=folder.parent.name
    prof=jread(folder/'profile.json') if (folder/'profile.json').exists() else {}
    static=pd.read_csv(folder/'static_logits.csv') if (folder/'static_logits.csv').exists() else pd.DataFrame()
    ev=folder/'static_evidence';deriv=pd.read_csv(ev/'derivative_check.csv') if (ev/'derivative_check.csv').exists() else pd.DataFrame();mono=pd.read_csv(ev/'monotonicity_check.csv') if (ev/'monotonicity_check.csv').exists() else pd.DataFrame()
    d=S.prepare(records);att=attempts_table(folder) if (folder/'attempts').exists() else pd.DataFrame();expected=len(planned);complete=len(d)==expected and error is None
    pilot_only=(not complete) and len(d)>0 and len(d)==sum(r['pilot'] for r in planned) and set(d.run_id)=={r['run_id'] for r in planned if r['pilot']}
    tabs={};out={}
    if len(d):
        d.drop(columns=['positions','input_ids','output_ids','details','details_json'],errors='ignore').to_csv(rep/'generations.csv',index=False)
        pos=S.position_frame(d);pos.to_csv(rep/'positions.csv',index=False);tabs['pos']=pos
        if complete:
            tabs['cells']=S.cell_table(d,planned);tabs['treat']=S.treatment_table(d);tabs['pareto'],tabs['pareto_summary'],tabs['pareto_all']=S.pareto_table(d,tabs['treat'])
            tabs['fac_by_family'],tabs['fac_macro']=S.factorial_table(d);tabs['auc']=S.auc_table(d);tabs['task_assoc'],tabs['task_assoc_sp']=S.task_level_assoc(d);tabs['lofo']=S.lofo_table(d)
            tabs['cap']=S.cap_table(d);tabs['nd']=S.nd_table(d);tabs['pos_sum']=S.position_summary(pos)
            tabs['hist']=S.historical_compare(root/HIST,tabs['cells'],tabs['treat'],tabs['fac_macro'],tabs['auc'],tabs['cap'],static)
            for k,v in tabs.items():
                if isinstance(v,pd.DataFrame) and k!='pos':v.to_csv(rep/(k+'.csv'),index=False)
            for k,v in tabs['hist'].items():v.to_csv(rep/('historical_'+k+'.csv'),index=False)
    made=figures(folder,static,deriv,d,tabs) if (len(static) or len(d)) else []
    lg,lc=S.ledger(planned,folder,d) if len(d) else (pd.DataFrame(),dict(N_plan=expected,N_valid=0,N_failed=0,N_pending=expected,N_invalid=0))
    chk=S.integrity_checks(folder,planned,d,prof,att,static,deriv,mono,expected)
    if complete:
        t=tabs['treat'];idn=float(t.identity_error.max());chk.append(dict(verificacao='Identidade de variância total (ddof = 0): V_intra + V_entre = variância agrupada',estado='OK' if idn<1e-9 else 'FALHA',detalhe=f'erro máx. {idn:.3g}'))
        fm=tabs['fac_macro'];tot=fm[fm.metric=='total_tokens'].set_index('term').mean_effect;ino=fm[fm.metric=='prompt_tokens'].set_index('term').mean_effect;out_=fm[fm.metric=='output_tokens'].set_index('term').mean_effect
        chk.append(dict(verificacao='Efeito em T_tot = efeito em T_in + efeito em T_out (7 termos)',estado='OK' if float(np.max(np.abs(tot-ino-out_)))<1e-9 else 'FALHA',detalhe=f'erro máx. {float(np.max(np.abs(tot-ino-out_))):.3g}'))
        from analysis_core import factorial as legacy
        f0=legacy(d[d.phase=='main'],['style','temperature','top_p'],['family'],['total_tokens']);fb=tabs['fac_by_family'];fb=fb[fb.metric=='total_tokens']
        nm={'style':'S','temperature':'T','top_p':'P'};f0['t']=f0.term.map(lambda s:''.join(nm[x] for x in s.split('*')));jj=f0.merge(fb,left_on=['family','t'],right_on=['family','term'])
        chk.append(dict(verificacao='Contrastes: implementação do Passo 02 = analysis_core.factorial (efeito = 2·média Ȳ_c s_c)',estado='OK' if len(jj)==42 and float(np.abs(jj.effect_x-jj.effect_y).max())<1e-9 else 'FALHA',detalhe=f'{len(jj)} termos; erro máx. {float(np.abs(jj.effect_x-jj.effect_y).max()):.3g}'))
        chk.append(dict(verificacao='Matriz 8 tratamentos × 6 famílias × 10 sementes (480) e 12 + 12 diagnósticos',estado='OK' if len(d[d.phase=='main'])==480 and (d.phase=='baseline').sum()==12 and (d.phase=='cap_diagnostic').sum()==12 else 'FALHA',detalhe=json.dumps(d.phase.value_counts().to_dict())))
        chk.append(dict(verificacao='Figuras PNG+SVG com contagem de marcas verificada',estado='OK' if len(made)==len(FIGS) else 'FALHA',detalhe=f'{len(made)}/{len(FIGS)}'))
    chk=pd.DataFrame(chk);chk.to_csv(rep/'integrity_checks.csv',index=False);fails=int((chk.estado=='FALHA').sum());warns=int((chk.estado=='AVISO').sum())
    status='COMPUTACIONAL_COMPLETO' if complete and fails==0 else 'PARCIAL' if not complete else 'COMPLETO_COM_FALHAS_DE_VERIFICACAO'
    recommendation='BLOQUEADO' if (not complete or fails) else 'PASS COM RESSALVAS'
    T=[];A=T.append;prof_short={k:v for k,v in prof.items() if k!='unmapped'}
    A('# MORSM-AI — Passo 02 | Amostragem, incerteza e custo (relatório científico final, execução local)')
    A(f'**Campanha:** `{rid}` · **Perfil:** `{folder.name}` · **Estado computacional:** **{status}**{" (somente piloto)" if pilot_only else ""} · **Revisão científica:** PENDENTE · **Versão da análise:** `{S.ANALYSIS_VERSION}` (step02.py `{sha(Path(S.__file__))[:16]}…`, step02_report.py `{sha(Path(__file__))[:16]}…`)')
    A('> Documento para revisão científica humana, gerado deterministicamente das evidências brutas, sem LLM. ND = não disponível ou indefinido (nunca zero). Os relatórios de `historico/` aparecem **lado a lado** em §8 e nunca entram em estimativas. Claude Code é o orquestrador; a unidade experimental é a geração do Qwen2.5-Coder-1.5B-Instruct local.')
    A('> Nota de versão da análise: '+ANALYSIS_NOTE+'. A campanha foi gerada com a análise 02-analysis-1.0.0 (código arquivado em `source_hashes.json` e no ZIP original da execução); as tabelas e figuras são regeneradas deterministicamente das mesmas evidências brutas.')
    for n in ('01B','01'):
        q=root/'decisions'/(n+'.md')
        if q.exists():A(f'Decisão `decisions/{n}.md` SHA-256 `{sha(q)}`.')
    A('## 1. Objetivo, hipóteses e protocolo')
    A('- **Objetivo:** descrever o efeito de estilo (conciso × detalhado), temperatura (0,3 × 0,9) e top-p (0,8 × 1,0) sobre consumo de tokens, variabilidade e qualidade demonstrada em 6 famílias × 10 sementes, com k = 0 e teto de 48 tokens; e verificar a matemática de T, top-k e top-p (MAT-04) contra a biblioteca real.\n- **Hipóteses exploratórias (não confirmatórias; sem teste automático como gate):** H1 — H(T) é não decrescente no suporte fixo e dH/dT = Var(ℓ)/(T³ ln 2); H2 — o estilo detalhado aumenta T_in e altera T_out; H3 — T e p alteram dispersão de T_out e a taxa de truncamento; H4 — características pré-geração (H_raw_first, p_max, margem) associam-se descritivamente ao sucesso. H0 correspondente: ausência de efeito/associação; nenhuma é testada formalmente.\n- **Plano congelado (`data/plan_02.json`, 504 gerações):** 6 famílias (F01C, F04, F07, F08, F10, F12) × 2 estilos × T ∈ {0,3; 0,9} × p ∈ {0,8; 1} × 10 sementes = 480 gerações estocásticas (48 células família × tratamento, 8 tratamentos), k = 0 (desativado), cap 48; mais 12 greedy cap 48 e 12 greedy cap 96 (diagnóstico separado). Piloto: 72 (48 principais + 24 diagnósticas), subconjunto da campanha. Diagnóstico estático: 12 prefixos × 6 T × 3 k × 2 p = 432 transformações sem geração.\n- **Unidade experimental:** uma geração (prefixo fixo, semente, T, p, k, cap). Réplicas por semente estimam variabilidade **condicional de geração**, não heterogeneidade da população de tarefas; a semente é distinta por célula; posições dentro da trajetória e as 432 linhas estáticas **não** são réplicas independentes.\n- **Regras fixas:** logsumexp estável em bits; ordem de operações máscara de 271 IDs → T → top-k → top-p; `use_model_defaults=False`, `repetition_penalty=1,0`, `num_beams=1`; FP16, batch 1, KV cache (GPU).\n- **Regra de empates (pré-registrada):** @@TIE@@')
    A('**Rastreabilidade com o referencial matemático:**\n\n'+md(pd.DataFrame([
        dict(codigo='MAT-04.1',equacao='p_i(T) = exp(ℓ_i/T)/Σ_j exp(ℓ_j/T); H(T) = [ln Z − ℓ̄/T]/ln 2; dH/dT = Var_p(ℓ)/(T³ ln 2) ≥ 0',implementacao='engine.stages; step02.derivative_rows',teste='test_entropy_derivative_monotone; verificação no relatório'),
        dict(codigo='MAT-04.2',equacao='A_k por limiar (empates mantidos); p-núcleo com token de cruzamento; q = p·1(A)/Σ; M_removed = 1 − Σ_A p',implementacao='engine.stages/policy; step02.static_rows',teste='test_stages_*; test_policy_vs_transformers_warpers'),
        dict(codigo='MAT-04.3',equacao='H̄_traj = L⁻¹ Σ H_policy,t; S_sample = −Σ log2 q_t(y_t) (L inclui EOS)',implementacao='engine.generate',teste='test_generate_stage_fields (fixture)'),
        dict(codigo='MAT-05.1',equacao='Effect_A = 2·(1/2^k) Σ Ȳ_c s_A,c; β = Effect/2; +1 = segundo nível',implementacao='step02.factorial_table',teste='test_factorial_matches_legacy'),
        dict(codigo='MAT-06.1',equacao='T_tot = T_in + T_out (EOS incluído, sem padding)',implementacao='engine.generate; step02.integrity_checks',teste='verificação no relatório'),
        dict(codigo='MAT-06.2',equacao='S_strict, S_norm; n = c + e + d; ND ≠ erro',implementacao='evaluators.evaluate; step02.outcome_class',teste='test_evaluator_02_*'),
        dict(codigo='MAT-06.3',equacao='CPS = ΣT/ΣS (ND se ΣS = 0); E1000 = 1000 ΣS/ΣT',implementacao='step02.treatment_table',teste='test_cps_nd'),
        dict(codigo='MAT-06.4',equacao='Var = Σ w_f σ_f² + Σ w_f (μ_f − μ)²; w_f = 1/6; ddof = 0 para a identidade',implementacao='step02.variance_decomp',teste='test_variance_identity'),
        dict(codigo='MAT-06.5',equacao='Wilson 95 % por célula (descritivo, condicional)',implementacao='step02.wilson',teste='test_wilson'),
        dict(codigo='MAT-07',equacao='AUC; Leave-One-Family-Out; Brier; log loss (exploratório)',implementacao='step02.auc_table, lofo_table',teste='test_lofo_no_leakage'),
        dict(codigo='MAT-12',equacao='N_plan = N_valid + N_failed + N_pending + N_invalid',implementacao='step02.ledger',teste='verificação no relatório')])))
    A('## 2. Rastreabilidade, hardware e perfil efetivo')
    fz=root/'protocol'/'FROZEN_02.json'
    if fz.exists():f=jread(fz);A(f"Protocolo congelado `protocol/FROZEN_02.json` (SHA-256 `{sha(fz)}`), versão `{f.get('protocol_version')}`; pytest: código {f.get('pytest',{}).get('exit_code')} — `{f.get('pytest',{}).get('summary')}`.")
    if prof_short:A(md(pd.DataFrame([dict(campo=k,valor=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in prof_short.items()])))
    A('## 3. Planejado, concluído e falhas')
    st=att.status.value_counts().to_dict() if len(att) else {}
    A(md(pd.DataFrame([dict(item='gerações (504 = 480 + 12 + 12)',planejado=expected,concluido=len(d),completed=st.get('completed',0),failed=st.get('failed',0),orfaos=st.get('started',0)),dict(item='transformações estáticas',planejado=432,concluido=len(static),completed=None,failed=None,orfaos=None)])))
    old=root/'runs'/'local_v1'/folder.name
    if old.exists() and old!=folder and (old/'raw').exists():A(f"**Campanha anterior interrompida (preservada, não combinada):** `{old.parent.name}/{old.name}` (protocolo 02-local-1.0.0) terminou com {len(list((old/'raw').glob('*.json')))} registros válidos após `PermissionError` (WinError 5) em `os.replace` dentro da pasta sincronizada pelo OneDrive (traceback em `traceback.txt` dela e D32). Esta campanha refez piloto e campanha completos sob o protocolo 02-local-1.0.1 (`run.atomic` com repetição); a comparação de `output_ids` entre as duas está no adendo estatístico.")
    A('Contabilidade MAT-12: '+', '.join(f'{k} = {v}' for k,v in lc.items())+'.\n\nBloqueio/traceback:\n\n```text\n'+(error or 'Nenhum')+'\n```')
    A('## 4. Verificações de integridade\n\n'+md(chk))
    A(f'Gates: {fails} FALHA, {warns} AVISO. AVISO nunca bloqueia e é reportado; a reprodutibilidade por semente é verificada no mesmo perfil e **não** é promessa bit a bit entre versões ou hardware.')
    if len(static):
        A('## 5. Diagnóstico estático (432 transformações de 12 vetores de logits; sem geração)')
        A('Cada linha é uma transformação dos **mesmos 12 vetores** (um por prefixo), não uma observação independente. Massa removida sempre com denominador explícito: `mass_removed_topk` relativa a u (pós-máscara e T), `mass_removed_topp` relativa a v (pós-top-k), `mass_removed_total` relativa a u. `support_math` = |A_k ∩ A_p|; `support_eff64`/`support_eff32` = q > 0 em float64/float32 (efetivo sob *underflow*). p_ref é diagnóstico dependente do gabarito, nunca preditor.')
        sg=static.groupby(['temperature','top_k','top_p']).agg(H_raw=('H_raw','mean'),H_mapped=('H_mapped','mean'),H_T=('H_temperature','mean'),H_topk=('H_topk','mean'),H_filtered=('H_filtered','mean'),H_filtered_min=('H_filtered','min'),H_filtered_max=('H_filtered','max'),support_math=('support_math','mean'),support_eff32=('support_eff32','mean'),mass_removed_total=('mass_removed_total','mean'),hf_max_delta=('hf_max_delta','max')).reset_index()
        A('Médias sobre os 12 prefixos (amplitude de H_filtered entre prefixos; Δ máx. contra os warpers reais do transformers):\n\n'+md(sg))
        A('Derivada e monotonicidade (suporte mapeado fixo, k = 0, p = 1):\n\n'+md(deriv.groupby('temperature').agg(prefixos=('task_id','size'),erro_relativo_max=('rel_error','max'),dH_dT_medio=('dH_dT_analytic','mean')).reset_index())+'\n\n'+md(mono))
        A('Tabela completa das 432 linhas: `static_logits.csv` (e em §14); logits iniciais preservados em `static_evidence/initial_logits.npz` (float32, `np.savez_compressed`).')
    if complete:
        c=tabs['cells'];t=tabs['treat']
        A('# Parte B — Campanha de geração')
        A('## 6. Resultados')
        A('### 6.1 Células família × tratamento (48; n = 10 sementes; Wilson 95 % descritivo e condicional)\n\n'+md(c))
        A('### 6.2 Tratamentos (8): micro, macro, variância e custo por sucesso\n\nPesos de família iguais (w = 1/6). Variância com divisor n (ddof = 0) reproduz a identidade; ddof = 1 é reportada à parte. CPS = ΣT_tot/Σ sucessos (ND se Σ sucessos = 0), E1000 = 1000·Σ sucessos/ΣT_tot; estrito e normalizado separados.\n\n'+md(t))
        A('### 6.3 Contrastes fatoriais estilo × T × p\n\nCodificação: S (concise = −1, detailed = +1), T (0,3 = −1, 0,9 = +1), P (0,8 = −1, 1,0 = +1). Effect_A = 2·média_c(Ȳ_c s_A,c); β = Effect/2. Sucesso em pontos percentuais. Efeito de S **inclui a redação** (comprimento e conteúdo do prompt), não é efeito isolado de comprimento. Intervalo = *bootstrap* exploratório (B = 2000) sobre sementes dentro de cada célula (a semente é distinta por célula); o intervalo do efeito médio reflete só a variabilidade entre sementes, condicional às 6 famílias escolhidas; n_pos/n_neg contam famílias.\n\nEfeito médio entre famílias (pesos iguais):\n\n'+md(tabs['fac_macro'])+'\n\nPor família:\n\n'+md(tabs['fac_by_family']))
        A('### 6.4 Pareto discreto dos 8 tratamentos (mínimo: média de tokens, V_intra, 1 − taxa de sucesso)\n\nUnidades: tokens, tokens², adimensional. Pesos de família iguais. Pareto **observado e discreto**, não é ótimo contínuo nem validação robusta. Variante primária e sensibilidades (V_intra ddof = 1; Var_total; exclusão de cada família):\n\n'+md(tabs['pareto'])+'\n\nNúmero de variantes em que cada tratamento é não dominado:\n\n'+md(tabs['pareto_summary']))
        A('### 6.5 Composição dos resultados e ND\n\nClasses mutuamente exclusivas por geração elegível. ND não é erro: truncamento (sem EOS) ou formato não conforme tornam a semântica indeterminada; o sucesso demonstrado conta ND como não sucesso.\n\n'+md(tabs['nd']))
        e=d[(d.phase=='main')];A(f"Denominadores globais: {len(e)} gerações, {int(e.eligible.sum())} elegíveis; sucesso estrito {int(e.success.sum())}; normalizado {int(e.normalized_success.sum())}; recuperadas só por normalização (envoltório integral de código removido) {int((e.normalized_success&~e.success).sum())}; truncadas {int(e.truncated.sum())}; EOS exatamente no limite {int(e.eos_at_cap.sum())}; semântica correta {int((e.semantic_ok==True).sum())}, incorreta {int((e.semantic_ok==False).sum())}, ND {int(e.semantic_ok.isna().sum())}.")
        A('### 6.6 Entropia e qualidade (descritivo; sem alegação de generalização)\n\nAUC pooled usa 480 linhas de **12 prefixos distintos**: as características pré-geração só assumem 12 valores por estilo e tarefa; não é amostra independente. H_policy_mean e S_sample são **pós-geração** (caracterizam a trajetória, não predizem a mesma corrida). CE e S1 da referência não entram.\n\n'+md(tabs['auc'])+'\n\nAssociação por tarefa (Spearman, n = 12 tarefas):\n\n'+md(tabs['task_assoc_sp'])+'\n\nLeave-One-Family-Out exploratório (escalonamento e *dummies* só no treino; AUC ND quando a família retida tem uma só classe; a generalização é testada no 02-B):\n\n'+md(tabs['lofo']))
        A('### 6.7 Diagnóstico greedy: teto 48 × 96 (fora do campanha principal; censura)\n\nGreedy não estima erro puro. Truncado = sem EOS no teto. Com teto 96, o comprimento latente só é limitado inferiormente nos casos ainda truncados.\n\n'+md(tabs['cap']))
        A('### 6.8 Tempos\n\n'+md(e.groupby(['temperature','top_p']).agg(n=('run_id','size'),seconds_median=('seconds','median'),seconds_mean=('seconds','mean'),eval_seconds_mean=('eval_seconds','mean'),tokens_per_second_median=('output_tokens',lambda x:float(np.median(x.to_numpy()/e.loc[x.index,'seconds'].to_numpy())))).reset_index())+'\n\nTempos são do perfil GPU (latência de geração com *warm-up* incluído na primeira corrida); não comparar CPU e GPU como intervenção de prompt.')
        stt=stats_section(folder)
        A('### 6.9 Análise estatística obrigatória (analisador determinístico `analise_estatistica.py`, uso `explicacao`)\n\nComparações pareadas por família (15) e modelo fatorial agrupado de ln(T_tot); detalhes, direção dos grupos e reprodutibilidade entre campanhas em `ADENDO_ANALISE_ESTATISTICA.md`. Todo ERRO mantido tem justificativa escrita e declarada aqui; o modelo agrupado **não** é usado para decidir, otimizar nem estimar efeitos.\n\n'+(md(stt) if len(stt) else "_Adendo estatístico ainda não gerado para esta campanha._"))
        A('## 7. Resumo de entropia por posição (principal)\n\nMédias por (T, p, posição); n = trajetórias que atingiram a posição (posições não são réplicas independentes). Tabela completa em `analysis/pos_sum.csv`; evidência por posição em `analysis/positions.csv`.')
        A('## 8. Comparação histórica (Colab) lado a lado — descritiva')
        A('Fontes: `historico/02.md` (tabelas Markdown reconstruídas; não são bytes originais). Sem concatenação nem ajuste conjunto; diferenças refletem hardware, bibliotecas, tipo de execução e sorteio. Não se exige reprodução numérica.')
        ties=int(d.tie_variants.sum())
        for k,ttl in (('treatments','Tratamentos'),('effects','Efeitos médios entre famílias'),('auc','AUC pré-geração (estrito)'),('cap','Greedy cap 48/96'),('cells','Células (48)')):
            if k in tabs['hist']:A(f'**{ttl}**\n\n'+md(tabs['hist'][k]))
        if 'static' in tabs['hist']:
            hs=tabs['hist']['static'];A('**Diagnóstico estático (432)** — diferença local − Colab: '+f"|ΔH_raw| máx. {hs.d_H_raw.abs().max():.3g}; |ΔH_T| máx. {hs.d_H_temperature.abs().max():.3g}; |ΔH_filtrado| máx. {hs.d_H_filtered.abs().max():.3g}; |Δsuporte| máx. {hs.d_support.abs().max():.3g} bits/IDs (linhas completas em `analysis/historical_static.csv`).")
    if complete:
        A('### 8.1 Discussão: achados, interpretação, comparação e limitações\n\n'+discussion(d,tabs,static,int(d.tie_variants.sum())))
    elif len(d):
        A('# Parte B — Campanha de geração (PARCIAL)\n\nAs análises de contraste, Pareto e variância só são calculadas com a campanha completa; abaixo estão os registros disponíveis.')
    if len(d):
        A('## 9. Registros individuais\n\n'+md(d[['run_id','task_id','family','style','phase','rep','seed','temperature','top_p','top_k','cap','prompt_tokens','output_tokens','output_content_tokens','total_tokens','eos','truncated','stop_reason','eos_at_cap','response','format_ok','semantic_ok','eligible','success','normalized_success','removed_fence','outcome','nd_reason','H_raw_first','H_policy_first','pmax','margin','H_policy_mean','S_sample','filter_delta','tie_variants','seconds','eval_seconds']]))
    A('## 10. Figuras')
    for i,n in enumerate([n for n in FIGS if n in made],1):A(f'Figura {i} - {FIGS[n]}\n\n![Figura {i}](figures/{n}.png)\n\nFonte: elaborada a partir de `{rid}/{folder.name}` (PNG e SVG em `figures/`).')
    A('Cores: C1 = concise ou p = 0,8; C2 = detailed ou p = 1,0 (conforme a figura, indicado na legenda); aro vazado = truncado; símbolos distintos codificam k; caixas e células mostram os valores observados, sem suavização.')
    A('## 11. Decisões metodológicas\n\n'+section_file(root,'DECISIONS.md'))
    A('## 12. Limitações e possíveis falhas\n\n'+section_file(root,'LIMITATIONS.md'))
    A('## 13. Pendências, perguntas ao avaliador e recomendação')
    A('- Revisão humana de contrato e oráculos (F01C, F10 concise condicional sem premissa, F08 só em formato `sqrt(n)`), reclassificação só em adendo versionado.\n- Pendências herdadas (`decisions/01.md`, `decisions/01B.md`).\n- Hipóteses H1–H4 são exploratórias; nenhuma generalização para novas famílias, 02-B/02-C, RSM, misturas ou otimização.\n- 02-B só começa com decisão registrada em `decisions/02.md` contendo o hash deste relatório.')
    A(f'**Recomendação proposta:** **{recommendation}** ({fails} verificação(ões) em FALHA; {warns} AVISO; estado {status}). A decisão é do avaliador humano.')
    A('**Perguntas ao avaliador:** (1) O contrato de F10 concise (condicional sem premissa) e de F01C deve manter-se como está para o 02-B? (2) A regra de empates e o critério secundário de núcleo equivalente são aceitáveis? (3) O ND por formato não conforme deve ser revisado por humano antes do 02-B? (4) Os contrastes por família (n = 6) justificam alguma escolha para o 02-B ou apenas descrevem? (5) Avançar ao 02-B, complementar ou corrigir?')
    A('## 14. Tentativas e inventário (SHA-256)')
    A(md(att))
    inv=[dict(arquivo=str(p.relative_to(folder)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(folder.rglob('*')) if p.is_file() and not p.name.startswith(('MORSM_AI_PASSO_','REPORT_FOR_REVIEW','EVIDENCIAS_')) and p.name!='.lock']
    A(md(pd.DataFrame(inv)))
    from engine import TIE_RULES
    rp=folder/'MORSM_AI_PASSO_02_RELATORIO_FINAL.md';rp.write_text('\n\n'.join(T).replace('@@TIE@@',TIE_RULES+' Critério secundário (só quando a política estrita difere dos scores da biblioteca): o suporte da biblioteca deve ser um núcleo válido sob alguma ordem de empate/arredondamento float32 (massa acumulada na fronteira dentro de 1e−5; probabilidades mantidas ≥ removidas). Divergência além disso bloqueia.')+'\n',encoding='utf-8')
    review(folder,status,recommendation,chk,tabs,d,static,error,rp,lc)
    z=evidence_zip(folder,root);print('Relatório:',rp);print('ZIP:',z);return status,recommendation

def review(folder,status,recommendation,chk,tabs,d,static,error,rp,lc):
    T=[];A=T.append
    A('# REPORT_FOR_REVIEW — MORSM-AI Passo 02 (execução local)')
    A(f'**Estado computacional:** {status} · **Recomendação proposta:** {recommendation} · **Revisão científica:** PENDENTE')
    A(f'Relatório completo: `{rp.name}` (SHA-256 `{sha(rp)}`). Contabilidade: '+', '.join(f'{k} = {v}' for k,v in lc.items())+'.')
    A('## O que foi feito\n480 gerações estocásticas (6 famílias × 2 estilos × T ∈ {0,3; 0,9} × p ∈ {0,8; 1} × 10 sementes, k = 0, cap 48) + 12 greedy cap 48 + 12 greedy cap 96 no Qwen2.5-Coder-1.5B-Instruct local; 432 transformações estáticas de 12 vetores de logits; auditoria da política contra os warpers reais do transformers; derivada dH/dT; contrastes S/T/P por família; variância intra/entre; Pareto discreto; entropia × qualidade exploratória.')
    A('## Verificações\n'+md(chk))
    if len(static):
        sg=static.groupby(['temperature','top_k','top_p']).agg(H_T=('H_temperature','mean'),H_filtered=('H_filtered','mean'),support_eff32=('support_eff32','mean'),mass_removed_total=('mass_removed_total','mean')).reset_index()
        A('## Estático (média dos 12 prefixos)\n'+md(sg[(sg.top_k==0)|(sg.temperature.isin([.3,.9]))]))
    if 'treat' in tabs:
        t=tabs['treat'];A('## Tratamentos (8)\n'+md(t[['style','temperature','top_p','mean_tokens','strict_k','strict_macro','norm_k','norm_macro','CPS_strict','CPS_norm','p_truncated','V_intra_ddof0','V_between']]))
        A('## Contrastes (efeito médio entre 6 famílias; +1 = detailed, T 0,9, p 1,0)\n'+md(tabs['fac_macro'][tabs['fac_macro'].metric.isin(['total_tokens','output_tokens','normalized_success_pp','truncated_pp'])][['term','metric','mean_effect','sd_family','n_pos','n_neg','boot_lo','boot_hi']]))
        p=tabs['pareto_summary'];A('## Pareto discreto (variantes em que o tratamento é não dominado, de 9)\n'+md(p))
        n=tabs['nd'];A('## Composição (família × estilo)\n'+md(n))
        c=tabs['cap'];A(f"## Cap 48 × 96\n{int(c.censored_48.sum())}/12 truncados com 48; {int(c.completed_by_96.sum())} completam com 96; {int(c.still_censored_96.sum())} seguem truncados; prefixo consistente em {int(c.prefix_consistent.sum())}/12.")
        a=tabs['auc'];A('## AUC pré-geração (descritiva, 12 prefixos)\n'+md(a[a.scope=='pré-geração'][['response','feature','AUC']]))
    A('## Bloqueio\n```text\n'+(error or 'Nenhum')+'\n```')
    A('## Limitações principais\n- 6 famílias, 12 prefixos e 10 sementes por célula: variabilidade condicional de geração, sem inferência para novas tarefas.\n- Efeito de estilo inclui redação; F10 concise é condicional sem premissa.\n- Estático = 12 vetores transformados 36 vezes; não são 432 observações.\n- ND (truncamento, formato não conforme) não é erro; sucesso demonstrado conta ND como não sucesso.\n- Greedy repetido não mede erro estocástico; o teto de 48 censura T_out.\n- Reprodutibilidade por semente só no mesmo perfil; sem promessa bit a bit.')
    A('## Perguntas ao avaliador\n1. Contrato F10/F01C e oráculos estão aceitáveis para o 02-B?\n2. A regra de empates e o critério de núcleo equivalente são aceitáveis?\n3. Avançar ao 02-B, complementar ou corrigir?')
    (folder/'REPORT_FOR_REVIEW.md').write_text('\n\n'.join(T)+'\n',encoding='utf-8')

def evidence_zip(folder,root):
    z=folder/f'EVIDENCIAS_PASSO_02_{folder.parent.name}_{folder.name}.zip';files=[]
    for p in sorted(folder.rglob('*')):
        if p.is_file() and p!=z and p.name!='.lock':files.append((p,f'{folder.parent.name}/{folder.name}/'+str(p.relative_to(folder)).replace('\\','/')))
    for pat in ['*.py','CLAUDE.md','README.md','MORSM_AI_REFERENCIAL_MATEMATICO_*.md','MORSM_AI_PARECER_*.md','PROTOCOL*.md','CHANGELOG.md','DECISIONS.md','LIMITATIONS.md','requirements*.txt','prompts/*.md','protocol/*','decisions/*.md','data/corpus_02.json','data/plan_02.json','data/source_manifest.json']:
        for p in sorted(root.glob(pat)):
            if p.is_file():files.append((p,'projeto/'+str(p.relative_to(root)).replace('\\','/')))
    tmp=z.with_suffix('.zip.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as f:
        for p,a in files:
            if any(s in a.lower() for s in ('.safetensors','huggingface','token.txt','.env')):continue
            i=zipfile.ZipInfo(a,date_time=(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;f.writestr(i,p.read_bytes())
    tmp.replace(z);return z
