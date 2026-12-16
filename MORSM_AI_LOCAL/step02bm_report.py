"""Passo 02-B.M — figuras, adendo estatístico (analisador obrigatório), relatórios e ZIP, a partir APENAS das tabelas salvas por step02bm.py.
Nenhum recálculo de modelos; nenhuma inferência; nenhum dado sintético nas tabelas científicas."""
import json, math, subprocess, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
import step02bm as M
from step01 import md

C1,C2,C3,C4,C5,C6,C7,C8='#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17','#6a4ce2','#ec4647';GREY='#8c8c8c';INK='#191919';INK2='#666666'
ANALYZER=Path.home()/'.claude'/'skills'/'academic-q1'/'scripts'/'analise_estatistica.py'
FIGS=[('M-F01','MF01_covariance_spectrum','Correlação de Pearson e espectro antes e depois do Ledoit–Wolf'),
      ('M-F02','MF02_pca_prefixes','PCA pré-geração com elipses ilustrativas'),
      ('M-F03','MF03_oof_distance_by_family','Distância D²_LW fora da amostra por família'),
      ('M-F04','MF04_method_agreement','Concordância entre as geometrias'),
      ('M-F05','MF05_distance_quintiles','Desfechos por quintil de distância'),
      ('M-F06','MF06_predictive_comparison','Comparação preditiva por esquema'),
      ('M-F07','MF07_calibration','Calibração com bins ocupados'),
      ('M-F08','MF08_risk_coverage','Risco–cobertura e Brier seletivo'),
      ('M-F09','MF09_F08_diagnostic','Diagnóstico de F08 antes e depois da geração'),
      ('M-F10','MF10_reference_sensitivity','Sensibilidade da referência')]
MODEL_LABEL={'A':'A prevalência','B':'B operacional','C':'C + pré-geração','D_LW':'D_LW (C + D²_LW)','D_E':'D_E (C + D²_E)','D_M':'D_M (C + D²_M)','D_PCA':'D_PCA (C + T², Q)',
             'D_kNN':'D_kNN (C + kNN)','C_quad':'C_quad (C + quadráticos)','D_LW_loio':'D_LW_loio (sensib.)','D_LW3':'D_LW3 (3 atributos)'}
SCHEME_LABEL={'GROUP':'CV agrupada por instância (5)','LOFO':'LOFO (família retida)','EXT':'Externo retrospectivo'}
def rd(w,name,folder='analysis'):return pd.read_csv(Path(w)/folder/name,low_memory=False)
def f4(v,n=4):
    try:return '—' if v is None or (isinstance(v,float) and not np.isfinite(v)) else f'{float(v):.{n}f}'
    except (TypeError,ValueError):return str(v)

def load(w):
    t={k:rd(w,k+'.csv') for k in ['audit_source','distance_scores','thresholds','covariance_diagnostics','fold_manifest','fit_coefficients','pred_metrics','pred_metrics_family','pred_reliability',
                                   'criteria','reproduction_abc','bootstrap_deltas','m05_origin_folds','m05_origin','oof_variant_scores','m06_association','m06_quintiles','risk_coverage','m08_scores',
                                   'm08_abstention','m08_by_family','family_diagnostics','post_gen_scores','sensitivity','integrity_checks','gate_scientific','decisions','runtime','p_thresholds']}
    t['refit']=rd(w,'refit_bootstrap.csv') if (Path(w)/'analysis'/'refit_bootstrap.csv').stat().st_size>2 else pd.DataFrame()
    for k in ['refit_bootstrap_grouped','integrity_addendum','pred_metrics_instance','m08_by_condition','test_results','runtime_addendum']:t[k]=rd(w,k+'.csv')
    t['addendum']=json.loads((Path(w)/'analysis'/'addendum.json').read_text(encoding='utf-8'))
    for k in ['prefix_features','cell_outcomes','generation_outcomes']:t[k]=rd(w,k+'.csv','data')
    t['balance']=json.loads((Path(w)/'analysis'/'balance.json').read_text(encoding='utf-8'));t['status']=json.loads((Path(w)/'STATUS.json').read_text(encoding='utf-8'))
    t['profile']=json.loads((Path(w)/'profile_02bm.json').read_text(encoding='utf-8'));return t

def ref_geometry(t):
    """The all-dev reference (EXT) re-derived from the saved center/scale/S (no refit of any model)."""
    c=t['covariance_diagnostics'];r=c[(c.scheme=='EXT')&(c.reference=='pré-geração 4 atributos')].iloc[0]
    S=np.array(json.loads(r.S)).reshape(4,4);ctr=np.array(json.loads(r.center));sc=np.array(json.loads(r.scale));return r,S,ctr,sc

