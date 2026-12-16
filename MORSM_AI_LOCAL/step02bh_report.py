"""Passo 02-B.H — tabelas, figuras, analisador estatístico obrigatório, relatório final, REPORT_FOR_REVIEW, ZIP e exportação (sem LLM).
Uso: python step02bh_report.py --workdir <dir fora do OneDrive> [--export runs/02BH_cpu/02bh_v1]"""
import argparse, json, math, subprocess, sys, time, zipfile
from pathlib import Path
import numpy as np, pandas as pd
import step02bh as H, step02bm as M
from step01 import md, C1, C2, C3

GREY='#8c8c8c';ANALYZER=Path.home()/'.claude'/'skills'/'academic-q1'/'scripts'/'analise_estatistica.py'
RUN_ID='02bh_v1'
def f(x,k=3):
    if x is None or (isinstance(x,float) and math.isnan(x)):return 'ND'
    return f'{x:.{k}f}'.replace('.',',')

def tables(R,A):
    x=R['x'];rows=[]
    for lab,sub in (('todos (555)',x),('sem F08 (sensibilidade)',x[x.familia!='F08']),('só F08',x[x.familia=='F08']),('346 selecionados por divergência',x[x.divergencia_selecionada]),('fora dos 346',x[~x.divergencia_selecionada])):
        rows+=H.compare(sub,lab)
    R['comp']=pd.DataFrame(rows);M.write_csv(R['comp'],A/'comparacao_avaliadores.csv')
    R['fam']=H.by_group(x,'familia');M.write_csv(R['fam'],A/'metricas_por_familia.csv')
    R['est']=H.by_group(x,'estrato');M.write_csv(R['est'],A/'metricas_por_estrato.csv')
    R['mcn']=pd.DataFrame([dict(recorte=lab,**r) for lab,sub in (('todos',x),('sem F08',x[x.familia!='F08'])) for r in H.mcnemar(sub)]);M.write_csv(R['mcn'],A/'mcnemar.csv')
    R['boot']=pd.concat([H.bootstrap(x).assign(recorte='todos'),H.bootstrap(x[x.familia!='F08']).assign(recorte='sem F08')],ignore_index=True);M.write_csv(R['boot'],A/'bootstrap_instancias.csv')
    R['cm']={}
    for col in ('avaliador_primario','oraculo'):
        for lab,labels,mp in (('6',H.CLASSES,None),('3',H.LAB3,H.SEM3)):
            cm=H.confusion(x,col,labels,mp);R['cm'][(col,lab)]=cm;cm.to_csv(A/f'matriz_confusao_{col}_{lab}classes.csv',encoding='utf-8')
    div=x[(x.classe_revisao!=x.avaliador_primario)|(x.classe_revisao!=x.oraculo)]
    R['div']=div[['review_id','run_id','familia','estrato','rec_block','rec_instance','style','contract','temperature','seed','cap','terminou_com_EOS','formato_conforme','semantica','equivalente_nao_conforme',
                  'classe_revisao','avaliador_primario','oraculo','observacao','gabarito','saida_original']].rename(columns={'rec_block':'bloco','rec_instance':'instancia'})
    M.write_csv(R['div'],A/'divergencias_revisao_cega.csv')
    R['f08']=H.f08_audit(x,R['tasks']);M.write_csv(R['f08'],A/'auditoria_f08.csv')
    R['norm']=H.normalization_audit(x,R['tasks']);M.write_csv(R['norm'],A/'auditoria_normalizacao.csv')
    M.write_csv(R['expected'],A/'conferencia_totais.csv');M.write_csv(R['checks'],A/'integrity_checks.csv')
    keep=['review_id','run_id','familia','estrato','rec_block','rec_instance','rec_task_id','style','contract','temperature','seed','cap','terminou_com_EOS','formato_conforme','semantica','equivalente_nao_conforme','observacao','classe_revisao','avaliador_primario','oraculo']
    M.write_csv(x[keep],A/'revisao_juncao_chave.csv')

def stats_addendum(R,A):
    """Mandatory analyzer: per-instance agreement (3 classes) of primary vs oracle with the review, paired by instance; use = explicacao."""
    sd=A/'stats';sd.mkdir(exist_ok=True);x=R['x'];r3=x.classe_revisao.map(H.SEM3);rows=[];out=[]
    for ev,col in (('primario','avaliador_primario'),('oraculo','oraculo')):
        g=pd.DataFrame(dict(bloco=x.rec_instance,acerto=(x[col].map(H.SEM3)==r3).astype(float))).groupby('bloco').acerto.mean().reset_index();g['modelo']=ev;rows.append(g)
    t=pd.concat(rows);fp=sd/'in_concordancia_instancia.csv';t.to_csv(fp,index=False);nome='passo02bh_primario_vs_oraculo'
    r=subprocess.run([sys.executable,'-I',str(ANALYZER),'grupos','--dados',str(fp),'--valor','acerto','--grupo','modelo','--bloco','bloco','--uso','explicacao','--nome',nome,'--saida',str(sd),'--quiet'],capture_output=True,text=True,encoding='utf-8',errors='replace')
    j=json.loads((sd/f'{nome}.json').read_text(encoding='utf-8'));rs=j.get('resumo') or {}
    R['an']=dict(codigo_saida=r.returncode,veredito=j['veredito'],teste=rs.get('teste','—'),p=rs.get('p',math.nan),efeito=rs.get('efeito','—'),n_instancias=t.bloco.nunique(),
                 achados='; '.join(f"{a['severidade']} {a['codigo']}: {a['achado']}" for a in j['achados']) or '—')
    M.write_csv(pd.DataFrame([R['an']]),A/'analisador_estatistico.csv')

