# REPORT_FOR_REVIEW — MORSM-AI Passo 02-B (execução local)

**Estado computacional:** COMPUTACIONAL_COMPLETO · **Adequação estatística:** ver adendo · **Recomendação proposta:** PASS COM RESSALVAS · **Revisão científica:** PENDENTE

Relatório completo: `MORSM_AI_PASSO_02B_RELATORIO_FINAL.md` (SHA-256 `af20717c0c8263314e2b22fdcbea38f8f6433019d8ed1c58733756f5b420d3ef`). Contabilidade: N_plan = 4620, N_valid = 4620, N_failed = 0, N_pending = 0, N_invalid = 0.

## O que foi feito
Bloco preservado do plano 02-B (720 principais + 60 de código), 36 instâncias novas das 6 famílias de desenvolvimento (1440), 4 famílias externas × 6 instâncias (960) e o bloco de teto 48/192 pareado por semente com as execuções de teto 96 (1440), no Qwen2.5-Coder-1.5B-Instruct local (GPU). Auditoria de contratos e oráculos independentes antes da geração; reavaliação retrospectiva (sem inferência) das 480 gerações do Passo 02.

## Verificações
| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| Revisão do modelo congelada | OK | 2e1fd397ee46e1388853d2af2c993145b0f1098a |
| Plano, corpus e testes funcionais PRESERVADOS do 02-B idênticos aos hashes congelados no Passo 02 | OK | {"data/plan_02B.json": "ca20ecc6387c", "data/corpus_02B.json": "e89772032a74", "data/code_tests_02B.json": "868a41e5749d"} |
| Gerações válidas 4620/4620 | OK |  |
| run_id únicos e pertencentes ao plano | OK |  |
| Metadados (semente, cap, T, fase, bloco, instância) iguais ao plano congelado | OK |  |
| Contabilidade: T_tot = T_in + T_out; T_out = \|output_ids\| (EOS incluído); conteúdo = T_out − EOS | OK |  |
| EOS somente no último token e eos coerente | OK |  |
| T_out ≤ cap; truncado ⇔ sem EOS ⇔ T_out = cap; stop_reason coerente | OK | 160 truncadas; 0 com EOS exatamente no limite |
| Sem IDs não mapeados na saída | OK |  |
| Truncamento nunca é sucesso | OK |  |
| Auditoria da política (HF scores × política independente) ≤ 2e−4, ou núcleo equivalente por empate | OK | máx. filter_delta 1.27e-06; variantes de empate (posições) 0; execuções com empate 0 |
| Sem defaults ocultos: repetition_penalty = 1,0; num_beams = 1; use_model_defaults = False; T, p, k, semente = plano | OK |  |
| H_raw_first invariante ao sorteio, ao teto e à semente para prefixo fixo (dispersão ≤ 1e-05) | OK | dispersão máx. 0 bits |
| Prefixo (input_ids) idêntico entre sementes e tetos da mesma tarefa | OK |  |
| Nenhum gabarito no prompt: prompt = texto do corpus renderizado (alvo só no avaliador e no oráculo) | OK | por construção |
| Bloco de teto: mesma semente e mesmo prefixo que a execução principal pareada | OK | 2160 linhas |
| Bloco de teto: saída curta é prefixo da longa (ou igual, se terminou com EOS) | OK | 0 inconsistentes de 2160; reprodutibilidade só no perfil/versões deste perfil |
| Pré-teste de reprodutibilidade por semente (mesma semente, mesmo perfil): ids de saída idênticos | OK | 5/5; NÃO é promessa de reprodutibilidade bit a bit entre versões/hardware |
| Auditoria de contratos: alvo = oráculo recalculado do texto; pares de estilo e de contrato equivalentes; cauda do contrato correta | OK | 324/324 tarefas |
| Fixtures positivos/negativos do oráculo independente × avaliador primário | OK | 55/55 casos; divergências declaradas 1 |
| MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid | OK | {"N_plan": 4620, "N_valid": 4620, "N_failed": 0, "N_pending": 0, "N_invalid": 0} |
| Sem intent órfão | OK |  |
| Figuras PNG+SVG com contagem de marcas verificada | OK | 13/13 |
| Identidade de variância total (ddof = 0): V_intra + V_entre = variância agrupada | OK | erro máx. 1.14e-13 |
| Efeito em T_tot = efeito em T_in + efeito em T_out (7 termos) | OK | erro máx. 1.33e-15 |
| Contrastes: implementação do 02-B = analysis_core.factorial (efeito = 2·média Ȳ_c s_c) | OK | erro máx. 7.11e-15 |
| Composição da campanha: 720 principais preservadas + 60 código + 1440 dev novas + 960 externas + 1440 teto | OK | {"cap": 1440, "dev_new": 1440, "ext_test": 960, "pres": 720, "code": 60} |

