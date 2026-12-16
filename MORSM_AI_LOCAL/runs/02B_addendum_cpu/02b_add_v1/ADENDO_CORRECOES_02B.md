# MORSM-AI — Passo 02-B: adendo de correções obrigatórias (`02B-addendum-1.0.0`)

Gerado em 2026-12-16T16:45:39Z por `addendum_02b.py` (SHA-256 `aa6bbb027ef21f60c05ce663989d8fe74d00ad106b00d97b0e60921adc3c64b6`), em CPU, sem nova inferência e sem carregar o modelo. Parecer aplicado: `MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md` (SHA-256 `b8589a71413146921ba2ae2576f21af9839324c396cbe0760eb17b724a2d1c45`), §3. Relatório do 02-B a que se refere: SHA-256 `9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42`. A campanha `runs/local_v1_r2/02B_cuda`, a análise `02B-analysis-1.0.1` e o relatório original não foram alterados: manifesto da campanha antes e depois com 9426 arquivos, idêntico = True.

Este adendo não é aprovação humana nem libera o 02-C. Os itens que dependem de pessoa (revisão cega) ficam registrados como pendentes, com o material preparado.

## 1. Predições individuais, consistência e calibração (parecer §3.1)

As predições individuais dos modelos A, B e C (47520 linhas: 3 respostas × 3 modelos × 3 esquemas) foram refeitas com o mesmo código congelado (`step02b._fit_predict`) e as mesmas divisões, e gravadas em `analysis/pred_individual.csv` (run_id, família, instância, bloco, tratamento, dobra, C escolhido, rótulo e probabilidade). Teste de consistência: 162/162 linhas de `pred_folds.csv` e `pred_summary.csv` reproduzidas (Brier, AUC, log loss, ECE, inclinação e intercepto de calibração, prevalência, n e C), desvio máximo 1.3e-12 (tolerância 1e-09).
 As mesmas predições, reproduzidas de forma independente pelo código do 02-B.M, diferem no máximo 6.2e-13 em probabilidade (0 ausentes).


**Correção da Figura G10.** A G10 do relatório saiu só com a diagonal. Causa: o gráfico filtrava `pred_reliability.csv` pela coluna `scheme` com os rótulos longos de `pred_summary` ("LOFO (família retida)"…), enquanto a tabela de calibração usa "LOFO", "GROUP" e "TEST"; nenhuma linha casava, e a verificação de marcas aceitava 0 = 0. Os dados de calibração estavam corretos: a tabela recalculada a partir das predições individuais é idêntica à salva (desvio 1.1e-16). A Figura A1 é a G10 corrigida; a verificação de marcas agora exige pelo menos um ponto por painel.

A Figura A1 mostra, para o modelo C, a taxa observada de sucesso contra a probabilidade média prevista em cada decil de probabilidade, nos três esquemas de validação (à esquerda, sucesso estrito; à direita, normalizado); a diagonal tracejada é a calibração perfeita. O GROUP fica perto da diagonal nas duas respostas. Fora das famílias de treino a calibração se degrada de forma desigual: o decil de maior probabilidade prevista, com a inclinação de calibração agrupada entre parênteses, é, no sucesso estrito, GROUP 0,61 → 0,516 (inclinação 0,80); LOFO 0,94 → 0,005 (inclinação -0,41); TEST 0,60 → 0,547 (inclinação 0,34); no normalizado, GROUP 0,88 → 0,772 (inclinação 0,91); LOFO 0,95 → 0,767 (inclinação 0,48); TEST 0,93 → 0,284 (inclinação -0,07). A inversão é forte no estrito do LOFO e no normalizado externo; o normalizado do LOFO acompanha a diagonal mais de perto. Os decis misturam famílias, então a curva também reflete composição entre famílias.

<p align="center">Figura A1 - Calibração do modelo C por esquema de validação (G10 corrigida)</p>

![Calibração do modelo C por esquema de validação](figures/A1_G10_calibracao_corrigida.png)

Fonte: elaboração própria a partir das predições individuais refeitas do Passo 02-B (sem nova inferência).

**AUC por família.** A AUC agrupada mistura a separação entre famílias com a separação dentro delas. A tabela abaixo dá, para o modelo C, a AUC média das famílias com as duas classes presentes (macro), a cobertura dessas famílias em execuções e a mesma média sem F08 (por família, modelo e esquema em `analysis/auc_by_family.csv`):

