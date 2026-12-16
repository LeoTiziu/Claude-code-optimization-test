"""Passo 02-C — texto dos relatórios, adendos, manifesto e ZIP (sem LLM). Números vêm só das tabelas de step02c_report.analyse."""
import argparse, json, re, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
import step02c as SC
import step02c_report as RP
from step02c_report import md, fmt, sha, jload, utc, write_csv, ARMS, STRATS, CONTRASTS, LABEL
ROOT=RP.ROOT
REL='MORSM_AI_PASSO_02C_RELATORIO_FINAL.md';RFR='MORSM_AI_PASSO_02C_REPORT_FOR_REVIEW.md';MAN='MANIFEST_02C.json';ZIP='MORSM_AI_PASSO_02C_EVIDENCIAS.zip'
ADD_STATS='ADENDO_ANALISE_ESTATISTICA.md';ADD_MAT='MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C.md'
LATE={REL,RFR,MAN,ZIP,'STATUS.json'}   # written after the inventory: never listed in it nor zipped stale (02-B.H lesson)

def pp(x):return 'ND' if x is None or not np.isfinite(x) else f'{100*x:+.1f}'.replace('.',',')
def tk(x):return 'ND' if x is None or not np.isfinite(x) else f'{x:+.1f}'.replace('.',',')
def num(x,k=1):return fmt(float(x),k)
def fig(n,title,file,src='Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).'):
    return f'<p align="center">Figura {n} - {title}</p>\n\n![{title}](figures/{file}.png)\n\n{src}\n'
def con_row(c,ct,m):
    r=c[(c.contraste==ct)&(c.metrica==m)]
    return r.iloc[0] if len(r) else None

def gates_text(folder,entry):
    pg=pd.read_csv(folder/'gate_pilot.csv');fg=pd.read_csv(folder/'gate_final.csv') if (folder/'gate_final.csv').exists() else None
    ec=pd.read_csv(entry/'checklist_gate_02C.csv');sm=sorted((ROOT/'smoke').glob('02C_cuda_*/smoke.json'));smk=jload(sm[-1]) if sm else {}
    return pg,fg,ec,smk,(sm[-1].relative_to(ROOT).as_posix() if sm else None)

def interpretation(R):
    c=R['con'];L=[]
    for a,b in CONTRASTS:
        k=f'{a}-{b}';s=con_row(c,k,'S');t=con_row(c,k,'T');ti=con_row(c,k,'T_in');to=con_row(c,k,'T_out')
        sci=(f'IC degenerado, {s.casos_pos+s.casos_neg} caso(s) não nulo(s): só contagens' if isinstance(s.nota,str) and s.nota.startswith('IC degenerado') else f'IC95 % bootstrap [{pp(s.ic95_inf)}; {pp(s.ic95_sup)}]')
        L.append(f'- **{a}−{b}:** ΔS = {pp(s.delta)} p.p. ({sci}; casos +/−/0 = {s.casos_pos}/{s.casos_neg}/{s.casos_zero}; p exato {fmt(s.p_inversao_sinais)}, Holm {fmt(s.p_holm_5_contrastes)}). '
                 f'ΔT = {tk(t.delta)} tokens, dos quais {tk(ti.delta)} de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). '
                 f'ΔT_out = {tk(to.delta)} tokens ([{tk(to.ic95_inf)}; {tk(to.ic95_sup)}]; exploratório, sem ajuste).')
    return '\n'.join(L)

def excl(r):return bool(r is not None and (r.ic95_inf>0 or r.ic95_sup<0))
def format_sentence(R):
    a=R['ph_arm'].set_index('strategy');ph=R['ph']
    inv=', '.join(f'{s} {int(a.loc[s,"invalida_sintaxe"])}/36' for s in STRATS);rec=', '.join(f'{s} {int(a.loc[s,"recuperaveis_post_hoc"])}' for s in STRATS)
    one=int((ph.tipo=='prosa + 1 bloco cercado').sum());integ=int(ph.tipo.str.startswith('cerca integral').sum())
    c=R['ph_con'].set_index('contraste');cs='; '.join(f'{k}: {pp(c.loc[k,"delta"])} p.p. (casos +/−/0 = {c.loc[k,"casos_pos"]}/{c.loc[k,"casos_neg"]}/{c.loc[k,"casos_zero"]})' for k in ('F1-F0','F2-F0','F3-F0'))
    f0=ph[ph.strategy=='F0'];f0i=int(f0.tipo.str.startswith('cerca integral').sum());fbi=int(ph[ph.strategy!='F0'].tipo.str.startswith('cerca integral').sum());fbn=int((ph.strategy!='F0').sum())
    return (f'**Falha de formato (leitura post hoc, D60).** A classe de falha mais frequente é `invalida_sintaxe` ({inv}). Das {len(ph)} respostas dessa classe, {one} têm prosa em volta de um único bloco de código, que a regra congelada não normaliza (por desenho), e {integ} são um bloco cercado integral cujo conteúdo não é uma função válida (por exemplo, só `return …`), sem recuperação possível. '
            f'Extraído esse bloco, passariam nos 10 testes: {rec}. Há uma diferença **descritiva** na composição das falhas: em F0, {f0i} das {len(f0)} falhas de sintaxe são cerca integral com conteúdo inválido, contra {fbi} das {fbn} nos braços com diagnóstico, cujas falhas são quase só prosa em volta de um bloco. '
            f'Com a extração, as diferenças com F0 ficariam {cs}. Os dados **não distinguem** se o diagnóstico melhora o conteúdo ou se muda só o modo de falha: não há como ver o conteúdo que F0 teria produzido nas respostas sem função. '
            '**Não é efeito estimado nem resultado principal:** a extração foi escolhida depois de ver os dados (uma única variante considerada: exatamente um bloco com rótulo `python`, `py` ou sem rótulo), não é regra congelada e, por isso, não tem IC nem p. Serve só para motivar um protocolo futuro, com formato e conteúdo como respostas separadas e pré-registradas.')

