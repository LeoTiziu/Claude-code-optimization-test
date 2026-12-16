"""Passo 02-C — análise, figuras, relatórios, manifesto e ZIP (análise 02C-analysis-1.0.0). Sem modelo, sem LLM, sem torch.
Lê raw/ (geração) e eval/ (avaliação) da campanha e a auditoria retrospectiva; nunca altera raw/ nem eval/.
Ordem de escrita (lição do 02-B.H): tabelas -> figuras -> adendos -> RELATORIO (inventário de tudo o que já existe, exceto ele mesmo e os
arquivos escritos depois) -> REPORT_FOR_REVIEW -> manifesto (sem si mesmo) -> ZIP -> reverificação dos hashes."""
import argparse, itertools, json, math, os, re, subprocess, sys, time, zipfile, hashlib
from pathlib import Path
import numpy as np, pandas as pd

ANALYSIS_VERSION='02C-analysis-1.0.0'
ROOT=Path(__file__).resolve().parent
ARMS=['B0','F0','F1','F2','F3'];STRATS=['F0','F1','F2','F3'];CONTRASTS=[('F1','F0'),('F2','F0'),('F3','F0'),('F3','F2'),('F1','F3')]
BOOT_B=2000;BOOT_SEED=20261220;FAMILIES=['TRIM','SECOND','DESC','MIDRANGE']
ANALYZER=Path.home()/'.claude'/'skills'/'academic-q1'/'scripts'/'analise_estatistica.py'
COLORS={'B0':'#8c8c8c','F0':'#4c72b0','F1':'#dd8452','F2':'#55a868','F3':'#c44e52'}
LABEL={'B0':'B0 sem retentativa','F0':'F0 sem diagnóstico','F1':'F1 públicos JSON','F2':'F2 texto','F3':'F3 JSON compacto'}