def figures(R,F):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'svg.hashsalt':'morsm02bh','axes.axisbelow':True})
    comma=FuncFormatter(lambda v,_:f'{v:g}'.replace('.',','));F.mkdir(parents=True,exist_ok=True);chk=[]
    def save(fig,n):fig.tight_layout();fig.savefig(F/(n+'.png'),dpi=160);fig.savefig(F/(n+'.svg'),metadata={'Date':None});plt.close(fig)
    def ck(name,got,want):
        if want==0 or got!=want:raise AssertionError(f'{name}: {got} != {want}')
        chk.append(dict(figura=name,marcas=got,esperadas=want))
    x=R['x'];short={'sucesso_estrito':'estrito','sucesso_apenas_normalizado':'normalizado','semantica_correta_sem_sucesso':'correta s/ sucesso','semantica_incorreta':'incorreta','ND_truncamento':'ND trunc.','ND_formato_nao_conforme':'ND formato'}
    # H1 confusion matrices (6 classes), counts annotated
    fig,axs=plt.subplots(1,2,figsize=(12,5))
    for ax,col in zip(axs,('avaliador_primario','oraculo')):
        cm=R['cm'][(col,'6')].to_numpy();ax.imshow(cm,cmap='Blues');ax.grid(False);n=0
        for i in range(cm.shape[0]):
            for j in range(cm.shape[1]):ax.text(j,i,str(cm[i,j]),ha='center',va='center',fontsize=8,color='white' if cm[i,j]>cm.max()*.6 else '#222222');n+=1
        ck(f'H1 {col}',len(ax.texts),36)
        lab=[short[c] for c in H.CLASSES];ax.set_xticks(range(6));ax.set_xticklabels(lab,rotation=35,ha='right');ax.set_yticks(range(6));ax.set_yticklabels(lab)
        ax.set_xlabel(H.EVALS['primario' if col=='avaliador_primario' else 'oraculo']);ax.set_ylabel('revisão cega')
    save(fig,'H1_matrizes_confusao')
    # H2 agreement by family (3 classes)
    fm=R['fam'];fams=sorted(fm.familia.unique());fig,ax=plt.subplots(figsize=(10,4));w=.38;nb=0
    for k,(ev,c) in enumerate((('avaliador primário',C1),('oráculo',C2))):
        v=[fm[(fm.familia==g)&(fm.avaliador==ev)].concordancia_3.iloc[0] for g in fams];ax.bar(np.arange(len(fams))+(k-.5)*w,v,width=w,color=c,label=ev,edgecolor='white',linewidth=1.5);nb+=len(fams)
    ck('H2',len(ax.patches),nb);nn=[int(fm[fm.familia==g].n.iloc[0]) for g in fams]
    ax.set_xticks(range(len(fams)));ax.set_xticklabels([f'{g}\n(n = {k})' for g,k in zip(fams,nn)]);ax.set_ylabel('concordância com a revisão (3 classes)');ax.set_ylim(0,1.05);ax.yaxis.set_major_formatter(comma);ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2)
    save(fig,'H2_concordancia_familia')
    # H3 FP / FN (semantic correct, ND = not correct) by family
    fig,axs=plt.subplots(1,2,figsize=(12,4),sharey=True);nb=0
    for ax,(m,ttl) in zip(axs,(('FP_correta','falsos positivos (avaliador diz correta; revisão não)'),('FN_correta','falsos negativos (revisão diz correta; avaliador não)'))):
        for k,(ev,c) in enumerate((('avaliador primário',C1),('oráculo',C2))):
            v=[int(fm[(fm.familia==g)&(fm.avaliador==ev)][m].iloc[0]) for g in fams];ax.bar(np.arange(len(fams))+(k-.5)*w,v,width=w,color=c,label=ev,edgecolor='white',linewidth=1.5);nb+=len(fams)
        ax.set_xticks(range(len(fams)));ax.set_xticklabels(fams,rotation=0);ax.set_title(ttl,fontsize=9);ax.set_ylabel('itens')
    ck('H3',sum(len(a.patches) for a in axs),nb);axs[0].legend(frameon=False);save(fig,'H3_falsos_positivos_negativos')
    # H4 F08 error categories
    a=R['f08'].categoria.value_counts();fig,ax=plt.subplots(figsize=(9,4.6));ax.barh(range(len(a)),a.to_numpy(),color=C1,edgecolor='white',linewidth=1.5)
    for i,v in enumerate(a.to_numpy()):ax.text(v+2,i,str(v),va='center',fontsize=8)
    ck('H4',len(ax.patches),len(a));ax.set_yticks(range(len(a)));ax.set_yticklabels(a.index);ax.invert_yaxis();ax.set_xlabel('respostas F08 (n = 382)');save(fig,'H4_f08_categorias')
    # H5 normalization recovery potential (58)
    b=R['norm'].regra.value_counts();fig,ax=plt.subplots(figsize=(9,3.8))
    cols=[C3 if r.startswith('recuper') else GREY for r in b.index];ax.barh(range(len(b)),b.to_numpy(),color=cols,edgecolor='white',linewidth=1.5)
    for i,v in enumerate(b.to_numpy()):ax.text(v+.3,i,str(v),va='center',fontsize=8)
    ck('H5',len(ax.patches),len(b));ax.set_yticks(range(len(b)));ax.set_yticklabels(b.index);ax.invert_yaxis();ax.set_xlabel('equivalentes não conformes (n = 58)');save(fig,'H5_normalizacao')
    return pd.DataFrame(chk)

