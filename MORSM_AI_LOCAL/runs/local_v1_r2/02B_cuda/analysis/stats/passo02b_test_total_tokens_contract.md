# Análise estatística: passo02b_test_total_tokens_contract

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:31 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| plain | 24 | 76,6938 | 9,8596 | 78,7500 |
| structured | 24 | 82,7188 | 10,3623 | 84,0000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 0,000; p = < 0,001; δ de Cliff = −0,46.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