| scheme | response | families | AUC_defined | coverage_runs | AUC_family_macro | AUC_family_macro_sem_F08 | AUC_pooled |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | normalized_success | 6 | 6 | 1 | 0.4916 | 0.5833 | 0.7719 |
| GROUP | success | 6 | 6 | 1 | 0.3848 | 0.4523 | 0.6491 |
| GROUP | truncated | 6 | 4 | 0.6667 | 0.6869 | 0.6424 | 0.9562 |
| LOFO | normalized_success | 6 | 6 | 1 | 0.5816 | 0.5854 | 0.6958 |
| LOFO | success | 6 | 6 | 1 | 0.4493 | 0.4238 | 0.3066 |
| LOFO | truncated | 6 | 4 | 0.6667 | 0.7861 | 0.7647 | 0.7527 |
| TEST | normalized_success | 4 | 4 | 1 | 0.5725 | 0.5725 | 0.5079 |
| TEST | success | 4 | 4 | 1 | 0.4107 | 0.4107 | 0.5428 |
| TEST | truncated | 4 | 1 | 0.25 | 0.3066 | 0.3066 | 0.0933 |

No GROUP a AUC agrupada do C é alta e a média por família fica perto de 0,5 ou abaixo: grande parte da discriminação agrupada é compatível com diferenças entre famílias. Isso não demonstra ausência de sinal dentro das famílias (sem F08, a média é 0,58). É a mesma leitura do 02-B.M (§6.4 daquele relatório).

**Truncamento e o critério de Brier.** O critério pré-registrado exige Brier(C) ≤ Brier(B) − 0,01 **e** Brier(C) < Brier(A) (`criterio_Brier`). A coluna `delta_alcancavel` diz se a primeira parte é possível: onde Brier(B) < 0,01, ela exigiria Brier negativo, ou seja, é inalcançável por construção. No LOFO, C cumpre a primeira parte (0,0925 ≤ 0,1299) e falha a segunda (A = 0,0468). A regra original fica mantida e o veredito não muda; registra-se a limitação:

| scheme | response | Brier_A | Brier_B | Brier_C | delta_alcancavel | criterio_Brier | pre_geracao_util |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | truncated | 0.04297 | 0.04119 | 0.02927 | True | True | True |
| LOFO | truncated | 0.0468 | 0.13991 | 0.09249 | True | False | False |
| TEST | truncated | 0.00486 | 0.00646 | 0.00317 | False | False | False |

## 2. Replicação externa, métodos de intervalo e multiplicidade (parecer §3.2)

O relatório do 02-B (§9.1) afirma que, dos 17 pares termo × resposta cujo intervalo bootstrap de desenvolvimento exclui zero, 17 mantêm o sinal nas famílias externas e 17 caem no intervalo de predição. A tabela de replicação publicada no §7.2 mostrava só 4 das 7 respostas (28 pares), com 12 desses 17. Os dados completos estavam em `analysis/replication.csv` (49 pares). Conferência: dos 17 pares, 17 mantêm o sinal, 17 caem no intervalo de predição t(G−1) de desenvolvimento e 12 têm intervalo externo que também exclui zero. Os cinco que faltavam na tabela publicada (H_policy_mean/T, prompt_tokens/S, prompt_tokens/C, success_pp/T, success_pp/SC) estão abaixo com os demais. A alegação 17/17 fica verificada quanto ao sinal, com três ressalvas. (i) Dois dos 17 (prompt_tokens de S e de C) são constantes de desenho (o comprimento do prompt não varia entre sementes), e sua "replicação" não é evidência de efeito estocástico: restam 15 efeitos estocásticos replicados em sinal, dos quais 10 têm intervalo externo que exclui zero. (ii) "Cair no intervalo de predição" quase não informa: o intervalo de predição t(G−1) de desenvolvimento inclui zero em 16 dos 17 pares, então seria satisfeito também por efeito nulo. (iii) A replicação é de sinal, não de magnitude.

Intervalos DerSimonian–Laird (pré-registrados) dos mesmos 17 pares, no desenvolvimento; ND quando degenerado:

