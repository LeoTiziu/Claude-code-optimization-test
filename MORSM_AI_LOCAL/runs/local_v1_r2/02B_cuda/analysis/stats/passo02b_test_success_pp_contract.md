# Análise estatística: passo02b_test_success_pp_contract

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:33 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| plain | 24 | 41,2500 | 37,3948 | 30,0000 |
| structured | 24 | 38,9583 | 35,7521 | 27,5000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 37,500; p = 0,340; δ de Cliff = 0,05.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
