"""Encerramento do 02-B.M — execução, figuras, adendo de encerramento, relatórios rev1 e registro de alterações (sem LLM).
Uso: python closing_02bm_report.py --workdir <dir fora do OneDrive> [--export runs/02BM_cpu/02bm_v1_rev1]"""
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np, pandas as pd
import closing_02bm as K, step02bm as M
from step01 import md, C1, C2, C3

GREY='#8c8c8c'
DECISAO_HUMANA=('Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos.')
def f(x,k=3):
    if x is None or (isinstance(x,float) and math.isnan(x)):return 'ND'
    return f'{x:.{k}f}'.replace('.',',')

def figures(fd,r,jac):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    from matplotlib.collections import PathCollection
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'svg.hashsalt':'morsm02bmclose','axes.axisbelow':True})
    comma=FuncFormatter(lambda v,_:f'{v:g}'.replace('.',','));fd.mkdir(parents=True,exist_ok=True);chk=[]
    def save(fig,n):fig.savefig(fd/(n+'.png'),dpi=160);fig.savefig(fd/(n+'.svg'),metadata={'Date':None});plt.close(fig)
    fig,axs=plt.subplots(1,3,figsize=(13,4.2))
    sty={'LW':(C1,'o','D²_LW'),'failoof':(C2,'s','1 − p̂ (limiar OOF interno)'),'erroof':(C3,'^','1 − |2p̂ − 1| (limiar OOF interno)'),'fail':(GREY,'o','1 − p̂ (limiar in-sample, congelado)')}
    for ax,s in zip(axs,('GROUP','LOFO','EXT')):
        want=0
        for k,(c,mk,lab) in sty.items():
            g=r[(r.scheme==s)&(r.score==k)].sort_values('coverage');want+=len(g)
            ax.plot(g.coverage,g.risk,color=c,lw=1.2,ls='--' if k=='fail' else '-')
            ax.scatter(g.coverage,g.risk,color='white' if k=='fail' else c,edgecolor=c,marker=mk,s=30,linewidth=1.2,zorder=3,label=lab)
        got=sum(len(x.get_offsets()) for x in ax.collections if isinstance(x,PathCollection))
        if want==0 or got!=want:raise AssertionError(f'M-F11 {s}: {got} != {want}')
        chk.append(dict(figura='MF11_m08_oof_sensibilidade',painel=s,marcas=got,esperadas=want))
        ax.set_title({'GROUP':'GROUP (instâncias novas)','LOFO':'LOFO (família retida)','EXT':'externo (retrospectivo)'}[s],fontsize=9)
        ax.set_xlabel('cobertura realizada');ax.set_ylabel('risco entre aceitos (taxa de falha)');ax.xaxis.set_major_formatter(comma);ax.yaxis.set_major_formatter(comma)
    axs[0].legend(frameon=False,fontsize=7.5,loc='lower right');fig.tight_layout();save(fig,'MF11_m08_oof_sensibilidade')
    names=list(dict.fromkeys(jac.a));Mx=jac.pivot(index='a',columns='b',values='jaccard').loc[names,names].to_numpy(float)
    fig,ax=plt.subplots(figsize=(8.2,6.8));im=ax.imshow(Mx,vmin=0,vmax=1,cmap='Blues');ax.grid(False)
    for i in range(len(names)):
        for j in range(len(names)):ax.text(j,i,'ND' if np.isnan(Mx[i,j]) else f'{Mx[i,j]:.2f}'.replace('.',','),ha='center',va='center',fontsize=7,color='white' if Mx[i,j]>.6 else '#222222')
    if len(ax.texts)!=len(names)**2:raise AssertionError('M-F12 textos')
    chk.append(dict(figura='MF12_m10_jaccard',painel='matriz',marcas=len(ax.texts),esperadas=len(names)**2))
    ax.set_xticks(range(len(names)));ax.set_xticklabels(names,rotation=45,ha='right');ax.set_yticks(range(len(names)));ax.set_yticklabels(names)
    cb=fig.colorbar(im,ax=ax,shrink=.8);cb.set_label('Jaccard das variantes sinalizadas (> q95)');cb.ax.yaxis.set_major_formatter(comma);fig.tight_layout();save(fig,'MF12_m10_jaccard')
    return pd.DataFrame(chk)

def crossing(r,tol=0.05):
    """Descriptive: for each D²_LW point, the 1 − p̂ (OOF threshold) point with the nearest realized coverage within `tol`;
    counts where each rule has the lower risk. -> {scheme: (pairs, LW lower, 1−p̂ lower, ties)}"""
    out={}
    for s in ('GROUP','LOFO','EXT'):
        L=r[(r.scheme==s)&(r.score=='LW')];F=r[(r.scheme==s)&(r.score=='failoof')];n=lw=fl=tie=0
        for x in L.itertuples():
            d=(F.coverage-x.coverage).abs()
            if not len(d) or d.min()>tol:continue
            y=F.loc[d.idxmin()];n+=1
            if abs(x.risk-y.risk)<1e-12:tie+=1
            elif x.risk<y.risk:lw+=1
            else:fl+=1
        out[s]=(n,lw,fl,tie)
    return out
def crossing_txt(R):
    c=R['cross'];return '; '.join(f'{ {"GROUP":"GROUP","LOFO":"LOFO","EXT":"externo"}[s]}: {n} pares, D²_LW com risco menor em {lw}, $1-\\hat p$ em {fl}' for s,(n,lw,fl,t) in c.items())