| term | metric | mean_effect | re_mean | re_se | tau2 | I2 | pred_lo | pred_hi | dl_degenerate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T | H_policy_mean | 0.49 | 0.4878 | 0.104 | 0.0639 | 0.9921 | -0.2709 | 1.2466 | False |
| T | normalized_success_pp | -7.2222 | -5.2694 | 2.795 | 22.4077 | 0.5773 | -20.5322 | 9.9934 | False |
| CT | normalized_success_pp | 2.7778 | 2.373 | 1.5433 | 6.5961 | 0.5318 | -5.9461 | 10.692 | False |
| C | output_tokens | 7.9222 | 5.3831 | 1.2057 | 7.8511 | 0.9844 | -3.0861 | 13.8524 | False |
| T | output_tokens | 1.6796 | 0.9537 | 0.382 | 0.5116 | 0.8472 | -1.2978 | 3.2051 | False |
| CT | output_tokens | 1.4963 | 0.8917 | 0.3496 | 0.4215 | 0.7935 | -1.1557 | 2.939 | False |
| S | prompt_tokens | 10.3333 | ND | ND | ND | ND | ND | ND | True |
| C | prompt_tokens | 5 | ND | ND | ND | ND | ND | ND | True |
| T | success_pp | -6.8519 | -1.2629 | 1.4817 | 5.0658 | 0.6877 | -8.7445 | 6.2188 | False |
| SC | success_pp | 2.5926 | 1.1891 | 1.3407 | 5.8861 | 0.7597 | -6.507 | 8.8853 | False |
| S | total_tokens | 10.6333 | 10.8074 | 1.785 | 17.6568 | 0.997 | -1.8682 | 23.483 | False |
| C | total_tokens | 12.9222 | 10.3831 | 1.2057 | 7.8511 | 0.9844 | 1.9139 | 18.8524 | False |
| T | total_tokens | 1.6796 | 0.9537 | 0.382 | 0.5116 | 0.8472 | -1.2978 | 3.2051 | False |
| CT | total_tokens | 1.4963 | 0.8917 | 0.3496 | 0.4215 | 0.7935 | -1.1557 | 2.939 | False |
| C | truncated_pp | 8.7963 | ND | ND | ND | ND | ND | ND | True |
| T | truncated_pp | 1.5741 | ND | ND | ND | ND | ND | ND | True |
| CT | truncated_pp | 1.3889 | ND | ND | ND | ND | ND | ND | True |

| term | metric | dev_effect | dev_boot_lo | dev_boot_hi | test_effect | test_boot_lo | test_boot_hi | same_sign | test_inside_dev_prediction | test_interval_excludes_zero | na_tabela_do_relatorio | estimando |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T | H_policy_mean | 0.49 | 0.4675 | 0.5146 | 0.4269 | 0.3742 | 0.4875 | True | True | True | False | efeito estocástico médio por família |
| T | normalized_success_pp | -7.2222 | -12.2222 | -2.4074 | -10.8333 | -17.0833 | -4.375 | True | True | True | True | efeito estocástico médio por família |
| CT | normalized_success_pp | 2.7778 | 0.1852 | 5.3704 | 2.5 | -1.2552 | 6.4583 | True | True | False | True | efeito estocástico médio por família |
| C | output_tokens | 7.9222 | 7.1471 | 8.7797 | 1.025 | 0.4313 | 1.7312 | True | True | True | True | efeito estocástico médio por família |
| T | output_tokens | 1.6796 | 0.8416 | 2.5084 | 0.7208 | 0.1417 | 1.3917 | True | True | True | True | efeito estocástico médio por família |
| CT | output_tokens | 1.4963 | 0.8194 | 2.2232 | 0.7667 | 0.1833 | 1.4814 | True | True | True | True | efeito estocástico médio por família |
| S | prompt_tokens | 10.3333 | 10.3333 | 10.3333 | 12 | 12 | 12 | True | True | True | False | constante de desenho (comprimento do prompt; sem variação entre sementes) |
| C | prompt_tokens | 5 | 5 | 5 | 5 | 5 | 5 | True | True | True | False | constante de desenho (comprimento do prompt; sem variação entre sementes) |
| T | success_pp | -6.8519 | -11.3912 | -2.1296 | -11.875 | -17.5 | -6.25 | True | True | True | False | efeito estocástico médio por família |
| SC | success_pp | 2.5926 | 0.0926 | 5 | 2.7083 | -1.0417 | 6.25 | True | True | False | False | efeito estocástico médio por família |
| S | total_tokens | 10.6333 | 9.5703 | 11.7231 | 11.7333 | 11.1792 | 12.2501 | True | True | True | True | efeito estocástico médio por família |
| C | total_tokens | 12.9222 | 12.1507 | 13.7973 | 6.025 | 5.4271 | 6.7335 | True | True | True | True | efeito estocástico médio por família |
| T | total_tokens | 1.6796 | 0.8139 | 2.5954 | 0.7208 | 0.1396 | 1.3813 | True | True | True | True | efeito estocástico médio por família |
| CT | total_tokens | 1.4963 | 0.8416 | 2.1907 | 0.7667 | 0.1874 | 1.5002 | True | True | True | True | efeito estocástico médio por família |
| C | truncated_pp | 8.7963 | 7.6852 | 10.0926 | 0.625 | 0 | 1.4583 | True | True | False | True | efeito estocástico médio por família |
| T | truncated_pp | 1.5741 | 0.5556 | 2.7778 | 0.625 | 0 | 1.4583 | True | True | False | True | efeito estocástico médio por família |
| CT | truncated_pp | 1.3889 | 0.3704 | 2.5926 | 0.625 | 0 | 1.4583 | True | True | False | True | efeito estocástico médio por família |