# ------------------------------------------------------------------ figures
def figures(w,t):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.collections import PathCollection
    from matplotlib.lines import Line2D
    from matplotlib.patches import Ellipse
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'svg.hashsalt':'morsm02bm','axes.axisbelow':True,
                         'text.color':INK,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2})
    fd=Path(w)/'figures';fd.mkdir(exist_ok=True);made=[];checks=[]
    def pts(ax):return sum(len(c.get_offsets()) for c in ax.collections if isinstance(c,PathCollection))
    def expect(n,got,want):
        checks.append(dict(figure=n,marks=got,expected=want,ok=bool(got==want)))
        if got!=want:raise AssertionError(f'{n}: {got} marcas desenhadas, esperado {want}')
    def save(fig,name,rect=None):
        fig.tight_layout(rect=rect) if rect else fig.tight_layout();fig.savefig(fd/(name+'.png'),dpi=160);fig.savefig(fd/(name+'.svg'),metadata={'Date':None});plt.close(fig);made.append(name)
    pf=t['prefix_features'];vs=t['oof_variant_scores'];r,S,ctr,sc=ref_geometry(t);lab=['T_in','H_raw,1','p_max','margem']
    # M-F01
    fig,ax=plt.subplots(1,2,figsize=(9.5,3.8));im=ax[0].imshow(S,vmin=-1,vmax=1,cmap='RdBu_r');ax[0].grid(False)
    for i in range(4):
        for j in range(4):ax[0].text(j,i,f'{S[i,j]:.2f}',ha='center',va='center',fontsize=8,color='white' if abs(S[i,j])>.6 else INK)
    ax[0].set_xticks(range(4),lab);ax[0].set_yticks(range(4),lab);ax[0].set_title(f'Pearson (variáveis padronizadas), n = {int(r.n_ref)} variantes dev',fontsize=9);fig.colorbar(im,ax=ax[0],shrink=.8)
    e=np.array(json.loads(r.eig));el=np.array(json.loads(r.eig_lw));x=np.arange(1,5)
    ax[1].plot(x,e,'o-',color=C1,lw=2,ms=6);ax[1].plot(x,el,'s-',color=C2,lw=2,ms=6);ax[1].set_yscale('log');ax[1].set_xticks(x);ax[1].set_xlabel('componente');ax[1].set_ylabel('autovalor (escala log)')
    ax[1].text(x[-1],e[-1],f'  S  (κ = {r.kappa:.3g})',color=INK,va='center',fontsize=8);ax[1].text(x[-1],el[-1],f'  S_LW  (κ = {r.kappa_lw:.3g}, λ = {r.lw_shrinkage:.3f})'.replace('.',','),color=INK,va='bottom',fontsize=8)
    ax[1].set_xlim(.7,6.2);ax[1].set_title('Espectro antes e depois do shrinkage',fontsize=9);expect('M-F01',len(ax[0].texts)+len(ax[1].lines),18);save(fig,'MF01_covariance_spectrum')
    # M-F02
    w_,V=np.linalg.eigh(S);o=np.argsort(w_)[::-1];lam,V=w_[o],V[:,o]
    U=(pf[M.ATTRS].to_numpy(float)-ctr)/sc;ub=U[(pf.split=='dev').to_numpy()].mean(0);Aa=(U-ub)@V
    fig,ax=plt.subplots(figsize=(6.4,5));dv=(pf.split=='dev').to_numpy();f8=(pf.family=='F08').to_numpy()
    ax.scatter(Aa[dv&~f8,0],Aa[dv&~f8,1],s=14,color=C1,alpha=.75,edgecolor='white',lw=.4);ax.scatter(Aa[dv&f8,0],Aa[dv&f8,1],s=26,marker='D',color=C1,edgecolor=INK,lw=.6)
    ax.scatter(Aa[~dv,0],Aa[~dv,1],s=16,marker='^',color=C2,alpha=.85,edgecolor='white',lw=.4)
    for k,ls in ((2.0,'--'),(3.0,':')):ax.add_patch(Ellipse((0,0),2*k*math.sqrt(lam[0]),2*k*math.sqrt(lam[1]),fill=False,ls=ls,color=GREY,lw=1))
    ax.set_xlabel(f'PC1 ({lam[0]/lam.sum()*100:.1f} % da variância)');ax.set_ylabel(f'PC2 ({lam[1]/lam.sum()*100:.1f} %)')
    ax.legend([Line2D([],[],marker='o',color=C1,lw=0),Line2D([],[],marker='D',color=C1,mec=INK,lw=0),Line2D([],[],marker='^',color=C2,lw=0),Line2D([],[],ls='--',color=GREY),Line2D([],[],ls=':',color=GREY)],
              ['dev (216)','F08 (dev)','externas (96)','elipse 2 DP (ilustrativa)','elipse 3 DP (ilustrativa)'],frameon=False,fontsize=8,loc='best')
    expect('M-F02',pts(ax),312);save(fig,'MF02_pca_prefixes')
    # M-F03
    lw=vs[vs.method=='LW'].copy();fams=M.DEV_FAMILIES+M.EXT_FAMILIES;fig,ax=plt.subplots(figsize=(9,4));rng=np.random.default_rng(0);n=0
    for i,f in enumerate(fams):
        v=lw[lw.family==f].score.to_numpy();c=C1 if f in M.DEV_FAMILIES else C2
        ax.boxplot([v],positions=[i],widths=.55,showfliers=False,patch_artist=True,boxprops=dict(facecolor='none',edgecolor=GREY),medianprops=dict(color=INK),whiskerprops=dict(color=GREY),capprops=dict(color=GREY))
        ax.scatter(i+rng.uniform(-.18,.18,len(v)),v,s=12,color=c,alpha=.8,edgecolor='white',lw=.3);n+=len(v)
    th=t['thresholds'];q95=float(th[(th.scheme=='EXT')&(th.method=='LW')].q95.iloc[0]);ax.axhline(q95,ls='--',color=GREY,lw=1);ax.text(len(fams)-.5,q95,f' q95 da referência dev completa = {q95:.2f}'.replace('.',','),fontsize=8,va='bottom',ha='right',color=INK2)
    ax.set_yscale('log');ax.set_xticks(range(len(fams)),fams);ax.set_ylabel('D²_LW fora da amostra (escala log)');ax.axvline(5.5,color='#cccccc',lw=1)
    ax.text(2.5,ax.get_ylim()[1],'desenvolvimento (OOF por dobra GROUP)',ha='center',va='top',fontsize=8,color=INK2);ax.text(7.5,ax.get_ylim()[1],'externas (referência dev completa)',ha='center',va='top',fontsize=8,color=INK2)
    expect('M-F03',n,312);save(fig,'MF03_oof_distance_by_family')
    # M-F04
    meths=['E','M','LW','PCA_T2','PCA_Q','kNN'];wd=vs.pivot_table(index='task_id',columns='method',values='score');avail=[m for m in meths if m in wd and wd[m].notna().all()]
    R=wd[avail].corr(method='spearman').to_numpy();fig,ax=plt.subplots(1,2,figsize=(10,4.2));im=ax[0].imshow(R,vmin=-1,vmax=1,cmap='RdBu_r');ax[0].grid(False)
    for i in range(len(avail)):
        for j in range(len(avail)):ax[0].text(j,i,f'{R[i,j]:.2f}',ha='center',va='center',fontsize=8,color='white' if abs(R[i,j])>.6 else INK)
    nm={'E':'D²_E','M':'D²_M','LW':'D²_LW','PCA_T2':'T²_r','PCA_Q':'Q_r','kNN':'kNN'};ax[0].set_xticks(range(len(avail)),[nm[m] for m in avail],rotation=30);ax[0].set_yticks(range(len(avail)),[nm[m] for m in avail])
    ax[0].set_title('Spearman entre escores OOF (312 variantes)',fontsize=9);fig.colorbar(im,ax=ax[0],shrink=.8)
    rk=wd[avail].rank();sp=pf.set_index('task_id').loc[rk.index,'split'].to_numpy()
    ax[1].scatter(rk.loc[sp=='dev','E'],rk.loc[sp=='dev','LW'],s=10,color=C1,alpha=.75);ax[1].scatter(rk.loc[sp=='ext','E'],rk.loc[sp=='ext','LW'],s=12,marker='^',color=C2,alpha=.85)
    ax[1].set_xlabel('posto de D²_E');ax[1].set_ylabel('posto de D²_LW');ax[1].legend(['dev','externas'],frameon=False,fontsize=8)
    expect('M-F04',pts(ax[1]),312);save(fig,'MF04_method_agreement')
    # M-F05
    q=t['m06_quintiles'];q=q[q.method=='LW'];fig,ax=plt.subplots(1,2,figsize=(9,3.8),sharey=True);nl=0
    for a,s in zip(ax,('dev','ext')):
        g=q[q.split==s].sort_values('quintil');a.plot(g.quintil,g.normalized_rate,'o-',color=C1,lw=2);a.plot(g.quintil,g.truncated_rate,'s-',color=C2,lw=2);nl+=2
        for x_,y_,n_ in zip(g.quintil,g.normalized_rate,g.n):a.annotate(f'n={n_}',(x_,y_),textcoords='offset points',xytext=(0,6),ha='center',fontsize=7,color=INK2)
        a.set_xticks([1,2,3,4,5]);a.set_xlabel('quintil de D²_LW OOF (1 = mais típico)');a.set_title('desenvolvimento (216 variantes)' if s=='dev' else 'externas (96 variantes)',fontsize=9);a.set_ylim(-.03,1.05)
    ax[0].set_ylabel('taxa por variante (média das 2 T)');fig.legend([Line2D([],[],color=C1,marker='o'),Line2D([],[],color=C2,marker='s')],['sucesso normalizado','truncamento'],loc='upper center',ncol=2,frameon=False)
    expect('M-F05',nl,4);save(fig,'MF05_distance_quintiles',rect=(0,0,1,.92))
    # M-F06
    pm=t['pred_metrics'];pm=pm[pm.response==M.PRIMARY];fig,ax=plt.subplots(2,3,figsize=(11,6.2),sharey=True);ys=list(range(len(M.MODELS)));nn=0;want=0
    for j,s in enumerate(M.SCHEMES):
        g=pm[pm.scheme==s].set_index('model').reindex(M.MODELS)
        for i,(met,col) in enumerate((('Brier',C1),('AUC',C2))):
            v=g[met].to_numpy(float);ok=np.isfinite(v);ax[i,j].scatter(v[ok],np.array(ys)[ok],s=28,color=col,zorder=3);nn+=pts(ax[i,j]);want+=int(ok.sum())
            ref=g.at['C',met]
            if np.isfinite(ref):ax[i,j].axvline(ref,color=GREY,ls='--',lw=1)
            ax[i,j].set_title(f'{SCHEME_LABEL[s]} — {met}',fontsize=8.5)
    ax[0,0].set_yticks(ys,[MODEL_LABEL[m] for m in M.MODELS]);ax[1,0].set_yticks(ys,[MODEL_LABEL[m] for m in M.MODELS]);ax[0,0].invert_yaxis()
    for a in ax[0]:a.set_xlabel('Brier (menor é melhor)')
    for a in ax[1]:a.set_xlabel('AUC agrupada (maior é melhor)')
    expect('M-F06',nn,want);save(fig,'MF06_predictive_comparison')
    # M-F07
    rel=t['pred_reliability'];rel=rel[(rel.response==M.PRIMARY)&(rel.model.isin(['C','D_LW']))];fig,ax=plt.subplots(2,3,figsize=(11,6),gridspec_kw=dict(height_ratios=[2.2,1]));tot=0;want=0
    for j,s in enumerate(M.SCHEMES):
        for k,(m,col,mk) in enumerate((('C',C1,'o'),('D_LW',C2,'s'))):
            g=rel[(rel.scheme==s)&(rel.model==m)];o=g[g.n>0];ax[0,j].plot(o.mean_pred,o.obs_rate,marker=mk,color=col,lw=1.5,ms=5);want+=len(o);tot+=len(o)
            ax[1,j].bar(g.bin_lo+.025+.05*k,g.n,width=.045,color=col,align='edge')
        ax[0,j].plot([0,1],[0,1],color=GREY,ls='--',lw=1);ax[0,j].set_xlim(0,1);ax[0,j].set_ylim(0,1);ax[0,j].set_title(SCHEME_LABEL[s],fontsize=9);ax[0,j].set_xlabel('probabilidade prevista média do bin');ax[1,j].set_xlabel('bin fixo de p̂');ax[1,j].set_xlim(0,1)
    ax[0,0].set_ylabel('taxa observada');ax[1,0].set_ylabel('gerações no bin')
    fig.legend([Line2D([],[],color=C1,marker='o'),Line2D([],[],color=C2,marker='s')],['C','D_LW'],loc='upper center',ncol=2,frameon=False)
    expect('M-F07',sum(len(l.get_xdata()) for a in ax[0] for l in a.lines if l.get_linestyle()!='--'),want);save(fig,'MF07_calibration',rect=(0,0,1,.94))
    # M-F08
    rc=t['risk_coverage'];sty={'LW':(C1,'o'),'E':(C3,'^'),'kNN':(C4,'D'),'fail':(C2,'s')};fig,ax=plt.subplots(2,3,figsize=(11,6),sharex=True);got=0;want=0
    for j,s in enumerate(M.SCHEMES):
        for k,(col,mk) in sty.items():
            g=rc[(rc.scheme==s)&(rc.score==k)&(rc['quantile']!='todos')].copy();g['q']=g['quantile'].astype(float);g=g.sort_values('q');g=g[g.n_accepted>0]
            ax[0,j].plot(g.coverage,g.risk,marker=mk,color=col,lw=1.5,ms=4);ax[1,j].plot(g.coverage,g.sel_brier,marker=mk,color=col,lw=1.5,ms=4);want+=2*len(g)
        a0=rc[(rc.scheme==s)&(rc.score=='LW')&(rc['quantile']=='todos')].iloc[0];ax[0,j].axhline(a0.risk,color=GREY,ls='--',lw=1);ax[1,j].axhline(a0.sel_brier,color=GREY,ls='--',lw=1)
        ax[0,j].set_title(SCHEME_LABEL[s],fontsize=9);ax[1,j].set_xlabel('cobertura (fração aceita)')
        got+=sum(len(l.get_xdata()) for a in ax[:,j] for l in a.lines if l.get_linestyle()!='--')
    ax[0,0].set_ylabel('risco seletivo (falha entre aceitos)');ax[1,0].set_ylabel('Brier seletivo do modelo C')
    fig.legend([Line2D([],[],color=c,marker=m_) for c,m_ in sty.values()]+[Line2D([],[],color=GREY,ls='--')],['D²_LW','D²_E','kNN','1 − p̂','aceitar todos'],loc='upper center',ncol=5,frameon=False)
    expect('M-F08',got,want);save(fig,'MF08_risk_coverage',rect=(0,0,1,.94))
    # M-F09
    ds=t['distance_scores'];lo=ds[(ds.scheme=='LOFO')&(ds.role=='heldout')&(ds.method=='LW')];post=t['post_gen_scores'];pl=post[post.reference=='LOFO (sem a família)']
    fig,ax=plt.subplots(1,2,figsize=(10,4));n1=n2=0
    for i,f in enumerate(M.DEV_FAMILIES):
        col=C8 if f=='F08' else C1;v=lo[lo.family==f].score.to_numpy();ax[0].scatter(i+rng.uniform(-.18,.18,len(v)),v,s=14,color=col,alpha=.8);n1+=len(v)
        ax[0].hlines(np.median(v),i-.3,i+.3,color=INK,lw=1.5);u=pl[pl.family==f].LW.to_numpy();ax[1].scatter(i+rng.uniform(-.18,.18,len(u)),u,s=12,color=col,alpha=.8);n2+=len(u);ax[1].hlines(np.median(u),i-.3,i+.3,color=INK,lw=1.5)
    for a,tt,yl in ((ax[0],'pré-geração: D²_LW, referência sem a família (4 atributos)','D²_LW (escala log)'),(ax[1],'pós-geração: D²_LW por célula, referência sem a família','D²_LW pós-geração (escala log)')):
        a.set_yscale('log');a.set_xticks(range(6),M.DEV_FAMILIES);a.set_title(tt,fontsize=8.5);a.set_ylabel(yl)
    expect('M-F09',(n1,n2),(216,432));save(fig,'MF09_F08_diagnostic')
    # M-F10
    se=t['sensitivity'];se=se[~se.variant.str.startswith('primária')].reset_index(drop=True);fig,ax=plt.subplots(figsize=(8.5,4.4));y=np.arange(len(se))
    ax.barh(y,se.spearman_vs_primary.fillna(0),color=C1,height=.55);fa=se.flag95_agreement.to_numpy(float);ok=np.isfinite(fa);ax.scatter(fa[ok],y[ok],marker='D',color=C2,s=30,zorder=3)
    ax.axvline(M.STAB_RHO,color=GREY,ls='--',lw=1);ax.set_yticks(y,se.variant,fontsize=8);ax.invert_yaxis();ax.set_xlim(min(0,float(np.nanmin(se.spearman_vs_primary))-.05),1.05);ax.set_xlabel('Spearman vs referência primária (barras) e concordância da sinalização q95 (losangos)')
    ax.text(M.STAB_RHO,-.8,f' limiar de estabilidade {M.STAB_RHO:.2f}'.replace('.',','),fontsize=7.5,color=INK2)
    expect('M-F10',len(ax.patches)+pts(ax),len(se)+int(ok.sum()));save(fig,'MF10_reference_sensitivity')
    return made,pd.DataFrame(checks)

# ------------------------------------------------------------------ mandatory statistical analyzer (academic-q1), explanation use only
def _an(args):
    r=subprocess.run([sys.executable,'-I',str(ANALYZER),*args,'--quiet'],capture_output=True,text=True,encoding='utf-8',errors='replace');return r.returncode
def stats_addendum(w,t):
    """Per-instance Brier (OOF, primary response) of D_LW vs C, D_E and C_quad, paired by instance, in each scheme. `grupos` mode, use = explicacao."""
    sd=Path(w)/'analysis'/'stats';sd.mkdir(parents=True,exist_ok=True)
    p=rd(w,'model_predictions.csv');p=p[(p.response==M.PRIMARY)&(p.model.isin(['C','D_LW','D_E','C_quad']))];p['se']=(p.p-p.y)**2
    inst=p.groupby(['scheme','instance','model']).se.mean().reset_index();rows=[]
    for s in M.SCHEMES:
        for other in ('C','D_E','C_quad'):
            g=inst[(inst.scheme==s)&(inst.model.isin(['D_LW',other]))].rename(columns={'instance':'bloco','se':'brier','model':'modelo'})[['bloco','modelo','brier']]
            f=sd/f'in_{s}_DLW_vs_{other}.csv';g.to_csv(f,index=False);nome=f'passo02bm_{s}_DLW_vs_{other}'
            rc=_an(['grupos','--dados',str(f),'--valor','brier','--grupo','modelo','--bloco','bloco','--uso','explicacao','--nome',nome,'--saida',str(sd)])
            j=json.loads((sd/f'{nome}.json').read_text(encoding='utf-8'));wv=g.pivot(index='bloco',columns='modelo',values='brier');dlt=wv['D_LW']-wv[other]
            rs=j.get('resumo') or {}
            rows.append(dict(esquema=s,comparacao=f'Brier por instância: D_LW − {other}',n_instancias=len(wv),diferenca_media=f'{dlt.mean():+.5f}',instancias_D_LW_menor_maior=f'{int((dlt<0).sum())}/{int((dlt>0).sum())}',
                             teste=rs.get('teste','—'),p=rs.get('p',math.nan),efeito=rs.get('efeito','—'),
                             veredito=j['veredito'],achados='; '.join(f"{a['severidade']} {a['codigo']}: {a['achado']}" for a in j['achados']) or '—',codigo_saida=rc))
    df=pd.DataFrame(rows);T=[]
    T.append('# Adendo — análise estatística obrigatória do Passo 02-B.M')
    T.append(f'Ferramenta: `analise_estatistica.py` (skill academic-q1), modo `grupos`, uso `explicacao`: nenhuma decisão, otimização ou escolha de modelo depende destes testes; o critério de D_LW está congelado em `PROTOCOL_02BM.md` §9 e é avaliado por estimativas pontuais agregadas com IC bootstrap. Entradas e saídas completas: `analysis/stats/`.')
    T.append('**Unidade.** O valor de cada instância é o Brier médio das suas gerações (previsões fora da amostra da resposta primária, sucesso normalizado); os dois modelos são pareados por instância (54 no desenvolvimento, 24 nas externas). As instâncias de uma família não são independentes entre si; o IC bootstrap de instâncias dentro da família do relatório continua sendo a referência. Nenhum p-valor trata gerações como independentes.')
    T.append(md(df))
    T.append('**Leitura conjunta com o relatório.** O teste do analisador compara a distribuição das diferenças por instância (cada instância pesa igual; teste de postos quando os dados não são normais); o IC do relatório é do Brier agregado de todas as gerações, com bootstrap de instâncias dentro da família. São estimandos diferentes e podem divergir: no LOFO, por exemplo, o IC agregado de D_LW − C exclui zero (D_LW pior), enquanto o teste por instância não detecta diferença. Em nenhuma das duas leituras D_LW melhora C de forma detectável no desenvolvimento.')
    nerr=int(df.achados.str.contains('ERRO').sum());T.append(f'Resumo: {len(df)} comparações; códigos de saída {sorted(set(df.codigo_saida))}; comparações com algum ERRO: {nerr}. '+('Nenhum ERRO a justificar.' if nerr==0 else 'Os ERROs estão listados acima; nenhum resultado desta tabela é usado para decidir.'))
    out=Path(w)/'ADENDO_ANALISE_ESTATISTICA_02BM.md';out.write_text('\n\n'.join(T)+'\n',encoding='utf-8');return df,out

