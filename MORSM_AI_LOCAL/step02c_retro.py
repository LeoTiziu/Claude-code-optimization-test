"""Passo 02-C, parte 1 — auditoria retrospectiva dos registros do 02-B local (CPU, sem inferência, sem LLM, sem torch).

Dois avaliadores, nunca misturados:
  * HIST  = evaluators.evaluate(..., extended=False): o avaliador congelado que classificou o 02-B. Reaplicado a cada registro bruto,
            deve reproduzir exatamente os campos gravados (verificação bloqueante). Os sucessos históricos não são redefinidos.
  * EXT   = evaluators.evaluate(..., extended=True): ampliação prevista no plano original do 02-C (equivalência aritmética da F08 por AST
            restrita; padrões lambda de C_SORT; índice/fatia; sorted(reverse=)). Versão própria (RETRO_VERSION), EXPLORATÓRIA.
Nenhum código candidato é executado: evaluators usa ast.parse/compile só para sintaxe e um interpretador AST com operações enumeradas.
Distinções reportadas: normalização (retirada de cerca integral, regra congelada), equivalência aritmética (valor), correção procedimental
(só onde a revisão do 02-B.H a classificou), reparo semântico (não realizado: nenhuma regra altera conteúdo)."""
import argparse, json, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd
import step02bm as M
import step02 as S2
from step01 import md, jread
from evaluators import evaluate

RETRO_VERSION='02C-retro-1.0.0'
ROOT=Path(__file__).resolve().parent;SRC=ROOT/'runs'/'local_v1_r2'/'02B_cuda';BH=ROOT/'runs'/'02BH_cpu'/'02bh_v1'
OUT_REL='runs/local_v1_r2/02C_retro_cpu'
CLASSES=list(S2.OUTCOME_CLASSES)
SEM3=lambda v:'correta' if v is True else ('incorreta' if v is False else 'ND')
COLAB_REF={'main_old_success':277,'main_new_success':389,'main_semantic_correct':397,'main_semantic_pending':49,'main_semantic_incorrect':274,
           'code_new_success':59,'code_n':60,'F08_semantic_correct':9,'F08_semantic_incorrect':79,'F08_semantic_pending':32,'main_tokens':61430}

def write_csv(df,p):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp')
    with open(tmp,'w',encoding='utf-8',newline='') as f:df.to_csv(f,index=False,lineterminator='\n')
    tmp.replace(p)

def load_inputs():
    plan=jread(ROOT/'data'/'plan_02B.json')+jread(ROOT/'data'/'plan_02B_x.json')
    tasks={t['id']:t for t in jread(ROOT/'data'/'corpus_02B.json')+jread(ROOT/'data'/'corpus_02B_x.json')};tests=jread(ROOT/'data'/'code_tests_02B.json')
    return plan,tasks,tests

