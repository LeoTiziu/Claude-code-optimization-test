# Análise estatística: passo02bm_LOFO_DLW_vs_C_quad

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T09:13:00 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 1 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| C_quad | 54 | 0,2632 | 0,1276 | 0,2658 |
| D_LW | 54 | 0,2424 | 0,1311 | 0,2050 |

## Teste recomendado e resultado

- t pareado: estatística = 2,712; p = 0,009; δ de Cliff = 0,14.

## Achados

### 1. [AVISO] PRESSUPOSTO: teste t com dados não normais

- Evidência: Shapiro–Wilk p < 0,05
- Consequência: p aproximado
- Sugestão: use o teste não paramétrico indicado

## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