Métodos de intervalo e graus de liberdade (os três respondem a perguntas diferentes e não se escolhe entre eles por conveniência):

- **Bootstrap condicional** (B = 2000, instâncias reamostradas dentro de cada família, famílias fixas): incerteza do efeito médio *nas famílias observadas*; não cobre uma família nova. Largura zero quando todas as instâncias têm o mesmo efeito (constantes de desenho ou ausência de eventos).
- **Intervalo de predição t(G − 1)** (pós-hoc, análise 1.0.1): efeito de uma família nova, tratando os efeitos das famílias como sorteios trocáveis; G − 1 graus de liberdade (5 no desenvolvimento, 3 nas externas).
- **DerSimonian–Laird** (pré-registrado): média de efeitos aleatórios e intervalo de predição com t(k − 2); degenerado (ND) quando alguma família tem variância intra nula, porque o peso dela seria infinito.

| grupo | familias | contrastes | gl_t_predicao | gl_DL_predicao | DL_degenerado | DL_degenerado_quais | bootstrap_largura_zero | intervalos_excluem_zero | esperado_sob_H0_global |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dev | 6 | 49 | 5 | 4 | 14 | S/prompt_tokens; C/prompt_tokens; T/prompt_tokens; SC/prompt_tokens; ST/prompt_tokens; CT/prompt_tokens; SCT/prompt_tokens; S/truncated_pp; C/truncated_pp; T/truncated_pp; SC/truncated_pp; ST/truncated_pp; CT/truncated_pp; SCT/truncated_pp | S/prompt_tokens; C/prompt_tokens; T/prompt_tokens; SC/prompt_tokens; ST/prompt_tokens; CT/prompt_tokens; SCT/prompt_tokens | 17 | 2.45 |
| test | 4 | 49 | 3 | 2 | 14 | S/prompt_tokens; C/prompt_tokens; T/prompt_tokens; SC/prompt_tokens; ST/prompt_tokens; CT/prompt_tokens; SCT/prompt_tokens; S/truncated_pp; C/truncated_pp; T/truncated_pp; SC/truncated_pp; ST/truncated_pp; CT/truncated_pp; SCT/truncated_pp | S/prompt_tokens; C/prompt_tokens; T/prompt_tokens; SC/prompt_tokens; ST/prompt_tokens; CT/prompt_tokens; SCT/prompt_tokens | 16 | 2.45 |

**Multiplicidade.** São 49 contrastes por grupo (7 termos × 7 respostas), não independentes, com intervalos marginais de 95 % sem ajuste. Sob nulidade global seriam esperados cerca de 2,45 intervalos excluindo zero por acaso. Os sinais replicados são descritivos e não constituem confirmação populacional: as famílias externas compartilham tipo de saída e avaliador com famílias de desenvolvimento.

## 3. Auditoria independente e cega dos oráculos e dos ND (parecer §3.3)