def classify_all(plan,tasks,tests,log):
    """Re-evaluates every raw record with HIST and EXT. Returns one row per planned run (no duplicates)."""
    rows=[];preserved={r['run_id'] for r in jread(ROOT/'data'/'plan_02B.json')}
    for i,r in enumerate(plan):
        z=jread(SRC/'raw'/f"{r['run_id']}.json");t=tasks[r['task_id']];tt=tests.get(r['family']) if r['phase']=='code' else None
        t0=time.perf_counter();h=evaluate(t,z['response'],z['eos'],tt,False);t1=time.perf_counter();e=evaluate(t,z['response'],z['eos'],tt,True);t2=time.perf_counter()
        hc=S2.outcome_class(dict(h,eos=z['eos']));ec=S2.outcome_class(dict(e,eos=z['eos']));sc=S2.outcome_class(dict(z))
        rows.append(dict(run_id=r['run_id'],block=z.get('block'),phase=r['phase'],family=r['family'],instance=z.get('instance'),task_id=r['task_id'],style=z.get('style'),contract=z.get('contract'),
                         temperature=z.get('temperature'),cap=z['cap'],cap_ref_run_id=z.get('cap_ref_run_id'),preserved_780=r['run_id'] in preserved,eos=bool(z['eos']),total_tokens=int(z['total_tokens']),
                         stored_success=bool(z['success']),stored_normalized=bool(z['normalized_success']),stored_semantic=SEM3(z['semantic_ok']),stored_outcome=sc,
                         hist_success=bool(h['success']),hist_normalized=bool(h['normalized_success']),hist_semantic=SEM3(h['semantic_ok']),hist_outcome=hc,hist_fence=bool(h['removed_fence']),
                         ext_success=bool(e['success']),ext_normalized=bool(e['normalized_success']),ext_semantic=SEM3(e['semantic_ok']),ext_outcome=ec,
                         hist_supported=h.get('supported'),ext_supported=e.get('supported'),
                         hist_reproduces_stored=bool(h['success']==z['success'] and h['normalized_success']==z['normalized_success'] and SEM3(h['semantic_ok'])==SEM3(z['semantic_ok']) and hc==sc),
                         eval_seconds_hist=t1-t0,eval_seconds_ext=t2-t1))
        if (i+1)%1000==0:log(f'retro {i+1}/{len(plan)}')
    d=pd.DataFrame(rows)
    d['transition']=d.hist_outcome+' → '+d.ext_outcome
    d['distincao']=np.select([~d.eos,d.hist_success,d.hist_normalized & ~d.hist_success,~d.hist_normalized & d.ext_normalized,
                              (d.family=='F08') & (d.ext_semantic=='correta') & ~d.ext_normalized,(d.ext_semantic=='correta') & ~d.ext_normalized],
                             ['ND por truncamento (não recuperável)','sucesso estrito histórico','normalização (cerca integral, regra congelada)','recuperado só pela ampliação AST (exploratório)',
                              'equivalência aritmética sem conformidade de formato','semântica correta sem conformidade (outras famílias)'],default='sem recuperação')
    return d

def summary(d,keys):
    g=d.groupby(keys,dropna=False);out=g.agg(n=('run_id','size'),hist_estrito=('hist_success','sum'),hist_normalizado=('hist_normalized','sum'),ext_normalizado=('ext_normalized','sum'),
                                          ext_sem_correta=('ext_semantic',lambda s:int((s=='correta').sum())),ext_sem_incorreta=('ext_semantic',lambda s:int((s=='incorreta').sum())),ext_sem_ND=('ext_semantic',lambda s:int((s=='ND').sum())),
                                          hist_sem_ND=('hist_semantic',lambda s:int((s=='ND').sum())),truncados=('eos',lambda s:int((~s).sum())),tokens=('total_tokens','sum')).reset_index()
    for k in ('hist_estrito','hist_normalizado','ext_normalizado'):out['CPS_'+k]=[t/s if s else np.nan for t,s in zip(out.tokens,out[k])]
    out['recuperado_so_por_normalizacao']=out.hist_normalizado-out.hist_estrito;out['alterado_so_pela_ampliacao']=out.ext_normalizado-out.hist_normalizado
    return out

def transitions(d):return d.groupby(['phase','family','hist_outcome','ext_outcome']).size().reset_index(name='n')

def review_compare(d,log):
    """Independent reference: the blind human review (555 items, declaration in decisions/02BH_procedencia.md). Circularity: the review's
    'sucesso_apenas_normalizado' class was derived with the oracle; semantic correctness (correta/incorreta/ND) is the reviewer's own label."""
    import step02bh as H
    j,_,_=H.inputs();x=j.merge(d,on='run_id',how='left',validate='one_to_one',suffixes=('_chave',''))
    if x.hist_outcome.isna().any():raise ValueError('revisão sem registro correspondente')
    rows=[]
    for ev in ('hist','ext'):
        p=x[ev+'_semantic'];r=x.semantica
        for lab,sub in (('todos',x.index==x.index),('F08',x.familia=='F08'),('sem F08',x.familia!='F08')):
            pp,rr=p[sub],r[sub];both=(pp!='ND')&(rr!='ND')
            rows.append(dict(avaliador={'hist':'histórico (extended=False)','ext':'ampliação 02-C (extended=True)'}[ev],recorte=lab,n=int(sub.sum()),concordancia_3=float((pp==rr).mean()),
                             FP=int(((pp=='correta')&(rr!='correta')).sum()),FN=int(((pp!='correta')&(rr=='correta')).sum()),avaliador_ND=int((pp=='ND').sum()),revisao_ND=int((rr=='ND').sum()),
                             n_determinados_ambos=int(both.sum()),concordancia_determinados=float((pp[both]==rr[both]).mean()) if both.any() else np.nan))
    fp=x[(x.ext_semantic=='correta')&(x.semantica!='correta')][['review_id','run_id','familia','block','ext_semantic','semantica','saida_original']]
    f8=pd.read_csv(BH/'analysis'/'auditoria_f08.csv',keep_default_na=False) if (BH/'analysis'/'auditoria_f08.csv').exists() else None
    proc=None
    if f8 is not None and 'categoria' in f8.columns:
        y=f8.merge(d[['run_id','ext_semantic','ext_normalized']],on='run_id',how='left');proc=y.groupby(['categoria','ext_semantic']).size().reset_index(name='n')
    log(f'revisão: {len(x)} itens cruzados');return pd.DataFrame(rows),fp,proc