## Contrastes (média entre 6 famílias de desenvolvimento; bootstrap por instância)
| term | metric | mean_effect | boot_lo | boot_hi | n_fam_pos | n_fam_neg | pred_lo | pred_hi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S | normalized_success_pp | -4.62963 | -10.9282 | 2.03935 | 1 | 5 | -30.13 | 18.7449 |
| C | normalized_success_pp | -1.2963 | -4.25926 | 1.85185 | 2 | 4 | -11.5749 | 11.5102 |
| T | normalized_success_pp | -7.22222 | -12.2222 | -2.40741 | 1 | 5 | -20.5322 | 9.99336 |
| SC | normalized_success_pp | 2.77778 | -0.277778 | 5.55556 | 4 | 2 | -8.00923 | 12.5838 |
| ST | normalized_success_pp | -0.555556 | -3.7963 | 2.77778 | 2 | 4 | -10.1268 | 6.84747 |
| CT | normalized_success_pp | 2.77778 | 0.185185 | 5.37037 | 4 | 2 | -5.94606 | 10.692 |
| SCT | normalized_success_pp | 2.40741 | -0.555556 | 5.55556 | 5 | 1 | -0.685124 | 2.24304 |
| S | output_tokens | 0.3 | -0.689329 | 1.27227 | 3 | 3 | -0.595324 | 0.310724 |
| C | output_tokens | 7.92222 | 7.14708 | 8.77975 | 6 | 0 | -3.08612 | 13.8524 |
| T | output_tokens | 1.67963 | 0.841574 | 2.50838 | 6 | 0 | -1.29775 | 3.20514 |
| SC | output_tokens | 0.761111 | -0.227917 | 1.71296 | 3 | 3 | -0.1055 | 0.0465216 |
| ST | output_tokens | -0.155556 | -0.889838 | 0.722245 | 2 | 4 | -0.960377 | 0.637619 |
| CT | output_tokens | 1.4963 | 0.819421 | 2.22319 | 6 | 0 | -1.15566 | 2.93901 |
| SCT | output_tokens | 0.394444 | -0.440833 | 1.27701 | 2 | 4 | -0.105674 | 0.0465014 |
| S | total_tokens | 10.6333 | 9.5703 | 11.7231 | 6 | 0 | -1.86817 | 23.483 |
| C | total_tokens | 12.9222 | 12.1507 | 13.7973 | 6 | 0 | 1.91388 | 18.8524 |
| T | total_tokens | 1.67963 | 0.813866 | 2.59537 | 6 | 0 | -1.29775 | 3.20514 |
| SC | total_tokens | 0.761111 | -0.263079 | 1.74639 | 3 | 3 | -0.1055 | 0.0465216 |
| ST | total_tokens | -0.155556 | -0.908333 | 0.706667 | 2 | 4 | -0.960377 | 0.637619 |
| CT | total_tokens | 1.4963 | 0.841551 | 2.19074 | 6 | 0 | -1.15566 | 2.93901 |
| SCT | total_tokens | 0.394444 | -0.401875 | 1.34363 | 2 | 4 | -0.105674 | 0.0465014 |
| S | truncated_pp | 0.833333 | -0.462963 | 2.12963 | 4 | 0 | -1.96324e-06 | 1.96325e-06 |
| C | truncated_pp | 8.7963 | 7.68519 | 10.0926 | 4 | 0 | -4.57894e-05 | 4.57912e-05 |
| T | truncated_pp | 1.57407 | 0.555556 | 2.77778 | 4 | 0 | -7.51863e-06 | 7.51867e-06 |
| SC | truncated_pp | 1.01852 | -0.37037 | 2.5 | 4 | 0 | -1.96324e-06 | 1.96325e-06 |
| ST | truncated_pp | 0.0925926 | -1.01852 | 1.2963 | 3 | 1 | -1.96324e-06 | 1.96325e-06 |
| CT | truncated_pp | 1.38889 | 0.37037 | 2.59259 | 4 | 0 | -6.83142e-06 | 6.83145e-06 |
| SCT | truncated_pp | 0.277778 | -0.925926 | 1.48148 | 3 | 0 | -1.96324e-06 | 1.96325e-06 |

## Famílias externas × desenvolvimento
| term | metric | dev_effect | test_effect | same_sign | test_inside_dev_prediction |
| --- | --- | --- | --- | --- | --- |
| S | normalized_success_pp | -4.62963 | 3.75 | False | True |
| C | normalized_success_pp | -1.2963 | -0.416667 | True | True |
| T | normalized_success_pp | -7.22222 | -10.8333 | True | True |
| SC | normalized_success_pp | 2.77778 | 3.75 | True | True |
| ST | normalized_success_pp | -0.555556 | 3.33333 | False | True |
| CT | normalized_success_pp | 2.77778 | 2.5 | True | True |
| SCT | normalized_success_pp | 2.40741 | 3.33333 | True | False |
| S | output_tokens | 0.3 | -0.266667 | False | True |
| C | output_tokens | 7.92222 | 1.025 | True | True |
| T | output_tokens | 1.67963 | 0.720833 | True | True |
| SC | output_tokens | 0.761111 | -0.1875 | False | False |
| ST | output_tokens | -0.155556 | 0.075 | False | True |
| CT | output_tokens | 1.4963 | 0.766667 | True | True |
| SCT | output_tokens | 0.394444 | 0.0375 | True | True |
| S | total_tokens | 10.6333 | 11.7333 | True | True |
| C | total_tokens | 12.9222 | 6.025 | True | True |
| T | total_tokens | 1.67963 | 0.720833 | True | True |
| SC | total_tokens | 0.761111 | -0.1875 | False | False |
| ST | total_tokens | -0.155556 | 0.075 | False | True |
| CT | total_tokens | 1.4963 | 0.766667 | True | True |
| SCT | total_tokens | 0.394444 | 0.0375 | True | True |