def pendencias(w):
    T=['# Adendo — pendências do parecer do Passo 02-B (registro exigido pelo protocolo do 02-B.M, §0)',
       'O protocolo do 02-B.M manda ler `MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md` e fazer, em adendo separado e sem modificar evidência primária, as correções derivadas obrigatórias desse parecer.',
       '**Situação:** o arquivo não existe no projeto. Busca feita em 2026-12-16 em `MORSM-AI/` (recursiva) e em `Downloads/`. Como o conteúdo do parecer não está disponível, **nenhuma correção obrigatória pôde ser identificada nem executada**. Nada foi inferido nem inventado a partir do título do arquivo.',
       '**Pendências conhecidas do próprio relatório do 02-B** (não são as do parecer; listadas para o avaliador decidir):',
       '1. Revisão humana dos contratos, dos oráculos e da amostra ND (`analysis/nd_sample.csv` do 02-B).\n2. As 346 divergências do F08 entre o oráculo independente e o avaliador primário (expressões que o primário marca como ND).\n3. Análise 1.0.1 e decisão D44 do 02-B (pós-campanha, declaradas).\n4. Top-k não testado; as famílias externas reaproveitam tipos de saída.\n5. Sobreposição de rótulos na figura G04 do 02-B (estética; não alterada para não tocar em artefato entregue).\n6. `decisions/02B.md` (aceitação do relatório do 02-B com hash) ainda não existe; é pré-requisito do 02-C.',
       '**O que este adendo não faz:** não altera nenhum arquivo do 02-B, não reclassifica respostas e não autoriza o 02-C.']
    out=Path(w)/'ADENDO_PENDENCIAS_02B.md';out.write_text('\n\n'.join(T)+'\n',encoding='utf-8');return out

# ------------------------------------------------------------------ numbers used in the narrative (all read from the saved tables)
def facts(t):
    F={};pm=t['pred_metrics'];P=pm[pm.response==M.PRIMARY].set_index(['scheme','model'])
    F['P']=P;F['crit']=t['criteria'];c=F['crit'];F['dlw']=c[c.model=='D_LW'].set_index('scheme')
    bd=t['bootstrap_deltas'];F['bd']=bd[bd.response==M.PRIMARY].set_index(['scheme','pair','metric'])
    F['gate']=t['gate_scientific'].set_index('item');F['m05']=t['m05_origin'].set_index('method');F['ab']=t['m08_abstention'].set_index(['scheme','score'])
    F['rc']=t['risk_coverage'];F['fp']=t['family_diagnostics'];F['sens']=t['sensitivity'];F['m06']=t['m06_association'];F['post']=t['post_gen_scores']
    cov=t['covariance_diagnostics'];F['ref']=cov[(cov.scheme=='EXT')&(cov.reference=='pré-geração 4 atributos')].iloc[0];F['pre']=cov[cov.reference=='pré-geração 4 atributos']
    F['repro']=t['reproduction_abc'];F['refit']=t['refit_bootstrap_grouped'];F['refit_old']=t['refit'];F['integ']=t['integrity_checks'];F['iadd']=t['integrity_addendum']
    TAUT=('rótulos e custos iguais aos históricos','modelos sem previsão finita (ND declarados)')   # fixed-True rows of the main run (D48): not counted
    F['integ_eff']=F['integ'][~F['integ'].check.isin(TAUT)];F['taut']=TAUT;tr=t['test_results'];F['tests']=f"{int((tr.outcome=='passed').sum())}/{len(tr)}"
    assert F['iadd'].ok.all(),'adendo com verificação reprovada'
    # guards: the narrative below states these directions; a different result must not be described with these words
    assert not F['dlw'].cumpre.astype(bool).any(),'narrativa supõe D_LW sem cumprir o critério'
    assert F['gate'].estado.str.contains('PROMISSOR').sum()==0,'narrativa supõe nenhum item PROMISSOR'
    return F
def ci_txt(F,s,pair,met,n=4):
    r=F['bd'].loc[(s,pair,met)];return f"{r.estimate:+.{n}f} [{r.lo:+.{n}f}; {r.hi:+.{n}f}]"
def lw_fam(F,ref,f,col):
    x=F['fp'];return float(x[(x.method=='LW')&(x.reference.str.startswith(ref))&(x.family==f)][col].iloc[0])
def rc_pt(F,s,score,q):
    r=F['rc'];r=r[(r.scheme==s)&(r.score==score)&(r['quantile'].astype(str)==str(q))].iloc[0];return r

# ------------------------------------------------------------------ final report
REPORT='MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md';REVIEW='MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW.md'
def fig(A,code,text_before=None):
    name,title=[(n,ti) for c,n,ti in FIGS if c==code][0]
    if text_before:A(text_before)
    A(f'<p align="center">Figura {code} - {title}</p>\n\n![{title}](figures/{name}.png)\n\nFonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).')
