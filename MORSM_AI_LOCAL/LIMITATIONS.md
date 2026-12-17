# Limitações conhecidas (Passo 01)

- **Corpus reconstruído.** `data/corpus_01.json` foi extraído do relatório Markdown histórico, não do JSON bruto do notebook; a seção 10 do relatório compara textos, alvos e IDs com as tabelas históricas.
- **Equivalência semântica pendente.** As traduções PT/EN e as variantes concise/detailed não tiveram revisão humana (`human_review_pending`); diferenças de comprimento não implicam equivalência de conteúdo.
- **Amostra pequena e não aleatória.** 12 famílias (tokenização) e 6 famílias (teacher forcing) escolhidas por desenho; intervalos bootstrap são descritivos, não inferência populacional; nenhum teste de hipótese.
- **Alvos curtos.** As referências têm de 1 a 7 tokens; a CE é dominada pela primeira posição, onde o modelo prefere aberturas como "Sure"/"```". Teacher forcing mede previsibilidade de uma continuação fixa, não qualidade nem sucesso funcional.
- **Suporte do Hcond plug-in.** Em textos curtos, muitos contextos ocorrem uma única vez; Hcond ≈ 0 reflete suporte, não previsibilidade. H0 cresce com N por construção.
- **Hardware diferente do Colab.** GPU local (RTX 5070 Laptop, FP16) versus Tesla T4: kernels diferentes geram diferenças numéricas pequenas em logits; reprodutibilidade bit a bit entre hardware não é prometida.
- **Controles sintéticos.** Sequências de símbolos não são linguagem; servem só para validar estimadores (H0 invariante à ordem; Hcond sensível).
- **Manifesto de misturas.** Apenas instrumentação: B = 0, proporções indefinidas; contagens stand-alone não equivalem a tokens renderizados.
- **01-B — fatorial sem réplica.** Uma geração gulosa por célula e 4 famílias: não há erro puro nem inferência confirmatória; efeitos são descritivos e heterogêneos.
- **01-B — avaliador conservador.** Respostas com texto extra ou fora do formato exato recebem ND (não há busca de substrings); a taxa de sucesso é apresentada como limite inferior e como taxa entre semânticas conhecidas.
- **01-B — simulação.** As verdades são populacionais; o vencedor de RMSE depende de N, K e estrutura e não define estimador universal para textos reais curtos.
- **Determinismo de GPU.** Não foi forçado `torch.use_deterministic_algorithms`; uma passagem por probe; repetição local pode diferir no último dígito.

## Passo 02 (limitações adicionais)
- 6 famílias, 12 prefixos e 10 sementes por célula: variabilidade condicional de geração, sem inferência para tarefas novas; os intervalos de contraste refletem só as sementes.
- O efeito de estilo inclui a redação do prompt (comprimento e conteúdo), não só o comprimento; F10 concise é condicional sem premissa e F01C é uma condição corrigida.
- O diagnóstico estático são 12 vetores de logits transformados 36 vezes (432 linhas dependentes); H(T) vale no suporte mapeado fixo e não se estende às mudanças de suporte por filtros.
- O teto de 48 tokens censura T_out; o greedy cap 96 só limita inferiormente o comprimento latente dos que continuam truncados; greedy repetido não mede erro estocástico.
- O avaliador é conservador e restrito ao formato exigido: respostas corretas com texto extra são ND (não erro); F08 só aceita `sqrt(n)` (ou número equivalente fora do formato, sem sucesso); o sucesso normalizado remove apenas um envoltório integral de código.
- O top-p da biblioteca ordena em float32 sem desempate estável; casos de fronteira são sinalizados por `tie_variant`, não removidos.
- As características de trajetória (H médio, S_sample) são pós-geração; AUC e LOFO são descritivos e não indicam generalização.
- A reprodutibilidade por semente é verificada só no mesmo perfil; sem promessa bit a bit entre versões ou hardware. Tempos incluem o aquecimento da GPU na primeira corrida.

## Passo 02-B
- 6 famílias de desenvolvimento (9 instâncias) e 4 externas (6): o intervalo de predição entre famílias tem 4 e 2 graus de liberdade e é amplo por construção; as famílias externas reutilizam tipos de saída e avaliador.
- Instâncias, famílias externas e oráculos escritos pelo mesmo autor do avaliador primário: independência de código, não de pessoa. Contratos (F01C, F10, F08) e exemplos ND ainda precisam de revisão humana.
- O estilo binário mistura redação, comprimento e contrato; o fatorial não separa comprimento, conteúdo informativo e formato. Nenhuma afirmação causal sobre "clareza".
- Contraste de código: 60 execuções em 3 funções; só descreve.
- Os intervalos de bootstrap são condicionais às famílias escolhidas; sementes são réplicas de geração, não diversidade de tarefas.
- Top-k não foi testado; k = 0 é categoria desativada.
- O teto 192 é uma escolha de grade (2 × 96); execuções ainda truncadas a 192 permanecem censuradas.
- Reprodutibilidade por semente só no mesmo perfil de hardware e versões; sem promessa bit a bit.
- Os limiares do critério de utilidade preditiva são convenção do projeto.

