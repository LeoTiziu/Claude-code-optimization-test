# Análise estatística: passo01B_r2_fatorial_CE

Modo: regressao. Uso declarado: triagem. Gerado em 2026-12-15T17:45:45 por `analise_estatistica.py` (determinístico).

**Veredito: INAPTO para triagem sem correção** (1 erro(s), 2 aviso(s)).

## Modelo ajustado (OLS (sem pesos), resposta em ln; fatores codificados em [−1, 1])

| termo | coeficiente | EP | t | p |
|---|---:|---:|---:|---:|
| constante | −1,3572 | 0,4534 | −2,99 | 0,006 |
| L | 0,2708 | 0,4534 | 0,60 | 0,556 |
| S | 0,3720 | 0,4534 | 0,82 | 0,420 |
| R | 0,2361 | 0,4534 | 0,52 | 0,607 |
| L·S | 0,1149 | 0,4534 | 0,25 | 0,802 |
| L·R | 0,0296 | 0,4534 | 0,07 | 0,948 |
| S·R | −0,1049 | 0,4534 | −0,23 | 0,819 |

## Ajuste e capacidade preditiva

| indicador | valor |
|---|---:|
| n / p / gl do resíduo | 32 / 7 / 25 |
| R² | 0,054 |
| R² ajustado | −0,173 |
| R² de predição (LOO) | −0,550 |
| falta de ajuste | F(1, 24) = 0,02; p = 0,892 |

## Corridas com os maiores resíduos

| corrida | y | ajustado | resíduo est. externo | alavancagem | Cook |
|---:|---:|---:|---:|---:|---:|
| linha 9 | −3,8654 | −0,4388 | −1,55 | 0,219 | 0,091 |
| linha 3 | −4,9800 | −1,5736 | −1,54 | 0,219 | 0,090 |
| linha 5 | −4,6684 | −1,2694 | −1,54 | 0,219 | 0,090 |
| linha 7 | −4,5824 | −1,2027 | −1,53 | 0,219 | 0,089 |
| linha 4 | −4,6642 | −1,4726 | −1,44 | 0,219 | 0,079 |
| linha 8 | −3,9062 | −0,7604 | −1,42 | 0,219 | 0,077 |
| linha 2 | −5,3369 | −2,1965 | −1,41 | 0,219 | 0,077 |
| linha 6 | −4,9148 | −1,9440 | −1,33 | 0,219 | 0,069 |

## Achados

### 1. [ERRO] R2PRED_NEGATIVO: o R² de predição é negativo

- Evidência: R² pred = −0,550 (R² = 0,054)
- Consequência: o modelo prevê corridas novas pior que a média simples; previsões, intervalos e ótimos não têm base
- Sugestão: não use o modelo para decidir; investigue corridas influentes, pesos, transformação e termos

### 2. [AVISO] GAP_R2: grande diferença entre o R² ajustado e o de predição

- Evidência: R² aj. = −0,173; R² pred = −0,550 (diferença 0,377; limiar heurístico 0,2)
- Consequência: sobreajuste ou poucas corridas muito influentes
- Sugestão: examine alavancagem e Cook; teste o modelo reduzido

### 3. [AVISO] NAO_NORMAL: resíduos não normais (Shapiro–Wilk)

- Evidência: p = < 0,001
- Consequência: intervalos e testes t ficam aproximados
- Sugestão: transforme a resposta (Box–Cox) ou use bootstrap

## Testes e melhorias sugeridos

1. Testar o modelo reduzido por eliminação hierárquica (--reduzir); termos com p > 0,10: L, S, R, L·S, L·R, S·R.
2. Reportar R², R² ajustado, R² de predição (LOO com reajuste de pesos e seleção) e falta de ajuste no texto.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
