# Análise estatística: passo02b_dev_total_tokens_style

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:13 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 1 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| concise | 54 | 82,3139 | 18,5201 | 77,1000 |
| detailed | 54 | 92,9472 | 18,7121 | 84,8750 |

## Teste recomendado e resultado

- t pareado: estatística = −12,733; p = < 0,001; δ de Cliff = −0,36.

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