## Passo 02-B.M
- Reanálise retrospectiva: as famílias externas já tinham sido vistas no 02-B; nada é confirmação externa independente.
- Seis famílias de desenvolvimento e quatro externas; os intervalos bootstrap condicionam às famílias observadas. O bootstrap com reajuste do pipeline cobre só GROUP, resposta primária, C e D_LW (B = 100).
- Limiares de atipicidade são quantis empíricos de referências de 172–216 variantes, sem cobertura formal nem equivalência com cartas de controle.
- Atributos pré-geração de um único modelo, precisão e template; obtê-los em uso futuro exige prefill (custo não medido).
- O M08 é retrospectivo: mede casos aceitos e rejeitados, não o resultado de estratégias alternativas.
- Correções do parecer do 02-B pendentes (arquivo do parecer ausente).
- Atualização (encerramento): o parecer do 02-B foi recuperado e aplicado (`02B-addendum-1.0.0`); permanece pendente só a revisão humana cega.

## Encerramento 02-B / 02-B.M
- Revisão humana cega de F08/F01C/F10 e ND não realizada (pacote pronto); bloqueia o 02-C até ser feita ou aceita explicitamente.
- Bytes do `run.py` congelado no 02-B não preservados (D44): a afirmação de que só a exportação mudou não é verificável byte a byte.
- A sensibilidade do M08 continua com coberturas diferentes entre regras: comparação apenas descritiva.
- D_LW_loio sem calibração do tamanho da referência; OAS sem limiar (ND).
## Passo 02-B.H
- Procedência da revisão cega não informada (revisor, método, assistência de IA, independência); a concordância de 346/346 com o oráculo nos itens de divergência não prova independência.
- Amostra enriquecida (346 de 555 são divergências de F08): nenhuma taxa de concordância estima a campanha.
- O detector de procedimento da F08 reconhece só formas previstas (4 respostas ficam em "outros"); foi calibrado depois de ver resultados (D55).

## Passo 02-C
- C05 encerrado por declaração do responsável (revisor único, sem identificador); a independência não foi verificada pelo software.
- 12 defeitos construídos (4 famílias × 3), uma tentativa por braço: não é distribuição natural de erros nem trajetória de agente; custo medido é só de reparo.
- Intervalos bootstrap descritivos com J = 12 casos intencionais; ajuste de Holm só em S e T sobre os 5 contrastes planejados.
- Avaliação limitada ao interpretador AST restrito: expressões fora do subconjunto ficam ND.
- A causa do `AssertionError` do Colab (transformers 5.24.1) não foi confirmada; só é compatível com a hipótese de formato de retorno do tokenizer.
- Divergência de SHA-256 do REPORT_FOR_REVIEW do 02-B.H não verificável byte a byte (D59).
- Errata `02C-errata-1.0.0` (H01–H09): o desfecho primário `S` do 02-C acopla conformidade de formato e correção algorítmica (`S_estrito = 0/144`; 45/55 falhas de sintaxe são prosa ao redor de 1 bloco), e os contrastes em `S` permanecem inconclusivos sem cálculo de poder; a leitura post hoc D60 (`CPS_ph` exploratório `-16,9%` em `F2` vs `F0`) não é evidência confirmatória e motiva apenas o desenho prospectivo `02-C.1` em tarefas novas.

## Passo 02-C.1 (planejamento congelado — sem inferência executada)
- Os 48 casos do `corpus_02C1.json` são defeitos construídos inéditos (não defeitos naturais gerados por LLM); coleta de defeitos naturais permanece como bloco opcional dependente de autorização futura.
- A simulação determinística de poder (`step02c1_power.py`) mostra que, pela identidade física `CPS_F2/CPS_F0 = (T_F2/T_F0)/(S_F2/S_F0)` (`T_F2/T_F0 ≈ 1,383`, *break-even* `ΔS ≈ +15,3 p.p.` em `p0 = 0,40`), a incerteza relativa da razão de somas `CPS_reparo` em `J = 48` permanece larga (`±22%` a `±29%`); o desenho tem alto poder em `S_funcional` (`±10,6 p.p.`), mas poder limitado para pequenas reduções de `CPS`.
- A promoção prospectiva de `extended=True` no interpretador AST apoia-se na validação 02-B.H (amostra enriquecida por divergências, revisor único por declaração C05) e não constitui garantia universal; o avaliador histórico continua sendo reportado em paralelo.
- `F1−F3` continua confundindo volume de tokens e informação adicional (4 testes vs. 1 contraexemplo); não identifica efeito causal puro de comprimento.
- Telemetria elétrica/energia e custo monetário equivalente de API são `ND` na execução local.