**Estado: PENDENTE — exige pessoa independente; não foi executada e não é simulada aqui.** O material foi preparado: `revisao_humana/REVISAO_CEGA_02B.csv` (555 itens em ordem aleatória, semente 20261216) traz família, formato exigido, gabarito, saída original e se a geração terminou com EOS, sem tratamento (estilo, contrato, temperatura, semente) e sem as classificações automáticas; `chave_revisao_humana/CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv`, em pasta separada, liga cada item ao run_id, ao tratamento e às classificações do avaliador e do oráculo; o cegamento é procedimental (a chave está no mesmo pacote de evidências e deve ser entregue ao revisor só depois). As instruções estão em `revisao_humana/INSTRUCOES.md`. O pacote é deliberadamente enriquecido em divergências (346 dos 555 itens), não é amostra representativa das saídas. Composição:

| estrato | itens |
| --- | --- |
| F08: divergência avaliador × oráculo (todas, inclui trajetórias pareadas do teto) | 346 |
| F10: amostra das concordâncias (30) | 30 |
| F08: amostra das concordâncias (30) | 30 |
| F01C: amostra das concordâncias (30) | 30 |
| F04: amostra das concordâncias (15) | 15 |
| F07: amostra das concordâncias (15) | 15 |
| X04: amostra das concordâncias (15) | 15 |
| X02: amostra das concordâncias (15) | 15 |
| F12: amostra das concordâncias (15) | 15 |
| X03: amostra das concordâncias (15) | 15 |
| X01: amostra das concordâncias (15) | 15 |
| ND por formato: amostra cega do 02-B (nd_sample.csv) | 14 |

As classificações anteriores não são sobrescritas: o resultado da revisão entrará num adendo próprio, ao lado das classes originais.

**Equivalência textual dos contratos (mantida explícita).** A auditoria de contratos feita antes da geração (`manifest/contract_audit.csv` da campanha) confere, para as 312 tarefas de texto, que os pares de contrato (plain × structured) têm a mesma primeira linha de enunciado e a cauda de contrato prevista, e que os pares de estilo recuperam os mesmos parâmetros da tarefa: pares de contrato equivalentes 312/312, pares de estilo equivalentes em parâmetros 312/312, cauda correta 324/324, tarefas aprovadas 324/324. A equivalência é de conteúdo da tarefa, não de comprimento: o contrato estruturado acrescenta tokens fixos de entrada.

**Errata de redação (estilo × contrato).** O relatório do 02-B diz, no §9.1 e nas limitações, que "o estilo mistura conteúdo, comprimento e contrato" (também no REPORT_FOR_REVIEW: "Estilo mistura redação, comprimento e contrato"). Isso está errado: o contrato é um fator cruzado e fica fixo dentro do contraste de estilo. A redação correta é: *o contraste de estilo (detailed − concise) mistura comprimento, redação e conteúdo redundante; o contrato é fator separado, cruzado com o estilo, e não entra nesse contraste.* O original fica preservado; a correção vale a partir deste adendo.

## 4. Variância em três níveis, Pareto externo e custos por família (parecer §3.4)

O "V_intra" das figuras G04 e G13 é a variância dentro da família, que junta a variação entre instâncias e a variação entre sementes; não é variância estocástica pura. A decomposição em três níveis, com pesos iguais (1/G por família, 1/n por instância, 1/n por semente) e ddof = 0, é Var_total = E_F E_I Var_semente + E_F Var_I E_semente + Var_F E_I E_semente = W + B_I + B_F. Erro máximo da identidade: 5.7e-13; V_intra do 02-B = W + B_I com diferença máxima 5.7e-14; V_intra salvo na análise 1.0.1 reproduzido com diferença máxima 1.4e-14. Tabela completa (tokens totais e de saída) em `analysis/variance_three_levels.csv`.

