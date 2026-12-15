# REPORT_FOR_REVIEW — MORSM-AI Passo 01-B (execução local)

**Estado computacional:** COMPUTACIONAL_COMPLETO · **Recomendação proposta:** PASS COM RESSALVAS · **Revisão científica:** PENDENTE

Relatório completo: `MORSM_AI_PASSO_01B_RELATORIO_FINAL.md` (SHA-256 `a9d4a70f5b924d5e4a80da5b50ed38d84b1b5c8dd06b6eaad038db735ebeb616`).

## O que foi feito
Parte A (sintética): 6000 sequências, 54 000 estimativas de H0/Hcond/MI por plug-in, Miller–Madow e Dirichlet ½; 48 × 1000 permutações. Parte B (real): 84 gerações gulosas e 84 pontuações de referência no Qwen2.5-Coder-1.5B-Instruct local; fatorial 2³ em 4 famílias.

## Verificações
| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| 6000 sequências sintéticas | OK | 6000 |
| 54000 estimativas (3 métricas × 3 métodos) | OK | 54000 |
| Identidade MSE = viés² + Var_pop | OK | máx. desvio 3.55e-15 |
| Verdade Markov H(B\|A) = −0,7 log2 0,7 − 0,3 log2(0,3/(K−1)) | OK | {"2": 0.881291, "4": 1.35678, "8": 1.723497, "32": 2.36755} |
| Estimativas não truncadas; plug-in nunca negativo além da tolerância | OK | 0 casos; tolerância 1e-10 |
| Permutações: 48 textos × 1000 | OK | 48 |
| 84 textos tokenizados; roundtrip exato | OK | 84; 84 |
| Gerações válidas 84/84 | OK |  |
| Contabilidade: total = entrada + saída; conteúdo = saída − EOS | OK |  |
| Truncamento (sem EOS) nunca é sucesso | OK | 24 truncadas |
| F01 ambígua sem semântica atribuída; F01 e F11 fora do denominador | OK |  |
| Política gulosa: scores = logits crus nos IDs mapeados; não mapeados −∞; token = argmax | OK | máx. \|Δ\| 0 |
| 84 pontuações de referência; concatenação = tokenização conjunta | OK | 84/84 |
| Teacher forcing: log-softmax ≤ 1e−3 bits e causalidade ≤ 1e−2 | OK | 4.18e-06; 0.00351 |
| Prompt da geração = prompt da pontuação | OK |  |
| Sem intent órfão | OK |  |
| Reconciliação com o 01 local: 24 casos, mesmos tokens de prompt e alvo | OK | 24 casos; máx. \|ΔCE\| 0 |
| Auditoria do corpus: counts_48_4_32 | OK |  |
| Auditoria do corpus: factorial_families | OK |  |
| Auditoria do corpus: factorial_balanced_32_cells | OK |  |
| Auditoria do corpus: target_constant_within_family | OK |  |
| Auditoria do corpus: digits_words_equivalent_16_pairs | OK |  |
| MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid | OK | {"N_plan": 84, "N_valid": 84, "N_failed": 0, "N_pending": 0, "N_invalid": 0} |
| CE_rest = ND exatamente quando o alvo tem 1 token | OK | 24 ND |
| Decomposição S_seq = S_first + S_rest (multitoken) | OK |  |
| Sensibilidade sem F10 concise: 2 textos excluídos só na análise secundária | OK |  |
| Retomada do Passo 01: evidência preservada lida (24 probes, 48 textos) | OK | runs/local_v1/01_cuda |
| Figuras PNG+SVG com conteúdo verificado | OK | 7/7 |

## Parte A — menor RMSE por cenário (contagem descritiva)
| metric | dirichlet_half | miller_madow | plugin |
| --- | --- | --- | --- |
| H0 | 25 | 35 | 0 |
| Hcond | 12 | 46 | 2 |
| MI | 10 | 23 | 27 |

