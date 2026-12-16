# Análise estatística: passo02b_test_normalized_success_pp_temperature

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:38 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 1 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| 0.3 | 24 | 54,3750 | 41,1073 | 57,5000 |
| 0.9 | 24 | 43,5417 | 33,0507 | 35,0000 |

## Teste recomendado e resultado

- t pareado: estatística = 3,186; p = 0,004; δ de Cliff = 0,16.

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