## Escopo MORSM-AI v2 e Passo 02-C.1 v2 (`02C1-local-1.1.0`, congelado sem inferência)
- Os 72 casos de `corpus_02C1_v2.json` são defeitos construídos inéditos em 12 famílias (não defeitos naturais gerados por LLM); coleta de defeitos naturais permanece como bloco opcional dependente de autorização futura.
- Os proxies de redundância incluídos em `step02c1_report_v2.py` (`out_trigram_repeat_ratio`, `out_prose_char_ratio`, `fb_overhead_ratio`) são **descritivos exploratórios (Fase 1)** e não constituem `RI_validada`; validação causal exige ablação pareada controlada (Subestudo 03-R proposto) e nunca deve penalizar repetições necessárias à segurança/robustez.
- Mesmo com calibração marginal exata e `J = 72, R = 3`, a confirmação estrita de redução `≥ 10%` em `CPS_reparo` (`IC95%_sup ≤ −10%`) tem poder baixo (`10,1%` em `ΔS = +25 p.p.`, semi-largura `±16,0%`); por isso, `CPS_reparo` entra como desfecho secundário econômico no 02-C.1 v2, e a meta de `−10%` atua apenas como referência prospectiva.
- A cobertura empírica do IC95% bootstrap percentílico por caso nas fronteiras em `J = 72` situou-se em `93,9%–94,3%` (erro Tipo I unilateral `2,8%–3,2%`, ligeiramente acima do nominal `2,5%` por natureza discreta/finita do bootstrap percentílico), devendo ser relatada junto ao p-valor pareado de permutação.

## Passo 02-C.1 v2 — Execução concluída (`02C1-local-1.1.0`, `864/864`, CUDA FP16)
- **Resultado negativo genuíno no modelo local único:** sob `Qwen2.5-Coder-1.5B-Instruct` (CUDA FP16) e a restrição estrutural de `return` único (`02C1-eval-1.0.0`), todos os braços com feedback (`F1`, `F2`, `F3`) apresentaram taxa funcional inferior a `F0` (`F2 − F0 = −13,43 p.p.`, `INFERIORIDADE_FUNCIONAL_F2_VS_F0`); o achado não deve ser generalizado automaticamente para modelos maiores, outros contratos AST ou trajetórias multi-tentativa (`K > 1`).
- **Dependência intra-família empírica:** o `ICC(1)` ANOVA por braço em `S_funcional` foi de `0,37` a `0,56` (`η²`: `0,45–0,61`) e o `ICC(1)` das diferenças pareadas `F2 − F0` foi `0,136` (`DEFF = 1,68`), alargando o IC95% em `~1,27×`; no nível de 12 famílias, `F2 − F0` tem `p_exato = 0,0488`, mas `p_Holm_fam(5) = 0,2441`.
- **Viés de seleção e piso basal em `out_prose_char_ratio` (M02):** no módulo congelado `step02c1_report_v2.py`, delimitadores Markdown em `full_fence` geram piso basal `~0,20` e respostas não extraíveis (`39` em `F2` vs. `10` em `F0`) ficam `NaN` (excluídas da média). Todos os proxies de redundância permanecem **estritamente exploratórios (Fase 1)** e não constituem `RI_validada`.
- **Denominador congelado de regressão oculta (M03):** `reg_oc_den` inclui tentativas determinadas com `reg_conf_base = 0` (regressão impossível) e `reg_oc_pior_caso` conta indeterminadas com `base = 0` como regressão; as taxas condicionadas a casos em risco (`base > 0`) são reportadas em paralelo na Seção `2.1` do relatório final.
- **Limitações operacionais herdadas do código congelado v1 (`step02c1_report.py`):** o CSV `contrastes_pareados.csv` rotula `T` com a mesma nota de `T_in` e rotula `CPS_reparo_relativo` como `economica_primaria` (herança v1); ambas as ressalvas estão explicitadas no relatório final sem alterar código congelado.
