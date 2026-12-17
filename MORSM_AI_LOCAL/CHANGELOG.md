# CHANGELOG

## 02C1-v2-errata-1.0.0 — Encerramento científico do 02-C.1 v2 e reconciliações (16/12/2026, sem LLM)
- `decisions/02C1_encerramento.md` e `DECISIONS.md` (`D73`, `D74`): registro literal da decisão humana de encerrar cientificamente o Passo 02-C.1 v2 como resultado negativo aceito com ressalvas (`INFERIORIDADE_FUNCIONAL_F2_VS_F0`, sem generalização indevida) e iniciar preparação sem LLM do Subestudo `03-R` antes da RSM.
- `MORSM_AI_ERRATA_02C1_V2_v1_0.md` e `runs/local_v1_r2/02C1_audit_retro_cpu/`: reconciliação aditiva dos 10 pontos do §2.3 (acoplamento estrutural, `S_contrato`, `cap=128`, `out_prose_char_ratio`, auditoria retrospectiva de discriminação de testes ocultos por 35 mutantes, orçamento `170.088` campanha + `156` smoke = `170.244` tokens, tempo `10,12 min` GPU vs `27m01s` parede, rótulos herdados `T`/`CPS`, generalização/proveniência adversarial e SHA-256), preservando 100% dos artefatos congelados.

## 02C1-local-1.1.0 (execução completa — GPU CUDA FP16, 864/864, revisão adversarial concluída; 16/12/2026)
- `decisions/02C1.md` e `DECISIONS.md` (`D72`): autorização humana literal do Passo 02-C.1 v2 (`aeebdc1b...`) + aprovação literal (`sim`) da emenda técnica D72 (1 linha funcional `offline=True` → `local_only=True` em `step02c1_v2.py` + plumbing `amend1` + 1 teste de assinatura em `tests/test_step02c1_v2.py`; `265 passed` nas 8 suítes sem LLM).
- `protocol/FROZEN_02C1_v2_amend1.json` (`aa840db4...`, preservando `FROZEN_02C1_v2.json` `aeebdc1b...` intacto).
- `smoke/02C1_v2_cuda_20261216/smoke.json`: smoke isolado em GPU RTX 5070 Laptop (`status = ok`, `288/288` prompts válidos, `determinism_same_seed = true`, `filter_delta = 1.075e-6`).
- Campanha completa em perfil único `cuda` / `torch.float16` (`runs/local_v1_r2/02C1_cuda/`): piloto R0 (`288/288`, `gate_pilot` `G01–G08 = OK`) integrado sem alterações + restante R1–R2 (`576/576`, `gate_final` `G01–G08 = OK`, `864/864` válidas, `0` retries, `0` falhas de infra, `0` vazamentos, `170.088` tokens, `10,12 min` GPU, sem fallback CPU).
- `step02c1_v2_write.py` (pós-análise fora do congelamento): análise congelada (`step02c1_report_v2`), sensibilidade por cluster de família (`G = 12`, bootstrap + inversão exata `2^12`, LOFO, variância 3 níveis + `ICC(1)` ANOVA por braço e nas diferenças pareadas), desfechos secundários adicionais (`S_hist_ext0`, regressões públicas, latência, entropias), 6 figuras PNG+SVG (`G01–G06`), `MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md`, `MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md`, `REVISAO_ADVERSARIAL_02C1_V2.md`, `MANIFEST_02C1_V2.json` e `MORSM_AI_PASSO_02C1_V2_EVIDENCIAS.zip` (`2.654` membros verificados).
- Veredito primário congelado (`F2 − F0` em `S_funcional`): **`INFERIORIDADE_FUNCIONAL_F2_VS_F0`** (`−13,43 p.p.`, `IC95% caso [−21,76; −4,63]`, `p = 0,0040`, `p_Holm = 0,0200`; cluster família `[−24,54; −2,78]`, `p_exato = 0,0488`, `p_Holm_fam = 0,2441`). **STOP mantido antes do Passo 03 (RSM).**

