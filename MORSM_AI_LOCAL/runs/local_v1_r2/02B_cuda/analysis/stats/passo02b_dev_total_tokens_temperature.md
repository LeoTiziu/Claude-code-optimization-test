# Análise estatística: passo02b_dev_total_tokens_temperature

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:22 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| 0.3 | 54 | 86,7907 | 17,9434 | 80,9500 |
| 0.9 | 54 | 88,4704 | 18,9474 | 81,0250 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 161,000; p = < 0,001; δ de Cliff = −0,07.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
