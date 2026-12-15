# Análise estatística: passo01_CE_style

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-15T16:51:17 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 1 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| concise | 6 | 2,6321 | 3,4602 | 0,7501 |
| detailed | 6 | 3,3479 | 4,7456 | 0,5766 |

## Teste recomendado e resultado

- t pareado: estatística = −0,376; p = 0,723; δ de Cliff = 0,00.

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