# ------------------------------------------------------------------ reports
def cmd(cm):
    t=cm.copy();t.index=[str(i) for i in t.index];return md(t.reset_index().rename(columns={'index':'revisão \\ avaliador'}))
def report(R,w):
    x=R['x'];c=R['comp'];L=[];A=L.append;an=R['an'];imp=R['imp'];prov=R['prov']
    g=lambda rec,ev,an_:c[(c.recorte==rec)&(c.avaliador==ev)&(c.analise==an_)].iloc[0]
    A(f'# MORSM-AI — Passo 02-B.H: auditoria dos avaliadores por revisão cega — relatório final\n')
    A(f'**Protocolo** `{H.PROTOCOL_VERSION}` · **análise** `{H.ANALYSIS_VERSION}` · **run-id** `{RUN_ID}` · CPU, sem inferência de LLM · **estado computacional** `{R["status"]}` · **revisão científica:** pendente. Autorização: `decisions/02BH.md`. Protocolo congelado antes de abrir a chave: `PROTOCOL_02BH.md` (SHA-256 `{M.sha(H.ROOT/"PROTOCOL_02BH.md")}`).\n')
    A('## 0. Resumo\n')
    s3p,s3o=g('todos (555)','avaliador primário','3 classes (correta/incorreta/ND)'),g('todos (555)','oráculo','3 classes (correta/incorreta/ND)')
    A(f'- **Procedência da revisão:** {prov}\n'
      f'- **Integridade:** o arquivo revisado tem os 555 identificadores e as cinco colunas fixas idênticas ao pacote cego; a junção com a chave é um a um; os totais conferem com os esperados em {int(R["expected"].confere.sum())}/{len(R["expected"])} itens.\n'
      f'- **Concordância com a revisão (3 classes, 555 itens):** avaliador primário {f(s3p.concordancia)} (kappa {f(s3p.kappa)}); oráculo {f(s3o.concordancia)} (kappa {f(s3o.kappa)}). A amostra é enriquecida (346 itens escolhidos por divergência em F08): estas taxas **não** estimam a acurácia dos avaliadores na campanha.\n'
      f'- **Impacto:** {R["impact_txt"]}\n')
    A('## 1. Integridade e procedência\n')
    A(md(R['checks'][['verificacao','observado','esperado','ok']])+'\n')
    A('Totais esperados (informados pelo responsável) × observados:\n');A(md(R['expected'])+'\n')
    A(f'**Procedência.** {prov} O arquivo revisado chegou ao projeto ao lado do pacote cego, sem metadados de revisor. Por isso a revisão é tratada aqui como **revisão de referência de procedência não confirmada**, e não como revisão humana independente; C05 fica no máximo PARCIALMENTE CUMPRIDO até a confirmação. Cegamento: o pacote não trazia tratamento nem classes automáticas, e a chave ficava em pasta separada; o cegamento era procedimental e não pode ser verificado a posteriori. '
      f'Indicador observável, sem conclusão sobre a autoria: o campo `observacao` tem {R["obs_stats"][0]} comentários preenchidos com só {R["obs_stats"][1]} textos distintos, padrão compatível com preenchimento padronizado ou assistido; junto com a concordância total com o oráculo nos itens de divergência (§3), isso reforça a necessidade de confirmar a procedência.\n')
    A('## 2. Classes da revisão\n')
    A('A classe da revisão segue `PROTOCOL_02BH.md` §2 (a normalização permitida é só a retirada de um bloco integral cercado; expressões equivalentes não são promovidas):\n')
    A(md(x.classe_revisao.value_counts().rename_axis('classe').reset_index(name='itens'))+'\n')
    A('## 3. Comparação dos avaliadores com a revisão\n')
    A('Matrizes de confusão em 6 classes (linhas: revisão; colunas: avaliador):\n');A('Avaliador primário:\n');A(cmd(R['cm'][('avaliador_primario','6')])+'\n');A('Oráculo:\n');A(cmd(R['cm'][('oraculo','6')])+'\n')
    A('A Figura H1 mostra as mesmas matrizes de confusão em 6 classes, com a contagem de itens em cada célula: à esquerda o avaliador primário, à direita o oráculo; as linhas são a classe da revisão e a diagonal é a concordância.\n')
    A('<p align="center">Figura H1 - Matrizes de confusão dos avaliadores contra a revisão</p>\n\n![Matrizes de confusão dos avaliadores contra a revisão](figures/H1_matrizes_confusao.png)\n\nFonte: elaboração própria a partir da revisão cega e da chave do Passo 02-B (sem nova inferência).\n')
    cc=c[c.recorte.isin(['todos (555)','sem F08 (sensibilidade)','346 selecionados por divergência'])].copy()
    A('Métricas (referência = revisão). Nas análises binárias, ND conta como "não correta" (n = todos os itens do recorte), exceto na linha "só casos completos", que exclui os itens com ND na revisão ou no avaliador e informa o n:\n')
    A(md(cc[['recorte','avaliador','analise','n','concordancia','kappa','TP','FP','FN','TN','acuracia','precisao','recall','especificidade','F1']].round(4))+'\n')
    A('Recortes adicionais (só F08; fora dos 346) em `analysis/comparacao_avaliadores.csv`.\n')
    dp=x[x.avaliador_primario.map(H.SEM3)!=x.classe_revisao.map(H.SEM3)];do=x[x.oraculo.map(H.SEM3)!=x.classe_revisao.map(H.SEM3)];s346=x[x.divergencia_selecionada]
    nsucc=int(sum(((fn(x[c])!=fn(x.classe_revisao)).sum()) for c in ('avaliador_primario','oraculo') for k,fn in H.BINARY.items() if k.startswith('sucesso')))
    A(f'**Leitura.** O avaliador primário discorda da revisão em {len(dp)} itens (3 classes), dos quais {int((dp.avaliador_primario=="ND_formato_nao_conforme").sum())} são respostas que ele deixou como ND por formato e a revisão julgou correta ou incorreta; o oráculo discorda em {len(do)} ({int((do.oraculo=="ND_formato_nao_conforme").sum())} do mesmo tipo). '
      +(f'Nenhum dos dois deu sucesso (estrito ou normalizado) a algo que a revisão não considera sucesso, nem negou sucesso a algo que ela considera ({nsucc} divergências nesses desfechos): a discordância está na semântica de saídas não conformes, que o protocolo congelado do avaliador primário deixa indeterminada por desenho (regra mais estreita para F08, declarada antes da geração: nota das formas aceitas em `manifest/contract_audit.csv` da campanha 02-B e divergência declarada nos fixtures, `step02b.fixtures`). ' if nsucc==0 else
        f'Há {nsucc} divergências de sucesso (estrito ou normalizado) entre os avaliadores e a revisão; ver §7. ')+
      f'Nos {len(s346)} itens escolhidos por divergência entre os avaliadores, a revisão concorda com o oráculo em {int((s346.oraculo.map(H.SEM3)==s346.classe_revisao.map(H.SEM3)).sum())}. Isso é compatível com o oráculo estar certo nesses casos, mas também com uma revisão que siga a mesma lógica aritmética; sem a procedência, a independência entre revisão e oráculo não pode ser afirmada.\n')
    A('**Natureza das inferências.** Os IC, o McNemar e o teste do analisador abaixo são **descritivos da amostra revisada**: ela foi montada para conter divergências (346 de 555), então nenhum deles estima a acurácia dos avaliadores na campanha, e o McNemar no recorte completo é em parte circular (as discordâncias foram selecionadas). A concordância do "sucesso normalizado" também é em parte circular: a classe da revisão usa o oráculo para decidir se a retirada da cerca torna a saída conforme (`PROTOCOL_02BH.md` §2); a revisão valida diretamente só a semântica e o "formato conforme = sim".\n')
    A('**Bootstrap de instâncias** (IC 95 % percentil; B = 2000; as trajetórias pareadas do teto ficam na instância; descritivo):\n');A(md(R['boot'].round(4))+'\n')
    mc=R['mcn'].copy();mc['p_exato']=[('ND' if v!=v else (f'{v:.2e}' if v<1e-3 else f'{v:.4f}')) for v in mc.p_exato]
    A('**McNemar exato** (acerto de cada avaliador em relação à revisão; b = só o primário acerta, c = só o oráculo acerta; descritivo):\n');A(md(mc)+'\n')
    A(f'**Analisador estatístico obrigatório** (`analise_estatistica.py`, modo `grupos`, uso `explicacao`; acurácia em 3 classes por instância, pareada entre os avaliadores, {an["n_instancias"]} instâncias): veredito {an["veredito"]}; teste {an["teste"]}; p = {an["p"]}; efeito {an["efeito"]}; achados: {an["achados"]}; código de saída {an["codigo_saida"]}. Nenhuma decisão do projeto depende desse teste. O δ de Cliff pequeno com p baixo reflete muitos empates (instâncias com acerto 1 nos dois avaliadores) e poucas instâncias F08 com diferença grande; o teste é descritivo, pelas razões acima.\n')
    A('## 4. Por família e por estrato\n')
    A(md(R['fam'].round(4))+'\n')
    A('A Figura H2 compara, por família, a concordância em 3 classes do avaliador primário e do oráculo com a revisão; o n de cada família aparece no eixo. As famílias têm números muito diferentes de itens, porque o pacote foi enriquecido em divergências de F08.\n')
    A('<p align="center">Figura H2 - Concordância com a revisão por família</p>\n\n![Concordância com a revisão por família](figures/H2_concordancia_familia.png)\n\nFonte: elaboração própria a partir da revisão cega e da chave do Passo 02-B (sem nova inferência).\n')
    A('A Figura H3 mostra, por família, os falsos positivos (o avaliador diz "correta" e a revisão não) e os falsos negativos (a revisão diz "correta" e o avaliador não), na análise binária com ND contado como não correta.\n')
    A('<p align="center">Figura H3 - Falsos positivos e falsos negativos por família</p>\n\n![Falsos positivos e falsos negativos por família](figures/H3_falsos_positivos_negativos.png)\n\nFonte: elaboração própria a partir da revisão cega e da chave do Passo 02-B (sem nova inferência).\n')
    A('Kappa baixo com concordância alta (por exemplo, X04: 14/15 e kappa 0,48) é efeito de prevalência: quase todos os itens da família estão numa classe só.\n')
    A('Por estrato de seleção:\n');A(md(R['est'].round(4))+'\n')
    A('## 5. Auditoria semântica e normalização\n')
    nm=R['norm'];A(f'Das {len(nm)} respostas equivalentes não conformes, {int(nm.regra.str.startswith("recuper").sum())} são recuperáveis pela regra congelada de normalização (retirada de cerca integral); as demais exigiriam regra nova e **não** são promovidas a sucesso normalizado:\n')
    A(md(nm.groupby(['regra','familia']).size().reset_index(name='itens'))+'\n')
    A('A Figura H5 resume quantas das 58 respostas equivalentes não conformes cada regra recuperaria; em verde, a regra congelada.\n')
    A('<p align="center">Figura H5 - Potencial de recuperação por normalização</p>\n\n![Potencial de recuperação por normalização](figures/H5_normalizacao.png)\n\nFonte: elaboração própria a partir da revisão cega do Passo 02-B (sem nova inferência).\n')
    A('## 6. Investigação da F08\n')
    fa=R['f08'];A(f'As {len(fa)} respostas F08 foram analisadas pela árvore sintática (`ast.parse`), sem avaliar código; valores numéricos só pelo avaliador aritmético restrito do oráculo. Categoria principal (prioridade em `PROTOCOL_02BH.md` §5):\n')
    A(md(fa.categoria.value_counts().rename_axis('categoria').reset_index(name='respostas'))+'\n')
    A('Categoria × semântica da revisão:\n');A(md(pd.crosstab(fa.categoria,fa.semantica_revisao).reset_index())+'\n')
    ind=pd.DataFrame([dict(indicador=k,respostas=int(fa[c].astype(bool).sum())) for k,c in (('denominador fora da raiz','denominador_fora'),('erro de precedência','precedencia'),('erro de média','erro_media'),
                      ('desvios incorretos','desvios_incorretos'),('divisor da variância errado ou ausente','divisor_errado'),('forma canônica sqrt(N) com N errado',None),('cerca','cerca'),('LaTeX','latex'),('truncado','truncado')) if c] +
                     [dict(indicador='forma canônica sqrt(N) com N errado',respostas=int(fa.N_tipo.isin(['populacional (SS/n)','sem divisor (SS)','outro valor']).sum()))])
    A('**Prevalência dos indicadores** (acumulam por resposta; a categoria principal acima escolhe um só por prioridade, por isso subestima erros concomitantes, por exemplo média e divisor errados na mesma expressão):\n');A(md(ind)+'\n')
    nd_proc=int(fa.categoria.str.startswith(('representação em LaTeX','expressão fora')).sum()+fa.forma_alternativa.str.startswith('soma').sum()+fa.truncado.sum())
    vv=fa[fa.valor_vs_procedimento!=''];A(f'**Valor × procedimento.** {len(vv)} respostas com divergência detectada entre valor final e procedimento: '+'; '.join(f'{k}: {v}' for k,v in vv.valor_vs_procedimento.value_counts().items())+f'. É um limite inferior: em {nd_proc} respostas o procedimento não é auditável (ND: LaTeX, fora do subconjunto analisável ou truncadas) ou só em parte (soma já calculada: só o divisor é visível). Fora da F08 as respostas não trazem procedimento (rótulo, número ou lista), e a verificação não se aplica. A revisão julga só o valor final. Lista em `analysis/auditoria_f08.csv`.\n')
    ag=pd.crosstab(fa.auditoria_valor_correto,fa.revisao_correta);A('Valor correto pela auditoria sintática × semântica correta pela revisão:\n');A(md(ag.reset_index())+'\n')
    n_i,ag_i,na_i=R['indep'];A(f'**Dependência.** A auditoria F08 extrai os parâmetros com `oracle_02b.extract` e avalia o valor com o mesmo avaliador aritmético restrito do oráculo (`oracle_02b._arith`); o alvo √V é recalculado à parte. Por isso a concordância entre auditoria, oráculo e revisão não é evidência independente sobre o oráculo. Como verificação parcial, um segundo avaliador escrito à parte (aritmética racional exata com `fractions`, `step02bh.value_exact`) reproduz o valor em {ag_i} de {n_i} expressões analisáveis ({na_i} fora do seu subconjunto).\n')
    A('A Figura H4 mostra a distribuição das 382 respostas F08 pela categoria principal de erro.\n')
    A('<p align="center">Figura H4 - Categorias de erro nas respostas F08</p>\n\n![Categorias de erro nas respostas F08](figures/H4_f08_categorias.png)\n\nFonte: elaboração própria a partir das respostas F08 do Passo 02-B (sem nova inferência).\n')
    A(f'**Classificações automáticas originais.** {R["f08_txt"]}\n')
    A('## 7. Impacto científico (sensibilidade)\n')
    A(f'As classes da revisão substituem as do avaliador primário só nos {imp["n_substituidos"]} registros revisados dos blocos primários (nenhuma extrapolação). Mudanças de rótulo por família:\n')
    A(md(imp['flips'])+'\n');A('Bloco de teto (fora do primário; só conferência):\n');A(md(imp['flips_cap'])+'\n');A('Taxas de sucesso:\n');A(md(imp['rates'].round(4))+'\n')
    A('Contrastes fatoriais (sucesso estrito e normalizado, p.p.):\n');A(md(imp['factorial'].round(3))+'\n')
    A('Veredito preditivo do 02-B (A, B e C):\n');A(md(imp['pred'].round(4))+'\n')
    A(f'**Conclusão sobre o impacto.** {R["impact_txt"]}\n')
    A('## 8. Estado do C05 e limitações\n')
    A(f'**C05: {R["c05"]}.** {R["c05_txt"]} C13 não foi alterado.\n')
    A('**Desvio D55 (depois de ver os resultados da tentativa 1).** O detector de procedimento da F08 marcava como erro estrutural formas válidas: sem divisor quando n − 1 = 1, a fórmula (x₁ − x₂)²/2 para n = 2 e somas de quadrados já calculadas (não auditáveis). '
      'Na tentativa 2, a regra de "soma já calculada" ficou larga demais e capturou quadrados de valores sem subtrair a média, que são desvios incorretos; foi restringida a numerador formado por uma única constante. '
      'Depois da revisão adversarial (emenda 2): o divisor visível de somas já calculadas com valor errado passou a ser auditado; "representação" foi separada de "fora do subconjunto analisável"; a divisão fora da raiz passou a ser reconhecida também com termo extra (ex.: `sqrt(...)/2 - 1`); os rótulos de regra nova da normalização foram refinados (tag de cerca não permitida, crase inline, texto antes da resposta); e foi acrescentado um segundo avaliador numérico independente. '
      'Todas as correções foram feitas antes da exportação, com testes novos (`FROZEN_02BH_amend1.json`, `FROZEN_02BH_amend2.json`). Mudaram os indicadores do detector (desvios, divisor, forma alternativa, erro estrutural), as categorias da F08, a coluna valor × procedimento e os rótulos de regra da normalização; o §5 do `PROTOCOL_02BH.md` fica superado nesses pontos pelas emendas. Classes, métricas, comparações com os avaliadores e impacto não dependem do detector. As saídas das tentativas 1 e 2 estão em `attempts/`.\n')
    A('- A amostra é enriquecida por divergências e por escolha de famílias; nenhuma taxa estima a campanha.\n- A procedência da revisão não foi confirmada; se a revisão teve assistência de IA, ela não é independente do mesmo tipo de erro dos avaliadores automáticos.\n'
      '- A auditoria sintática da F08 reconhece só as formas previstas; o que ela não reconhece fica em "outros" ou "representação".\n- A substituição de rótulos vale só para os registros revisados; não foi aplicada à campanha.\n')
    A('## 9. Arquivos\n');A(md(pd.DataFrame(R['inventory'],columns=['arquivo','bytes','SHA-256']))+'\n')
    (w/'MORSM_AI_PASSO_02BH_RELATORIO_FINAL.md').write_text('\n'.join(L),encoding='utf-8')
