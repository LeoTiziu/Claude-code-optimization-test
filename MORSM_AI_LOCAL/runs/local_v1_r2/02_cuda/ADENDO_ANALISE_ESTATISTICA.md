# Adendo — análise estatística obrigatória (Passo 02, campanha `local_v1_r2/02_cuda`, `02-stats-addendum-1.0.0`)

Saída separada; não altera evidências nem o código congelado. Ferramenta: `analise_estatistica.py` (skill academic-q1), uso `explicacao` (nenhuma decisão ou otimização depende destes resultados). Entradas e relatórios completos: `analysis/stats/`.

**Unidade e pareamento.** Cada comparação usa as 6 famílias como blocos pareados; o valor de cada família é a média das gerações do nível do fator (as 4 combinações dos outros dois fatores × 10 sementes). Isso evita tratar as 480 gerações como independentes e mantém o pareamento por família, mas deixa **n = 6** e valores-*p* exatos de pouco poder; são exploratórios e **não** são gate. Direção explícita: nível alto − nível baixo (detailed − concise; 0,9 − 0,3; 1,0 − 0,8). O analisador ordena os níveis alfabeticamente, mas a direção usada aqui é a da coluna `diferenca_media_pareada`.

| comparacao | n_blocos | veredito | achados | codigo | diferenca_media_pareada | familias_pos_neg |
| --- | --- | --- | --- | --- | --- | --- |
| total_tokens × style | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | 4.25 (detailed − concise) | 3/3 |
| output_tokens × style | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | -7.25 (detailed − concise) | 2/4 |
| success_pp × style | 6 | COM RESSALVAS | AVISO: teste t com dados não normais | 0 | 15 (detailed − concise) | 2/3 |
| normalized_success_pp × style | 6 | COM RESSALVAS | AVISO: teste t com dados não normais | 0 | 18.33 (detailed − concise) | 4/2 |
| truncated_pp × style | 6 | COM RESSALVAS | AVISO: teste t com dados não normais | 0 | -15.42 (detailed − concise) | 2/3 |
| total_tokens × temperature | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | -0.4417 (0.9 − 0.3) | 3/3 |
| output_tokens × temperature | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | -0.4417 (0.9 − 0.3) | 3/3 |
| success_pp × temperature | 6 | COM RESSALVAS | AVISO: teste t com dados não normais | 0 | 3.333 (0.9 − 0.3) | 4/1 |
| normalized_success_pp × temperature | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | 2.5 (0.9 − 0.3) | 4/2 |
| truncated_pp × temperature | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | -1.25 (0.9 − 0.3) | 3/2 |
| total_tokens × top_p | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | 1.192 (1.0 − 0.8) | 3/3 |
| output_tokens × top_p | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | 1.192 (1.0 − 0.8) | 3/3 |
| success_pp × top_p | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | 0 (1.0 − 0.8) | 2/1 |
| normalized_success_pp × top_p | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | -0.8333 (1.0 − 0.8) | 2/3 |
| truncated_pp × top_p | 6 | SEM PROBLEMAS DETECTADOS | — | 0 | 3.75 (1.0 − 0.8) | 2/2 |

**Modelo fatorial `passo02_fatorial_total_tokens`** (480 gerações; ln da resposta; fatores S, T, P codificados ±1; modelo de interação do analisador): veredito **INAPTO para explicacao sem correção**, 1 ERRO(S), 1 AVISO(S), código de saída 1.

- ERRO `R2PRED_NEGATIVO`: o R² de predição é negativo — R² pred = −0,012 (R² = 0,018) → o modelo prevê corridas novas pior que a média simples; previsões, intervalos e ótimos não têm base
- AVISO `NAO_NORMAL`: resíduos não normais (Shapiro–Wilk) — p = < 0,001 → intervalos e testes t ficam aproximados

**ERRO mantido com justificativa** (anexada por `analise_estatistica.py justificar`; o relatório declara o mesmo em §6.9): O modelo fatorial agrupado de ln(T_tot) (480 geracoes, sem termo de bloco por familia) nao e usado para decidir, otimizar nem estimar efeitos: a analise primaria do Passo 02 sao contrastes por familia e medias entre as 6 familias (descritivos, com bootstrap exploratorio) e as comparacoes pareadas por familia. O R2 de predicao negativo reflete a heterogeneidade entre familias (T_out medio de 2 a 48 tokens e truncamento de 0 a 100% por familia e estilo), que o modelo agrupado nao captura; o analisador nao oferece bloco de familia. Residuos nao normais: nenhum intervalo do modelo agrupado e reportado.

**Interpretação do ajuste.** O modelo agrupa famílias que diferem em ordens de grandeza de T_out e em formato de resposta; qualquer ERRO ou AVISO acima deve ser lido como limite do **modelo agrupado**, que não é usado para decidir. A análise principal do relatório são contrastes por família e médias entre famílias (§6.3), descritivos.

**Modelos fora do escopo do analisador.** A regressão logística *Leave-One-Family-Out* e os AUC (§6.6) são descrições exploratórias; nenhum deles é usado para otimizar, decidir ou prever fora destes dados; a generalização é testada no 02-B.

## Reprodutibilidade por semente entre campanhas (mesmo perfil GPU)

A campanha `local_v1/02_cuda` (protocolo 02-local-1.0.0) foi interrompida por falha de infraestrutura (D32) com 149 registros válidos; a campanha atual refez tudo sob o protocolo 02-local-1.0.1. Dos 149 `run_id` presentes nas duas, **149 têm `output_ids` idênticos** e 0 diferem. Por fase: baseline: 12/12, cap_diagnostic: 12/12, main: 125/125. Isto é evidência de reprodutibilidade por semente **neste hardware, nestas versões**, não uma promessa bit a bit em outro ambiente. As campanhas não são combinadas em nenhuma estimativa.