# ------------------------------------------------------------------ rev1 edits (each old text must occur exactly once in the original)
def edits_report(R):
    by=R['f08'][R['f08'].familia=='F08'];t=md(by[['style','contract','n','sinalizadas','proporcao','mediana']].rename(columns={'sinalizadas':'sinalizadas_q95 (contagem)','proporcao':'proporção'}).round(3))
    c8=R['f08chk'][R['f08chk'].familia=='F08'].iloc[0];r=R['m08'];q9=r[r.quantil_nominal==0.9]
    def row(s,k):x=q9[(q9.scheme==s)&(q9.score==k)].iloc[0];return f'{f(x.coverage)} → {f(x.risk)}'
    m08txt=('**Encerramento (rev1): limiares de $\\hat p$ por OOF interno.** O parecer de encerramento pediu refazer os limiares de $1-\\hat p$ e $1-|2\\hat p-1|$ com probabilidades fora da amostra internas ao treino externo (C reajustado com escolha de C aninhada, agrupado por instância), sem usar desfechos de teste. '
            f'No q90 (cobertura → risco entre aceitos): GROUP — D²_LW {row("GROUP","LW")}, $1-\\hat p$ OOF {row("GROUP","failoof")}, $1-|2\\hat p-1|$ OOF {row("GROUP","erroof")}; '
            f'LOFO — {row("LOFO","LW")}, {row("LOFO","failoof")}, {row("LOFO","erroof")}; externo — {row("EXT","LW")}, {row("EXT","failoof")}, {row("EXT","erroof")}. '
            'As coberturas realizadas continuam diferentes entre as regras, então a comparação é descritiva; a linha "LW − fail" da tabela acima compara coberturas diferentes e não sustenta superioridade de nenhuma regra. '
            f'Nas curvas completas, comparando cada ponto de D²_LW com o ponto de $1-\\hat p$ (limiar OOF) de cobertura mais próxima, até 0,05 de distância: {crossing_txt(R)}. As curvas se cruzam e nenhuma superioridade é afirmada. '
            f'O OOF interno também não aproximou a cobertura realizada da nominal (q90 de $1-\\hat p$: {R["covdev"]}). O gate (iv) não muda. Detalhes, empates no limiar, rejeitados, falhas e custos entre rejeitados: `ADENDO_ENCERRAMENTO_02BM.md` §4 e Figura M-F11.\n\n'
            'Custos observados e falhas entre rejeitados no q90 da execução congelada (o protocolo pedia e a versão original não exibia):\n\n'+md(R['costs'].round(4)))
    ce=float(q9[(q9.scheme=='EXT')&(q9.score=='failoof')].coverage.iloc[0]);R['ext_oof_cov']=ce
    b_new=('não se sustenta como artefato do limiar in-sample, como esta versão dizia: com o limiar refeito por OOF interno (encerramento), o q90 continua aceitando todas as 960 gerações externas (nenhuma tem $1-\\hat p$ acima do limiar, isto é, nenhuma recebe de C probabilidade de sucesso tão baixa quanto as 10 % mais baixas do OOF de treino). A constatação vale para esse ponto e essa regra; não é uma explicação causal, e não mostra que $1-\\hat p$ discrimine as externas (AUC de C no externo 0,508);' if ce==1. else
           f'era em parte artefato do limiar in-sample: com o limiar refeito por OOF interno (encerramento), a cobertura de $1-\\hat p$ no externo passa a {f(ce)};')
    return [
     ('é artefato do limiar: os quantis de $1-\\hat p$ vêm das probabilidades in-sample do treino, e as externas recebem probabilidades dentro dessa faixa, então o q90 aceita todas. Não significa que $1-\\hat p$ não tenha informação;',b_new,'FACTUAL','a sensibilidade com OOF interno refutou a explicação dada','parecer de encerramento §3 (M08); ADENDO_ENCERRAMENTO_02BM.md §4'),
     ('## 0. Resumo',f'> **Revisão rev1 (`{K.VERSION}`).** Este arquivo é a revisão de encerramento do relatório original `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md` (SHA-256 `{K.REPORT_SHA}`), que fica preservado. Mesmo run-id (`02bm_v1`) e mesmos números; as alterações estão em `REGISTRO_DE_ALTERACOES_rev1.md` e as análises novas em `ADENDO_ENCERRAMENTO_02BM.md`. Figuras e tabelas originais: `../02bm_v1/`. Decisão humana registrada em `decisions/02BM_encerramento.md`.\n\n## 0. Resumo','EDITORIAL','identificar a revisão e preservar o original','parecer de encerramento §3 (adendo, relatório revisado, preservar originais)'),
     ('O resultado negativo não bloqueia o 02-C; o 02-C continua dependendo de `decisions/02B.md` e das pendências do parecer do 02-B (que não está no projeto).','O resultado negativo não bloqueia o 02-C; o 02-C continua dependendo de `decisions/02B.md` e das pendências do parecer do 02-B, que foi recuperado depois e aplicado no adendo `02B-addendum-1.0.0` (a revisão humana cega continua pendente).','FACTUAL','o parecer do 02-B foi recuperado','parecer de encerramento §1 e §4'),
     ('bootstrap_deltas, refit_bootstrap | M-F06, M-F07 |','bootstrap_deltas, refit_bootstrap_grouped (refit_bootstrap: superado, vazava) | M-F06, M-F07 |','FACTUAL','a tabela do plano citava o bootstrap superado sem marcá-lo','parecer de encerramento §3: "bootstrap vazado marcado SUPERADO em todos os usos"'),
     ('| bootstrap com reajuste | B = 100, só GROUP × sucesso normalizado × {C, D_LW}, por custo |','| bootstrap com reajuste | B = 100, só GROUP × sucesso normalizado × {C, D_LW}, por custo; o procedimento congelado (cópias como grupos distintos) vazava e foi superado pela versão agrupada (D48) |','FACTUAL','marcar o procedimento superado','parecer de encerramento §3'),
     ('a Mahalanobis convencional é estável em todos os 12 ajustes de referência','a Mahalanobis convencional é numericamente estável, pelos critérios pré-especificados, em todos os 12 ajustes de referência','METODOLÓGICO','estabilidade numérica não é validade preditiva','parecer de encerramento §3 (linguagem)'),
     ('o shrinkage melhora κ, mas a matriz já era bem condicionada; o ganho numérico não era necessário.','o shrinkage reduz κ (de 368 para 141 na referência completa), mas κ(S) já estava muito abaixo do limiar pré-especificado (1e8), de modo que a regularização não era necessária para a estabilidade pelo critério do protocolo. Isso não afirma que a matriz seja bem condicionada em sentido absoluto, e estabilidade numérica não é validade preditiva (§6.4).','METODOLÓGICO','não afirmar bom condicionamento absoluto','parecer de encerramento §3: "dizer menor kappa e estabilidade pelos critérios"'),
     ('separa melhor as externas (AUC ≈ 0,73).','separa melhor as externas (AUC ≈ 0,73). Isso é exploratório: o IC não tem ajuste de multiplicidade, a origem externa é um proxy e não um rótulo verdadeiro de fora da distribuição, e o resultado não justifica instalar roteador ou filtro.','METODOLÓGICO','não promover kNN','parecer de encerramento §2.2 e §3'),
     ('mas **dentro das famílias a associação com o sucesso normalizado some** (média dos Spearman +0.015).','mas **dentro das famílias a associação com o sucesso normalizado não é detectável** (média dos Spearman +0.015; isso não demonstra ausência de sinal dentro das famílias).','METODOLÓGICO','não afirmar ausência absoluta de sinal intrafamília','parecer de encerramento §3'),
     ('A associação agregada é efeito de composição entre famílias','A associação agregada é compatível com efeito de composição entre famílias','METODOLÓGICO','associação agregada não é causal nem mecanismo demonstrado','parecer de encerramento §3'),
     ('É exatamente o tipo de sinal que não transfere para famílias novas.','Um sinal desse tipo não tem por que transferir para famílias novas; a transferência não foi testada diretamente.','METODOLÓGICO','afirmação não testada','revisão adversarial A7; parecer de encerramento §3'),
     ('vem da AUC instável dessa família, não de ganho real.','é compatível com a instabilidade da AUC dessa família (1 evento) e não indica ganho.','METODOLÓGICO','afirmação causal sem teste','revisão adversarial A7'),
     ('Em cobertura semelhante, $1-\\hat p$ tem risco igual ou menor:','Nos pontos de cobertura próxima citados a seguir, $1-\\hat p$ tem risco menor (as curvas completas se cruzam; ver o parágrafo de encerramento abaixo):','METODOLÓGICO','afirmação direcional contradita por parte das curvas','revisão adversarial A2; parecer de encerramento §3 (M08)'),
     ('e em cobertura semelhante não supera a probabilidade prevista por C.','e, nas curvas risco–cobertura, D²_LW e a probabilidade prevista por C se cruzam, sem superioridade de nenhuma (descritivo).','METODOLÓGICO','idem','revisão adversarial A2'),
     ('**Interpretação (causas prováveis do resultado negativo).**','**Interpretação (hipóteses explicativas do resultado negativo, não testadas como causas).**','METODOLÓGICO','não afirmar causas','revisão adversarial A7'),
     ('a distância captura sobretudo a região ocupada por cada família, e a taxa de sucesso de uma família nova não segue a da região que ela ocupa.','a distância parece capturar sobretudo a região ocupada por cada família, e nada indica que a taxa de sucesso de uma família nova siga a da região que ela ocupa.','METODOLÓGICO','idem','revisão adversarial A7'),
     ('"longe do centro" não identifica "família nova", ao passo que o kNN, que olha a vizinhança local, identifica melhor.','"longe do centro" não identificou "família nova"; o kNN, que olha a vizinhança local, teve AUC de origem maior neste conjunto (exploratório, IC sem ajuste de multiplicidade, origem externa é proxy; não promovido).','METODOLÓGICO','não promover kNN','parecer de encerramento §2.2; revisão adversarial A7'),
     ('sucesso e falha dependem do conteúdo da tarefa (F08 falha quase sempre), algo que a primeira posição do prefixo não revela.','sucesso e falha parecem depender sobretudo do conteúdo da tarefa (F08 falha quase sempre), que os atributos da primeira posição do prefixo não captaram nestes dados.','METODOLÓGICO','idem','revisão adversarial A7'),
     ('H4 só diagnóstica (abstém por família nova, sem superar $1-\\hat p$ em cobertura semelhante)','H4 só diagnóstica (abstém sobretudo por família nova; as curvas de D²_LW e de $1-\\hat p$ se cruzam, sem superioridade de nenhuma)','METODOLÓGICO','revisão adversarial A2','revisão adversarial A2'),
     ('precisa ser fornecido para que as correções obrigatórias sejam feitas; o arquivo não está no projeto.','precisa ser fornecido para que as correções obrigatórias sejam feitas; o arquivo não está no projeto. **(rev1: recuperado depois e aplicado no adendo `02B-addendum-1.0.0`.)**','FACTUAL','pergunta desatualizada','revisão adversarial A5'),
     ('e o estado do item (iv) (DIAGNÓSTICO APENAS) não depende dela.','e o estado do item (iv) (DIAGNÓSTICO APENAS) não depende dela.\n\n'+m08txt,'METODOLÓGICO','sensibilidade do M08 e custos exigidos pelo protocolo','parecer de encerramento §3 (M08); protocolo de autoridade M08'),
     ('8. Os limiares de $1-\\hat p$ usam probabilidades in-sample do treino (o modelo C não tem previsão interna fora da amostra), por isso as coberturas realizadas diferem das nominais.','8. Na execução congelada, os limiares de $1-\\hat p$ usam probabilidades in-sample do treino (as previsões internas fora da amostra de C não foram calculadas), por isso as coberturas realizadas diferem das nominais. O encerramento refaz esses limiares com OOF interno aninhado, como sensibilidade; as coberturas continuam desiguais entre regras, e o desvio da cobertura nominal não diminuiu.','FACTUAL','a previsão interna OOF é possível e foi feita no encerramento','parecer de encerramento §3 (M08)'),
     ('F08 por estilo e contrato (LOFO, D²_LW):\n\n| style | contract | n | mediana | sinalizadas_q95 |\n| --- | --- | --- | --- | --- |\n| concise | plain | 9 | 14.107 | 1 |\n| concise | structured | 9 | 7.711 | 0 |\n| detailed | plain | 9 | 4.551 | 0 |\n| detailed | structured | 9 | 5.249 | 0 |',
      f'F08 por estilo e contrato (LOFO, D²_LW; limiar q95 da referência sem F08 = {f(c8.get("limiar",by.limiar_q95.iloc[0]),3)}):\n\n{t}\n\nNa versão original a coluna `sinalizadas_q95` era a proporção (média do indicador), não a contagem: o "1" de concise/plain significava 9/9. Recontagem a partir dos escores LOFO e do limiar: {int(c8.sinalizadas_total)} de {int(c8.n)} sinalizadas, soma dos quatro estratos = {int(c8.soma_estratos)}, igual à taxa de 25 % do §6.2. As duas tabelas eram consistentes; o rótulo estava errado.','FACTUAL','coluna rotulada como contagem era proporção','parecer de encerramento §3 (F08)'),
     ('**Achado.** Os escores são estáveis: retirar uma família','**Achado.** A ordenação é estável pelo critério pré-especificado (Spearman ≥ 0,80) nas variantes avaliadas: retirar uma família','METODOLÓGICO','não afirmar estabilidade universal','parecer de encerramento §3 (M10)'),
     ('e usar médias de instância, que sinalizam 29 % das variantes porque a referência perde a variação entre variantes da mesma instância.',f'e usar médias de instância, que sinalizam 29,17 % das variantes (concordância da sinalização com a primária 77,56 %), o que é compatível com a perda, nessa referência, da variação entre variantes da mesma instância. A concordância global é inflada pelos negativos, que predominam; o Jaccard das variantes sinalizadas (Figura M-F12, adendo de encerramento §5) mede a coincidência dos positivos e vai de {f(R["jmin"],2)} a {f(R["jmax"],2)} contra a primária. Não se afirma estabilidade universal da referência; OAS fica ND por não ter limiar.','METODOLÓGICO','concordância inflada por negativos; Jaccard','parecer de encerramento §3 (M10)'),
     ('Figuras: 10/10 com número de marcas conferido contra os dados (`analysis/figure_checks.csv`). Estado: **COMPUTACIONAL_COMPLETO**.',f'Figuras: 10/10 com número de marcas conferido contra os dados (`analysis/figure_checks.csv`). Estado: **COMPUTACIONAL_COMPLETO**. O estado se apoia nas {R["sup"]["verificacoes_reais_principal"]} verificações reais da execução principal e nas 6 do adendo; as {R["sup"]["linhas_ok_fixo"]} linhas gravadas com ok fixo não contam e não entram em nenhum gate (o gate científico não usa verificações de integridade nem o bootstrap com reajuste, nem o agrupado nem o superado).','EDITORIAL','explicitar o que sustenta o gate','parecer de encerramento §3 (D46/D48)'),
     ('**Achado.** A geometria dos quatro atributos é estável e bem condicionada, mas a distância ao centro não acrescenta','**Achado.** A geometria dos quatro atributos é numericamente estável pelos critérios pré-especificados (o que não é validade preditiva), mas a distância ao centro não acrescenta','METODOLÓGICO','estabilidade numérica não é validade preditiva','parecer de encerramento §3'),
     ('A associação entre distância e sucesso existe entre famílias e desaparece dentro delas.','A associação entre distância e sucesso aparece no agregado entre famílias, não é causal e não é detectável dentro delas.','METODOLÓGICO','idem §6.3','parecer de encerramento §3'),
     ('| parecer do 02-B | MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md ausente: correções obrigatórias pendentes (ADENDO_PENDENCIAS_02B.md) |','| parecer do 02-B | MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md ausente na execução; recuperado depois (SHA-256 b8589a71…) e aplicado no adendo `02B-addendum-1.0.0` |','FACTUAL','parecer recuperado','parecer de encerramento §1'),
     ('e a execução principal não foi recalculada.','e a execução principal não foi recalculada. **Encerramento (rev1):** o parecer de encerramento aceitou tecnicamente D46 e D48 como correções documentadas, condicionadas à preservação da tentativa e das versões; esta revisão usa o identificador `02BM-closing-1.0.0`, mantém o run-id `02bm_v1` e preserva os manifestos antigos.','EDITORIAL','registrar a aceitação técnica de D46/D48','parecer de encerramento §3'),
     ('## 12. Perguntas ao avaliador',f'**Decisão humana registrada (rev1).** Texto do responsável, 16/12/2026: "{DECISAO_HUMANA}" (`decisions/02BM_encerramento.md`). O responsável também pediu que não se fizessem novos experimentos de Mahalanobis ou kNN e que a fundamentação matemática fosse preservada para usos futuros (referencial consolidado v1.1). Isso não autoriza o 02-C.\n\n'
      '**Recomendações técnicas do parecer de encerramento (não são decisão humana):** encerrar a linha preditiva neste desenho; tratar o kNN como hipótese exploratória para estudo prospectivo independente, fora do 02-C; aceitar tecnicamente D46 e D48 como correções documentadas. A aceitação humana de D46/D48 continua pendente.\n\n## 12. Perguntas ao avaliador (originais; as respostas técnicas estão no parecer de encerramento, e a decisão humana se limita ao parágrafo acima)','EDITORIAL','registrar a decisão humana real, separada das recomendações técnicas','decisão do responsável; parecer de encerramento §2 e §7; revisão adversarial A5 e A14'),
     ('](figures/','](../02bm_v1/figures/','EDITORIAL','figuras originais ficam na pasta da execução','preservar originais'),
    ]
