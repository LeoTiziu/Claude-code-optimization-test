# REPORT_FOR_REVIEW — MORSM-AI Passo 02 (execução local)

**Estado computacional:** COMPUTACIONAL_COMPLETO · **Recomendação proposta:** PASS COM RESSALVAS · **Revisão científica:** PENDENTE

Relatório completo: `MORSM_AI_PASSO_02_RELATORIO_FINAL.md` (SHA-256 `9d35bc0ffbf36aa9596487c2b8946f4914beeb7b1cbac811cc23f2b5ea29a9dd`). Contabilidade: N_plan = 504, N_valid = 504, N_failed = 0, N_pending = 0, N_invalid = 0.

## O que foi feito
480 gerações estocásticas (6 famílias × 2 estilos × T ∈ {0,3; 0,9} × p ∈ {0,8; 1} × 10 sementes, k = 0, cap 48) + 12 greedy cap 48 + 12 greedy cap 96 no Qwen2.5-Coder-1.5B-Instruct local; 432 transformações estáticas de 12 vetores de logits; auditoria da política contra os warpers reais do transformers; derivada dH/dT; contrastes S/T/P por família; variância intra/entre; Pareto discreto; entropia × qualidade exploratória.

## Verificações
| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| Revisão do modelo congelada | OK | 2e1fd397ee46e1388853d2af2c993145b0f1098a |
| Gerações válidas 504/504 | OK |  |
| run_id únicos e pertencentes ao plano | OK |  |
| Metadados (semente, cap, T, p, k, fase) iguais ao plano congelado | OK |  |
| Contabilidade: T_tot = T_in + T_out; T_out = \|output_ids\| (EOS incluído, sem padding); conteúdo = T_out − EOS | OK |  |
| EOS somente no último token e eos coerente | OK |  |
| T_out ≤ cap; truncado ⇔ sem EOS ⇔ T_out = cap sem EOS; stop_reason coerente | OK | 160 truncadas; 1 com EOS exatamente no limite |
| Sem IDs não mapeados na saída | OK |  |
| Truncamento nunca é sucesso | OK |  |
| Auditoria da política (HF scores × política independente) ≤ 2e−4, ou núcleo equivalente por empate/arredondamento | OK | máx. filter_delta 0.214; variantes de empate (posições) 4 |
| Greedy: scores = logits crus nos IDs mapeados; não mapeados −∞; token = argmax | OK | máx. 0.0 |
| Sem defaults ocultos: repetition_penalty = 1,0; num_beams = 1; use_model_defaults = False; T, p, k e semente = plano | OK |  |
| H_raw_first invariante ao sorteio para prefixo fixo (dispersão ≤ 1e-05) | OK | dispersão máx. 0 bits |
| Prefixo (input_ids) idêntico entre sementes da mesma tarefa | OK |  |
| Nenhum texto de referência/gabarito no prompt (prompt = texto do corpus renderizado) | OK | por construção: o prompt é task.text; target só é usado no avaliador e no diagnóstico estático |
| 432 transformações estáticas, combinações únicas | OK | 432 |
| Política independente × warpers reais do transformers (432): \|Δq\| ≤ 2e−4 ou núcleo equivalente por empate | OK | máx. \|Δq\| 0.0307; suportes diferentes 1; variantes de empate 1 |
| Massa não mapeada na cabeça crua registrada (0 ≤ m < 1) | OK | máx. 8.68e-07 |
| dH/dT analítica = diferença central (\|Δ\| ≤ 1e-09 + 1e-06·\|analítica\|) em 12 prompts × 6 T | OK | máx. erro relativo 5.86e-07 |
| H(T) não decrescente no suporte mapeado fixo (grade de 400 T em [0,05; 2]) | OK |  |
| H_raw estático (sem cache) = H_raw_first da geração (prefill), ≤ 0.01 bits | OK | máx. 0.00118 bits |
| Pré-teste de reprodutibilidade por semente (mesma semente, mesmo perfil): ids de saída idênticos | OK | 4/4; NÃO é promessa de reprodutibilidade bit a bit entre versões/hardware |
| MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid | OK | {"N_plan": 504, "N_valid": 504, "N_failed": 0, "N_pending": 0, "N_invalid": 0} |
| Sem intent órfão | OK |  |
| Identidade de variância total (ddof = 0): V_intra + V_entre = variância agrupada | OK | erro máx. 1.14e-13 |
| Efeito em T_tot = efeito em T_in + efeito em T_out (7 termos) | OK | erro máx. 3.55e-15 |
| Contrastes: implementação do Passo 02 = analysis_core.factorial (efeito = 2·média Ȳ_c s_c) | OK | 42 termos; erro máx. 0 |
| Matriz 8 tratamentos × 6 famílias × 10 sementes (480) e 12 + 12 diagnósticos | OK | {"main": 480, "baseline": 12, "cap_diagnostic": 12} |
| Figuras PNG+SVG com contagem de marcas verificada | OK | 13/13 |

