# Análise estatística: passo01B_CE

Modo: regressao. Uso declarado: triagem. Gerado em 2026-12-15T17:17:17 por `analise_estatistica.py` (determinístico).

**Veredito: INAPTO para triagem sem correção** (1 erro(s), 4 aviso(s)).

## Modelo ajustado (OLS (sem pesos); fatores codificados em [−1, 1])

| termo | coeficiente | EP | t | p |
|---|---:|---:|---:|---:|
| constante | 1,3970 | 0,3538 | 3,95 | < 0,001 |
| L | 0,4812 | 0,3538 | 1,36 | 0,186 |
| S | 0,7246 | 0,3538 | 2,05 | 0,051 |
| R | 0,1568 | 0,3538 | 0,44 | 0,661 |
| L·S | 0,2871 | 0,3538 | 0,81 | 0,425 |
| L·R | 0,0574 | 0,3538 | 0,16 | 0,872 |
| S·R | −0,0467 | 0,3538 | −0,13 | 0,896 |

## Ajuste e capacidade preditiva

| indicador | valor |
|---|---:|
| n / p / gl do resíduo | 32 / 7 / 25 |
| R² | 0,217 |
| R² ajustado | 0,030 |
| R² de predição (LOO) | −0,282 |
| falta de ajuste | F(1, 24) = 0,00; p = 0,995 |

## Corridas com os maiores resíduos

| corrida | y | ajustado | resíduo est. externo | alavancagem | Cook |
|---:|---:|---:|---:|---:|---:|
| linha 25 | 7,6959 | 3,0574 | 3,02 | 0,219 | 0,275 |
| linha 24 | 7,0750 | 2,7223 | 2,77 | 0,219 | 0,242 |
| linha 9 | 0,0210 | 3,0574 | −1,79 | 0,219 | 0,118 |
| linha 17 | 0,3293 | 3,0574 | −1,59 | 0,219 | 0,095 |
| linha 8 | 0,0201 | 2,7223 | −1,57 | 0,219 | 0,093 |
| linha 16 | 0,0702 | 2,7223 | −1,54 | 0,219 | 0,090 |
| linha 21 | 3,8695 | 1,4061 | 1,42 | 0,219 | 0,078 |
| linha 20 | 3,5515 | 1,3007 | 1,29 | 0,219 | 0,065 |

## Achados

### 1. [ERRO] R2PRED_NEGATIVO: o R² de predição é negativo

- Evidência: R² pred = −0,282 (R² = 0,217)
- Consequência: o modelo prevê corridas novas pior que a média simples; previsões, intervalos e ótimos não têm base
- Sugestão: não use o modelo para decidir; investigue corridas influentes, pesos, transformação e termos

### 2. [AVISO] GAP_R2: grande diferença entre o R² ajustado e o de predição

- Evidência: R² aj. = 0,030; R² pred = −0,282 (diferença 0,312; limiar heurístico 0,2)
- Consequência: sobreajuste ou poucas corridas muito influentes
- Sugestão: examine alavancagem e Cook; teste o modelo reduzido

### 3. [AVISO] RESIDUO_ALTO: resíduos estudentizados externos acima de 2,5 sem significância de Bonferroni

- Evidência: linha 24: 2,77; linha 25: 3,02
- Consequência: possíveis corridas atípicas
- Sugestão: verifique essas corridas

### 4. [AVISO] HETEROCEDASTICIDADE: variância dos resíduos depende dos fatores (Breusch–Pagan)

- Evidência: LM = 15,94; p = 0,014
- Consequência: PI95 uniforme fica errado em parte da região
- Sugestão: use pesos (WLS) ou transforme a resposta

### 5. [AVISO] TRANSFORMACAO: o intervalo de Box–Cox não contém λ = 1

- Evidência: λ = 0,10 (IC95 −0,08 a 0,28)
- Consequência: a escala original não estabiliza a variância
- Sugestão: ajuste na escala sugerida (λ ≈ 0: logaritmo)

## Testes e melhorias sugeridos

1. Ajustar por WLS com pesos fixados a priori (incerteza registrada de cada corrida) e comparar o R² de predição.
2. Testar o modelo reduzido por eliminação hierárquica (--reduzir); termos com p > 0,10: L, R, L·S, L·R, S·R.
3. Reportar R², R² ajustado, R² de predição (LOO com reajuste de pesos e seleção) e falta de ajuste no texto.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
