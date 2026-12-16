# Análise estatística: passo02b_dev_normalized_success_pp_temperature

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:25 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 1 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| 0.3 | 54 | 54,2593 | 39,1225 | 55,0000 |
| 0.9 | 54 | 47,0370 | 32,5709 | 40,0000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 223,000; p = 0,011; δ de Cliff = 0,13.

## Achados

### 1. [AVISO] VARIANCIAS_DIFERENTES: variâncias diferentes entre grupos (Levene)

- Evidência: p = 0,017
- Consequência: ANOVA clássica e t de Student ficam inadequados
- Sugestão: use Welch ou teste não paramétrico

## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