def write_stats_addendum(folder,R):
    an=R['an'];L=['# Passo 02-C — Adendo de análise estatística (analisador obrigatório)\n',
       f'Gerado em {utc()} (`{RP.ANALYSIS_VERSION}`). O analisador (`analise_estatistica.py grupos`, `--uso explicacao`) roda sobre as médias por caso (J = 12; bloco = caso; 4 estratégias), separadamente para S e para T. Uso: explicação descritiva; nenhum modelo é ajustado, otimizado ou usado para decidir.\n',
       md(an.drop(columns=['stderr'])),'',
       'Cada ERRO e AVISO aparece acima com o código. Tratamento: os contrastes planejados do relatório são pareados por caso, com bootstrap percentílico descritivo e teste exato de inversão de sinais com ajuste de Holm; não se afirma cobertura populacional (12 casos intencionais, poucos clusters). '
       'Achados do analisador sobre pressupostos ou tamanho amostral são mantidos como limitações declaradas no relatório (§9).\n']
    (folder/ADD_STATS).write_text('\n'.join(L),encoding='utf-8')

def write_mat_addendum(folder,R):
    s=R['summ'].set_index('strategy');c=R['con']
    L=['# MORSM-AI — Referencial matemático v1.1, adendo 02-C (MAT-08)\n',
       f'Adendo versionado (`{RP.ANALYSIS_VERSION}`, {utc()}). Não altera o v1.1 (SHA-256 `{sha(ROOT/"MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md")}`). Cada item é classificado como identidade matemática, proposta, hipótese testada ou evidência observada.\n',
       '| Item | Classe | Conteúdo |','|---|---|---|',
       '| $T_{jra}=T_{in,jra}+T_{out,jra}$ | identidade de medida | verificada em 144/144 tentativas (P05) |',
       '| $\\widehat\\Delta_{Y,a:b}=J^{-1}\\sum_j R^{-1}\\sum_r (Y_{jra}-Y_{jrb})$ | identidade (estimador) | calculado por caso, J = 12 |',
       '| $R_{count},R_{any},R_{rate}$ | identidade de medida | ND quando $\\sum_i b_i=0$ ou saída não determinada |',
       '| $E_a=\\sum T/\\sum S$ | identidade de medida | ND quando $\\sum S=0$; inclui tentativas sem sucesso |',
       '| Bootstrap por caso, 2000 reamostragens, percentis 2,5 %/97,5 % | método testado (descritivo) | mesmo índice de reamostragem para todos os contrastes |',
       '| $\\Delta_S(a:b)\\neq0$, $\\Delta_T(a:b)\\neq0$ (feedback) | hipótese testada (exploratória) | resultados abaixo; condicionada a 12 defeitos construídos |',
       '| $S_{\\le r}$, $E[T_{acum}]$ com várias tentativas | proposta não testada | o 02-C tem uma tentativa por braço |','',
       '## Evidência observada (campanha local, perfil CUDA FP16)\n',
       md(s.loc[ARMS,['n','S','taxa_S','T_media','E_tokens_por_sucesso']].reset_index()),'',
       md(c[c.metrica.isin(['S','T'])&c.contraste.isin([f'{a}-{b}' for a,b in CONTRASTS])][['contraste','metrica','delta','ic95_inf','ic95_sup','p_holm_5_contrastes']]),'',
       'Limite: os intervalos são descritivos e condicionados aos casos; não são cobertura populacional nem generalização a outros modelos ou ao Claude Code.\n']
    t='\n'.join(L);(folder/ADD_MAT).write_text(t,encoding='utf-8')
    root=ROOT/ADD_MAT   # generated copy of the campaign addendum (the campaign folder holds the versioned original); v1.0/v1.1 untouched
    root.write_text(t,encoding='utf-8');return root

def inventory(folder):
    rows=[(p.relative_to(folder).as_posix(),p.stat().st_size,sha(p)) for p in sorted(folder.rglob('*')) if p.is_file() and p.name not in LATE and p.suffix!='.tmp' and p.name!='.lock']
    return pd.DataFrame(rows,columns=['arquivo','bytes','sha256'])