def review(R,w,rep_sha):
    c=R['comp'];g=lambda ev,an_:c[(c.recorte=='todos (555)')&(c.avaliador==ev)&(c.analise==an_)].iloc[0];L=[]
    p3,o3=g('avaliador primário','3 classes (correta/incorreta/ND)'),g('oráculo','3 classes (correta/incorreta/ND)')
    pb,ob=g('avaliador primário','binária: semantica_correta (ND = não correta)'),g('oráculo','binária: semantica_correta (ND = não correta)')
    L.append('# MORSM-AI — Passo 02-B.H (auditoria dos avaliadores por revisão cega): REPORT FOR REVIEW\n')
    L.append(f'Relatório completo: `MORSM_AI_PASSO_02BH_RELATORIO_FINAL.md`, SHA-256 `{rep_sha}`. Protocolo `{H.PROTOCOL_VERSION}`; CPU; sem inferência. Estado computacional: **{R["status"]}**. Revisão científica: pendente.\n')
    L.append(f'**Procedência:** {R["prov"]}\n')
    L.append(f'**Integridade:** 555 identificadores únicos; colunas fixas idênticas ao pacote cego; junção um a um com a chave; totais esperados conferidos {int(R["expected"].confere.sum())}/{len(R["expected"])}.\n')
    L.append(f'**Concordância com a revisão (555 itens; amostra enriquecida, não representativa):** 3 classes — primário {f(p3.concordancia)} (kappa {f(p3.kappa)}), oráculo {f(o3.concordancia)} (kappa {f(o3.kappa)}). Semântica correta, ND = não correta: primário FP {int(pb.FP)}, FN {int(pb.FN)}, F1 {f(pb.F1)}; oráculo FP {int(ob.FP)}, FN {int(ob.FN)}, F1 {f(ob.F1)}. Sucesso estrito e normalizado: 0 divergências para os dois. As discordâncias do primário são todas respostas que ele deixa como ND por formato, por desenho. Medidas descritivas da amostra revisada, não da campanha.\n')
    nm=R['norm'];L.append(f'**Normalização:** das {len(nm)} equivalentes não conformes, {int(nm.regra.str.startswith("recuper").sum())} são recuperáveis pela regra congelada; as demais exigiriam regra nova e não são promovidas.\n')
    L.append(f'**F08:** '+'; '.join(f'{k} {v}' for k,v in R['f08'].categoria.value_counts().items())+f'. {R["f08_txt"]}\n')
    L.append(f'**Impacto:** {R["impact_txt"]}\n')
    L.append(f'**Procedência (indicadores observáveis):** {R["obs_stats"][0]} observações com {R["obs_stats"][1]} textos distintos; concordância total com o oráculo nos 346 itens de divergência. A auditoria F08 usa o mesmo parser aritmético do oráculo (um segundo avaliador independente reproduz {R["indep"][1]}/{R["indep"][0]} valores).\n')
    L.append(f'**C05:** {R["c05"]}. {R["c05_txt"]} C13 inalterado.\n')
    L.append('**Perguntas ao avaliador:** (1) Quem fez a revisão, com que método, houve assistência de IA, e o revisor é independente do autor dos avaliadores? (2) Aceita a revisão como referência para encerrar C05? (3) Quer regras novas de normalização (LaTeX, equivalência aritmética) num protocolo futuro versionado, sem efeito retroativo?\n')
    (w/'MORSM_AI_PASSO_02BH_REPORT_FOR_REVIEW.md').write_text('\n'.join(L),encoding='utf-8')