| grupo | style | contract | temperature | W_semente | B_instancia | B_familia | Var_total | V_intra_02B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dev | concise | plain | 0.3 | 10.87 | 23.85 | 122.95 | 157.66 | 34.71 |
| dev | concise | plain | 0.9 | 54.49 | 31.5 | 148.99 | 234.97 | 85.98 |
| dev | concise | structured | 0.3 | 139.61 | 55.98 | 522.19 | 717.77 | 195.58 |
| dev | concise | structured | 0.9 | 234.7 | 99.62 | 597.57 | 931.9 | 334.32 |
| dev | detailed | plain | 0.3 | 13.31 | 24.21 | 158.11 | 195.63 | 37.52 |
| dev | detailed | plain | 0.9 | 27.09 | 19.25 | 137.27 | 183.61 | 46.33 |
| dev | detailed | structured | 0.3 | 149.37 | 58.46 | 583.9 | 791.73 | 207.84 |
| dev | detailed | structured | 0.9 | 263.46 | 54.63 | 694.64 | 1012.74 | 318.1 |
| test | concise | plain | 0.3 | 0.56 | 4.74 | 104.39 | 109.69 | 5.3 |
| test | concise | plain | 0.9 | 2.26 | 4.88 | 105.04 | 112.18 | 7.14 |
| test | concise | structured | 0.3 | 1.15 | 5.33 | 114.45 | 120.92 | 6.48 |
| test | concise | structured | 0.9 | 94.88 | 15.7 | 146.01 | 256.58 | 110.58 |
| test | detailed | plain | 0.3 | 0.44 | 3.44 | 78.91 | 82.79 | 3.88 |
| test | detailed | plain | 0.9 | 2.03 | 3.98 | 78.6 | 84.61 | 6.01 |
| test | detailed | structured | 0.3 | 0.4 | 3.6 | 79.32 | 83.31 | 4 |
| test | detailed | structured | 0.9 | 82.83 | 13.92 | 73.91 | 170.66 | 96.74 |

Nos tokens totais, somando os 8 tratamentos, a parcela entre sementes é minoritária na variância **total** (W: 21,1 % no desenvolvimento e 18,1 % nas externas), que é dominada pelas diferenças entre famílias. Dentro do **V_intra** usado no Pareto (W + B_I, sem B_F), porém, a parcela entre sementes é a maior no agregado (71 % no desenvolvimento, 77 % nas externas), sobretudo em T = 0,9 e no contrato estruturado; no tratamento primário concise/plain/T0,3 domina a parcela entre instâncias (W 10,87 contra B_I 23,85). Assim, o "V_intra" do 02-B mistura ruído de amostragem e heterogeneidade entre instâncias, em proporções que mudam com o tratamento, e não deve ser lido como variância estocástica pura.

A Figura A2 empilha, para cada tratamento, as três parcelas da variância dos tokens totais: entre sementes (W), entre instâncias dentro da família (B_I) e entre famílias (B_F), no desenvolvimento (à esquerda) e nas famílias externas (à direita). Os rótulos do eixo horizontal são estilo|contrato|temperatura.

<p align="center">Figura A2 - Variância dos tokens totais em três níveis por tratamento</p>

![Variância dos tokens totais em três níveis por tratamento](figures/A2_variancia_tres_niveis.png)

Fonte: elaboração própria a partir dos registros do Passo 02-B (sem nova inferência).

**Pareto externo (descritivo).** Os mesmos três objetivos (média de tokens, V_intra, 1 − taxa de sucesso) nos 8 tratamentos das famílias externas. Não dominados: estrito — c|pla|T0.3, c|pla|T0.9, d|pla|T0.3; normalizado — c|pla|T0.3, c|pla|T0.9, d|pla|T0.3. O tratamento concise/plain/T0,3, não dominado no desenvolvimento, também é não dominado nas externas, mas não é o único; fica como baseline, não como ótimo robusto validado. Sensibilidades (sem cada família externa, ddof = 1, Var_total) em `analysis/pareto_test_all.csv`.