## 02C1-local-1.1.0 / Escopo MORSM-AI v2 — Reajuste científico, simulador auditado e executor completo (16/12/2026, sem LLM)
- decisions/ESCOPO_V2.md, MORSM_AI_REFERENCIAL_MATEMATICO_v2_0_ADENDO_ESCOPO.md e MATRIZ_RASTREABILIDADE_V2.csv: ampliação prospectiva do escopo para qualidade funcional, confiabilidade, eficiência informacional, recursos, redundância informacional (em fases) e retrabalho, preservando o histórico 01–02-C.
- build_corpus_02c1_v2.py e data/corpus_02C1_v2*.json: corpus ampliado genuíno J = 72 (12 famílias x 6 defeitos, +4 famílias inéditas) + 12 dev separados + separação física generation/evaluation.
- step02c1_power_v2.py e runs/planning_02C1_v2_cpu/: simulador auditado (51 cenários, n_sim=2000, calibração marginal Gauss-Hermite, MCSE, cobertura IC95%, fronteiras erro Tipo I, figuras P01–P03 PNG+SVG e orçamento com smoke/retries).
- step02c1_v2.py, step02c1_report_v2.py, tests/test_step02c1_v2.py: loop completo engine.Backend testado por mocks, fallback GPU->CPU isolado, objetivo primário superioridade funcional F2-F0, proxies descritivos exploratórios de redundância; 264 passed nas 8 suítes.
- PROTOCOL_02C1_v2.md, protocol/FROZEN_02C1_v2.json (aeebdc1b...), MORSM_AI_GATE_ENTRADA_02C1_v2.md (AGUARDANDO APROVAÇÃO HUMANA), DESENHO_PRELIMINAR_03_v2.md e MORSM_AI_RELATORIO_ESCOPO_V2_E_PLANEJAMENTO_02C1.md.

## 02C1-local-1.0.0 — Preparação prospectiva 02-C.1 e desenho preliminar 03 (16/12/2026, sem LLM)
- build_corpus_02c1.py e data/corpus_02C1*.json: 48 casos novos (8 famílias x 6 defeitos) + 8 dev separados + separação física generation/evaluation (0% sobreposição com 02-C).
- step02c1_power.py e runs/planning_02C1_cpu/: simulação determinística de poder/precisão (34 cenários), tabela de orçamento e figuras P01/P02 (PNG+SVG).
- step02c1_eval.py, step02c1.py, step02c1_report.py, tests/test_step02c1.py (24 testes sem LLM, 0 warnings): extrator seguro extract_controlled_v1, respostas separadas, travamento de gate humano (decisions/02C1.md).
- PROTOCOL_02C1.md, protocol/FROZEN_02C1.json (SHA-256 16ef1fd9...), MORSM_AI_GATE_ENTRADA_02C1.md (AGUARDANDO APROVAÇÃO HUMANA), DESENHO_PRELIMINAR_03.md e MORSM_AI_RELATORIO_REAJUSTE_02C1.md.

## 02C-errata-1.0.0 — Encerramento 02-C, errata documental H01–H09 e transferência (16/12/2026)
- decisions/02C.md: registrada literalmente a aprovação humana de encerramento do Passo 02-C (PASS COM RESSALVAS), autorizando correções documentais aditivas, commit Git local seletivo, elaboração do protocolo 02-C.1 (sem inferência antes de novo gate) e desenho preliminar do Passo 03.
- MORSM_AI_ERRATA_02C_v1_0.md e MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C_rev1.md: reconciliação aditiva e versionada de H01 (T = T_in + T_out), H03 (p < 0,001 + p bruto), H04 (B0 NA em regressão), H05 (4 famílias × 3 casos), H06–H09 e recálculo exato de CPS_ph (D60), sem alterar nenhum artefato original do 02-C.
- README.md: atualizado aditivamente com seção do Passo 02-C, errata e mapa canônico das entregas (02-B.H e 02-C).