def edits_review(R,rev1_sha):
    q9=R['m08'][R['m08'].quantil_nominal==0.9]
    def row(s,k):x=q9[(q9.scheme==s)&(q9.score==k)].iloc[0];return f'{f(x.coverage)} → {f(x.risk)}'
    rt=R['rt']
    return [
     (f'Relatório completo: `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md`, SHA-256 `{K.REPORT_SHA}`.',f'**Revisão rev1 (`{K.VERSION}`).** Relatório completo revisado: `MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md`, SHA-256 `{rev1_sha}`; original `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md`, SHA-256 `{K.REPORT_SHA}`, preservado.','EDITORIAL','apontar a revisão','parecer de encerramento §3'),
     ('O +0,000 de -\\hat p$ no externo','O +0,000 de $1-\\hat p$ no externo','ESTILO','erro de digitação (fórmula sem "$1")','parecer de encerramento §3: "corrigir typo do REPORT FOR REVIEW em 1-p"'),
     ('Em cobertura semelhante, $1-\\hat p$ tem risco igual ou menor (GROUP: 0.435 vs 0.376 a ~0.71; LOFO: 0.425 a 0.71 vs 0.374 a 0.68). As coberturas são próximas, não iguais.',
      f'Nos pontos de cobertura próxima citados, $1-\\hat p$ tem risco menor (GROUP: 0.435 vs 0.376 a ~0.71; LOFO: 0.425 a 0.71 vs 0.374 a 0.68), mas as curvas completas se cruzam ({crossing_txt(R)}): nenhuma superioridade é afirmada.','METODOLÓGICO','afirmação direcional contradita por parte das curvas','revisão adversarial A2'),
     ('O +0,000 de $1-\\hat p$ no externo é artefato do limiar in-sample (o q90 aceita todas as externas), não falta de informação.',
      ('O +0,000 de $1-\\hat p$ no externo não se sustenta como artefato do limiar in-sample, como esta versão dizia: com o limiar refeito por OOF interno, o q90 continua aceitando todas as externas (constatação para esse ponto e essa regra, não explicação causal); isso não indica que $1-\\hat p$ discrimine as externas (AUC 0,508). ' if R['ext_oof_cov']==1. else f'O +0,000 de $1-\\hat p$ no externo era em parte artefato do limiar in-sample (com OOF interno a cobertura passa a {f(R["ext_oof_cov"])}). ')
      +f'Sensibilidade do encerramento, com limiares de $\\hat p$ por OOF interno aninhado (q90, cobertura → risco): GROUP D²_LW {row("GROUP","LW")} vs $1-\\hat p$ {row("GROUP","failoof")}; LOFO {row("LOFO","LW")} vs {row("LOFO","failoof")}; externo {row("EXT","LW")} vs {row("EXT","failoof")}. Coberturas desiguais: comparação só descritiva.','FACTUAL','a explicação original não se sustenta no q90 externo; resultado da sensibilidade','parecer de encerramento §3 (M08)'),
     ('vem quase toda de separar famílias;','vem em grande parte de separar famílias (sem afirmar ausência de sinal dentro delas: 0,583 sem F08);','METODOLÓGICO','não afirmar ausência de sinal intrafamília','revisão adversarial A7'),
     ('(LOFO: mediana 6.10, 25 % acima do q95; a mais atípica é F01C, 58 %)',f'(LOFO: mediana 6.10, 25 % acima do q95, isto é, {int(R["f08chk"][R["f08chk"].familia=="F08"].sinalizadas_total.iloc[0])} de 36, todas em concise/plain; a mais atípica é F01C, 58 %)','FACTUAL','reconciliação F08','parecer de encerramento §3 (F08)'),
     ('CPU: execução completa 154 s (predição aninhada 37 s; bootstrap com reajuste 81 s).',f'CPU: execução principal 154 s (predição aninhada 37 s; bootstrap com reajuste congelado, superado, 81 s), sem o adendo pós-revisão D48 (83 s: bootstrap agrupado 80 s, teste metamórfico nas 12 dobras 4 s). A sensibilidade do M08 no encerramento levou {rt:.0f} s.','FACTUAL','os 154 s não incluem o adendo','parecer de encerramento §3: "auditar se os 154 s incluem adendo"'),
     ('## Perguntas para decisão humana',f'## Decisão humana e pendências (rev1)\n\nDecisão do responsável, 16/12/2026: "{DECISAO_HUMANA}" (`decisions/02BM_encerramento.md`); sem novos experimentos de Mahalanobis ou kNN. Recomendações técnicas do parecer de encerramento (não são decisão humana): kNN só como hipótese exploratória fora do 02-C; D46/D48 aceitos tecnicamente (aceitação humana pendente). Parecer do 02-B recuperado e aplicado (adendo `02B-addendum-1.0.0`). O 02-C continua dependendo de `decisions/02B.md` e da revisão humana cega.\n\n## Perguntas originais (respostas técnicas no parecer de encerramento)','EDITORIAL','registrar decisão real','decisão do responsável; parecer de encerramento §2, §4 e §7'),
    ]
