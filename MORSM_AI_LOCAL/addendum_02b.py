"""Adendo 02-B (`02B-addendum-1.0.0`): correções obrigatórias do parecer `MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md` §3
que não exigem nova inferência. Lê a campanha `runs/local_v1_r2/02B_cuda` só para leitura (manifesto SHA-256 antes/depois) e escreve
num diretório novo; nada da campanha, da análise 1.0.1 ou do relatório original é alterado. Sem LLM; torch não é importado.

Itens: (1) predições individuais, consistência com `pred_folds.csv`/`pred_summary.csv`, AUC por família, G10 corrigida;
(2) replicação dos 17 contrastes e métodos de intervalo; (3) pacote cego para revisão humana (a revisão em si fica PENDENTE);
(4) variância em três níveis, Pareto externo e sem F08, custo × desempenho por família; (5) gate de EOS corrigido e versões de código."""
import argparse, json, math, subprocess, sys, time
from pathlib import Path
import numpy as np, pandas as pd
import step02b as B, step02bm as M
from step01 import jread, md, C1, C2, C3
from analysis_core import truncation_expected

VERSION='02B-addendum-1.0.0'
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'runs'/'local_v1_r2'/'02B_cuda'
PARECER='MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md';PARECER_SHA='b8589a71413146921ba2ae2576f21af9839324c396cbe0760eb17b724a2d1c45'
REPORT_SHA='9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42'
SCHEME_KEY={'LOFO (família retida)':'LOFO','CV agrupada por instância (5)':'GROUP','TESTE externo (famílias novas)':'TEST'}
SCHEME_LABEL={'GROUP':'GROUP (instâncias novas)','LOFO':'LOFO (família retida)','TEST':'TESTE externo'}
MODEL_SHORT={k:k[0] for k in B.PRED_FEATURES}
TOL=1e-9;SEED=20261216;GREY='#8c8c8c'
CODE_GROUPS={'geração':['engine.py','run.py','local_setup.py','fake_backend.py'],'avaliação':['evaluators.py','oracle_02b.py'],
             'análise':['step02b.py','step02b_report.py','stats_addendum_02b.py','step02.py','step01.py','analysis_core.py','historical.py']}

def load(src):
    planned=jread(src/'plan.json');return B.prepare([jread(src/'raw'/(r['run_id']+'.json')) for r in planned]),planned

# ------------------------------------------------------------------ (1) individual predictions, consistency, AUC by family, reliability
def individual_predictions(d):
    """Same loop, same `_fit_predict` and the same splits as `step02b.predictive_tables`, but keeps every individual prediction."""
    from sklearn.model_selection import GroupKFold
    dev=B.of(d,'dev').reset_index(drop=True);test=B.of(d,'test').reset_index(drop=True);out=[]
    keep=['run_id','task_id','family','instance','block','style','contract','temperature','seed']
    def add(scheme,fold,te,p,C,resp,name):
        f=te[keep].copy().reset_index(drop=True);f.insert(0,'scheme',scheme);f.insert(1,'fold',fold)
        f['response']=resp;f['model']=name;f['C']=np.nan if C is None else float(C);f['y']=te[resp].astype(int).to_numpy();f['p']=np.asarray(p,float);out.append(f)
    for resp in B.PRED_RESPONSES:
        for name,cols in B.PRED_FEATURES.items():
            for fam in sorted(dev.family.unique()):
                tr=dev[dev.family!=fam];te=dev[dev.family==fam];p,C=B._fit_predict(tr,te,cols,resp);add('LOFO',fam,te,p,C,resp,name)
            for k,(a,b) in enumerate(GroupKFold(n_splits=5).split(dev,groups=dev.instance.to_numpy())):
                p,C=B._fit_predict(dev.iloc[a],dev.iloc[b],cols,resp);add('GROUP',f'bloco {k+1}',dev.iloc[b],p,C,resp,name)
            p,C=B._fit_predict(dev,test,cols,resp);add('TEST','dev→externas',test,p,C,resp,name)
    return pd.concat(out,ignore_index=True)

def _num(a,b):
    na=a is None or (isinstance(a,float) and math.isnan(a));nb=b is None or (isinstance(b,float) and math.isnan(b))
    if na or nb:return 0. if na==nb else math.inf
    return abs(float(a)-float(b))
def consistency(ip,src):
    """Recomputes every fold and pooled metric of the 1.0.1 tables from the individual predictions. -> (rows, max deviation)."""
    pf=pd.read_csv(src/'analysis'/'pred_folds.csv');ps=pd.read_csv(src/'analysis'/'pred_summary.csv');rows=[]
    for r in pf.itertuples():
        k=SCHEME_KEY[r.scheme];g=ip[(ip.scheme==k)&(ip.response==r.response)&(ip.model==r.model)]
        g=g[g.family==r.fold] if k in('LOFO','TEST') else g[g.fold==r.fold]
        m=B._metrics(g.y,g.p);dev=max(_num(m[c],getattr(r,c)) for c in ('AUC','Brier','log_loss','ECE','calib_slope','calib_intercept','prevalence'))
        rows.append(dict(table='pred_folds',scheme=k,response=r.response,model=MODEL_SHORT[r.model],fold=r.fold,n_saved=r.n,n_recomputed=len(g),C_equal=_num(r.C,g.C.iloc[0])==0,max_abs_dev=dev))
    for r in ps.itertuples():
        k=SCHEME_KEY[r.scheme];g=ip[(ip.scheme==k)&(ip.response==r.response)&(ip.model==r.model)];m=B._metrics(g.y,g.p)
        dev=max(_num(m['AUC'],r.AUC_pooled),_num(m['Brier'],r.Brier_pooled),_num(m['log_loss'],r.logloss_pooled),_num(m['ECE'],r.ECE_pooled),_num(m['calib_slope'],r.calib_slope_pooled),_num(m['calib_intercept'],r.calib_intercept_pooled))
        rows.append(dict(table='pred_summary',scheme=k,response=r.response,model=MODEL_SHORT[r.model],fold='agrupado',n_saved=None,n_recomputed=len(g),C_equal=True,max_abs_dev=dev))
    c=pd.DataFrame(rows);c['n_equal']=c.n_saved.isna()|(c.n_saved==c.n_recomputed);c['ok']=c.C_equal&c.n_equal&(c.max_abs_dev<=TOL);return c

def cross_check_02bm(ip):
    """The same A/B/C predictions were reproduced independently by the 02-B.M code; max |Δp| per scheme × response × model."""
    p=ROOT/'runs'/'02BM_cpu'/'02bm_v1'/'analysis'/'model_predictions.csv'
    if not p.exists():return pd.DataFrame()
    q=pd.read_csv(p,dtype={'fold':str},low_memory=False);q=q[q.model.isin(['A','B','C'])];q['scheme']=q.scheme.replace({'EXT':'TEST'})
    a=ip.assign(model=ip.model.map(MODEL_SHORT)).merge(q[['scheme','response','model','run_id','p']],on=['scheme','response','model','run_id'],suffixes=('','_02bm'),how='left')
    return a.groupby(['scheme','response','model']).apply(lambda g:pd.Series(dict(n=len(g),missing=int(g.p_02bm.isna().sum()),max_abs_dp=float((g.p-g.p_02bm).abs().max()))),include_groups=False).reset_index()

