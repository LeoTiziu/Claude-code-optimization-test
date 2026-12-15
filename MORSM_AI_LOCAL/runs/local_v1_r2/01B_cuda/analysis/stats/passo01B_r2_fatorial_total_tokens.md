# Análise estatística: passo01B_r2_fatorial_total_tokens

Modo: regressao. Uso declarado: triagem. Gerado em 2026-12-15T17:45:44 por `analise_estatistica.py` (determinístico).

**Veredito: APTO para triagem (nenhum problema detectado pelos testes automáticos)** (0 erro(s), 0 aviso(s)).

## Modelo ajustado (OLS (sem pesos), resposta em ln; fatores codificados em [−1, 1])

| termo | coeficiente | EP | t | p |
|---|---:|---:|---:|---:|
| constante | 4,2971 | 0,0297 | 144,56 | < 0,001 |
| L | 0,0907 | 0,0297 | 3,05 | 0,005 |
| S | 0,2059 | 0,0297 | 6,93 | < 0,001 |
| R | 0,0021 | 0,0297 | 0,07 | 0,944 |
| L·S | 0,0078 | 0,0297 | 0,26 | 0,794 |
| L·R | −0,0013 | 0,0297 | −0,04 | 0,966 |
| S·R | 0,0164 | 0,0297 | 0,55 | 0,586 |

## Ajuste e capacidade preditiva

| indicador | valor |
|---|---:|
| n / p / gl do resíduo | 32 / 7 / 25 |
| R² | 0,698 |
| R² ajustado | 0,625 |
| R² de predição (LOO) | 0,505 |
| falta de ajuste | F(1, 24) = 0,60; p = 0,446 |

## Corridas com os maiores resíduos

| corrida | y | ajustado | resíduo est. externo | alavancagem | Cook |
|---:|---:|---:|---:|---:|---:|
| linha 20 | 4,6634 | 4,3847 | 1,98 | 0,219 | 0,141 |
| linha 13 | 4,1744 | 4,4243 | −1,75 | 0,219 | 0,113 |
| linha 17 | 4,3694 | 4,6187 | −1,74 | 0,219 | 0,113 |
| linha 29 | 4,6634 | 4,4243 | 1,66 | 0,219 | 0,104 |
| linha 16 | 4,3694 | 4,5843 | −1,48 | 0,219 | 0,084 |
| linha 21 | 4,6347 | 4,4243 | 1,45 | 0,219 | 0,080 |
| linha 32 | 4,7875 | 4,5843 | 1,39 | 0,219 | 0,075 |
| linha 31 | 4,3567 | 4,1585 | 1,36 | 0,219 | 0,071 |

## Achados

Nenhum achado.
## Testes e melhorias sugeridos

1. Testar o modelo reduzido por eliminação hierárquica (--reduzir); termos com p > 0,10: R, L·S, L·R, S·R.
2. Reportar R², R² ajustado, R² de predição (LOO com reajuste de pesos e seleção) e falta de ajuste no texto.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