## Pareto (variantes em que o tratamento é não dominado)
| success | treatment | variants_nondominated | variants_total |
| --- | --- | --- | --- |
| estrito | c\|pla\|T0.3 | 10 | 10 |
| estrito | c\|pla\|T0.9 | 0 | 10 |
| estrito | c\|str\|T0.3 | 0 | 10 |
| estrito | c\|str\|T0.9 | 0 | 10 |
| estrito | d\|pla\|T0.3 | 2 | 10 |
| estrito | d\|pla\|T0.9 | 0 | 10 |
| estrito | d\|str\|T0.3 | 0 | 10 |
| estrito | d\|str\|T0.9 | 0 | 10 |
| normalizado | c\|pla\|T0.3 | 10 | 10 |
| normalizado | c\|pla\|T0.9 | 0 | 10 |
| normalizado | c\|str\|T0.3 | 0 | 10 |
| normalizado | c\|str\|T0.9 | 0 | 10 |
| normalizado | d\|pla\|T0.3 | 2 | 10 |
| normalizado | d\|pla\|T0.9 | 0 | 10 |
| normalizado | d\|str\|T0.3 | 0 | 10 |
| normalizado | d\|str\|T0.9 | 0 | 10 |

## Modelos preditivos (critério pré-registrado)
| scheme | response | Brier_A | Brier_B | Brier_C | AUC_B | AUC_C | criterio_Brier | criterio_AUC | pre_geracao_util |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CV agrupada por instância (5) | normalized_success | 0.250819 | 0.248311 | 0.194217 | 0.567662 | 0.771912 | True | True | True |
| CV agrupada por instância (5) | success | 0.233586 | 0.235903 | 0.218453 | 0.477049 | 0.649129 | True | True | True |
| CV agrupada por instância (5) | truncated | 0.0429674 | 0.0411925 | 0.0292748 | 0.792675 | 0.956209 | True | True | True |
| LOFO (família retida) | normalized_success | 0.282565 | 0.296691 | 0.230678 | 0.364618 | 0.695819 | True | True | True |
| LOFO (família retida) | success | 0.269695 | 0.280956 | 0.373264 | 0.23549 | 0.306634 | False | True | False |
| LOFO (família retida) | truncated | 0.0467989 | 0.139914 | 0.092485 | 0.336341 | 0.752697 | False | True | False |
| TESTE externo (famílias novas) | normalized_success | 0.250177 | 0.267986 | 0.299968 | 0.362484 | 0.507924 | False | True | False |
| TESTE externo (famílias novas) | success | 0.241206 | 0.241914 | 0.245166 | 0.507465 | 0.542835 | False | True | False |
| TESTE externo (famílias novas) | truncated | 0.004861 | 0.00646182 | 0.003172 | 0.819575 | 0.0933473 | False | False | False |

## Teto
| cap | style | n | truncated | p_truncated | strict | normalized | T_out_mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 48 | concise | 360 | 10 | 0.0277778 | 0.411111 | 0.583333 | 8.85 |
| 48 | detailed | 360 | 22 | 0.0611111 | 0.363889 | 0.508333 | 9.58056 |
| 96 | concise | 360 | 10 | 0.0277778 | 0.411111 | 0.583333 | 10.1833 |
| 96 | detailed | 360 | 19 | 0.0527778 | 0.363889 | 0.508333 | 12.1833 |
| 192 | concise | 360 | 10 | 0.0277778 | 0.411111 | 0.583333 | 12.85 |
| 192 | detailed | 360 | 18 | 0.05 | 0.363889 | 0.508333 | 17.0306 |

## Oráculo independente
4214/4560 execuções com a mesma classe do avaliador primário; divergências por família/classe:
| family | primary | oracle | n |
| --- | --- | --- | --- |
| F08 | ND_formato_nao_conforme | semantica_correta_sem_sucesso | 27 |
| F08 | ND_formato_nao_conforme | semantica_incorreta | 319 |

## Bloqueio
```text
Nenhum
```

## Limitações principais
- 6 famílias de desenvolvimento e 4 externas: poucos graus de liberdade entre famílias; intervalos de predição amplos.
- Famílias externas reutilizam tipos de saída e avaliador; conteúdo novo, formato não.
- Estilo mistura redação, comprimento e contrato.
- Oráculos e instâncias novas têm o mesmo autor do avaliador; revisão humana pendente.
- Um modelo, um perfil de hardware; reprodutibilidade só neste perfil.
- Top-k não testado.

## Perguntas ao avaliador
1. O escopo das famílias externas é suficiente?
2. O critério de utilidade preditiva é adequado?
3. Decompor o estilo no 02-C?
4. Autorizar o 02-C (`decisions/02B.md` com o hash do relatório)?
