# Análise estatística: passo02b_dev_normalized_success_pp_contract

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:20 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| plain | 54 | 51,2963 | 34,7251 | 47,5000 |
| structured | 54 | 50,0000 | 36,0686 | 50,0000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 362,500; p = 0,699; δ de Cliff = 0,00.

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