def jload(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def utc():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def write_csv(df,p):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with open(p,'w',encoding='utf-8',newline='') as f:df.to_csv(f,index=False,lineterminator='\n')
def fmt(v,k=3):
    if v is None or (isinstance(v,float) and not math.isfinite(v)):return 'ND'
    if isinstance(v,(bool,np.bool_)):return 'sim' if v else 'não'
    if isinstance(v,(int,np.integer)):return str(int(v))
    if isinstance(v,(float,np.floating)):return f'{v:.{k}f}'.replace('.',',')
    return str(v).replace('|','\\|').replace('\n','<br>')
def md(d,k=3):
    if d is None or len(d)==0:return '_Sem dados._'
    return '\n'.join(['| '+' | '.join(map(str,d.columns))+' |','| '+' | '.join(['---']*len(d.columns))+' |']+['| '+' | '.join(fmt(v,k) for v in r)+' |' for r in d.itertuples(index=False,name=None)])

# ------------------------------------------------------------------ data
def load(folder,ev_material):
    plan=jload(folder/'plan.json');rows=[]
    for r in plan:
        p=folder/'raw'/f"{r['run_id']}.json";q=folder/'eval'/f"{r['run_id']}.json"
        if not (p.exists() and q.exists()):continue
        v=jload(p);e=jload(q)
        rows.append(dict(run_id=r['run_id'],case=r['task_id'],family=r['family'],strategy=r['strategy'],rep=r['rep'],seed=r['seed'],pilot=r['pilot'],T_in=v['prompt_tokens'],T_out=v['output_tokens'],T=v['total_tokens'],
                         T_out_content=v['output_content_tokens'],feedback_tokens_standalone=v['feedback_tokens_standalone'],marginal_input_tokens=v['marginal_input_tokens'],f0_prompt_tokens=v['f0_prompt_tokens'],
                         gen_seconds=v['seconds'],eos=bool(v['eos']),truncated=bool(v['truncated']),stop_reason=v['stop_reason'],prompt_sha256=v['prompt_sha256'],response=v['response'],
                         outcome=e['outcome'],S=int(e['success']),S_strict=int(e['success_strict']),determined=bool(e['determined']),removed_fence=bool(e['removed_fence']),
                         syntax_ok=e['syntax_ok'],structure_ok=e['structure_ok'],supported=e['supported'],public_passed=e['public_passed'],confirmation_passed=e['confirmation_passed'],
                         public_all=bool(e['public_all']),confirmation_all=e['confirmation_all'],technical_errors=e['technical_errors'],eval_seconds=e['eval_seconds'],diagnostic=e['diagnostic'],
                         reg_public_count=e['reg_public_count'],reg_public_any=e['reg_public_any'],reg_public_base=e['reg_public_base'],reg_conf_count=e['reg_conf_count'],reg_conf_any=e['reg_conf_any'],reg_conf_base=e['reg_conf_base'],
                         evaluator_version=e['evaluator_version'],device=v['device']))
    d=pd.DataFrame(rows)
    b0=[]   # baseline without retry: the initial code itself, no model call (0 tokens, 0 corrections by construction)
    for c in ev_material:
        for rep in range(3):
            b0.append(dict(run_id=f"{c['case_id']}_B0_R{rep}",case=c['case_id'],family=c['family'],strategy='B0',rep=rep,pilot=rep==0,T_in=0,T_out=0,T=0,S=0,S_strict=0,truncated=False,determined=True,outcome='falha_testes',
                           public_passed=sum(c['initial_public_passed']),confirmation_passed=sum(c['initial_confirmation_passed']),public_all=all(c['initial_public_passed']),confirmation_all=all(c['initial_confirmation_passed']),
                           reg_public_count=0,reg_public_any=False,reg_public_base=sum(c['initial_public_passed']),reg_conf_count=0,reg_conf_any=False,reg_conf_base=sum(c['initial_confirmation_passed']),gen_seconds=0.,eval_seconds=np.nan,
                           feedback_tokens_standalone=0,marginal_input_tokens=0))
    return d,pd.DataFrame(b0),plan

# ------------------------------------------------------------------ summaries
def arm_summary(d,keys):
    out=[]
    for k,g in d.groupby(keys,sort=False):
        k=k if isinstance(k,tuple) else (k,);det=g[g.determined];n=len(g);S=int(g.S.sum())
        pb=g[g.reg_public_base.fillna(0)>0];cb=g[g.reg_conf_base.fillna(0)>0]
        r=dict(zip(keys,k),n=n,casos=g.case.nunique(),S=S,taxa_S=S/n,S_estrito=int(g.S_strict.sum()),taxa_estrito=g.S_strict.mean(),
               ND_truncamento=int((g.outcome=='ND_truncamento').sum()),ND_nao_suportado=int((g.outcome=='ND_nao_suportado').sum()),invalida_sintaxe=int((g.outcome=='invalida_sintaxe').sum()),
               invalida_estrutura=int((g.outcome=='invalida_estrutura').sum()),falha_testes=int((g.outcome=='falha_testes').sum()),determinados=len(det),
               publicos_todos=int(g.public_all.sum()),publicos_media=float(det.public_passed.mean()) if len(det) else np.nan,ocultos_todos=int(det.confirmation_all.fillna(False).astype(bool).sum()),ocultos_media=float(det.confirmation_passed.mean()) if len(det) else np.nan,
               T_in_media=g.T_in.mean(),T_out_media=g.T_out.mean(),T_media=g['T'].mean(),T_mediana=g['T'].median(),T_dp=g['T'].std(ddof=1) if n>1 else np.nan,T_q25=g['T'].quantile(.25),T_q75=g['T'].quantile(.75),T_min=g['T'].min(),T_max=g['T'].max(),
               feedback_isolado_media=g.feedback_tokens_standalone.mean(),marginal_media=g.marginal_input_tokens.mean(),lat_ger_media_s=g.gen_seconds.mean(),lat_ger_mediana_s=g.gen_seconds.median(),aval_ms_media=g.eval_seconds.mean()*1e3,
               T_soma=int(g['T'].sum()),E_tokens_por_sucesso=(g['T'].sum()/S) if S else np.nan,
               reg_pub_qualquer=int(det.reg_public_any.fillna(False).astype(bool).sum()),reg_pub_denominador=len(det),reg_pub_contagem=float(det.reg_public_count.sum()),reg_pub_base=float(pb[pb.determined].reg_public_base.sum()),
               reg_oc_qualquer=int(det.reg_conf_any.fillna(False).astype(bool).sum()),reg_oc_denominador=len(det),reg_oc_contagem=float(det.reg_conf_count.sum()),reg_oc_base=float(cb[cb.determined].reg_conf_base.sum()))
        r['reg_pub_taxa_agregada']=r['reg_pub_contagem']/r['reg_pub_base'] if r['reg_pub_base'] else np.nan;r['reg_oc_taxa_agregada']=r['reg_oc_contagem']/r['reg_oc_base'] if r['reg_oc_base'] else np.nan
        nd_n=n-len(det);r['reg_oc_pior_caso']=(r['reg_oc_qualquer']+nd_n)/n;r['reg_pub_pior_caso']=(r['reg_pub_qualquer']+nd_n)/n   # worst case: every undetermined attempt counted as a regression
        r['taxa_S_determinados']=(S/len(det)) if len(det) else np.nan;r['taxa_S_limite_superior']=(S+r['ND_truncamento']+r['ND_nao_suportado'])/n
        out.append(r)
    return pd.DataFrame(out)
def variance(d):
    rows=[]
    for s,g in d[d.strategy.isin(STRATS)].groupby('strategy'):
        for m in ('T','S'):
            tot=float(np.var(g[m],ddof=0));cm=g.groupby('case')[m];within=float(cm.var(ddof=0).mean());between=float(np.var(cm.mean(),ddof=0))
            rows.append(dict(strategy=s,metrica=m,var_total=tot,var_dentro_caso=within,var_entre_casos=between,soma=within+between,identidade_ok=abs(tot-within-between)<1e-9))
    return pd.DataFrame(rows)

# ------------------------------------------------------------------ paired contrasts (unit = case)
METRICS={'S':'sucesso funcional (S)','S_strict':'sucesso estrito','T':'tokens totais T','T_in':'tokens de entrada','T_out':'tokens de saída','gen_seconds':'latência de geração (s)','truncated':'truncamento',
         'public_frac':'fração de testes públicos aprovados (só saídas com estrutura válida; exploratório)','hidden_frac':'fração de testes ocultos aprovados (só determinadas; exploratório)','reg_public_any':'R_any público (só determinadas; seleção pós-tratamento)','reg_conf_any':'R_any oculto (só determinadas; seleção pós-tratamento)'}
def case_diffs(d,a,b,m):
    x=d.copy();x['public_frac']=x.public_passed/4;x['hidden_frac']=np.where(x.determined,x.confirmation_passed/6,np.nan)
    for c in ('reg_public_any','reg_conf_any'):x[c]=np.where(x.determined,x[c].astype(float),np.nan)
    x['truncated']=x.truncated.astype(float)
    p=x.pivot_table(index=['case','rep'],columns='strategy',values=m,aggfunc='first')
    if a not in p or b not in p:return pd.Series(dtype=float)
    return (p[a]-p[b]).dropna().groupby(level='case').mean()
def boot_idx(J):return np.random.default_rng(BOOT_SEED).integers(J,size=(BOOT_B,J))
def sign_flip_p(v):
    v=np.asarray(v,float);J=len(v)
    if J==0:return np.nan
    obs=abs(v.mean());s=np.array(list(itertools.product([1,-1],repeat=J)));st=np.abs((s*v).mean(1));return float(np.mean(st>=obs-1e-12))
def holm(ps):
    ps=np.asarray(ps,float);o=np.argsort(ps);m=len(ps);adj=np.empty(m);run=0.
    for i,k in enumerate(o):run=max(run,min(1.,(m-i)*ps[k]));adj[k]=run
    return adj
def contrasts(d,pairs=CONTRASTS,metrics=METRICS):
    rows=[]
    for a,b in pairs:
        for m in metrics:
            cd=case_diffs(d,a,b,m);J=len(cd)
            if J==0:rows.append(dict(contraste=f'{a}-{b}',metrica=m,J_efetivo=0));continue
            v=cd.to_numpy();bs=v[boot_idx(J)].mean(1)
            rows.append(dict(contraste=f'{a}-{b}',metrica=m,descricao=metrics[m],J_efetivo=J,delta=float(v.mean()),ic95_inf=float(np.quantile(bs,.025)),ic95_sup=float(np.quantile(bs,.975)),
                             casos_pos=int((v>0).sum()),casos_neg=int((v<0).sum()),casos_zero=int((v==0).sum()),p_inversao_sinais=sign_flip_p(v),dp_casos=float(v.std(ddof=1)) if J>1 else np.nan,nota=('IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato' if int((v!=0).sum())<=3 else ('T_in determinado pelo desenho: diferença aritmética, sem inferência' if m=='T_in' else ''))))
    c=pd.DataFrame(rows);c['p_holm_5_contrastes']=np.nan
    for m in ('S','T'):
        k=(c.metrica==m)&c.contraste.isin([f'{a}-{b}' for a,b in CONTRASTS]);c.loc[k,'p_holm_5_contrastes']=holm(c.loc[k,'p_inversao_sinais'])
    return c
def family_sensitivity(d):
    rows=[]
    for a,b in CONTRASTS:
        for m in ('S','T'):
            cd=case_diffs(d,a,b,m);fam=d.drop_duplicates('case').set_index('case').family
            for f in FAMILIES:
                v=cd[[c for c in cd.index if fam[c]==f]];w=cd[[c for c in cd.index if fam[c]!=f]]
                rows.append(dict(contraste=f'{a}-{b}',metrica=m,familia=f,delta_familia=float(v.mean()),min_caso=float(v.min()),max_caso=float(v.max()),n_casos=len(v),delta_sem_familia=float(w.mean()),n_casos_sem=len(w)))
    return pd.DataFrame(rows)
def baseline_table(d,b0):
    x=pd.concat([d,b0]);rows=[]
    for a in STRATS:
        for m in ('S','T'):
            cd=case_diffs(x,a,'B0',m);rows.append(dict(contraste=f'{a}-B0',metrica=m,delta=float(cd.mean()),J=len(cd),nota='B0: 0 token adicional e 0 correção por construção; Δ = valor do braço'))
    return pd.DataFrame(rows)
def pareto(summ,var):
    p=summ[['strategy','T_media','taxa_S','reg_oc_taxa_agregada','reg_pub_taxa_agregada']].copy();p['falha']=1-p.taxa_S
    vt=var[var.metrica=='T'].set_index('strategy').var_dentro_caso;p['V_dentro_caso_T']=p.strategy.map(vt)
    # B0 is a reference point only (protocol §8): excluded from the dominance comparison (it would be non-dominated trivially, T = 0)
    p['nao_dominado']=[np.nan if r.strategy=='B0' else not any((q.T_media<=r.T_media) and (q.falha<=r.falha) and ((q.T_media<r.T_media) or (q.falha<r.falha)) for q in p.itertuples() if q.strategy not in (r.strategy,'B0')) for r in p.itertuples()]
    p['nota']=np.where(p.strategy=='B0','referência: fora da dominância','dominância sobre médias, sem incerteza')
    return p

# ------------------------------------------------------------------ post hoc (D60): decided AFTER seeing the results; exploratory; never enters S
POSTHOC_VERSION='02C-posthoc-1.0.0'
FENCE_ONE=re.compile(r'```(?:python|py)?[ \t]*\n(.*?)\n?```',re.S)
def posthoc_extraction(d,ev_material):
    """For outputs classified invalida_sintaxe: if the response holds exactly ONE fenced block (prose around it), evaluate that block with the
    same restricted AST evaluator. Separates format non-compliance (prose + code) from content failure. Does not change S or any frozen rule."""
    import step02c as SC
    from evaluators import unwrap
    evm={c['case_id']:c for c in ev_material};rows=[]
    for r in d[d.outcome=='invalida_sintaxe'].itertuples():
        m=FENCE_ONE.findall(r.response);integral=unwrap(r.response)[1]   # frozen rule: the whole response is one fenced block
        kind='cerca integral (já normalizada; conteúdo inválido)' if integral else ('prosa + 1 bloco cercado' if len(m)==1 else f'{len(m)} blocos cercados')
        if len(m)!=1 or integral:rows.append(dict(run_id=r.run_id,case=r.case,strategy=r.strategy,rep=r.rep,tipo=kind,blocos_cercados=len(m),outcome_post_hoc='não aplicável' if integral else 'sem bloco único extraível',S_post_hoc=False));continue
        e=SC.evaluate_attempt(evm[r.case],dict(run_id=r.run_id,task_id=r.case,response=m[0],eos=r.eos))
        rows.append(dict(run_id=r.run_id,case=r.case,strategy=r.strategy,rep=r.rep,tipo=kind,blocos_cercados=1,outcome_post_hoc=e['outcome'],S_post_hoc=bool(e['success'])))
    ph=pd.DataFrame(rows,columns=['run_id','case','strategy','rep','tipo','blocos_cercados','outcome_post_hoc','S_post_hoc'])
    x=d.merge(ph[['run_id','S_post_hoc']],on='run_id',how='left');x['S_ph']=(x.S.astype(bool)|x.S_post_hoc.fillna(False).astype(bool)).astype(int)
    arm=x.groupby('strategy').agg(n=('run_id','size'),S=('S','sum'),invalida_sintaxe=('outcome',lambda s:int((s=='invalida_sintaxe').sum())),S_mais_post_hoc=('S_ph','sum')).reindex(STRATS).reset_index()
    arm['recuperaveis_post_hoc']=arm.S_mais_post_hoc-arm.S;arm['taxa_S']=arm.S/arm.n;arm['taxa_S_mais_post_hoc']=arm.S_mais_post_hoc/arm.n
    con=contrasts(x,metrics={'S_ph':'S + extração post hoc (exploratório, D60)'})[['contraste','metrica','J_efetivo','delta','casos_pos','casos_neg','casos_zero']]   # A2: no CI or p for a rule chosen after seeing the data
    return ph,arm,con

# ------------------------------------------------------------------ figures
def figures(d,b0,summ,con,par,F,pilot_only=False):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False});F.mkdir(parents=True,exist_ok=True);chk=[]
    def save(fig,name,marks,exp):
        fig.tight_layout()
        for e in ('png','svg'):fig.savefig(F/f'{name}.{e}',dpi=160)
        plt.close(fig);chk.append(dict(figura=name,marcas=marks,esperadas=exp))
    # G00 pilot (R0 only)
    p=d[d.pilot];sp=arm_summary(p,['strategy']).set_index('strategy').reindex(STRATS)
    fig,ax=plt.subplots(1,2,figsize=(9,3.6));b1=ax[0].bar(STRATS,sp.taxa_S,color=[COLORS[s] for s in STRATS]);ax[0].bar_label(b1,labels=[f'{int(s)}/{int(n)}' for s,n in zip(sp.S,sp.n)],fontsize=9)
    ax[0].set_ylim(0,1.12);ax[0].set_ylabel('taxa de sucesso funcional S');b2=ax[1].bar(STRATS,sp.T_media,color=[COLORS[s] for s in STRATS]);ax[1].bar_label(b2,fmt='%.0f',fontsize=9);ax[1].set_ylabel('tokens totais T (média por tentativa)')
    for a in ax:a.set_xlabel('estratégia (piloto R0, n = 12 por braço)')
    save(fig,'G00_piloto',len(b1)+len(b2),8)
    if pilot_only:return pd.DataFrame(chk)
    s=summ.set_index('strategy').reindex(ARMS);x=np.arange(len(ARMS));w=.27
    # G04 public / hidden / full success, pilot markers
    fig,ax=plt.subplots(figsize=(9.5,4.2))
    bars=[ax.bar(x-w,s.publicos_todos/s.n,w,color='#9ecae1',label='todos os 4 públicos'),ax.bar(x,s.ocultos_todos/s.n,w,color='#3182bd',label='todos os 6 ocultos'),ax.bar(x+w,s.taxa_S,w,color='#08519c',label='sucesso S (4 + 6)')]
    pr=arm_summary(pd.concat([d[d.pilot],b0[b0.pilot]]),['strategy']).set_index('strategy').reindex(ARMS);sc=ax.scatter(x+w,pr.taxa_S,marker='D',color='#e6550d',zorder=3,label='S só no piloto (R0)')
    ax.set_xticks(x,[f'{LABEL[a]}\n(n = {int(s.n[a])})' for a in ARMS],fontsize=8.5);ax.set_ylim(0,1.1);ax.set_ylabel('proporção das tentativas');ax.legend(frameon=False,fontsize=8.5,ncol=2)
    save(fig,'G04_sucesso_publico_oculto',sum(len(b) for b in bars)+len(sc.get_offsets()),3*len(ARMS)+len(ARMS))
    # G05 token decomposition
    fig,ax=plt.subplots(figsize=(8.5,4));base=s.T_in_media-s.marginal_media
    b1=ax.bar(ARMS,base,color='#bdbdbd',label='prompt comum (F0 renderizado)');b2=ax.bar(ARMS,s.marginal_media,bottom=base,color='#fdae6b',label='diagnóstico (marginal no prompt)');b3=ax.bar(ARMS,s.T_out_media,bottom=base+s.marginal_media,color='#3182bd',label='saída (com EOS)')
    ax.set_ylabel('tokens por tentativa (média)');ax.legend(frameon=False,fontsize=8.5);save(fig,'G05_tokens_decomposicao',len(b1)+len(b2)+len(b3),15)
    # G06 boxplot T by arm with points
    fig,ax=plt.subplots(figsize=(8,4.2));data=[d[d.strategy==a]['T'].to_numpy() for a in STRATS];bp=ax.boxplot(data,tick_labels=STRATS,widths=.5,showfliers=False);npts=0
    for i,a in enumerate(STRATS):
        g=d[d.strategy==a];jit=np.random.default_rng(i).uniform(-.12,.12,len(g))
        for pil,mk in ((True,'D'),(False,'o')):
            h=g.pilot==pil;o=ax.scatter(i+1+jit[h.to_numpy()],g['T'][h],s=14,marker=mk,color=COLORS[a],alpha=.7,label=('piloto R0' if pil else 'R1–R2') if i==0 else None);npts+=len(o.get_offsets())
    ax.set_ylabel('tokens totais T por tentativa');ax.set_xlabel('estratégia (36 tentativas por braço)');ax.legend(frameon=False,fontsize=8.5);save(fig,'G06_tokens_boxplot',npts,4*36)
    # G07 tokens per case
    fig,ax=plt.subplots(figsize=(10,4.2));cases=list(dict.fromkeys(d.sort_values(['family','case']).case));cm=d.groupby(['case','strategy'])['T'].mean().unstack();n7=0
    for j,a in enumerate(STRATS):o=ax.scatter(np.arange(len(cases))+(j-1.5)*.17,cm.loc[cases,a],color=COLORS[a],label=a,s=22);n7+=len(o.get_offsets())
    ax.set_xticks(range(len(cases)),cases,rotation=40,ha='right',fontsize=8.5);ax.set_ylabel('tokens totais T (média de 3 sementes)');ax.legend(frameon=False,ncol=4,fontsize=8.5);save(fig,'G07_tokens_por_caso',n7,48)
    # G08 paired contrasts with CI
    fig,ax=plt.subplots(1,2,figsize=(10,3.8));n8=0
    for k,(m,lab,mult) in enumerate((('S','Δ sucesso S (p.p.)',100),('T','Δ tokens totais T',1))):
        c=con[(con.metrica==m)&con.contraste.isin([f'{a}-{b}' for a,b in CONTRASTS])].reset_index(drop=True);y=np.arange(len(c))[::-1]
        e=ax[k].errorbar(c.delta*mult,y,xerr=[(c.delta-c.ic95_inf)*mult,(c.ic95_sup-c.delta)*mult],fmt='o',color='#08519c',capsize=3);n8+=len(c)
        ax[k].axvline(0,color='#666',lw=.8,ls='--');ax[k].set_yticks(y,c.contraste);ax[k].set_xlabel(lab)
    ax[0].set_ylabel('contraste pareado (J = 12 casos)');save(fig,'G08_contrastes',n8,10)
    # G09 regressions
    fig,ax=plt.subplots(figsize=(8.5,4));xx=np.arange(len(STRATS));ss=s.loc[STRATS]
    r1=ax.bar(xx-.2,ss.reg_pub_qualquer/ss.reg_pub_denominador,.4,color='#fdae6b',label='públicos: R_any');r2=ax.bar(xx+.2,ss.reg_oc_qualquer/ss.reg_oc_denominador,.4,color='#e6550d',label='ocultos: R_any')
    ax.bar_label(r1,labels=[f'{int(a)}/{int(b)}' for a,b in zip(ss.reg_pub_qualquer,ss.reg_pub_denominador)],fontsize=8.5);ax.bar_label(r2,labels=[f'{int(a)}/{int(b)}' for a,b in zip(ss.reg_oc_qualquer,ss.reg_oc_denominador)],fontsize=8.5)
    ax.set_xticks(xx,STRATS);ax.set_ylabel('proporção com ≥ 1 regressão\n(denominador: tentativas determinadas)');ax.set_ylim(0,1.05);ax.legend(frameon=False,fontsize=8.5);save(fig,'G09_regressoes',len(r1)+len(r2),8)
    # G10 Pareto
    fig,ax=plt.subplots(figsize=(6.8,4.4));n10=0
    for r in par.itertuples():
        nd=bool(r.nao_dominado==True)
        o=ax.scatter(r.T_media,r.falha,s=70,color=COLORS[r.strategy],edgecolor='black' if nd else 'none',linewidth=1.4,zorder=3,marker='s' if r.strategy=='B0' else 'o');n10+=1
        ax.annotate(r.strategy+(' *' if nd else (' (referência)' if r.strategy=='B0' else '')),(r.T_media,r.falha),xytext=(6,4),textcoords='offset points',fontsize=9)
    ax.set_xlabel('tokens totais T (média por tentativa)');ax.set_ylabel('1 − S (proporção sem sucesso funcional)');ax.set_ylim(-.05,1.08);save(fig,'G10_pareto',n10,len(par))
    # G11 heatmap case x strategy
    hm=d.groupby(['case','strategy']).S.sum().unstack().loc[cases,STRATS];fig,ax=plt.subplots(figsize=(6,6.2));im=ax.imshow(hm.values,cmap='Blues',vmin=0,vmax=3);n11=0
    for i in range(hm.shape[0]):
        for j in range(hm.shape[1]):v=int(hm.values[i,j]);ax.text(j,i,f'{v}/3',ha='center',va='center',color='white' if v>=2 else '#222',fontsize=9);n11+=1
    ax.set_xticks(range(4),STRATS);ax.set_yticks(range(len(cases)),cases);fig.colorbar(im,ax=ax,label='sucessos em 3 sementes');save(fig,'G11_heatmap_caso_estrategia',n11,48)
    return pd.DataFrame(chk)