def part_a(t,F,src,run_id,A):
    P=F['P'];r=F['ref'];st=t['status']['status'];prof=t['profile'];fz=json.loads((M.ROOT/'protocol'/'FROZEN_02BM.json').read_text(encoding='utf-8'));fa=json.loads((M.ROOT/'protocol'/'FROZEN_02BM_amend1.json').read_text(encoding='utf-8'))
    A('# MORSM-AI — Passo 02-B.M: diagnóstico multivariado por Mahalanobis — relatório final')
    A(f'**Protocolo** `{M.PROTOCOL_VERSION}` · **análise** `{M.ANALYSIS_VERSION}` · **run-id** `{run_id}` · **perfil** CPU ({prof["processor"] or "x86-64"}, {prof["cpu_count"]} threads lógicas; NumPy {prof["numpy"]}, scikit-learn {prof["sklearn"]}, SciPy {prof["scipy"]}) · '
      f'**estado computacional** `{st}` · **revisão científica:** pendente · **recomendação proposta:** PASS COM RESSALVAS (integridade aprovada; Mahalanobis sem valor preditivo demonstrado).')
    A('## 0. Resumo')
    d=F['dlw'];g=F['gate']
    A('- **Natureza.** Reanálise retrospectiva e exploratória das 3120 gerações primárias reais do Passo 02-B (216 variantes de desenvolvimento e 96 externas). Nenhuma geração nova, nenhum modelo de linguagem carregado; tudo em CPU. As famílias externas já tinham sido vistas no 02-B: **nada aqui é confirmação externa independente**.\n'
      f'- **Integridade.** Auditoria da origem 23/23; atributos pré-geração exatamente invariantes nas 10 gerações de cada variante; A/B/C reproduzem o 02-B (máx. |ΔBrier| {F["repro"].d_Brier.max():.1e}, C escolhido igual em {int(F["repro"].C_equal.sum())}/{len(F["repro"])} ajustes); teste metamórfico de vazamento aprovado nas 12 dobras externas; manifesto da origem idêntico antes e depois; {int(F["integ_eff"].ok.sum())}/{len(F["integ_eff"])} verificações efetivas da execução principal e {int(F["iadd"].ok.sum())}/{len(F["iadd"])} do adendo pós-revisão OK; testes {F["tests"]}.\n'
      '- **Revisão adversarial.** Uma revisão independente confirmou o aninhamento e os números, e apontou um vazamento no bootstrap com reajuste congelado, itens do protocolo não feitos e duas verificações de integridade que não podiam falhar. Tudo foi tratado num adendo pós-revisão declarado (D48), sem recalcular a execução principal; o resultado principal não muda.\n'
      f'- **Resultado principal (negativo).** O modelo D_LW (C + D²_LW) **não cumpre** o critério congelado em nenhum esquema. Brier de D_LW vs C: GROUP {d.at["GROUP","Brier_D"]:.4f} vs {d.at["GROUP","Brier_C"]:.4f}; LOFO {d.at["LOFO","Brier_D"]:.4f} vs {d.at["LOFO","Brier_C"]:.4f}; EXT {d.at["EXT","Brier_D"]:.4f} vs {d.at["EXT","Brier_C"]:.4f}. '
      f'Diferença pareada D_LW − C (IC 95 % bootstrap): GROUP {ci_txt(F,"GROUP","D_LW − C","Brier")}, LOFO {ci_txt(F,"LOFO","D_LW − C","Brier")}, EXT {ci_txt(F,"EXT","D_LW − C","Brier")}. No EXT, D_LW melhora C um pouco, mas continua pior que a prevalência (A = {P.loc[("EXT","A"),"Brier"]:.4f}).\n'
      f'- **Estados do gate científico:** (i) {g.iloc[0].estado}; (ii) {g.iloc[1].estado}; (iii) {g.iloc[2].estado}; (iv) {g.iloc[3].estado}; (v) {g.iloc[4].estado}. Nenhum item é PROMISSOR PARA CONFIRMAÇÃO.\n'
      '- **Recomendação.** A distância de Mahalanobis não deve entrar como preditor nem como regra de abstenção do agente com base nestes dados. O resultado negativo não bloqueia o 02-C; o 02-C continua dependendo de `decisions/02B.md` e das pendências do parecer do 02-B (que não está no projeto).')
    A('## 1. Objetivo, escopo e hipóteses')
    A('Avaliar se a distância de Mahalanobis, calculada sobre os quatro atributos pré-geração do 02-B (comprimento do prompt $T_{in}$, entropia crua da primeira posição $H_{raw,1}$, $p_{max}$ e margem), acrescenta capacidade diagnóstica e preditiva ao que já existe, inclusive para sinalizar extrapolação e apoiar uma política de abstenção. Hipóteses de trabalho (protocolo §2):\n\n'
      '| Hipótese | Investigável aqui | Onde |\n|---|---|---|\n| H1: covariância relevante; regularização melhora o condicionamento | sim | M01–M03, §6.1 |\n| H2: distância identifica perfis atípicos (sem supor que falham) | sim | M05, M09, §6.2 e §6.6 |\n'
      '| H3: Mahalanobis acrescenta valor preditivo a C, acima de alternativas de complexidade semelhante | sim | M07, §6.4 |\n| H4: distância sinaliza erro e permite abstenção com menor risco | sim | M08, §6.5 |\n| H5: geometria para seleção de candidatos e monitoramento | não (proposta futura) | extensão do referencial |')
    A('Unidades: a **geração** é a unidade experimental; a **variante** (família + instância + estilo + contrato) é a linha da geometria; a **instância** é o grupo de inferência e de reamostragem; a **família** é a unidade de generalização. Desenvolvimento: 6 famílias × 9 instâncias × 4 variantes × 2 temperaturas × 5 sementes = 2160 gerações (216 variantes, 432 células). Externo: 4 × 6 × 4 × 2 × 5 = 960 (96 variantes, 192 células). `cap` (1440) e `code` (60) ficam fora do primário.')
    A('## 2. Identificação e rastreabilidade')
    rows=[('Protocolo de autoridade','MORSM_AI_PASSO_02BM_PROTOCOLO_MAHALANOBIS.md',fz['sha256']['MORSM_AI_PASSO_02BM_PROTOCOLO_MAHALANOBIS.md']),('Protocolo de implementação (congelado antes do cálculo)','PROTOCOL_02BM.md',fz['sha256']['PROTOCOL_02BM.md']),
          ('Autorização','decisions/02BM.md',fz['sha256']['decisions/02BM.md']),('Relatório final do 02-B','runs/local_v1_r2/02B_cuda/MORSM_AI_PASSO_02B_RELATORIO_FINAL.md',M.SOURCE_HASHES['MORSM_AI_PASSO_02B_RELATORIO_FINAL.md']),
          ('Registros do 02-B','runs/local_v1_r2/02B_cuda/records.csv',M.SOURCE_HASHES['records.csv']),('Protocolo do 02-B','PROTOCOL_02B.md',M.PROTOCOL_02B_SHA),
          ('Código congelado (antes da tentativa 1)','step02bm.py',fz['sha256']['step02bm.py']),('Código após a correção D46','step02bm.py',fa['sha256']['step02bm.py']),('Código desta execução','step02bm.py',prof.get('code_sha256','')),
          ('Congelamento','protocol/FROZEN_02BM.json',M.sha(M.ROOT/'protocol'/'FROZEN_02BM.json')),('Adendo de congelamento (D46)','protocol/FROZEN_02BM_amend1.json',M.sha(M.ROOT/'protocol'/'FROZEN_02BM_amend1.json')),
          ('Adendo de congelamento pós-revisão (D48)','protocol/FROZEN_02BM_amend2.json',M.sha(M.ROOT/'protocol'/'FROZEN_02BM_amend2.json')),('Código do adendo pós-revisão','step02bm.py',t['addendum']['code_sha256']),
          ('Referencial (extensão versionada)','MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md',M.sha(M.ROOT/'MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md'))]
    A(md(pd.DataFrame(rows,columns=['Item','Arquivo','SHA-256'])))
    A(f'Congelamento: `FROZEN_02BM.json` em {fz["frozen_utc"]} (pytest: {fz["pytest"]["summary"]}, código de saída {fz["pytest"]["exit_code"]}), depois apenas da auditoria da origem. A tentativa 1 da execução real falhou por erro de código no M08; as tabelas de M01–M07 que ela já tinha gravado não foram lidas antes da correção e são idênticas às da execução válida (exceto colunas de tempo; verificação do adendo). A correção e o teste de ponta a ponta acrescentado estão em `FROZEN_02BM_amend1.json` ({fa["pytest"]["summary"]}, código {fa["pytest"]["exit_code"]}); a tentativa 1 está preservada em `attempts/attempt1_failed/` (D46). '
      'Os brutos do 02-B não são copiados: o manifesto SHA-256 dos 9426 arquivos de origem está em `analysis/source_manifest_before.json` e `..._after.json`.')
    A('## 3. Plano versus execução')
    pl=[('M01','Euclidiana padronizada','executado','distance_scores (E)','M-F04'),('M02','Mahalanobis convencional','executado; estável em todos os ajustes (κ ≤ 623)','distance_scores (M), covariance_diagnostics','M-F01'),
        ('M03','Ledoit–Wolf (+ OAS diagnóstico)','executado','distance_scores (LW), covariance_diagnostics','M-F01'),('M04','PCA pré-geração e kNN','executado; r = 2 componentes (≥ 90 %)','distance_scores (PCA_T2, PCA_Q, kNN)','M-F02, M-F04'),
        ('M05','Perfis por família e novidade','executado','m05_origin*, family_diagnostics','M-F03'),('M06','Associação com desfechos','executado','m06_association, m06_quintiles','M-F05'),
        ('M07','Modelos A, B, C, D_* e controles','executado: 11 modelos × 3 esquemas × 3 respostas','model_predictions, pred_metrics*, criteria, bootstrap_deltas, refit_bootstrap','M-F06, M-F07'),
        ('M08','Risco seletivo e abstenção','executado (retrospectivo, nenhuma política aplicada)','risk_coverage, m08_*','M-F08'),('M09','Diagnóstico F08','executado','family_diagnostics, post_gen_scores, pred_metrics_family','M-F09'),
        ('M10','Robustez da referência','executado','sensitivity, balance.json','M-F10'),('—','Bootstrap com reajuste do pipeline','executado com B = 100 (GROUP, resposta primária, C e D_LW); a versão congelada vazava cópias entre treino e teste e foi superada pela versão agrupada (D48)','refit_bootstrap_grouped (superado: refit_bootstrap)','—'),
        ('—','Métricas por instância; `test_results`; M08 por família × condição','executado no adendo pós-revisão (D48)','pred_metrics_instance, test_results, m08_by_condition','—'),
        ('—','LOIO "calibrando a diferença de tamanhos de referência"','parcial: D_LW_loio executado; a calibração da diferença de tamanho (n − 4 vs n) não foi feita','—','—'),
        ('—','Ajuste de Holm para múltiplos testes','não aplicado: nenhum p-valor é usado; os IC são marginais e não ajustados (declarado no §6.4)','—','—'),
        ('—','Correções do parecer do 02-B','não executado: parecer ausente','ADENDO_PENDENCIAS_02B.md','—')]
    A(md(pd.DataFrame(pl,columns=['ID','Análise','Situação','Tabelas','Figura'])))
    A('## 4. Auditoria da origem e tabelas extraídas')
    A(md(t['audit_source'][['check','observed','expected','ok']].rename(columns={'check':'verificação','observed':'observado','expected':'esperado'})))
    pf=t['prefix_features'];A(f'Invariância nas 10 gerações de cada variante (2 T × 5 sementes): amplitude máxima $T_{{in}}$ {pf.prompt_tokens_range.max():g}, $H_{{raw,1}}$ {pf.H_raw_first_range.max():g} bits, $p_{{max}}$ {pf.pmax_range.max():g}, margem {pf.margin_range.max():g} (tolerâncias 0 / 1e−5 / 1e−6 / 1e−6). Os quatro atributos dependem, portanto, só do prefixo (os três informacionais vêm dos logits crus da primeira posição, antes de temperatura e filtros), não da amostragem. '
      f'Cada variante tem um único hash de prefixo (`input_ids`) e nenhum prefixo é compartilhado entre chaves diferentes, logo não há duplicata cruzando dobras. Tabelas: `data/prefix_features.csv` (312), `data/cell_outcomes.csv` (624, n = 5 por célula, DP com ddof = 1) e `data/generation_outcomes.csv` (3120, rótulos congelados do 02-B, ND preservado). O desenho é balanceado (36 variantes por família de desenvolvimento, 4 por instância), então a ponderação igual por família ou por instância coincide com a primária: `analysis/balance.json`.')
    A('## 5. Equações, implementação e testes')
    A('As equações estão em `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md` (MAT-M01–M04, e M05–M07 como propostas futuras). Resumo da implementação:\n\n'
      '| Equação | Implementação (`step02bm.py`) | Teste |\n|---|---|---|\n'
      '| $u_j=(x_j-\\bar x_{j,tr})/s_{j,tr}$, ddof = 0; constante removida | `Geometry.__init__` | `test_constant_attribute_removed_and_all_constant_nd` |\n'
      '| $S=\\frac1n\\sum(u_i-\\bar u)(u_i-\\bar u)^T$; $D_E^2$; $D_M^2$ por Cholesky, ND se κ > 1e8 | `Geometry`, `Geometry.scores` | identidade, diagonal, correlacionado, invariância afim, colinearidade, mal condicionamento |\n'
      '| $S_{LW}=(1-\\lambda)S+\\lambda\\,\\mathrm{tr}(S)/p\\,I$ | `LedoitWolf(assume_centered=True)` | `test_ledoit_wolf_formula_and_solve` (erro da identidade ≤ 1e−12) |\n'
      '| $D_M^2=\\sum a_j^2/\\lambda_j$; $T_r^2$, $Q_r$ | `Geometry.scores` | `test_pca_full_equals_quadratic_form_and_eigen_order` |\n'
      '| kNN sem a própria instância | `Geometry.scores` | `test_knn_excludes_same_instance` |\n'
      '| limiares = quantis de escores OOF do treino | `inner_oof`, `Ref` | `test_reference_thresholds_use_training_only` |\n'
      '| logit com termo $D^2$, C por log loss em CV interna por instância | `Features`, `fit_predict` | vazamento, prevalência, classe única, uma predição por run |\n'
      '| Brier, log loss, AUC (ND sem classe), AP, ECE em bins fixos | `metrics` | `test_metric_values_against_known_and_sklearn`, `test_ece_fixed_bins_and_counts` |\n'
      '| pior caso elipsoidal (referencial M06) | — | `test_ellipsoid_worst_case_formula` (só identidade) |')
    A(f'Testes: `python -m pytest tests/test_step02bm.py -q` → {fa["pytest"]["summary"]}, código de saída {fa["pytest"]["exit_code"]}, antes da execução válida (log em `protocol/pytest_02BM_amend1.log`); no adendo pós-revisão, com o teste do bootstrap agrupado acrescentado, {F["tests"]} passaram, código 0 (`analysis/test_results.csv`, `logs/pytest_addendum.log`). Fixtures sintéticas apenas nos testes; nenhuma entra nas tabelas científicas.')
    A('## 6. Resultados')
    A('### 6.1 M01–M04: geometria e condicionamento (H1)')
    S=np.array(json.loads(r.S)).reshape(4,4);e=json.loads(r.eig);ex=json.loads(r.explained);pre=F['pre']
    A(f'**Achado.** Na referência com as 216 variantes de desenvolvimento, as correlações de Pearson entre os atributos informacionais são altas: $H_{{raw,1}}$ × $p_{{max}}$ = {S[1,2]:.3f}, $H_{{raw,1}}$ × margem = {S[1,3]:.3f}, $p_{{max}}$ × margem = {S[2,3]:.3f}; $T_{{in}}$ se correlaciona pouco com os demais ({S[0,1]:.3f}, {S[0,2]:.3f}, {S[0,3]:.3f}). '
      f'Autovalores de $S$: {", ".join(f"{v:.4f}" for v in e)} ({", ".join(f"{v*100:.1f} %" for v in ex)} da variância); dois componentes bastam para 90 % (r = 2). '
      f'$\\kappa_2(S)$ = {r.kappa:.1f}, muito abaixo do limiar de 1e8: a Mahalanobis convencional é estável em todos os 12 ajustes de referência (κ de {pre.kappa.min():.0f} a {pre.kappa.max():.0f}). O shrinkage de Ledoit–Wolf é pequeno (λ de {pre.lw_shrinkage.min():.4f} a {pre.lw_shrinkage.max():.4f}) e reduz κ para {pre.kappa_lw.min():.0f}–{pre.kappa_lw.max():.0f}; o resíduo relativo de `solve` é ≤ {pre.solve_res_lw.max():.1e}.')
    A('**Interpretação.** H1 se confirma na primeira parte (a covariância é relevante: os três atributos informacionais são quase redundantes) e só formalmente na segunda: o shrinkage melhora κ, mas a matriz já era bem condicionada; o ganho numérico não era necessário. Por isso D²_M e D²_LW ordenam as variantes quase da mesma forma (Spearman 0,97, §6.7).')
    fig(A,'M-F01','A Figura M-F01 mostra, à esquerda, a matriz de correlação de Pearson das quatro variáveis padronizadas na referência de desenvolvimento completa (216 variantes) e, à direita, os quatro autovalores de $S$ e de $S_{LW}$ em escala logarítmica; o encolhimento eleva sobretudo o menor autovalor (os demais quase não mudam), o que explica a queda de κ.')
    fig(A,'M-F02','A Figura M-F02 projeta as 312 variantes nos dois primeiros componentes da referência de desenvolvimento (círculos: desenvolvimento; losangos com contorno: F08; triângulos: externas). As elipses de 2 e 3 desvios-padrão são só ilustrativas: não têm cobertura probabilística, porque os parâmetros são estimados e a normalidade dos atributos não foi testada nem é suposta.')
    A('### 6.2 M05: perfis por família e novidade (H2)')
    m5=F['m05']
    A(f'Em cada dobra GROUP, a mesma referência de treino pontua as variantes de desenvolvimento retidas e as 96 externas. AUC de origem (externa = positiva), média das 5 dobras com IC bootstrap: D²_LW {m5.at["LW","AUC_origin_mean"]:.3f} [{m5.at["LW","AUC_lo"]:.3f}; {m5.at["LW","AUC_hi"]:.3f}], D²_E {m5.at["E","AUC_origin_mean"]:.3f} [{m5.at["E","AUC_lo"]:.3f}; {m5.at["E","AUC_hi"]:.3f}], kNN {m5.at["kNN","AUC_origin_mean"]:.3f} [{m5.at["kNN","AUC_lo"]:.3f}; {m5.at["kNN","AUC_hi"]:.3f}]. '
      f'Taxa acima do q95 de treino: D²_LW {m5.at["LW","flag95_ext_mean"]:.3f} nas externas vs {m5.at["LW","flag95_dev_mean"]:.3f} nas retidas de desenvolvimento (diferença {m5.at["LW","diff_flag95"]:+.3f} [{m5.at["LW","diff_lo"]:+.3f}; {m5.at["LW","diff_hi"]:+.3f}]); kNN {m5.at["kNN","flag95_ext_mean"]:.3f} vs {m5.at["kNN","flag95_dev_mean"]:.3f}.')
    A(md(t['m05_origin'].round(4)))
    A(f'**Achado.** Como um todo, as famílias externas não ficam mais longe do centro, em D²_LW, do que instâncias novas de famílias conhecidas: o IC da AUC de origem contém 0,5. A exceção é X01 (mediana OOF {lw_fam(F,"OOF","X01","median"):.2f}; {lw_fam(F,"OOF","X01","flag95_rate")*100:.0f} % acima do q95), contra medianas de {lw_fam(F,"OOF","X04","median"):.2f} a {lw_fam(F,"OOF","X02","median"):.2f} em X02–X04. '
      'O kNN, que mede vizinhança local e não distância ao centro, separa melhor as externas (AUC ≈ 0,73).\n\n'
      '**Interpretação.** Ser família nova não implica estar fora da nuvem dos atributos pré-geração: no 02-B cada família externa reutiliza o tipo de saída e o avaliador de uma família de desenvolvimento, e X02–X04 ficam na mesma faixa de distâncias que as famílias de desenvolvimento. A separação pelo kNN é compatível com as externas ocuparem regiões pouco povoadas da nuvem, e não a periferia; isso não é rótulo verdadeiro de fora da distribuição.')
    fp=t['family_diagnostics'];x=fp[(fp.method=='LW')][['reference','family','n','median','IQR','q95','max','flag95_rate']].round(3)
    A(md(x))
    fig(A,'M-F03','A Figura M-F03 mostra a distância D²_LW fora da amostra de cada variante, por família (escala logarítmica). As famílias de desenvolvimento usam a referência da sua dobra GROUP; as externas, a referência com todo o desenvolvimento. A linha tracejada é o q95 de treino da referência completa (8,28); os limiares de cada dobra GROUP variam ligeiramente e estão em `analysis/thresholds.csv`.')
    fig(A,'M-F04','A Figura M-F04 compara as geometrias: à esquerda, o Spearman entre os escores fora da amostra das 312 variantes; à direita, o posto de D²_LW contra o de D²_E. D²_LW e D²_M praticamente coincidem; D²_E, que ignora a covariância, ordena de outra forma, e o kNN é quase independente das distâncias ao centro.')
    A('### 6.3 M06: associação com sucesso, truncamento e custo')
    m6=F['m06'];v=m6[(m6.method=='LW')&(m6.level.str.startswith('variante'))].set_index(['split','outcome'])
    A(f'Spearman entre D²_LW fora da amostra e o desfecho médio da variante (média balanceada das duas temperaturas), com IC bootstrap de instâncias dentro da família e, ao lado, a média dos Spearman dentro de cada família:\n')
    tb=m6[(m6.method.isin(['LW','E','kNN']))&(m6.level.str.startswith('variante'))][['method','split','outcome','n','spearman_pooled','lo','hi','spearman_within_family_mean','families_defined']].round(3)
    A(md(tb))
    A(f'**Achado.** No desenvolvimento, variantes mais distantes têm menor sucesso normalizado ({v.at[("dev","normalized_rate"),"spearman_pooled"]:+.3f} [{v.at[("dev","normalized_rate"),"lo"]:+.3f}; {v.at[("dev","normalized_rate"),"hi"]:+.3f}]) e mais truncamento ({v.at[("dev","truncated_rate"),"spearman_pooled"]:+.3f}), mas **dentro das famílias a associação com o sucesso normalizado some** (média dos Spearman {v.at[("dev","normalized_rate"),"spearman_within_family_mean"]:+.3f}). '
      f'Nas externas a associação com o sucesso tem IC que cruza zero ({v.at[("ext","normalized_rate"),"spearman_pooled"]:+.3f} [{v.at[("ext","normalized_rate"),"lo"]:+.3f}; {v.at[("ext","normalized_rate"),"hi"]:+.3f}]) e a associação com o custo inverte o sinal (tokens totais {v.at[("ext","total_tokens_mean"),"spearman_pooled"]:+.3f} vs {v.at[("dev","total_tokens_mean"),"spearman_pooled"]:+.3f} no desenvolvimento).\n\n'
      '**Interpretação.** A associação agregada é efeito de composição entre famílias (as famílias com prefixos mais periféricos têm, em média, outro desempenho), não uma relação que valha dentro de uma família. É exatamente o tipo de sinal que não transfere para famílias novas. Não há leitura causal. Ressalva: o Spearman agregado do desenvolvimento junta escores de cinco referências de dobra diferentes, cujas escalas não são idênticas.')
    fig(A,'M-F05','A Figura M-F05 agrupa as variantes em quintis de D²_LW fora da amostra (1 = mais típico) e mostra, em cada quintil, a taxa média de sucesso normalizado e de truncamento, com o número de variantes do quintil.')