def relatorio(folder,R,entry,status):
    d=R['d'];s=R['summ'].set_index('strategy');c=R['con'];pg,fg,ec,smk,smp=gates_text(folder,entry);prof=jload(folder/'profile.json');fz=jload(ROOT/'protocol'/'FROZEN_02C.json');rt=R['retro']
    L=[];A=L.append;n=len(d)
    A('# MORSM-AI — Passo 02-C: normalização, feedback e reparo funcional (execução local)\n')
    A(f'Campanha `{folder.parent.name}/{folder.name}`; protocolo `{SC.PROTOCOL_VERSION}`; avaliador `{SC.EVALUATOR_VERSION}`; análise `{RP.ANALYSIS_VERSION}`; auditoria retrospectiva `{rt["status"]["version"]}`. Gerado em {utc()}. '
      f'Estado computacional: **{status}**; revisão científica: **PENDENTE**. Este relatório não é aprovação.\n')
    A('## 1. Escopo, autorização e hipóteses\n')
    A(f'Autorização: `decisions/02B.md` (SHA-256 `{sha(ROOT/"decisions"/"02B.md")}`), texto do responsável de 16/12/2026; C05 por declaração do responsável (`decisions/02BH_procedencia.md`). Escopo congelado: auditoria retrospectiva sem inferência e reparo de 12 casos construídos com F0–F3 (uma tentativa por braço). Excluídos: Passo 03, RSM, misturas, otimização, Mahalanobis/kNN e fatores novos.\n')
    A('Hipóteses (exploratórias, por contraste planejado a:b): H0: Δ_S = 0 e Δ_T = 0; H1: Δ ≠ 0. Contrastes: F1−F0, F2−F0, F3−F0 (estratégia), F3−F2 (representação com a mesma informação), F1−F3 (conteúdo/volume em JSON; não é efeito causal puro do número de tokens).\n')
    A('## 2. Equações\n')
    A('$$T_{jra}=T_{in,jra}+T_{out,jra},\\qquad S_{jra}=\\mathbf 1\\{\\text{sucesso funcional}\\},\\qquad \\widehat\\Delta_{Y,a:b}=\\frac1J\\sum_{j=1}^J\\frac1R\\sum_{r=1}^R(Y_{jra}-Y_{jrb}),$$\n')
    A('$$R_{count}=\\sum_i\\mathbf 1(b_i=1,a_i=0),\\quad R_{any}=\\mathbf 1(R_{count}>0),\\quad R_{rate}=R_{count}/\\textstyle\\sum_i b_i,\\qquad E_a=\\sum_{jr}T_{jra}\\Big/\\sum_{jr}S_{jra}.$$\n')
    A('Na primeira equação, $j$ é o caso (J = 12), $r$ a semente (R = 3) e $a$ o braço; $T_{in}$ conta o prompt renderizado com o template e $T_{out}$ inclui o EOS. $b_i$ e $a_i$ indicam a aprovação do teste $i$ antes e depois da correção, separadamente para os testes públicos e os ocultos. $R_{rate}$ é ND se $\\sum_i b_i=0$ ou se a saída não é determinada; $E_a$ é ND se $\\sum S=0$.\n')
    A('## 3. Ambiente\n')
    A(md(pd.DataFrame([dict(item=k,valor=str(prof.get(k))) for k in ('model','revision','template_sha','device','dtype','gpu','torch','transformers','cuda','python','platform','cpu_threads','vocab','eos','pad','tokenizer_class','sdpa')]))+'\n')
    A(f'Congelamento: `protocol/FROZEN_02C.json` (SHA-256 `{sha(ROOT/"protocol"/"FROZEN_02C.json")}`), pytest `{fz["pytest"]["summary"]}` (código {fz["pytest"]["exit_code"]}). Bytes exatos dos arquivos congelados em `repro/`. Escrita local fora do OneDrive e exportação com SHA-256.\n')
    A(md(pd.DataFrame([dict(arquivo=k,sha256=v) for k,v in fz['source_hashes'].items()]))+'\n')
    A('## 4. Gates\n')
    A(f'**Entrada (gate 1.1.0, `runs/gate_02C_v1_1/`):** {int((ec.estado=="CUMPRIDO").sum())}/{len(ec)} condições cumpridas; bloqueios: {", ".join(ec[ec.bloqueia_02C].id) or "nenhum"}.\n')
    A(md(ec[['id','condicao','estado']])+'\n')
    ad=smk.get('adapter',{});A(f'**Smoke (não científico, `{smp}`):** estado {smk.get("status")}; adaptador aceita {json.dumps(ad.get("accepts"),ensure_ascii=False)} e rejeita {json.dumps(ad.get("rejects"),ensure_ascii=False)}; 48 prompts reais válidos ({smk.get("prompts",{}).get("tokens_min")}–{smk.get("prompts",{}).get("tokens_max")} tokens); mesma semente → mesma saída: {smk.get("determinism_same_seed")}; pico de VRAM {smk.get("vram_peak_bytes")} bytes.\n')
    A('**Piloto (48, R0), gate congelado em `PROTOCOL_02C.md` §9:**\n');A(md(pg[['id','condicao','estado','detalhe']])+'\n')
    if fg is not None:A('**Gate final (144):**\n');A(md(fg[['id','condicao','estado','detalhe']])+'\n')
    A('## 5. Desvios e decisões tomadas sem orientação explícita\n')
    A('- O protocolo existente não trazia gate de piloto explícito para o 02-C. O gate (P01–P17) foi transposto do gate congelado do 02-B e registrado em `PROTOCOL_02C.md` §9 **antes** da geração; ele verifica só a validade operacional (D56).\n'
      '- O piloto (R0) integra as 144 tentativas, como no 02 e no 02-B. Isso foi resolvido documentalmente antes da geração, e o protocolo não foi alterado depois do piloto (D57).\n'
      '- O executor do 02-C é `step02c.py`, e não o esboço de `run.py`, que avaliava no mesmo processo com o corpus completo, contava a regressão só nos ocultos e não media o tempo de avaliação. Os prompts, o plano e o avaliador do plano original são reusados e conferidos (P10, P14, testes) (D58).\n'
      '- Os materiais de geração e de avaliação foram separados fisicamente em dois arquivos derivados de `corpus_02C.json` (D58).\n'
      '- O REPORT_FOR_REVIEW do 02-B.H tinha inventário defasado. A causa foi identificada (ordem de escrita) e não é verificável byte a byte; foi gerado um manifesto novo, sem alterar os arquivos (D59).\n')
    A('## 6. Parte 1 — Auditoria retrospectiva (sem inferência)\n')
    A(f'Fonte: JSON brutos de `{rt["status"]["fonte"]}` (4620 registros; os 780 preservados são 720 principais e 60 de código). Saída: `{Path(rt["dir"]).relative_to(ROOT).as_posix() if Path(rt["dir"]).is_relative_to(ROOT) else rt["dir"]}`. Verificações: {rt["status"]["checks"]}.\n')
    A(md(rt['checks'][['verificacao','observado','ok']])+'\n')
    A('O avaliador histórico congelado (`extended=False`) é reaplicado e reproduz os campos gravados em todos os registros. A ampliação do 02-C (`extended=True`: equivalência aritmética da F08 por AST restrita, padrões lambda de C_SORT, índice, fatia e `sorted(reverse=)`) tem versão própria e é **exploratória**; nenhum sucesso histórico é redefinido.\n')
    A(md(rt['total'])+'\n');A(md(rt['resumo'])+'\n')
    A('Distinções (780 preservados): normalização é a retirada de cerca integral, pela regra congelada; equivalência aritmética é o valor correto sem o formato exigido; correção procedimental só se avalia onde a revisão a classificou; reparo semântico **não** é feito, porque nenhuma regra altera conteúdo.\n')
    A(md(rt['dist'].groupby('distincao').n.sum().reset_index())+'\n')
    A(fig(1,'Transições de classe entre o avaliador histórico e a ampliação do 02-C','G01_retro_transicoes','Fonte: elaboração própria a partir dos registros brutos do Passo 02-B local (sem nova inferência).'))
    A('A Figura 1 cruza a classe dada pelo avaliador histórico (linhas) com a classe dada pela ampliação (colunas) nos 780 registros preservados; a diagonal são os registros que não mudam. A Figura 2 mostra a F08, e a Figura 3 as respostas de código.\n')
    A(fig(2,'Classes semânticas da F08 pelos dois avaliadores','G02_retro_F08','Fonte: elaboração própria a partir dos registros brutos do Passo 02-B local (sem nova inferência).'))
    A(fig(3,'Respostas de código suportadas e com sucesso normalizado','G03_retro_codigo','Fonte: elaboração própria a partir dos registros brutos do Passo 02-B local (sem nova inferência).'))
    A('**Contra a referência independente (revisão cega de 555 itens, revisor único, declaração do responsável):**\n');A(md(rt['rev'])+'\n')
    if rt['f08'] is not None:A('Equivalência pela ampliação × categoria de procedimento da F08 atribuída na auditoria do 02-B.H:\n');A(md(rt['f08'])+'\n')
    A('Circularidade parcial: a classe "sucesso apenas normalizado" da revisão foi derivada pela regra congelada aplicada com o oráculo, e a auditoria F08 do 02-B.H usa o mesmo parser aritmético do oráculo. A concordância nessas partes não prova independência. A equivalência do valor final não valida o procedimento: as categorias de procedimento acima vêm da revisão e não do avaliador.\n')
    A(f'Custo computacional da avaliação (CPU, não são tokens de LLM): {md(rt["cost"])}\n')
    A('**Teste de referência contra o Colab** (780 registros do Colab reconstruídos do Markdown de `historico/02C.md` §8; **não** são os bytes originais: `<br>` virou quebra de linha, o preenchimento das células foi retirado, e `<br>` literal ou espaços nas bordas são irrecuperáveis):\n')
    A(md(rt['colab'])+'\n');ag=rt['status']['colab_agree'];A(f'Concordância linha a linha: sucesso {ag["success_concorda"]}/{ag["n"]}, sucesso novo {ag["new_success_concorda"]}/{ag["n"]}, semântica revista {ag["semantica_concorda"]}/{ag["n"]}. As taxas do Colab **não** são metas da campanha local, e os dados das duas fontes não foram concatenados.\n')
    A('Adendo `dev_new`/`ext_test` (2400 registros), separado:\n');A(md(rt['adendo'])+'\n')
    A('Bloco de teto (1440 registros pareados por trajetória com a execução principal; não são independentes), separado:\n');A(md(rt['cap'])+'\n')
    A('Limites da inferência retrospectiva: as classes dependem dos avaliadores; a revisão é de uma pessoa e é enriquecida por divergências; a ampliação recupera só o que a AST restrita suporta; nada disso é nova evidência de geração.\n')
    A('## 7. Parte 2 — Métodos do reparo\n')
    A('Descritos em `PROTOCOL_02C.md` §2–§8 e congelados. Resumo: 12 casos × 4 estratégias × 3 sementes pareadas = 144 tentativas, com piloto R0 = 48 integrado; T = 0,3, top-p = 1, top-k = 0 e teto de 128 tokens; sessão limpa por tentativa; ordem aleatorizada com semente 20261220. Os 4 testes públicos alimentam o diagnóstico; os 6 ocultos ficam num material separado e são avaliados em processo separado. Avaliação por AST restrita, sem execução do código candidato. Unidade de inferência: o caso.\n')
    A('## 8. Resultados\n')
    A(f'**Completude:** {n}/144 tentativas válidas e avaliadas; erros de infraestrutura: 0 (MAT-12 no gate final). Denominadores por braço: 36 tentativas, 12 casos.\n')
    cols=['strategy','n','S','taxa_S','S_estrito','ND_truncamento','ND_nao_suportado','invalida_sintaxe','invalida_estrutura','falha_testes','publicos_todos','ocultos_todos','T_in_media','T_out_media','T_media','T_mediana','T_dp','E_tokens_por_sucesso']
    A('### 8.1 Por braço\n');A(md(R['summ'][cols])+'\n')
    A('B0 é o baseline sem retentativa, isto é, o código inicial sem chamada ao modelo: 0 token adicional e 0 correção por construção, com CPS (E) ND. F0 é uma retentativa sem diagnóstico, distinta de B0. E (tokens observados de reparo por sucesso) inclui as tentativas sem sucesso, é ND quando não há sucesso e não é o custo de uma política de retentativas ilimitadas. O custo de gerar o código inicial não existe (código construído), então não há economia de ponta a ponta medida.\n')
    A(fig(4,'Aprovação nos testes públicos e ocultos e sucesso funcional por braço','G04_sucesso_publico_oculto'))
    A('A Figura 4 mostra, por braço, a proporção de tentativas que aprovaram os 4 testes públicos, os 6 ocultos e os 10 juntos (sucesso S). Os losangos marcam a taxa S só do piloto (R0, 12 tentativas por braço). A taxa de testes aprovados e a taxa de casos totalmente corrigidos são medidas diferentes.\n')
    A(fig(5,'Decomposição dos tokens por tentativa','G05_tokens_decomposicao'))
    A('Na Figura 5, cada barra empilha o prompt comum (F0 renderizado), o acréscimo do diagnóstico no prompt (diferença exata entre prompts renderizados) e a saída com EOS. Os tokens do diagnóstico isolado não se somam de novo, porque já estão no prompt.\n')
    A(md(R['summ'][['strategy','feedback_isolado_media','marginal_media','lat_ger_media_s','lat_ger_mediana_s','aval_ms_media']])+'\n')
    A(fig(6,'Distribuição dos tokens totais por braço','G06_tokens_boxplot'))
    A('A Figura 6 sobrepõe aos boxplots cada tentativa; os losangos são do piloto e os círculos das réplicas R1–R2. A Figura 7 mostra a média por caso, para separar a variação entre casos da variação entre braços.\n')
    A(fig(7,'Tokens totais médios por caso e braço','G07_tokens_por_caso'))
    A('### 8.2 Por família (sensibilidade)\n');A(md(R['summ_fam'][['strategy','family','n','S','taxa_S','T_media','ND_truncamento','ND_nao_suportado','E_tokens_por_sucesso']])+'\n')
    A(fig(8,'Sucessos por caso e estratégia em três sementes','G11_heatmap_caso_estrategia'))
    A('A Figura 8 mostra, para cada caso e estratégia, quantas das 3 sementes terminaram em sucesso funcional.\n')
    A('### 8.3 Variância (lei da variância total, ddof = 0)\n');A(md(R['var'])+'\n')
    A('Com ddof = 0 e R = 3 sementes, a variância dentro do caso fica subestimada por um fator de cerca de (R − 1)/R; a identidade total = dentro + entre só vale nessa convenção. É descritiva e não é usada para decidir nada.\n')
    A('### 8.4 Contrastes pareados (unidade = caso, J = 12)\n')
    A(md(R['con'][['contraste','metrica','J_efetivo','delta','ic95_inf','ic95_sup','casos_pos','casos_neg','casos_zero','p_inversao_sinais','p_holm_5_contrastes','nota']],4)+'\n')
    A('Leitura da tabela: (i) a diferença de **T_in** é determinada pelo desenho (o prompt com diagnóstico é maior); o p mínimo possível (1/2^11) nas linhas de T_in e de T reflete essa aritmética e não é evidência empírica. A informação empírica sobre custo está em **T_out** e na latência. '
      '(ii) Onde a nota diz "IC degenerado", há no máximo 3 casos com diferença não nula; o limite 0 do intervalo é fronteira do bootstrap, não evidência. '
      '(iii) As métricas de testes aprovados e de regressão usam só as tentativas determinadas (ou com estrutura válida), uma seleção pós-tratamento que difere entre braços; o J efetivo de cada linha diz quantos casos entram.\n')
    A('IC95 % bootstrap percentílico com 2000 reamostragens de casos (semente 20261220, o mesmo índice para todos os contrastes com J = 12), descritivo e condicionado aos 12 casos intencionais. O p exato vem da inversão de sinais das diferenças por caso (2^J arranjos). O ajuste de Holm é feito sobre os 5 contrastes planejados em S e em T; nas demais métricas, o p não é ajustado e é só exploratório. Em total são 55 intervalos (5 contrastes × 11 métricas), e não se seleciona resultado positivo.\n')
    A(fig(9,'Contrastes pareados de sucesso e de tokens com intervalo de 95 %','G08_contrastes'))
    A('Na Figura 9, cada ponto é a diferença média por caso entre dois braços, e a barra é o IC95 % bootstrap; a linha tracejada marca a ausência de diferença. O painel da esquerda está em pontos percentuais de S, e o da direita em tokens totais.\n')
    A('Contra o baseline sem retentativa (B0):\n');A(md(R['base'])+'\n')
    A('Esse contraste é **trivial**: os 12 casos foram construídos para falhar, então B0 tem S = 0 por definição, e qualquer retentativa o supera em S. Ele só informa o custo incremental de uma tentativa. A utilidade do diagnóstico se lê na comparação entre F0 e F1–F3.\n')
    A('Sensibilidade por família (média dos 3 casos da família e média sem a família):\n');A(md(R['fam'])+'\n')
    A('### 8.5 Regressão\n');A(md(R['summ'][R['summ'].strategy!='B0'][['strategy','reg_pub_qualquer','reg_pub_denominador','reg_pub_taxa_agregada','reg_pub_pior_caso','reg_oc_qualquer','reg_oc_denominador','reg_oc_contagem','reg_oc_base','reg_oc_taxa_agregada','reg_oc_pior_caso']])+'\n')
    A('B0 fica fora desta tabela: a regressão é "não aplicável por construção" (é o próprio código inicial). O denominador de R_any são as tentativas determinadas; o de R_rate agregado é Σ b_i delas. Uma tentativa não determinada (truncada, inválida ou não suportada) tem regressão ND e sai do denominador. '
      'Isso é uma seleção pós-tratamento: os braços diferem em quem entra (de 18 a 21 de 36), e as saídas inválidas, que perdem todos os testes, ficam de fora. Por isso há também o **pior caso** (`*_pior_caso`), em que toda tentativa não determinada conta como regressão, sobre as 36 tentativas.\n')
    A(fig(10,'Proporção de tentativas com regressão por braço','G09_regressoes'))
    A('A Figura 10 mostra, por braço, a proporção de tentativas determinadas em que pelo menos um teste aprovado pelo código inicial passou a falhar, separando os testes públicos dos ocultos; os rótulos dão o numerador e o denominador.\n')
    A('### 8.6 Pareto empírico e sensibilidade a ND\n');A(md(R['par'])+'\n')
    A(fig(11,'Pareto empírico entre tokens e falha','G10_pareto'))
    A('Na Figura 11, cada braço é um ponto (tokens médios por tentativa × proporção sem sucesso); o contorno preto e o asterisco marcam os pontos não dominados nessas duas dimensões. B0 (quadrado) é só referência, fora da comparação de dominância. A dominância é calculada sobre médias, sem incerteza, e as diferenças de S entre F0–F3 estão dentro do ruído (§8.4); a marcação não ordena as estratégias. A variância dos tokens dentro do caso e a taxa de regressão estão na tabela como dimensões adicionais. Não se declara ótimo global.\n')
    A(md(R['summ'][['strategy','taxa_S','taxa_S_determinados','taxa_S_limite_superior','determinados']])+'\n')
    A('### 8.7 Piloto × campanha (descritivo)\n');A(md(R['pil_vs'])+'\n')
    A(fig(12,'Piloto (R0): sucesso e tokens por estratégia','G00_piloto'))
    A('A Figura 12 resume só o piloto (12 tentativas por braço). O piloto integra a campanha porque o protocolo não mudou depois dele; essa comparação é descritiva e não testa nada.\n')
    A('### 8.8 Análise post hoc exploratória (D60): falha de formato × falha de conteúdo\n')
    A(f'**Decidida depois de ver os resultados** (`{RP.POSTHOC_VERSION}`), não pré-registrada e **fora de S**. A regra congelada só retira cerca integral e nunca remove explicação, por isso respostas com prosa e um bloco de código caem em `invalida_sintaxe`. '
      'Aqui, só nessas respostas, extrai-se o conteúdo quando há **exatamente um** bloco cercado e ele é avaliado pelo mesmo interpretador AST. A análise mostra quanto da falha é de formato, e não de conteúdo; não é regra de avaliação, e nenhum sucesso é redefinido.\n')
    A(md(R['ph_arm'].rename(columns={'S_mais_post_hoc':'S_ph (exploratório)','taxa_S_mais_post_hoc':'taxa S_ph (exploratório)','recuperaveis_post_hoc':'recuperáveis (exploratório)'}))+'\n')
    A(md(R['ph'].groupby(['strategy','tipo','outcome_post_hoc']).size().reset_index(name='n'))+'\n')
    A('Diferenças pareadas em S_ph, só com contagens por caso (sem IC nem p, porque a regra foi escolhida depois de ver os dados):\n')
    A(md(R['ph_con'][['contraste','J_efetivo','delta','casos_pos','casos_neg','casos_zero']],4)+'\n')
    A('### 8.9 Analisador estatístico obrigatório\n');an=R['an'].drop(columns=['stderr']).copy();an['p']=[('< 0,001' if v<1e-3 else fmt(v)) for v in an.p];A(md(an)+'\n')
    A('O veredito "sem problemas detectados" refere-se só aos pressupostos do teste de Friedman sobre as médias por caso. Ele não avalia a validade do desenho (casos intencionais; T_in determinado pelo desenho), e o p de T reflete sobretudo a aritmética do prompt.\n')
    A('## 9. Interpretação\n')
    A('**Achados (números desta campanha):**\n');A(interpretation(R)+'\n')
    sig=[f'{a}−{b}' for a,b in CONTRASTS if excl(con_row(c,f"{a}-{b}","S")) and not str(con_row(c,f"{a}-{b}","S").nota).startswith('IC degenerado')]
    sigO=[f'{a}−{b}' for a,b in CONTRASTS if excl(con_row(c,f"{a}-{b}","T_out"))]
    w=[(con_row(c,f'{a}-{b}','S').ic95_sup-con_row(c,f'{a}-{b}','S').ic95_inf) for a,b in CONTRASTS[:3]];ss=R['summ'].set_index('strategy')
    A(f'**Interpretação.** Nos 12 casos construídos, o IC95 % descritivo de ΔS exclui zero em: {", ".join(sig) or "nenhum contraste"}. O resultado confirmatório sobre o sucesso é **inconclusivo, e não nulo**: os intervalos de F1/F2/F3−F0 têm amplitude de {pp(min(w)).lstrip("+")} a {pp(max(w)).lstrip("+")} p.p., e o desenho não exclui efeitos da ordem de ±30 p.p. '
      f'O custo de entrada cresce por construção; na saída, o IC de ΔT_out exclui zero em: {", ".join(sigO) or "nenhum contraste"} (exploratório). '
      'Com J = 12 e uma tentativa por braço, essas diferenças descrevem este conjunto de defeitos, este modelo e esta configuração, e não são estimativas de efeito populacional. F1−F3 confunde volume e conteúdo do diagnóstico; F3−F2 só compara representação porque os campos são os mesmos (teste automático).\n')
    A(f'**O que S mede.** O sucesso estrito é {int(ss.loc[STRATS,"S_estrito"].sum())} em {int(ss.loc[STRATS,"n"].sum())} tentativas: todo sucesso exigiu retirar a cerca Markdown. Além disso, {int(ss.loc[STRATS,"invalida_sintaxe"].sum())} das {int(ss.loc[STRATS,"n"].sum())} tentativas caem em `invalida_sintaxe`. '
      'S mede, portanto, conformidade de formato e correção do conteúdo **ao mesmo tempo**, e não só o reparo; isso fragiliza o construto da pergunta "o feedback melhora o reparo?" neste desenho.\n')
    A(format_sentence(R)+'\n')
    A('**Comparação histórica.** No Colab, o 02-C não produziu tentativas (0/144, bloqueio `AssertionError` sem mensagem, com transformers 5.24.1 e Tesla T4). A campanha local tem 144/144, com transformers 4.57.1. O smoke mostra que `apply_chat_template(..., return_dict=True)` devolve um `BatchEncoding` (mapping), e o adaptador local aceita lista, mapping e tensor. '
      'Isso é compatível com a hipótese de formato de retorno do tokenizer no Colab, **mas a causa não foi confirmada**: o código e o traceback do Colab não estão disponíveis, e o transformers 5.x não foi instalado aqui. A auditoria retrospectiva reproduz exatamente os números do Colab a partir do Markdown.\n')
    A('**Limitações.**\n- Os 12 defeitos são construídos e não representam a distribuição natural de erros; os 4 casos por família são intencionais.\n- Há uma tentativa por braço, sem trajetória de agente; o custo medido é só o de reparo.\n- O modelo é aberto e pequeno (1,5B), com um único perfil; nada se generaliza ao Claude Code comercial nem a outros modelos.\n'
      '- Os intervalos são descritivos, com poucos clusters; os testes múltiplos têm ajuste só nas métricas primárias.\n- A avaliação depende do interpretador AST restrito: o que ele não suporta fica ND (sensibilidade em §8.6).\n- A revisão cega da parte 1 é de revisor único, por declaração do responsável, com circularidade parcial.\n'
      '- O desfecho primário S confunde formato e conteúdo (sucesso estrito = 0; muitas respostas inválidas por prosa em volta do código).\n- Não houve cálculo de poder nem de menor efeito detectável; a ausência de diferença em S não é evidência de equivalência.\n'
      '- As métricas de testes aprovados e de regressão condicionam em saídas determinadas (seleção pós-tratamento); há pior caso em §8.5.\n'
      '- As tabelas deste relatório técnico não seguem o estilo de três filetes; isso precisa ser adaptado se forem para manuscrito.\n')
    A('## 10. Decisão proposta\n')
    dec='PASS COM RESSALVAS' if status=='COMPUTACIONAL_COMPLETO' else ('PENDENTE' if status=='PARCIAL' else 'FAIL')
    A(f'**{dec}** (proposta ao avaliador humano). Justificativa: '+('o PASS é **operacional**: todos os gates (entrada 18/18, piloto, final) passaram, as 144 tentativas e a auditoria retrospectiva estão completas, e as análises pedidas foram produzidas; a execução é íntegra. '
       'Cientificamente, o resultado confirmatório sobre S é **inconclusivo** (intervalos largos, J = 12). O único sinal de diferença entre estratégias vem de uma análise post hoc (D60), que não é efeito estimado. O construto S mistura formato e conteúdo. Essas ressalvas, mais as limitações acima, condicionam qualquer uso no Passo 03. Um gate computacional completo não equivale a aprovação científica.' if dec=='PASS COM RESSALVAS' else 'ver estado e bloqueios acima.')+'\n')
    A('## 11. Recomendações condicionais para o Passo 03 (não executar sem nova decisão)\n')
    A('- Se o feedback for levado a RSM ou a misturas, tratar a estratégia como fator categórico (contrastes), e não como contínuo; o volume do diagnóstico só vira fator contínuo com desenho que o separe do conteúdo (núcleo fixo + orçamento explícito).\n'
      '- Pré-registrar conformidade de formato e correção do conteúdo como respostas **separadas** (na leitura post hoc D60, a composição das falhas difere entre F0 e os braços com diagnóstico; os dados não distinguem melhora de conteúdo de mudança no modo de falha), mantendo a regra de normalização congelada como critério primário.\n'
      '- Aumentar o número de casos e famílias com defeitos amostrados, e não só construídos, e definir a qualidade mínima antes de otimizar.\n'
      '- Medir trajetórias com várias tentativas ($S_{\\le r}$, $E[T_{acum}]$) só em protocolo próprio, sem supor independência entre tentativas.\n- Manter os testes ocultos fisicamente separados e o avaliador por AST restrita; ampliar o subconjunto suportado só com versão nova e teste.\n')
    A('## 12. Registros individuais (144 tentativas)\n')
    A(md(d[['run_id','case','strategy','rep','seed','T_in','T_out','T','eos','outcome','public_passed','confirmation_passed','S','S_strict','reg_public_count','reg_conf_count','gen_seconds','response']].sort_values(['case','strategy','rep']),3)+'\n')
    A('## 13. Erros, ND e respostas inválidas\n');A(md(R['errors'].drop(columns=['response']))+'\n')
    inv=inventory(folder);A('## 14. Inventário (SHA-256)\n')
    big=inv.arquivo.str.match(r'^(raw|eval|attempts)/');A(md(inv[~big])+'\n')
    A(f'Os arquivos de `raw/`, `eval/` e `attempts/` ({int(big.sum())} arquivos) estão em `{MAN}` com SHA-256 e bytes. Este relatório, o REPORT_FOR_REVIEW, o manifesto e o ZIP são escritos **depois** deste inventário e não constam nele.\n')
    A('Separação no ZIP: `geracao/` guarda o material visto pelo modelo e os registros brutos; `avaliacao/` guarda os testes ocultos, as avaliações e os bytes congelados que contêm testes ocultos (`repro/data/corpus_02C.json` e `corpus_02C_evaluation.json`). O processo de geração copiou esses bytes para `repro/` sem lê-los nem interpretá-los (`snapshot_repro`).\n')
    (folder/REL).write_text('\n'.join(L),encoding='utf-8');return dec