# ------------------------------------------------------------------ mandatory statistical analyzer
def analyzer(d,A):
    sd=A/'stats';sd.mkdir(parents=True,exist_ok=True);out=[]
    for m in ('S','T'):
        t=d[d.strategy.isin(STRATS)].groupby(['case','strategy'])[m].mean().reset_index().rename(columns={'case':'caso','strategy':'estrategia',m:'valor'});fp=sd/f'in_{m}.csv';write_csv(t,fp);nome=f'passo02c_{m}'
        r=subprocess.run([sys.executable,'-I',str(ANALYZER),'grupos','--dados',str(fp),'--valor','valor','--grupo','estrategia','--bloco','caso','--uso','explicacao','--nome',nome,'--saida',str(sd),'--quiet'],capture_output=True,text=True,encoding='utf-8',errors='replace')
        j=jload(sd/f'{nome}.json') if (sd/f'{nome}.json').exists() else {};rs=j.get('resumo') or {}
        out.append(dict(metrica=m,codigo_saida=r.returncode,veredito=j.get('veredito','ND'),teste=rs.get('teste','—'),p=rs.get('p',np.nan),efeito=rs.get('efeito','—'),
                        achados='; '.join(f"{a['severidade']} {a['codigo']}: {a['achado']}" for a in j.get('achados',[])) or '—',stderr=r.stderr[-300:]))
    return pd.DataFrame(out)

