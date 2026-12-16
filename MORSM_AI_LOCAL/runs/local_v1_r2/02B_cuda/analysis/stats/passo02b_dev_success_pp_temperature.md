# Análise estatística: passo02b_dev_success_pp_temperature

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:24 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 1 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| 0.3 | 54 | 40,3704 | 40,1278 | 27,5000 |
| 0.9 | 54 | 33,5185 | 31,3476 | 30,0000 |

## Teste recomendado e resultado

- Wilcoxon pareado: estatística = 201,500; p = 0,014; δ de Cliff = 0,06.

## Achados

### 1. [AVISO] VARIANCIAS_DIFERENTES: variâncias diferentes entre grupos (Levene)

- Evidência: p = 0,011
- Consequência: ANOVA clássica e t de Student ficam inadequados
- Sugestão: use Welch ou teste não paramétrico

## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
