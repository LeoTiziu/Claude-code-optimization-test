# Análise estatística: passo02_fatorial_total_tokens

Modo: regressao. Uso declarado: explicacao. Gerado em 2026-12-15T20:45:27 por `analise_estatistica.py` (determinístico).

**Veredito: INAPTO para explicacao sem correção** (1 erro(s), 1 aviso(s)).

## Modelo ajustado (OLS (sem pesos), resposta em ln; fatores codificados em [−1, 1])

| termo | coeficiente | EP | t | p |
|---|---:|---:|---:|---:|
| constante | 4,2614 | 0,0116 | 367,37 | < 0,001 |
| S | 0,0279 | 0,0116 | 2,40 | 0,017 |
| T | −0,0039 | 0,0116 | −0,33 | 0,739 |
| P | 0,0057 | 0,0116 | 0,49 | 0,622 |
| S·T | 0,0119 | 0,0116 | 1,02 | 0,307 |
| S·P | 0,0084 | 0,0116 | 0,73 | 0,467 |
| T·P | 0,0105 | 0,0116 | 0,90 | 0,366 |

## Ajuste e capacidade preditiva

| indicador | valor |
|---|---:|
| n / p / gl do resíduo | 480 / 7 / 473 |
| R² | 0,018 |
| R² ajustado | 0,005 |
| R² de predição (LOO) | −0,012 |
| falta de ajuste | F(1, 472) = 0,08; p = 0,776 |

## Corridas com os maiores resíduos

| corrida | y | ajustado | resíduo est. externo | alavancagem | Cook |
|---:|---:|---:|---:|---:|---:|
| linha 358 | 3,6636 | 4,2256 | −2,24 | 0,015 | 0,010 |
| linha 401 | 3,8918 | 4,3219 | −1,71 | 0,015 | 0,006 |
| linha 394 | 3,8918 | 4,3219 | −1,71 | 0,015 | 0,006 |
| linha 400 | 3,8918 | 4,3219 | −1,71 | 0,015 | 0,006 |
| linha 396 | 3,8918 | 4,3219 | −1,71 | 0,015 | 0,006 |
| linha 399 | 3,8918 | 4,3219 | −1,71 | 0,015 | 0,006 |
| linha 392 | 3,8918 | 4,3219 | −1,71 | 0,015 | 0,006 |
| linha 393 | 3,8918 | 4,3219 | −1,71 | 0,015 | 0,006 |

## Achados

### 1. [ERRO] R2PRED_NEGATIVO: o R² de predição é negativo

- Evidência: R² pred = −0,012 (R² = 0,018)
- Consequência: o modelo prevê corridas novas pior que a média simples; previsões, intervalos e ótimos não têm base
- Sugestão: não use o modelo para decidir; investigue corridas influentes, pesos, transformação e termos

### 2. [AVISO] NAO_NORMAL: resíduos não normais (Shapiro–Wilk)

- Evidência: p = < 0,001
- Consequência: intervalos e testes t ficam aproximados
- Sugestão: transforme a resposta (Box–Cox) ou use bootstrap

## Testes e melhorias sugeridos

1. Testar o modelo reduzido por eliminação hierárquica (--reduzir); termos com p > 0,10: T, P, S·T, S·P, T·P.
2. Reportar R², R² ajustado, R² de predição (LOO com reajuste de pesos e seleção) e falta de ajuste no texto.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
