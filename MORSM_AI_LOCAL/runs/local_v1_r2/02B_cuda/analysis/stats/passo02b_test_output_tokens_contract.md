# Análise estatística: passo02b_test_output_tokens_contract

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:32 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| plain | 24 | 5,1937 | 4,1979 | 3,6500 |
| structured | 24 | 6,2188 | 5,5763 | 3,9750 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 14,500; p = < 0,001; δ de Cliff = −0,16.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