## 02C-local-1.0.0 / 02C-eval-1.0.0 / 02C-retro-1.0.0 / 02C-analysis-1.0.0 — Passo 02-C
- `closing_02bh.py`: encerramento do C05 (47 conferências, declaração do responsável em `decisions/02BH_procedencia.md`), investigação do SHA-256 do REPORT_FOR_REVIEW do 02-B.H e `MANIFEST_02BH_rev1.json` (D59). `decisions/02B.md` registra a autorização do 02-C (C13).
- `gate_02c.py` 1.1.0: C13 exige todos os hashes completos e atuais; C05 exige o adendo de encerramento; C14/C15 incorporam oráculo, materiais separados e congelamento do 02-C; relatório e ZIP próprios em `runs/gate_02C_v1_1/`.
- `step02c_retro.py`: auditoria retrospectiva sem inferência (avaliador histórico reproduzido, ampliação AST exploratória, revisão cega, Colab de referência, `dev_new`/`ext_test`, `cap`).
- `step02c.py` (executor, avaliador, gates P01–P18, smoke), `step02c_report.py`/`step02c_write.py` (análise, figuras, relatórios, manifesto, ZIP), `PROTOCOL_02C.md`, `protocol/FROZEN_02C.json`; testes `tests/test_step02c.py` e `tests/test_step02c_report.py` (fixture sintética de ponta a ponta).

## 01B-local-1.1.0 / 01B-analysis-1.1.0 — recomendações do parecer do Passo 01
- Parecer `MORSM_AI_PARECER_01_AUTORIZACAO_01B.md` e confirmação humana registrados em `decisions/01.md`. Nova campanha `local_v1_r2`; a campanha 1.0.0 é preservada.
- `step01b.py`: auditoria do corpus e revisão por família; sensibilidade sem F10 concise; primeira posição × restante (CE_rest ND para 1 token); MAT-06.2 (p_demonstrado, intervalo lógico, p_cond); MAT-12 (ledger); contrastes com direção, teste de sinais e sem percentuais de CE; retomada somente leitura do Passo 01; fonte fixa da reconciliação.
- Testes novos: casos do avaliador (espaçamento JSON, ordem, bool, equivalência numérica, formato sqrt, substring, truncamento, cerca, caixa), limites MAT-06.2, primeira posição, teste de sinais, auditoria do corpus, ledger.
- Plano, corpus, sementes, cap, modelo e motor de inferência inalterados em relação à 1.0.0.

## 01B-local-1.0.0 — auditoria e complementação para o Passo 01-B
- `engine.generate`: `use_model_defaults=False`; parâmetros de amostragem `None` no modo guloso; `check_greedy` (scores = logits nos IDs mapeados, −∞ nos não mapeados, argmax mascarado); `stop_reason`; `greedy_score_max_delta`.
- `analysis_core`: simulação com semente por sequência, diagnósticos (K_obs, ocupação, singleton, N/K²), `markov_truth`, MCSE e tolerância na fração fora de faixa; versão do starter preservada como `synthetic_v0`.
- `step01b.py` (novo): permutações com Bonferroni e Holm, diagnósticos literais, tabela de desfechos com ND explícito, contrastes pareados do corpus original, reconciliação com o 01 local, fatorial 2³ com checagem de balanceamento e codificação, 7 figuras com contagem de marcas, relatório, resumo e ZIP.
- `run.py`/`local_setup.py`: 01-B exige protocolo congelado; `freeze 01B`.
- Testes: fórmulas dos estimadores, verdade Markov e viés plug-in, p-valor de permutação e Holm, auditoria gulosa, sinal do fatorial; fixture do 01-B atualizada.

## Organização — pasta de entregas
- `exportar_entrega.py` (novo) e `entregas/PASSO_01/`: cópias verificadas por SHA-256 dos relatórios de entrega e das figuras; o ZIP de evidências fica em `runs/` e é referenciado no manifesto. Nenhuma alteração de evidência ou análise.