def part_b(t,F,A,stats_df,fig_checks):
    P=F['P'];ab=F['ab']
    A('### 6.4 M07: valor preditivo incremental (H3)')
    rp=F['repro'];A(f'**Reprodução do 02-B.** Os modelos A, B e C foram reajustados com os mesmos dados, divisões, atributos, escala e grade de C e comparados com `analysis/pred_folds.csv` do 02-B em {len(rp)} combinações (esquema × resposta × modelo × dobra ou família): máx. |ΔBrier| = {rp.d_Brier.max():.1e}, máx. |ΔAUC| = {rp.d_AUC.max():.1e}, C escolhido igual em {int(rp.C_equal.sum())}/{len(rp)}. A reprodução é exata na precisão numérica.')
    A('Métricas agregadas (previsões fora da amostra reunidas) da resposta primária, sucesso normalizado. Brier e log loss menores são melhores; a AUC agrupada não é AUC por família; ECE em bins fixos.')
    tb=t['pred_metrics'];tb=tb[tb.response==M.PRIMARY][['scheme','model','n','events','prevalence','Brier','log_loss','AUC','AP','ECE','calib_slope','calib_intercept','AUC_macro','AUC_defined']].copy();tb['model']=tb.model.map(MODEL_LABEL)
    A(md(tb.round(4)))
    cr=F['crit'];cr=cr[cr.model.isin(['D_LW','D_LW_loio','D_LW3','D_E','D_kNN','C_quad'])][['scheme','model','Brier_A','Brier_B','Brier_C','Brier_D','AUC_C','AUC_D','BS_D_le_BS_C_menos_001','BS_D_lt_A','BS_D_lt_B','AUC_D_ge_AUC_C_mais_002','cumpre']]
    A('**Critério congelado** (`PROTOCOL_02BM.md` §9), aplicado a D_LW e, por transparência, às alternativas (só D_LW é o candidato pré-especificado):');A(md(cr.round(4)))
    keys=[('D_LW − C','Brier'),('D_LW − C','AUC'),('D_LW − D_E','Brier'),('D_LW − C_quad','Brier'),('C_quad − C','Brier'),('D_kNN − C','Brier'),('D_kNN − C','AUC'),('D_LW3 − C','Brier'),('D_LW_loio − C','Brier'),('C − B','Brier')]
    bd=t['bootstrap_deltas'];bd=bd[(bd.response==M.PRIMARY)];rows=[]
    for s in M.SCHEMES:
        for p_,m_ in keys:
            r=bd[(bd.scheme==s)&(bd.pair==p_)&(bd.metric==m_)].iloc[0];rows.append(dict(esquema=s,diferenca=p_,metrica=m_,estimativa=r.estimate,IC95_inf=r.lo,IC95_sup=r.hi,B_validas=r.B_valid))
    A('**Diferenças pareadas** (bootstrap B = 2000 de instâncias dentro da família, previsões fixas; condiciona aos ajustes e às famílias observadas):');A(md(pd.DataFrame(rows).round(4)))
    rb=F['refit'];ro=F['refit_old']
    A(f'**Bootstrap com reajuste completo** (adendo D48; B = {len(rb)}, GROUP, resposta primária; o pipeline inteiro é refeito em cada réplica, inclusive referência, limiares e escolha de C; as cópias de uma instância reamostrada mantêm o rótulo original e ficam juntas na mesma dobra, externa e interna): ΔBrier D_LW − C médio {rb.d_Brier.mean():+.5f}, intervalo percentil [{rb.d_Brier.quantile(.025):+.5f}; {rb.d_Brier.quantile(.975):+.5f}]; ΔAUC {rb.d_AUC.mean():+.4f} [{rb.d_AUC.quantile(.025):+.4f}; {rb.d_AUC.quantile(.975):+.4f}]; Brier médio de C nas réplicas {rb.Brier_C.mean():.4f}. Nenhuma diferença detectável entre D_LW e C. '
      f'**Versão superada:** o procedimento congelado (`PROTOCOL_02BM.md` §8) renomeava as cópias como grupos distintos, o que coloca cópias idênticas no treino e no teste; ele deu Brier de C {ro.Brier_C.mean():.4f} e AUC {ro.AUC_C.mean():.3f}, otimistas em relação ao GROUP original ({P.loc[("GROUP","C"),"Brier"]:.4f}; {P.loc[("GROUP","C"),"AUC"]:.3f}). A tabela fica preservada em `analysis/refit_bootstrap.csv` e não é usada como evidência.')
    A(f'**Achado.** D_LW não cumpre o critério em nenhum esquema. Em GROUP a diferença para C é nula na prática ({ci_txt(F,"GROUP","D_LW − C","Brier")}); em LOFO, D_LW piora C ({ci_txt(F,"LOFO","D_LW − C","Brier")} no Brier, {ci_txt(F,"LOFO","D_LW − C","AUC",3)} na AUC); no externo retrospectivo melhora pouco ({ci_txt(F,"EXT","D_LW − C","Brier")}), longe do ganho de 0,01 e sem superar a prevalência. '
      f'D_LW não se distingue de D_E (GROUP {ci_txt(F,"GROUP","D_LW − D_E","Brier")}; LOFO {ci_txt(F,"LOFO","D_LW − D_E","Brier")}; EXT {ci_txt(F,"EXT","D_LW − D_E","Brier")}), logo não há vantagem específica da covariância. C_quad não difere de C em GROUP (IC cruza zero) e piora muito em LOFO ({ci_txt(F,"LOFO","C_quad − C","Brier")}), padrão compatível com sobreajuste entre famílias. '
      f'O único sinal favorável é D_kNN no LOFO (AUC {P.loc[("LOFO","D_kNN"),"AUC"]:.3f} vs {P.loc[("LOFO","C"),"AUC"]:.3f}; diferença {ci_txt(F,"LOFO","D_kNN − C","AUC",3)}), um modelo secundário: não foi pré-especificado como candidato, não cumpre o critério e não deve ser promovido por esta análise.')
    fm=t['pred_metrics_family'];fm=fm[fm.response==M.PRIMARY];nf=lambda s,m:float(fm[(fm.scheme==s)&(fm.model==m)&(fm.family!='F08')].AUC.mean())
    A(f'**AUC agrupada versus AUC por família.** O critério congelado usa a AUC agrupada (todas as previsões fora da amostra juntas), que mistura discriminação entre e dentro de famílias. A média das AUC por família conta outra história: em GROUP, C tem AUC macro {P.loc[("GROUP","C"),"AUC_macro"]:.3f} contra {P.loc[("GROUP","C"),"AUC"]:.3f} agrupada, e D_LW {P.loc[("GROUP","D_LW"),"AUC_macro"]:.3f}; sem F08 (1 evento em 360, AUC instável), {nf("GROUP","C"):.3f} e {nf("GROUP","D_LW"):.3f}. '
      f'Ou seja, a maior parte da discriminação de C vem de separar famílias com taxas de sucesso diferentes; dentro de uma família, C e D_LW ordenam pouco as gerações. A vantagem macro de D_LW em GROUP desaparece sem F08 ({nf("GROUP","D_LW"):.3f} contra {nf("GROUP","C"):.3f}): vem da AUC instável dessa família, não de ganho real. Métricas por instância: `analysis/pred_metrics_instance.csv` (adendo).')
    A(f'**Multiplicidade.** A tabela de diferenças tem {len(keys)} pares × 3 esquemas, com IC 95 % marginais e **não ajustados**; nenhum p-valor é usado, por isso o ajuste de Holm previsto no protocolo de autoridade não foi aplicado. Só D_LW − C na resposta primária é a comparação pré-especificada; as demais (C_quad, D_kNN, D_LW3, D_LW_loio) são exploratórias, e um IC que exclui zero entre elas não deve ser lido como achado confirmado.')
    sec=t['pred_metrics'];sec=sec[(sec.response!=M.PRIMARY)&(sec.model.isin(['A','B','C','D_LW','D_E','C_quad']))].copy();base=sec.set_index(['scheme','response','model']).Brier
    sec['BSS_vs_A']=[1-r.Brier/base[(r.scheme,r.response,'A')] if base[(r.scheme,r.response,'A')]>0 else math.nan for r in sec.itertuples()]
    sec['BSS_vs_C']=[1-r.Brier/base[(r.scheme,r.response,'C')] if base[(r.scheme,r.response,'C')]>0 else math.nan for r in sec.itertuples()]
    A('**Respostas secundárias** (sucesso estrito e truncamento; descritivo, sem gate). O truncamento no externo tem só 3 eventos, todos em uma família: nenhuma conclusão sobre discriminação.');A(md(sec[['scheme','response','model','events','prevalence','Brier','BSS_vs_A','BSS_vs_C','log_loss','AUC','AP']].round(4)))
    fig(A,'M-F06','A Figura M-F06 resume a comparação preditiva da resposta primária: Brier (linha de cima) e AUC agrupada (linha de baixo) de cada modelo em cada esquema; a linha tracejada marca o modelo C. Modelos ND não aparecem (não houve nenhum nesta execução).')
    fig(A,'M-F07','A Figura M-F07 mostra as curvas de calibração de C e D_LW em bins fixos de probabilidade, só com bins ocupados, e embaixo o número de gerações em cada bin. Fora da família (LOFO e externo) a descalibração dos dois modelos é parecida; a distância não a corrige.')
    A('### 6.5 M08: incerteza preditiva e abstenção (H4)')
    A('Modelo base: C, ajustado por dobra. Escores comparados: D²_LW, D²_E e kNN (fora da amostra) e, para o risco de falha, $1-\\hat p$; para o erro de classificação, $1-|2\\hat p-1|$. Aceita-se se escore ≤ limiar aprendido no treino. Falha = 1 − sucesso normalizado. Nenhuma política foi executada: são a qualidade e o custo observados dos casos que seriam aceitos ou rejeitados.')
    A(md(t['m08_scores'].round(4)))
    A('A correlação de Spearman com o erro quadrático e com a log loss individual coincide por construção: as duas são funções crescentes de $|\\hat p-y|$.')
    A(md(t['m08_abstention'].round(4)))
    gL,gF=rc_pt(F,'GROUP','LW',0.7),rc_pt(F,'GROUP','fail',0.7);lL,lF=rc_pt(F,'LOFO','LW',0.9),rc_pt(F,'LOFO','fail',0.7);eL=rc_pt(F,'EXT','LW',0.9);mf=t['m08_by_family'].set_index(['scheme','family'])
    A(f'**Achado.** No limiar q90 de treino, D²_LW reduz o risco entre os aceitos em LOFO ({ab.at[("LOFO","LW"),"reduction"]:+.4f} [{ab.at[("LOFO","LW"),"lo"]:+.4f}; {ab.at[("LOFO","LW"),"hi"]:+.4f}]) e no externo ({ab.at[("EXT","LW"),"reduction"]:+.4f} [{ab.at[("EXT","LW"),"lo"]:+.4f}; {ab.at[("EXT","LW"),"hi"]:+.4f}]), sem redução detectável em GROUP. '
      f'Esses números não comparam coberturas iguais: no LOFO o q90 de treino de D²_LW aceita só {ab.at[("LOFO","LW"),"coverage"]*100:.1f} % das gerações (a família retida é nova para a referência), contra {ab.at[("LOFO","fail"),"coverage"]*100:.1f} % para $1-\\hat p$. Em cobertura semelhante, $1-\\hat p$ tem risco igual ou menor: GROUP, cobertura {gL.coverage:.3f} → risco {gL.risk:.3f} (D²_LW) contra {gF.coverage:.3f} → {gF.risk:.3f} ($1-\\hat p$); LOFO, {lL.coverage:.3f} → {lL.risk:.3f} contra {lF.coverage:.3f} → {lF.risk:.3f}. '
      f'No externo, onde C não discrimina (AUC {P.loc[("EXT","C"),"AUC"]:.3f}), o q90 de $1-\\hat p$ aceita tudo e D²_LW aceita {eL.coverage*100:.1f} % com risco {eL.risk:.3f} contra {ab.at[("EXT","LW"),"risk_all"]:.3f} sem abstenção; ali a distância euclidiana faz ainda melhor (D²_E, cobertura {rc_pt(F,"EXT","E",0.8).coverage:.3f} → risco {rc_pt(F,"EXT","E",0.8).risk:.3f}, contra D²_LW {rc_pt(F,"EXT","LW",0.8).coverage:.3f} → {rc_pt(F,"EXT","LW",0.8).risk:.3f}), o que de novo não indica vantagem específica da covariância.\n\n'
      f'**Interpretação.** O item (iv) fica DIAGNÓSTICO APENAS pela regra congelada. A redução no LOFO vem sobretudo de rejeitar grande parte das famílias novas para a referência: a referência sem F01C rejeita {(1-mf.at[("LOFO","F01C"),"accepted_q90_LW"])*100:.0f} % das gerações de F01C, a sem F07 rejeita {(1-mf.at[("LOFO","F07"),"accepted_q90_LW"])*100:.0f} % das de F07 e a sem F08 rejeita {(1-mf.at[("LOFO","F08"),"accepted_q90_LW"])*100:.0f} % das de F08, que falha em {mf.at[("LOFO","F08"),"failure_rate"]*100:.1f} %. É uma regra de "família nova → abster-se", não um detector de erro dentro da família, e custa sucessos: {int(lL.successes_rejected)} sucessos rejeitados no LOFO a q90. '
      'Não há economia de tokens a alegar: rejeitar não executa nenhuma alternativa, e o custo da estratégia de contingência não foi medido.')
    A('**Ressalvas da comparação.** (a) As coberturas comparadas são próximas, não iguais (por exemplo, 0,676 contra 0,708 no LOFO); a curva completa da Figura M-F08 é a comparação adequada. (b) O "+0,0000" de $1-\\hat p$ no externo, que aparece no gate (iv), é artefato do limiar: os quantis de $1-\\hat p$ vêm das probabilidades in-sample do treino, e as externas recebem probabilidades dentro dessa faixa, então o q90 aceita todas. Não significa que $1-\\hat p$ não tenha informação; essa parte da comparação com D²_LW no externo não é válida, e o estado do item (iv) (DIAGNÓSTICO APENAS) não depende dela.')
    A(md(t['m08_by_family'].round(3)))
    mc=t['m08_by_condition'].groupby(['scheme','style','contract'])[['failure_rate','accepted_q90_LW','risk_accepted_LW','accepted_q90_fail','risk_accepted_fail']].mean().reset_index()
    A('Por condição (adendo; média das famílias, todas com o mesmo número de gerações por condição; tabela por família × condição em `analysis/m08_by_condition.csv`):');A(md(mc.round(3)))
    fig(A,'M-F08','A Figura M-F08 traz as curvas risco–cobertura (em cima) e o Brier seletivo de C (embaixo) para cada escore, com pontos nos quantis de treino 50, 60, 70, 80, 90, 95, 99 e 100; a linha tracejada é aceitar todos. Curva mais baixa à mesma cobertura é melhor.')
    rt=t['runtime'];A(f'Custo de cálculo (CPU desta máquina): referências, escores e limiares das 12 dobras em {rt[rt.component.str.startswith("referências")].seconds.iloc[0]:.2f} s. Os atributos de entrada vêm dos logits da primeira posição, já gravados no 02-B; em uso futuro, obtê-los exige um prefill do modelo por prompt, que não é custo zero e não foi medido aqui.')
    A('### 6.6 M09: diagnóstico de F08')
    po=F['post'];pl=po[po.reference=='LOFO (sem a família)'].groupby('family').LW.median()
    f8=t['distance_scores'];f8=f8[(f8.scheme=='LOFO')&(f8.fold=='F08')&(f8.role=='heldout')&(f8.method=='LW')].merge(t['prefix_features'][['task_id','style','contract']],on='task_id')
    sc_=f8.groupby(['style','contract']).agg(n=('score','size'),mediana=('score','median'),sinalizadas_q95=('flag95','mean')).reset_index()
    pfm=t['pred_metrics_family'];x=pfm[(pfm.scheme=='LOFO')&(pfm.response==M.PRIMARY)&(pfm.model.isin(['C','D_LW']))].pivot(index='family',columns='model',values=['Brier','AUC','events'])
    x.columns=[f'{a}_{b}' for a,b in x.columns]
    A(f'**Pré-geração.** Avaliada pela referência sem ela (LOFO), F08 tem D²_LW mediana {lw_fam(F,"LOFO","F08","median"):.2f} (IQR {lw_fam(F,"LOFO","F08","IQR"):.2f}) e {lw_fam(F,"LOFO","F08","flag95_rate")*100:.0f} % das variantes acima do q95; a família mais atípica é F01C (mediana {lw_fam(F,"LOFO","F01C","median"):.2f}, {lw_fam(F,"LOFO","F01C","flag95_rate")*100:.0f} % sinalizadas); pela mediana, F08 vem em segundo, e F07 tem mais variantes sinalizadas que F08 ({lw_fam(F,"LOFO","F07","flag95_rate")*100:.0f} %) com mediana menor ({lw_fam(F,"LOFO","F07","median"):.2f}). Quando F08 está na referência (dobras GROUP), suas variantes não se destacam (mediana {lw_fam(F,"OOF","F08","median"):.2f}, nenhuma acima do q95).\n\n'
      f'**Pós-geração** (diagnóstico de comportamento, outra escala, nunca preditor): pela referência de células sem a família, F08 é de longe a mais atípica (mediana {pl["F08"]:.1f}, contra {pl.drop("F08").min():.1f}–{pl.drop("F08").max():.1f} nas demais).\n\n'
      '**Interpretação.** F08 é atípica no que o modelo **faz**, não no que o prefixo **mostra** antes de gerar: os quatro atributos pré-geração não antecipam a falha de F08. F08 continua no primário e não é rejeitada automaticamente.')
    A('F08 por estilo e contrato (LOFO, D²_LW):');A(md(sc_.round(3)))
    A('Erro preditivo por família no LOFO (resposta primária). F08 tem 1 evento em 360 gerações: a AUC dessa família é instável e não interpretável.');A(md(x.round(4).reset_index()))
    fig(A,'M-F09','A Figura M-F09 separa as duas escalas: à esquerda, D²_LW pré-geração de cada variante de desenvolvimento pela referência sem a própria família (F08 em vermelho); à direita, D²_LW pós-geração de cada célula variante × temperatura pela referência de células sem a família. Os traços pretos são medianas.')
    A('### 6.7 M10: robustez da referência')
    A(md(t['sensitivity'][['variant','n','spearman_vs_primary','flag95_agreement','flag95_rate','score_median','kappa_lw','shrinkage','note']].round(4)))
    se=F['sens'];lo_=se[se.variant.str.startswith('referência sem')]
    A(f'**Achado.** Os escores são estáveis: retirar uma família da referência mantém o Spearman com a referência completa entre {lo_.spearman_vs_primary.min():.3f} e {lo_.spearman_vs_primary.max():.3f} (mediana {lo_.spearman_vs_primary.median():.3f}) e a concordância da sinalização q95 entre {lo_.flag95_agreement.min():.3f} e {lo_.flag95_agreement.max():.3f}. Padronização robusta, OAS e Mahalanobis convencional quase não mudam a ordenação. O que mais muda é tirar $T_{{in}}$ (Spearman {se[se.variant.str.startswith("3 atributos")].spearman_vs_primary.iloc[0]:.3f}) e usar médias de instância, que sinalizam {se[se.variant.str.startswith("referência por média")].flag95_rate.iloc[0]*100:.0f} % das variantes porque a referência perde a variação entre variantes da mesma instância. '
      'Na predição, D_LW3 e D_LW_loio também não cumprem o critério (tabela do §6.4). O desenho é balanceado, logo pesos iguais por família ou instância coincidem com a análise primária.')
    fig(A,'M-F10','A Figura M-F10 mostra, para cada variante da referência, o Spearman de D²_LW com a referência primária nas 312 variantes (barras) e a concordância da sinalização q95 (losangos); a linha tracejada é o limiar de estabilidade pré-especificado (0,80).')
    A('## 7. Gates')
    ic=t['integrity_checks'][['check','observed','expected','ok']].copy();ic['nota']=np.where(ic.check.isin(F['taut']),'informativa: gravada com ok fixo na execução principal (não podia falhar); substituída por verificação real no adendo','')
    A('### 7.1 Gate computacional');A('Execução principal:');A(md(ic.rename(columns={'check':'verificação','observed':'observado','expected':'esperado'})))
    A(f'Adendo pós-revisão (D48), verificações reais ({int(F["iadd"].ok.sum())}/{len(F["iadd"])} OK):');A(md(F['iadd'][['check','observed','expected','ok']].rename(columns={'check':'verificação','observed':'observado','expected':'esperado'})))
    A(f'Figuras: {int(fig_checks.ok.sum())}/{len(fig_checks)} com número de marcas conferido contra os dados (`analysis/figure_checks.csv`). Estado: **{t["status"]["status"]}**.')
    A('### 7.2 Gate científico (regras congeladas em `PROTOCOL_02BM.md` §9)');A(md(t['gate_scientific']))
    A('## 8. Discussão')
    A('**Achado.** A geometria dos quatro atributos é estável e bem condicionada, mas a distância ao centro não acrescenta informação preditiva ao modelo C: D_LW empata com C em instâncias novas, piora em famílias novas e melhora pouco nas externas, sem vencer a prevalência. A associação entre distância e sucesso existe entre famílias e desaparece dentro delas. Como sinal de abstenção, D²_LW só reduz o risco quando rejeita famílias novas inteiras, e em cobertura semelhante não supera a probabilidade prevista por C.\n\n'
      '**Interpretação (causas prováveis do resultado negativo).** (1) **Redundância:** $D^2$ é função determinística dos mesmos atributos que C já recebe, e dois componentes explicam mais de 93 % da variância; a logística já usa essas direções linearmente, e a distância acrescenta só uma não linearidade radial. '
      '(2) **Composição entre famílias:** a distância captura sobretudo a região ocupada por cada família, e a taxa de sucesso de uma família nova não segue a da região que ela ocupa. (3) **Novidade não periférica:** as famílias externas, exceto X01, caem no centro da nuvem (AUC de origem ≈ 0,5); "longe do centro" não identifica "família nova", ao passo que o kNN, que olha a vizinhança local, identifica melhor. '
      '(4) **Desfecho dominado pela tarefa:** sucesso e falha dependem do conteúdo da tarefa (F08 falha quase sempre), algo que a primeira posição do prefixo não revela. (5) **Poucas famílias:** seis famílias de desenvolvimento limitam qualquer generalização entre famílias.\n\n'
      '**Comparação.** O 02-B já tinha concluído que as características pré-geração não são úteis pelo critério pré-registrado; o 02-B.M chega ao mesmo quadro e mostra que reorganizá-las como distância multivariada não resolve. O precedente citado pelo protocolo (Lee et al., 2018) usa representações internas de alta dimensão de redes neurais, não quatro escalares da primeira posição; os resultados não são diretamente comparáveis.\n\n'
      '**Limitação.** Ver §9; o ponto central é que tudo isto é retrospectivo, sobre famílias já vistas.')
    A('## 9. Limitações')
    A('1. Reanálise retrospectiva: os escores e os critérios foram escolhidos depois do 02-B, e as externas já tinham sido examinadas. Nenhum resultado é confirmação externa independente.\n2. Seis famílias de desenvolvimento e quatro externas: os intervalos por bootstrap de instâncias condicionam às famílias observadas e não garantem nada para famílias novas.\n'
      '3. O bootstrap de previsões fixas não mede a incerteza de treinamento; o bootstrap com reajuste agrupado (B = 100, adendo D48) mede, mas só para GROUP, resposta primária, C e D_LW. A versão congelada desse bootstrap tinha vazamento e foi superada.\n'
      '3a. IC marginais não ajustados para multiplicidade; só D_LW − C na resposta primária é pré-especificado. A AUC agrupada do critério reflete sobretudo diferenças entre famílias (§6.4).\n'
      '3b. Na sensibilidade LOIO, a diferença de tamanho entre a referência de treino (n − 4 variantes) e a de avaliação (n) não foi calibrada, como o protocolo pedia; o teste metamórfico cobre as 12 dobras externas para C e D_LW, não a escolha interna de cada modelo.\n'
      '4. Os limiares são quantis empíricos de referências pequenas (172–216 variantes; cerca de 173 nas referências internas); não há cobertura formal nem equivalência com cartas de controle.\n'
      '5. Truncamento e F08 têm pouquíssimos eventos em alguns recortes (truncamento externo: 3; sucesso de F08: 1/360); AUC, ECE e inclinação de calibração nesses recortes são instáveis ou ND.\n6. Os atributos vêm de um único modelo (Qwen2.5-Coder-1.5B, FP16, GPU); outro modelo, outra precisão ou outro template mudam os atributos.\n'
      '7. O M08 mede o que seria aceito ou rejeitado; não mede o resultado de uma estratégia alternativa para os rejeitados.\n8. Os limiares de $1-\\hat p$ usam probabilidades in-sample do treino (o modelo C não tem previsão interna fora da amostra), por isso as coberturas realizadas diferem das nominais.\n'
      '9. As referências bibliográficas vêm do protocolo e não foram conferidas em fonte primária nesta etapa.')
    A('## 10. Decisões metodológicas não solicitadas e desvios')
    A(md(t['decisions']))
    A('Desvios: **D46**: a tentativa 1 falhou por erro de código no M08 (`tp.quantile`); as tabelas de M01–M07 que ela gravou não foram lidas antes da correção e são idênticas às da execução válida (exceto colunas de tempo); corrigido, teste sintético de ponta a ponta acrescentado, mesmo run-id, tentativa preservada. **D47**: parecer do 02-B ausente. '
      '**D48** (pós-revisão adversarial, depois de ver os resultados): bootstrap com reajuste refeito com as cópias de cada instância no mesmo grupo (a versão congelada vazava e fica preservada como superada); acrescentados `test_results.csv`, métricas por instância e M08 por família × condição; as duas verificações de integridade gravadas com ok fixo foram substituídas por verificações reais, e o teste metamórfico foi estendido às 12 dobras. Na primeira rodada do adendo, duas das suas próprias verificações reprovaram por desenho (igualdade exata em vez da tolerância de reprodução 1e−9; coluna de tempo na comparação) e foram corrigidas antes da exportação; a saída dessa rodada está em `logs/`. '
      'Nenhum critério, limiar de decisão, semente ou tolerância da análise principal foi alterado depois de ver resultados, e a execução principal não foi recalculada.')
    A('## 11. Conclusão e recomendação ao 02-C')
    A('Com a integridade aprovada, a resposta às hipóteses é: H1 em parte (covariância relevante; regularização desnecessária para a estabilidade); H2 não demonstrada como detecção de novidade (externas no centro; F08 atípica só depois da geração); H3 não demonstrada (D_LW sem ganho sobre C e sem vantagem sobre D_E); H4 só diagnóstica (abstém por família nova, sem superar $1-\\hat p$ em cobertura semelhante); H5 continua proposta futura.\n\n'
      '**Recomendação proposta ao avaliador: PASS COM RESSALVAS** para o 02-B.M como estudo computacional íntegro com resultado negativo. Para o 02-C: não incorporar Mahalanobis como preditor, regra de abstenção ou filtro de tarefas; manter o plano de 144 gerações e a regra GPU→CPU. Se a geometria for retomada (seleção de candidatos no DOE, robustez elipsoidal, monitoramento), isso exige experimentos próprios e famílias inéditas. O kNN como sinal de novidade é uma hipótese gerada aqui, não validada.')
    A('## 12. Perguntas ao avaliador')
    A('1. Aceita o resultado negativo de D_LW como encerramento da linha "Mahalanobis como preditor pré-geração", ou quer um teste em famílias inéditas antes?\n2. O sinal do kNN (novidade e LOFO) merece estudo próprio com famílias novas, ou fica só registrado?\n3. O parecer do 02-B (`MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md`) precisa ser fornecido para que as correções obrigatórias sejam feitas; o arquivo não está no projeto.\n'
      '4. Aceita D46 (correção de execução com o mesmo run-id) e D48 (adendo pós-revisão, com o bootstrap agrupado substituindo o congelado), ou prefere reexecução completa com novo run-id?\n5. A extensão v1.1 do referencial deve ser incorporada ao documento principal numa versão 1.1 completa?')
    A('## 13. Adendo estatístico')
    A(f'O analisador obrigatório (`analise_estatistica.py`, modo `grupos`, uso `explicacao`) foi rodado em {len(stats_df)} comparações do Brier por instância, pareadas por instância (D_LW contra C, D_E e C_quad, em cada esquema). Códigos de saída: {sorted(set(int(v) for v in stats_df.codigo_saida))}. Vereditos: '+'; '.join(f"{r.esquema} {r.comparacao.split(': ')[1]}: {r.veredito}" for r in stats_df.itertuples())+'. Achados (ERRO/AVISO) e entradas: `ADENDO_ANALISE_ESTATISTICA_02BM.md` e `analysis/stats/`.')
