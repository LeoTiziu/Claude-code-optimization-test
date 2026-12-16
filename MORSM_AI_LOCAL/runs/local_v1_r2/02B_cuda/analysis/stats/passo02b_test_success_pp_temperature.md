# Análise estatística: passo02b_test_success_pp_temperature

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:37 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 2 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| 0.3 | 24 | 46,0417 | 43,1121 | 35,0000 |
| 0.9 | 24 | 34,1667 | 30,2765 | 25,0000 |

## Teste recomendado e resultado

- t pareado: estatística = 3,398; p = 0,002; δ de Cliff = 0,12.

## Achados

### 1. [AVISO] PRESSUPOSTO: teste t com dados não normais

- Evidência: Shapiro–Wilk p < 0,05
- Consequência: p aproximado
- Sugestão: use o teste não paramétrico indicado

### 2. [AVISO] VARIANCIAS_DIFERENTES: variâncias diferentes entre grupos (Levene)

- Evidência: p = 0,009
- Consequência: ANOVA clássica e t de Student ficam inadequados
- Sugestão: use Welch ou teste não paramétrico

## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
