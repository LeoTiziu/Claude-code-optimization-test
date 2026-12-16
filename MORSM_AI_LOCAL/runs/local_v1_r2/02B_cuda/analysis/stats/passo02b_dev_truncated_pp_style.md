# Análise estatística: passo02b_dev_truncated_pp_style

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:17 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| concise | 54 | 4,0741 | 9,6189 | 0,0000 |
| detailed | 54 | 4,9074 | 10,5281 | 0,0000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 28,500; p = 0,226; δ de Cliff = −0,05.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
