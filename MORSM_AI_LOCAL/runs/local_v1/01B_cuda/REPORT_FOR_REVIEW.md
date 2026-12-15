# REPORT_FOR_REVIEW — MORSM-AI Passo 01-B (execução local)

**Estado computacional:** COMPUTACIONAL_COMPLETO · **Recomendação proposta:** PASS COM RESSALVAS · **Revisão científica:** PENDENTE

Relatório completo: `MORSM_AI_PASSO_01B_RELATORIO_FINAL.md` (SHA-256 `ce3438ce44e5fa85efe04d28eeeb69d54bce8cd7535b2a7e5752414677b2976e`).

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
| Figuras PNG+SVG com conteúdo verificado | OK | 7/7 |

## Parte A — menor RMSE por cenário (contagem descritiva)
| metric | dirichlet_half | miller_madow | plugin |
| --- | --- | --- | --- |
| H0 | 25 | 35 | 0 |
| Hcond | 12 | 46 | 2 |
| MI | 10 | 23 | 27 |

Permutações: p nominal ≤ 0,05 em 5/48; Bonferroni 0/48; Holm 0/48.

## Parte B — gerações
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