## 01-analysis-1.0.2 — alinhamento com `MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md` (somente relatório)
- O referencial foi adicionado ao projeto durante a sessão, depois do congelamento do protocolo `01-local-1.0.0` e da campanha. Conferência MAT-01/MAT-02: identidades, alinhamento e unidades já coincidiam; faltavam itens de relato.
- Acrescentados: R_g do MAT-01.2 (`R_MAT01`, sinal R > 0 = redução) ao lado do `pct` original, média de razões versus razão de totais, N/K², p_max e margem por posição (derivados do top-5 da cabeça completa já salvo), política de empate do rank, declaração de EOS e tabela de rastreabilidade MAT-XX ↔ implementação ↔ teste. Referencial incluído no ZIP.
- Nenhum número existente muda; nenhuma nova inferência.

## 01-analysis-1.0.1 — pós-campanha `local_v1/01_cuda` (somente relatório)
- `step01.py`: **as Figuras 2, 3 e 4 da versão 1.0.0 estavam vazias** — o filtro usava `t.style`, que no pandas é o atributo `Styler` e não a coluna `style`, selecionando zero linhas; corrigido para `t['style']`. A verificação "nove figuras" só testava a existência dos arquivos; agora cada figura confere o número de marcas desenhadas (48 textos, 24 probes, 9 barras de controle) e falha se diferir. Layout das Figuras 1, 2 e 6 (legendas sobre os dados) e 9 (eixo secundário de PPL colidia com o painel direito; removido, PPL = 2^CE indicada no rótulo). Tabelas e números não usavam esse filtro e não mudam. Cabeçalho do relatório passa a trazer o SHA-256 do código de análise e um aviso quando ele difere do congelado na campanha.
- Nenhuma mudança no executor, no plano, nas evidências brutas ou em qualquer número; relatório regenerado com `run.py 01 --report-only`. O protocolo congelado `01-local-1.0.0` (`protocol/FROZEN_01.json`) continua descrevendo a campanha; uma nova campanha do Passo 01 exigiria novo congelamento e novo ID.
- Adendo `ADENDO_ANALISE_ESTATISTICA.md` na pasta da campanha (analisador `analise_estatistica.py`, médias por família).

## 01-local-1.0.0 — auditoria e complementação do starter para o Passo 01
- `analysis_core.empirical`: K_eff, H0/log2 K, transições, pares únicos/singleton, fração de contextos singleton, flag de suporte limitado do Hcond, n-gramas repetidos (2 e 3).
- `engine.Backend.probe`: S_seq por soma direta, bits por byte, pieces e top pieces, tempo, IDs de entrada/alvo, rejeição de alvo com EOS, verificação independente do log-softmax (torch × numpy) e da causalidade do prefixo com tolerâncias pré-especificadas; opção de devolver logits crus.
- `engine.Backend`: verificação de identidade (cabeça 151936, 271 IDs não mapeados, EOS) no perfil; falha bloqueia.
- `step01.py` (novo): tokenização completa (bytes, code points, palavras, razões, contiguidade no prompt renderizado), controles com checagem de histogramas, manifesto de mistura B = 0, contrastes pareados por família com bootstrap descritivo, recomputação independente a partir dos logits, comparação lado a lado com o Colab, 9 figuras PNG+SVG, relatório completo, `REPORT_FOR_REVIEW.md` e ZIP determinístico.
- `historical.py` (novo): parser somente leitura das tabelas de `historico/`.
- `run.py`: lock por perfil com recuperação explícita, verificação do protocolo congelado, logits salvos por probe (órfãos preservados), intents com UTC, traceback anterior arquivado, `--report-only`.
- `local_setup.py` (novo): inventário, download verificado, smoke isolado, congelamento com pytest.
- Testes novos: alinhamento CE/PPL com modelo causal falso, identidade MI, n-gramas, controles, contrastes, manifesto B = 0, lock, manifesto de fontes, parser histórico. Fixture de integração atualizada.
- Passos 01-B a 02-C: código do starter preservado, sem auditoria completa nesta versão.