def apply(text,edits,label):
    log=[]
    for old,new,tipo,why,ref in edits:
        n=text.count(old)
        if old=='](figures/':
            if n<1:raise ValueError(f'{label}: links de figura não encontrados')
        elif n!=1:raise ValueError(f'{label}: trecho ocorre {n} vezes: {old[:80]}')
        text=text.replace(old,new);log.append(dict(arquivo=label,original=old,proposto=new,tipo=tipo,motivo=why,referencial=ref,ocorrencias=n))
    return text,log
def changelog_md(log):
    L=['# Registro de alterações — relatórios rev1 do Passo 02-B.M\n','Cada unidade alterada, com o texto original e o proposto completos, o tipo (ESTILO, FACTUAL, METODOLÓGICO, EDITORIAL) e o referencial. Nenhum número da análise foi alterado; os números novos vêm das análises de encerramento.\n']
    for i,x in enumerate(log,1):
        L.append(f'## {i}. {x["arquivo"]} — {x["tipo"]}\n\n**[Texto Original]**\n\n```\n{x["original"]}\n```\n\n**[Texto Proposto]**\n\n```\n{x["proposto"]}\n```\n\n**[Por que foi alterado]** {x["tipo"]}: {x["motivo"]}{" (" + str(x["ocorrencias"]) + " ocorrências)" if x["ocorrencias"]>1 else ""}.\n\n**[Referencial Utilizado]** {x["referencial"]}.\n')
    return '\n'.join(L)