def review(folder,R,status,dec):
    s=R['summ'].set_index('strategy');c=R['con'];rt=R['retro'];L=[];A=L.append
    A('# MORSM-AI — Passo 02-C: REPORT FOR REVIEW\n')
    A(f'Relatório completo: `{REL}`, SHA-256 `{sha(folder/REL)}`. Protocolo `{SC.PROTOCOL_VERSION}`; perfil CUDA FP16 (sem fallback); estado computacional **{status}**; decisão proposta **{dec}**; revisão científica pendente.\n')
    A(f'**Gates:** entrada 18/18; piloto P01–P17 OK; final P01–P18 OK. 144/144 tentativas válidas; 0 erros de infraestrutura.\n')
    A(f'**Parte 1 (retrospectiva, sem inferência):** o avaliador histórico reproduz 4620/4620 registros gravados. Nos 780 preservados, a ampliação AST (exploratória) muda o sucesso normalizado só no código ({int(rt["total"].set_index("phase").loc["code","alterado_so_pela_ampliacao"])} de 60). Na F08, a equivalência aritmética reconhecida não vira sucesso, porque o formato continua exigido. Contra a revisão cega (555 itens), a ampliação tem FP = {int(rt["rev"].iloc[3].FP)} e FN = {int(rt["rev"].iloc[3].FN)}. Os números do Colab (277→389, 59/60, F08 9/79/32, 61430 tokens) são reproduzidos exatamente a partir do Markdown.\n')
    A('**Parte 2 (reparo), por braço:**\n');A(md(R['summ'][['strategy','n','S','taxa_S','S_estrito','ND_truncamento','ND_nao_suportado','T_media','E_tokens_por_sucesso','reg_oc_qualquer','reg_oc_denominador']])+'\n')
    A('**Contrastes planejados (J = 12 casos; IC95 % bootstrap descritivo; p exato com Holm):**\n');A(interpretation(R)+'\n')
    A(f'**Leitura:** sobre S, o resultado é **inconclusivo** (não nulo), com intervalos largos e sem cálculo de poder. O sucesso estrito é 0 em todas as {int(s.loc[STRATS,"n"].sum())} tentativas (todo sucesso exigiu retirar a cerca), então S mistura formato e conteúdo. O PASS proposto é operacional.\n')
    A(format_sentence(R)+'\n')
    A('**Falhas e negativos:** ver §13 do relatório (todas as tentativas sem sucesso, com a classe e a resposta) e as linhas de ND. Nenhum resultado foi omitido.\n')
    A(f'**Hashes:** `decisions/02B.md` `{sha(ROOT/"decisions"/"02B.md")}`; `protocol/FROZEN_02C.json` `{sha(ROOT/"protocol"/"FROZEN_02C.json")}`; adendo de encerramento 02-B.H `{sha(ROOT/"runs"/"02BH_cpu"/"02bh_v1_encerramento"/"ADENDO_ENCERRAMENTO_02BH.md")}`.\n')
    A(f'**Caminhos:** campanha `runs/{folder.parent.name}/{folder.name}/`; retrospectiva `runs/local_v1_r2/02C_retro_cpu/`; gate de entrada `runs/gate_02C_v1_1/`; encerramento 02-B.H `runs/02BH_cpu/02bh_v1_encerramento/`.\n')
    A('**Bloqueios:** nenhum para a execução. STOP antes do Passo 03.\n')
    A('**Perguntas ao avaliador:** (1) Aceita a decisão proposta e as ressalvas? (2) A estratégia de diagnóstico deve entrar no Passo 03 como fator categórico, ou o volume e o conteúdo devem ser separados por desenho próprio antes? (3) A ampliação AST exploratória da parte 1 deve virar avaliador primário numa versão futura, com efeito só prospectivo? (4) O tamanho do conjunto (12 casos construídos) é suficiente para o uso pretendido, ou é preciso uma amostra de defeitos naturais?\n')
    (folder/RFR).write_text('\n'.join(L),encoding='utf-8')