def auc_by_family(ip):
    rows=[]
    for (s,r,mo,f),h in ip.groupby(['scheme','response','model','family']):
        m=B._metrics(h.y,h.p);rows.append(dict(scheme=s,response=r,model=MODEL_SHORT[mo],family=f,n=len(h),events=int(h.y.sum()),AUC=m['AUC'],Brier=m['Brier']))
    fam=pd.DataFrame(rows);summ=[]
    for (s,r,mo),g in fam.groupby(['scheme','response','model']):
        h=ip[(ip.scheme==s)&(ip.response==r)&(ip.model.map(MODEL_SHORT)==mo)];dfn=g.AUC.notna();g8=g[(g.family!='F08')&dfn]
        summ.append(dict(scheme=s,response=r,model=mo,families=len(g),AUC_defined=int(dfn.sum()),coverage_runs=float(g.n[dfn].sum()/g.n.sum()),
                         AUC_family_macro=float(g.AUC[dfn].mean()) if dfn.any() else None,AUC_family_macro_sem_F08=float(g8.AUC.mean()) if len(g8) else None,
                         AUC_pooled=B._metrics(h.y,h.p)['AUC']))
    return fam,pd.DataFrame(summ)

def reliability(ip):
    """Decile reliability of model C exactly as `predictive_tables` (qcut 10, duplicates dropped), keyed by the short scheme name."""
    rel=[];C=[k for k in B.PRED_FEATURES if k.startswith('C')][0]
    for resp in ('success','normalized_success'):
        for s in ('LOFO','GROUP','TEST'):
            g=ip[(ip.scheme==s)&(ip.response==resp)&(ip.model==C)];q=np.clip(g.p.to_numpy(float),1e-12,1-1e-12)
            b=pd.qcut(q,10,duplicates='drop')
            t=pd.DataFrame(dict(b=b,p=q,y=g.y.to_numpy())).groupby('b',observed=True).agg(n=('y','size'),mean_pred=('p','mean'),obs_rate=('y','mean')).reset_index(drop=True)
            t.insert(0,'scheme',s);t.insert(1,'response',resp);rel.append(t)
    return pd.concat(rel,ignore_index=True)
def reliability_check(rel,src):
    old=pd.read_csv(src/'analysis'/'pred_reliability.csv');ok=len(old)==len(rel);dev=math.inf
    if ok:
        dev=float(max((old.n-rel.n).abs().max(),(old.mean_pred-rel.mean_pred).abs().max(),(old.obs_rate-rel.obs_rate).abs().max()))
        ok=bool((old.scheme.to_numpy()==rel.scheme.to_numpy()).all() and (old.response.to_numpy()==rel.response.to_numpy()).all() and dev<=TOL)
    return ok,dev

def truncation_limits(src):
    """Δ = 0.01 in absolute Brier cannot be met when Brier(B) < 0.01 (C would need a Brier below zero). Recorded, verdict unchanged."""
    v=pd.read_csv(src/'analysis'/'pred_verdict.csv');v=v[v.response=='truncated'].copy()
    v['scheme']=v.scheme.map(SCHEME_KEY);v['delta_alcancavel']=v.Brier_B>=B.UTILITY['delta_brier'];return v[['scheme','response','Brier_A','Brier_B','Brier_C','delta_alcancavel','criterio_Brier','pre_geracao_util']]

# ------------------------------------------------------------------ (2) replication and interval methods
DETERMINISTIC={('S','prompt_tokens'),('C','prompt_tokens')}
def replication(src):
    r=pd.read_csv(src/'analysis'/'replication.csv')
    for c in ('same_sign','test_inside_dev_prediction','dev_interval_excludes_zero'):r[c]=r[c].astype(str)=='True'   # empty (ND) -> False, never True
    x=r[r.dev_interval_excludes_zero].copy()
    x['test_interval_excludes_zero']=(x.test_boot_lo>0)|(x.test_boot_hi<0)
    shown=set(pd.read_csv(src/'analysis'/'fac_mac_test.csv').query("metric in ['normalized_success_pp','output_tokens','total_tokens','truncated_pp']")[['term','metric']].itertuples(index=False,name=None))
    x['na_tabela_do_relatorio']=[(a,b) in shown for a,b in zip(x.term,x.metric)]
    x['estimando']=['constante de desenho (comprimento do prompt; sem variação entre sementes)' if (a,b) in DETERMINISTIC else 'efeito estocástico médio por família' for a,b in zip(x.term,x.metric)]
    return r,x
def interval_methods(src):
    rows=[]
    for g in ('dev','test'):
        m=pd.read_csv(src/'analysis'/f'fac_mac_{g}.csv');G=int(m.families.iloc[0])
        deg=m[m.dl_degenerate.astype(bool)];zero_w=m[(m.boot_lo==m.boot_hi)]
        rows.append(dict(grupo=g,familias=G,contrastes=len(m),gl_t_predicao=G-1,gl_DL_predicao=G-2,DL_degenerado=len(deg),DL_degenerado_quais='; '.join(f'{a}/{b}' for a,b in zip(deg.term,deg.metric)) or '—',
                         bootstrap_largura_zero='; '.join(f'{a}/{b}' for a,b in zip(zero_w.term,zero_w.metric)) or '—',intervalos_excluem_zero=int(((m.boot_lo>0)|(m.boot_hi<0)).sum()),esperado_sob_H0_global=round(0.05*len(m),2)))
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ (3) blind human-review packet (the review itself is NOT done here)
def human_packet(d,tasks,src,seed=SEED):
    orc=pd.read_csv(src/'analysis'/'oracle.csv');nd=pd.read_csv(src/'analysis'/'nd_sample.csv');sel=[]
    sel.append(orc[(orc.family=='F08')&(~orc.agree)].assign(estrato='F08: divergência avaliador × oráculo (todas, inclui trajetórias pareadas do teto)'))
    rest=orc[orc.agree&orc.block.isin(['pres','dev_new','ext_test'])]
    for f,g in rest.groupby('family'):
        n=30 if f in ('F01C','F08','F10') else 15
        sel.append(g.sample(min(n,len(g)),random_state=seed).assign(estrato=f'{f}: amostra das concordâncias ({n})'))
    sel.append(orc[orc.run_id.isin(nd.run_id)].assign(estrato='ND por formato: amostra cega do 02-B (nd_sample.csv)'))
    s=pd.concat(sel,ignore_index=True).drop_duplicates('run_id').reset_index(drop=True)
    s=s.iloc[np.random.default_rng(seed).permutation(len(s))].reset_index(drop=True);s['review_id']=[f'R{i+1:04d}' for i in range(len(s))]
    dd=d.set_index('run_id').loc[s.run_id]
    blind=pd.DataFrame(dict(review_id=s.review_id,familia=s.family,formato_exigido=[tasks[t]['format'] for t in dd.task_id],gabarito=[tasks[t]['target'] for t in dd.task_id],
                            saida_original=dd.response.values,terminou_com_EOS=dd.eos.values,formato_conforme='',semantica='',equivalente_nao_conforme='',observacao=''))
    key=pd.DataFrame(dict(review_id=s.review_id,run_id=s.run_id,estrato=s.estrato,block=dd.block.values,style=dd['style'].values,contract=dd.contract.values,temperature=dd.temperature.values,
                          seed=dd.seed.values,cap=dd.cap.values,avaliador_primario=s.primary,oraculo=s.oracle))
    return blind,key

