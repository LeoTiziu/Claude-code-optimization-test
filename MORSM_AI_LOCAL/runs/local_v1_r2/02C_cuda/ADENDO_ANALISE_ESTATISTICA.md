# Passo 02-C — Adendo de análise estatística (analisador obrigatório)

Gerado em 2026-12-16T19:13:47Z (`02C-analysis-1.0.0`). O analisador (`analise_estatistica.py grupos`, `--uso explicacao`) roda sobre as médias por caso (J = 12; bloco = caso; 4 estratégias), separadamente para S e para T. Uso: explicação descritiva; nenhum modelo é ajustado, otimizado ou usado para decidir.

| metrica | codigo_saida | veredito | teste | p | efeito | achados |
| --- | --- | --- | --- | --- | --- | --- |
| S | 0 | SEM PROBLEMAS DETECTADOS | Friedman (blocos) | 0,400 | — | INFO MULTIPLICIDADE: 4 grupos: comparações par a par exigem correção |
| T | 0 | SEM PROBLEMAS DETECTADOS | Friedman (blocos) | 0,000 | — | INFO MULTIPLICIDADE: 4 grupos: comparações par a par exigem correção |

Cada ERRO e AVISO aparece acima com o código. Tratamento: os contrastes planejados do relatório são pareados por caso, com bootstrap percentílico descritivo e teste exato de inversão de sinais com ajuste de Holm; não se afirma cobertura populacional (12 casos intencionais, poucos clusters). Achados do analisador sobre pressupostos ou tamanho amostral são mantidos como limitações declaradas no relatório (§9).