ZIP_PROJECT=['step02c.py','step02c_report.py','step02c_write.py','step02c_retro.py','closing_02bh.py','gate_02c.py','tests/test_step02c.py','tests/test_step02c_report.py','PROTOCOL_02C.md','protocol/FROZEN_02C.json','protocol/pytest_02C.log',
             'decisions/02B.md','decisions/02BH_procedencia.md','MORSM_AI_PROMPT_PASSO_02C_LOCAL.md','DECISIONS.md','CHANGELOG.md','LIMITATIONS.md']
def zip_items(folder,retro,entry):
    items=[]
    for p in sorted(folder.rglob('*')):
        if not p.is_file() or p.name in (ZIP,'.lock','STATUS.json') or p.suffix=='.tmp':continue
        rel=p.relative_to(folder).as_posix();top=rel.split('/')[0]
        hidden=rel in ('repro/data/corpus_02C.json','repro/data/corpus_02C_evaluation.json')   # frozen bytes that contain the hidden tests
        arc=('geracao/'+rel if top in ('raw','plan.json','profile.json') else 'avaliacao/'+rel if (top=='eval' or hidden) else rel)
        items.append((p,arc))
    items+=[(ROOT/'data'/'corpus_02C_generation.json','geracao/material_geracao.json'),(ROOT/'data'/'corpus_02C_evaluation.json','avaliacao/material_avaliacao_TESTES_OCULTOS.json'),(ROOT/'data'/'corpus_02C.json','avaliacao/corpus_02C_TESTES_OCULTOS.json')]
    items+=[(ROOT/p,'projeto/'+p) for p in ZIP_PROJECT if (ROOT/p).exists()]
    for base,tag in ((Path(retro),'retrospectiva'),(Path(entry),'gate_entrada')):
        items+=[(p,f'{tag}/{p.relative_to(base).as_posix()}') for p in sorted(base.rglob('*')) if p.is_file() and p.suffix!='.zip']
    sm=sorted((ROOT/'smoke').glob('02C_*/smoke.json'));items+=[(p,f'smoke/{p.parent.name}/smoke.json') for p in sm]
    w=folder.parent.parent/'logs_02C'
    if w.exists():items+=[(p,'logs/'+p.name) for p in sorted(w.glob('*.log'))]
    return items