def annexes(t,A):
    A('## Anexo A — escores dos 312 prefixos (fora da amostra)')
    vs=t['oof_variant_scores'];w=vs.pivot_table(index='task_id',columns='method',values='score');fl=vs[vs.method=='LW'].set_index('task_id')
    pf=t['prefix_features'].set_index('task_id');x=pf[['family','split','style','contract','prompt_tokens','H_raw_first','pmax','margin']].join(w[['E','LW','kNN']]).join(fl[['thr95','flag95']])
    x=x.rename(columns={'prompt_tokens':'T_in','E':'D2_E','LW':'D2_LW','thr95':'q95_LW_ref','flag95':'acima_q95'}).reset_index()
    A('Desenvolvimento: escore pela referência da dobra GROUP em que a instância ficou de fora; externas: pela referência com todo o desenvolvimento. CSV integral: `analysis/oof_variant_scores.csv` e `data/prefix_features.csv`.')
    A(md(x.round(4)))
    A('## Anexo B — predições resumidas por família (resposta primária)')
    f=t['pred_metrics_family'];f=f[(f.response==M.PRIMARY)&(f.model.isin(['C','D_LW','D_E','D_kNN','C_quad']))][['scheme','family','model','n','events','Brier','AUC','log_loss']]
    A('Previsões individuais por `run_id`, dobra, esquema e modelo: `analysis/model_predictions.csv`.');A(md(f.round(4)))