| success | treatment | mean_tokens | variance | one_minus_p | non_dominated | dominated_by |
| --- | --- | --- | --- | --- | --- | --- |
| estrito | c\|pla\|T0.3 | 70.775 | 5.3008 | 0.5083 | True | ND |
| estrito | c\|pla\|T0.9 | 70.6917 | 7.1397 | 0.65 | True | ND |
| estrito | c\|str\|T0.3 | 76.2583 | 6.4797 | 0.5583 | False | c\|pla\|T0.3 |
| estrito | c\|str\|T0.9 | 77.6333 | 110.575 | 0.7 | False | c\|pla\|T0.3;c\|pla\|T0.9;c\|str\|T0.3 |
| estrito | d\|pla\|T0.3 | 82.6583 | 3.8775 | 0.525 | True | ND |
| estrito | d\|pla\|T0.9 | 82.65 | 6.0128 | 0.6667 | False | c\|pla\|T0.3 |
| estrito | d\|str\|T0.3 | 87.6917 | 3.9975 | 0.5667 | False | d\|pla\|T0.3 |
| estrito | d\|str\|T0.9 | 89.2917 | 96.7425 | 0.6167 | False | c\|pla\|T0.3;c\|str\|T0.3;d\|pla\|T0.3;d\|str\|T0.3 |
| normalizado | c\|pla\|T0.3 | 70.775 | 5.3008 | 0.4417 | True | ND |
| normalizado | c\|pla\|T0.9 | 70.6917 | 7.1397 | 0.575 | True | ND |
| normalizado | c\|str\|T0.3 | 76.2583 | 6.4797 | 0.475 | False | c\|pla\|T0.3 |
| normalizado | c\|str\|T0.9 | 77.6333 | 110.575 | 0.625 | False | c\|pla\|T0.3;c\|pla\|T0.9;c\|str\|T0.3 |
| normalizado | d\|pla\|T0.3 | 82.6583 | 3.8775 | 0.4417 | True | ND |
| normalizado | d\|pla\|T0.9 | 82.65 | 6.0128 | 0.575 | False | c\|pla\|T0.3 |
| normalizado | d\|str\|T0.3 | 87.6917 | 3.9975 | 0.4667 | False | d\|pla\|T0.3 |
| normalizado | d\|str\|T0.9 | 89.2917 | 96.7425 | 0.4833 | False | c\|pla\|T0.3;c\|str\|T0.3;d\|pla\|T0.3;d\|str\|T0.3 |

**Sensibilidade sem F08 (desenvolvimento).** A análise primária mantém F08. Sem ela, não dominados: estrito — c|pla|T0.3, d|pla|T0.3; normalizado — c|pla|T0.3, d|pla|T0.3. A recomputação do Pareto de desenvolvimento reproduz `pareto_all.csv` (= True).

**Custo e desempenho por família.** `analysis/family_treatment.csv` traz, por família e tratamento, tokens totais e de saída médios e as taxas de sucesso estrito, normalizado e de truncamento, no desenvolvimento e nas externas. Para estudos futuros, a restrição mínima de qualidade (por exemplo, taxa de sucesso por família não inferior a um limite fixado) deve ser pré-especificada antes de escolher tratamentos; este adendo não fixa nenhuma, porque o 02-B não a pré-registrou.

## 5. Gate de EOS e versionamento do código (parecer §3.5)

**Formulação corrigida.** Sob política de parada exclusivamente por EOS ou teto: *truncado ⇔ (sem EOS) ∧ (T_out = cap)*; EOS no último token permitido (T_out = cap com EOS) não é truncamento. A verificação do relatório tinha o rótulo "truncado ⇔ sem EOS ⇔ T_out = cap", falso nesse caso de fronteira; o predicado de fato verificado (truncado = sem EOS, e truncado ⇒ T_out = cap) e o executor (`engine.generate`, que aborta se parar sem EOS antes do teto) já estavam corretos. A regra corrigida está em `analysis_core.truncation_expected`, com testes unitários do caso de fronteira (`tests/test_closing.py`). Aplicada aos 4620 registros do 02-B: 160 truncados, 0 com EOS exatamente no teto, 0 divergências. Nenhum dado anterior foi alterado.

**Versões do código.** Hashes separados de geração, avaliação e análise: no congelamento do 02-B (`protocol/FROZEN_02B.json`), na cópia da campanha, no commit do 02-B (`767daba`) e agora (tabela completa em `analysis/code_versions.csv`). Arquivos de geração e avaliação iguais ao congelado: 5/6. Arquivos de análise alterados depois do congelamento: step02b.py, step02b_report.py, analysis_core.py (análise 1.0.1 e a função acrescentada em `analysis_core.py` por este adendo). Na geração, `run.py` difere do congelado: a D44 do 02-B alterou `export_campaign` depois da campanha. A versão congelada (SHA-256 `4336f1e9f57c…`) não foi preservada em commit nem no ZIP de evidências do 02-B, que já trazem a versão posterior; por isso a afirmação da D44 de que só a exportação mudou é declarada, mas **não é verificável byte a byte**. Os demais arquivos de geração e de avaliação (`engine.py`, `evaluators.py`, `oracle_02b.py`…) são iguais ao congelado. Para o 02-C, o congelamento deve guardar uma cópia dos arquivos congelados, não só os hashes. O manifesto histórico da exportação (`EXPORT_MANIFEST.json` da campanha) fica como está; o manifesto deste adendo é `EXPORT_MANIFEST_ADENDO_02B.json`.

