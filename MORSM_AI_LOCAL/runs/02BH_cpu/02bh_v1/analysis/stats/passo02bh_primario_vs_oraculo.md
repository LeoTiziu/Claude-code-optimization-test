# Análise estatística: passo02bh_primario_vs_oraculo

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T15:02:47 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 1 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| oraculo | 71 | 0,9285 | 0,1716 | 1,0000 |
| primario | 71 | 0,8184 | 0,3302 | 1,0000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 0,000; p = 0,008; δ de Cliff = 0,07.

## Achados

### 1. [AVISO] VARIANCIAS_DIFERENTES: variâncias diferentes entre grupos (Levene)

- Evidência: p = 0,014
- Consequência: ANOVA clássica e t de Student ficam inadequados
- Sugestão: use Welch ou teste não paramétrico

## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