# ------------------------------------------------------------------ evidence ZIP and external manifest (no circular hashes)
ZIP_NAME='MORSM_AI_PASSO_02BM_EVIDENCIAS.zip'
CODE_FILES=['step02bm.py','step02bm_report.py','step01.py','tests/test_step02bm.py','PROTOCOL_02BM.md','MORSM_AI_PASSO_02BM_PROTOCOLO_MAHALANOBIS.md','MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md',
            'protocol/FROZEN_02BM.json','protocol/FROZEN_02BM_amend1.json','protocol/FROZEN_02BM_amend2.json','protocol/pytest_02BM.log','protocol/pytest_02BM_amend1.log','protocol/pytest_02BM_amend2.log','prompts/PASSO_02BM.md','decisions/02BM.md','CLAUDE.md','DECISIONS.md','CHANGELOG.md','LIMITATIONS.md','README.md']
def evidence_zip(w):
    w=Path(w);z=w/ZIP_NAME;tmp=w/(ZIP_NAME+'.tmp');inv=[]
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as Z:
        for p in sorted(w.rglob('*')):
            rel=p.relative_to(w)
            if not p.is_file() or rel.parts[0]=='checkpoints' or p.name in (ZIP_NAME,ZIP_NAME+'.tmp','.lock','EXPORT_MANIFEST_02BM.json'):continue
            Z.write(p,'campanha/'+str(rel).replace('\\','/'));inv.append(('campanha/'+str(rel).replace('\\','/'),M.sha(p)))
        for f in CODE_FILES:
            p=M.ROOT/f
            if p.exists():Z.write(p,'projeto/'+f);inv.append(('projeto/'+f,M.sha(p)))
        Z.writestr('INVENTARIO_SHA256.txt','\n'.join(f'{h}  {n}' for n,h in inv)+'\n')
    import os;os.replace(tmp,z);return z,inv