## Estático (média dos 12 prefixos)
| temperature | top_k | top_p | H_T | H_filtered | support_eff32 | mass_removed_total |
| --- | --- | --- | --- | --- | --- | --- |
| 0.1 | 0 | 0.8 | 0.25305 | 0.143875 | 1.16667 | 0.0251224 |
| 0.1 | 0 | 1 | 0.25305 | 0.25305 | 363.583 | 9.25186e-18 |
| 0.3 | 0 | 0.8 | 0.588104 | 0.319356 | 1.33333 | 0.0522576 |
| 0.3 | 0 | 1 | 0.588104 | 0.588104 | 151648 | 7.40149e-17 |
| 0.3 | 10 | 0.8 | 0.588104 | 0.319356 | 1.33333 | 0.0522576 |
| 0.3 | 10 | 1 | 0.588104 | 0.587251 | 10.0833 | 5.72211e-05 |
| 0.3 | 40 | 0.8 | 0.588104 | 0.319356 | 1.33333 | 0.0522576 |
| 0.3 | 40 | 1 | 0.588104 | 0.588103 | 40.1667 | 2.89892e-08 |
| 0.6 | 0 | 0.8 | 1.22586 | 0.66664 | 2 | 0.0988192 |
| 0.6 | 0 | 1 | 1.22586 | 1.22586 | 151665 | 1.11022e-16 |
| 0.9 | 0 | 0.8 | 2.08583 | 1.17216 | 3.33333 | 0.133013 |
| 0.9 | 0 | 1 | 2.08583 | 2.08583 | 151665 | 7.40149e-17 |
| 0.9 | 10 | 0.8 | 2.08583 | 1.07816 | 2.83333 | 0.15501 |
| 0.9 | 10 | 1 | 2.08583 | 1.65693 | 10.0833 | 0.0500165 |
| 0.9 | 40 | 0.8 | 2.08583 | 1.16075 | 3.25 | 0.135341 |
| 0.9 | 40 | 1 | 2.08583 | 1.92747 | 40.1667 | 0.0119497 |
| 1 | 0 | 0.8 | 2.51852 | 1.4192 | 4.83333 | 0.142374 |
| 1 | 0 | 1 | 2.51852 | 2.51852 | 151665 | 6.4763e-17 |
| 1.3 | 0 | 0.8 | 4.98746 | 2.83169 | 273.333 | 0.187345 |
| 1.3 | 0 | 1 | 4.98746 | 4.98746 | 151665 | 8.32667e-17 |

## Tratamentos (8)
| style | temperature | top_p | mean_tokens | strict_k | strict_macro | norm_k | norm_macro | CPS_strict | CPS_norm | p_truncated | V_intra_ddof0 | V_between |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| concise | 0.3 | 0.8 | 72.6667 | 10 | 0.166667 | 20 | 0.333333 | 436 | 218 | 0.416667 | 14.2633 | 269.359 |
| concise | 0.3 | 1 | 71.75 | 11 | 0.183333 | 21 | 0.35 | 391.364 | 205 | 0.416667 | 81.9217 | 271.699 |
| concise | 0.9 | 0.8 | 69.6 | 15 | 0.25 | 23 | 0.383333 | 278.4 | 181.565 | 0.366667 | 136.567 | 153.507 |
| concise | 0.9 | 1 | 70.5333 | 14 | 0.233333 | 22 | 0.366667 | 302.286 | 192.364 | 0.4 | 179.363 | 156.652 |
| detailed | 0.3 | 0.8 | 74.65 | 21 | 0.35 | 31 | 0.516667 | 213.286 | 144.484 | 0.233333 | 64.115 | 307.312 |
| detailed | 0.3 | 1 | 74.8667 | 22 | 0.366667 | 33 | 0.55 | 204.182 | 136.121 | 0.25 | 105.583 | 293.132 |
| detailed | 0.9 | 0.8 | 73.75 | 22 | 0.366667 | 35 | 0.583333 | 201.136 | 126.429 | 0.2 | 128.205 | 228.616 |
| detailed | 0.9 | 1 | 78.2833 | 21 | 0.35 | 31 | 0.516667 | 223.667 | 151.516 | 0.3 | 146.655 | 271.548 |

