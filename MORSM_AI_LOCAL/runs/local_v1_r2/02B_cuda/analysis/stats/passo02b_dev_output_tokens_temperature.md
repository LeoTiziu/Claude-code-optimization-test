# Análise estatística: passo02b_dev_output_tokens_temperature

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:23 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| 0.3 | 54 | 11,5500 | 14,7738 | 3,3500 |
| 0.9 | 54 | 13,2296 | 15,9424 | 4,3750 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 160,500; p = < 0,001; δ de Cliff = −0,18.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