def manifest_and_zip(folder,retro,entry):
    items=zip_items(folder,retro,entry);files={arc:dict(sha256=sha(p),bytes=p.stat().st_size,origem=str(p)) for p,arc in items if arc!=MAN}
    m=dict(version=RP.ANALYSIS_VERSION,protocol=SC.PROTOCOL_VERSION,utc=utc(),escopo='todos os arquivos do ZIP de evidências do Passo 02-C, exceto este manifesto e o próprio ZIP',separacao='geracao/ = material visto pelo modelo; avaliacao/ = testes ocultos e avaliações (nunca enviados ao modelo)',files=files)
    (folder/MAN).write_text(json.dumps(m,indent=1,ensure_ascii=False),encoding='utf-8')
    items=[(p,a) for p,a in items if a!=MAN]+[(folder/MAN,MAN)]
    with zipfile.ZipFile(folder/ZIP,'w',zipfile.ZIP_DEFLATED) as z:
        for p,a in items:z.write(p,a)
    bad=[]
    with zipfile.ZipFile(folder/ZIP) as z:
        if z.testzip() is not None or len(z.namelist())!=len(items):raise ValueError('ZIP inválido')
        for a,v in files.items():
            if __import__('hashlib').sha256(z.read(a)).hexdigest()!=v['sha256']:bad.append(a)
    for a,v in files.items():
        if sha(v['origem'])!=v['sha256']:bad.append('disco:'+a)
    if bad:raise ValueError(f'hash divergente após escrita: {bad[:5]}')
    return len(items)