def colab_reference(tasks,tests):
    """Reference test only: Colab 02-B records reconstructed from Markdown (historico/02C.md §8). NOT original bytes: '<br>' -> newline,
    cell padding stripped; any literal '<br>' or leading/trailing spaces of the original are unrecoverable."""
    lines=(ROOT/'historico'/'02C.md').read_text(encoding='utf-8').split('\n');i=next(k for k,s in enumerate(lines) if s.startswith('## 8.'))
    hdr=[c.strip() for c in lines[i+2].strip().strip('|').split('|')];rows=[];bad=0
    for s in lines[i+4:]:
        if not s.startswith('| '):break
        c=[v.strip() for v in s.strip()[2:-2].split(' | ')]
        if len(c)!=len(hdr):bad+=1;continue
        rows.append(dict(zip(hdr,c)))
    h=pd.DataFrame(rows);out=[]
    for r in h.itertuples():
        t=tasks[r.task_id];tt=tests.get(r.family) if r.phase=='code' else None;resp=r.response.replace('<br>','\n');eos=r.eos=='True'
        a=evaluate(t,resp,eos,tt,False);b=evaluate(t,resp,eos,tt,True)
        out.append(dict(run_id=r.run_id,phase=r.phase,family=r.family,total_tokens=int(r.total_tokens),colab_success=r.success=='True',colab_new_success=r.normalized_success=='True',colab_semantic_revised=r.semantic_revised,
                        local_hist_success=bool(a['success']),local_ext_normalized=bool(b['normalized_success']),local_ext_semantic={True:'True',False:'False',None:'ND'}[b['semantic_ok']]))
    o=pd.DataFrame(out);mn=o[o.phase=='main'];cd=o[o.phase=='code'];f8=mn[mn.family=='F08']
    obs={'main_old_success':int(mn.local_hist_success.sum()),'main_new_success':int(mn.local_ext_normalized.sum()),'main_semantic_correct':int((mn.local_ext_semantic=='True').sum()),
         'main_semantic_pending':int((mn.local_ext_semantic=='ND').sum()),'main_semantic_incorrect':int((mn.local_ext_semantic=='False').sum()),'code_new_success':int(cd.local_ext_normalized.sum()),'code_n':len(cd),
         'F08_semantic_correct':int((f8.local_ext_semantic=='True').sum()),'F08_semantic_incorrect':int((f8.local_ext_semantic=='False').sum()),'F08_semantic_pending':int((f8.local_ext_semantic=='ND').sum()),'main_tokens':int(mn.total_tokens.sum())}
    ref=pd.DataFrame([dict(item=k,colab=v,reavaliacao_local=obs[k],confere=v==obs[k]) for k,v in COLAB_REF.items()])
    agree=dict(linhas_lidas=len(h),linhas_rejeitadas_no_parse=bad,success_concorda=int((o.colab_success==o.local_hist_success).sum()),new_success_concorda=int((o.colab_new_success==o.local_ext_normalized).sum()),
               semantica_concorda=int((o.colab_semantic_revised==o.local_ext_semantic).sum()),n=len(o))
    return ref,agree,o