def inventory(w,A):
    w=Path(w);rows=[(str(p.relative_to(w)).replace('\\','/'),p.stat().st_size,M.sha(p)) for d in ('data','analysis','figures') for p in sorted((w/d).rglob('*')) if p.is_file()]
    A('## 14. Inventário de arquivos da campanha (SHA-256)');A('Os relatórios, o ZIP e o manifesto externo têm seus hashes em `EXPORT_MANIFEST_02BM.json`, fora do ZIP, para evitar hash circular.')
    A(md(pd.DataFrame(rows,columns=['arquivo','bytes','SHA-256'])))

def review(w,t,F,stats_df,fig_checks,report_sha):
    P=F['P'];d=F['dlw'];ab=F['ab'];m5=F['m05'];T=[];A=T.append
    A('# MORSM-AI — Passo 02-B.M (Mahalanobis): REPORT FOR REVIEW')
    A(f'Relatório completo: `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md`, SHA-256 `{report_sha}`. Protocolo `{M.PROTOCOL_VERSION}`, análise `{M.ANALYSIS_VERSION}`, run-id `02bm_v1`, CPU, sem inferência de LLM. Estado computacional: **{t["status"]["status"]}**. Revisão científica: pendente. Recomendação proposta: **PASS COM RESSALVAS** (integridade aprovada; resultado negativo para Mahalanobis).')
    A('## O que foi feito')
    A('Reanálise das 3120 gerações primárias reais do 02-B (216 variantes de desenvolvimento, 96 externas; 78 instâncias; 624 células). Geometria de uma linha por variante sobre $T_{in}$, $H_{raw,1}$, $p_{max}$ e margem; Euclidiana, Mahalanobis convencional, Ledoit–Wolf, PCA ($T^2$, $Q$) e kNN; referências e limiares ajustados só no treino, inclusive dentro da escolha de C. Onze modelos preditivos em três esquemas (CV por instância, LOFO, externo retrospectivo) e três respostas; abstenção retrospectiva; F08; robustez. Critérios e estados congelados em `PROTOCOL_02BM.md` antes do cálculo.')
    A('## Gates')
    ig=F['integ_eff'];ia=F['iadd'];A(f'**Computacional:** {int(ig.ok.sum())}/{len(ig)} verificações efetivas da execução principal (auditoria da origem 23/23; atributos exatamente invariantes nas 10 gerações; reprodução A/B/C com máx. |ΔBrier| {F["repro"].d_Brier.max():.1e}; manifesto de 9426 arquivos de origem idêntico antes/depois; `torch` não carregado) e {int(ia.ok.sum())}/{len(ia)} do adendo pós-revisão (rótulos e custos = 02-B, previsões finitas, teste metamórfico nas 12 dobras, tabelas da tentativa 1 idênticas, limiares reconstruídos); figuras {int(fig_checks.ok.sum())}/{len(fig_checks)} com marcas conferidas; testes {F["tests"]} (código 0). Duas linhas da execução principal eram gravadas com ok fixo e não entram na contagem.')
    A('**Revisão adversarial** (independente, antes da exportação): confirmou o aninhamento e os números; apontou vazamento no bootstrap com reajuste congelado, itens do protocolo não feitos e verificações que não podiam falhar. Tudo foi tratado no adendo D48, sem recalcular a execução principal; a conclusão não muda.')
    A('**Científico** (cada item separado; nenhuma soma de critérios):');A(md(t['gate_scientific']))
    A('## Critério de D_LW (sucesso normalizado)')
    c=F['crit'];c=c[c.model=='D_LW'][['scheme','Brier_A','Brier_B','Brier_C','Brier_D','AUC_C','AUC_D','cumpre']].rename(columns={'Brier_D':'Brier_D_LW','AUC_D':'AUC_D_LW'})
    A(md(c.round(4)))
    A('## Comparação C / D_LW / D_E / C_quad')
    rows=[]
    for s in M.SCHEMES:
        rows.append(dict(esquema=s,**{f'Brier {m}':P.loc[(s,m),'Brier'] for m in ('C','D_LW','D_E','C_quad','D_kNN')},**{f'AUC {m}':P.loc[(s,m),'AUC'] for m in ('C','D_LW','D_E','C_quad','D_kNN')},
                         **{'ΔBrier D_LW − C [IC95]':ci_txt(F,s,'D_LW − C','Brier'),'ΔBrier D_LW − D_E [IC95]':ci_txt(F,s,'D_LW − D_E','Brier')}))
    A(md(pd.DataFrame(rows).round(4)))
    rb=F['refit'];A(f'Bootstrap com reajuste completo, cópias de cada instância no mesmo grupo (adendo D48; B = {len(rb)}, GROUP): ΔBrier D_LW − C {rb.d_Brier.mean():+.5f} [{rb.d_Brier.quantile(.025):+.5f}; {rb.d_Brier.quantile(.975):+.5f}]. **D_LW não cumpre o critério em nenhum esquema, não se distingue de D_E (sem vantagem específica da covariância) e piora C no LOFO.** A AUC agrupada de C ({P.loc[("GROUP","C"),"AUC"]:.3f} em GROUP) vem quase toda de separar famílias; a AUC média por família é {P.loc[("GROUP","C"),"AUC_macro"]:.3f}. C_quad não difere de C em GROUP e piora em LOFO. D_kNN melhora a AUC no LOFO, mas é secundário, exploratório (IC sem ajuste de multiplicidade) e não cumpre o critério.')
    A('## Atipicidade e F08')
    A(f'AUC de origem (externas vs instâncias novas do desenvolvimento, mesma referência): D²_LW {m5.at["LW","AUC_origin_mean"]:.3f} [{m5.at["LW","AUC_lo"]:.3f}; {m5.at["LW","AUC_hi"]:.3f}]; kNN {m5.at["kNN","AUC_origin_mean"]:.3f} [{m5.at["kNN","AUC_lo"]:.3f}; {m5.at["kNN","AUC_hi"]:.3f}]. Exceto X01, as externas ficam na mesma faixa de distâncias que o desenvolvimento. '
      f'F08 não é atípica antes da geração quando está na referência e só moderadamente quando sai dela (LOFO: mediana {lw_fam(F,"LOFO","F08","median"):.2f}, {lw_fam(F,"LOFO","F08","flag95_rate")*100:.0f} % acima do q95; a mais atípica é F01C, {lw_fam(F,"LOFO","F01C","flag95_rate")*100:.0f} %). Depois da geração, F08 é de longe a mais atípica. Os atributos pré-geração não antecipam a falha de F08.')
    A('## Risco–cobertura')
    gL,gF=rc_pt(F,'GROUP','LW',0.7),rc_pt(F,'GROUP','fail',0.7);lL,lF=rc_pt(F,'LOFO','LW',0.9),rc_pt(F,'LOFO','fail',0.7)
    A(f'No q90 de treino, D²_LW reduz o risco de falha entre aceitos em LOFO ({ab.at[("LOFO","LW"),"reduction"]:+.3f} [{ab.at[("LOFO","LW"),"lo"]:+.3f}; {ab.at[("LOFO","LW"),"hi"]:+.3f}], cobertura {ab.at[("LOFO","LW"),"coverage"]:.3f}) e no externo ({ab.at[("EXT","LW"),"reduction"]:+.3f}), não em GROUP. Em cobertura semelhante, $1-\\hat p$ tem risco igual ou menor (GROUP: {gL.risk:.3f} vs {gF.risk:.3f} a ~{gL.coverage:.2f}; LOFO: {lL.risk:.3f} a {lL.coverage:.2f} vs {lF.risk:.3f} a {lF.coverage:.2f}). As coberturas são próximas, não iguais. O +0,000 de -\\hat p$ no externo é artefato do limiar in-sample (o q90 aceita todas as externas), não falta de informação. A redução vem de rejeitar grande parte das famílias novas para a referência (F01C, F07, F08), com {int(lL.successes_rejected)} sucessos rejeitados no LOFO. No externo, D²_E reduz o risco mais que D²_LW em coberturas semelhantes. Sem economia de tokens a alegar: nenhuma alternativa foi executada.')
    A('## Custos')
    rt=t['runtime'];A(f'CPU: execução completa {rt.seconds.sum():.0f} s (predição aninhada {rt[rt.component.str.startswith("predição")].seconds.iloc[0]:.0f} s; bootstrap com reajuste {rt[rt.component.str.startswith("bootstrap com")].seconds.iloc[0]:.0f} s). Cálculo das distâncias: frações de segundo. Os atributos exigiriam, em uso futuro, um prefill do modelo por prompt (não medido).')
    A('## Limitações principais')
    A('Retrospectivo e não confirmatório (externas já vistas); 6 + 4 famílias; bootstrap de previsões fixas condicionado aos ajustes (o com reajuste cobre só GROUP, C e D_LW); limiares empíricos sem cobertura formal; poucos eventos em truncamento externo (3) e em F08 (1/360); atributos de um único modelo; M08 não mede alternativas para os rejeitados. IC sem ajuste de multiplicidade; calibração do tamanho de referência no LOIO não feita. Desvios: D46 (erro de código na tentativa 1, corrigido com o mesmo run-id; as tabelas de M01–M07 da tentativa são idênticas às válidas); D47 (parecer do 02-B ausente); D48 (adendo pós-revisão: bootstrap com reajuste agrupado no lugar do congelado, que vazava; tabelas faltantes; verificações reais).')
    A('## Adendo estatístico')
    A(f'{len(stats_df)} comparações pareadas por instância no analisador obrigatório (uso `explicacao`), códigos de saída {sorted(set(int(v) for v in stats_df.codigo_saida))}: '+'; '.join(f"{r.esquema} {r.comparacao.split(': ')[1]}: {r.veredito}" for r in stats_df.itertuples())+'.')
    A('## Perguntas para decisão humana')
    A('1. Encerrar a linha "Mahalanobis como preditor pré-geração" com este resultado negativo, ou exigir teste em famílias inéditas?\n2. Estudar o kNN como sinal de novidade em estudo próprio?\n3. Fornecer o parecer `MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md` para as correções pendentes do 02-B.\n4. Aceitar D46 e D48 com o mesmo run-id, ou exigir reexecução completa com novo run-id?\n5. Registrar `decisions/02B.md` (com hash do relatório do 02-B) quando quiser liberar o 02-C; o 02-B.M não o autoriza.')
    p=Path(w)/REVIEW;p.write_text('\n\n'.join(T)+'\n',encoding='utf-8');return p

def build(w,src,run_id,log):
    w=Path(w);t=load(w);F=facts(t)
    made,checks=figures(w,t);M.write_csv(checks,w/'analysis'/'figure_checks.csv');log(f'figuras: {len(made)} ({int(checks.ok.sum())}/{len(checks)} com marcas conferidas)')
    stats_df,_=stats_addendum(w,t);log(f'analisador: {len(stats_df)} comparações, códigos {sorted(set(int(v) for v in stats_df.codigo_saida))}');pendencias(w)
    T=[];A=T.append;part_a(t,F,src,run_id,A);part_b(t,F,A,stats_df,checks);inventory(w,A);annexes(t,A)
    rp=w/REPORT;rp.write_text('\n\n'.join(T)+'\n',encoding='utf-8');rs=M.sha(rp);log(f'relatório final {rs}')
    rv=review(w,t,F,stats_df,checks,rs);log(f'review {M.sha(rv)}')
    z,inv=evidence_zip(w);log(f'ZIP {M.sha(z)} ({len(inv)} arquivos)')
    m=external_manifest(w,[REPORT,REVIEW,ZIP_NAME,'ADENDO_ANALISE_ESTATISTICA_02BM.md','ADENDO_PENDENCIAS_02B.md','STATUS.json','profile_02bm.json']);return m

def external_manifest(w,files):
    w=Path(w);m=dict(step='02BM',protocol=M.PROTOCOL_VERSION,analysis=M.ANALYSIS_VERSION,generated_utc=M.utc(),note='manifesto EXTERNO ao ZIP (evita hash circular); os brutos do 02-B são referenciados por hash em analysis/source_manifest_before.json, não duplicados',
             sha256={f:M.sha(w/f) for f in files if (w/f).exists()})
    (w/'EXPORT_MANIFEST_02BM.json').write_text(json.dumps(m,indent=1,ensure_ascii=False),encoding='utf-8');return m