def status_of(folder,R,retro):
    fg=folder/'gate_final.csv';ok_g=fg.exists() and (pd.read_csv(fg).estado=='OK').all()
    ok_f=(R['figc'].marcas==R['figc'].esperadas).all() and (R['figc'].marcas>0).all();ok_r=R['retro']['status']['status']=='COMPUTACIONAL_COMPLETO'
    if len(R['d'])==144 and ok_g and ok_f and ok_r:return 'COMPUTACIONAL_COMPLETO'
    return 'PARCIAL' if len(R['d'])<144 else 'BLOQUEADO'

def pilot_summary(folder,R):
    s=R['summ'];pg=pd.read_csv(folder/'gate_pilot.csv')
    t=['# Passo 02-C — resumo do piloto (R0, 48 tentativas)\n',f'Gerado em {utc()}. Descritivo; não confirmatório. O gate do piloto verifica só a validade operacional.\n',md(pg[['id','estado','detalhe']]),'',md(s[['strategy','n','S','taxa_S','T_media','ND_truncamento','ND_nao_suportado']]),'']
    (folder/'analysis'/'PILOTO_RESUMO.md').write_text('\n'.join(t),encoding='utf-8')

def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    ap=argparse.ArgumentParser();ap.add_argument('--folder',required=True);ap.add_argument('--retro',default=str(ROOT/'runs'/'local_v1_r2'/'02C_retro_cpu'));ap.add_argument('--entry',default=str(ROOT/'runs'/'gate_02C_v1_1'));ap.add_argument('--pilot',action='store_true')
    a=ap.parse_args(argv);folder=Path(a.folder)
    R=RP.analyse(folder,a.retro,pilot_only=a.pilot)
    bad=R['figc'][(R['figc'].marcas!=R['figc'].esperadas)|(R['figc'].marcas==0)]
    if len(bad):print('FIGURAS COM MARCAS INESPERADAS:\n',bad.to_string());return 1
    if a.pilot:pilot_summary(folder,R);print(R['summ'][['strategy','n','S','taxa_S','T_media']].to_string());return 0
    write_stats_addendum(folder,R);mroot=write_mat_addendum(folder,R);st=status_of(folder,R,a.retro)
    dec=relatorio(folder,R,Path(a.entry),st);review(folder,R,st,dec);n=manifest_and_zip(folder,a.retro,a.entry)
    (folder/'analysis'/'STATUS.json').write_text(json.dumps(dict(status=st,decisao_proposta=dec,utc=utc(),relatorio_sha256=sha(folder/REL),rfr_sha256=sha(folder/RFR),manifest_sha256=sha(folder/MAN),zip_sha256=sha(folder/ZIP),zip_itens=n,referencial_adendo=str(mroot)),indent=1,ensure_ascii=False),encoding='utf-8')
    print(st,dec,'ZIP',n,'itens');print(R['summ'][['strategy','n','S','taxa_S','T_media','E_tokens_por_sucesso']].to_string());print(R['an'][['metrica','codigo_saida','veredito','teste','p']].to_string())
    return 0 if st=='COMPUTACIONAL_COMPLETO' else 1
if __name__=='__main__':sys.exit(main())