| grupo | arquivo | igual_ao_congelado | igual_ao_commit_02B |
| --- | --- | --- | --- |
| geração | engine.py | True | True |
| geração | run.py | False | True |
| geração | local_setup.py | True | True |
| geração | fake_backend.py | True | True |
| avaliação | evaluators.py | True | True |
| avaliação | oracle_02b.py | True | True |
| análise | step02b.py | False | True |
| análise | step02b_report.py | False | True |
| análise | stats_addendum_02b.py | True | True |
| análise | step02.py | True | True |
| análise | step01.py | True | True |
| análise | analysis_core.py | False | False |
| análise | historical.py | True | True |

**Requisito para o 02-C.** O gate de integridade do 02-C deve usar `analysis_core.truncation_expected`; `step02b.py` mantém o rótulo antigo (código congelado do 02-B, não alterado), corrigido só por esta errata.

**Pendências anteriores documentadas (não declaradas cumpridas).** Do relatório do 02-B (§14): revisão adversarial `reviewer2` não executada no 02-B; revisão humana de contratos, oráculos e ND (item 3 acima); pendências herdadas de `decisions/01.md`, `decisions/01B.md` e `decisions/02.md`; top-k como fator candidato, não testado. A revisão adversarial do pacote de encerramento consta do relatório consolidado; ela não substitui retroativamente uma revisão do 02-B.

## 6. Estado dos itens do parecer §3

| item | estado | evidência |
| --- | --- | --- |
| 1 G10, predições individuais, consistência, AUC por família, truncamento | CUMPRIDO | §1; analysis/pred_individual.csv, pred_consistency.csv, auc_by_family*.csv, truncation_brier_limit.csv; Figura A1 |
| 2 replicação dos 17, cinco contrastes, métodos de intervalo, multiplicidade | CUMPRIDO | §2; analysis/replication_17.csv, interval_methods.csv |
| 3 auditoria humana cega F08/F01C/F10 e ND | PENDENTE (exige pessoa independente) | §3; pacote em revisao_humana/, chave em chave_revisao_humana/; equivalência dos contratos explicitada; errata estilo × contrato registrada |
| 4 variância em três níveis, Pareto externo, sem F08, custo por família | CUMPRIDO | §4; analysis/variance_three_levels.csv, pareto_test*.csv, pareto_dev_sem_F08.csv, family_treatment.csv; Figura A2 |
| 5 gate de EOS, teste unitário, versões de código, manifestos | CUMPRIDO | §5; analysis_core.truncation_expected, tests/test_closing.py, analysis/code_versions.csv |
| 5 revisão adversarial reviewer2 do 02-B | PENDENTE no 02-B; tratada no encerramento consolidado | §5 |

## 7. Integridade e limitações

| verificação | ok | detalhe |
| --- | --- | --- |
| parecer do 02-B com o hash citado | True | b8589a714131 |
| relatório do 02-B com o hash citado | True | 9d6a8eda947a |
| registros carregados = plano (4620) | True | 4620/4620 |
| pred_folds e pred_summary reproduzidos (≤ 1e−9) | True | 162/162 |
| predições iguais às do 02-B.M (≤ 1e−9) | True | máx \|Δp\| 6.2e-13 |
| tabela de calibração recalculada = salva | True | 1.1e-16 |
| Pareto de desenvolvimento reproduzido | True |  |
| identidade W + B_I + B_F = Var_total (≤ 1e−9 relativo) | True | 5.7e-13 |
| regra de EOS corrigida sem divergência nos 4620 | True | {"registros": 4620, "truncados": 160, "EOS_no_teto": 0, "divergencias": 0} |
| figuras: marcas desenhadas = esperadas e > 0 em cada painel | True | 4 painéis |
| manifesto da campanha 02-B idêntico antes/depois | True | 9426 arquivos |
| torch/transformers não importados | True |  |

- Tudo aqui é recomputação determinística do que já existia; nenhum critério, rótulo, corpus, divisão ou modelo foi alterado. As tabelas novas são descritivas; nenhuma comparação inferencial nova é usada para decidir, e por isso o analisador estatístico não se aplica a elas.
- A revisão humana cega é condição de entrada do 02-C e continua pendente.
- Os intervalos permanecem condicionados às famílias observadas; nada aqui é confirmação externa independente.