## Contrastes (efeito médio entre 6 famílias; +1 = detailed, T 0,9, p 1,0)
| term | metric | mean_effect | sd_family | n_pos | n_neg | boot_lo | boot_hi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S | normalized_success_pp | 18.3333 | 68.4592 | 4 | 2 | 14.5833 | 22.0833 |
| T | normalized_success_pp | 2.5 | 8.80341 | 4 | 2 | -1.25 | 6.25 |
| P | normalized_success_pp | -0.833333 | 3.02765 | 2 | 3 | -4.59375 | 2.91667 |
| ST | normalized_success_pp | -0.833333 | 8.01041 | 3 | 3 | -4.58333 | 2.91667 |
| SP | normalized_success_pp | -0.833333 | 3.02765 | 2 | 3 | -4.58333 | 2.91667 |
| TP | normalized_success_pp | -3.33333 | 4.65475 | 1 | 4 | -7.08333 | 0.416667 |
| STP | normalized_success_pp | -1.66667 | 3.41565 | 1 | 3 | -5.41667 | 2.08333 |
| S | output_tokens | -7.25 | 30.091 | 2 | 4 | -9.20021 | -5.41594 |
| T | output_tokens | -0.441667 | 5.21272 | 3 | 3 | -2.27917 | 1.37969 |
| P | output_tokens | 1.19167 | 5.06591 | 3 | 3 | -0.65875 | 3.06677 |
| ST | output_tokens | 1.7 | 4.7421 | 4 | 2 | -0.104271 | 3.45844 |
| SP | output_tokens | 1.18333 | 3.2564 | 2 | 4 | -0.716771 | 3.04594 |
| TP | output_tokens | 1.54167 | 2.28 | 4 | 2 | -0.275625 | 3.40031 |
| STP | output_tokens | 0.616667 | 2.81641 | 3 | 3 | -1.20854 | 2.5251 |
| S | total_tokens | 4.25 | 27.4284 | 3 | 3 | 2.35417 | 6.0626 |
| T | total_tokens | -0.441667 | 5.21272 | 3 | 3 | -2.2376 | 1.37948 |
| P | total_tokens | 1.19167 | 5.06591 | 3 | 3 | -0.650104 | 3.02958 |
| ST | total_tokens | 1.7 | 4.7421 | 4 | 2 | -0.19625 | 3.48771 |
| SP | total_tokens | 1.18333 | 3.2564 | 2 | 4 | -0.696146 | 2.99187 |
| TP | total_tokens | 1.54167 | 2.28 | 4 | 2 | -0.208646 | 3.39177 |
| STP | total_tokens | 0.616667 | 2.81641 | 3 | 3 | -1.23781 | 2.4625 |
| S | truncated_pp | -15.4167 | 67.313 | 2 | 3 | -20.4167 | -10.8333 |
| T | truncated_pp | -1.25 | 13.3931 | 3 | 2 | -6.25 | 3.75 |
| P | truncated_pp | 3.75 | 12.8209 | 2 | 2 | -1.25 | 8.75 |
| ST | truncated_pp | 2.08333 | 13.2681 | 3 | 2 | -2.91667 | 7.08333 |
| SP | truncated_pp | 2.08333 | 7.4861 | 2 | 2 | -2.91667 | 6.66667 |
| TP | truncated_pp | 2.91667 | 5.1031 | 2 | 0 | -2.08333 | 7.91667 |
| STP | truncated_pp | 1.25 | 5.86302 | 1 | 1 | -3.75 | 5.83333 |