# ------------------------------------------------------------------ (4) three-level variance, Pareto, family x treatment
def var3(g,col):
    """Equal weights: 1/G per family, 1/n_I(f) per instance, 1/n_s per seed; ddof = 0 so that W + B_I + B_F = Var_total exactly.
    W = E_F E_I Var_seed; B_I = E_F Var_I E_seed; B_F = Var_F E_I E_seed."""
    Ws=[];Bis=[];mf=[];G=g.family.nunique();num=0.;wy=[];ww=[]
    for f,h in g.groupby('family'):
        im=h.groupby('instance')[col];mu_i=im.mean();v_i=im.agg(lambda x:float(np.var(x.to_numpy(float))));n_i=im.size()
        Ws.append(float(v_i.mean()));Bis.append(float(np.var(mu_i.to_numpy(float))));mf.append(float(mu_i.mean()))
        w=1./(G*len(mu_i)*h.instance.map(n_i).to_numpy(float));ww.append(w);wy.append(h[col].to_numpy(float))
    w=np.concatenate(ww);y=np.concatenate(wy);mu=float(w@y);direct=float(w@(y-mu)**2)
    W=float(np.mean(Ws));Bi=float(np.mean(Bis));Bf=float(np.var(mf));return dict(W_semente=W,B_instancia=Bi,B_familia=Bf,Var_total=W+Bi+Bf,Var_total_direta=direct,erro_identidade=abs(direct-(W+Bi+Bf)),mu=mu)
def variance_table(d):
    rows=[]
    for grp in ('dev','test'):
        m=B.of(d,grp);tt=pd.read_csv(SRC/'analysis'/f'treat_{grp}.csv')
        for keys,g in m.groupby(B.TREAT_KEYS):
            ref=tt[(tt['style']==keys[0])&(tt.contract==keys[1])&(tt.temperature==keys[2])]
            for col in ('total_tokens','output_tokens'):
                v=var3(g,col);vi=B.S2.variance_decomp(g,col)['V_intra_ddof0']
                rows.append(dict(grupo=grp,style=keys[0],contract=keys[1],temperature=keys[2],metrica=col,familias=g.family.nunique(),instancias=g.instance.nunique(),n=len(g),**v,
                                 V_intra_02B=vi,V_intra_menos_W_mais_BI=vi-(v['W_semente']+v['B_instancia']),
                                 V_intra_02B_salvo=float(ref.V_intra_ddof0.iloc[0]) if col=='total_tokens' and len(ref) else None))
    return pd.DataFrame(rows)

def pareto_extra(d,src):
    prim_t,summ_t,all_t=B.pareto_table(d,'test');prim_d,summ_d,all_d=B.pareto_table(d,'dev')
    old=pd.read_csv(src/'analysis'/'pareto_all.csv');ok=len(old)==len(all_d) and bool((old.non_dominated.astype(bool).to_numpy()==all_d.non_dominated.to_numpy()).all()) and float((old.mean_tokens-all_d.mean_tokens).abs().max())<=TOL
    sem8=all_d[all_d.variant=='sem F08'].reset_index(drop=True)
    return prim_t,summ_t,all_t,sem8,ok

def family_treatment(d):
    m=d[d.block.isin(('pres','dev_new','ext_test'))].copy();m['grupo']=np.where(m.block=='ext_test','test','dev')
    return m.groupby(['grupo','family','style','contract','temperature']).agg(n=('run_id','size'),T_tot_media=('total_tokens','mean'),T_out_media=('output_tokens','mean'),
                    sucesso_estrito=('success','mean'),sucesso_normalizado=('normalized_success','mean'),truncamento=('truncated','mean')).reset_index()

# ------------------------------------------------------------------ (5) EOS gate and code versions
def eos_check(d):
    exp=truncation_expected(d.eos.to_numpy(),d.output_tokens.to_numpy(),d.cap.to_numpy())
    return dict(registros=len(d),truncados=int(d.truncated.sum()),EOS_no_teto=int((d.eos&(d.output_tokens==d.cap)).sum()),divergencias=int((exp!=d.truncated.to_numpy()).sum()))

def git_blob_sha(rev,path):
    r=subprocess.run(['git','show',f'{rev}:./{path}'],cwd=ROOT,capture_output=True)   # './' = relative to this folder (the repository root is its parent)
    return M.sha_bytes(r.stdout) if r.returncode==0 else None
def code_versions():
    fz=jread(ROOT/'protocol'/'FROZEN_02B.json')['source_hashes'];camp=jread(SRC/'protocol_FROZEN_02B.json')['source_hashes'];rows=[]
    for grp,files in CODE_GROUPS.items():
        for f in files:
            cur=M.sha(ROOT/f);rows.append(dict(grupo=grp,arquivo=f,congelado_02B=fz.get(f),na_campanha=camp.get(f),commit_767daba=git_blob_sha('767daba',f),atual=cur,
                                              igual_ao_congelado=cur==fz.get(f),igual_ao_commit_02B=cur==git_blob_sha('767daba',f)))
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ figures
def figures(fd,rel,v3):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    from matplotlib.collections import PathCollection
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'svg.hashsalt':'morsm02badd','axes.axisbelow':True})
    comma=FuncFormatter(lambda v,_:f'{v:g}'.replace('.',','));fd.mkdir(parents=True,exist_ok=True);checks=[]
    def save(fig,name):fig.savefig(fd/(name+'.png'),dpi=160);fig.savefig(fd/(name+'.svg'),metadata={'Date':None});plt.close(fig)
    # A1: corrected G10
    fig,axs=plt.subplots(1,2,figsize=(9.6,4.2));cols={'GROUP':C1,'LOFO':C2,'TEST':C3}
    for ax,r in zip(axs,('success','normalized_success')):
        ax.plot([0,1],[0,1],color=GREY,ls='--',lw=1);want=0
        for s in ('GROUP','LOFO','TEST'):
            g=rel[(rel.response==r)&(rel.scheme==s)];want+=len(g)
            ax.plot(g.mean_pred,g.obs_rate,color=cols[s],lw=1.4);ax.scatter(g.mean_pred,g.obs_rate,color=cols[s],s=28,edgecolor='white',linewidth=.8,zorder=3,label=SCHEME_LABEL[s])
        got=sum(len(c.get_offsets()) for c in ax.collections if isinstance(c,PathCollection))
        if want==0 or got!=want:raise AssertionError(f'A1 {r}: {got} pontos desenhados, esperados {want} (> 0)')
        checks.append(dict(figura='A1_G10_calibracao_corrigida',painel=r,marcas=got,esperadas=want))
        ax.set_xlabel('probabilidade prevista (média do decil)');ax.set_ylabel('taxa observada');ax.set_title('sucesso estrito' if r=='success' else 'sucesso normalizado',fontsize=9)
        ax.set_xlim(-.02,1.02);ax.set_ylim(-.02,1.02);ax.xaxis.set_major_formatter(comma);ax.yaxis.set_major_formatter(comma)
    axs[0].legend(frameon=False,fontsize=8,loc='upper left');fig.tight_layout();save(fig,'A1_G10_calibracao_corrigida')
    # A2: three-level variance of total tokens per treatment, dev and external
    fig,axs=plt.subplots(1,2,figsize=(11,4.2),sharey=False)
    for ax,grp,ttl in zip(axs,('dev','test'),('desenvolvimento (6 famílias)','famílias externas (4)')):
        g=v3[(v3.grupo==grp)&(v3.metrica=='total_tokens')].reset_index(drop=True);x=np.arange(len(g));bot=np.zeros(len(g))
        for c,lab,colr in (('W_semente','entre sementes (W)',C1),('B_instancia','entre instâncias na família (B_I)',C2),('B_familia','entre famílias (B_F)',C3)):
            ax.bar(x,g[c],bottom=bot,color=colr,label=lab,edgecolor='white',linewidth=2,width=.7);bot+=g[c].to_numpy()
        if len(ax.patches)!=3*len(g):raise AssertionError('A2: barras')
        checks.append(dict(figura='A2_variancia_tres_niveis',painel=grp,marcas=len(ax.patches),esperadas=3*len(g)))
        ax.set_xticks(x);ax.set_xticklabels([f"{'c' if a=='concise' else 'd'}|{b[:3]}|T{str(t).replace('.',',')}" for a,b,t in zip(g['style'],g.contract,g.temperature)],rotation=30,ha='right')
        ax.set_ylabel('variância dos tokens totais (tokens²)');ax.set_title(ttl,fontsize=9);ax.yaxis.set_major_formatter(comma)
    axs[0].legend(frameon=False,fontsize=8,loc='upper left');fig.tight_layout();save(fig,'A2_variancia_tres_niveis')
    return pd.DataFrame(checks)