def figures(d,F):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    F.mkdir(parents=True,exist_ok=True);checks=[];x=d[d.preserved_780]
    lab={c:c.replace('_',' ') for c in CLASSES}
    # G01 transition matrix HIST x EXT (780)
    m=pd.crosstab(x.hist_outcome,x.ext_outcome).reindex(index=[c for c in CLASSES if c in set(x.hist_outcome)|set(x.ext_outcome)],columns=[c for c in CLASSES if c in set(x.hist_outcome)|set(x.ext_outcome)],fill_value=0)
    fig,ax=plt.subplots(figsize=(8.6,6.2));im=ax.imshow(m.values,cmap='Blues');n_txt=0
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v=int(m.values[i,j]);ax.text(j,i,str(v),ha='center',va='center',color='white' if v>m.values.max()/2 else '#222',fontsize=10);n_txt+=1
    ax.set_xticks(range(m.shape[1]),[lab[c] for c in m.columns],rotation=30,ha='right');ax.set_yticks(range(m.shape[0]),[lab[c] for c in m.index])
    ax.set_xlabel('Classe pela ampliação AST do 02-C (exploratória)');ax.set_ylabel('Classe pelo avaliador histórico (congelado)');fig.colorbar(im,ax=ax,label='registros')
    ax.text(0,-0.9,f'n = {len(x)} registros preservados (720 principais + 60 de código)',fontsize=9,transform=ax.transData);fig.tight_layout()
    for e in ('png','svg'):fig.savefig(F/f'G01_retro_transicoes.{e}',dpi=160)
    plt.close(fig);checks.append(dict(figura='G01_retro_transicoes',marcas=n_txt,esperadas=m.size))
    # G02 F08 semantic classes HIST vs EXT
    f=x[x.family=='F08'];cats=['correta','incorreta','ND'];hv=[int((f.hist_semantic==c).sum()) for c in cats];ev=[int((f.ext_semantic==c).sum()) for c in cats]
    fig,ax=plt.subplots(figsize=(7,4.2));w=.38;b1=ax.bar(np.arange(3)-w/2,hv,w,color='#8c8c8c',label='histórico (congelado)');b2=ax.bar(np.arange(3)+w/2,ev,w,color='#1f77b4',label='ampliação 02-C')
    for bs in (b1,b2):ax.bar_label(bs,fontsize=9)
    ax.set_xticks(range(3),['semântica correta','semântica incorreta','ND']);ax.set_ylabel(f'registros F08 (n = {len(f)})');ax.legend(frameon=False);fig.tight_layout()
    for e in ('png','svg'):fig.savefig(F/f'G02_retro_F08.{e}',dpi=160)
    plt.close(fig);checks.append(dict(figura='G02_retro_F08',marcas=len(b1)+len(b2),esperadas=6))
    # G03 code families: supported and normalized success, HIST vs EXT
    c=x[x.phase=='code'];fam=sorted(c.family.unique());fig,axs=plt.subplots(1,2,figsize=(9,3.8),sharey=True);nb=0
    for ax,(col_h,col_e,tit) in zip(axs,(('hist_supported','ext_supported','suportadas pelo interpretador'),('hist_normalized','ext_normalized','sucesso normalizado'))):
        hv=[int(c[c.family==q][col_h].astype(bool).sum()) for q in fam];ev=[int(c[c.family==q][col_e].astype(bool).sum()) for q in fam]
        b1=ax.bar(np.arange(len(fam))-w/2,hv,w,color='#8c8c8c',label='histórico');b2=ax.bar(np.arange(len(fam))+w/2,ev,w,color='#1f77b4',label='ampliação 02-C');nb+=len(b1)+len(b2)
        for bs in (b1,b2):ax.bar_label(bs,fontsize=9)
        ax.set_xticks(range(len(fam)),fam);ax.set_title(tit,fontsize=10);ax.set_ylim(0,22)
    axs[0].set_ylabel('respostas de código (n = 20 por função)');axs[1].legend(frameon=False,loc='lower right');fig.tight_layout()
    for e in ('png','svg'):fig.savefig(F/f'G03_retro_codigo.{e}',dpi=160)
    plt.close(fig);checks.append(dict(figura='G03_retro_codigo',marcas=nb,esperadas=4*len(fam)))
    return pd.DataFrame(checks)

