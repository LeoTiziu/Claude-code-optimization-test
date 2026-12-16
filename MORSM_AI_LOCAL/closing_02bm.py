"""Encerramento do Passo 02-B.M (`02BM-closing-1.0.0`): ajustes do parecer `MORSM_AI_PARECER_02BM_ENCERRAMENTO_E_TRANSICAO_02C.md` §3.
Lê a exportação `runs/02BM_cpu/02bm_v1` (run-id de origem preservado, manifesto SHA-256 antes/depois) e escreve uma revisão nova;
nenhuma tabela, figura, relatório ou manifesto antigo é alterado. Sem LLM, sem torch, sem novo experimento de Mahalanobis ou kNN:
só recontagens, a sensibilidade do M08 pedida pelo parecer (limiares de p̂ por OOF interno aninhado) e a matriz de concordância do M10."""
import json, math, sys, time
from pathlib import Path
import numpy as np, pandas as pd
import step02bm as M

VERSION='02BM-closing-1.0.0'
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'runs'/'02BM_cpu'/'02bm_v1'
REPORT_SHA='4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f';REVIEW_SHA='ee4cd53171153a382b6ef1127d69dae72da6df725bbae1465f21d34fdca74cf9'
PARECER='MORSM_AI_PARECER_02BM_ENCERRAMENTO_E_TRANSICAO_02C.md'
TOL=1e-9

def load(src=SRC):
    A=src/'analysis';pf=pd.read_csv(src/'data'/'prefix_features.csv');pf.index=pf.task_id.values
    go=pd.read_csv(src/'data'/'generation_outcomes.csv',low_memory=False)
    for c in ('success','normalized_success','truncated'):go[c]=M._bool(go[c]).astype(bool)
    rd=lambda n:pd.read_csv(A/n,dtype={'fold':str},low_memory=False)
    return pf,go,rd

# ------------------------------------------------------------------ (a) F08 recount: the §6.6 column was a proportion labelled as a count
def f08_recount(pf,rd):
    dist=rd('distance_scores.csv');thr=rd('thresholds.csv');fd=rd('family_diagnostics.csv');rows=[];chk=[]
    lo=dist[(dist.scheme=='LOFO')&(dist.role=='heldout')&(dist.method=='LW')].merge(pf[['task_id','style','contract']],on='task_id')
    for f,g in lo.groupby('fold'):
        t95=float(thr[(thr.scheme=='LOFO')&(thr.fold==f)&(thr.method=='LW')].q95.iloc[0]);flag=(g.score>t95).to_numpy()
        saved=g.flag95.astype(float).to_numpy()==1.;rate=float(fd[(fd.reference.str.startswith('LOFO'))&(fd.method=='LW')&(fd.family==f)].flag95_rate.iloc[0])
        by=g.assign(flag=flag).groupby(['style','contract']).agg(n=('task_id','size'),sinalizadas=('flag','sum'),mediana=('score','median')).reset_index()
        by['proporcao']=by.sinalizadas/by.n;by.insert(0,'familia',f);by['limiar_q95']=t95;rows.append(by)
        chk.append(dict(familia=f,n=len(g),sinalizadas_total=int(flag.sum()),soma_estratos=int(by.sinalizadas.sum()),flag_salvo_igual=bool((flag==saved).all()),
                        taxa_family_diagnostics=rate,taxa_recalculada=float(flag.mean()),ok=bool(int(by.sinalizadas.sum())==int(flag.sum()) and (flag==saved).all() and abs(rate-flag.mean())<=TOL)))
    return pd.concat(rows,ignore_index=True),pd.DataFrame(chk)

# ------------------------------------------------------------------ (b) superseded bootstrap and fixed-ok checks
def bootstrap_mentions(files):
    """Every mention of the refit bootstrap must use the grouped version, mark the frozen one as superseded, describe its leak,
    or be a line of the file inventory."""
    rows=[]
    for p in files:
        for i,l in enumerate(Path(p).read_text(encoding='utf-8').splitlines(),1):
            if 'refit_bootstrap' in l or ('reajuste' in l and 'bootstrap' in l.lower()):
                low=l.lower();rows.append(dict(arquivo=Path(p).name,linha=i,usa_versao_agrupada=('agrupad' in low or 'grouped' in low or 'mesmo grupo' in low),
                                              marca_superada=('superad' in low),descreve_vazamento=('vazament' in low or 'vazava' in low),inventario=l.startswith('| analysis/'),trecho=l[:220]))
    a=pd.DataFrame(rows);a['ok']=a.usa_versao_agrupada|a.marca_superada|a.descreve_vazamento|a.inventario;return a