# ------------------------------------------------------------------ report
def fnum(x,k=4):
    if x is None or (isinstance(x,float) and math.isnan(x)):return 'ND'
    return f'{x:.{k}f}'.replace('.',',') if isinstance(x,(float,np.floating)) else str(x)
def write_report(w,R):
    L=[];A=L.append
    A(f'# MORSM-AI — Passo 02-B: adendo de correções obrigatórias (`{VERSION}`)\n')
    A(f'Gerado em {R["utc"]} por `addendum_02b.py` (SHA-256 `{R["code_sha"]}`), em CPU, sem nova inferência e sem carregar o modelo. Parecer aplicado: `{PARECER}` (SHA-256 `{PARECER_SHA}`), §3. '
      f'Relatório do 02-B a que se refere: SHA-256 `{REPORT_SHA}`. A campanha `runs/local_v1_r2/02B_cuda`, a análise `02B-analysis-1.0.1` e o relatório original não foram alterados: '
      f'manifesto da campanha antes e depois com {R["man_n"]} arquivos, idêntico = {R["man_same"]}.\n')
    A('Este adendo não é aprovação humana nem libera o 02-C. Os itens que dependem de pessoa (revisão cega) ficam registrados como pendentes, com o material preparado.\n')
    A('## 1. Predições individuais, consistência e calibração (parecer §3.1)\n')
    c=R['consistency'];A(f'As predições individuais dos modelos A, B e C ({len(R["ip"])} linhas: 3 respostas × 3 modelos × 3 esquemas) foram refeitas com o mesmo código congelado (`step02b._fit_predict`) e as mesmas divisões, e gravadas em `analysis/pred_individual.csv` (run_id, família, instância, bloco, tratamento, dobra, C escolhido, rótulo e probabilidade). '
      f'Teste de consistência: {int(c.ok.sum())}/{len(c)} linhas de `pred_folds.csv` e `pred_summary.csv` reproduzidas (Brier, AUC, log loss, ECE, inclinação e intercepto de calibração, prevalência, n e C), desvio máximo {c.max_abs_dev.max():.2g} (tolerância {TOL:g}).')
    if len(R['x02bm']):A(f' As mesmas predições, reproduzidas de forma independente pelo código do 02-B.M, diferem no máximo {R["x02bm"].max_abs_dp.max():.2g} em probabilidade ({int(R["x02bm"].missing.sum())} ausentes).')
    A('\n\n**Correção da Figura G10.** A G10 do relatório saiu só com a diagonal. Causa: o gráfico filtrava `pred_reliability.csv` pela coluna `scheme` com os rótulos longos de `pred_summary` ("LOFO (família retida)"…), enquanto a tabela de calibração usa "LOFO", "GROUP" e "TEST"; nenhuma linha casava, e a verificação de marcas aceitava 0 = 0. '
      f'Os dados de calibração estavam corretos: a tabela recalculada a partir das predições individuais é idêntica à salva (desvio {R["rel_dev"]:.2g}). A Figura A1 é a G10 corrigida; a verificação de marcas agora exige pelo menos um ponto por painel.\n')
    rl=R['rel'];ps=pd.read_csv(SRC/'analysis'/'pred_summary.csv');ps=ps[ps.model.str.startswith('C')].assign(k=lambda x:x.scheme.map(SCHEME_KEY))
    def top(s,r):
        g=rl[(rl.scheme==s)&(rl.response==r)].sort_values('mean_pred').iloc[-1];sl=ps[(ps.k==s)&(ps.response==r)].calib_slope_pooled.iloc[0]
        return f'{s} {fnum(g.mean_pred,2)} → {fnum(g.obs_rate,3)} (inclinação {fnum(sl,2)})'
    A('A Figura A1 mostra, para o modelo C, a taxa observada de sucesso contra a probabilidade média prevista em cada decil de probabilidade, nos três esquemas de validação (à esquerda, sucesso estrito; à direita, normalizado); a diagonal tracejada é a calibração perfeita. '
      f'O GROUP fica perto da diagonal nas duas respostas. Fora das famílias de treino a calibração se degrada de forma desigual: o decil de maior probabilidade prevista, com a inclinação de calibração agrupada entre parênteses, é, no sucesso estrito, {"; ".join(top(s,"success") for s in ("GROUP","LOFO","TEST"))}; no normalizado, {"; ".join(top(s,"normalized_success") for s in ("GROUP","LOFO","TEST"))}. '
      'A inversão é forte no estrito do LOFO e no normalizado externo; o normalizado do LOFO acompanha a diagonal mais de perto. Os decis misturam famílias, então a curva também reflete composição entre famílias.\n')
    A('<p align="center">Figura A1 - Calibração do modelo C por esquema de validação (G10 corrigida)</p>\n\n![Calibração do modelo C por esquema de validação](figures/A1_G10_calibracao_corrigida.png)\n\nFonte: elaboração própria a partir das predições individuais refeitas do Passo 02-B (sem nova inferência).\n')
    s=R['auc_summ'];x=s[s.model=='C'][['scheme','response','families','AUC_defined','coverage_runs','AUC_family_macro','AUC_family_macro_sem_F08','AUC_pooled']].round(4)
    A('**AUC por família.** A AUC agrupada mistura a separação entre famílias com a separação dentro delas. A tabela abaixo dá, para o modelo C, a AUC média das famílias com as duas classes presentes (macro), a cobertura dessas famílias em execuções e a mesma média sem F08 (por família, modelo e esquema em `analysis/auc_by_family.csv`):\n')
    A(md(x)+'\n')
    A('No GROUP a AUC agrupada do C é alta e a média por família fica perto de 0,5 ou abaixo: grande parte da discriminação agrupada é compatível com diferenças entre famílias. Isso não demonstra ausência de sinal dentro das famílias (sem F08, a média é 0,58). É a mesma leitura do 02-B.M (§6.4 daquele relatório).\n')
    t=R['trunc'];A('**Truncamento e o critério de Brier.** O critério pré-registrado exige Brier(C) ≤ Brier(B) − 0,01 **e** Brier(C) < Brier(A) (`criterio_Brier`). A coluna `delta_alcancavel` diz se a primeira parte é possível: onde Brier(B) < 0,01, ela exigiria Brier negativo, ou seja, é inalcançável por construção. No LOFO, C cumpre a primeira parte (0,0925 ≤ 0,1299) e falha a segunda (A = 0,0468). A regra original fica mantida e o veredito não muda; registra-se a limitação:\n')
    A(md(t.round(5))+'\n')
    A('## 2. Replicação externa, métodos de intervalo e multiplicidade (parecer §3.2)\n')
    x=R['rep17'];k=len(x);ss=int(x.same_sign.sum());ins=int(x.test_inside_dev_prediction.astype(bool).sum());exz=int(x.test_interval_excludes_zero.sum());shown=int(x.na_tabela_do_relatorio.sum())
    det=x.estimando.str.startswith('constante');pz=int(((x.dev_pred_t_lo<=0)&(x.dev_pred_t_hi>=0)).sum());exz_s=int((x.test_interval_excludes_zero&~det).sum());ns=int((~det).sum())
    A(f'O relatório do 02-B (§9.1) afirma que, dos 17 pares termo × resposta cujo intervalo bootstrap de desenvolvimento exclui zero, 17 mantêm o sinal nas famílias externas e 17 caem no intervalo de predição. A tabela de replicação publicada no §7.2 mostrava só 4 das 7 respostas (28 pares), com {shown} desses 17. '
      f'Os dados completos estavam em `analysis/replication.csv` (49 pares). Conferência: dos {k} pares, {ss} mantêm o sinal, {ins} caem no intervalo de predição t(G−1) de desenvolvimento e {exz} têm intervalo externo que também exclui zero. '
      'Os cinco que faltavam na tabela publicada (H_policy_mean/T, prompt_tokens/S, prompt_tokens/C, success_pp/T, success_pp/SC) estão abaixo com os demais. A alegação 17/17 fica verificada quanto ao sinal, com três ressalvas. '
      f'(i) Dois dos 17 (prompt_tokens de S e de C) são constantes de desenho (o comprimento do prompt não varia entre sementes), e sua "replicação" não é evidência de efeito estocástico: restam {ns} efeitos estocásticos replicados em sinal, dos quais {exz_s} têm intervalo externo que exclui zero. '
      f'(ii) "Cair no intervalo de predição" quase não informa: o intervalo de predição t(G−1) de desenvolvimento inclui zero em {pz} dos {k} pares, então seria satisfeito também por efeito nulo. (iii) A replicação é de sinal, não de magnitude.\n')
    m=R['dl17'];A('Intervalos DerSimonian–Laird (pré-registrados) dos mesmos 17 pares, no desenvolvimento; ND quando degenerado:\n');A(md(m.round(4))+'\n')
    A(md(x[['term','metric','dev_effect','dev_boot_lo','dev_boot_hi','test_effect','test_boot_lo','test_boot_hi','same_sign','test_inside_dev_prediction','test_interval_excludes_zero','na_tabela_do_relatorio','estimando']].round(4))+'\n')
    A('Métodos de intervalo e graus de liberdade (os três respondem a perguntas diferentes e não se escolhe entre eles por conveniência):\n')
    A('- **Bootstrap condicional** (B = 2000, instâncias reamostradas dentro de cada família, famílias fixas): incerteza do efeito médio *nas famílias observadas*; não cobre uma família nova. Largura zero quando todas as instâncias têm o mesmo efeito (constantes de desenho ou ausência de eventos).\n'
      '- **Intervalo de predição t(G − 1)** (pós-hoc, análise 1.0.1): efeito de uma família nova, tratando os efeitos das famílias como sorteios trocáveis; G − 1 graus de liberdade (5 no desenvolvimento, 3 nas externas).\n'
      '- **DerSimonian–Laird** (pré-registrado): média de efeitos aleatórios e intervalo de predição com t(k − 2); degenerado (ND) quando alguma família tem variância intra nula, porque o peso dela seria infinito.\n')
    A(md(R['methods'])+'\n')
    A('**Multiplicidade.** São 49 contrastes por grupo (7 termos × 7 respostas), não independentes, com intervalos marginais de 95 % sem ajuste. Sob nulidade global seriam esperados cerca de 2,45 intervalos excluindo zero por acaso. Os sinais replicados são descritivos e não constituem confirmação populacional: as famílias externas compartilham tipo de saída e avaliador com famílias de desenvolvimento.\n')
    A('## 3. Auditoria independente e cega dos oráculos e dos ND (parecer §3.3)\n')
    b=R['blind'];kk=R['key']
    A(f'**Estado: PENDENTE — exige pessoa independente; não foi executada e não é simulada aqui.** O material foi preparado: `revisao_humana/REVISAO_CEGA_02B.csv` ({len(b)} itens em ordem aleatória, semente {SEED}) traz família, formato exigido, gabarito, saída original e se a geração terminou com EOS, sem tratamento (estilo, contrato, temperatura, semente) e sem as classificações automáticas; '
      f'`chave_revisao_humana/CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv`, em pasta separada, liga cada item ao run_id, ao tratamento e às classificações do avaliador e do oráculo; o cegamento é procedimental (a chave está no mesmo pacote de evidências e deve ser entregue ao revisor só depois). As instruções estão em `revisao_humana/INSTRUCOES.md`. '
      f'O pacote é deliberadamente enriquecido em divergências (346 dos {len(b)} itens), não é amostra representativa das saídas. Composição:\n')
    A(md(kk.estrato.value_counts().rename_axis('estrato').reset_index(name='itens'))+'\n')
    A('As classificações anteriores não são sobrescritas: o resultado da revisão entrará num adendo próprio, ao lado das classes originais.\n')
    c_=R['contracts'];A(f'**Equivalência textual dos contratos (mantida explícita).** A auditoria de contratos feita antes da geração (`manifest/contract_audit.csv` da campanha) confere, para as {c_["texto"]} tarefas de texto, que os pares de contrato (plain × structured) têm a mesma primeira linha de enunciado e a cauda de contrato prevista, e que os pares de estilo recuperam os mesmos parâmetros da tarefa: pares de contrato equivalentes {c_["pares_contrato_equivalentes"]}/{c_["texto"]}, pares de estilo equivalentes em parâmetros {c_["pares_estilo_equivalentes"]}/{c_["texto"]}, cauda correta {c_["cauda_ok"]}/{c_["tarefas"]}, tarefas aprovadas {c_["tudo_ok"]}/{c_["tarefas"]}. A equivalência é de conteúdo da tarefa, não de comprimento: o contrato estruturado acrescenta tokens fixos de entrada.\n')
    A('**Errata de redação (estilo × contrato).** O relatório do 02-B diz, no §9.1 e nas limitações, que "o estilo mistura conteúdo, comprimento e contrato" (também no REPORT_FOR_REVIEW: "Estilo mistura redação, comprimento e contrato"). Isso está errado: o contrato é um fator cruzado e fica fixo dentro do contraste de estilo. A redação correta é: *o contraste de estilo (detailed − concise) mistura comprimento, redação e conteúdo redundante; o contrato é fator separado, cruzado com o estilo, e não entra nesse contraste.* O original fica preservado; a correção vale a partir deste adendo.\n')
    A('## 4. Variância em três níveis, Pareto externo e custos por família (parecer §3.4)\n')
    v=R['v3'];vt=v[v.metrica=='total_tokens']
    A(f'O "V_intra" das figuras G04 e G13 é a variância dentro da família, que junta a variação entre instâncias e a variação entre sementes; não é variância estocástica pura. A decomposição em três níveis, com pesos iguais (1/G por família, 1/n por instância, 1/n por semente) e ddof = 0, é Var_total = E_F E_I Var_semente + E_F Var_I E_semente + Var_F E_I E_semente = W + B_I + B_F. '
      f'Erro máximo da identidade: {v.erro_identidade.max():.2g}; V_intra do 02-B = W + B_I com diferença máxima {v.V_intra_menos_W_mais_BI.abs().max():.2g}; V_intra salvo na análise 1.0.1 reproduzido com diferença máxima {(vt.V_intra_02B-vt.V_intra_02B_salvo).abs().max():.2g}. Tabela completa (tokens totais e de saída) em `analysis/variance_three_levels.csv`.\n')
    A(md(vt[['grupo','style','contract','temperature','W_semente','B_instancia','B_familia','Var_total','V_intra_02B']].round(2))+'\n')
    sg=vt.groupby('grupo')[['W_semente','B_instancia','B_familia']].sum();sh=sg.div(sg.sum(1),axis=0);wv=sg.W_semente/(sg.W_semente+sg.B_instancia)
    prim=vt[(vt.grupo=='dev')&(vt['style']=='concise')&(vt.contract=='plain')&(vt.temperature==0.3)].iloc[0]
    A(f'Nos tokens totais, somando os 8 tratamentos, a parcela entre sementes é minoritária na variância **total** (W: {fnum(sh.loc["dev","W_semente"]*100,1)} % no desenvolvimento e {fnum(sh.loc["test","W_semente"]*100,1)} % nas externas), que é dominada pelas diferenças entre famílias. '
      f'Dentro do **V_intra** usado no Pareto (W + B_I, sem B_F), porém, a parcela entre sementes é a maior no agregado ({fnum(wv["dev"]*100,0)} % no desenvolvimento, {fnum(wv["test"]*100,0)} % nas externas), sobretudo em T = 0,9 e no contrato estruturado; '
      f'no tratamento primário concise/plain/T0,3 domina a parcela entre instâncias (W {fnum(prim.W_semente,2)} contra B_I {fnum(prim.B_instancia,2)}). Assim, o "V_intra" do 02-B mistura ruído de amostragem e heterogeneidade entre instâncias, em proporções que mudam com o tratamento, e não deve ser lido como variância estocástica pura.\n')
    A('A Figura A2 empilha, para cada tratamento, as três parcelas da variância dos tokens totais: entre sementes (W), entre instâncias dentro da família (B_I) e entre famílias (B_F), no desenvolvimento (à esquerda) e nas famílias externas (à direita). Os rótulos do eixo horizontal são estilo|contrato|temperatura.\n')
    A('<p align="center">Figura A2 - Variância dos tokens totais em três níveis por tratamento</p>\n\n![Variância dos tokens totais em três níveis por tratamento](figures/A2_variancia_tres_niveis.png)\n\nFonte: elaboração própria a partir dos registros do Passo 02-B (sem nova inferência).\n')
    pt=R['pareto_test'];nd_=pt[pt.non_dominated]
    A(f'**Pareto externo (descritivo).** Os mesmos três objetivos (média de tokens, V_intra, 1 − taxa de sucesso) nos 8 tratamentos das famílias externas. Não dominados: estrito — {", ".join(nd_[nd_.success=="estrito"].treatment)}; normalizado — {", ".join(nd_[nd_.success=="normalizado"].treatment)}. '
      'O tratamento concise/plain/T0,3, não dominado no desenvolvimento, também é não dominado nas externas, mas não é o único; fica como baseline, não como ótimo robusto validado. Sensibilidades (sem cada família externa, ddof = 1, Var_total) em `analysis/pareto_test_all.csv`.\n')
    A(md(pt[['success','treatment','mean_tokens','variance','one_minus_p','non_dominated','dominated_by']].round(4))+'\n')
    s8=R['pareto_sem_F08'];nd8=s8[s8.non_dominated]
    A(f'**Sensibilidade sem F08 (desenvolvimento).** A análise primária mantém F08. Sem ela, não dominados: estrito — {", ".join(nd8[nd8.success=="estrito"].treatment)}; normalizado — {", ".join(nd8[nd8.success=="normalizado"].treatment)}. A recomputação do Pareto de desenvolvimento reproduz `pareto_all.csv` (= {R["pareto_ok"]}).\n')
    A('**Custo e desempenho por família.** `analysis/family_treatment.csv` traz, por família e tratamento, tokens totais e de saída médios e as taxas de sucesso estrito, normalizado e de truncamento, no desenvolvimento e nas externas. Para estudos futuros, a restrição mínima de qualidade (por exemplo, taxa de sucesso por família não inferior a um limite fixado) deve ser pré-especificada antes de escolher tratamentos; este adendo não fixa nenhuma, porque o 02-B não a pré-registrou.\n')
    A('## 5. Gate de EOS e versionamento do código (parecer §3.5)\n')
    e=R['eos'];A(f'**Formulação corrigida.** Sob política de parada exclusivamente por EOS ou teto: *truncado ⇔ (sem EOS) ∧ (T_out = cap)*; EOS no último token permitido (T_out = cap com EOS) não é truncamento. A verificação do relatório tinha o rótulo "truncado ⇔ sem EOS ⇔ T_out = cap", falso nesse caso de fronteira; o predicado de fato verificado (truncado = sem EOS, e truncado ⇒ T_out = cap) e o executor (`engine.generate`, que aborta se parar sem EOS antes do teto) já estavam corretos. '
      f'A regra corrigida está em `analysis_core.truncation_expected`, com testes unitários do caso de fronteira (`tests/test_closing.py`). Aplicada aos {e["registros"]} registros do 02-B: {e["truncados"]} truncados, {e["EOS_no_teto"]} com EOS exatamente no teto, {e["divergencias"]} divergências. Nenhum dado anterior foi alterado.\n')
    cv=R['code'];A('**Versões do código.** Hashes separados de geração, avaliação e análise: no congelamento do 02-B (`protocol/FROZEN_02B.json`), na cópia da campanha, no commit do 02-B (`767daba`) e agora (tabela completa em `analysis/code_versions.csv`). '
      f'Arquivos de geração e avaliação iguais ao congelado: {int(cv[cv.grupo!="análise"].igual_ao_congelado.sum())}/{int((cv.grupo!="análise").sum())}. '
      f'Arquivos de análise alterados depois do congelamento: {", ".join(cv[(cv.grupo=="análise")&~cv.igual_ao_congelado].arquivo) or "nenhum"} (análise 1.0.1 e a função acrescentada em `analysis_core.py` por este adendo). '
      f'Na geração, `run.py` difere do congelado: a D44 do 02-B alterou `export_campaign` depois da campanha. A versão congelada (SHA-256 `{cv[cv.arquivo=="run.py"].congelado_02B.iloc[0][:12]}…`) não foi preservada em commit nem no ZIP de evidências do 02-B, que já trazem a versão posterior; por isso a afirmação da D44 de que só a exportação mudou é declarada, mas **não é verificável byte a byte**. '
      'Os demais arquivos de geração e de avaliação (`engine.py`, `evaluators.py`, `oracle_02b.py`…) são iguais ao congelado. Para o 02-C, o congelamento deve guardar uma cópia dos arquivos congelados, não só os hashes. '
      'O manifesto histórico da exportação (`EXPORT_MANIFEST.json` da campanha) fica como está; o manifesto deste adendo é `EXPORT_MANIFEST_ADENDO_02B.json`.\n')
    A(md(cv[['grupo','arquivo','igual_ao_congelado','igual_ao_commit_02B']])+'\n')
    A('**Requisito para o 02-C.** O gate de integridade do 02-C deve usar `analysis_core.truncation_expected`; `step02b.py` mantém o rótulo antigo (código congelado do 02-B, não alterado), corrigido só por esta errata.\n')
    A('**Pendências anteriores documentadas (não declaradas cumpridas).** Do relatório do 02-B (§14): revisão adversarial `reviewer2` não executada no 02-B; revisão humana de contratos, oráculos e ND (item 3 acima); pendências herdadas de `decisions/01.md`, `decisions/01B.md` e `decisions/02.md`; top-k como fator candidato, não testado. A revisão adversarial do pacote de encerramento consta do relatório consolidado; ela não substitui retroativamente uma revisão do 02-B.\n')
    A('## 6. Estado dos itens do parecer §3\n')
    A(md(pd.DataFrame(R['status'],columns=['item','estado','evidência']))+'\n')
    A('## 7. Integridade e limitações\n')
    A(md(R['integ'])+'\n')
    A('- Tudo aqui é recomputação determinística do que já existia; nenhum critério, rótulo, corpus, divisão ou modelo foi alterado. As tabelas novas são descritivas; nenhuma comparação inferencial nova é usada para decidir, e por isso o analisador estatístico não se aplica a elas.\n'
      '- A revisão humana cega é condição de entrada do 02-C e continua pendente.\n'
      '- Os intervalos permanecem condicionados às famílias observadas; nada aqui é confirmação externa independente.\n')
    (w/'ADENDO_CORRECOES_02B.md').write_text('\n'.join(L),encoding='utf-8')