Permutações: p nominal ≤ 0,05 em 5/48; Bonferroni 0/48; Holm 0/48.

## Parte B — conjunto primário e sensibilidade
| conjunto | planned | eligible | EOS | truncated | semantic_correct | semantic_ND | sem_p_demonstrated | sem_p_upper | sem_p_cond | strict_success | normalized_success |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| primário (congelado) | 84 | 76 | 60 | 24 | 48 | 23 | 0.631579 | 0.934211 | 0.90566 | 40 | 48 |
| sensibilidade: sem F10 concise | 82 | 74 | 58 | 24 | 47 | 22 | 0.635135 | 0.932432 | 0.903846 | 39 | 47 |

## Primeira posição da referência
| conjunto | textos | share_first_of_total_surprisal | multitoken_targets | share_first_multitoken | CE_rest_ND | mean_S_first | mean_CE_rest_multitoken |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 84 referências | 84 | 0.9114 | 60 | 0.863498 | 24 | 4.84593 | 0.209773 |

## Contrastes pareados no corpus original (família = unidade)
| direction | metric | n | mean | median | n_neg | n_pos | sign_test_p_two_sided | R_ratio_of_totals |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PT − EN | CE | 12 | 0.0308314 | 0.166646 | 3 | 9 | 0.145996 | ND |
| PT − EN | S_first | 12 | 0.934586 | 0.504215 | 3 | 9 | 0.145996 | ND |
| PT − EN | success | 10 | 0.1 | 0 | 0 | 2 | 0.5 | ND |
| PT − EN | total_tokens | 12 | 5.79167 | 9 | 2 | 10 | 0.0385742 | -8.11916 |
| concise − detailed | CE | 12 | -0.035445 | -0.0829832 | 7 | 5 | 0.774414 | ND |
| concise − detailed | S_first | 12 | -0.509361 | -0.249262 | 7 | 5 | 0.774414 | ND |
| concise − detailed | success | 10 | 0.2 | 0 | 1 | 3 | 0.625 | ND |
| concise − detailed | total_tokens | 12 | -18.875 | -15 | 10 | 2 | 0.0385742 | 22.5598 |

## Parte B — por fonte, idioma e estilo
| source | language | style | planned | eligible | EOS | truncated | semantic_known | semantic_correct | semantic_ND | strict_success | normalized_success | mean_total | mean_CE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| corrected | EN | concise | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 98 | 1.25593 |
| corrected | EN | detailed | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 73 | 0.0963881 |
| corrected | PT | concise | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 106 | 7.30818 |
| corrected | PT | detailed | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 88 | 0.268652 |
| factorial | EN | concise | 8 | 8 | 8 | 0 | 7 | 7 | 1 | 7 | 7 | 55.25 | 0.47837 |
| factorial | EN | detailed | 8 | 8 | 5 | 3 | 5 | 4 | 3 | 4 | 4 | 83.5 | 1.35341 |
| factorial | PT | concise | 8 | 8 | 8 | 0 | 7 | 5 | 1 | 5 | 5 | 65.375 | 0.866579 |
| factorial | PT | detailed | 8 | 8 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 101.125 | 2.88982 |
| original | EN | concise | 12 | 10 | 9 | 3 | 7 | 7 | 3 | 5 | 7 | 63.4167 | 4.19874 |
| original | EN | detailed | 12 | 10 | 7 | 5 | 6 | 5 | 4 | 3 | 5 | 79.25 | 3.47683 |
| original | PT | concise | 12 | 10 | 9 | 3 | 8 | 8 | 2 | 6 | 8 | 66.1667 | 3.47222 |
| original | PT | detailed | 12 | 10 | 8 | 4 | 7 | 6 | 3 | 4 | 6 | 88.0833 | 4.26502 |