def narratives(R):
    x=R['x'];imp=R['imp'];fa=R['f08'];c=R['comp']
    fl=imp['flips'];ge,pe,gn,pn=int(fl.estrito_ganho.sum()),int(fl.estrito_perda.sum()),int(fl.norm_ganho.sum()),int(fl.norm_perda.sum())
    fac=imp['factorial'];chg=fac[(fac.excl_zero_original!=fac.excl_zero_corrigido)|(~fac.mesmo_sinal)];pv=imp['pred'];pchg=pv[pv.pre_geracao_util_original!=pv.pre_geracao_util_corrigido]
    material=(ge+pe+gn+pn)>0 and (len(chg)>0 or len(pchg)>0)
    fc=imp['flips_cap'].iloc[0]
    R['impact_txt']=(f'nos {imp["n_substituidos"]} registros revisados dos blocos primários, a revisão muda o sucesso estrito em {ge} itens para sucesso e {pe} para não sucesso, e o sucesso normalizado em {gn} e {pn}; no bloco de teto, fora do primário, diverge em {fc.estrito_diverge} (estrito) e {fc.normalizado_diverge} (normalizado) de {fc.revisados}. '
                     f'Contrastes fatoriais cuja conclusão (IC exclui zero ou sinal) muda: {len(chg)} de {len(fac)}' +(f' ({", ".join(f"{r.grupo}/{r.metrica}/{r.termo}" for r in chg.itertuples())})' if len(chg) else '')+
                     f'; vereditos preditivos de C que mudam: {len(pchg)} de {len(pv)}. '+
                     ('Como as discordâncias da revisão com os avaliadores estão só na semântica de saídas que eles deixaram como ND por formato, que não entram nos desfechos de sucesso, o recálculo sai idêntico quase por construção. '
                      'As conclusões sobre sucesso, efeitos fatoriais e valor preditivo **não são refutadas no subconjunto revisado**, e o resultado negativo de Mahalanobis não precisa ser reconsiderado; isso não valida a campanha, porque os registros não revisados não foram examinados.' if not material else
                      'Há mudança material em pelo menos uma conclusão: ver §7; a versão corrigida é uma sensibilidade sobre os registros revisados, e os resultados históricos ficam preservados.'))
    pc=x[x.familia=='F08'];sup=int(((pc.avaliador_primario.map(H.SEM3))==(pc.classe_revisao.map(H.SEM3))).sum());so=int(((pc.oraculo.map(H.SEM3))==(pc.classe_revisao.map(H.SEM3))).sum())
    ndp=pc[pc.avaliador_primario=='ND_formato_nao_conforme'];ndo=pc[pc.oraculo=='ND_formato_nao_conforme']
    rv=lambda h:', '.join(f'{k} {v}' for k,v in h.classe_revisao.map(H.SEM3).value_counts().items()) or 'nenhuma'
    st_p=int(((pc.avaliador_primario=='sucesso_estrito')!=(pc.classe_revisao=='sucesso_estrito')).sum());st_o=int(((pc.oraculo=='sucesso_estrito')!=(pc.classe_revisao=='sucesso_estrito')).sum())
    R['f08_txt']=(f'Em F08, a classe semântica (3 classes) do avaliador primário coincide com a da revisão em {sup}/{len(pc)} respostas e a do oráculo em {so}/{len(pc)}. '
                  f'O avaliador primário deixou {len(ndp)} respostas F08 como ND por formato; a revisão as julgou: {rv(ndp)}. O oráculo deixou {len(ndo)} como ND por formato ({rv(ndo)} pela revisão). '
                  f'No sucesso estrito, que é o desfecho usado nas conclusões, o avaliador primário diverge da revisão em {st_p} respostas F08 e o oráculo em {st_o}.')