def addendum_md(R):
    L=[];A=L.append;r=R['m08'];q9=r[r.quantil_nominal==0.9]
    A(f'# MORSM-AI — Passo 02-B.M: adendo de encerramento (`{K.VERSION}`)\n')
    A(f'Gerado em {R["utc"]} por `closing_02bm.py` + `closing_02bm_report.py` (SHA-256 `{R["code"][0][:16]}…` / `{R["code"][1][:16]}…`), em CPU, sem nova inferência e sem carregar o modelo. Origem: exportação `runs/02BM_cpu/02bm_v1` (run-id `02bm_v1` preservado), manifesto antes e depois com {R["man_n"]} arquivos, idêntico = {R["man_same"]}. '
      f'Parecer aplicado: `{K.PARECER}` (SHA-256 `{R["parecer_sha"]}`), §3. Relatório final original: SHA-256 `{K.REPORT_SHA}` (preservado); revisão: `MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md`.\n')
    A(f'**Decisão humana registrada** (texto do responsável nesta sessão, 16/12/2026): "{DECISAO_HUMANA}" Registro: `decisions/02BM_encerramento.md`. A decisão encerra a linha preditiva; não autoriza o 02-C. Nenhum experimento novo de Mahalanobis ou kNN foi feito: as seções abaixo são recontagens, a sensibilidade do M08 que o parecer pediu e a matriz de concordância do M10.\n')
    c=R['f08chk'];A('## 1. Reconciliação F08 (§6.2 × §6.6)\n')
    A(f'Causa: a tabela do §6.6 agregava o indicador `flag95` com média (`(\'flag95\',\'mean\')`) e rotulava o resultado como contagem. O "1" de concise/plain era 9/9 = 100 %. Recontagem a partir dos escores LOFO (`distance_scores.csv`) e do limiar q95 de cada referência LOFO (`thresholds.csv`), com a soma dos estratos verificada contra o total de sinalizadas e o indicador salvo, para as seis famílias:\n')
    A(md(c.round(4))+'\n');A('F08 por estilo × contrato, com contagem e proporção:\n');A(md(R['f08'][R['f08'].familia=='F08'].round(4))+'\n')
    A('As duas tabelas do relatório eram consistentes; só o rótulo estava errado. Tabela corrigida para todas as famílias em `analysis/f08_lofo_style_contract.csv`. Nenhuma figura usava essa coluna.\n')
    s=R['sup'];a=R['supaud'];A('## 2. D46, D48, bootstrap superado e verificações fixas\n')
    A(f'O parecer aceitou tecnicamente D46 e D48 como correções documentadas, condicionadas à preservação da tentativa e das versões. Esta revisão tem identificador próprio (`{K.VERSION}`), mantém o run-id `02bm_v1` e não altera `EXPORT_MANIFEST_02BM.json`; o manifesto da revisão é `EXPORT_MANIFEST_02BM_rev1.json`.\n')
    ao=R['supaud_orig'];bad=ao[~ao.ok]
    A(f'**Bootstrap com reajuste vazado.** Nos relatórios originais, {int(ao.ok.sum())} de {len(ao)} menções usavam a versão agrupada, marcavam a congelada como superada, descreviam o vazamento ou eram linha do inventário; as outras {len(bad)} ({"; ".join(f"{x.arquivo} linha {x.linha}" for x in bad.itertuples()) or "nenhuma"}) citavam o bootstrap congelado sem a marca (tabela do plano e tempo de execução) e foram corrigidas nos rev1. '
      f'Nos rev1: {int(a.ok.sum())}/{len(a)} (`analysis/superseded_audit_originais.csv`, `superseded_audit_rev1.csv`). O gate científico usa o bootstrap com reajuste? {s["gate_cientifico_usa_bootstrap_reajuste"]}. Escopo da auditoria: os dois relatórios originais e os dois rev1, por busca textual. As cópias dos originais em `entregas/PASSO_02BM/` e no ZIP de evidências de `02bm_v1` são preservadas sem alteração e continuam com a marcação original; a tabela `refit_bootstrap.csv` e as figuras não são reescritas.\n')
    A(f'**Verificações com ok fixo.** {s["linhas_ok_fixo"]} linhas da execução principal ({"; ".join(s["fixas"])}) eram gravadas como OK sem poder falhar. Elas não entram em nenhum gate: o estado COMPUTACIONAL_COMPLETO se sustenta nas {s["verificacoes_reais_principal"]} verificações reais da execução principal (todas OK = {s["reais_principal_ok"]}) e nas 6 do adendo D48 (todas OK = {s["adendo_ok"]}), que substituíram as duas fixas por verificações reais. As contagens "11 + 6 verificações" e "30 testes" vêm dos registros da campanha; nesta revisão não foram reproduzidas, exceto o que se recalcula aqui.\n')
    A('## 3. Tempo de execução (os 154 s)\n')
    A(f'Os 154 s do REPORT_FOR_REVIEW são a soma de `analysis/runtime.csv` da execução principal ({f(R["rt_main"],1)} s); não incluem o adendo D48 (`runtime_addendum.csv`: {f(R["rt_add"],1)} s). Corrigido no REPORT_FOR_REVIEW rev1.\n')
    A('## 4. M08: limiares de $\\hat p$ por OOF interno aninhado (sensibilidade)\n')
    A('Para cada dobra externa (GROUP 5, LOFO 6, externo 1), o modelo C foi reajustado em GroupKFold(5) por instância **dentro do treino externo**, cada ajuste interno com sua própria escolha de C por validação cruzada agrupada; as probabilidades fora da amostra internas dão os quantis de $1-\\hat p$ e $1-|2\\hat p-1|$ nos alvos pré-fixados do protocolo (50, 60, 70, 80, 90, 95, 99 e 100 %). '
      'As probabilidades das gerações de teste são as da execução congelada. Nenhum desfecho de teste entra nos limiares. O gate (iv) original não muda: isto é adendo de sensibilidade.\n')
    x=q9[['scheme','rotulo','cobertura_alvo','coverage','dif_cobertura','risk','sel_brier','rejeitados','falhas_rejeitadas','fail_rejected','successes_rejected','tokens_accepted_mean','tokens_rejected_mean','empates_no_limiar']]
    A('No alvo q90 (todas as regras e quantis em `analysis/m08_oof_sensitivity.csv`; limiares por dobra em `analysis/m08_oof_thresholds.csv`):\n');A(md(x.round(4))+'\n')
    tq=R['m08thr'];A(f'**Empates.** As probabilidades de C são constantes dentro de cada variante × temperatura (as 5 sementes têm os mesmos atributos e tratamento), então muitas gerações têm escores iguais e a cobertura realizada anda em degraus. O treino externo tem entre {tq.distinct_p_train.min()} e {tq.distinct_p_train.max()} valores distintos de $\\hat p$ interno. A coluna `empates_no_limiar` conta gerações de teste com escore exatamente no limiar: {int(r.empates_no_limiar.sum())} em todas as regras e alvos (os limiares são quantis interpolados).\n')
    if R['ext_oof_cov']==1.:A('**Correção de uma interpretação do relatório original.** O §6.5(b) atribuía o "+0,0000" de $1-\\hat p$ no externo (q90 aceita todas as externas) ao limiar calculado com probabilidades in-sample. Com o limiar por OOF interno o q90 continua aceitando as 960 gerações externas (nenhuma tem $1-\\hat p$ acima do limiar). Para esse ponto e essa regra, a explicação original não se sustenta; a constatação não é uma explicação causal alternativa. Corrigido nos rev1; o estado do item (iv) não depende dela.\n')
    A('**Leitura (descritiva).** As coberturas realizadas diferem do alvo e entre as regras, então nenhuma diferença de risco aqui é comparação a cobertura igual nem teste de superioridade; por isso nenhuma inferência é feita e o analisador estatístico não se aplica. '
      f'Comparando cada ponto de D²_LW com o ponto de $1-\\hat p$ (limiar OOF) de cobertura mais próxima, até 0,05 de distância (`analysis/m08_curve_crossing.csv`): {crossing_txt(R)}. As curvas se cruzam: nenhuma regra é superior em todas as coberturas. '
      f'O OOF interno também não aproximou a cobertura realizada da nominal no q90 de $1-\\hat p$ ({R["covdev"]}). As curvas de $1-\\hat p$ com limiar in-sample e com limiar OOF são próximas porque a ordenação é a mesma por construção; mudam só os pontos de corte. '
      'A Figura M-F11 mostra as curvas empíricas completas. Não houve política de contingência executada, logo nenhuma economia é alegada.\n')
    A('A Figura M-F11 mostra, em cada esquema, o risco entre aceitos (taxa de falha) contra a cobertura realizada nos oito alvos, para D²_LW e para as duas regras de $\\hat p$ com limiar OOF interno; a regra $1-\\hat p$ com limiar in-sample da execução congelada aparece em cinza tracejado. Curva mais baixa à mesma cobertura é melhor.\n')
    A('<p align="center">Figura M-F11 - Risco e cobertura com limiares de p̂ por OOF interno</p>\n\n![Risco e cobertura com limiares de p̂ por OOF interno](figures/MF11_m08_oof_sensibilidade.png)\n\nFonte: elaboração própria a partir das tabelas do Passo 02-B.M e do OOF interno recalculado (sem nova inferência).\n')
    A('**Custos e falhas entre rejeitados na execução congelada (q90).** O protocolo pedia taxa de falha entre rejeitados, sucessos rejeitados e custos observados; estavam em `risk_coverage.csv`, mas o relatório não os mostrava:\n');A(md(R['costs'].round(4))+'\n')
    A('## 5. M10: concordância das sinalizações\n')
    sm=R['m10s'];A(f'Escores das variantes de referência recalculados com as mesmas referências do M10 e conferidos contra `sensitivity.csv` (desvio máximo {R["m10dev"]:.2g}). Contagem e taxa de sinalizadas (> q95 da própria referência), Spearman, Jaccard dos positivos e concordância contra a primária:\n')
    A(md(sm.round(4))+'\n')
    A('A concordância global é inflada pelos negativos, que predominam (a primária sinaliza ~7 % das 312 variantes). O Jaccard mede a coincidência das variantes sinalizadas e é bem menor. A referência por média de instância sinaliza 29,17 % com concordância 77,56 %. OAS não tem limiar OOF e fica ND, sem valor inventado. D_LW_loio continua sem calibração da diferença de tamanho da referência (limitação mantida; não muda a conclusão negativa). Matriz completa: `analysis/m10_flag_concordance.csv`.\n')
    A('A Figura M-F12 mostra o índice de Jaccard entre as variantes sinalizadas por cada par de referências (1 = mesmas variantes sinalizadas; 0 = nenhuma em comum).\n')
    A('<p align="center">Figura M-F12 - Jaccard das variantes sinalizadas entre referências</p>\n\n![Jaccard das variantes sinalizadas entre referências](figures/MF12_m10_jaccard.png)\n\nFonte: elaboração própria a partir das referências do M10 recalculadas no Passo 02-B.M (sem nova inferência).\n')
    A('## 6. Correções de redação\n')
    A(f'Aplicadas em `MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md` ({R["n_edits"][0]} alterações) e `MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW_rev1.md` ({R["n_edits"][1]}), cada uma com texto original e proposto completos, tipo e referencial em `REGISTRO_DE_ALTERACOES_rev1.md`: estabilidade numérica ≠ validade preditiva; associação agregada não causal; sem afirmar ausência absoluta de sinal intrafamília; kNN não promovido; κ menor e estável pelos critérios, não "bem condicionada"; F08; M10; M08; erro de digitação de $1-\\hat p$; tempo de 154 s. A distinção AUC agrupada × macro (C em GROUP: 0,7719 × 0,4916; sem F08 0,5833) e a declaração de IC sem ajuste de multiplicidade já constavam do §6.4 original e foram mantidas.\n')
    A('## 7. Integridade e limitações\n');A(md(R['integ'])+'\n')
    A('- Retrospectivo e não confirmatório, como o 02-B.M; nenhum critério, resposta, corpus, modelo ou divisão foi alterado.\n- A sensibilidade do M08 continua sem cobertura igual entre regras; nenhuma superioridade é afirmada.\n- D_LW_loio sem calibração de tamanho; OAS sem limiar (ND).\n')
    return '\n'.join(L)

