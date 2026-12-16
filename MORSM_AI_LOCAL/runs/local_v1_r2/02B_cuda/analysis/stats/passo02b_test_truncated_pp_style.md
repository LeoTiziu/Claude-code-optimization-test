# Análise estatística: passo02b_test_truncated_pp_style

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:30 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| concise | 24 | 0,4167 | 1,4116 | 0,0000 |
| detailed | 24 | 0,2083 | 1,0206 | 0,0000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 0,000; p = 0,317; δ de Cliff = 0,04.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