def superseded_audit(src,files=None):
    """Mentions audit (default: the two original reports) + whether the scientific gate uses the refit bootstrap + the fixed-ok rows."""
    a=bootstrap_mentions(files or [src/'MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md',src/'MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW.md'])
    g=pd.read_csv(src/'analysis'/'gate_scientific.csv');gate_uses=bool(g.astype(str).apply(lambda c:c.str.contains('reajuste|refit',regex=True)).any().any())
    # the two fixed-True rows are identified in the report's §7.1 table (note "gravada com ok fixo"); the CSV itself has no note
    rep=(src/'MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md').read_text(encoding='utf-8').splitlines()
    names={l.split('|')[1].strip() for l in rep if l.startswith('| ') and 'ok fixo' in l}
    ic=pd.read_csv(src/'analysis'/'integrity_checks.csv');fixed=ic[ic.check.isin(names)]
    if len(fixed)!=len(names) or not len(fixed):raise ValueError(f'linhas com ok fixo não localizadas no CSV: {names}')
    return a,dict(gate_cientifico_usa_bootstrap_reajuste=gate_uses,linhas_ok_fixo=len(fixed),verificacoes_reais_principal=int(len(ic)-len(fixed)),
                  reais_principal_ok=bool(ic[~ic.index.isin(fixed.index)].ok.astype(bool).all()),
                  adendo_ok=bool(pd.read_csv(src/'analysis'/'integrity_addendum.csv').ok.astype(bool).all()),fixas=list(fixed.check))

# ------------------------------------------------------------------ (c) M08 sensitivity: thresholds of p̂-based scores from nested inner OOF of C
def inner_oof_p(tr,pf,resp=M.PRIMARY):
    """Inner out-of-fold p̂ of model C on the outer training rows: GroupKFold(<=5) by instance; each inner fit chooses its own C
    (fit_predict nests a further CV by instance). Uses only the outer training rows and labels."""
    tr=tr.reset_index(drop=True);p=np.full(len(tr),np.nan)
    for a,b in M.gkf(tr.instance.nunique()).split(tr,groups=tr.instance.to_numpy()):
        p[b]=M.fit_predict(M.Features(pf),'C',tr.iloc[a],[tr.iloc[b]],resp)[0][0]
    return p
def m08_nested(pf,go,rd,log=print):
    preds=rd('model_predictions.csv');dist=rd('distance_scores.csv');thr_p=rd('p_thresholds.csv')
    dev=go[go.split=='dev'].reset_index(drop=True);ext=go[go.split=='ext'].reset_index(drop=True)
    refs=M.build_refs(pf,M.group_fold_map(dev));c=M.m08_frame(preds,dist,go,thr_p,refs);tq=[]
    for s,f,tr,te in M.outer_folds(dev,ext):
        p=inner_oof_p(tr,pf)
        if not np.isfinite(p).all():raise ValueError(f'OOF interno incompleto em {s}/{f}')
        sf,se=1-p,1-np.abs(2*p-1)
        for q in M.RC_QUANTS:tq.append(dict(scheme=s,fold=f,quantile=q,thr_fail_oof=float(np.quantile(sf,q)),thr_err_oof=float(np.quantile(se,q)),n_train=len(tr),distinct_p_train=int(len(np.unique(np.round(p,12))))))
        log(f'M08 OOF interno {s}/{f}: {len(tr)} linhas')
    tq=pd.DataFrame(tq)
    for q in M.RC_QUANTS:
        t=tq[tq['quantile']==q].set_index(['scheme','fold'])
        c[f't_failoof_{q}']=[t.at[(s,f),'thr_fail_oof'] for s,f in zip(c.scheme,c.fold)];c[f't_erroof_{q}']=[t.at[(s,f),'thr_err_oof'] for s,f in zip(c.scheme,c.fold)]
    c['s_failoof']=c.s_fail;c['s_erroof']=c.s_err;rows=[]
    for s,g in c.groupby('scheme',sort=False):
        y=g.y.to_numpy();p=g.p.to_numpy();tok=g.total_tokens.to_numpy(float)
        for k,lab in (('LW','D²_LW (OOF interno, congelado)'),('fail','1 − p̂, limiar in-sample (congelado)'),('failoof','1 − p̂, limiar OOF interno (sensibilidade)'),
                      ('err','1 − |2p̂ − 1|, limiar in-sample (congelado)'),('erroof','1 − |2p̂ − 1|, limiar OOF interno (sensibilidade)')):
            sc=g['s_'+k].to_numpy(float)
            for q in M.RC_QUANTS:
                t=g[f't_{k}_{q}'].to_numpy(float);acc=sc<=t
                rows.append(dict(scheme=s,score=k,rotulo=lab,quantil_nominal=q,cobertura_alvo=q,**M._sel(acc,y,p,tok),empates_no_limiar=int(np.isclose(sc,t,rtol=0,atol=1e-12).sum()),
                                 rejeitados=int((~acc).sum()),falhas_rejeitadas=int((1-y)[~acc].sum())))
    r=pd.DataFrame(rows);r['dif_cobertura']=r.coverage-r.cobertura_alvo
    return r,tq,c

