# Análise estatística: passo02b_dev_success_pp_style

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:15 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| concise | 54 | 38,3333 | 36,5234 | 35,0000 |
| detailed | 54 | 35,5556 | 38,1366 | 15,0000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 292,000; p = 0,170; δ de Cliff = 0,04.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