## Fatorial 2³ — efeitos médios entre 4 famílias
| metric | term | families | mean_effect | sd_between_families | min_effect | max_effect |
| --- | --- | --- | --- | --- | --- | --- |
| CE | language | 4 | 0.96231 | 1.1541 | 0.00703527 | 2.33412 |
| CE | language*representation | 4 | 0.114894 | 0.126338 | 0.000426983 | 0.250754 |
| CE | language*style | 4 | 0.574101 | 0.629168 | 0.00409355 | 1.34086 |
| CE | language*style*representation | 4 | 0.00487146 | 0.0848805 | -0.0992702 | 0.108384 |
| CE | representation | 4 | 0.313552 | 0.418927 | 0.0014388 | 0.931797 |
| CE | style | 4 | 1.44914 | 1.9391 | -0.0169608 | 4.09163 |
| CE | style*representation | 4 | -0.0933286 | 0.253351 | -0.462309 | 0.11436 |
| success | language | 4 | -0.125 | 0.144338 | -0.25 | 0 |
| success | language*representation | 4 | -0.125 | 0.144338 | -0.25 | 0 |
| success | language*style | 4 | 0.125 | 0.144338 | 0 | 0.25 |
| success | language*style*representation | 4 | 0.125 | 0.144338 | 0 | 0.25 |
| success | representation | 4 | 0 | 0.204124 | -0.25 | 0.25 |
| success | style | 4 | -0.25 | 0.353553 | -0.75 | 0 |
| success | style*representation | 4 | 0 | 0.204124 | -0.25 | 0.25 |
| total_tokens | language | 4 | 13.875 | 7.08431 | 8.25 | 24.25 |
| total_tokens | language*representation | 4 | -0.875 | 3.67707 | -6.25 | 2 |
| total_tokens | language*style | 4 | 3.75 | 3.52964 | 0.5 | 8.75 |
| total_tokens | language*style*representation | 4 | -3.5 | 6.83435 | -13.75 | 0 |
| total_tokens | representation | 4 | 0.875 | 5.91784 | -2.25 | 9.75 |
| total_tokens | style | 4 | 32 | 19.2754 | 15.5 | 57.25 |
| total_tokens | style*representation | 4 | 2.25 | 4.66815 | -0.25 | 9.25 |

Reconciliação com o Passo 01 local: 24 casos; máx. |ΔCE| 0 bits/token.

## Retomada das ressalvas do Passo 01 (somente leitura)
| comparacao | raw_R | rendered_R |
| --- | --- | --- |
| EN vs PT (referência PT) | 29.703 | 14.9679 |
| concise vs detailed (referência detailed) | 43.2292 | 22.6776 |
| EN concise vs PT detailed | 59.1703 | 33.6228 |

| metric | direction | families | mean_paired_diff | median | n_neg | n_pos | sign_test_p_two_sided | pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N | concise − detailed | 12 | -13.8333 | -14.25 | 12 | 0 | 0.000488281 | 24 |
| N | PT − EN | 12 | 8.75 | 9 | 0 | 12 | 0.000488281 | 24 |
| CE | concise − detailed | 6 | -0.71583 | -0.0829832 | 4 | 2 | 0.6875 | 12 |
| CE | PT − EN | 6 | -0.0130339 | 0.100838 | 2 | 4 | 0.6875 | 12 |

Participação da 1ª posição na surpresa do 01: 99.05 % (todos), 98.81 % (multitoken).

## Bloqueio
```text
Nenhum
```

## Limitações principais
- Corpus 01-B reconstruído do relatório histórico; equivalência semântica pendente.
- 4 famílias no fatorial, uma geração gulosa por célula: efeitos descritivos, sem réplica para erro puro.
- O vencedor de RMSE depende de N, K e estrutura; nenhum estimador universal.
- ND (resposta com texto extra, truncada ou ambígua) não é erro; o limite inferior conta ND como não sucesso.

## Perguntas ao avaliador
1. Os denominadores (elegíveis, ND) estão corretos?
2. Há confundimento entre representação numérica e idioma/estilo?
3. Decisão: avançar ao Passo 02, complementar, corrigir ou interromper?