def main(argv=None):
    ap=argparse.ArgumentParser();ap.add_argument('--workdir',required=True);ap.add_argument('--export',action='store_true');a=ap.parse_args(argv);sys.stdout.reconfigure(encoding='utf-8')
    w=Path(a.workdir);A=w/'analysis';A.mkdir(parents=True,exist_ok=True);log=M.Log(w/'logs'/'console.log');t0=time.perf_counter()
    before=M.manifest_hashes(SRC);plan,tasks,tests=load_inputs();d=classify_all(plan,tasks,tests,log)
    x=d[d.preserved_780];chk=[]
    add=lambda n,o,e,ok:chk.append(dict(verificacao=n,observado=str(o),esperado=str(e),ok=bool(ok)))
    add('registros planejados lidos dos JSON brutos (sem CSV)',len(d),4620,len(d)==4620);add('run_id únicos (sem duplicação)',d.run_id.nunique(),len(d),d.run_id.is_unique)
    add('780 preservados = 720 principais + 60 de código',x.phase.value_counts().to_dict(),{'main':720,'code':60},len(x)==780 and (x.phase=='main').sum()==720 and (x.phase=='code').sum()==60)
    add('avaliador histórico reaplicado reproduz os campos gravados (sucesso, normalizado, semântica, classe)',int(d.hist_reproduces_stored.sum()),len(d),d.hist_reproduces_stored.all())
    add('ampliação nunca retira sucesso estrito histórico',int((d.hist_success&~d.ext_success).sum()),0,not (d.hist_success&~d.ext_success).any())
    add('ampliação nunca recupera truncamento',int((~d.eos&d.ext_normalized).sum()),0,not (~d.eos&d.ext_normalized).any())
    add('torch/transformers não importados',[k for k in ('torch','transformers') if k in sys.modules],[],not any(k in sys.modules for k in ('torch','transformers')))
    s780=summary(x,['phase','family']);stot=summary(x,['phase']);sx=summary(d[d.block.isin(['dev_new','ext_test'])],['block','family'])
    cap=d[d.block=='cap'];scap=summary(cap,['cap','family']);capt=cap.groupby(['cap','hist_outcome','ext_outcome']).size().reset_index(name='n')
    rv,fp,proc=review_compare(d,log);ref,agree,colab=colab_reference(tasks,tests)
    cost=pd.DataFrame([dict(avaliador=k,registros=len(d),segundos_total=float(d[c].sum()),ms_por_registro=float(d[c].mean()*1e3),ms_p95=float(d[c].quantile(.95)*1e3)) for k,c in (('histórico','eval_seconds_hist'),('ampliação 02-C','eval_seconds_ext'))])
    dist=x.groupby(['phase','family','distincao']).size().reset_index(name='n')
    figc=figures(d,w/'figures');add('figuras: marcas desenhadas = esperadas e > 0',figc.to_dict('records'),'iguais',bool((figc.marcas==figc.esperadas).all() and (figc.marcas>0).all()))
    after=M.manifest_hashes(SRC);add('campanha 02-B inalterada (manifesto antes/depois)',len(after),len(before),before==after)
    for n,df in (('retro_registros',d),('retro_resumo_780',s780),('retro_total_780',stot),('retro_transicoes_780',transitions(x)),('retro_distincoes_780',dist),('retro_adendo_devnew_ext',sx),
                 ('retro_cap_pareado',scap),('retro_cap_transicoes',capt),('retro_vs_revisao',rv),('retro_falsos_positivos_ext',fp),('retro_colab_referencia',ref),('retro_colab_registros',colab),
                 ('retro_custo_normalizacao',cost),('retro_figure_checks',figc),('retro_checks',pd.DataFrame(chk))):write_csv(df,A/f'{n}.csv')
    if proc is not None:write_csv(proc,A/'retro_f08_procedimento.csv')
    ok=all(c['ok'] for c in chk)
    st=dict(version=RETRO_VERSION,status='COMPUTACIONAL_COMPLETO' if ok else 'BLOQUEADO',utc=M.utc(),seconds=round(time.perf_counter()-t0,1),checks=f'{sum(c["ok"] for c in chk)}/{len(chk)}',colab_agree=agree,
            source_manifest_files=len(before),fonte=str(SRC.relative_to(ROOT).as_posix()))
    M.atomic_write(w/'RETRO_STATUS.json',json.dumps(st,indent=1,ensure_ascii=False));log(json.dumps(st,ensure_ascii=False))
    print(md(pd.DataFrame(chk)));print(md(stot));print(md(ref));print(md(rv))
    if a.export:
        dest=ROOT/OUT_REL;man=M.export(w,dest,log);M.atomic_write(dest/'EXPORT_MANIFEST_RETRO.json',json.dumps(dict(version=RETRO_VERSION,files=man),indent=1))
    return 0 if ok else 1
if __name__=='__main__':sys.exit(main())
