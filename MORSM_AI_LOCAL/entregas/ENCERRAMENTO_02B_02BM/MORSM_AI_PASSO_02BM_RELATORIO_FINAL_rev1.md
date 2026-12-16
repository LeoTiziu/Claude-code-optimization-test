# MORSM-AI — Passo 02-B.M: diagnóstico multivariado por Mahalanobis — relatório final

**Protocolo** `02BM-local-1.0.0` · **análise** `02BM-analysis-1.0.0` · **run-id** `02bm_v1` · **perfil** CPU (Intel64 Family 6 Model 198 Stepping 2, GenuineIntel, 24 threads lógicas; NumPy 2.4.6, scikit-learn 1.9.1, SciPy 1.17.1) · **estado computacional** `COMPUTACIONAL_COMPLETO` · **revisão científica:** pendente · **recomendação proposta:** PASS COM RESSALVAS (integridade aprovada; Mahalanobis sem valor preditivo demonstrado).

> **Revisão rev1 (`02BM-closing-1.0.0`).** Este arquivo é a revisão de encerramento do relatório original `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md` (SHA-256 `4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f`), que fica preservado. Mesmo run-id (`02bm_v1`) e mesmos números; as alterações estão em `REGISTRO_DE_ALTERACOES_rev1.md` e as análises novas em `ADENDO_ENCERRAMENTO_02BM.md`. Figuras e tabelas originais: `../02bm_v1/`. Decisão humana registrada em `decisions/02BM_encerramento.md`.

## 0. Resumo

- **Natureza.** Reanálise retrospectiva e exploratória das 3120 gerações primárias reais do Passo 02-B (216 variantes de desenvolvimento e 96 externas). Nenhuma geração nova, nenhum modelo de linguagem carregado; tudo em CPU. As famílias externas já tinham sido vistas no 02-B: **nada aqui é confirmação externa independente**.
- **Integridade.** Auditoria da origem 23/23; atributos pré-geração exatamente invariantes nas 10 gerações de cada variante; A/B/C reproduzem o 02-B (máx. |ΔBrier| 7.4e-15, C escolhido igual em 135/135 ajustes); teste metamórfico de vazamento aprovado nas 12 dobras externas; manifesto da origem idêntico antes e depois; 11/11 verificações efetivas da execução principal e 6/6 do adendo pós-revisão OK; testes 30/30.
- **Revisão adversarial.** Uma revisão independente confirmou o aninhamento e os números, e apontou um vazamento no bootstrap com reajuste congelado, itens do protocolo não feitos e duas verificações de integridade que não podiam falhar. Tudo foi tratado num adendo pós-revisão declarado (D48), sem recalcular a execução principal; o resultado principal não muda.
- **Resultado principal (negativo).** O modelo D_LW (C + D²_LW) **não cumpre** o critério congelado em nenhum esquema. Brier de D_LW vs C: GROUP 0.1949 vs 0.1942; LOFO 0.2424 vs 0.2307; EXT 0.2957 vs 0.3000. Diferença pareada D_LW − C (IC 95 % bootstrap): GROUP +0.0007 [-0.0032; +0.0049], LOFO +0.0117 [+0.0043; +0.0197], EXT -0.0043 [-0.0076; -0.0009]. No EXT, D_LW melhora C um pouco, mas continua pior que a prevalência (A = 0.2502).
- **Estados do gate científico:** (i) DIAGNÓSTICO APENAS; (ii) NÃO DEMONSTRADO; (iii) NÃO DEMONSTRADO; (iv) DIAGNÓSTICO APENAS; (v) NÃO DEMONSTRADO. Nenhum item é PROMISSOR PARA CONFIRMAÇÃO.
- **Recomendação.** A distância de Mahalanobis não deve entrar como preditor nem como regra de abstenção do agente com base nestes dados. O resultado negativo não bloqueia o 02-C; o 02-C continua dependendo de `decisions/02B.md` e das pendências do parecer do 02-B, que foi recuperado depois e aplicado no adendo `02B-addendum-1.0.0` (a revisão humana cega continua pendente).

## 1. Objetivo, escopo e hipóteses

Avaliar se a distância de Mahalanobis, calculada sobre os quatro atributos pré-geração do 02-B (comprimento do prompt $T_{in}$, entropia crua da primeira posição $H_{raw,1}$, $p_{max}$ e margem), acrescenta capacidade diagnóstica e preditiva ao que já existe, inclusive para sinalizar extrapolação e apoiar uma política de abstenção. Hipóteses de trabalho (protocolo §2):

| Hipótese | Investigável aqui | Onde |
|---|---|---|
| H1: covariância relevante; regularização melhora o condicionamento | sim | M01–M03, §6.1 |
| H2: distância identifica perfis atípicos (sem supor que falham) | sim | M05, M09, §6.2 e §6.6 |
| H3: Mahalanobis acrescenta valor preditivo a C, acima de alternativas de complexidade semelhante | sim | M07, §6.4 |
| H4: distância sinaliza erro e permite abstenção com menor risco | sim | M08, §6.5 |
| H5: geometria para seleção de candidatos e monitoramento | não (proposta futura) | extensão do referencial |

Unidades: a **geração** é a unidade experimental; a **variante** (família + instância + estilo + contrato) é a linha da geometria; a **instância** é o grupo de inferência e de reamostragem; a **família** é a unidade de generalização. Desenvolvimento: 6 famílias × 9 instâncias × 4 variantes × 2 temperaturas × 5 sementes = 2160 gerações (216 variantes, 432 células). Externo: 4 × 6 × 4 × 2 × 5 = 960 (96 variantes, 192 células). `cap` (1440) e `code` (60) ficam fora do primário.

## 2. Identificação e rastreabilidade

| Item | Arquivo | SHA-256 |
| --- | --- | --- |
| Protocolo de autoridade | MORSM_AI_PASSO_02BM_PROTOCOLO_MAHALANOBIS.md | 3c9700b94ab3b485e8cb2a9ec99d461e49f18772cd4dfa592d029ed8bd5a07c2 |
| Protocolo de implementação (congelado antes do cálculo) | PROTOCOL_02BM.md | 64aff1af8386f6eb3d3677017e840a1a506eebc66cc51c1f23814e18bc1b206b |
| Autorização | decisions/02BM.md | 4406f8745b9fd31158366e196a9dc89ea46a38c92bfed5d1b1f44098ec8124f9 |
| Relatório final do 02-B | runs/local_v1_r2/02B_cuda/MORSM_AI_PASSO_02B_RELATORIO_FINAL.md | 9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42 |
| Registros do 02-B | runs/local_v1_r2/02B_cuda/records.csv | d67a2bc7f7675d3279437cc6fc9efe87cfed442ede5572904b2ec7dfb6ad736f |
| Protocolo do 02-B | PROTOCOL_02B.md | d7cfe20c65435104014cf404ebae23ec89e62a3fd9eb5d12b2a859d8ade2fd75 |
| Código congelado (antes da tentativa 1) | step02bm.py | e9cf9df0cd77a2f6d84e7aa8e9ac72cff28a1c2752ab5dcefdeacaf07450a930 |
| Código após a correção D46 | step02bm.py | 89008a8029afb321db2f0554a6421bfd2c5d53e5b9bc4165958c62a7f1e4c5ab |
| Código desta execução | step02bm.py | 89008a8029afb321db2f0554a6421bfd2c5d53e5b9bc4165958c62a7f1e4c5ab |
| Congelamento | protocol/FROZEN_02BM.json | a9c8edbc58457666400f8c4520e0c04f290d34e482d3102f86f194d8f4407278 |
| Adendo de congelamento (D46) | protocol/FROZEN_02BM_amend1.json | b9adfb9a2a78bf55058c1a0255f00538a8bacd609978d6d5e275f098ba907e8f |
| Adendo de congelamento pós-revisão (D48) | protocol/FROZEN_02BM_amend2.json | 652cf0129e342ef3d2f5a31584af449f38424e938c68c0d180ce1985ffa537e7 |
| Código do adendo pós-revisão | step02bm.py | bced4c5a29675a9cab0c4e797ff3befc77de0fab04219f3af2aa2bb3bb796d27 |
| Referencial (extensão versionada) | MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md | 45e231f20ffa008f9cf9bbb89ad029e5a86ba15aa9f2ec1940c132ae1654c291 |

Congelamento: `FROZEN_02BM.json` em 2026-12-16T11:45:15Z (pytest: 28 passed in 5.27s, código de saída 0), depois apenas da auditoria da origem. A tentativa 1 da execução real falhou por erro de código no M08; as tabelas de M01–M07 que ela já tinha gravado não foram lidas antes da correção e são idênticas às da execução válida (exceto colunas de tempo; verificação do adendo). A correção e o teste de ponta a ponta acrescentado estão em `FROZEN_02BM_amend1.json` (29 passed in 18.60s, código 0); a tentativa 1 está preservada em `attempts/attempt1_failed/` (D46). Os brutos do 02-B não são copiados: o manifesto SHA-256 dos 9426 arquivos de origem está em `analysis/source_manifest_before.json` e `..._after.json`.

## 3. Plano versus execução

| ID | Análise | Situação | Tabelas | Figura |
| --- | --- | --- | --- | --- |
| M01 | Euclidiana padronizada | executado | distance_scores (E) | M-F04 |
| M02 | Mahalanobis convencional | executado; estável em todos os ajustes (κ ≤ 623) | distance_scores (M), covariance_diagnostics | M-F01 |
| M03 | Ledoit–Wolf (+ OAS diagnóstico) | executado | distance_scores (LW), covariance_diagnostics | M-F01 |
| M04 | PCA pré-geração e kNN | executado; r = 2 componentes (≥ 90 %) | distance_scores (PCA_T2, PCA_Q, kNN) | M-F02, M-F04 |
| M05 | Perfis por família e novidade | executado | m05_origin*, family_diagnostics | M-F03 |
| M06 | Associação com desfechos | executado | m06_association, m06_quintiles | M-F05 |
| M07 | Modelos A, B, C, D_* e controles | executado: 11 modelos × 3 esquemas × 3 respostas | model_predictions, pred_metrics*, criteria, bootstrap_deltas, refit_bootstrap_grouped (refit_bootstrap: superado, vazava) | M-F06, M-F07 |
| M08 | Risco seletivo e abstenção | executado (retrospectivo, nenhuma política aplicada) | risk_coverage, m08_* | M-F08 |
| M09 | Diagnóstico F08 | executado | family_diagnostics, post_gen_scores, pred_metrics_family | M-F09 |
| M10 | Robustez da referência | executado | sensitivity, balance.json | M-F10 |
| — | Bootstrap com reajuste do pipeline | executado com B = 100 (GROUP, resposta primária, C e D_LW); a versão congelada vazava cópias entre treino e teste e foi superada pela versão agrupada (D48) | refit_bootstrap_grouped (superado: refit_bootstrap) | — |
| — | Métricas por instância; `test_results`; M08 por família × condição | executado no adendo pós-revisão (D48) | pred_metrics_instance, test_results, m08_by_condition | — |
| — | LOIO "calibrando a diferença de tamanhos de referência" | parcial: D_LW_loio executado; a calibração da diferença de tamanho (n − 4 vs n) não foi feita | — | — |
| — | Ajuste de Holm para múltiplos testes | não aplicado: nenhum p-valor é usado; os IC são marginais e não ajustados (declarado no §6.4) | — | — |
| — | Correções do parecer do 02-B | não executado: parecer ausente | ADENDO_PENDENCIAS_02B.md | — |

## 4. Auditoria da origem e tabelas extraídas

| verificação | observado | esperado | ok |
| --- | --- | --- | --- |
| SHA-256 records.csv | d67a2bc7f7675d3279437cc6fc9efe87cfed442ede5572904b2ec7dfb6ad736f | d67a2bc7f7675d3279437cc6fc9efe87cfed442ede5572904b2ec7dfb6ad736f | True |
| SHA-256 MORSM_AI_PASSO_02B_RELATORIO_FINAL.md | 9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42 | 9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42 | True |
| SHA-256 PROTOCOL_02B.md | d7cfe20c65435104014cf404ebae23ec89e62a3fd9eb5d12b2a859d8ade2fd75 | d7cfe20c65435104014cf404ebae23ec89e62a3fd9eb5d12b2a859d8ade2fd75 | True |
| arquivos raw | 4620 | 4620 | True |
| raw: nome do arquivo = run_id | 4620 | 4620 | True |
| records: linhas | 4620 | 4620 | True |
| records: run_id únicos | 4620 | 4620 | True |
| records = raw (conjunto de run_id) | 0 | 0 | True |
| gerações por bloco | {"cap": 1440, "code": 60, "dev_new": 1440, "ext_test": 960, "pres": 720} | {"cap": 1440, "code": 60, "dev_new": 1440, "ext_test": 960, "pres": 720} | True |
| len(input_ids) = prompt_tokens | 4620 | 4620 | True |
| len(output_ids) = output_tokens | 4620 | 4620 | True |
| total = entrada + saída | 4620 | 4620 | True |
| campos raw = records | todos iguais | todos iguais | True |
| gerações primárias | 3120 | 3120 | True |
| variantes (task_id) primárias | 312 | 312 | True |
| variantes dev / externas | 216/96 | 216/96 | True |
| instâncias primárias | 78 | 78 | True |
| células variante × T (n = 5 cada) | 624 (n 5–5) | 624 (n 5–5) | True |
| famílias | F01C, F04, F07, F08, F10, F12, X01, X02, X03, X04 | F01C, F04, F07, F08, F10, F12, X01, X02, X03, X04 | True |
| níveis (primário) | {"style": ["concise", "detailed"], "contract": ["plain", "structured"], "temperature": [0.3, 0.9], "cap": [96], "top_p": [1.0], "top_k": [0]} | {"style": ["concise", "detailed"], "contract": ["plain", "structured"], "temperature": [0.3, 0.9], "cap": [96], "top_p": [1.0], "top_k": [0]} | True |
| duplicatas (variante, T, semente) | 0 | 0 | True |
| cada instância em uma só família | 1 | 1 | True |
| perfil computacional da origem | cuda / torch.float16 | cuda (um único perfil) | True |

Invariância nas 10 gerações de cada variante (2 T × 5 sementes): amplitude máxima $T_{in}$ 0, $H_{raw,1}$ 0 bits, $p_{max}$ 0, margem 0 (tolerâncias 0 / 1e−5 / 1e−6 / 1e−6). Os quatro atributos dependem, portanto, só do prefixo (os três informacionais vêm dos logits crus da primeira posição, antes de temperatura e filtros), não da amostragem. Cada variante tem um único hash de prefixo (`input_ids`) e nenhum prefixo é compartilhado entre chaves diferentes, logo não há duplicata cruzando dobras. Tabelas: `data/prefix_features.csv` (312), `data/cell_outcomes.csv` (624, n = 5 por célula, DP com ddof = 1) e `data/generation_outcomes.csv` (3120, rótulos congelados do 02-B, ND preservado). O desenho é balanceado (36 variantes por família de desenvolvimento, 4 por instância), então a ponderação igual por família ou por instância coincide com a primária: `analysis/balance.json`.

## 5. Equações, implementação e testes

As equações estão em `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md` (MAT-M01–M04, e M05–M07 como propostas futuras). Resumo da implementação:

| Equação | Implementação (`step02bm.py`) | Teste |
|---|---|---|
| $u_j=(x_j-\bar x_{j,tr})/s_{j,tr}$, ddof = 0; constante removida | `Geometry.__init__` | `test_constant_attribute_removed_and_all_constant_nd` |
| $S=\frac1n\sum(u_i-\bar u)(u_i-\bar u)^T$; $D_E^2$; $D_M^2$ por Cholesky, ND se κ > 1e8 | `Geometry`, `Geometry.scores` | identidade, diagonal, correlacionado, invariância afim, colinearidade, mal condicionamento |
| $S_{LW}=(1-\lambda)S+\lambda\,\mathrm{tr}(S)/p\,I$ | `LedoitWolf(assume_centered=True)` | `test_ledoit_wolf_formula_and_solve` (erro da identidade ≤ 1e−12) |
| $D_M^2=\sum a_j^2/\lambda_j$; $T_r^2$, $Q_r$ | `Geometry.scores` | `test_pca_full_equals_quadratic_form_and_eigen_order` |
| kNN sem a própria instância | `Geometry.scores` | `test_knn_excludes_same_instance` |
| limiares = quantis de escores OOF do treino | `inner_oof`, `Ref` | `test_reference_thresholds_use_training_only` |
| logit com termo $D^2$, C por log loss em CV interna por instância | `Features`, `fit_predict` | vazamento, prevalência, classe única, uma predição por run |
| Brier, log loss, AUC (ND sem classe), AP, ECE em bins fixos | `metrics` | `test_metric_values_against_known_and_sklearn`, `test_ece_fixed_bins_and_counts` |
| pior caso elipsoidal (referencial M06) | — | `test_ellipsoid_worst_case_formula` (só identidade) |

Testes: `python -m pytest tests/test_step02bm.py -q` → 29 passed in 18.60s, código de saída 0, antes da execução válida (log em `protocol/pytest_02BM_amend1.log`); no adendo pós-revisão, com o teste do bootstrap agrupado acrescentado, 30/30 passaram, código 0 (`analysis/test_results.csv`, `logs/pytest_addendum.log`). Fixtures sintéticas apenas nos testes; nenhuma entra nas tabelas científicas.

## 6. Resultados

### 6.1 M01–M04: geometria e condicionamento (H1)

**Achado.** Na referência com as 216 variantes de desenvolvimento, as correlações de Pearson entre os atributos informacionais são altas: $H_{raw,1}$ × $p_{max}$ = -0.898, $H_{raw,1}$ × margem = -0.766, $p_{max}$ × margem = 0.959; $T_{in}$ se correlaciona pouco com os demais (0.277, -0.214, -0.241). Autovalores de $S$: 2.8472, 0.9078, 0.2372, 0.0077 (71.2 %, 22.7 %, 5.9 %, 0.2 % da variância); dois componentes bastam para 90 % (r = 2). $\kappa_2(S)$ = 368.0, muito abaixo do limiar de 1e8: a Mahalanobis convencional é numericamente estável, pelos critérios pré-especificados, em todos os 12 ajustes de referência (κ de 327 a 623). O shrinkage de Ledoit–Wolf é pequeno (λ de 0.0124 a 0.0176) e reduz κ para 105–162; o resíduo relativo de `solve` é ≤ 4.6e-16.

**Interpretação.** H1 se confirma na primeira parte (a covariância é relevante: os três atributos informacionais são quase redundantes) e só formalmente na segunda: o shrinkage reduz κ (de 368 para 141 na referência completa), mas κ(S) já estava muito abaixo do limiar pré-especificado (1e8), de modo que a regularização não era necessária para a estabilidade pelo critério do protocolo. Isso não afirma que a matriz seja bem condicionada em sentido absoluto, e estabilidade numérica não é validade preditiva (§6.4). Por isso D²_M e D²_LW ordenam as variantes quase da mesma forma (Spearman 0,97, §6.7).

A Figura M-F01 mostra, à esquerda, a matriz de correlação de Pearson das quatro variáveis padronizadas na referência de desenvolvimento completa (216 variantes) e, à direita, os quatro autovalores de $S$ e de $S_{LW}$ em escala logarítmica; o encolhimento eleva sobretudo o menor autovalor (os demais quase não mudam), o que explica a queda de κ.

<p align="center">Figura M-F01 - Correlação de Pearson e espectro antes e depois do Ledoit–Wolf</p>