## Passo 02 — protocolo `02-local-1.0.1` (análise `02-analysis-1.0.0`; 1.0.0 interrompido, D32; 1.0.1 = `run.atomic` com repetição)
- `engine.py` (aditivo): `stages()` com entropias por estágio (cabeça crua, mapeada, T, top-k, política), suportes (matemático, efetivo float64/float32), massas com denominador explícito, pmax/margem pós-filtro; `TIE_RULES`; `nucleus_equivalent()`; `generate()` registra os campos por posição, `gen_config` efetiva (sem defaults ocultos), `tie_variants`.
- `step02.py` (novo): diagnóstico estático de 432 transformações contra os warpers reais do transformers; derivada dH/dT e monotonicidade; pré-teste de semente; extras por registro; gates; tabelas (células, tratamentos, variância, CPS, fatorial com *bootstrap*, Pareto, AUC/LOFO, cap 48/96, ND, histórico lado a lado).
- `step02_report.py` (novo): 13 figuras PNG+SVG com verificação de marcas, relatório, REPORT_FOR_REVIEW e ZIP determinístico.
- `run.py`: despacho do estágio 02, `check_frozen('02')`, `eval_seconds`. `local_setup.py`: congelamento do 02 e *smoke* com amostragem.
- `addendum_01b.py` (novo): adendo versionado do 01-B (empates de RMSE, Dirichlet, S1/S_rest), somente leitura.
- Testes: 62 → 106 (estágios, empates, warpers reais, derivada, Wilson, Pareto, variância, CPS ND, contrastes × `analysis_core.factorial`, LOFO, gates, 26 fixtures do avaliador); fixture de integração do 02 com backend artificial.
- Protocolo `02-local-1.0.1`: `run.atomic` repete a escrita (até 10 vezes) diante de `PermissionError` transitório (travamento do OneDrive); campanha `local_v1/02_cuda` (1.0.0) interrompida após 149 registros e preservada; campanha `local_v1_r2/02_cuda` completa (D32). Teste novo: `test_atomic_retries_transient_permission_error` (107 testes).
- Análise `02-analysis-1.0.1` (pós-campanha, só relatório): seções 6.9 e 8.1, AUC histórico com orientação explícita; `stats_addendum_02.py` (analisador obrigatório + comparação de `output_ids` entre campanhas).

## Passo 02-B — protocolo `02B-local-1.0.0` (análise `02B-analysis-1.0.0`)
- `oracle_02b.py` (novo): extração de parâmetros do texto renderizado, resposta esperada em aritmética exata (`fractions`) e classificador independente (sem `eval`/`exec`).
- `build_02b_x.py` (novo): gera `data/corpus_02B_x.json` (240 textos: +6 instâncias por família de desenvolvimento e 4 famílias externas) e `data/plan_02B_x.json` (3840 execuções: `dev_new`, `ext_test`, `cap`). `plan_02B.json`, `corpus_02B.json` e `code_tests_02B.json` intactos.
- `step02b.py` (novo): auditoria de contratos e fixtures do oráculo, extras por registro, `audit_02` (reavaliação retrospectiva do Passo 02), contrastes por instância com bootstrap e DerSimonian–Laird, Pareto, tabela de teto, código, PCA, modelos preditivos (LOFO, CV agrupada, teste externo) com critério pré-registrado, gates.
- `step02b_report.py` (novo): 13 figuras PNG+SVG com verificação de marcas, relatório, REPORT_FOR_REVIEW, ZIP determinístico. `stats_addendum_02b.py` (novo): analisador obrigatório.
- `evaluators.py`: `evaluator_family` (aditivo). `run.py`: plano 02B combinado, despacho do 02-B, `check_frozen('02B')`, `--workdir`, `export_campaign`, `--export-only`; 02C lê `plan_02B.json`. `local_setup.py`: congelamento do 02B.
- Testes: 107 → 135 (+ fixture do 02B com 4620 registros sintéticos e relatório completo).