def run(w,log):
    w=Path(w);A_=w/'analysis';F=w/'figures';A_.mkdir(parents=True,exist_ok=True);t0=time.perf_counter()
    R=H.build(log);man0=M.manifest_hashes(H.SRC)
    R['prov']=('não informada: o arquivo não identifica o revisor, o método, eventual assistência por IA nem as condições de independência e cegamento; '
               'nada disso foi confirmado pelo responsável até esta execução.')
    tables(R,A_);R['imp']=H.impact(R['d'],R['x'])
    for k in ('flips','flips_cap','rates','factorial','pred'):M.write_csv(R['imp'][k],A_/f'impacto_{k}.csv')
    obs=R['x'].observacao;R['obs_stats']=(int((obs!='').sum()),int(obs[obs!=''].nunique()))
    fa=R['f08'];pv=fa[fa.parse_ok&fa.valor.notna()];R['indep']=(len(pv),int(((pv.valor-pv.valor_independente).abs()<=1e-9).sum()),int(pv.valor_independente.isna().sum()))
    stats_addendum(R,A_);narratives(R)
    figc=figures(R,F);M.write_csv(figc,A_/'figure_checks.csv')
    R['c05']='PARCIALMENTE CUMPRIDO';R['c05_txt']=('A revisão está completa (555/555 itens classificados, integridade conferida, chave aberta só depois do congelamento) e foi auditada aqui, mas a procedência (revisor humano independente, método, assistência de IA) não foi confirmada pelo responsável. '
                                                   'C05 passa a CUMPRIDO só com essa confirmação registrada por escrito, ou com a aceitação explícita da pendência em `decisions/02B.md`.')
    man1=M.manifest_hashes(H.SRC);ok_man=man0==man1
    R['checks']=pd.concat([R['checks'],pd.DataFrame([dict(verificacao='campanha 02-B inalterada (manifesto antes/depois)',observado=len(man0),esperado=len(man0),ok=ok_man,bloqueante=True),
                                                       dict(verificacao='figuras: marcas desenhadas = esperadas e > 0 (6 painéis em 5 figuras)',observado=len(figc),esperado=6,ok=bool(len(figc)==6 and (figc.marcas==figc.esperadas).all() and (figc.marcas>0).all()),bloqueante=True),
                                                       dict(verificacao='analisador estatístico: código de saída',observado=R['an']['codigo_saida'],esperado=0,ok=R['an']['codigo_saida']==0,bloqueante=False),
                                                       dict(verificacao='torch/transformers não importados',observado=[k for k in ('torch','transformers') if k in sys.modules],esperado=[],ok=not any(k in sys.modules for k in ('torch','transformers')),bloqueante=True)])],ignore_index=True)
    M.write_csv(R['checks'],A_/'integrity_checks.csv')
    R['status']='COMPUTACIONAL_COMPLETO' if R['checks'][R['checks'].bloqueante.astype(bool)].ok.astype(bool).all() else 'BLOQUEADO'
    for name,src in (('REVISAO_CEGA_02B.csv',H.BLIND),('REVISAO_CEGA_02B_CORRIGIDO.csv',H.CORR),('CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv',H.KEY)):
        q=w/'entradas'/name;q.parent.mkdir(exist_ok=True);q.write_bytes(src.read_bytes())
        if M.sha(q)!=M.sha(src):raise ValueError('cópia de entrada')
    M.write_csv(pd.DataFrame([dict(componente='execução completa',segundos=round(time.perf_counter()-t0,1))]),A_/'runtime.csv')
    R['inventory']=[];report(R,w)   # first pass, then inventory with final hashes
    R['inventory']=[(p.relative_to(w).as_posix(),p.stat().st_size,M.sha(p)) for p in sorted(w.rglob('*')) if p.is_file() and p.suffix!='.zip' and 'logs' not in p.parts and p.name!='MORSM_AI_PASSO_02BH_RELATORIO_FINAL.md']
    report(R,w);rs=M.sha(w/'MORSM_AI_PASSO_02BH_RELATORIO_FINAL.md');review(R,w,rs)
    M.atomic_write(w/'STATUS.json',json.dumps(dict(status=R['status'],run_id=RUN_ID,c05=R['c05'],procedencia='não informada',utc=M.utc(),relatorio_sha256=rs),indent=1,ensure_ascii=False))
    z=w/'MORSM_AI_PASSO_02BH_EVIDENCIAS.zip';items=[(p,'02bh_v1/'+p.relative_to(w).as_posix()) for p in sorted(w.rglob('*')) if p.is_file() and p.suffix!='.zip']
    for p in ('step02bh.py','step02bh_report.py','tests/test_step02bh.py','PROTOCOL_02BH.md','decisions/02BH.md','oracle_02b.py','evaluators.py','protocol/FROZEN_02BH.json','protocol/pytest_02BH.log'):
        if (H.ROOT/p).exists():items.append((H.ROOT/p,'projeto/'+p))
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as zf:
        for s,a in items:zf.write(s,a)
    with zipfile.ZipFile(z) as zf:
        if zf.testzip() is not None or len(zf.namelist())!=len(items):raise ValueError('ZIP inválido')
    log(f'02-B.H: {R["status"]}; C05 {R["c05"]}; ZIP {len(items)} arquivos');return R['status']=='COMPUTACIONAL_COMPLETO'

def main(argv=None):
    ap=argparse.ArgumentParser();ap.add_argument('--workdir',required=True);ap.add_argument('--export',default=None);a=ap.parse_args(argv);sys.stdout.reconfigure(encoding='utf-8')
    w=Path(a.workdir);w.mkdir(parents=True,exist_ok=True);log=M.Log(w/'logs'/'console.log');ok=run(w,log)
    if a.export:man=M.export(w,a.export,log);M.atomic_write(Path(a.export)/'EXPORT_MANIFEST_02BH.json',json.dumps(dict(version=H.ANALYSIS_VERSION,files=man),indent=1))
    return 0 if ok else 1
if __name__=='__main__':sys.exit(main())