## Pareto discreto (variantes em que o tratamento é não dominado, de 9)
| success | treatment | variants_nondominated | variants_total |
| --- | --- | --- | --- |
| estrito | concise\|T0.3\|p0.8 | 8 | 9 |
| estrito | concise\|T0.3\|p1.0 | 7 | 9 |
| estrito | concise\|T0.9\|p0.8 | 7 | 9 |
| estrito | concise\|T0.9\|p1.0 | 1 | 9 |
| estrito | detailed\|T0.3\|p0.8 | 6 | 9 |
| estrito | detailed\|T0.3\|p1.0 | 5 | 9 |
| estrito | detailed\|T0.9\|p0.8 | 7 | 9 |
| estrito | detailed\|T0.9\|p1.0 | 0 | 9 |
| normalizado | concise\|T0.3\|p0.8 | 8 | 9 |
| normalizado | concise\|T0.3\|p1.0 | 7 | 9 |
| normalizado | concise\|T0.9\|p0.8 | 7 | 9 |
| normalizado | concise\|T0.9\|p1.0 | 1 | 9 |
| normalizado | detailed\|T0.3\|p0.8 | 6 | 9 |
| normalizado | detailed\|T0.3\|p1.0 | 6 | 9 |
| normalizado | detailed\|T0.9\|p0.8 | 9 | 9 |
| normalizado | detailed\|T0.9\|p1.0 | 0 | 9 |

## Composição (família × estilo)
| family | style | n | sucesso_estrito | sucesso_apenas_normalizado | semantica_correta_sem_sucesso | semantica_incorreta | ND_truncamento | ND_formato_nao_conforme |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01C | concise | 40 | 4 | 0 | 0 | 2 | 32 | 2 |
| F01C | detailed | 40 | 40 | 0 | 0 | 0 | 0 | 0 |
| F04 | concise | 40 | 3 | 36 | 0 | 0 | 0 | 1 |
| F04 | detailed | 40 | 1 | 39 | 0 | 0 | 0 | 0 |
| F07 | concise | 40 | 36 | 0 | 0 | 4 | 0 | 0 |
| F07 | detailed | 40 | 1 | 0 | 0 | 4 | 32 | 3 |
| F08 | concise | 40 | 6 | 0 | 1 | 7 | 6 | 20 |
| F08 | detailed | 40 | 4 | 0 | 0 | 9 | 22 | 5 |
| F10 | concise | 40 | 1 | 0 | 0 | 0 | 18 | 21 |
| F10 | detailed | 40 | 40 | 0 | 0 | 0 | 0 | 0 |
| F12 | concise | 40 | 0 | 0 | 0 | 0 | 40 | 0 |
| F12 | detailed | 40 | 0 | 5 | 0 | 27 | 5 | 3 |

## Cap 48 × 96
3/12 truncados com 48; 1 completam com 96; 2 seguem truncados; prefixo consistente em 12/12.

## AUC pré-geração (descritiva, 12 prefixos)
| response | feature | AUC |
| --- | --- | --- |
| success | H_raw_first | 0.285397 |
| success | pmax | 0.874487 |
| success | margin | 0.878762 |
| success | H_policy_first | 0.282832 |
| success | prompt_tokens | 0.580369 |
| normalized_success | H_raw_first | 0.117705 |
| normalized_success | pmax | 0.913861 |
| normalized_success | margin | 0.917368 |
| normalized_success | H_policy_first | 0.20679 |
| normalized_success | prompt_tokens | 0.563131 |

## Bloqueio
```text
Nenhum
```

## Limitações principais
- 6 famílias, 12 prefixos e 10 sementes por célula: variabilidade condicional de geração, sem inferência para novas tarefas.
- Efeito de estilo inclui redação; F10 concise é condicional sem premissa.
- Estático = 12 vetores transformados 36 vezes; não são 432 observações.
- ND (truncamento, formato não conforme) não é erro; sucesso demonstrado conta ND como não sucesso.
- Greedy repetido não mede erro estocástico; o teto de 48 censura T_out.
- Reprodutibilidade por semente só no mesmo perfil; sem promessa bit a bit.

## Perguntas ao avaliador
1. Contrato F10/F01C e oráculos estão aceitáveis para o 02-B?
2. A regra de empates e o critério de núcleo equivalente são aceitáveis?
3. Avançar ao 02-B, complementar ou corrigir?