INSTR='''# Revisão humana cega — Passo 02-B (oráculos F08/F01C/F10 e ND)

Revisor: pessoa independente do autor do avaliador e dos oráculos. **Não abra `CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv` antes de terminar.**

Para cada linha de `REVISAO_CEGA_02B.csv`, compare a `saida_original` com o `gabarito` e com o `formato_exigido` e preencha, sem consultar o tratamento:

- `formato_conforme`: `sim` se a saída é exatamente no formato exigido (sem texto extra, sem cercas de Markdown); `não` caso contrário; `ND` se a saída foi cortada (`terminou_com_EOS` = False).
- `semantica`: `correta` se o conteúdo é a resposta do gabarito (para F08, matematicamente igual a sqrt(V), mesmo que escrito de outra forma); `incorreta`; `ND` se não dá para decidir (truncada, ambígua).
- `equivalente_nao_conforme`: `sim` quando o conteúdo está certo mas o formato não é o exigido (ex.: F08 escrito como `2*sqrt(3)` em vez de `sqrt(12)`).
- `observacao`: livre.

Não altere nenhuma outra coluna. As classificações automáticas anteriores não serão sobrescritas: o resultado entra num adendo próprio, lado a lado com elas, e as divergências serão discutidas item a item.
'''

def run(work,log):
    w=Path(work);A=w/'analysis';F=w/'figures';H=w/'revisao_humana';[p.mkdir(parents=True,exist_ok=True) for p in (A,F,H)];R={'utc':M.utc(),'code_sha':M.sha(Path(__file__))};rt=[]
    h_par=M.sha(ROOT/PARECER);h_rep=M.sha(SRC/'MORSM_AI_PASSO_02B_RELATORIO_FINAL.md')
    if h_par!=PARECER_SHA:raise ValueError('parecer do 02-B com hash diferente do citado no parecer de encerramento')
    if h_rep!=REPORT_SHA:raise ValueError('relatório do 02-B com hash diferente')
    t0=time.perf_counter();man0=M.manifest_hashes(SRC);d,planned=load(SRC);tasks={t['id']:t for t in jread(ROOT/'data'/'corpus_02B.json')+jread(ROOT/'data'/'corpus_02B_x.json')};rt.append(('carga e manifesto',time.perf_counter()-t0))
    log(f'{len(d)} registros carregados')
    t0=time.perf_counter();ip=individual_predictions(d);rt.append(('predições individuais',time.perf_counter()-t0));M.write_csv(ip,A/'pred_individual.csv');R['ip']=ip
    c=consistency(ip,SRC);M.write_csv(c,A/'pred_consistency.csv');R['consistency']=c;R['x02bm']=cross_check_02bm(ip);M.write_csv(R['x02bm'],A/'pred_cross_check_02bm.csv')
    fam,summ=auc_by_family(ip);M.write_csv(fam,A/'auc_by_family.csv');M.write_csv(summ,A/'auc_by_family_summary.csv');R['auc_summ']=summ
    rel=reliability(ip);M.write_csv(rel,A/'pred_reliability_recomputed.csv');rel_ok,R['rel_dev']=reliability_check(rel,SRC);R['rel']=rel
    R['trunc']=truncation_limits(SRC);M.write_csv(R['trunc'],A/'truncation_brier_limit.csv')
    rep,R['rep17']=replication(SRC);M.write_csv(R['rep17'],A/'replication_17.csv');R['methods']=interval_methods(SRC);M.write_csv(R['methods'],A/'interval_methods.csv')
    fm=pd.read_csv(SRC/'analysis'/'fac_mac_dev.csv').merge(R['rep17'][['term','metric']],on=['term','metric'])
    R['dl17']=fm[['term','metric','mean_effect','re_mean','re_se','tau2','I2','pred_lo','pred_hi','dl_degenerate']];M.write_csv(R['dl17'],A/'dl_intervals_17.csv')
    ca=pd.read_csv(SRC/'manifest'/'contract_audit.csv');nc=ca[ca.phase!='code']
    R['contracts']=dict(tarefas=len(ca),texto=len(nc),pares_contrato_equivalentes=int(nc.contract_pair_equal.astype(str).eq('True').sum()),pares_estilo_equivalentes=int(nc.style_pair_equal.astype(str).eq('True').sum()),
                        cauda_ok=int(ca.tail_ok.astype(str).eq('True').sum()),tudo_ok=int(ca.ok.astype(str).eq('True').sum()))
    R['blind'],R['key']=human_packet(d,tasks,SRC);K_=w/'chave_revisao_humana';K_.mkdir(exist_ok=True)
    R['blind'].to_csv(H/'REVISAO_CEGA_02B.csv',index=False,encoding='utf-8-sig');R['key'].to_csv(K_/'CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv',index=False,encoding='utf-8-sig');(H/'INSTRUCOES.md').write_text(INSTR,encoding='utf-8')
    t0=time.perf_counter();R['v3']=variance_table(d);M.write_csv(R['v3'],A/'variance_three_levels.csv')
    pt,ptsum,ptall,sem8,R['pareto_ok']=pareto_extra(d,SRC);R['pareto_test']=pt;R['pareto_sem_F08']=sem8
    M.write_csv(pt,A/'pareto_test.csv');M.write_csv(ptsum,A/'pareto_test_summary.csv');M.write_csv(ptall,A/'pareto_test_all.csv');M.write_csv(sem8,A/'pareto_dev_sem_F08.csv')
    M.write_csv(family_treatment(d),A/'family_treatment.csv');rt.append(('variância, Pareto e famílias',time.perf_counter()-t0))
    R['eos']=eos_check(d);R['code']=code_versions();M.write_csv(R['code'],A/'code_versions.csv')
    figc=figures(F,rel,R['v3']);M.write_csv(figc,A/'figure_checks.csv')
    man1=M.manifest_hashes(SRC);R['man_n']=len(man0);R['man_same']=man0==man1
    integ=[('parecer do 02-B com o hash citado',h_par==PARECER_SHA,h_par[:12]),('relatório do 02-B com o hash citado',h_rep==REPORT_SHA,h_rep[:12]),
           ('registros carregados = plano (4620)',len(d)==len(planned)==4620,f'{len(d)}/{len(planned)}'),
           ('pred_folds e pred_summary reproduzidos (≤ 1e−9)',bool(c.ok.all()),f'{int(c.ok.sum())}/{len(c)}'),
           ('predições iguais às do 02-B.M (≤ 1e−9)',bool(len(R['x02bm'])>0 and R['x02bm'].max_abs_dp.max()<=TOL and R['x02bm'].missing.sum()==0),f"máx |Δp| {R['x02bm'].max_abs_dp.max():.2g}" if len(R['x02bm']) else 'ND'),
           ('tabela de calibração recalculada = salva',rel_ok,f"{R['rel_dev']:.2g}"),('Pareto de desenvolvimento reproduzido',R['pareto_ok'],''),
           ('identidade W + B_I + B_F = Var_total (≤ 1e−9 relativo)',bool((R['v3'].erro_identidade/R['v3'].Var_total_direta.clip(lower=1)).max()<=TOL),f"{R['v3'].erro_identidade.max():.2g}"),
           ('regra de EOS corrigida sem divergência nos 4620',R['eos']['divergencias']==0,json.dumps(R['eos'])),
           ('figuras: marcas desenhadas = esperadas e > 0 em cada painel',bool(len(figc)==4 and (figc.marcas==figc.esperadas).all() and (figc.marcas>0).all()),f'{len(figc)} painéis'),
           ('manifesto da campanha 02-B idêntico antes/depois',R['man_same'],f'{len(man0)} arquivos'),
           ('torch/transformers não importados',not any(k in sys.modules for k in ('torch','transformers')),'')]
    R['integ']=pd.DataFrame(integ,columns=['verificação','ok','detalhe']);M.write_csv(R['integ'],A/'integrity_checks.csv')
    R['status']=[('1 G10, predições individuais, consistência, AUC por família, truncamento','CUMPRIDO','§1; analysis/pred_individual.csv, pred_consistency.csv, auc_by_family*.csv, truncation_brier_limit.csv; Figura A1'),
                 ('2 replicação dos 17, cinco contrastes, métodos de intervalo, multiplicidade','CUMPRIDO','§2; analysis/replication_17.csv, interval_methods.csv'),
                 ('3 auditoria humana cega F08/F01C/F10 e ND','PENDENTE (exige pessoa independente)','§3; pacote em revisao_humana/, chave em chave_revisao_humana/; equivalência dos contratos explicitada; errata estilo × contrato registrada'),
                 ('4 variância em três níveis, Pareto externo, sem F08, custo por família','CUMPRIDO','§4; analysis/variance_three_levels.csv, pareto_test*.csv, pareto_dev_sem_F08.csv, family_treatment.csv; Figura A2'),
                 ('5 gate de EOS, teste unitário, versões de código, manifestos','CUMPRIDO','§5; analysis_core.truncation_expected, tests/test_closing.py, analysis/code_versions.csv'),
                 ('5 revisão adversarial reviewer2 do 02-B','PENDENTE no 02-B; tratada no encerramento consolidado','§5')]
    M.write_csv(pd.DataFrame(rt,columns=['componente','segundos']).round(3),A/'runtime.csv')
    write_report(w,R)
    ok=bool(R['integ'].ok.all());M.atomic_write(w/'STATUS.json',json.dumps(dict(version=VERSION,status='COMPUTACIONAL_COMPLETO' if ok else 'BLOQUEADO',pendente_humano=['revisão cega F08/F01C/F10 e ND'],utc=M.utc(),
                                                                                   failed=list(R['integ'][~R['integ'].ok]['verificação'])),indent=1,ensure_ascii=False))
    log(f'adendo 02-B: {int(R["integ"].ok.sum())}/{len(R["integ"])} verificações OK');return ok

def main(argv=None):
    ap=argparse.ArgumentParser(description='Adendo 02-B (correções do parecer §3, sem inferência)');ap.add_argument('--workdir',required=True);ap.add_argument('--export',default=None)
    a=ap.parse_args(argv);w=Path(a.workdir);w.mkdir(parents=True,exist_ok=True);log=M.Log(w/'logs'/'console.log');sys.stdout.reconfigure(encoding='utf-8')
    log(f'{VERSION} início');ok=run(w,log)
    if a.export:
        man=M.export(w,a.export,log);M.atomic_write(Path(a.export)/'EXPORT_MANIFEST_ADENDO_02B.json',json.dumps(dict(version=VERSION,files=man),indent=1))
    return 0 if ok else 1

if __name__=='__main__':sys.exit(main())