## Passo 02-B.M — protocolo `02BM-local-1.0.0` (análise `02BM-analysis-1.0.0`), reanálise sem LLM
- `step02bm.py` (novo): auditoria da origem (hashes, 4620 brutos = registros, contabilidade de tokens, níveis, duplicatas), tabelas `prefix_features` (312), `cell_outcomes` (624) e `generation_outcomes` (3120); `Geometry` (padronização ddof = 0, covariância, espectro, κ, Mahalanobis por Cholesky com ND se κ > 1e8, pseudoinversa, Ledoit–Wolf, OAS, PCA T²/Q, kNN sem a própria instância); limiares por escores OOF do treino; pipeline preditivo aninhado (11 modelos × GROUP/LOFO/EXT × 3 respostas) com checkpoint por dobra; reprodução A/B/C do 02-B; bootstrap pareado de instâncias (B = 2000) e com reajuste (B = 100); M05, M06, M08, M09, M10; teste metamórfico em dados reais; gate computacional e científico; exportação com SHA-256.
- `step02bm_report.py` (novo): figuras M-F01–M-F10 com marcas conferidas, adendo do analisador estatístico obrigatório, adendo de pendências do 02-B, relatório final, REPORT_FOR_REVIEW, ZIP e manifesto externo.
- `tests/test_step02bm.py` (novo, 29 testes). `PROTOCOL_02BM.md`, `protocol/FROZEN_02BM.json` e `FROZEN_02BM_amend1.json` (D46), `decisions/02BM.md`, `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md` (extensão versionada; a v1.0 não foi alterada).
- Nenhum arquivo do 02-B, do motor de geração ou dos avaliadores foi modificado.
- Pós-revisão (D48): `step02bm.py --addendum` (bootstrap com reajuste agrupado, `test_results.csv`, métricas por instância, M08 por condição, verificações reais); relatório com AUC macro × agrupada, multiplicidade e ressalvas de cobertura; 30 testes.

## Encerramento 02-B / 02-B.M e gate do 02-C (16/12/2026)
- `addendum_02b.py` (novo): predições individuais e consistência, G10 corrigida, AUC por família, replicação dos 17, variância em três níveis, Pareto externo, pacote de revisão cega, versões de código.
- `closing_02bm.py`, `closing_02bm_report.py` (novos): recontagem F08, auditoria do bootstrap superado e das verificações fixas, M08 com OOF interno, concordância do M10, relatórios rev1 e registro de alterações.
- `build_referencial_v1_1.py` (novo) e `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md` (consolidado).
- `gate_02c.py` (novo): checklist do gate de entrada do 02-C, relatório consolidado e ZIP.
- `analysis_core.py`: acrescentada `truncation_expected` (nenhuma função existente alterada). `tests/test_closing.py` (novo).
- `decisions/02BM_encerramento.md` (decisão humana literal). Nenhum arquivo do 02-B, do 02-B.M, do motor de geração ou dos avaliadores foi modificado.
## Passo 02-B.H — auditoria dos avaliadores por revisão cega (16/12/2026)
- `step02bh.py`, `step02bh_report.py`, `tests/test_step02bh.py` (novos); `PROTOCOL_02BH.md`, `protocol/FROZEN_02BH.json`, `FROZEN_02BH_amend1.json` (D55); `decisions/02BH.md`.
- `gate_02c.py`: C05 passa a distinguir CUMPRIDO (revisão completa, auditada e procedência humana independente confirmada) de PARCIALMENTE CUMPRIDO; testes do 02-B.H incluídos. C13 não alterado.
- Nenhum arquivo do 02-B, dos avaliadores ou do oráculo foi modificado; a revisão e a chave foram copiadas para a evidência sem alteração.