# ------------------------------------------------------------------ main pipeline
def analyse(folder,retro,out_dir=None,pilot_only=False,log=print):
    import step02c as SC
    folder=Path(folder);A=folder/'analysis';F=folder/'figures';A.mkdir(exist_ok=True)
    evm=jload(SC.EVAL_FILE);d,b0,plan=load(folder,evm)
    sel=d[d.pilot] if pilot_only else d
    R=dict(d=d,b0=b0,plan=plan,sel=sel)
    R['summ']=arm_summary(pd.concat([sel,b0[b0.pilot] if pilot_only else b0]),['strategy']).set_index('strategy').reindex(ARMS).reset_index()
    R['summ_fam']=arm_summary(sel,['strategy','family']);R['var']=variance(sel)
    R['con']=contrasts(sel);R['fam']=family_sensitivity(sel);R['base']=baseline_table(sel,b0[b0.pilot] if pilot_only else b0);R['par']=pareto(R['summ'],R['var'])
    R['case_arm']=sel.groupby(['case','family','strategy']).agg(S=('S','sum'),n=('S','size'),T_media=('T','mean'),T_out_media=('T_out','mean')).reset_index()
    R['pil_vs']=arm_summary(d.assign(bloco=np.where(d.pilot,'piloto R0','campanha R1–R2')),['bloco','strategy'])[['bloco','strategy','n','S','taxa_S','T_media','ND_truncamento','ND_nao_suportado']] if not pilot_only else None
    R['errors']=sel[sel.outcome!='sucesso'][['run_id','case','strategy','rep','outcome','diagnostic','technical_errors','truncated','public_passed','confirmation_passed','response']]
    R['figc']=figures(sel,b0,R['summ'],R['con'],R['par'],F,pilot_only)
    pre='piloto_' if pilot_only else ''
    for n,df in (('tentativas',sel.drop(columns=['response'])),('sumario_braco',R['summ']),('sumario_braco_familia',R['summ_fam']),('variancia',R['var']),('contrastes_pareados',R['con']),('contrastes_por_familia',R['fam']),
                 ('contraste_baseline_B0',R['base']),('pareto',R['par']),('caso_braco',R['case_arm']),('erros',R['errors']),('figure_checks',R['figc'])):write_csv(df,A/f'{pre}{n}.csv')
    if R['pil_vs'] is not None:write_csv(R['pil_vs'],A/'piloto_vs_campanha.csv')
    reg=sel[['run_id','case','family','strategy','rep','outcome','determined','reg_public_count','reg_public_any','reg_public_base','reg_conf_count','reg_conf_any','reg_conf_base']];write_csv(reg,A/f'{pre}regressao.csv')
    if not pilot_only:
        R['ph'],R['ph_arm'],R['ph_con']=posthoc_extraction(sel,evm)
        for n,df in (('post_hoc_D60_tentativas',R['ph']),('post_hoc_D60_por_braco',R['ph_arm']),('post_hoc_D60_contrastes',R['ph_con'])):write_csv(df,A/f'{n}.csv')
        R['an']=analyzer(sel,A);write_csv(R['an'],A/'analisador_estatistico.csv')
        write_csv(d.drop(columns=['response']).merge(d[['run_id','response']],on='run_id'),folder/'records.csv')
    R['retro']=retro_tables(Path(retro));return R

def retro_tables(rd):
    A=rd/'analysis';r=lambda n:pd.read_csv(A/f'{n}.csv',keep_default_na=False,na_values=[''])
    return dict(total=r('retro_total_780'),resumo=r('retro_resumo_780'),dist=r('retro_distincoes_780'),adendo=r('retro_adendo_devnew_ext'),cap=r('retro_cap_pareado'),rev=r('retro_vs_revisao'),
                colab=r('retro_colab_referencia'),cost=r('retro_custo_normalizacao'),checks=r('retro_checks'),f08=r('retro_f08_procedimento') if (A/'retro_f08_procedimento.csv').exists() else None,
                trans=r('retro_transicoes_780'),status=jload(rd/'RETRO_STATUS.json'),dir=rd)

if __name__=='__main__':
    import step02c_write as W   # report writer (text) kept separate from the computations
    sys.exit(W.main())