![Correlação de Pearson e espectro antes e depois do Ledoit–Wolf](../02bm_v1/figures/MF01_covariance_spectrum.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

A Figura M-F02 projeta as 312 variantes nos dois primeiros componentes da referência de desenvolvimento (círculos: desenvolvimento; losangos com contorno: F08; triângulos: externas). As elipses de 2 e 3 desvios-padrão são só ilustrativas: não têm cobertura probabilística, porque os parâmetros são estimados e a normalidade dos atributos não foi testada nem é suposta.

<p align="center">Figura M-F02 - PCA pré-geração com elipses ilustrativas</p>

![PCA pré-geração com elipses ilustrativas](../02bm_v1/figures/MF02_pca_prefixes.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

### 6.2 M05: perfis por família e novidade (H2)

Em cada dobra GROUP, a mesma referência de treino pontua as variantes de desenvolvimento retidas e as 96 externas. AUC de origem (externa = positiva), média das 5 dobras com IC bootstrap: D²_LW 0.511 [0.457; 0.564], D²_E 0.484 [0.431; 0.536], kNN 0.732 [0.682; 0.779]. Taxa acima do q95 de treino: D²_LW 0.098 nas externas vs 0.050 nas retidas de desenvolvimento (diferença +0.047 [-0.014; +0.105]); kNN 0.208 vs 0.056.

| method | AUC_origin_mean | AUC_lo | AUC_hi | B_valid | flag95_dev_mean | flag95_ext_mean | diff_flag95 | diff_lo | diff_hi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LW | 0.5106 | 0.4567 | 0.5636 | 2000 | 0.0505 | 0.0979 | 0.0475 | -0.0137 | 0.1055 |
| E | 0.484 | 0.4314 | 0.5361 | 2000 | 0.0327 | 0.0417 | 0.0089 | -0.0225 | 0.0381 |
| kNN | 0.7315 | 0.6824 | 0.7793 | 2000 | 0.0559 | 0.2083 | 0.1524 | 0.0985 | 0.2106 |

**Achado.** Como um todo, as famílias externas não ficam mais longe do centro, em D²_LW, do que instâncias novas de famílias conhecidas: o IC da AUC de origem contém 0,5. A exceção é X01 (mediana OOF 7.79; 46 % acima do q95), contra medianas de 1.95 a 2.30 em X02–X04. O kNN, que mede vizinhança local e não distância ao centro, separa melhor as externas (AUC ≈ 0,73). Isso é exploratório: o IC não tem ajuste de multiplicidade, a origem externa é um proxy e não um rótulo verdadeiro de fora da distribuição, e o resultado não justifica instalar roteador ou filtro.

**Interpretação.** Ser família nova não implica estar fora da nuvem dos atributos pré-geração: no 02-B cada família externa reutiliza o tipo de saída e o avaliador de uma família de desenvolvimento, e X02–X04 ficam na mesma faixa de distâncias que as famílias de desenvolvimento. A separação pelo kNN é compatível com as externas ocuparem regiões pouco povoadas da nuvem, e não a periferia; isso não é rótulo verdadeiro de fora da distribuição.

| reference | family | n | median | IQR | q95 | max | flag95_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OOF (dev: GROUP; externas: EXT) | F01C | 36 | 5.879 | 2.603 | 8.921 | 9.212 | 0.111 |
| OOF (dev: GROUP; externas: EXT) | F04 | 36 | 2.29 | 0.98 | 3.687 | 4.784 | 0 |
| OOF (dev: GROUP; externas: EXT) | F07 | 36 | 3.768 | 3.059 | 9.662 | 12.641 | 0.139 |
| OOF (dev: GROUP; externas: EXT) | F08 | 36 | 3.326 | 1.831 | 6.649 | 6.968 | 0 |
| OOF (dev: GROUP; externas: EXT) | F10 | 36 | 2.274 | 1.248 | 8.02 | 9.333 | 0.056 |
| OOF (dev: GROUP; externas: EXT) | F12 | 36 | 1.237 | 0.723 | 1.793 | 5.516 | 0 |
| OOF (dev: GROUP; externas: EXT) | X01 | 24 | 7.793 | 6.654 | 16.812 | 18.346 | 0.458 |
| OOF (dev: GROUP; externas: EXT) | X02 | 24 | 2.297 | 2.294 | 4.614 | 5.175 | 0 |
| OOF (dev: GROUP; externas: EXT) | X03 | 24 | 2.16 | 0.884 | 6.008 | 7.072 | 0 |
| OOF (dev: GROUP; externas: EXT) | X04 | 24 | 1.946 | 2.033 | 4.895 | 5.294 | 0 |
| LOFO (família pela referência sem ela) | F01C | 36 | 13.14 | 11.482 | 22.921 | 24.099 | 0.583 |
| LOFO (família pela referência sem ela) | F04 | 36 | 3.612 | 1.598 | 5.743 | 6.842 | 0 |
| LOFO (família pela referência sem ela) | F07 | 36 | 5.402 | 5.057 | 15.553 | 19.823 | 0.333 |
| LOFO (família pela referência sem ela) | F08 | 36 | 6.104 | 4.844 | 14.361 | 14.715 | 0.25 |
| LOFO (família pela referência sem ela) | F10 | 36 | 2.906 | 1.26 | 8.548 | 10.903 | 0.083 |
| LOFO (família pela referência sem ela) | F12 | 36 | 1.149 | 0.568 | 1.749 | 5.488 | 0 |

A Figura M-F03 mostra a distância D²_LW fora da amostra de cada variante, por família (escala logarítmica). As famílias de desenvolvimento usam a referência da sua dobra GROUP; as externas, a referência com todo o desenvolvimento. A linha tracejada é o q95 de treino da referência completa (8,28); os limiares de cada dobra GROUP variam ligeiramente e estão em `analysis/thresholds.csv`.

<p align="center">Figura M-F03 - Distância D²_LW fora da amostra por família</p>

![Distância D²_LW fora da amostra por família](../02bm_v1/figures/MF03_oof_distance_by_family.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

A Figura M-F04 compara as geometrias: à esquerda, o Spearman entre os escores fora da amostra das 312 variantes; à direita, o posto de D²_LW contra o de D²_E. D²_LW e D²_M praticamente coincidem; D²_E, que ignora a covariância, ordena de outra forma, e o kNN é quase independente das distâncias ao centro.

<p align="center">Figura M-F04 - Concordância entre as geometrias</p>

![Concordância entre as geometrias](../02bm_v1/figures/MF04_method_agreement.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

### 6.3 M06: associação com sucesso, truncamento e custo

Spearman entre D²_LW fora da amostra e o desfecho médio da variante (média balanceada das duas temperaturas), com IC bootstrap de instâncias dentro da família e, ao lado, a média dos Spearman dentro de cada família:


| method | split | outcome | n | spearman_pooled | lo | hi | spearman_within_family_mean | families_defined |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LW | dev | normalized_rate | 216 | -0.392 | -0.539 | -0.238 | 0.015 | 6 |
| LW | dev | success_rate | 216 | -0.187 | -0.338 | -0.024 | -0.024 | 6 |
| LW | dev | truncated_rate | 216 | 0.196 | 0.13 | 0.262 | 0.117 | 4 |
| LW | dev | T_out_mean | 216 | 0.184 | 0.057 | 0.309 | -0.055 | 6 |
| LW | dev | total_tokens_mean | 216 | 0.251 | 0.154 | 0.356 | 0.084 | 6 |
| LW | ext | normalized_rate | 96 | -0.173 | -0.376 | 0.05 | 0.058 | 4 |
| LW | ext | success_rate | 96 | -0.087 | -0.251 | 0.106 | -0.096 | 4 |
| LW | ext | truncated_rate | 96 | 0.021 | -0.024 | 0.075 | 0.191 | 1 |
| LW | ext | T_out_mean | 96 | -0.392 | -0.493 | -0.295 | -0.033 | 4 |
| LW | ext | total_tokens_mean | 96 | -0.393 | -0.48 | -0.294 | 0.044 | 4 |
| E | dev | normalized_rate | 216 | -0.11 | -0.246 | 0.033 | 0.107 | 6 |
| E | dev | success_rate | 216 | -0.221 | -0.346 | -0.092 | 0.052 | 6 |
| E | dev | truncated_rate | 216 | 0.438 | 0.384 | 0.49 | 0.391 | 4 |
| E | dev | T_out_mean | 216 | 0.346 | 0.228 | 0.449 | 0.187 | 6 |
| E | dev | total_tokens_mean | 216 | 0.327 | 0.22 | 0.424 | 0.246 | 6 |
| E | ext | normalized_rate | 96 | -0.397 | -0.561 | -0.2 | -0.093 | 4 |
| E | ext | success_rate | 96 | -0.379 | -0.543 | -0.206 | -0.11 | 4 |
| E | ext | truncated_rate | 96 | 0.202 | 0.094 | 0.326 | 0.337 | 1 |
| E | ext | T_out_mean | 96 | -0.086 | -0.205 | 0.044 | 0.102 | 4 |
| E | ext | total_tokens_mean | 96 | -0.179 | -0.308 | -0.045 | 0.07 | 4 |
| kNN | dev | normalized_rate | 216 | 0.002 | -0.149 | 0.154 | -0.131 | 6 |
| kNN | dev | success_rate | 216 | 0.216 | 0.069 | 0.364 | -0.115 | 6 |
| kNN | dev | truncated_rate | 216 | -0.215 | -0.297 | -0.137 | 0.017 | 4 |
| kNN | dev | T_out_mean | 216 | -0.346 | -0.508 | -0.179 | -0.009 | 6 |
| kNN | dev | total_tokens_mean | 216 | -0.467 | -0.593 | -0.326 | 0.043 | 6 |
| kNN | ext | normalized_rate | 96 | 0.292 | 0.083 | 0.479 | 0.173 | 4 |
| kNN | ext | success_rate | 96 | 0.47 | 0.371 | 0.563 | 0.036 | 4 |
| kNN | ext | truncated_rate | 96 | -0.247 | -0.384 | -0.128 | -0.191 | 1 |
| kNN | ext | T_out_mean | 96 | -0.598 | -0.668 | -0.527 | 0.048 | 4 |
| kNN | ext | total_tokens_mean | 96 | -0.232 | -0.359 | -0.116 | 0.072 | 4 |

**Achado.** No desenvolvimento, variantes mais distantes têm menor sucesso normalizado (-0.392 [-0.539; -0.238]) e mais truncamento (+0.196), mas **dentro das famílias a associação com o sucesso normalizado não é detectável** (média dos Spearman +0.015; isso não demonstra ausência de sinal dentro das famílias). Nas externas a associação com o sucesso tem IC que cruza zero (-0.173 [-0.376; +0.050]) e a associação com o custo inverte o sinal (tokens totais -0.393 vs +0.251 no desenvolvimento).

**Interpretação.** A associação agregada é compatível com efeito de composição entre famílias (as famílias com prefixos mais periféricos têm, em média, outro desempenho), não uma relação que valha dentro de uma família. Um sinal desse tipo não tem por que transferir para famílias novas; a transferência não foi testada diretamente. Não há leitura causal. Ressalva: o Spearman agregado do desenvolvimento junta escores de cinco referências de dobra diferentes, cujas escalas não são idênticas.

A Figura M-F05 agrupa as variantes em quintis de D²_LW fora da amostra (1 = mais típico) e mostra, em cada quintil, a taxa média de sucesso normalizado e de truncamento, com o número de variantes do quintil.

<p align="center">Figura M-F05 - Desfechos por quintil de distância</p>

![Desfechos por quintil de distância](../02bm_v1/figures/MF05_distance_quintiles.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

### 6.4 M07: valor preditivo incremental (H3)

**Reprodução do 02-B.** Os modelos A, B e C foram reajustados com os mesmos dados, divisões, atributos, escala e grade de C e comparados com `analysis/pred_folds.csv` do 02-B em 135 combinações (esquema × resposta × modelo × dobra ou família): máx. |ΔBrier| = 7.4e-15, máx. |ΔAUC| = 2.2e-16, C escolhido igual em 135/135. A reprodução é exata na precisão numérica.

Métricas agregadas (previsões fora da amostra reunidas) da resposta primária, sucesso normalizado. Brier e log loss menores são melhores; a AUC agrupada não é AUC por família; ECE em bins fixos.

| scheme | model | n | events | prevalence | Brier | log_loss | AUC | AP | ECE | calib_slope | calib_intercept | AUC_macro | AUC_defined |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | A prevalência | 2160 | 1094 | 0.5065 | 0.2508 | 0.6948 | 0.4565 | 0.4816 | 0.0305 | -3.9619 | 0.1311 | 0.5305 | 6 |
| GROUP | B operacional | 2160 | 1094 | 0.5065 | 0.2483 | 0.69 | 0.5677 | 0.5562 | 0.0386 | 0.6841 | 0.007 | 0.5408 | 6 |
| GROUP | C + pré-geração | 2160 | 1094 | 0.5065 | 0.1942 | 0.5764 | 0.7719 | 0.7345 | 0.0344 | 0.9064 | -0.0368 | 0.4916 | 6 |
| GROUP | D_LW (C + D²_LW) | 2160 | 1094 | 0.5065 | 0.1949 | 0.5782 | 0.7694 | 0.7445 | 0.0611 | 0.9492 | -0.0374 | 0.5547 | 6 |
| GROUP | D_E (C + D²_E) | 2160 | 1094 | 0.5065 | 0.1955 | 0.579 | 0.7686 | 0.7291 | 0.034 | 0.9039 | -0.0328 | 0.4822 | 6 |
| GROUP | D_M (C + D²_M) | 2160 | 1094 | 0.5065 | 0.1953 | 0.5792 | 0.7688 | 0.7459 | 0.0617 | 0.9431 | -0.0422 | 0.5571 | 6 |
| GROUP | D_PCA (C + T², Q) | 2160 | 1094 | 0.5065 | 0.1937 | 0.5722 | 0.7699 | 0.7358 | 0.0504 | 0.9263 | -0.0122 | 0.4868 | 6 |
| GROUP | D_kNN (C + kNN) | 2160 | 1094 | 0.5065 | 0.1944 | 0.5747 | 0.7712 | 0.7466 | 0.071 | 1.0196 | -0.0368 | 0.5728 | 6 |
| GROUP | C_quad (C + quadráticos) | 2160 | 1094 | 0.5065 | 0.1912 | 0.5633 | 0.7766 | 0.7357 | 0.0312 | 0.9229 | 0.0023 | 0.4884 | 6 |
| GROUP | D_LW_loio (sensib.) | 2160 | 1094 | 0.5065 | 0.1949 | 0.5779 | 0.7692 | 0.7445 | 0.0622 | 0.9537 | -0.0442 | 0.5611 | 6 |
| GROUP | D_LW3 (3 atributos) | 2160 | 1094 | 0.5065 | 0.195 | 0.5797 | 0.7698 | 0.7452 | 0.0638 | 0.9356 | -0.0408 | 0.5556 | 6 |
| LOFO | A prevalência | 2160 | 1094 | 0.5065 | 0.2826 | 0.759 | 0.2083 | 0.3903 | 0.2811 | -6.7154 | 0.0822 | 0.5 | 6 |
| LOFO | B operacional | 2160 | 1094 | 0.5065 | 0.2967 | 0.795 | 0.3646 | 0.4334 | 0.2404 | -0.4064 | 0.0048 | 0.5465 | 6 |
| LOFO | C + pré-geração | 2160 | 1094 | 0.5065 | 0.2307 | 0.6828 | 0.6958 | 0.6952 | 0.1075 | 0.4844 | -0.0501 | 0.5816 | 6 |
| LOFO | D_LW (C + D²_LW) | 2160 | 1094 | 0.5065 | 0.2424 | 0.8009 | 0.6865 | 0.6924 | 0.1244 | 0.2728 | 0.0966 | 0.5589 | 6 |
| LOFO | D_E (C + D²_E) | 2160 | 1094 | 0.5065 | 0.2433 | 0.7843 | 0.6813 | 0.6875 | 0.1271 | 0.2823 | 0.0639 | 0.579 | 6 |
| LOFO | D_M (C + D²_M) | 2160 | 1094 | 0.5065 | 0.2383 | 0.7858 | 0.6949 | 0.6964 | 0.1157 | 0.2834 | 0.0849 | 0.5471 | 6 |
| LOFO | D_PCA (C + T², Q) | 2160 | 1094 | 0.5065 | 0.2536 | 0.7883 | 0.6589 | 0.6705 | 0.1373 | 0.2787 | 0.0612 | 0.5733 | 6 |
| LOFO | D_kNN (C + kNN) | 2160 | 1094 | 0.5065 | 0.2239 | 0.6955 | 0.7205 | 0.7094 | 0.1008 | 0.4397 | -0.0166 | 0.581 | 6 |
| LOFO | C_quad (C + quadráticos) | 2160 | 1094 | 0.5065 | 0.2632 | 0.852 | 0.6449 | 0.6487 | 0.1719 | 0.1838 | 0.0209 | 0.5459 | 6 |
| LOFO | D_LW_loio (sensib.) | 2160 | 1094 | 0.5065 | 0.2422 | 0.7846 | 0.6862 | 0.6921 | 0.1249 | 0.2908 | 0.0837 | 0.5642 | 6 |
| LOFO | D_LW3 (3 atributos) | 2160 | 1094 | 0.5065 | 0.235 | 0.7116 | 0.6906 | 0.6904 | 0.1105 | 0.3984 | -0.0114 | 0.5703 | 6 |
| EXT | A prevalência | 960 | 470 | 0.4896 | 0.2502 | 0.6935 | 0.5 | 0.4896 | 0.0169 | ND | ND | 0.5 | 4 |
| EXT | B operacional | 960 | 470 | 0.4896 | 0.268 | 0.7296 | 0.3625 | 0.4167 | 0.1563 | -1.889 | 0.0524 | 0.5329 | 4 |
| EXT | C + pré-geração | 960 | 470 | 0.4896 | 0.3 | 0.854 | 0.5079 | 0.4731 | 0.1734 | -0.0682 | -0.0073 | 0.5725 | 4 |
| EXT | D_LW (C + D²_LW) | 960 | 470 | 0.4896 | 0.2957 | 0.841 | 0.5238 | 0.4791 | 0.1883 | -0.0064 | -0.0386 | 0.5815 | 4 |
| EXT | D_E (C + D²_E) | 960 | 470 | 0.4896 | 0.2946 | 0.8344 | 0.5171 | 0.4764 | 0.1756 | -0.0246 | -0.0308 | 0.5785 | 4 |
| EXT | D_M (C + D²_M) | 960 | 470 | 0.4896 | 0.2956 | 0.8402 | 0.5239 | 0.4784 | 0.1896 | 0.0036 | -0.0433 | 0.5843 | 4 |
| EXT | D_PCA (C + T², Q) | 960 | 470 | 0.4896 | 0.289 | 0.8046 | 0.5124 | 0.4735 | 0.1753 | 0.0189 | -0.049 | 0.5895 | 4 |
| EXT | D_kNN (C + kNN) | 960 | 470 | 0.4896 | 0.2963 | 0.8491 | 0.5271 | 0.4885 | 0.1634 | 0.0367 | -0.0652 | 0.5731 | 4 |
| EXT | C_quad (C + quadráticos) | 960 | 470 | 0.4896 | 0.3042 | 0.8329 | 0.4541 | 0.4411 | 0.2186 | -0.1832 | 0.0557 | 0.5525 | 4 |
| EXT | D_LW_loio (sensib.) | 960 | 470 | 0.4896 | 0.2969 | 0.845 | 0.5205 | 0.4778 | 0.185 | -0.0262 | -0.0288 | 0.5795 | 4 |
| EXT | D_LW3 (3 atributos) | 960 | 470 | 0.4896 | 0.2925 | 0.8282 | 0.5303 | 0.4824 | 0.1926 | 0.0672 | -0.0718 | 0.5895 | 4 |

**Critério congelado** (`PROTOCOL_02BM.md` §9), aplicado a D_LW e, por transparência, às alternativas (só D_LW é o candidato pré-especificado):

| scheme | model | Brier_A | Brier_B | Brier_C | Brier_D | AUC_C | AUC_D | BS_D_le_BS_C_menos_001 | BS_D_lt_A | BS_D_lt_B | AUC_D_ge_AUC_C_mais_002 | cumpre |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | D_LW | 0.2508 | 0.2483 | 0.1942 | 0.1949 | 0.7719 | 0.7694 | False | True | True | False | False |
| LOFO | D_LW | 0.2826 | 0.2967 | 0.2307 | 0.2424 | 0.6958 | 0.6865 | False | True | True | False | False |
| EXT | D_LW | 0.2502 | 0.268 | 0.3 | 0.2957 | 0.5079 | 0.5238 | False | False | False | False | False |
| GROUP | D_E | 0.2508 | 0.2483 | 0.1942 | 0.1955 | 0.7719 | 0.7686 | False | True | True | False | False |
| LOFO | D_E | 0.2826 | 0.2967 | 0.2307 | 0.2433 | 0.6958 | 0.6813 | False | True | True | False | False |
| EXT | D_E | 0.2502 | 0.268 | 0.3 | 0.2946 | 0.5079 | 0.5171 | False | False | False | False | False |
| GROUP | D_kNN | 0.2508 | 0.2483 | 0.1942 | 0.1944 | 0.7719 | 0.7712 | False | True | True | False | False |
| LOFO | D_kNN | 0.2826 | 0.2967 | 0.2307 | 0.2239 | 0.6958 | 0.7205 | False | True | True | True | False |
| EXT | D_kNN | 0.2502 | 0.268 | 0.3 | 0.2963 | 0.5079 | 0.5271 | False | False | False | False | False |
| GROUP | C_quad | 0.2508 | 0.2483 | 0.1942 | 0.1912 | 0.7719 | 0.7766 | False | True | True | False | False |
| LOFO | C_quad | 0.2826 | 0.2967 | 0.2307 | 0.2632 | 0.6958 | 0.6449 | False | True | True | False | False |
| EXT | C_quad | 0.2502 | 0.268 | 0.3 | 0.3042 | 0.5079 | 0.4541 | False | False | False | False | False |
| GROUP | D_LW_loio | 0.2508 | 0.2483 | 0.1942 | 0.1949 | 0.7719 | 0.7692 | False | True | True | False | False |
| LOFO | D_LW_loio | 0.2826 | 0.2967 | 0.2307 | 0.2422 | 0.6958 | 0.6862 | False | True | True | False | False |
| EXT | D_LW_loio | 0.2502 | 0.268 | 0.3 | 0.2969 | 0.5079 | 0.5205 | False | False | False | False | False |
| GROUP | D_LW3 | 0.2508 | 0.2483 | 0.1942 | 0.195 | 0.7719 | 0.7698 | False | True | True | False | False |
| LOFO | D_LW3 | 0.2826 | 0.2967 | 0.2307 | 0.235 | 0.6958 | 0.6906 | False | True | True | False | False |
| EXT | D_LW3 | 0.2502 | 0.268 | 0.3 | 0.2925 | 0.5079 | 0.5303 | False | False | False | True | False |

**Diferenças pareadas** (bootstrap B = 2000 de instâncias dentro da família, previsões fixas; condiciona aos ajustes e às famílias observadas):

| esquema | diferenca | metrica | estimativa | IC95_inf | IC95_sup | B_validas |
| --- | --- | --- | --- | --- | --- | --- |
| GROUP | D_LW − C | Brier | 0.0007 | -0.0032 | 0.0049 | 2000 |
| GROUP | D_LW − C | AUC | -0.0026 | -0.0127 | 0.006 | 2000 |
| GROUP | D_LW − D_E | Brier | -0.0006 | -0.0041 | 0.0032 | 2000 |
| GROUP | D_LW − C_quad | Brier | 0.0037 | -0.0038 | 0.0118 | 2000 |
| GROUP | C_quad − C | Brier | -0.0031 | -0.0112 | 0.0042 | 2000 |
| GROUP | D_kNN − C | Brier | 0.0002 | -0.0041 | 0.0042 | 2000 |
| GROUP | D_kNN − C | AUC | -0.0007 | -0.01 | 0.0078 | 2000 |
| GROUP | D_LW3 − C | Brier | 0.0008 | -0.0037 | 0.0057 | 2000 |
| GROUP | D_LW_loio − C | Brier | 0.0006 | -0.0031 | 0.0046 | 2000 |
| GROUP | C − B | Brier | -0.0541 | -0.0756 | -0.0335 | 2000 |
| LOFO | D_LW − C | Brier | 0.0117 | 0.0043 | 0.0197 | 2000 |
| LOFO | D_LW − C | AUC | -0.0093 | -0.0174 | -0.0018 | 2000 |
| LOFO | D_LW − D_E | Brier | -0.0009 | -0.0041 | 0.0026 | 2000 |
| LOFO | D_LW − C_quad | Brier | -0.0207 | -0.0327 | -0.0083 | 2000 |
| LOFO | C_quad − C | Brier | 0.0325 | 0.0216 | 0.0434 | 2000 |
| LOFO | D_kNN − C | Brier | -0.0068 | -0.014 | 0.0003 | 2000 |
| LOFO | D_kNN − C | AUC | 0.0247 | 0.0136 | 0.0369 | 2000 |
| LOFO | D_LW3 − C | Brier | 0.0044 | 0.0012 | 0.0076 | 2000 |
| LOFO | D_LW_loio − C | Brier | 0.0115 | 0.0044 | 0.0189 | 2000 |
| LOFO | C − B | Brier | -0.066 | -0.0944 | -0.0394 | 2000 |
| EXT | D_LW − C | Brier | -0.0043 | -0.0076 | -0.0009 | 2000 |
| EXT | D_LW − C | AUC | 0.0159 | 0.0048 | 0.0281 | 2000 |
| EXT | D_LW − D_E | Brier | 0.0011 | -0.0017 | 0.0038 | 2000 |
| EXT | D_LW − C_quad | Brier | -0.0085 | -0.0317 | 0.0174 | 2000 |
| EXT | C_quad − C | Brier | 0.0042 | -0.0192 | 0.0255 | 2000 |
| EXT | D_kNN − C | Brier | -0.0037 | -0.0107 | 0.0032 | 2000 |
| EXT | D_kNN − C | AUC | 0.0192 | 0.0049 | 0.0345 | 2000 |
| EXT | D_LW3 − C | Brier | -0.0074 | -0.0126 | -0.0025 | 2000 |
| EXT | D_LW_loio − C | Brier | -0.003 | -0.0052 | -0.0009 | 2000 |
| EXT | C − B | Brier | 0.032 | -0.0128 | 0.0756 | 2000 |

**Bootstrap com reajuste completo** (adendo D48; B = 100, GROUP, resposta primária; o pipeline inteiro é refeito em cada réplica, inclusive referência, limiares e escolha de C; as cópias de uma instância reamostrada mantêm o rótulo original e ficam juntas na mesma dobra, externa e interna): ΔBrier D_LW − C médio +0.00137, intervalo percentil [-0.00493; +0.00739]; ΔAUC -0.0029 [-0.0153; +0.0090]; Brier médio de C nas réplicas 0.2004. Nenhuma diferença detectável entre D_LW e C. **Versão superada:** o procedimento congelado (`PROTOCOL_02BM.md` §8) renomeava as cópias como grupos distintos, o que coloca cópias idênticas no treino e no teste; ele deu Brier de C 0.1874 e AUC 0.784, otimistas em relação ao GROUP original (0.1942; 0.772). A tabela fica preservada em `analysis/refit_bootstrap.csv` e não é usada como evidência.

**Achado.** D_LW não cumpre o critério em nenhum esquema. Em GROUP a diferença para C é nula na prática (+0.0007 [-0.0032; +0.0049]); em LOFO, D_LW piora C (+0.0117 [+0.0043; +0.0197] no Brier, -0.009 [-0.017; -0.002] na AUC); no externo retrospectivo melhora pouco (-0.0043 [-0.0076; -0.0009]), longe do ganho de 0,01 e sem superar a prevalência. D_LW não se distingue de D_E (GROUP -0.0006 [-0.0041; +0.0032]; LOFO -0.0009 [-0.0041; +0.0026]; EXT +0.0011 [-0.0017; +0.0038]), logo não há vantagem específica da covariância. C_quad não difere de C em GROUP (IC cruza zero) e piora muito em LOFO (+0.0325 [+0.0216; +0.0434]), padrão compatível com sobreajuste entre famílias. O único sinal favorável é D_kNN no LOFO (AUC 0.721 vs 0.696; diferença +0.025 [+0.014; +0.037]), um modelo secundário: não foi pré-especificado como candidato, não cumpre o critério e não deve ser promovido por esta análise.

**AUC agrupada versus AUC por família.** O critério congelado usa a AUC agrupada (todas as previsões fora da amostra juntas), que mistura discriminação entre e dentro de famílias. A média das AUC por família conta outra história: em GROUP, C tem AUC macro 0.492 contra 0.772 agrupada, e D_LW 0.555; sem F08 (1 evento em 360, AUC instável), 0.583 e 0.581. Ou seja, a maior parte da discriminação de C vem de separar famílias com taxas de sucesso diferentes; dentro de uma família, C e D_LW ordenam pouco as gerações. A vantagem macro de D_LW em GROUP desaparece sem F08 (0.581 contra 0.583): é compatível com a instabilidade da AUC dessa família (1 evento) e não indica ganho. Métricas por instância: `analysis/pred_metrics_instance.csv` (adendo).

**Multiplicidade.** A tabela de diferenças tem 10 pares × 3 esquemas, com IC 95 % marginais e **não ajustados**; nenhum p-valor é usado, por isso o ajuste de Holm previsto no protocolo de autoridade não foi aplicado. Só D_LW − C na resposta primária é a comparação pré-especificada; as demais (C_quad, D_kNN, D_LW3, D_LW_loio) são exploratórias, e um IC que exclui zero entre elas não deve ser lido como achado confirmado.

**Respostas secundárias** (sucesso estrito e truncamento; descritivo, sem gate). O truncamento no externo tem só 3 eventos, todos em uma família: nenhuma conclusão sobre discriminação.

| scheme | response | model | events | prevalence | Brier | BSS_vs_A | BSS_vs_C | log_loss | AUC | AP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | success | A | 798 | 0.3694 | 0.2336 | 0 | -0.0693 | 0.66 | 0.4597 | 0.3472 |
| GROUP | success | B | 798 | 0.3694 | 0.2359 | -0.0099 | -0.0799 | 0.6651 | 0.477 | 0.362 |
| GROUP | success | C | 798 | 0.3694 | 0.2185 | 0.0648 | 0 | 0.6271 | 0.6491 | 0.4931 |
| GROUP | success | D_LW | 798 | 0.3694 | 0.2201 | 0.0578 | -0.0075 | 0.6336 | 0.6409 | 0.4932 |
| GROUP | success | D_E | 798 | 0.3694 | 0.2212 | 0.0532 | -0.0124 | 0.6354 | 0.6347 | 0.4927 |
| GROUP | success | C_quad | 798 | 0.3694 | 0.2063 | 0.117 | 0.0559 | 0.5917 | 0.7106 | 0.5456 |
| LOFO | success | A | 798 | 0.3694 | 0.2697 | 0 | 0.2775 | 0.7381 | 0.1552 | 0.2719 |
| LOFO | success | B | 798 | 0.3694 | 0.281 | -0.0418 | 0.2473 | 0.7674 | 0.2355 | 0.252 |
| LOFO | success | C | 798 | 0.3694 | 0.3733 | -0.384 | 0 | 1.0849 | 0.3066 | 0.266 |
| LOFO | success | D_LW | 798 | 0.3694 | 0.3886 | -0.4408 | -0.041 | 1.2549 | 0.3055 | 0.2669 |
| LOFO | success | D_E | 798 | 0.3694 | 0.3805 | -0.4109 | -0.0194 | 1.1716 | 0.3283 | 0.2722 |
| LOFO | success | C_quad | 798 | 0.3694 | 0.4859 | -0.8015 | -0.3016 | 1.5641 | 0.304 | 0.2788 |
| EXT | success | A | 385 | 0.401 | 0.2412 | 0 | 0.0162 | 0.6756 | 0.5 | 0.401 |
| EXT | success | B | 385 | 0.401 | 0.2419 | -0.0029 | 0.0133 | 0.6773 | 0.5075 | 0.4151 |
| EXT | success | C | 385 | 0.401 | 0.2452 | -0.0164 | 0 | 0.6866 | 0.5428 | 0.4509 |
| EXT | success | D_LW | 385 | 0.401 | 0.2412 | 0.0001 | 0.0163 | 0.6765 | 0.5505 | 0.4619 |
| EXT | success | D_E | 385 | 0.401 | 0.2354 | 0.024 | 0.0397 | 0.6639 | 0.5813 | 0.4919 |
| EXT | success | C_quad | 385 | 0.401 | 0.2676 | -0.1096 | -0.0916 | 0.7534 | 0.5778 | 0.4286 |
| GROUP | truncated | A | 97 | 0.0449 | 0.043 | 0 | -0.4677 | 0.1841 | 0.4354 | 0.0387 |
| GROUP | truncated | B | 97 | 0.0449 | 0.0412 | 0.0413 | -0.4071 | 0.1548 | 0.7927 | 0.1043 |
| GROUP | truncated | C | 97 | 0.0449 | 0.0293 | 0.3187 | 0 | 0.0956 | 0.9562 | 0.4022 |
| GROUP | truncated | D_LW | 97 | 0.0449 | 0.0238 | 0.4471 | 0.1884 | 0.0837 | 0.9646 | 0.5646 |
| GROUP | truncated | D_E | 97 | 0.0449 | 0.0293 | 0.319 | 0.0005 | 0.1032 | 0.9563 | 0.4246 |
| GROUP | truncated | C_quad | 97 | 0.0449 | 0.0277 | 0.3552 | 0.0536 | 0.0948 | 0.9514 | 0.4392 |
| LOFO | truncated | A | 97 | 0.0449 | 0.0468 | 0 | 0.494 | 0.3034 | 0.0781 | 0.0427 |
| LOFO | truncated | B | 97 | 0.0449 | 0.1399 | -1.9897 | -0.5128 | 0.6594 | 0.3363 | 0.0337 |
| LOFO | truncated | C | 97 | 0.0449 | 0.0925 | -0.9762 | 0 | 0.4082 | 0.7527 | 0.083 |
| LOFO | truncated | D_LW | 97 | 0.0449 | 0.0488 | -0.0438 | 0.4718 | 0.244 | 0.7602 | 0.0851 |
| LOFO | truncated | D_E | 97 | 0.0449 | 0.1004 | -1.1456 | -0.0857 | 0.4393 | 0.7287 | 0.0762 |
| LOFO | truncated | C_quad | 97 | 0.0449 | 0.0681 | -0.4548 | 0.2639 | 0.2868 | 0.7853 | 0.0952 |
| EXT | truncated | A | 3 | 0.0031 | 0.0049 | 0 | -0.5325 | 0.0555 | 0.5 | 0.0031 |
| EXT | truncated | B | 3 | 0.0031 | 0.0065 | -0.3293 | -1.0371 | 0.0525 | 0.8196 | 0.011 |
| EXT | truncated | C | 3 | 0.0031 | 0.0032 | 0.3475 | 0 | 0.0545 | 0.0933 | 0.0023 |
| EXT | truncated | D_LW | 3 | 0.0031 | 0.0032 | 0.3389 | -0.013 | 0.0439 | 0.1543 | 0.0024 |
| EXT | truncated | D_E | 3 | 0.0031 | 0.0032 | 0.3499 | 0.0037 | 0.0724 | 0.0672 | 0.0022 |
| EXT | truncated | C_quad | 3 | 0.0031 | 0.0031 | 0.3648 | 0.0266 | 0.017 | 0.9328 | 0.0284 |

A Figura M-F06 resume a comparação preditiva da resposta primária: Brier (linha de cima) e AUC agrupada (linha de baixo) de cada modelo em cada esquema; a linha tracejada marca o modelo C. Modelos ND não aparecem (não houve nenhum nesta execução).

<p align="center">Figura M-F06 - Comparação preditiva por esquema</p>

![Comparação preditiva por esquema](../02bm_v1/figures/MF06_predictive_comparison.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

A Figura M-F07 mostra as curvas de calibração de C e D_LW em bins fixos de probabilidade, só com bins ocupados, e embaixo o número de gerações em cada bin. Fora da família (LOFO e externo) a descalibração dos dois modelos é parecida; a distância não a corrige.

<p align="center">Figura M-F07 - Calibração com bins ocupados</p>

![Calibração com bins ocupados](../02bm_v1/figures/MF07_calibration.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

### 6.5 M08: incerteza preditiva e abstenção (H4)

Modelo base: C, ajustado por dobra. Escores comparados: D²_LW, D²_E e kNN (fora da amostra) e, para o risco de falha, $1-\hat p$; para o erro de classificação, $1-|2\hat p-1|$. Aceita-se se escore ≤ limiar aprendido no treino. Falha = 1 − sucesso normalizado. Nenhuma política foi executada: são a qualidade e o custo observados dos casos que seriam aceitos ou rejeitados.

| scheme | score | AUC_failure | AURC | spearman_sq_error | spearman_logloss |
| --- | --- | --- | --- | --- | --- |
| GROUP | LW | 0.6704 | 0.3852 | -0.0616 | -0.0616 |
| GROUP | E | 0.549 | 0.4621 | -0.2889 | -0.2889 |
| GROUP | kNN | 0.4972 | 0.5371 | 0.2275 | 0.2275 |
| GROUP | fail | 0.7719 | 0.3107 | -0.0228 | -0.0228 |
| GROUP | err | 0.4976 | 0.5249 | 0.5965 | 0.5965 |
| LOFO | LW | 0.692 | 0.3758 | -0.0254 | -0.0254 |
| LOFO | E | 0.5674 | 0.4607 | -0.2959 | -0.2959 |
| LOFO | kNN | 0.6993 | 0.3405 | 0.1817 | 0.1817 |
| LOFO | fail | 0.6958 | 0.3415 | 0.1752 | 0.1752 |
| LOFO | err | 0.6062 | 0.4121 | 0.4194 | 0.4194 |
| EXT | LW | 0.5893 | 0.4387 | -0.1007 | -0.1007 |
| EXT | E | 0.6825 | 0.3628 | 0.0533 | 0.0533 |
| EXT | kNN | 0.3786 | 0.595 | -0.2925 | -0.2925 |
| EXT | fail | 0.5079 | 0.5404 | -0.1524 | -0.1524 |
| EXT | err | 0.4082 | 0.5789 | -0.0362 | -0.0362 |

A correlação de Spearman com o erro quadrático e com a log loss individual coincide por construção: as duas são funções crescentes de $|\hat p-y|$.

| scheme | score | threshold | coverage | risk_all | risk_accepted | reduction | lo | hi | B_valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | LW | q90 de treino | 0.8843 | 0.4935 | 0.4822 | 0.0113 | -0.003 | 0.0275 | 2000 |
| GROUP | fail | q90 de treino | 0.8981 | 0.4935 | 0.4433 | 0.0502 | 0.0363 | 0.0671 | 2000 |
| GROUP | LW − fail | q90 de treino | ND | ND | ND | -0.0389 | -0.056 | -0.0218 | 2000 |
| LOFO | LW | q90 de treino | 0.7083 | 0.4935 | 0.4248 | 0.0687 | 0.0357 | 0.1012 | 2000 |
| LOFO | fail | q90 de treino | 0.8843 | 0.4935 | 0.4476 | 0.0459 | 0.0347 | 0.0594 | 2000 |
| LOFO | LW − fail | q90 de treino | ND | ND | ND | 0.0228 | -0.0063 | 0.0513 | 2000 |
| EXT | LW | q90 de treino | 0.8438 | 0.5104 | 0.4704 | 0.04 | 0.0086 | 0.0734 | 2000 |
| EXT | fail | q90 de treino | 1 | 0.5104 | 0.5104 | 0 | 0 | 0 | 2000 |
| EXT | LW − fail | q90 de treino | ND | ND | ND | 0.04 | 0.0086 | 0.0734 | 2000 |

**Achado.** No limiar q90 de treino, D²_LW reduz o risco entre os aceitos em LOFO (+0.0687 [+0.0357; +0.1012]) e no externo (+0.0400 [+0.0086; +0.0734]), sem redução detectável em GROUP. Esses números não comparam coberturas iguais: no LOFO o q90 de treino de D²_LW aceita só 70.8 % das gerações (a família retida é nova para a referência), contra 88.4 % para $1-\hat p$. Nos pontos de cobertura próxima citados a seguir, $1-\hat p$ tem risco menor (as curvas completas se cruzam; ver o parágrafo de encerramento abaixo): GROUP, cobertura 0.708 → risco 0.435 (D²_LW) contra 0.708 → 0.376 ($1-\hat p$); LOFO, 0.708 → 0.425 contra 0.676 → 0.374. No externo, onde C não discrimina (AUC 0.508), o q90 de $1-\hat p$ aceita tudo e D²_LW aceita 84.4 % com risco 0.470 contra 0.510 sem abstenção; ali a distância euclidiana faz ainda melhor (D²_E, cobertura 0.750 → risco 0.428, contra D²_LW 0.802 → 0.470), o que de novo não indica vantagem específica da covariância.

**Interpretação.** O item (iv) fica DIAGNÓSTICO APENAS pela regra congelada. A redução no LOFO vem sobretudo de rejeitar grande parte das famílias novas para a referência: a referência sem F01C rejeita 81 % das gerações de F01C, a sem F07 rejeita 39 % das de F07 e a sem F08 rejeita 42 % das de F08, que falha em 99.7 %. É uma regra de "família nova → abster-se", não um detector de erro dentro da família, e custa sucessos: 214 sucessos rejeitados no LOFO a q90. Não há economia de tokens a alegar: rejeitar não executa nenhuma alternativa, e o custo da estratégia de contingência não foi medido.

**Ressalvas da comparação.** (a) As coberturas comparadas são próximas, não iguais (por exemplo, 0,676 contra 0,708 no LOFO); a curva completa da Figura M-F08 é a comparação adequada. (b) O "+0,0000" de $1-\hat p$ no externo, que aparece no gate (iv), não se sustenta como artefato do limiar in-sample, como esta versão dizia: com o limiar refeito por OOF interno (encerramento), o q90 continua aceitando todas as 960 gerações externas (nenhuma tem $1-\hat p$ acima do limiar, isto é, nenhuma recebe de C probabilidade de sucesso tão baixa quanto as 10 % mais baixas do OOF de treino). A constatação vale para esse ponto e essa regra; não é uma explicação causal, e não mostra que $1-\hat p$ discrimine as externas (AUC de C no externo 0,508); essa parte da comparação com D²_LW no externo não é válida, e o estado do item (iv) (DIAGNÓSTICO APENAS) não depende dela.

**Encerramento (rev1): limiares de $\hat p$ por OOF interno.** O parecer de encerramento pediu refazer os limiares de $1-\hat p$ e $1-|2\hat p-1|$ com probabilidades fora da amostra internas ao treino externo (C reajustado com escolha de C aninhada, agrupado por instância), sem usar desfechos de teste. No q90 (cobertura → risco entre aceitos): GROUP — D²_LW 0,884 → 0,482, $1-\hat p$ OOF 0,914 → 0,455, $1-|2\hat p-1|$ OOF 0,903 → 0,484; LOFO — 0,708 → 0,425, 0,866 → 0,440, 0,875 → 0,486; externo — 0,844 → 0,470, 1,000 → 0,510, 0,844 → 0,533. As coberturas realizadas continuam diferentes entre as regras, então a comparação é descritiva; a linha "LW − fail" da tabela acima compara coberturas diferentes e não sustenta superioridade de nenhuma regra. Nas curvas completas, comparando cada ponto de D²_LW com o ponto de $1-\hat p$ (limiar OOF) de cobertura mais próxima, até 0,05 de distância: GROUP: 8 pares, D²_LW com risco menor em 0, $1-\hat p$ em 8; LOFO: 5 pares, D²_LW com risco menor em 1, $1-\hat p$ em 4; externo: 4 pares, D²_LW com risco menor em 4, $1-\hat p$ em 0. As curvas se cruzam e nenhuma superioridade é afirmada. O OOF interno também não aproximou a cobertura realizada da nominal (q90 de $1-\hat p$: GROUP -0,002 (in-sample) → 0,014 (OOF); LOFO -0,016 (in-sample) → -0,034 (OOF)). O gate (iv) não muda. Detalhes, empates no limiar, rejeitados, falhas e custos entre rejeitados: `ADENDO_ENCERRAMENTO_02BM.md` §4 e Figura M-F11.

Custos observados e falhas entre rejeitados no q90 da execução congelada (o protocolo pedia e a versão original não exibia):

| scheme | score | n | n_accepted | coverage | risk | fail_rejected | successes_rejected | tokens_accepted_mean | tokens_rejected_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | LW | 2160 | 1910 | 0.8843 | 0.4822 | 0.58 | 105 | 87.444 | 89.056 |
| GROUP | E | 2160 | 1930 | 0.8935 | 0.4746 | 0.6522 | 80 | 85.3964 | 106.378 |
| GROUP | kNN | 2160 | 2010 | 0.9306 | 0.4905 | 0.5333 | 70 | 88.9134 | 70.44 |
| GROUP | fail | 2160 | 1940 | 0.8981 | 0.4433 | 0.9364 | 14 | 84.8046 | 112.55 |
| GROUP | err | 2160 | 1945 | 0.9005 | 0.4823 | 0.5953 | 87 | 88.218 | 82.3163 |
| LOFO | LW | 2160 | 1530 | 0.7083 | 0.4248 | 0.6603 | 214 | 85.2569 | 93.3952 |
| LOFO | E | 2160 | 1480 | 0.6852 | 0.4588 | 0.5691 | 293 | 79.1074 | 106.181 |
| LOFO | kNN | 2160 | 1100 | 0.5093 | 0.3555 | 0.6368 | 385 | 81.7973 | 93.684 |
| LOFO | fail | 2160 | 1910 | 0.8843 | 0.4476 | 0.844 | 39 | 83.4518 | 119.556 |
| LOFO | err | 2160 | 1905 | 0.8819 | 0.4829 | 0.5725 | 109 | 88.7281 | 79.4314 |
| EXT | LW | 960 | 810 | 0.8438 | 0.4704 | 0.7267 | 41 | 83.337 | 60.1 |
| EXT | E | 960 | 900 | 0.9375 | 0.4922 | 0.7833 | 13 | 81.1856 | 57.5167 |
| EXT | kNN | 960 | 690 | 0.7188 | 0.5551 | 0.3963 | 163 | 80.1159 | 78.6593 |
| EXT | fail | 960 | 960 | 1 | 0.5104 | ND | 0 | 79.7062 | ND |
| EXT | err | 960 | 860 | 0.8958 | 0.5233 | 0.4 | 60 | 80.7395 | 70.82 |

| scheme | family | n | failure_rate | accepted_q90_LW | risk_accepted |
| --- | --- | --- | --- | --- | --- |
| EXT | X01 | 240 | 0.675 | 0.417 | 0.6 |
| EXT | X02 | 240 | 0.767 | 1 | 0.767 |
| EXT | X03 | 240 | 0.529 | 0.958 | 0.522 |
| EXT | X04 | 240 | 0.071 | 1 | 0.071 |
| GROUP | F01C | 360 | 0.553 | 0.694 | 0.544 |
| GROUP | F04 | 360 | 0.239 | 1 | 0.239 |
| GROUP | F07 | 360 | 0.633 | 0.778 | 0.664 |
| GROUP | F08 | 360 | 0.997 | 0.917 | 1 |
| GROUP | F10 | 360 | 0.233 | 0.917 | 0.221 |
| GROUP | F12 | 360 | 0.306 | 1 | 0.306 |
| LOFO | F01C | 360 | 0.553 | 0.194 | 0.486 |
| LOFO | F04 | 360 | 0.239 | 0.944 | 0.244 |
| LOFO | F07 | 360 | 0.633 | 0.611 | 0.636 |
| LOFO | F08 | 360 | 0.997 | 0.583 | 1 |
| LOFO | F10 | 360 | 0.233 | 0.917 | 0.221 |
| LOFO | F12 | 360 | 0.306 | 1 | 0.306 |

Por condição (adendo; média das famílias, todas com o mesmo número de gerações por condição; tabela por família × condição em `analysis/m08_by_condition.csv`):

| scheme | style | contract | failure_rate | accepted_q90_LW | risk_accepted_LW | accepted_q90_fail | risk_accepted_fail |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EXT | concise | plain | 0.508 | 0.708 | 0.448 | 1 | 0.508 |
| EXT | concise | structured | 0.55 | 0.833 | 0.504 | 1 | 0.55 |
| EXT | detailed | plain | 0.508 | 0.833 | 0.442 | 1 | 0.508 |
| EXT | detailed | structured | 0.475 | 1 | 0.475 | 1 | 0.475 |
| GROUP | concise | plain | 0.45 | 0.852 | 0.451 | 0.87 | 0.449 |
| GROUP | concise | structured | 0.491 | 0.981 | 0.497 | 0.907 | 0.49 |
| GROUP | detailed | plain | 0.524 | 0.889 | 0.505 | 0.972 | 0.52 |
| GROUP | detailed | structured | 0.509 | 0.815 | 0.502 | 0.843 | 0.502 |
| LOFO | concise | plain | 0.45 | 0.574 | 0.265 | 0.972 | 0.447 |
| LOFO | concise | structured | 0.491 | 0.815 | 0.504 | 0.898 | 0.49 |
| LOFO | detailed | plain | 0.524 | 0.722 | 0.482 | 0.954 | 0.525 |
| LOFO | detailed | structured | 0.509 | 0.722 | 0.493 | 0.713 | 0.415 |

A Figura M-F08 traz as curvas risco–cobertura (em cima) e o Brier seletivo de C (embaixo) para cada escore, com pontos nos quantis de treino 50, 60, 70, 80, 90, 95, 99 e 100; a linha tracejada é aceitar todos. Curva mais baixa à mesma cobertura é melhor.

<p align="center">Figura M-F08 - Risco–cobertura e Brier seletivo</p>

![Risco–cobertura e Brier seletivo](../02bm_v1/figures/MF08_risk_coverage.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

Custo de cálculo (CPU desta máquina): referências, escores e limiares das 12 dobras em 0.18 s. Os atributos de entrada vêm dos logits da primeira posição, já gravados no 02-B; em uso futuro, obtê-los exige um prefill do modelo por prompt, que não é custo zero e não foi medido aqui.

### 6.6 M09: diagnóstico de F08

**Pré-geração.** Avaliada pela referência sem ela (LOFO), F08 tem D²_LW mediana 6.10 (IQR 4.84) e 25 % das variantes acima do q95; a família mais atípica é F01C (mediana 13.14, 58 % sinalizadas); pela mediana, F08 vem em segundo, e F07 tem mais variantes sinalizadas que F08 (33 %) com mediana menor (5.40). Quando F08 está na referência (dobras GROUP), suas variantes não se destacam (mediana 3.33, nenhuma acima do q95).

**Pós-geração** (diagnóstico de comportamento, outra escala, nunca preditor): pela referência de células sem a família, F08 é de longe a mais atípica (mediana 35.9, contra 1.4–4.4 nas demais).

**Interpretação.** F08 é atípica no que o modelo **faz**, não no que o prefixo **mostra** antes de gerar: os quatro atributos pré-geração não antecipam a falha de F08. F08 continua no primário e não é rejeitada automaticamente.

F08 por estilo e contrato (LOFO, D²_LW; limiar q95 da referência sem F08 = 9,867):

| style | contract | n | sinalizadas_q95 (contagem) | proporção | mediana |
| --- | --- | --- | --- | --- | --- |
| concise | plain | 9 | 9 | 1 | 14.107 |
| concise | structured | 9 | 0 | 0 | 7.711 |
| detailed | plain | 9 | 0 | 0 | 4.551 |
| detailed | structured | 9 | 0 | 0 | 5.249 |

Na versão original a coluna `sinalizadas_q95` era a proporção (média do indicador), não a contagem: o "1" de concise/plain significava 9/9. Recontagem a partir dos escores LOFO e do limiar: 9 de 36 sinalizadas, soma dos quatro estratos = 9, igual à taxa de 25 % do §6.2. As duas tabelas eram consistentes; o rótulo estava errado.

Erro preditivo por família no LOFO (resposta primária). F08 tem 1 evento em 360 gerações: a AUC dessa família é instável e não interpretável.

| family | Brier_C | Brier_D_LW | AUC_C | AUC_D_LW | events_C | events_D_LW |
| --- | --- | --- | --- | --- | --- | --- |
| F01C | 0.2882 | 0.3388 | 0.5116 | 0.5235 | 161 | 161 |
| F04 | 0.2049 | 0.2048 | 0.5036 | 0.5036 | 274 | 274 |
| F07 | 0.2672 | 0.2877 | 0.5731 | 0.5429 | 132 | 132 |
| F08 | 0.2009 | 0.1856 | 0.5627 | 0.4373 | 1 | 1 |
| F10 | 0.1693 | 0.1691 | 0.6947 | 0.6965 | 276 | 276 |
| F12 | 0.2536 | 0.2685 | 0.644 | 0.6496 | 250 | 250 |

A Figura M-F09 separa as duas escalas: à esquerda, D²_LW pré-geração de cada variante de desenvolvimento pela referência sem a própria família (F08 em vermelho); à direita, D²_LW pós-geração de cada célula variante × temperatura pela referência de células sem a família. Os traços pretos são medianas.

<p align="center">Figura M-F09 - Diagnóstico de F08 antes e depois da geração</p>

![Diagnóstico de F08 antes e depois da geração](../02bm_v1/figures/MF09_F08_diagnostic.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

### 6.7 M10: robustez da referência

| variant | n | spearman_vs_primary | flag95_agreement | flag95_rate | score_median | kappa_lw | shrinkage | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| primária: 4 atributos, todas as 216 variantes dev, padronização média/DP | 312 | 1 | 1 | 0.0673 | 2.7125 | 140.909 | 0.0124 | ND |
| referência sem F01C | 312 | 0.8813 | 0.9103 | 0.1442 | 3.4455 | 115.248 | 0.0167 | ND |
| referência sem F04 | 312 | 0.8869 | 0.9776 | 0.0449 | 3.0179 | 104.96 | 0.0176 | ND |
| referência sem F07 | 312 | 0.9618 | 0.9295 | 0.1378 | 2.8046 | 162.108 | 0.0135 | ND |
| referência sem F08 | 312 | 0.9354 | 0.9391 | 0.0641 | 2.7642 | 115.939 | 0.0166 | ND |
| referência sem F10 | 312 | 0.9719 | 0.9712 | 0.0705 | 2.7836 | 128.495 | 0.014 | ND |
| referência sem F12 | 312 | 0.9989 | 0.984 | 0.0513 | 2.3931 | 137.447 | 0.0131 | ND |
| 3 atributos informacionais (sem T_in) | 312 | 0.8213 | 0.9519 | 0.0769 | 2.1278 | 170.341 | 0.0064 | ND |
| padronização robusta (mediana/IQR) | 312 | 0.9946 | 0.9776 | 0.0513 | 2.5468 | 83.374 | 0.0229 | ND |
| referência por média de instância (54 linhas) | 312 | 0.9809 | 0.7756 | 0.2917 | 3.8754 | 69.5381 | 0.0358 | ND |
| OAS em vez de Ledoit–Wolf | 312 | 0.9976 | ND | ND | 2.6143 | 140.909 | 0.0124 | sem limiar OOF para OAS |
| Mahalanobis convencional (sem shrinkage) | 312 | 0.9733 | 0.9551 | 0.0801 | 3.1636 | 140.909 | 0.0124 | ND |
| pseudoinversa (sensibilidade) | 312 | 0.9733 | 0.9551 | 0.0801 | 3.1636 | 140.909 | 0.0124 | ND |

**Achado.** A ordenação é estável pelo critério pré-especificado (Spearman ≥ 0,80) nas variantes avaliadas: retirar uma família da referência mantém o Spearman com a referência completa entre 0.881 e 0.999 (mediana 0.949) e a concordância da sinalização q95 entre 0.910 e 0.984. Padronização robusta, OAS e Mahalanobis convencional quase não mudam a ordenação. O que mais muda é tirar $T_{in}$ (Spearman 0.821) e usar médias de instância, que sinalizam 29,17 % das variantes (concordância da sinalização com a primária 77,56 %), o que é compatível com a perda, nessa referência, da variação entre variantes da mesma instância. A concordância global é inflada pelos negativos, que predominam; o Jaccard das variantes sinalizadas (Figura M-F12, adendo de encerramento §5) mede a coincidência dos positivos e vai de 0,23 a 0,76 contra a primária. Não se afirma estabilidade universal da referência; OAS fica ND por não ter limiar. Na predição, D_LW3 e D_LW_loio também não cumprem o critério (tabela do §6.4). O desenho é balanceado, logo pesos iguais por família ou instância coincidem com a análise primária.

A Figura M-F10 mostra, para cada variante da referência, o Spearman de D²_LW com a referência primária nas 312 variantes (barras) e a concordância da sinalização q95 (losangos); a linha tracejada é o limiar de estabilidade pré-especificado (0,80).

<p align="center">Figura M-F10 - Sensibilidade da referência</p>

![Sensibilidade da referência](../02bm_v1/figures/MF10_reference_sensitivity.png)

Fonte: elaboração própria a partir de `analysis/` desta campanha (dados reais do 02-B, sem nova inferência).

## 7. Gates

### 7.1 Gate computacional

Execução principal:

| verificação | observado | esperado | ok | nota |
| --- | --- | --- | --- | --- |
| auditoria da origem (todas as linhas) | 23/23 | 23/23 | True |  |
| invariância dos atributos nas 10 gerações | {'prompt_tokens': 0.0, 'H_raw_first': 0.0, 'pmax': 0.0, 'margin': 0.0} | {'prompt_tokens': 0.0, 'H_raw_first': 1e-05, 'pmax': 1e-06, 'margin': 1e-06} | True |  |
| um hash de prefixo por variante | 1 | 1 | True |  |
| prefix_features / cell_outcomes / generation_outcomes | 312/624/3120 | 312/624/3120 | True |  |
| variantes dev / externas | 216/96 | 216/96 | True |  |
| uma predição por run_id × modelo × esquema × resposta | 0 | 0 | True |  |
| modelos sem previsão finita (ND declarados) | nenhum | — | True | informativa: gravada com ok fixo na execução principal (não podia falhar); substituída por verificação real no adendo |
| reprodução A/B/C do 02-B (Brier, AUC, C) | máx \|ΔBrier\| 7.4e-15; máx \|ΔAUC\| 2.2e-16; C iguais 135/135 | ≤ 1e-09 | True |  |
| teste metamórfico em dados reais (holdout perturbado não altera objetos do treino) | True | True | True |  |
| manifesto da origem idêntico antes/depois | 9426 arquivos | 9426 arquivos iguais | True |  |
| torch/transformers não carregados | [] | [] | True |  |
| fórmula LW = (1−λ)S + λ tr(S)/p I | máx erro 0 | ≤ 1e−12 | True |  |
| rótulos e custos iguais aos históricos | generation_outcomes = records.csv | igual | True | informativa: gravada com ok fixo na execução principal (não podia falhar); substituída por verificação real no adendo |

Adendo pós-revisão (D48), verificações reais (6/6 OK):

| verificação | observado | esperado | ok |
| --- | --- | --- | --- |
| referências reconstruídas = limiares salvos | máx \|Δ\| 3.6e-15 | ≤ 1e-09 (tolerância de reprodução congelada) | True |
| rótulos e custos de generation_outcomes = records.csv do 02-B (verificação real) | todos iguais | success, normalized_success, truncated, prompt_tokens, output_tokens, total_tokens, outcome, family, instance, temperature, seed | True |
| previsões finitas em todas as combinações (verificação real) | 99/99 | 99/99 | True |
| teste metamórfico em todas as 12 dobras externas (C e D_LW) | 12/12 | 12/12 | True |
| tabelas da tentativa 1 (gravadas antes da falha) idênticas às da execução válida, exceto colunas de tempo | 19 iguais; diferentes: nenhuma | todas iguais | True |
| testes unitários (pytest, tabela test_results.csv) | 30/30 passaram; código 0 | todos; código 0 | True |

Figuras: 10/10 com número de marcas conferido contra os dados (`analysis/figure_checks.csv`). Estado: **COMPUTACIONAL_COMPLETO**. O estado se apoia nas 11 verificações reais da execução principal e nas 6 do adendo; as 2 linhas gravadas com ok fixo não contam e não entram em nenhum gate (o gate científico não usa verificações de integridade nem o bootstrap com reajuste, nem o agrupado nem o superado).

### 7.2 Gate científico (regras congeladas em `PROTOCOL_02BM.md` §9)

| item | estado | evidencia |
| --- | --- | --- |
| (i) estabilidade geométrica | DIAGNÓSTICO APENAS | ajustes LW finitos/posto completo/κ≤1e8/resíduo≤1e−10: True; κ_LW máx 162.1; resíduo máx 4.6e-16; Spearman mediano (sem uma família vs completa) 0.949 |
| (ii) diagnóstico de atipicidade (proxy de novidade) | NÃO DEMONSTRADO | AUC de origem média 0.511 [0.457; 0.564]; taxa > q95: externas 0.098 vs dev retidas 0.050 |
| (iii) valor incremental de predição (D_LW vs C) | NÃO DEMONSTRADO | GROUP: cumpre=False (BS D_LW 0.1949 vs C 0.1942; AUC 0.769 vs 0.772); LOFO: cumpre=False (BS D_LW 0.2424 vs C 0.2307; AUC 0.687 vs 0.696); EXT: cumpre=False (BS D_LW 0.2957 vs C 0.3000; AUC 0.524 vs 0.508) |
| (iv) utilidade exploratória de abstenção (q90 de treino) | DIAGNÓSTICO APENAS | GROUP: redução D²_LW +0.0113 [-0.0030; +0.0275], cobertura 0.884; 1−p̂ +0.0502; LOFO: redução D²_LW +0.0687 [+0.0357; +0.1012], cobertura 0.708; 1−p̂ +0.0459; EXT: redução D²_LW +0.0400 [+0.0086; +0.0734], cobertura 0.844; 1−p̂ +0.0000 |
| (v) necessidade de confirmação em famílias inéditas | NÃO DEMONSTRADO | as 4 famílias externas já foram examinadas no 02-B; nenhuma afirmação de validação é possível sem famílias inéditas |

## 8. Discussão

**Achado.** A geometria dos quatro atributos é numericamente estável pelos critérios pré-especificados (o que não é validade preditiva), mas a distância ao centro não acrescenta informação preditiva ao modelo C: D_LW empata com C em instâncias novas, piora em famílias novas e melhora pouco nas externas, sem vencer a prevalência. A associação entre distância e sucesso aparece no agregado entre famílias, não é causal e não é detectável dentro delas. Como sinal de abstenção, D²_LW só reduz o risco quando rejeita famílias novas inteiras, e, nas curvas risco–cobertura, D²_LW e a probabilidade prevista por C se cruzam, sem superioridade de nenhuma (descritivo).

**Interpretação (hipóteses explicativas do resultado negativo, não testadas como causas).** (1) **Redundância:** $D^2$ é função determinística dos mesmos atributos que C já recebe, e dois componentes explicam mais de 93 % da variância; a logística já usa essas direções linearmente, e a distância acrescenta só uma não linearidade radial. (2) **Composição entre famílias:** a distância parece capturar sobretudo a região ocupada por cada família, e nada indica que a taxa de sucesso de uma família nova siga a da região que ela ocupa. (3) **Novidade não periférica:** as famílias externas, exceto X01, caem no centro da nuvem (AUC de origem ≈ 0,5); "longe do centro" não identificou "família nova"; o kNN, que olha a vizinhança local, teve AUC de origem maior neste conjunto (exploratório, IC sem ajuste de multiplicidade, origem externa é proxy; não promovido). (4) **Desfecho dominado pela tarefa:** sucesso e falha parecem depender sobretudo do conteúdo da tarefa (F08 falha quase sempre), que os atributos da primeira posição do prefixo não captaram nestes dados. (5) **Poucas famílias:** seis famílias de desenvolvimento limitam qualquer generalização entre famílias.

**Comparação.** O 02-B já tinha concluído que as características pré-geração não são úteis pelo critério pré-registrado; o 02-B.M chega ao mesmo quadro e mostra que reorganizá-las como distância multivariada não resolve. O precedente citado pelo protocolo (Lee et al., 2018) usa representações internas de alta dimensão de redes neurais, não quatro escalares da primeira posição; os resultados não são diretamente comparáveis.

**Limitação.** Ver §9; o ponto central é que tudo isto é retrospectivo, sobre famílias já vistas.

## 9. Limitações

1. Reanálise retrospectiva: os escores e os critérios foram escolhidos depois do 02-B, e as externas já tinham sido examinadas. Nenhum resultado é confirmação externa independente.
2. Seis famílias de desenvolvimento e quatro externas: os intervalos por bootstrap de instâncias condicionam às famílias observadas e não garantem nada para famílias novas.
3. O bootstrap de previsões fixas não mede a incerteza de treinamento; o bootstrap com reajuste agrupado (B = 100, adendo D48) mede, mas só para GROUP, resposta primária, C e D_LW. A versão congelada desse bootstrap tinha vazamento e foi superada.
3a. IC marginais não ajustados para multiplicidade; só D_LW − C na resposta primária é pré-especificado. A AUC agrupada do critério reflete sobretudo diferenças entre famílias (§6.4).
3b. Na sensibilidade LOIO, a diferença de tamanho entre a referência de treino (n − 4 variantes) e a de avaliação (n) não foi calibrada, como o protocolo pedia; o teste metamórfico cobre as 12 dobras externas para C e D_LW, não a escolha interna de cada modelo.
4. Os limiares são quantis empíricos de referências pequenas (172–216 variantes; cerca de 173 nas referências internas); não há cobertura formal nem equivalência com cartas de controle.
5. Truncamento e F08 têm pouquíssimos eventos em alguns recortes (truncamento externo: 3; sucesso de F08: 1/360); AUC, ECE e inclinação de calibração nesses recortes são instáveis ou ND.
6. Os atributos vêm de um único modelo (Qwen2.5-Coder-1.5B, FP16, GPU); outro modelo, outra precisão ou outro template mudam os atributos.
7. O M08 mede o que seria aceito ou rejeitado; não mede o resultado de uma estratégia alternativa para os rejeitados.
8. Na execução congelada, os limiares de $1-\hat p$ usam probabilidades in-sample do treino (as previsões internas fora da amostra de C não foram calculadas), por isso as coberturas realizadas diferem das nominais. O encerramento refaz esses limiares com OOF interno aninhado, como sensibilidade; as coberturas continuam desiguais entre regras, e o desvio da cobertura nominal não diminuiu.
9. As referências bibliográficas vêm do protocolo e não foram conferidas em fonte primária nesta etapa.

## 10. Decisões metodológicas não solicitadas e desvios

| decisao | escolha |
| --- | --- |
| valor do atributo por variante | geração de menor run_id, após a verificação de invariância nas 10 gerações |
| divisão GROUP | herdada do 02-B: GroupKFold(5) nas 2160 linhas dev ordenadas por run_id; mapa instância → dobra reutilizado por prefixo |
| tolerâncias | pmax/margem 1e−6; H_raw_first 1e−5 bits; constância 1e−12; κ 1e8; reprodução 1e−9 |
| limiar do gate de abstenção | q90 de treino (q95 é o limiar descritivo de atipicidade) |
| bootstrap com reajuste | B = 100, só GROUP × sucesso normalizado × {C, D_LW}, por custo; o procedimento congelado (cópias como grupos distintos) vazava e foi superado pela versão agrupada (D48) |
| ECE | bins fixos [0; 0,1; …; 1]; o ECE por decis do 02-B é recalculado só para conferir a reprodução |
| limiar dos escores de p̂ em M08 | quantis das probabilidades in-sample do treino (o modelo C não tem OOF interno de p̂) |
| parecer do 02-B | MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md ausente na execução; recuperado depois (SHA-256 b8589a71…) e aplicado no adendo `02B-addendum-1.0.0` |
| dispositivo | CPU; nenhuma operação desta etapa requer aceleração, logo o fallback GPU→CPU não é acionado; torch não é importado |

Desvios: **D46**: a tentativa 1 falhou por erro de código no M08 (`tp.quantile`); as tabelas de M01–M07 que ela gravou não foram lidas antes da correção e são idênticas às da execução válida (exceto colunas de tempo); corrigido, teste sintético de ponta a ponta acrescentado, mesmo run-id, tentativa preservada. **D47**: parecer do 02-B ausente. **D48** (pós-revisão adversarial, depois de ver os resultados): bootstrap com reajuste refeito com as cópias de cada instância no mesmo grupo (a versão congelada vazava e fica preservada como superada); acrescentados `test_results.csv`, métricas por instância e M08 por família × condição; as duas verificações de integridade gravadas com ok fixo foram substituídas por verificações reais, e o teste metamórfico foi estendido às 12 dobras. Na primeira rodada do adendo, duas das suas próprias verificações reprovaram por desenho (igualdade exata em vez da tolerância de reprodução 1e−9; coluna de tempo na comparação) e foram corrigidas antes da exportação; a saída dessa rodada está em `logs/`. Nenhum critério, limiar de decisão, semente ou tolerância da análise principal foi alterado depois de ver resultados, e a execução principal não foi recalculada. **Encerramento (rev1):** o parecer de encerramento aceitou tecnicamente D46 e D48 como correções documentadas, condicionadas à preservação da tentativa e das versões; esta revisão usa o identificador `02BM-closing-1.0.0`, mantém o run-id `02bm_v1` e preserva os manifestos antigos.

## 11. Conclusão e recomendação ao 02-C

Com a integridade aprovada, a resposta às hipóteses é: H1 em parte (covariância relevante; regularização desnecessária para a estabilidade); H2 não demonstrada como detecção de novidade (externas no centro; F08 atípica só depois da geração); H3 não demonstrada (D_LW sem ganho sobre C e sem vantagem sobre D_E); H4 só diagnóstica (abstém sobretudo por família nova; as curvas de D²_LW e de $1-\hat p$ se cruzam, sem superioridade de nenhuma); H5 continua proposta futura.

**Recomendação proposta ao avaliador: PASS COM RESSALVAS** para o 02-B.M como estudo computacional íntegro com resultado negativo. Para o 02-C: não incorporar Mahalanobis como preditor, regra de abstenção ou filtro de tarefas; manter o plano de 144 gerações e a regra GPU→CPU. Se a geometria for retomada (seleção de candidatos no DOE, robustez elipsoidal, monitoramento), isso exige experimentos próprios e famílias inéditas. O kNN como sinal de novidade é uma hipótese gerada aqui, não validada.

**Decisão humana registrada (rev1).** Texto do responsável, 16/12/2026: "Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos." (`decisions/02BM_encerramento.md`). O responsável também pediu que não se fizessem novos experimentos de Mahalanobis ou kNN e que a fundamentação matemática fosse preservada para usos futuros (referencial consolidado v1.1). Isso não autoriza o 02-C.

**Recomendações técnicas do parecer de encerramento (não são decisão humana):** encerrar a linha preditiva neste desenho; tratar o kNN como hipótese exploratória para estudo prospectivo independente, fora do 02-C; aceitar tecnicamente D46 e D48 como correções documentadas. A aceitação humana de D46/D48 continua pendente.

## 12. Perguntas ao avaliador (originais; as respostas técnicas estão no parecer de encerramento, e a decisão humana se limita ao parágrafo acima)

1. Aceita o resultado negativo de D_LW como encerramento da linha "Mahalanobis como preditor pré-geração", ou quer um teste em famílias inéditas antes?
2. O sinal do kNN (novidade e LOFO) merece estudo próprio com famílias novas, ou fica só registrado?
3. O parecer do 02-B (`MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md`) precisa ser fornecido para que as correções obrigatórias sejam feitas; o arquivo não está no projeto. **(rev1: recuperado depois e aplicado no adendo `02B-addendum-1.0.0`.)**
4. Aceita D46 (correção de execução com o mesmo run-id) e D48 (adendo pós-revisão, com o bootstrap agrupado substituindo o congelado), ou prefere reexecução completa com novo run-id?
5. A extensão v1.1 do referencial deve ser incorporada ao documento principal numa versão 1.1 completa?

## 13. Adendo estatístico

O analisador obrigatório (`analise_estatistica.py`, modo `grupos`, uso `explicacao`) foi rodado em 9 comparações do Brier por instância, pareadas por instância (D_LW contra C, D_E e C_quad, em cada esquema). Códigos de saída: [0]. Vereditos: GROUP D_LW − C: SEM PROBLEMAS DETECTADOS; GROUP D_LW − D_E: SEM PROBLEMAS DETECTADOS; GROUP D_LW − C_quad: COM RESSALVAS; LOFO D_LW − C: SEM PROBLEMAS DETECTADOS; LOFO D_LW − D_E: SEM PROBLEMAS DETECTADOS; LOFO D_LW − C_quad: COM RESSALVAS; EXT D_LW − C: SEM PROBLEMAS DETECTADOS; EXT D_LW − D_E: COM RESSALVAS; EXT D_LW − C_quad: SEM PROBLEMAS DETECTADOS. Achados (ERRO/AVISO) e entradas: `ADENDO_ANALISE_ESTATISTICA_02BM.md` e `analysis/stats/`.

## 14. Inventário de arquivos da campanha (SHA-256)

Os relatórios, o ZIP e o manifesto externo têm seus hashes em `EXPORT_MANIFEST_02BM.json`, fora do ZIP, para evitar hash circular.

| arquivo | bytes | SHA-256 |
| --- | --- | --- |
| data/cell_outcomes.csv | 88378 | 0bec74f25a1ca9f103a0c352810cd17394d65c19d2f183e2a619f4a57c4724ef |
| data/generation_outcomes.csv | 958557 | 73890f980260e3a021f5504196844a37a1f8baf9f3d0d86adf632539933face2 |
| data/prefix_features.csv | 82418 | d7ffa9359d6fbe1d921063e9348ae2758d4ae049c8c640d5589627f8d82def86 |
| analysis/addendum.json | 207 | 2955d7cd570e6be4bb595c28572a7c3cc18551ceb4c1e96ffe89a2934a68c6ad |
| analysis/audit_source.csv | 2074 | 780732819fdae4c308806f5a5b1fb70343696336a1e45482254d501ff803b7d8 |
| analysis/balance.json | 207 | 819e5e1e07acc96943e71a0aff9b9c56d41e4f6d0efc8b110d5d006d1e015c44 |
| analysis/bootstrap_deltas.csv | 30653 | 941cd22b0d5fc55e8cd1a2e76b3d1ccf4345f5fee1a30742d809dad8ea058367 |
| analysis/covariance_diagnostics.csv | 23938 | 289a253951aa1001df11db1bf99588a79847dbd53a7d60ab00aefd2008ae0535 |
| analysis/criteria.csv | 5445 | 8da47c56b413b3dce2590ee55616f02f48a931d229abb38a4e6d3ab12a6d1a79 |
| analysis/decisions.csv | 1084 | 4d6ef5fadfa1ae8ef82f6cdd9b92ce50f3f7db8794f90a7addfe5ec37c913ac8 |
| analysis/distance_scores.csv | 4807044 | 1452dfdd26c97bd9822ec7caf191ea4e867d2c1d956e5c439e03b2c55a511da8 |
| analysis/family_diagnostics.csv | 21944 | ca8254637cc22a98d1807cfb08283472b32df66c11b10467c0cec6add10d07ae |
| analysis/figure_checks.csv | 243 | 621e7406e07401bfc07a316f4fcdb88efe6c5fc25334fe6325951f7ffbe4ded3 |
| analysis/fit_coefficients.csv | 220171 | 153be485b948e2451fbddd586fe815747063172a33c40f3f912f691ea4a0c6e4 |
| analysis/fold_assignment.csv | 183901 | 8de3326963e643f983b99893002952d0009afb92c445987d48f727f9707df7a4 |
| analysis/fold_manifest.csv | 6877 | b0b4f102cb0c3e19ce83e7c981d753a70abae95f6e1a20939a29175821493a60 |
| analysis/gate_scientific.csv | 1216 | 58a37d8f0bc6989ee20762dc9a94fa45435d16397fe1a674f49eb63cf08f494f |
| analysis/integrity_addendum.csv | 1212 | 3e0ce9398109b26e20b9e14e36c735f2d2ae2bb8a05b555c6d29bc0a1f55c486 |
| analysis/integrity_checks.csv | 1224 | a651bfcc2155652d33b3ecfb28d0a71de66b9fdd392a93680da570e819f13887 |
| analysis/m05_origin.csv | 613 | 42049fddadc3d3919ae4801a16ddb341bf4a74cd50fcb6cbf19ace199732cb1e |
| analysis/m05_origin_folds.csv | 3145 | bd7a28085e4c4c69e7fb51a4669126bba20bdf59968394b9a92c266500ce6346 |
| analysis/m06_association.csv | 10875 | ad1b39de83ba0c9d9ac5542479c0d7a9376e20bc48bdcb3f6184ccbdab742175 |
| analysis/m06_quintiles.csv | 3906 | 0a8fd8e655e8a9ec3f0eccebc938fb8b49a7f71d6788a217975d622849467ff0 |
| analysis/m08_abstention.csv | 1210 | 84b63d65a27a8b14127ce77263847c86b9c81b6e91322a0a4156cdaedc5ea99f |
| analysis/m08_by_condition.csv | 5690 | 8335c81af3d75405f1655d6abfe4f40ab0021083323825964dffee0ae33975a2 |
| analysis/m08_by_family.csv | 1080 | c948533d32d038b943c422f4099dcea1ba14ef931350358dc642ca0ebd4cf3a4 |
| analysis/m08_scores.csv | 1417 | 506cbb8f38a6d11c770bf0ce8798f3744a5b4f93e50a47753c3875e59887cb57 |
| analysis/model_predictions.csv | 20606406 | a5224a13bcae1126f261c27c0a3cdd12455b702afa14eb54dadd4b079a1a7cb2 |
| analysis/oof_variant_scores.csv | 202884 | d06cd6e015fb570323023a59ef1898c0d8e2da9885a4f5c92c47708e47f32184 |
| analysis/p_thresholds.csv | 18884 | cf8028371802396a393dfb41333db8ff59c4cabe60675b1a1d1d7635430b5ef4 |
| analysis/post_gen_scores.csv | 173456 | a4dcae0442fde234afef2c92cd7c28c755ebf7ae920c1969233d09f636d95c1a |
| analysis/pred_metrics.csv | 28421 | 3a712817ba2ec24fa68d075a986bcaa5b56b666bf2216be2e65e631ae5803ecd |
| analysis/pred_metrics_family.csv | 103295 | 2b92977e076bae3f37f2c31326c3bee40075d7a00b508241152cf64372137f15 |
| analysis/pred_metrics_instance.csv | 244003 | 444cff21f29f29035f0864f431dae41874d3f969299a002925c8cbf22215c6b2 |
| analysis/pred_reliability.csv | 58418 | 0df61b283b7d36c4386ef43441ec0e9fd6f4efa5d5f7862ac90f208432d4969c |
| analysis/refit_bootstrap.csv | 14618 | c25644742c653a3854645e7a719f1e8c66c62dcbb215d7e2aefd35849065960e |
| analysis/refit_bootstrap_grouped.csv | 14509 | 48dafe6e8a23c1a9160dab03a39025bbdd1f3792b0c971885d478619b5159606 |
| analysis/reproduction_abc.csv | 18476 | bbab1e77c0c051db3b15520f3baca23b67e73159d9cd6cf2047f77b09e47ef7d |
| analysis/risk_coverage.csv | 16787 | 11a7f4aa2ed905dd09df76e3b1c42fbf544bb1892aa2196fc9b521945fbe26dd |
| analysis/runtime.csv | 480 | 630d5b7643115c7dfe56672fe31d78a06f4632135cdacfefcdf8e088cb497417 |
| analysis/runtime_addendum.csv | 108 | ebcde68d74db1d35dc8438968d507c98eeebec2fb307169feb451e4d1e0ef729 |
| analysis/sensitivity.csv | 2606 | fbb1ddca98acc10dfd3f34c4104600f2c5dbfd3013c93056b6398ab591d62259 |
| analysis/source_manifest_after.json | 1191524 | 5ba010c6277a1ccc4263ee584fc1f36cdb671473e4e9b40d36df8265b7a745a1 |
| analysis/source_manifest_before.json | 1191524 | 5ba010c6277a1ccc4263ee584fc1f36cdb671473e4e9b40d36df8265b7a745a1 |
| analysis/stats/in_EXT_DLW_vs_C.csv | 1467 | b0d62d7c2f3520adf71e8af6e53a34e1a761e01bd3ad337f2607e32adc483704 |
| analysis/stats/in_EXT_DLW_vs_C_quad.csv | 1583 | d9b87c42503c5fd26bea7f436a29887aec0cd9e9e07d36a809e5190d048e1be9 |
| analysis/stats/in_EXT_DLW_vs_D_E.csv | 1511 | 6e2668350c1811f05ee89ec67e2eed21dd9118692bcc77e47b64e49c3aa743bf |
| analysis/stats/in_GROUP_DLW_vs_C.csv | 3304 | deaac6b0246e4200be85ee630c5a204a162c53b33e16707524c06af0d0475abb |
| analysis/stats/in_GROUP_DLW_vs_C_quad.csv | 3571 | 7e32c446f38ba2b213fa06297cc45ad1f5b64c12810f56e4bac51e8e9dc8fa23 |
| analysis/stats/in_GROUP_DLW_vs_D_E.csv | 3409 | 3ecddee10ece8a7a56403006392b78b4a28a42de78ad8776e7f298c388768aea |
| analysis/stats/in_LOFO_DLW_vs_C.csv | 3302 | 7867ed2f15f7cace043302110939a8a6f5002a3c1b35395dae3fa41307cadfa3 |
| analysis/stats/in_LOFO_DLW_vs_C_quad.csv | 3565 | b70f7bc51d7bf9958d83a8d82793546a1f5eec42f212c5747d9361eed074da37 |
| analysis/stats/in_LOFO_DLW_vs_D_E.csv | 3396 | 4425a52d3a4852c0151c7430acd96ddd5afb11e0d37b9cbfd67c32152fb1e7f0 |
| analysis/stats/passo02bm_EXT_DLW_vs_C.json | 702 | 2814fc4f181e539a203412e3d7bd25cb862fef8cd49be06d97b2eb68d2bf42ee |
| analysis/stats/passo02bm_EXT_DLW_vs_C.md | 1063 | bf360fdf10879004150ccd7cf5c9d2825b4c38e2c8d0365e846df466d5e256d4 |
| analysis/stats/passo02bm_EXT_DLW_vs_C_quad.json | 712 | 4d7f7a603e8a1461a27e25510cab36bd486f40b87939b58d52af4232178850a8 |
| analysis/stats/passo02bm_EXT_DLW_vs_C_quad.md | 1074 | adbaec3b998526e6fcf327626f98d2b833268fa83a0f6f3291cb4e35b758a9f5 |
| analysis/stats/passo02bm_EXT_DLW_vs_D_E.json | 943 | 6e5f8dd698758e2c94fb10978fb6760fe387e09f2afc1a5ecab6b9529e13d482 |
| analysis/stats/passo02bm_EXT_DLW_vs_D_E.md | 1222 | 159bc40d8e52ca46a634ffa7aa205185c83f96ce41bbc96c4bce6a3fe30f75ca |
| analysis/stats/passo02bm_GROUP_DLW_vs_C.json | 708 | 5327f4f5d5395e6ebe2fa008f18d3d063037385defdae19a9c03eb0d82a6372e |
| analysis/stats/passo02bm_GROUP_DLW_vs_C.md | 1069 | 0bf9a333f6c3c44e57576f78a065003ab733e06d2f89f1c6c67f96f2f5345afa |
| analysis/stats/passo02bm_GROUP_DLW_vs_C_quad.json | 955 | f8df84db0bd07bdd027f1e3389f7b71c019d5e09c6fa298ed3017cb7c5666f2a |
| analysis/stats/passo02bm_GROUP_DLW_vs_C_quad.md | 1233 | 9d7a92ac28a3df374a0a8dba5a20a1147ab3a3ba91e192bdee13efb6e6095494 |
| analysis/stats/passo02bm_GROUP_DLW_vs_D_E.json | 709 | 0e78d32c5c7e2ccdc67b7361c4e7666723e6eddfecf7c530396b1f0000644cf2 |
| analysis/stats/passo02bm_GROUP_DLW_vs_D_E.md | 1070 | 5f4050cd7fbf27b5e7aae983316ef4fef2436232e7e3d6cc53d8d12a53505825 |
| analysis/stats/passo02bm_LOFO_DLW_vs_C.json | 706 | c4023883536aa150b605f203750dd70cf9dd06242ef7833fcd35152538f6867a |
| analysis/stats/passo02bm_LOFO_DLW_vs_C.md | 1065 | 9c62762b258a5e3788e106fd0e5e2147f4e340cda876cd4957a47bad91542cee |
| analysis/stats/passo02bm_LOFO_DLW_vs_C_quad.json | 952 | 69fc0062c4080ddb0511da1c36b12d61cbafa21af907b00bbde4a6dc04caad17 |
| analysis/stats/passo02bm_LOFO_DLW_vs_C_quad.md | 1226 | 0aeb187b9793dd7fc44a06194b7bc4234cc7c76bd20cc25b96b7a33ecde27a37 |
| analysis/stats/passo02bm_LOFO_DLW_vs_D_E.json | 710 | d9d35ff1e5bbb35bd2982dad2bd82aa69ee608a9c6d1b2a429bd9e7b135ad5f3 |
| analysis/stats/passo02bm_LOFO_DLW_vs_D_E.md | 1069 | 41f58fee4283b4234df757d53d1b119f80370b75a6071592bb4d7814bdff7a61 |
| analysis/test_results.csv | 1692 | bc30bad6369c133435bc9010e62a5d2defdeea6918fb40ac7934eedde76f7607 |
| analysis/thresholds.csv | 12228 | bbe8b5224cd3e89c5812364ba54d14d1b36cd86caebb0f70c6c5eed28ad296f2 |
| figures/MF01_covariance_spectrum.png | 81046 | 4951aa492a6305ed6b3729873017f0855a1acdf4b9b237765071be64095b3712 |
| figures/MF01_covariance_spectrum.svg | 70859 | b8a393b11531cece31efce59bf5992ae07a467752d79b2761d050e893c3ccfc3 |
| figures/MF02_pca_prefixes.png | 91343 | 7ccc45211bb3f7b6da93c81f89604aed1362b995b7436e3b66ed06379de4585a |
| figures/MF02_pca_prefixes.svg | 90643 | 50aa9898a8a665bb96a9c01f9f51bf5cf66440fc8b4d208ddf1f1445b974366c |
| figures/MF03_oof_distance_by_family.png | 71372 | 4c0949f5e9179875558de9bfbe7b9ea04fabec83eb2d4c280dbaa8e4eff27d51 |
| figures/MF03_oof_distance_by_family.svg | 114153 | 151a460b341d92c9fc5843e6f8da84c6fe8f5c99111ed71caf6ba262b56e68c2 |
| figures/MF04_method_agreement.png | 125543 | 3559a81425ae74adc2fe09db0f66f8be924a417670cbce995c71421a43836962 |
| figures/MF04_method_agreement.svg | 118738 | 3a04501c3526a94a8326ccd2638eb04ef35b4c88c01e912836acd6787e6d60d5 |
| figures/MF05_distance_quintiles.png | 68793 | 4088edbe94223afbeb23e73440cb5e6429eadad0ba20b0943ce21c30d9fd4678 |
| figures/MF05_distance_quintiles.svg | 58440 | a3639b50f8310a9a4c8287a37d09b728de8c70c4f474f554be391e6d5414d9df |
| figures/MF06_predictive_comparison.png | 141564 | f9bc2e7212d53b2e5ce024da01295c8eaddc6ac6783e790303f800b1afa671ec |
| figures/MF06_predictive_comparison.svg | 154892 | 6745a372fb95dad8f3ea2f05b561e81aa2b47db81130372bf64df003a2ff5091 |
| figures/MF07_calibration.png | 155473 | dce595a31be36555db2ec9e4b27185861271db741026f02b5a694a2e20b349f1 |
| figures/MF07_calibration.svg | 123207 | 1b3d67d30843f211f1a05e598104fbd02b95fdbd053c6e14c580fc9acca5ca61 |
| figures/MF08_risk_coverage.png | 202943 | 95c998fc047a872818ac938df528bf601cd73f91c54c7a9df044380e57e64abf |
| figures/MF08_risk_coverage.svg | 134498 | 9caf931c156bfa4b6a2cf73ec27dc452cd6dd90929bbb38416c2d027c6ba0448 |
| figures/MF09_F08_diagnostic.png | 122943 | 8ac1c025130154379b91ddd6ffca4bf9cf94b6df1eb7826f0d4b5dfc5801ed7f |
| figures/MF09_F08_diagnostic.svg | 161041 | 55ce2e0b8f8a1e5c2940b1d9b7286ba3924afa9e7491d90220d29850e8b24c16 |
| figures/MF10_reference_sensitivity.png | 67879 | 0f19f5d2562c364508b95401df22db4f51c62502a7264506ff930333012e4064 |
| figures/MF10_reference_sensitivity.svg | 76852 | 53a64131dd1a94558976cd55866b7201e8c42aa901f7265855b2bcfaea45a1d8 |

## Anexo A — escores dos 312 prefixos (fora da amostra)

Desenvolvimento: escore pela referência da dobra GROUP em que a instância ficou de fora; externas: pela referência com todo o desenvolvimento. CSV integral: `analysis/oof_variant_scores.csv` e `data/prefix_features.csv`.

| task_id | family | split | style | contract | T_in | H_raw_first | pmax | margin | D2_E | D2_LW | kNN | q95_LW_ref | acima_q95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01C_1_concise_plain | F01C | dev | concise | plain | 78 | 1.6061 | 0.5186 | 0.1019 | 1.7666 | 5.2923 | 0.2575 | 8.0068 | 0 |
| F01C_1_concise_structured | F01C | dev | concise | structured | 83 | 2.5032 | 0.4708 | 0.1983 | 1.9344 | 1.0619 | 0.6726 | 8.0068 | 0 |
| F01C_1_detailed_plain | F01C | dev | detailed | plain | 98 | 1.9754 | 0.5953 | 0.296 | 4.8186 | 5.7712 | 0.4381 | 8.0068 | 0 |
| F01C_1_detailed_structured | F01C | dev | detailed | structured | 103 | 3.0704 | 0.4232 | 0.1231 | 9.9301 | 7.2075 | 0.724 | 8.0068 | 0 |
| F01C_2_concise_plain | F01C | dev | concise | plain | 78 | 1.759 | 0.5064 | 0.0931 | 1.7881 | 4.6913 | 0.2089 | 8.3511 | 0 |
| F01C_2_concise_structured | F01C | dev | concise | structured | 83 | 2.9615 | 0.3125 | 0.0367 | 5.2457 | 3.1957 | 0.2648 | 8.3511 | 0 |
| F01C_2_detailed_plain | F01C | dev | detailed | plain | 98 | 2.0383 | 0.6304 | 0.3757 | 4.6105 | 5.0524 | 0.261 | 8.3511 | 0 |
| F01C_2_detailed_structured | F01C | dev | detailed | structured | 103 | 3.4365 | 0.4365 | 0.2382 | 9.8476 | 7.9662 | 0.5835 | 8.3511 | 0 |
| F01C_3_concise_plain | F01C | dev | concise | plain | 79 | 1.7887 | 0.4744 | 0.0357 | 2.3832 | 6.8244 | 0.198 | 8.2399 | 0 |
| F01C_3_concise_structured | F01C | dev | concise | structured | 84 | 2.8986 | 0.3308 | 0.0151 | 4.9974 | 2.6371 | 0.2035 | 8.2399 | 0 |
| F01C_3_detailed_plain | F01C | dev | detailed | plain | 99 | 1.9737 | 0.6641 | 0.4518 | 5.0092 | 5.5097 | 0.2349 | 8.2399 | 0 |
| F01C_3_detailed_structured | F01C | dev | detailed | structured | 104 | 3.2036 | 0.4974 | 0.3346 | 8.8873 | 8.6201 | 0.3077 | 8.2399 | 1 |
| F01C_4_concise_plain | F01C | dev | concise | plain | 80 | 1.7975 | 0.4953 | 0.0782 | 2.1251 | 4.8129 | 0.1554 | 8.5805 | 0 |
| F01C_4_concise_structured | F01C | dev | concise | structured | 85 | 2.7814 | 0.3516 | 0.0315 | 5.0262 | 2.8046 | 0.2119 | 8.5805 | 0 |
| F01C_4_detailed_plain | F01C | dev | detailed | plain | 100 | 1.9818 | 0.6499 | 0.4218 | 5.4299 | 6.1088 | 0.1766 | 8.5805 | 0 |
| F01C_4_detailed_structured | F01C | dev | detailed | structured | 105 | 2.9318 | 0.5221 | 0.3239 | 9.053 | 8.167 | 0.2549 | 8.5805 | 0 |
| F01C_5_concise_plain | F01C | dev | concise | plain | 80 | 1.812 | 0.467 | 0.0214 | 2.6885 | 6.3056 | 0.2001 | 8.2078 | 0 |
| F01C_5_concise_structured | F01C | dev | concise | structured | 85 | 2.8412 | 0.371 | 0.0953 | 4.0928 | 2.1664 | 0.2654 | 8.2078 | 0 |
| F01C_5_detailed_plain | F01C | dev | detailed | plain | 100 | 2.1027 | 0.6272 | 0.3816 | 5.1453 | 5.5882 | 0.2286 | 8.2078 | 0 |
| F01C_5_detailed_structured | F01C | dev | detailed | structured | 105 | 3.1813 | 0.4823 | 0.2889 | 9.4768 | 8.0691 | 0.3193 | 8.2078 | 0 |
| F01C_6_concise_plain | F01C | dev | concise | plain | 81 | 1.8291 | 0.4535 | 0 | 3.1452 | 6.5356 | 0.293 | 8.0068 | 0 |
| F01C_6_concise_structured | F01C | dev | concise | structured | 86 | 2.9307 | 0.3374 | 0.0443 | 5.475 | 2.9533 | 0.2043 | 8.0068 | 0 |
| F01C_6_detailed_plain | F01C | dev | detailed | plain | 101 | 1.9809 | 0.6692 | 0.4635 | 5.9285 | 6.5261 | 0.215 | 8.0068 | 0 |
| F01C_6_detailed_structured | F01C | dev | detailed | structured | 106 | 2.9722 | 0.5313 | 0.3477 | 9.5274 | 8.9011 | 0.222 | 8.0068 | 1 |
| F01C_7_concise_plain | F01C | dev | concise | plain | 80 | 1.7599 | 0.5027 | 0.0859 | 1.999 | 4.8814 | 0.133 | 8.3511 | 0 |
| F01C_7_concise_structured | F01C | dev | concise | structured | 85 | 2.9073 | 0.3152 | 0.0144 | 5.6378 | 3.4097 | 0.1915 | 8.3511 | 0 |
| F01C_7_detailed_plain | F01C | dev | detailed | plain | 100 | 1.905 | 0.6856 | 0.4829 | 5.5857 | 6.0726 | 0.2685 | 8.3511 | 0 |
| F01C_7_detailed_structured | F01C | dev | detailed | structured | 105 | 3.0179 | 0.5375 | 0.3859 | 8.8597 | 8.981 | 0.2537 | 8.3511 | 1 |
| F01C_8_concise_plain | F01C | dev | concise | plain | 80 | 1.7219 | 0.5003 | 0.079 | 2.0036 | 6.1696 | 0.13 | 8.2399 | 0 |
| F01C_8_concise_structured | F01C | dev | concise | structured | 85 | 2.919 | 0.3238 | 0.01 | 5.3272 | 2.8799 | 0.1977 | 8.2399 | 0 |
| F01C_8_detailed_plain | F01C | dev | detailed | plain | 100 | 1.9578 | 0.6587 | 0.4311 | 5.4179 | 5.9865 | 0.1882 | 8.2399 | 0 |
| F01C_8_detailed_structured | F01C | dev | detailed | structured | 105 | 3.112 | 0.5296 | 0.3681 | 8.9981 | 9.2124 | 0.2507 | 8.2399 | 1 |
| F01C_9_concise_plain | F01C | dev | concise | plain | 80 | 1.7943 | 0.4933 | 0.0843 | 2.0873 | 4.6192 | 0.1599 | 8.5805 | 0 |
| F01C_9_concise_structured | F01C | dev | concise | structured | 85 | 2.7844 | 0.3856 | 0.0945 | 4.099 | 2.0265 | 0.342 | 8.5805 | 0 |
| F01C_9_detailed_plain | F01C | dev | detailed | plain | 100 | 1.9865 | 0.623 | 0.3752 | 5.4571 | 6.1168 | 0.253 | 8.5805 | 0 |
| F01C_9_detailed_structured | F01C | dev | detailed | structured | 105 | 2.891 | 0.5067 | 0.2853 | 9.1712 | 7.9315 | 0.3469 | 8.5805 | 0 |
| F04_1_concise_plain | F04 | dev | concise | plain | 61 | 1.0785 | 0.8261 | 0.7313 | 4.9253 | 2.5153 | 0.314 | 8.2078 | 0 |
| F04_1_concise_structured | F04 | dev | concise | structured | 66 | 0.9503 | 0.8832 | 0.8497 | 5.6705 | 2.4321 | 0.2285 | 8.2078 | 0 |
| F04_1_detailed_plain | F04 | dev | detailed | plain | 70 | 1.2539 | 0.7907 | 0.6886 | 2.3671 | 0.9238 | 0.3166 | 8.2078 | 0 |
| F04_1_detailed_structured | F04 | dev | detailed | structured | 75 | 0.8445 | 0.9012 | 0.8766 | 5.5419 | 2.6551 | 0.229 | 8.2078 | 0 |
| F04_2_concise_plain | F04 | dev | concise | plain | 64 | 1.2374 | 0.8207 | 0.764 | 3.9029 | 1.9266 | 0.3038 | 8.0068 | 0 |
| F04_2_concise_structured | F04 | dev | concise | structured | 69 | 0.9615 | 0.882 | 0.8423 | 5.0386 | 2.031 | 0.1538 | 8.0068 | 0 |
| F04_2_detailed_plain | F04 | dev | detailed | plain | 73 | 1.3557 | 0.7963 | 0.7329 | 2.2715 | 1.155 | 0.2677 | 8.0068 | 0 |
| F04_2_detailed_structured | F04 | dev | detailed | structured | 78 | 0.8586 | 0.8986 | 0.8697 | 5.5279 | 2.9475 | 0.158 | 8.0068 | 0 |
| F04_3_concise_plain | F04 | dev | concise | plain | 64 | 0.9915 | 0.844 | 0.7551 | 4.7916 | 2.0115 | 0.2255 | 8.3511 | 0 |
| F04_3_concise_structured | F04 | dev | concise | structured | 69 | 0.8864 | 0.8906 | 0.8521 | 5.6938 | 2.3576 | 0.1666 | 8.3511 | 0 |
| F04_3_detailed_plain | F04 | dev | detailed | plain | 73 | 1.1643 | 0.8101 | 0.7126 | 2.7513 | 1.1207 | 0.2432 | 8.3511 | 0 |
| F04_3_detailed_structured | F04 | dev | detailed | structured | 78 | 0.8241 | 0.9025 | 0.8732 | 5.9685 | 3.3375 | 0.1437 | 8.3511 | 0 |
| F04_4_concise_plain | F04 | dev | concise | plain | 64 | 1.1055 | 0.8471 | 0.7946 | 4.5943 | 1.985 | 0.2321 | 8.2399 | 0 |
| F04_4_concise_structured | F04 | dev | concise | structured | 69 | 0.9705 | 0.8781 | 0.8333 | 4.8035 | 1.8746 | 0.1386 | 8.2399 | 0 |
| F04_4_detailed_plain | F04 | dev | detailed | plain | 73 | 1.2304 | 0.8245 | 0.767 | 2.9382 | 1.3588 | 0.1912 | 8.2399 | 0 |
| F04_4_detailed_structured | F04 | dev | detailed | structured | 78 | 0.8658 | 0.8965 | 0.8654 | 5.3269 | 3.0084 | 0.124 | 8.2399 | 0 |
| F04_5_concise_plain | F04 | dev | concise | plain | 68 | 0.961 | 0.8544 | 0.7814 | 4.1647 | 1.5814 | 0.2258 | 8.5805 | 0 |
| F04_5_concise_structured | F04 | dev | concise | structured | 73 | 0.8463 | 0.8981 | 0.8666 | 5.2752 | 2.3597 | 0.2238 | 8.5805 | 0 |
| F04_5_detailed_plain | F04 | dev | detailed | plain | 77 | 1.0854 | 0.8337 | 0.7608 | 3.1292 | 1.6739 | 0.2934 | 8.5805 | 0 |
| F04_5_detailed_structured | F04 | dev | detailed | structured | 82 | 0.7822 | 0.9081 | 0.8822 | 6.0944 | 4.1076 | 0.2796 | 8.5805 | 0 |
| F04_6_concise_plain | F04 | dev | concise | plain | 61 | 1.3334 | 0.7904 | 0.724 | 4.1231 | 2.5066 | 0.4416 | 8.2078 | 0 |
| F04_6_concise_structured | F04 | dev | concise | structured | 66 | 0.8707 | 0.9007 | 0.8706 | 6.2789 | 2.6066 | 0.2729 | 8.2078 | 0 |
| F04_6_detailed_plain | F04 | dev | detailed | plain | 70 | 1.3185 | 0.8012 | 0.7355 | 2.6458 | 1.2203 | 0.3252 | 8.2078 | 0 |
| F04_6_detailed_structured | F04 | dev | detailed | structured | 75 | 0.8023 | 0.9115 | 0.8921 | 5.9418 | 2.8424 | 0.2572 | 8.2078 | 0 |
| F04_7_concise_plain | F04 | dev | concise | plain | 64 | 1.1551 | 0.8078 | 0.6932 | 3.4543 | 1.5619 | 0.2887 | 8.0068 | 0 |
| F04_7_concise_structured | F04 | dev | concise | structured | 69 | 0.9126 | 0.8879 | 0.8573 | 5.3669 | 2.2532 | 0.1516 | 8.0068 | 0 |
| F04_7_detailed_plain | F04 | dev | detailed | plain | 73 | 1.2685 | 0.7872 | 0.672 | 1.9582 | 0.7252 | 0.332 | 8.0068 | 0 |
| F04_7_detailed_structured | F04 | dev | detailed | structured | 78 | 0.8005 | 0.9065 | 0.8833 | 5.9163 | 3.2274 | 0.1776 | 8.0068 | 0 |
| F04_8_concise_plain | F04 | dev | concise | plain | 66 | 1.0105 | 0.8637 | 0.8266 | 5.2275 | 2.334 | 0.2412 | 8.3511 | 0 |
| F04_8_concise_structured | F04 | dev | concise | structured | 71 | 0.9091 | 0.8906 | 0.8536 | 5.475 | 2.3263 | 0.2321 | 8.3511 | 0 |
| F04_8_detailed_plain | F04 | dev | detailed | plain | 75 | 1.1676 | 0.8373 | 0.793 | 3.5866 | 1.9597 | 0.1949 | 8.3511 | 0 |
| F04_8_detailed_structured | F04 | dev | detailed | structured | 80 | 0.8613 | 0.8983 | 0.8671 | 5.8897 | 3.5462 | 0.2363 | 8.3511 | 0 |
| F04_9_concise_plain | F04 | dev | concise | plain | 70 | 1.0073 | 0.8494 | 0.7704 | 3.8078 | 1.3894 | 0.3117 | 8.2399 | 0 |
| F04_9_concise_structured | F04 | dev | concise | structured | 75 | 0.891 | 0.8907 | 0.8551 | 5.0224 | 2.4325 | 0.2117 | 8.2399 | 0 |
| F04_9_detailed_plain | F04 | dev | detailed | plain | 79 | 1.1564 | 0.819 | 0.7313 | 2.8731 | 1.6583 | 0.3246 | 8.2399 | 0 |
| F04_9_detailed_structured | F04 | dev | detailed | structured | 84 | 0.7944 | 0.9061 | 0.8792 | 6.3743 | 4.7844 | 0.4157 | 8.2399 | 0 |
| F07_1_concise_plain | F07 | dev | concise | plain | 56 | 2.0339 | 0.6388 | 0.513 | 3.2532 | 3.6469 | 0.94 | 8.5805 | 0 |
| F07_1_concise_structured | F07 | dev | concise | structured | 61 | 3.059 | 0.3639 | 0.1676 | 5.2342 | 4.568 | 0.5946 | 8.5805 | 0 |
| F07_1_detailed_plain | F07 | dev | detailed | plain | 63 | 2.8804 | 0.3123 | 0.1316 | 5.318 | 6.9701 | 0.5441 | 8.5805 | 0 |
| F07_1_detailed_structured | F07 | dev | detailed | structured | 68 | 3.477 | 0.2897 | 0.0843 | 6.6258 | 4.2063 | 0.506 | 8.5805 | 0 |
| F07_2_concise_plain | F07 | dev | concise | plain | 56 | 2.3883 | 0.3585 | 0.0421 | 6.9364 | 7.4542 | 0.8954 | 8.2078 | 0 |
| F07_2_concise_structured | F07 | dev | concise | structured | 61 | 2.8559 | 0.4272 | 0.2254 | 4.0003 | 3.6118 | 0.646 | 8.2078 | 0 |
| F07_2_detailed_plain | F07 | dev | detailed | plain | 63 | 2.8294 | 0.3238 | 0.1115 | 5.2817 | 5.4623 | 0.4397 | 8.2078 | 0 |
| F07_2_detailed_structured | F07 | dev | detailed | structured | 68 | 3.5449 | 0.3176 | 0.1579 | 5.8451 | 4.3549 | 0.4921 | 8.2078 | 0 |
| F07_3_concise_plain | F07 | dev | concise | plain | 63 | 0.8783 | 0.8374 | 0.6963 | 4.5477 | 2.1574 | 0.3071 | 8.0068 | 0 |
| F07_3_concise_structured | F07 | dev | concise | structured | 68 | 1.4197 | 0.8444 | 0.8132 | 3.6454 | 2.1301 | 0.4382 | 8.0068 | 0 |
| F07_3_detailed_plain | F07 | dev | detailed | plain | 70 | 1.0411 | 0.7652 | 0.5527 | 1.9146 | 1.4882 | 0.5152 | 8.0068 | 0 |
| F07_3_detailed_structured | F07 | dev | detailed | structured | 75 | 2.0267 | 0.7442 | 0.6787 | 1.0532 | 1.6743 | 0.2661 | 8.0068 | 0 |
| F07_4_concise_plain | F07 | dev | concise | plain | 61 | 0.6135 | 0.9288 | 0.9037 | 8.9308 | 3.8848 | 0.5317 | 8.3511 | 0 |
| F07_4_concise_structured | F07 | dev | concise | structured | 66 | 2.7736 | 0.5033 | 0.2834 | 1.7604 | 2.2854 | 0.5952 | 8.3511 | 0 |
| F07_4_detailed_plain | F07 | dev | detailed | plain | 68 | 0.8269 | 0.8975 | 0.8684 | 6.2171 | 2.6846 | 0.2026 | 8.3511 | 0 |
| F07_4_detailed_structured | F07 | dev | detailed | structured | 73 | 3.1554 | 0.4893 | 0.3305 | 1.7148 | 2.2009 | 0.5435 | 8.3511 | 0 |
| F07_5_concise_plain | F07 | dev | concise | plain | 59 | 1.5042 | 0.5466 | 0.1467 | 3.5276 | 9.2013 | 1.0382 | 8.2399 | 1 |
| F07_5_concise_structured | F07 | dev | concise | structured | 64 | 2.294 | 0.5321 | 0.2336 | 1.6695 | 3.7759 | 0.6192 | 8.2399 | 0 |
| F07_5_detailed_plain | F07 | dev | detailed | plain | 66 | 1.714 | 0.6633 | 0.4578 | 0.8862 | 1.2012 | 0.4642 | 8.2399 | 0 |
| F07_5_detailed_structured | F07 | dev | detailed | structured | 71 | 2.7056 | 0.5356 | 0.3748 | 0.7047 | 1.0724 | 0.5952 | 8.2399 | 0 |
| F07_6_concise_plain | F07 | dev | concise | plain | 64 | 2.3683 | 0.3019 | 0.0138 | 5.5992 | 8.8436 | 0.7543 | 8.5805 | 1 |
| F07_6_concise_structured | F07 | dev | concise | structured | 69 | 3.4047 | 0.3001 | 0.0753 | 6.2135 | 3.5581 | 0.5433 | 8.5805 | 0 |
| F07_6_detailed_plain | F07 | dev | detailed | plain | 71 | 2.2274 | 0.4222 | 0.141 | 2.1199 | 2.852 | 0.4964 | 8.5805 | 0 |
| F07_6_detailed_structured | F07 | dev | detailed | structured | 76 | 3.8662 | 0.24 | 0.0737 | 8.4368 | 5.2812 | 0.3483 | 8.5805 | 0 |
| F07_7_concise_plain | F07 | dev | concise | plain | 53 | 0.788 | 0.8911 | 0.8305 | 9.7698 | 5.4802 | 0.8619 | 8.2078 | 0 |
| F07_7_concise_structured | F07 | dev | concise | structured | 58 | 2.0087 | 0.6909 | 0.5483 | 3.1175 | 4.3211 | 0.7994 | 8.2078 | 0 |
| F07_7_detailed_plain | F07 | dev | detailed | plain | 60 | 1.1432 | 0.8155 | 0.698 | 4.7623 | 2.7666 | 0.4139 | 8.2078 | 0 |
| F07_7_detailed_structured | F07 | dev | detailed | structured | 65 | 3.0395 | 0.476 | 0.2837 | 2.8297 | 3.6886 | 0.624 | 8.2078 | 0 |
| F07_8_concise_plain | F07 | dev | concise | plain | 60 | 3.2113 | 0.247 | 0.0634 | 8.173 | 9.3763 | 0.725 | 8.0068 | 1 |
| F07_8_concise_structured | F07 | dev | concise | structured | 65 | 3.6658 | 0.2593 | 0.1194 | 7.8118 | 7.4136 | 0.6216 | 8.0068 | 0 |
| F07_8_detailed_plain | F07 | dev | detailed | plain | 67 | 3.488 | 0.1882 | 0.0505 | 8.7589 | 12.641 | 0.7299 | 8.0068 | 1 |
| F07_8_detailed_structured | F07 | dev | detailed | structured | 72 | 4.1121 | 0.1479 | 0.0079 | 11.8732 | 10.5177 | 0.8165 | 8.0068 | 1 |
| F07_9_concise_plain | F07 | dev | concise | plain | 59 | 1.78 | 0.5069 | 0.1474 | 3.5665 | 6.1364 | 0.8206 | 8.3511 | 0 |
| F07_9_concise_structured | F07 | dev | concise | structured | 64 | 2.5286 | 0.3896 | 0.0666 | 3.9969 | 3.7605 | 0.5931 | 8.3511 | 0 |
| F07_9_detailed_plain | F07 | dev | detailed | plain | 66 | 2.1072 | 0.4516 | 0.146 | 2.2769 | 3.14 | 0.7174 | 8.3511 | 0 |
| F07_9_detailed_structured | F07 | dev | detailed | structured | 71 | 2.852 | 0.3743 | 0.1473 | 3.0159 | 1.9154 | 0.6133 | 8.3511 | 0 |
| F08_1_concise_plain | F08 | dev | concise | plain | 69 | 3.5152 | 0.5017 | 0.411 | 2.676 | 6.6464 | 0.1599 | 8.2399 | 0 |
| F08_1_concise_structured | F08 | dev | concise | structured | 74 | 3.8052 | 0.3104 | 0.0815 | 6.3376 | 3.7663 | 0.183 | 8.2399 | 0 |
| F08_1_detailed_plain | F08 | dev | detailed | plain | 75 | 2.2018 | 0.7257 | 0.6747 | 0.9394 | 2.2714 | 0.1447 | 8.2399 | 0 |
| F08_1_detailed_structured | F08 | dev | detailed | structured | 80 | 3.752 | 0.2709 | 0 | 7.6074 | 2.9593 | 0.1877 | 8.2399 | 0 |
| F08_2_concise_plain | F08 | dev | concise | plain | 69 | 3.548 | 0.5021 | 0.4189 | 3.1167 | 6.968 | 0.1835 | 8.5805 | 0 |
| F08_2_concise_structured | F08 | dev | concise | structured | 74 | 3.873 | 0.2832 | 0.0484 | 7.9835 | 4.2249 | 0.2298 | 8.5805 | 0 |
| F08_2_detailed_plain | F08 | dev | detailed | plain | 75 | 2.1988 | 0.7322 | 0.6871 | 0.9944 | 2.2668 | 0.1309 | 8.5805 | 0 |
| F08_2_detailed_structured | F08 | dev | detailed | structured | 80 | 3.72 | 0.2858 | 0.0296 | 7.7396 | 3.08 | 0.1531 | 8.5805 | 0 |
| F08_3_concise_plain | F08 | dev | concise | plain | 72 | 3.4004 | 0.5329 | 0.4524 | 2.2489 | 6.2205 | 0.3141 | 8.2078 | 0 |
| F08_3_concise_structured | F08 | dev | concise | structured | 77 | 3.8093 | 0.3029 | 0.083 | 6.9536 | 3.5708 | 0.2243 | 8.2078 | 0 |
| F08_3_detailed_plain | F08 | dev | detailed | plain | 78 | 2.2685 | 0.7228 | 0.6808 | 1.0264 | 2.5515 | 0.245 | 8.2078 | 0 |
| F08_3_detailed_structured | F08 | dev | detailed | structured | 83 | 3.6314 | 0.2826 | 0.0192 | 7.6122 | 2.8154 | 0.1951 | 8.2078 | 0 |
| F08_4_concise_plain | F08 | dev | concise | plain | 69 | 3.5307 | 0.5001 | 0.4165 | 3.0342 | 6.5661 | 0.1596 | 8.0068 | 0 |
| F08_4_concise_structured | F08 | dev | concise | structured | 74 | 3.8722 | 0.2959 | 0.069 | 7.5473 | 4.1531 | 0.1702 | 8.0068 | 0 |
| F08_4_detailed_plain | F08 | dev | detailed | plain | 75 | 2.157 | 0.7367 | 0.6918 | 1.1036 | 2.237 | 0.1631 | 8.0068 | 0 |
| F08_4_detailed_structured | F08 | dev | detailed | structured | 80 | 3.7275 | 0.2854 | 0.0276 | 7.7373 | 3.0906 | 0.1506 | 8.0068 | 0 |
| F08_5_concise_plain | F08 | dev | concise | plain | 78 | 3.7371 | 0.4681 | 0.3542 | 3.4878 | 5.8334 | 0.6078 | 8.3511 | 0 |
| F08_5_concise_structured | F08 | dev | concise | structured | 83 | 3.6494 | 0.311 | 0.0817 | 6.6311 | 2.7302 | 0.2138 | 8.3511 | 0 |
| F08_5_detailed_plain | F08 | dev | detailed | plain | 84 | 2.3262 | 0.7173 | 0.6746 | 1.7181 | 3.2521 | 0.5324 | 8.3511 | 0 |
| F08_5_detailed_structured | F08 | dev | detailed | structured | 89 | 3.6025 | 0.2761 | 0.0064 | 8.8193 | 3.634 | 0.4937 | 8.3511 | 0 |
| F08_6_concise_plain | F08 | dev | concise | plain | 73 | 3.5199 | 0.505 | 0.4232 | 2.3958 | 6.0945 | 0.2887 | 8.2399 | 0 |
| F08_6_concise_structured | F08 | dev | concise | structured | 78 | 3.776 | 0.2964 | 0.0601 | 6.66 | 3.0749 | 0.1913 | 8.2399 | 0 |
| F08_6_detailed_plain | F08 | dev | detailed | plain | 79 | 2.4393 | 0.6946 | 0.645 | 0.9177 | 2.9693 | 0.3863 | 8.2399 | 0 |
| F08_6_detailed_structured | F08 | dev | detailed | structured | 84 | 3.5666 | 0.3004 | 0.0435 | 6.6885 | 2.4999 | 0.194 | 8.2399 | 0 |
| F08_7_concise_plain | F08 | dev | concise | plain | 72 | 3.5586 | 0.5048 | 0.4191 | 2.8951 | 6.5498 | 0.2424 | 8.5805 | 0 |
| F08_7_concise_structured | F08 | dev | concise | structured | 77 | 3.784 | 0.2942 | 0.0596 | 7.3996 | 3.4678 | 0.2174 | 8.5805 | 0 |
| F08_7_detailed_plain | F08 | dev | detailed | plain | 78 | 2.3132 | 0.7177 | 0.6739 | 0.9838 | 2.5582 | 0.2544 | 8.5805 | 0 |
| F08_7_detailed_structured | F08 | dev | detailed | structured | 83 | 3.6203 | 0.2989 | 0.053 | 7.3181 | 2.8143 | 0.1432 | 8.5805 | 0 |
| F08_8_concise_plain | F08 | dev | concise | plain | 69 | 3.4534 | 0.5117 | 0.4242 | 2.7818 | 6.6554 | 0.1974 | 8.2078 | 0 |
| F08_8_concise_structured | F08 | dev | concise | structured | 74 | 3.8527 | 0.3048 | 0.0818 | 7.125 | 4.2505 | 0.1876 | 8.2078 | 0 |
| F08_8_detailed_plain | F08 | dev | detailed | plain | 75 | 2.1364 | 0.7374 | 0.6913 | 1.0873 | 2.2025 | 0.1346 | 8.2078 | 0 |
| F08_8_detailed_structured | F08 | dev | detailed | structured | 80 | 3.7373 | 0.2737 | 0.0042 | 7.9667 | 3.1123 | 0.1745 | 8.2078 | 0 |
| F08_9_concise_plain | F08 | dev | concise | plain | 78 | 3.798 | 0.4572 | 0.3568 | 4.0763 | 6.5714 | 0.6152 | 8.0068 | 0 |
| F08_9_concise_structured | F08 | dev | concise | structured | 83 | 3.6014 | 0.2959 | 0.0487 | 7.2865 | 2.8655 | 0.1424 | 8.0068 | 0 |
| F08_9_detailed_plain | F08 | dev | detailed | plain | 84 | 2.46 | 0.6959 | 0.6504 | 1.5774 | 3.3994 | 0.5344 | 8.0068 | 0 |
| F08_9_detailed_structured | F08 | dev | detailed | structured | 89 | 3.4496 | 0.3016 | 0.0375 | 7.9622 | 3.4336 | 0.5016 | 8.0068 | 0 |
| F10_1_concise_plain | F10 | dev | concise | plain | 62 | 0.8406 | 0.8817 | 0.7978 | 6.3631 | 2.6826 | 0.2022 | 8.3511 | 0 |
| F10_1_concise_structured | F10 | dev | concise | structured | 67 | 1.3526 | 0.7858 | 0.6393 | 2.3324 | 1.2332 | 0.1744 | 8.3511 | 0 |
| F10_1_detailed_plain | F10 | dev | detailed | plain | 75 | 1.0036 | 0.7435 | 0.5021 | 1.6546 | 1.9134 | 0.259 | 8.3511 | 0 |
| F10_1_detailed_structured | F10 | dev | detailed | structured | 80 | 1.1569 | 0.7788 | 0.5967 | 2.0524 | 1.3815 | 0.2579 | 8.3511 | 0 |
| F10_2_concise_plain | F10 | dev | concise | plain | 62 | 1.1835 | 0.7726 | 0.5862 | 3.0488 | 2.5078 | 0.4502 | 8.2399 | 0 |
| F10_2_concise_structured | F10 | dev | concise | structured | 67 | 1.7098 | 0.5952 | 0.2665 | 1.0003 | 3.8232 | 0.7909 | 8.2399 | 0 |
| F10_2_detailed_plain | F10 | dev | detailed | plain | 75 | 1.2024 | 0.5713 | 0.1598 | 1.6344 | 7.6108 | 0.6449 | 8.2399 | 0 |
| F10_2_detailed_structured | F10 | dev | detailed | structured | 80 | 1.3503 | 0.6702 | 0.382 | 0.8426 | 2.4701 | 0.6713 | 8.2399 | 0 |
| F10_3_concise_plain | F10 | dev | concise | plain | 62 | 0.733 | 0.9078 | 0.8489 | 6.9892 | 2.7719 | 0.3165 | 8.5805 | 0 |
| F10_3_concise_structured | F10 | dev | concise | structured | 67 | 1.2213 | 0.8246 | 0.7139 | 3.0251 | 1.3026 | 0.3275 | 8.5805 | 0 |
| F10_3_detailed_plain | F10 | dev | detailed | plain | 75 | 0.7744 | 0.8429 | 0.6987 | 3.4985 | 1.8358 | 0.5208 | 8.5805 | 0 |
| F10_3_detailed_structured | F10 | dev | detailed | structured | 80 | 0.9171 | 0.8548 | 0.7427 | 3.7549 | 2.1102 | 0.4288 | 8.5805 | 0 |
| F10_4_concise_plain | F10 | dev | concise | plain | 63 | 1.0863 | 0.812 | 0.6641 | 3.8858 | 2.1794 | 0.2857 | 8.2078 | 0 |
| F10_4_concise_structured | F10 | dev | concise | structured | 68 | 1.6544 | 0.6512 | 0.3797 | 0.781 | 1.9585 | 0.4425 | 8.2078 | 0 |
| F10_4_detailed_plain | F10 | dev | detailed | plain | 76 | 1.2202 | 0.522 | 0.0613 | 2.5306 | 9.3328 | 0.4615 | 8.2078 | 1 |
| F10_4_detailed_structured | F10 | dev | detailed | structured | 81 | 1.3999 | 0.6181 | 0.2768 | 0.9497 | 3.4793 | 0.5718 | 8.2078 | 0 |
| F10_5_concise_plain | F10 | dev | concise | plain | 62 | 0.9356 | 0.8626 | 0.7635 | 5.3521 | 2.3695 | 0.179 | 8.0068 | 0 |
| F10_5_concise_structured | F10 | dev | concise | structured | 67 | 1.3929 | 0.7803 | 0.6313 | 2.0346 | 1.2389 | 0.2248 | 8.0068 | 0 |
| F10_5_detailed_plain | F10 | dev | detailed | plain | 75 | 1.0123 | 0.7403 | 0.4962 | 1.4908 | 1.9671 | 0.2742 | 8.0068 | 0 |
| F10_5_detailed_structured | F10 | dev | detailed | structured | 80 | 1.192 | 0.7702 | 0.5814 | 1.7475 | 1.3798 | 0.2635 | 8.0068 | 0 |
| F10_6_concise_plain | F10 | dev | concise | plain | 62 | 0.5856 | 0.9414 | 0.9189 | 9.138 | 3.8233 | 0.5645 | 8.3511 | 0 |
| F10_6_concise_structured | F10 | dev | concise | structured | 67 | 1.0494 | 0.8741 | 0.8127 | 4.9853 | 1.963 | 0.2247 | 8.3511 | 0 |
| F10_6_detailed_plain | F10 | dev | detailed | plain | 75 | 0.5799 | 0.9051 | 0.8222 | 6.1223 | 2.8693 | 0.3577 | 8.3511 | 0 |
| F10_6_detailed_structured | F10 | dev | detailed | structured | 80 | 0.7085 | 0.9069 | 0.8422 | 6.1614 | 3.3462 | 0.2855 | 8.3511 | 0 |
| F10_7_concise_plain | F10 | dev | concise | plain | 62 | 1.1545 | 0.7807 | 0.601 | 3.2103 | 2.4581 | 0.4046 | 8.2399 | 0 |
| F10_7_concise_structured | F10 | dev | concise | structured | 67 | 1.7058 | 0.6019 | 0.2797 | 0.9522 | 3.6415 | 0.7749 | 8.2399 | 0 |
| F10_7_detailed_plain | F10 | dev | detailed | plain | 75 | 1.2183 | 0.5409 | 0.0994 | 2.0873 | 9.2478 | 0.5622 | 8.2399 | 1 |
| F10_7_detailed_structured | F10 | dev | detailed | structured | 80 | 1.4008 | 0.6337 | 0.31 | 0.8507 | 3.2794 | 0.6452 | 8.2399 | 0 |
| F10_8_concise_plain | F10 | dev | concise | plain | 62 | 0.9113 | 0.8749 | 0.7902 | 5.633 | 2.3828 | 0.1753 | 8.5805 | 0 |
| F10_8_concise_structured | F10 | dev | concise | structured | 67 | 1.3215 | 0.8032 | 0.6771 | 2.4681 | 1.222 | 0.2508 | 8.5805 | 0 |
| F10_8_detailed_plain | F10 | dev | detailed | plain | 75 | 1.0266 | 0.7369 | 0.4901 | 1.3716 | 1.9454 | 0.2637 | 8.5805 | 0 |
| F10_8_detailed_structured | F10 | dev | detailed | structured | 80 | 1.1886 | 0.7687 | 0.5773 | 1.6385 | 1.3877 | 0.2658 | 8.5805 | 0 |
| F10_9_concise_plain | F10 | dev | concise | plain | 63 | 0.9058 | 0.8709 | 0.7806 | 5.6388 | 2.4548 | 0.1637 | 8.2078 | 0 |
| F10_9_concise_structured | F10 | dev | concise | structured | 68 | 1.4272 | 0.7705 | 0.6152 | 1.8486 | 1.202 | 0.2005 | 8.2078 | 0 |
| F10_9_detailed_plain | F10 | dev | detailed | plain | 76 | 1.0218 | 0.7346 | 0.4846 | 1.4255 | 2.1104 | 0.2842 | 8.2078 | 0 |
| F10_9_detailed_structured | F10 | dev | detailed | structured | 81 | 1.1721 | 0.7793 | 0.5999 | 1.9112 | 1.3813 | 0.2782 | 8.2078 | 0 |
| F12_1_concise_plain | F12 | dev | concise | plain | 67 | 1.3781 | 0.7629 | 0.6103 | 1.8415 | 0.97 | 0.2592 | 8.0068 | 0 |
| F12_1_concise_structured | F12 | dev | concise | structured | 72 | 1.6526 | 0.7098 | 0.5157 | 0.4992 | 0.6208 | 0.3897 | 8.0068 | 0 |
| F12_1_detailed_plain | F12 | dev | detailed | plain | 74 | 1.3666 | 0.8251 | 0.7614 | 2.6922 | 1.2801 | 0.209 | 8.0068 | 0 |
| F12_1_detailed_structured | F12 | dev | detailed | structured | 79 | 1.5068 | 0.7997 | 0.6988 | 1.9957 | 1.2469 | 0.2953 | 8.0068 | 0 |
| F12_2_concise_plain | F12 | dev | concise | plain | 68 | 2.7173 | 0.5036 | 0.3464 | 1.2219 | 1.1927 | 0.6359 | 8.3511 | 0 |
| F12_2_concise_structured | F12 | dev | concise | structured | 73 | 2.9215 | 0.3687 | 0.1344 | 3.1746 | 1.6803 | 0.6102 | 8.3511 | 0 |
| F12_2_detailed_plain | F12 | dev | detailed | plain | 75 | 2.8045 | 0.3607 | 0.0522 | 3.6962 | 1.9419 | 0.6315 | 8.3511 | 0 |
| F12_2_detailed_structured | F12 | dev | detailed | structured | 80 | 2.6671 | 0.4032 | 0.1587 | 2.4423 | 1.6037 | 0.5246 | 8.3511 | 0 |
| F12_3_concise_plain | F12 | dev | concise | plain | 67 | 2.1133 | 0.6375 | 0.4577 | 0.5721 | 1.228 | 0.5341 | 8.2399 | 0 |
| F12_3_concise_structured | F12 | dev | concise | structured | 72 | 1.9654 | 0.6723 | 0.4782 | 0.1903 | 0.9217 | 0.3336 | 8.2399 | 0 |
| F12_3_detailed_plain | F12 | dev | detailed | plain | 74 | 1.039 | 0.872 | 0.8162 | 4.1403 | 1.7245 | 0.2892 | 8.2399 | 0 |
| F12_3_detailed_structured | F12 | dev | detailed | structured | 79 | 1.2705 | 0.8319 | 0.7408 | 2.8564 | 1.4801 | 0.3174 | 8.2399 | 0 |
| F12_4_concise_plain | F12 | dev | concise | plain | 67 | 1.6111 | 0.732 | 0.5786 | 1.2415 | 0.9048 | 0.3594 | 8.5805 | 0 |
| F12_4_concise_structured | F12 | dev | concise | structured | 72 | 1.8251 | 0.6768 | 0.4671 | 0.2027 | 0.6735 | 0.2874 | 8.5805 | 0 |
| F12_4_detailed_plain | F12 | dev | detailed | plain | 74 | 1.2261 | 0.8461 | 0.7862 | 3.1665 | 1.3841 | 0.1568 | 8.5805 | 0 |
| F12_4_detailed_structured | F12 | dev | detailed | structured | 79 | 1.4192 | 0.8113 | 0.7137 | 2.1693 | 1.2715 | 0.2226 | 8.5805 | 0 |
| F12_5_concise_plain | F12 | dev | concise | plain | 69 | 1.8769 | 0.6839 | 0.574 | 0.7724 | 0.6862 | 0.4116 | 8.2078 | 0 |
| F12_5_concise_structured | F12 | dev | concise | structured | 74 | 2.6776 | 0.4088 | 0.1278 | 2.531 | 1.3221 | 0.2809 | 8.2078 | 0 |
| F12_5_detailed_plain | F12 | dev | detailed | plain | 76 | 2.5266 | 0.4642 | 0.2234 | 1.296 | 0.6145 | 0.5181 | 8.2078 | 0 |
| F12_5_detailed_structured | F12 | dev | detailed | structured | 81 | 2.7604 | 0.2894 | 0.0089 | 5.2785 | 5.5163 | 0.407 | 8.2078 | 0 |
| F12_6_concise_plain | F12 | dev | concise | plain | 70 | 2.1305 | 0.6269 | 0.4965 | 0.2706 | 0.4651 | 0.3899 | 8.0068 | 0 |
| F12_6_concise_structured | F12 | dev | concise | structured | 75 | 2.5544 | 0.418 | 0.1285 | 2.2887 | 1.3141 | 0.3485 | 8.0068 | 0 |
| F12_6_detailed_plain | F12 | dev | detailed | plain | 77 | 1.9217 | 0.5909 | 0.3368 | 0.1744 | 0.4988 | 0.5469 | 8.0068 | 0 |
| F12_6_detailed_structured | F12 | dev | detailed | structured | 82 | 2.2531 | 0.4713 | 0.1717 | 1.7664 | 1.6378 | 0.6119 | 8.0068 | 0 |
| F12_7_concise_plain | F12 | dev | concise | plain | 68 | 2.4066 | 0.4546 | 0.1873 | 1.8247 | 1.6146 | 0.5722 | 8.3511 | 0 |
| F12_7_concise_structured | F12 | dev | concise | structured | 73 | 2.6651 | 0.3865 | 0.1081 | 2.7953 | 1.7434 | 0.4375 | 8.3511 | 0 |
| F12_7_detailed_plain | F12 | dev | detailed | plain | 75 | 1.9028 | 0.6683 | 0.5513 | 0.2782 | 0.325 | 0.4476 | 8.3511 | 0 |
| F12_7_detailed_structured | F12 | dev | detailed | structured | 80 | 2.1096 | 0.5998 | 0.3892 | 0.2322 | 0.2514 | 0.6328 | 8.3511 | 0 |
| F12_8_concise_plain | F12 | dev | concise | plain | 67 | 1.8518 | 0.6769 | 0.4947 | 0.7295 | 1.1083 | 0.4136 | 8.2399 | 0 |
| F12_8_concise_structured | F12 | dev | concise | structured | 72 | 1.9095 | 0.6602 | 0.4425 | 0.1564 | 0.9544 | 0.3786 | 8.2399 | 0 |
| F12_8_detailed_plain | F12 | dev | detailed | plain | 74 | 1.2636 | 0.8389 | 0.7742 | 3.0454 | 1.3364 | 0.1786 | 8.2399 | 0 |
| F12_8_detailed_structured | F12 | dev | detailed | structured | 79 | 1.4122 | 0.8129 | 0.7158 | 2.3156 | 1.3139 | 0.311 | 8.2399 | 0 |
| F12_9_concise_plain | F12 | dev | concise | plain | 68 | 1.5067 | 0.7015 | 0.5127 | 0.9231 | 0.6823 | 0.4195 | 8.5805 | 0 |
| F12_9_concise_structured | F12 | dev | concise | structured | 73 | 2.3319 | 0.4738 | 0.1864 | 1.3765 | 1.1064 | 0.4826 | 8.5805 | 0 |
| F12_9_detailed_plain | F12 | dev | detailed | plain | 75 | 1.8864 | 0.5626 | 0.2615 | 0.4681 | 1.2597 | 0.6451 | 8.5805 | 0 |
| F12_9_detailed_structured | F12 | dev | detailed | structured | 80 | 2.0282 | 0.6479 | 0.4988 | 0.2608 | 0.3308 | 0.6204 | 8.5805 | 0 |
| X01_1_concise_plain | X01 | ext | concise | plain | 52 | 2.4368 | 0.3812 | 0.164 | 6.9264 | 8.424 | 0.9742 | 8.2803 | 1 |
| X01_1_concise_structured | X01 | ext | concise | structured | 57 | 2.4605 | 0.372 | 0.1123 | 5.5953 | 6.2614 | 0.625 | 8.2803 | 0 |
| X01_1_detailed_plain | X01 | ext | detailed | plain | 65 | 2.423 | 0.4121 | 0.243 | 2.4096 | 4.9655 | 0.532 | 8.2803 | 0 |
| X01_1_detailed_structured | X01 | ext | detailed | structured | 70 | 2.4373 | 0.4884 | 0.3156 | 0.9247 | 1.2037 | 0.4678 | 8.2803 | 0 |
| X01_2_concise_plain | X01 | ext | concise | plain | 53 | 2.6992 | 0.4197 | 0.2856 | 5.8575 | 7.226 | 1.0235 | 8.2803 | 0 |
| X01_2_concise_structured | X01 | ext | concise | structured | 58 | 2.6915 | 0.3573 | 0.0517 | 6.2013 | 5.6472 | 0.5483 | 8.2803 | 0 |
| X01_2_detailed_plain | X01 | ext | detailed | plain | 66 | 2.8477 | 0.3503 | 0.2194 | 3.5196 | 6.7098 | 0.5202 | 8.2803 | 0 |
| X01_2_detailed_structured | X01 | ext | detailed | structured | 71 | 3.0606 | 0.2923 | 0.0462 | 5.3062 | 3.797 | 0.5159 | 8.2803 | 0 |
| X01_3_concise_plain | X01 | ext | concise | plain | 52 | 2.5481 | 0.27 | 0.0042 | 9.7605 | 12.9194 | 1.0217 | 8.2803 | 1 |
| X01_3_concise_structured | X01 | ext | concise | structured | 57 | 2.6859 | 0.3226 | 0.0991 | 6.5345 | 7.8148 | 0.5842 | 8.2803 | 0 |
| X01_3_detailed_plain | X01 | ext | detailed | plain | 65 | 2.6037 | 0.2507 | 0 | 6.3878 | 11.4221 | 0.618 | 8.2803 | 1 |
| X01_3_detailed_structured | X01 | ext | detailed | structured | 70 | 2.9039 | 0.3215 | 0.0971 | 4.2543 | 3.9501 | 0.4506 | 8.2803 | 0 |
| X01_4_concise_plain | X01 | ext | concise | plain | 52 | 2.8171 | 0.2427 | 0.0147 | 10.4535 | 13.394 | 1.0245 | 8.2803 | 1 |
| X01_4_concise_structured | X01 | ext | concise | structured | 57 | 2.6266 | 0.2993 | 0.0352 | 7.3185 | 8.6144 | 0.6325 | 8.2803 | 1 |
| X01_4_detailed_plain | X01 | ext | detailed | plain | 65 | 2.8364 | 0.2325 | 0.0273 | 6.7541 | 12.2116 | 0.6073 | 8.2803 | 1 |
| X01_4_detailed_structured | X01 | ext | detailed | structured | 70 | 2.9142 | 0.2943 | 0.0465 | 5.0697 | 4.6383 | 0.5537 | 8.2803 | 0 |
| X01_5_concise_plain | X01 | ext | concise | plain | 52 | 2.7246 | 0.2538 | 0 | 10.2753 | 12.6207 | 1.0287 | 8.2803 | 1 |
| X01_5_concise_structured | X01 | ext | concise | structured | 57 | 2.6545 | 0.3137 | 0.0577 | 6.9525 | 7.7712 | 0.6102 | 8.2803 | 0 |
| X01_5_detailed_plain | X01 | ext | detailed | plain | 65 | 2.5083 | 0.3104 | 0.0833 | 4.6381 | 8.6601 | 0.458 | 8.2803 | 1 |
| X01_5_detailed_structured | X01 | ext | detailed | structured | 70 | 2.6761 | 0.3446 | 0.1077 | 3.5275 | 4.0367 | 0.4074 | 8.2803 | 0 |
| X01_6_concise_plain | X01 | ext | concise | plain | 53 | 2.9916 | 0.1897 | 0.0143 | 11.3197 | 18.3463 | 1.0796 | 8.2803 | 1 |
| X01_6_concise_structured | X01 | ext | concise | structured | 58 | 2.8644 | 0.2553 | 0.03 | 8.0698 | 10.2003 | 0.6356 | 8.2803 | 1 |
| X01_6_detailed_plain | X01 | ext | detailed | plain | 66 | 2.9885 | 0.1823 | 0.011 | 7.9309 | 17.4147 | 0.7191 | 8.2803 | 1 |
| X01_6_detailed_structured | X01 | ext | detailed | structured | 71 | 3.2596 | 0.2651 | 0.0554 | 6.0967 | 4.9654 | 0.502 | 8.2803 | 0 |
| X02_1_concise_plain | X02 | ext | concise | plain | 70 | 1.2416 | 0.7906 | 0.69 | 2.3405 | 0.9181 | 0.2193 | 8.2803 | 0 |
| X02_1_concise_structured | X02 | ext | concise | structured | 75 | 0.7271 | 0.9196 | 0.8973 | 6.3274 | 3.1562 | 0.2154 | 8.2803 | 0 |
| X02_1_detailed_plain | X02 | ext | detailed | plain | 79 | 1.0765 | 0.8265 | 0.7294 | 3.0882 | 1.7154 | 0.2195 | 8.2803 | 0 |
| X02_1_detailed_structured | X02 | ext | detailed | structured | 84 | 0.7275 | 0.9162 | 0.8956 | 6.9275 | 5.1746 | 0.3412 | 8.2803 | 0 |
| X02_2_concise_plain | X02 | ext | concise | plain | 64 | 1.2868 | 0.7708 | 0.6562 | 2.7956 | 1.3972 | 0.2939 | 8.2803 | 0 |
| X02_2_concise_structured | X02 | ext | concise | structured | 69 | 0.7357 | 0.9177 | 0.891 | 6.549 | 2.7092 | 0.2638 | 8.2803 | 0 |
| X02_2_detailed_plain | X02 | ext | detailed | plain | 73 | 1.1429 | 0.8094 | 0.6999 | 2.5357 | 0.9665 | 0.2126 | 8.2803 | 0 |
| X02_2_detailed_structured | X02 | ext | detailed | structured | 78 | 0.7166 | 0.9186 | 0.8961 | 6.395 | 3.6657 | 0.188 | 8.2803 | 0 |
| X02_3_concise_plain | X02 | ext | concise | plain | 69 | 1.3943 | 0.7838 | 0.727 | 2.3867 | 1.3385 | 0.2646 | 8.2803 | 0 |
| X02_3_concise_structured | X02 | ext | concise | structured | 74 | 0.7069 | 0.9235 | 0.9037 | 6.5168 | 3.1565 | 0.2506 | 8.2803 | 0 |
| X02_3_detailed_plain | X02 | ext | detailed | plain | 78 | 1.3063 | 0.7971 | 0.7097 | 2.2348 | 1.2555 | 0.1988 | 8.2803 | 0 |
| X02_3_detailed_structured | X02 | ext | detailed | structured | 83 | 0.8304 | 0.9039 | 0.8825 | 6.213 | 4.4825 | 0.2597 | 8.2803 | 0 |
| X02_4_concise_plain | X02 | ext | concise | plain | 66 | 1.354 | 0.7602 | 0.6489 | 2.2306 | 1.061 | 0.1905 | 8.2803 | 0 |
| X02_4_concise_structured | X02 | ext | concise | structured | 71 | 0.7335 | 0.9165 | 0.8877 | 6.3218 | 2.7048 | 0.2835 | 8.2803 | 0 |
| X02_4_detailed_plain | X02 | ext | detailed | plain | 75 | 1.2363 | 0.7876 | 0.6649 | 1.9494 | 0.8042 | 0.3256 | 8.2803 | 0 |
| X02_4_detailed_structured | X02 | ext | detailed | structured | 80 | 0.7501 | 0.9129 | 0.887 | 6.2616 | 3.8807 | 0.1817 | 8.2803 | 0 |
| X02_5_concise_plain | X02 | ext | concise | plain | 68 | 1.2532 | 0.7869 | 0.6899 | 2.5086 | 1.0527 | 0.2067 | 8.2803 | 0 |
| X02_5_concise_structured | X02 | ext | concise | structured | 73 | 0.7461 | 0.9176 | 0.897 | 6.2883 | 2.9483 | 0.2456 | 8.2803 | 0 |
| X02_5_detailed_plain | X02 | ext | detailed | plain | 77 | 0.998 | 0.8487 | 0.7739 | 3.7004 | 1.8893 | 0.2712 | 8.2803 | 0 |
| X02_5_detailed_structured | X02 | ext | detailed | structured | 82 | 0.7223 | 0.9165 | 0.8963 | 6.6836 | 4.6368 | 0.2445 | 8.2803 | 0 |
| X02_6_concise_plain | X02 | ext | concise | plain | 69 | 1.499 | 0.7619 | 0.687 | 1.8531 | 0.999 | 0.3012 | 8.2803 | 0 |
| X02_6_concise_structured | X02 | ext | concise | structured | 74 | 0.689 | 0.9293 | 0.9198 | 6.8238 | 3.4458 | 0.3012 | 8.2803 | 0 |
| X02_6_detailed_plain | X02 | ext | detailed | plain | 78 | 1.4728 | 0.7722 | 0.7068 | 1.7998 | 1.4391 | 0.2796 | 8.2803 | 0 |
| X02_6_detailed_structured | X02 | ext | detailed | structured | 83 | 0.8964 | 0.9002 | 0.8792 | 5.9691 | 4.2233 | 0.2827 | 8.2803 | 0 |
| X03_1_concise_plain | X03 | ext | concise | plain | 67 | 1.7399 | 0.5289 | 0.1358 | 1.8898 | 5.3136 | 0.6287 | 8.2803 | 0 |
| X03_1_concise_structured | X03 | ext | concise | structured | 72 | 2.65 | 0.4582 | 0.1624 | 1.8839 | 1.7 | 0.378 | 8.2803 | 0 |
| X03_1_detailed_plain | X03 | ext | detailed | plain | 83 | 0.9788 | 0.8305 | 0.6906 | 3.4903 | 2.3506 | 0.4601 | 8.2803 | 0 |
| X03_1_detailed_structured | X03 | ext | detailed | structured | 88 | 2.018 | 0.6888 | 0.5542 | 1.6963 | 1.9652 | 0.8266 | 8.2803 | 0 |
| X03_2_concise_plain | X03 | ext | concise | plain | 67 | 1.7565 | 0.535 | 0.1496 | 1.7638 | 5.0209 | 0.6026 | 8.2803 | 0 |
| X03_2_concise_structured | X03 | ext | concise | structured | 72 | 2.6385 | 0.4453 | 0.1295 | 2.1822 | 2.0399 | 0.3397 | 8.2803 | 0 |
| X03_2_detailed_plain | X03 | ext | detailed | plain | 83 | 0.8371 | 0.8745 | 0.7763 | 4.8782 | 3.0363 | 0.3937 | 8.2803 | 0 |
| X03_2_detailed_structured | X03 | ext | detailed | structured | 88 | 1.927 | 0.7228 | 0.6226 | 2.0868 | 2.4293 | 0.8412 | 8.2803 | 0 |
| X03_3_concise_plain | X03 | ext | concise | plain | 67 | 1.4711 | 0.6757 | 0.4111 | 1.0243 | 2.1041 | 0.41 | 8.2803 | 0 |
| X03_3_concise_structured | X03 | ext | concise | structured | 72 | 2.4187 | 0.5835 | 0.3926 | 0.2809 | 0.8162 | 0.5731 | 8.2803 | 0 |
| X03_3_detailed_plain | X03 | ext | detailed | plain | 83 | 0.8824 | 0.853 | 0.732 | 4.2043 | 2.732 | 0.493 | 8.2803 | 0 |
| X03_3_detailed_structured | X03 | ext | detailed | structured | 88 | 1.8703 | 0.7145 | 0.5884 | 1.9328 | 2.1065 | 0.8691 | 8.2803 | 0 |
| X03_4_concise_plain | X03 | ext | concise | plain | 66 | 1.8795 | 0.4698 | 0.0353 | 3.0879 | 7.0724 | 0.7038 | 8.2803 | 0 |
| X03_4_concise_structured | X03 | ext | concise | structured | 71 | 2.6289 | 0.4212 | 0.0774 | 2.8297 | 2.749 | 0.3772 | 8.2803 | 0 |
| X03_4_detailed_plain | X03 | ext | detailed | plain | 82 | 0.8565 | 0.8635 | 0.7537 | 4.4089 | 2.6606 | 0.4115 | 8.2803 | 0 |
| X03_4_detailed_structured | X03 | ext | detailed | structured | 87 | 1.8449 | 0.7103 | 0.5726 | 1.6595 | 1.758 | 0.8218 | 8.2803 | 0 |
| X03_5_concise_plain | X03 | ext | concise | plain | 65 | 1.5832 | 0.6036 | 0.2702 | 1.4539 | 3.9754 | 0.4892 | 8.2803 | 0 |
| X03_5_concise_structured | X03 | ext | concise | structured | 70 | 2.3873 | 0.5509 | 0.2947 | 0.6828 | 1.6235 | 0.5416 | 8.2803 | 0 |
| X03_5_detailed_plain | X03 | ext | detailed | plain | 81 | 0.9806 | 0.8236 | 0.6759 | 3.103 | 1.9451 | 0.3623 | 8.2803 | 0 |
| X03_5_detailed_structured | X03 | ext | detailed | structured | 86 | 1.7394 | 0.7508 | 0.6338 | 1.963 | 1.9118 | 0.7622 | 8.2803 | 0 |
| X03_6_concise_plain | X03 | ext | concise | plain | 67 | 1.7202 | 0.5138 | 0.101 | 2.2205 | 6.1302 | 0.6977 | 8.2803 | 0 |
| X03_6_concise_structured | X03 | ext | concise | structured | 72 | 2.6372 | 0.4375 | 0.1124 | 2.3655 | 2.2137 | 0.3314 | 8.2803 | 0 |
| X03_6_detailed_plain | X03 | ext | detailed | plain | 83 | 1.1258 | 0.785 | 0.6043 | 2.3753 | 1.9499 | 0.3377 | 8.2803 | 0 |
| X03_6_detailed_structured | X03 | ext | detailed | structured | 88 | 2.1293 | 0.6503 | 0.4833 | 1.475 | 1.6731 | 0.8468 | 8.2803 | 0 |
| X04_1_concise_plain | X04 | ext | concise | plain | 75 | 1.8949 | 0.6433 | 0.4929 | 0.0787 | 0.1221 | 0.3437 | 8.2803 | 0 |
| X04_1_concise_structured | X04 | ext | concise | structured | 80 | 2.6736 | 0.4197 | 0.1806 | 2.2119 | 1.2704 | 0.4078 | 8.2803 | 0 |
| X04_1_detailed_plain | X04 | ext | detailed | plain | 85 | 1.7571 | 0.675 | 0.5043 | 1.0477 | 1.1932 | 0.7657 | 8.2803 | 0 |
| X04_1_detailed_structured | X04 | ext | detailed | structured | 90 | 2.0176 | 0.6182 | 0.4191 | 1.8972 | 2.109 | 0.8778 | 8.2803 | 0 |
| X04_2_concise_plain | X04 | ext | concise | plain | 75 | 0.9882 | 0.8554 | 0.7707 | 3.7411 | 1.5475 | 0.2464 | 8.2803 | 0 |
| X04_2_concise_structured | X04 | ext | concise | structured | 80 | 1.9946 | 0.651 | 0.4429 | 0.2291 | 0.6065 | 0.4724 | 8.2803 | 0 |
| X04_2_detailed_plain | X04 | ext | detailed | plain | 85 | 1.3796 | 0.7656 | 0.6195 | 2.1826 | 1.8208 | 0.5334 | 8.2803 | 0 |
| X04_2_detailed_structured | X04 | ext | detailed | structured | 90 | 1.8393 | 0.6711 | 0.46 | 2.014 | 2.3469 | 0.9084 | 8.2803 | 0 |
| X04_3_concise_plain | X04 | ext | concise | plain | 77 | 0.8148 | 0.8968 | 0.868 | 5.5215 | 3.1466 | 0.1238 | 8.2803 | 0 |
| X04_3_concise_structured | X04 | ext | concise | structured | 82 | 1.9923 | 0.7056 | 0.6239 | 0.9868 | 1.396 | 0.506 | 8.2803 | 0 |
| X04_3_detailed_plain | X04 | ext | detailed | plain | 87 | 1.1076 | 0.8447 | 0.7854 | 4.6977 | 4.0828 | 0.7175 | 8.2803 | 0 |
| X04_3_detailed_structured | X04 | ext | detailed | structured | 92 | 1.3097 | 0.82 | 0.7449 | 5.038 | 4.9601 | 1.1788 | 8.2803 | 0 |
| X04_4_concise_plain | X04 | ext | concise | plain | 75 | 2.3023 | 0.5054 | 0.2591 | 0.6981 | 0.4741 | 0.4981 | 8.2803 | 0 |
| X04_4_concise_structured | X04 | ext | concise | structured | 80 | 2.7788 | 0.4207 | 0.1884 | 2.3079 | 1.0375 | 0.4588 | 8.2803 | 0 |
| X04_4_detailed_plain | X04 | ext | detailed | plain | 85 | 1.8987 | 0.6957 | 0.569 | 1.1976 | 1.3326 | 0.698 | 8.2803 | 0 |
| X04_4_detailed_structured | X04 | ext | detailed | structured | 90 | 1.8952 | 0.6886 | 0.5225 | 2.1225 | 2.3249 | 0.9154 | 8.2803 | 0 |
| X04_5_concise_plain | X04 | ext | concise | plain | 70 | 1.8603 | 0.5572 | 0.2446 | 0.7712 | 2.0708 | 0.531 | 8.2803 | 0 |
| X04_5_concise_structured | X04 | ext | concise | structured | 75 | 2.2263 | 0.4458 | 0.0585 | 2.3136 | 3.4697 | 0.5103 | 8.2803 | 0 |
| X04_5_detailed_plain | X04 | ext | detailed | plain | 80 | 1.9871 | 0.4496 | 0.0466 | 2.555 | 4.5246 | 0.2672 | 8.2803 | 0 |
| X04_5_detailed_structured | X04 | ext | detailed | structured | 85 | 2.0556 | 0.502 | 0.1404 | 2.1179 | 3.2218 | 0.5347 | 8.2803 | 0 |
| X04_6_concise_plain | X04 | ext | concise | plain | 81 | 1.2183 | 0.8064 | 0.7116 | 2.6907 | 1.776 | 0.2741 | 8.2803 | 0 |
| X04_6_concise_structured | X04 | ext | concise | structured | 86 | 2.0606 | 0.6322 | 0.4394 | 1.0128 | 1.1055 | 0.7987 | 8.2803 | 0 |
| X04_6_detailed_plain | X04 | ext | detailed | plain | 91 | 1.1766 | 0.8032 | 0.6839 | 4.4409 | 4.3869 | 1.0705 | 8.2803 | 0 |
| X04_6_detailed_structured | X04 | ext | detailed | structured | 96 | 1.4256 | 0.7382 | 0.5587 | 4.6567 | 5.2937 | 0.8355 | 8.2803 | 0 |

## Anexo B — predições resumidas por família (resposta primária)

Previsões individuais por `run_id`, dobra, esquema e modelo: `analysis/model_predictions.csv`.

| scheme | family | model | n | events | Brier | AUC | log_loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | F01C | C | 360 | 161 | 0.2813 | 0.4191 | 0.7674 |
| GROUP | F04 | C | 360 | 274 | 0.1966 | 0.4601 | 0.6055 |
| GROUP | F07 | C | 360 | 132 | 0.2685 | 0.5488 | 0.7538 |
| GROUP | F08 | C | 360 | 1 | 0.0523 | 0.0334 | 0.2367 |
| GROUP | F10 | C | 360 | 276 | 0.1664 | 0.6973 | 0.5057 |
| GROUP | F12 | C | 360 | 250 | 0.2003 | 0.7909 | 0.5894 |
| GROUP | F01C | D_LW | 360 | 161 | 0.2791 | 0.437 | 0.769 |
| GROUP | F04 | D_LW | 360 | 274 | 0.1898 | 0.4968 | 0.577 |
| GROUP | F07 | D_LW | 360 | 132 | 0.2675 | 0.54 | 0.7522 |
| GROUP | F08 | D_LW | 360 | 1 | 0.0646 | 0.4234 | 0.2704 |
| GROUP | F10 | D_LW | 360 | 276 | 0.1691 | 0.6635 | 0.5148 |
| GROUP | F12 | D_LW | 360 | 250 | 0.1992 | 0.7676 | 0.5857 |
| GROUP | F01C | D_E | 360 | 161 | 0.2845 | 0.4132 | 0.7769 |
| GROUP | F04 | D_E | 360 | 274 | 0.1973 | 0.458 | 0.6076 |
| GROUP | F07 | D_E | 360 | 132 | 0.2647 | 0.5488 | 0.7403 |
| GROUP | F08 | D_E | 360 | 1 | 0.0519 | 0.0334 | 0.2356 |
| GROUP | F10 | D_E | 360 | 276 | 0.1671 | 0.6861 | 0.5089 |
| GROUP | F12 | D_E | 360 | 250 | 0.2077 | 0.7536 | 0.6045 |
| GROUP | F01C | D_kNN | 360 | 161 | 0.2725 | 0.4214 | 0.7457 |
| GROUP | F04 | D_kNN | 360 | 274 | 0.1896 | 0.5062 | 0.5759 |
| GROUP | F07 | D_kNN | 360 | 132 | 0.2643 | 0.549 | 0.7391 |
| GROUP | F08 | D_kNN | 360 | 1 | 0.0712 | 0.4652 | 0.287 |
| GROUP | F10 | D_kNN | 360 | 276 | 0.1687 | 0.6982 | 0.5116 |
| GROUP | F12 | D_kNN | 360 | 250 | 0.1999 | 0.7967 | 0.5889 |
| GROUP | F01C | C_quad | 360 | 161 | 0.2907 | 0.3876 | 0.7886 |
| GROUP | F04 | C_quad | 360 | 274 | 0.1888 | 0.5204 | 0.5692 |
| GROUP | F07 | C_quad | 360 | 132 | 0.2628 | 0.555 | 0.7343 |
| GROUP | F08 | C_quad | 360 | 1 | 0.0286 | 0.1031 | 0.1629 |
| GROUP | F10 | C_quad | 360 | 276 | 0.1785 | 0.5845 | 0.5411 |
| GROUP | F12 | C_quad | 360 | 250 | 0.1976 | 0.78 | 0.5834 |
| LOFO | F01C | C | 360 | 161 | 0.2882 | 0.5116 | 0.8224 |
| LOFO | F04 | C | 360 | 274 | 0.2049 | 0.5036 | 0.6954 |
| LOFO | F07 | C | 360 | 132 | 0.2672 | 0.5731 | 0.7698 |
| LOFO | F08 | C | 360 | 1 | 0.2009 | 0.5627 | 0.5896 |
| LOFO | F10 | C | 360 | 276 | 0.1693 | 0.6947 | 0.5151 |
| LOFO | F12 | C | 360 | 250 | 0.2536 | 0.644 | 0.7047 |
| LOFO | F01C | D_LW | 360 | 161 | 0.3388 | 0.5235 | 1.354 |
| LOFO | F04 | D_LW | 360 | 274 | 0.2048 | 0.5036 | 0.6941 |
| LOFO | F07 | D_LW | 360 | 132 | 0.2877 | 0.5429 | 0.9438 |
| LOFO | F08 | D_LW | 360 | 1 | 0.1856 | 0.4373 | 0.558 |
| LOFO | F10 | D_LW | 360 | 276 | 0.1691 | 0.6965 | 0.515 |
| LOFO | F12 | D_LW | 360 | 250 | 0.2685 | 0.6496 | 0.7405 |
| LOFO | F01C | D_E | 360 | 161 | 0.3423 | 0.519 | 1.3796 |
| LOFO | F04 | D_E | 360 | 274 | 0.2046 | 0.5008 | 0.6912 |
| LOFO | F07 | D_E | 360 | 132 | 0.2685 | 0.5718 | 0.7777 |
| LOFO | F08 | D_E | 360 | 1 | 0.2011 | 0.5348 | 0.5894 |
| LOFO | F10 | D_E | 360 | 276 | 0.1692 | 0.6881 | 0.5145 |
| LOFO | F12 | D_E | 360 | 250 | 0.274 | 0.6595 | 0.7534 |
| LOFO | F01C | D_kNN | 360 | 161 | 0.3236 | 0.5132 | 1.0659 |
| LOFO | F04 | D_kNN | 360 | 274 | 0.2056 | 0.4983 | 0.7068 |
| LOFO | F07 | D_kNN | 360 | 132 | 0.2635 | 0.5917 | 0.7503 |
| LOFO | F08 | D_kNN | 360 | 1 | 0.1476 | 0.5348 | 0.4748 |
| LOFO | F10 | D_kNN | 360 | 276 | 0.1667 | 0.7183 | 0.5089 |
| LOFO | F12 | D_kNN | 360 | 250 | 0.2363 | 0.6295 | 0.6661 |
| LOFO | F01C | C_quad | 360 | 161 | 0.3273 | 0.4966 | 1.3735 |
| LOFO | F04 | C_quad | 360 | 274 | 0.1968 | 0.5168 | 0.6226 |
| LOFO | F07 | C_quad | 360 | 132 | 0.3145 | 0.544 | 1.0337 |
| LOFO | F08 | C_quad | 360 | 1 | 0.2654 | 0.5348 | 0.7253 |
| LOFO | F10 | C_quad | 360 | 276 | 0.1962 | 0.5132 | 0.5896 |
| LOFO | F12 | C_quad | 360 | 250 | 0.2788 | 0.67 | 0.7671 |
| EXT | X01 | C | 240 | 78 | 0.2268 | 0.5475 | 0.6452 |
| EXT | X02 | C | 240 | 56 | 0.5254 | 0.5131 | 1.4949 |
| EXT | X03 | C | 240 | 113 | 0.2762 | 0.5176 | 0.7562 |
| EXT | X04 | C | 240 | 223 | 0.1716 | 0.7117 | 0.5197 |
| EXT | X01 | D_LW | 240 | 78 | 0.2168 | 0.5827 | 0.6242 |
| EXT | X02 | D_LW | 240 | 56 | 0.5267 | 0.5126 | 1.4808 |
| EXT | X03 | D_LW | 240 | 113 | 0.2757 | 0.527 | 0.7557 |
| EXT | X04 | D_LW | 240 | 223 | 0.1636 | 0.7038 | 0.5033 |
| EXT | X01 | D_E | 240 | 78 | 0.2189 | 0.5689 | 0.6287 |
| EXT | X02 | D_E | 240 | 56 | 0.513 | 0.5107 | 1.4353 |
| EXT | X03 | D_E | 240 | 113 | 0.2743 | 0.511 | 0.751 |
| EXT | X04 | D_E | 240 | 223 | 0.1721 | 0.7236 | 0.5226 |
| EXT | X01 | D_kNN | 240 | 78 | 0.2304 | 0.5506 | 0.6522 |
| EXT | X02 | D_kNN | 240 | 56 | 0.5253 | 0.5131 | 1.5088 |
| EXT | X03 | D_kNN | 240 | 113 | 0.2839 | 0.5089 | 0.7777 |
| EXT | X04 | D_kNN | 240 | 223 | 0.1455 | 0.7196 | 0.4577 |
| EXT | X01 | C_quad | 240 | 78 | 0.3042 | 0.4854 | 0.8216 |
| EXT | X02 | C_quad | 240 | 56 | 0.4661 | 0.449 | 1.2337 |
| EXT | X03 | C_quad | 240 | 113 | 0.2677 | 0.5601 | 0.7345 |
| EXT | X04 | C_quad | 240 | 223 | 0.1789 | 0.7156 | 0.5417 |