# ------------------------------------------------------------------ (d) M10 flag concordance (same references as M.m10, scores recomputed and checked)
def m10_flags(pf,rd):
    from scipy.stats import spearmanr
    dev=pf[pf.split=='dev'];refs=M.build_refs(pf,M.group_fold_map(pd.read_csv(SRC/'data'/'generation_outcomes.csv',low_memory=False).query("split=='dev'").reset_index(drop=True)))
    allids=list(pf.index);R=refs[('EXT','dev')];P=pf.loc[allids];X=P[M.ATTRS].to_numpy(float);inst=P.instance.to_numpy();V={}
    V['primária']=(R.score(pf,allids)['LW'],R.thr['LW'][0.95])
    for f in M.DEV_FAMILIES:L=refs[('LOFO',f)];V[f'sem {f}']=(L.score(pf,allids)['LW'],L.thr['LW'][0.95])
    ds=sorted(dev.index);R3=M.Ref(pf,ds,attrs=M.INFO);V['3 atributos']=(R3.score(pf,allids)['LW'],R3.thr['LW'][0.95])
    Rr=M.Ref(pf,ds,robust=True);V['robusta']=(Rr.score(pf,allids)['LW'],Rr.thr['LW'][0.95])
    im=pf.loc[ds].groupby(['instance','family'])[M.ATTRS].mean().reset_index();im.index=im.instance.values;im['split']='dev'
    Ri=M.Ref(im,list(im.index));V['média de instância']=(Ri.g.scores(X,inst)['LW'],Ri.thr['LW'][0.95])
    V['Mahalanobis convencional']=(R.score(pf,allids)['M'],R.thr['M'][0.95]);V['pseudoinversa']=(R.score(pf,allids)['M_pinv'],R.thr['M_pinv'][0.95])
    flags={k:(v>t) for k,(v,t) in V.items()};names=list(flags);n=len(allids);jac=[];base=V['primária'][0]
    for a in names:
        for b in names:
            fa,fb=flags[a],flags[b];u=int((fa|fb).sum());i=int((fa&fb).sum())
            jac.append(dict(a=a,b=b,positivos_a=int(fa.sum()),positivos_b=int(fb.sum()),ambos=i,uniao=u,jaccard=i/u if u else math.nan,concordancia=float((fa==fb).mean())))
    summ=pd.DataFrame([dict(variante=k,n=n,sinalizadas=int(flags[k].sum()),taxa=float(flags[k].mean()),spearman_vs_primaria=float(spearmanr(base,V[k][0]).statistic),
                            jaccard_vs_primaria=float(((flags[k]&flags['primária']).sum())/max(1,(flags[k]|flags['primária']).sum())),concordancia_vs_primaria=float((flags[k]==flags['primária']).mean())) for k in names]
                      +[dict(variante='OAS em vez de Ledoit–Wolf',n=n,sinalizadas=None,taxa=None,spearman_vs_primaria=None,jaccard_vs_primaria=None,concordancia_vs_primaria=None)])
    # consistency with the saved sensitivity.csv (same order of the 12 non-OAS rows)
    sv=rd('sensitivity.csv');sv=sv[~sv.variant.str.startswith('OAS')].reset_index(drop=True);mine=summ[summ.taxa.notna()].reset_index(drop=True)
    dev_=float(max((sv.flag95_rate-mine.taxa).abs().max(),(sv.flag95_agreement-mine.concordancia_vs_primaria).abs().max(),(sv.spearman_vs_primary-mine.spearman_vs_primaria).abs().max()))
    return pd.DataFrame(jac),summ,dev_

# ------------------------------------------------------------------ (e) M08 observed costs and failures among rejected (frozen run, q90)
def m08_costs(rd):
    rc=rd('risk_coverage.csv');x=rc[(rc['quantile'].astype(str)=='0.9')].copy()
    return x[['scheme','score','n','n_accepted','coverage','risk','fail_rejected','successes_rejected','tokens_accepted_mean','tokens_rejected_mean']]
