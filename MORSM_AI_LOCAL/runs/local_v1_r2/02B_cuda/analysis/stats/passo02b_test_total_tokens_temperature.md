# Análise estatística: passo02b_test_total_tokens_temperature

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:35 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| 0.3 | 24 | 79,3458 | 9,9789 | 81,5000 |
| 0.9 | 24 | 80,0667 | 10,2182 | 81,7250 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 59,000; p = 0,049; δ de Cliff = −0,08.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