def run(w,log):
    w=Path(w);A_=w/'analysis';F=w/'figures';A_.mkdir(parents=True,exist_ok=True);R={'utc':M.utc(),'code':(M.sha(Path(K.__file__)),M.sha(Path(__file__)))}
    R['parecer_sha']=M.sha(K.ROOT/K.PARECER);h_rep=M.sha(K.SRC/'MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md');h_rev=M.sha(K.SRC/'MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW.md')
    if h_rep!=K.REPORT_SHA or h_rev!=K.REVIEW_SHA:raise ValueError('relatórios do 02-B.M diferentes dos citados no parecer')
    man0=M.manifest_hashes(K.SRC);pf,go,rd=K.load()
    R['f08'],R['f08chk']=K.f08_recount(pf,rd);M.write_csv(R['f08'],A_/'f08_lofo_style_contract.csv');M.write_csv(R['f08chk'],A_/'f08_recount_checks.csv')
    R['supaud_orig'],R['sup']=K.superseded_audit(K.SRC);M.write_csv(R['supaud_orig'],A_/'superseded_audit_originais.csv')
    t0=time.perf_counter();R['m08'],R['m08thr'],c8=K.m08_nested(pf,go,rd,log);R['rt']=time.perf_counter()-t0
    M.write_csv(R['m08'],A_/'m08_oof_sensitivity.csv');M.write_csv(R['m08thr'],A_/'m08_oof_thresholds.csv')
    jac,R['m10s'],R['m10dev']=K.m10_flags(pf,rd);M.write_csv(jac,A_/'m10_flag_concordance.csv');M.write_csv(R['m10s'],A_/'m10_flag_summary.csv')
    jv=R['m10s'][(R['m10s'].variante!='primária')&R['m10s'].jaccard_vs_primaria.notna()].jaccard_vs_primaria;R['jmin'],R['jmax']=float(jv.min()),float(jv.max())
    R['costs']=K.m08_costs(rd);M.write_csv(R['costs'],A_/'m08_costs_rejected_q90.csv')
    rt0=rd('runtime.csv');rta=rd('runtime_addendum.csv');R['rt_main']=float(rt0.seconds.sum());R['rt_add']=float(rta.seconds.sum())
    figc=figures(F,R['m08'],jac);M.write_csv(figc,A_/'figure_checks.csv')
    R['cross']=crossing(R['m08']);M.write_csv(pd.DataFrame([dict(scheme=s,pares=n,LW_menor=a,p_menor=b,empates=t) for s,(n,a,b,t) in R['cross'].items()]),A_/'m08_curve_crossing.csv')
    q9=R['m08'][R['m08'].quantil_nominal==0.9];dv=lambda s,k:q9[(q9.scheme==s)&(q9.score==k)].dif_cobertura.iloc[0]
    R['covdev']='; '.join(f'{s} {f(dv(s,"fail"),3)} (in-sample) → {f(dv(s,"failoof"),3)} (OOF)' for s in ('GROUP','LOFO'))
    rep,log1=apply((K.SRC/'MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md').read_text(encoding='utf-8'),edits_report(R),'RELATORIO_FINAL')
    (w/'MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md').write_text(rep,encoding='utf-8');rev1=M.sha(w/'MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md')
    rvw,log2=apply((K.SRC/'MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW.md').read_text(encoding='utf-8'),edits_review(R,rev1),'REPORT_FOR_REVIEW')
    (w/'MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW_rev1.md').write_text(rvw,encoding='utf-8');(w/'REGISTRO_DE_ALTERACOES_rev1.md').write_text(changelog_md(log1+log2),encoding='utf-8');R['n_edits']=(len(log1),len(log2))
    R['supaud'],_=K.superseded_audit(K.SRC,[w/'MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md',w/'MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW_rev1.md']);M.write_csv(R['supaud'],A_/'superseded_audit_rev1.csv')
    man1=M.manifest_hashes(K.SRC);R['man_n']=len(man0);R['man_same']=man0==man1
    m08ok=bool(R['m08'].groupby(['scheme','score']).size().eq(len(M.RC_QUANTS)).all() and np.isfinite(R['m08thr'][['thr_fail_oof','thr_err_oof']].to_numpy()).all())
    gtxt=(K.SRC/'analysis'/'gate_scientific.csv').read_text(encoding='utf-8');gate_clean=not R['sup']['gate_cientifico_usa_bootstrap_reajuste'] and not any(n in gtxt for n in R['sup']['fixas'])
    integ=[('[registro] hash do parecer de encerramento',True,R['parecer_sha'][:12]),('[pré-condição; aborta antes se falhar] relatório e REPORT_FOR_REVIEW originais = hashes citados',h_rep==K.REPORT_SHA and h_rev==K.REVIEW_SHA,f'{h_rep[:12]} / {h_rev[:12]}'),
           ('F08: soma dos estratos = sinalizadas; indicador e taxa salvos reproduzidos (6 famílias)',bool(R['f08chk'].ok.all()),f"{int(R['f08chk'].ok.sum())}/{len(R['f08chk'])}"),
           ('rev1: menções ao bootstrap com reajuste usam a versão agrupada, a marcam superada ou descrevem o vazamento',bool(R['supaud'].ok.all()),f"{int(R['supaud'].ok.sum())}/{len(R['supaud'])} (originais: {int(R['supaud_orig'].ok.sum())}/{len(R['supaud_orig'])})"),
           ('gate científico não usa bootstrap com reajuste nem as verificações com ok fixo (texto de gate_scientific.csv)',gate_clean,''),
           ('M08 OOF interno completo e finito em 12 dobras × 8 alvos',m08ok,f"{len(R['m08thr'])} limiares"),
           ('M10: escores recalculados = sensitivity.csv (≤ 1e−9)',R['m10dev']<=K.TOL,f"{R['m10dev']:.2g}"),
           ('figuras: marcas desenhadas = esperadas e > 0 em cada painel',bool(len(figc)==4 and (figc.marcas==figc.esperadas).all() and (figc.marcas>0).all()),f'{len(figc)} painéis'),
           ('[consistência interna; apply() aborta antes se falhar] cada trecho alterado ocorre uma vez no original (exceto links de figura)',all(x['ocorrencias']==1 for x in log1+log2 if x['original']!='](figures/'),f'{len(log1)} + {len(log2)} alterações'),
           ('manifesto da exportação 02bm_v1 idêntico antes/depois',R['man_same'],f'{len(man0)} arquivos'),('torch/transformers não importados',not any(k in sys.modules for k in ('torch','transformers')),'')]
    R['integ']=pd.DataFrame(integ,columns=['verificação','ok','detalhe']);M.write_csv(R['integ'],A_/'integrity_checks.csv')
    (w/'ADENDO_ENCERRAMENTO_02BM.md').write_text(addendum_md(R),encoding='utf-8')
    ok=bool(R['integ'].ok.all());M.atomic_write(w/'STATUS.json',json.dumps(dict(version=K.VERSION,run_id_origem='02bm_v1',status='COMPUTACIONAL_COMPLETO' if ok else 'BLOQUEADO',utc=M.utc(),rev1_sha256=rev1,
                                                                             failed=list(R['integ'][~R['integ'].ok]['verificação'])),indent=1,ensure_ascii=False))
    log(f'encerramento 02-B.M: {int(R["integ"].ok.sum())}/{len(R["integ"])} OK; M08 OOF {R["rt"]:.0f} s');return ok

def main(argv=None):
    ap=argparse.ArgumentParser();ap.add_argument('--workdir',required=True);ap.add_argument('--export',default=None);a=ap.parse_args(argv)
    sys.stdout.reconfigure(encoding='utf-8');w=Path(a.workdir);w.mkdir(parents=True,exist_ok=True);log=M.Log(w/'logs'/'console.log');ok=run(w,log)
    if a.export:man=M.export(w,a.export,log);M.atomic_write(Path(a.export)/'EXPORT_MANIFEST_02BM_rev1.json',json.dumps(dict(version=K.VERSION,run_id_origem='02bm_v1',files=man),indent=1))
    return 0 if ok else 1
if __name__=='__main__':sys.exit(main())
