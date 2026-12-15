# Análise estatística: sim_rep0_Q

Modo: regressao. Uso declarado: otimizacao. Gerado em 2026-12-15T08:43:32 por `analise_estatistica.py` (determinístico).

**Veredito: APTO COM RESSALVAS para otimizacao** (0 erro(s), 1 aviso(s)).

## Modelo ajustado (OLS (sem pesos); fatores codificados em [−1, 1])

| termo | coeficiente | EP | t | p |
|---|---:|---:|---:|---:|
| constante | 97,7706 | 0,8758 | 111,64 | < 0,001 |
| x1 | 0,1512 | 0,2744 | 0,55 | 0,584 |
| x2 | 5,4575 | 0,2855 | 19,11 | < 0,001 |
| x1² | −0,5806 | 0,7650 | −0,76 | 0,452 |
| x2² | −2,2904 | 0,6786 | −3,38 | 0,002 |
| x1·x2 | 0,0261 | 0,3037 | 0,09 | 0,932 |
| z1 | −0,2442 | 0,2541 | −0,96 | 0,342 |
| z2 | −1,9339 | 0,2559 | −7,56 | < 0,001 |
| x1·z1 | 0,4984 | 0,2767 | 1,80 | 0,078 |
| x1·z2 | −0,2728 | 0,2767 | −0,99 | 0,330 |
| x2·z1 | 0,1936 | 0,2826 | 0,68 | 0,497 |
| x2·z2 | 1,3731 | 0,2843 | 4,83 | < 0,001 |
| c | −0,1526 | 0,2549 | −0,60 | 0,552 |
| x1·c | 0,4572 | 0,2720 | 1,68 | 0,100 |
| x2·c | −0,0871 | 0,2846 | −0,31 | 0,761 |
| z1·c | 0,2300 | 0,2542 | 0,90 | 0,371 |
| z2·c | 0,3441 | 0,2583 | 1,33 | 0,190 |
| blkP01 | −1,1169 | 0,4494 | −2,49 | 0,017 |
| blkP02 | 0,8374 | 0,4424 | 1,89 | 0,065 |
| blkP03 | 0,1259 | 0,4520 | 0,28 | 0,782 |

## Ajuste e capacidade preditiva

| indicador | valor |
|---|---:|
| n / p / gl do resíduo | 64 / 20 / 44 |
| R² | 0,919 |
| R² ajustado | 0,884 |
| R² de predição (LOO) | 0,827 |
| falta de ajuste | F(41, 3) = 0,43; p = 0,913 |

## Corridas com os maiores resíduos

| corrida | y | ajustado | resíduo est. externo | alavancagem | Cook |
|---:|---:|---:|---:|---:|---:|
| linha 39 | 98,8198 | 95,0023 | 2,45 | 0,331 | 0,134 |
| linha 11 | 104,9725 | 101,1770 | 2,40 | 0,313 | 0,119 |
| linha 55 | 105,1282 | 101,8383 | 2,09 | 0,340 | 0,105 |
| linha 7 | 82,2524 | 85,4488 | −2,04 | 0,349 | 0,105 |
| linha 9 | 89,8448 | 92,8659 | −1,90 | 0,332 | 0,085 |
| linha 2 | 96,5057 | 93,4222 | 1,85 | 0,272 | 0,061 |
| linha 62 | 93,5914 | 90,9040 | 1,64 | 0,311 | 0,059 |
| linha 50 | 98,5568 | 101,0659 | −1,64 | 0,396 | 0,085 |

## Modelo reduzido (eliminação hierárquica, α = 0,10; LOO com reajuste da seleção)

| modelo | termos | R² de predição |
|---|---|---:|
| completo | 20 | 0,827 |
| reduzido | 12: constante, x1, x2, x2², z1, z2, x1·z1, x2·z2, c, x1·c, blkP01, blkP02 | 0,823 |

## Achados

### 1. [AVISO] SEM_CONFIRMACAO: nenhum ponto externo de validação foi informado

- Evidência: --externos ausente
- Consequência: o ótimo previsto não foi testado fora dos dados do ajuste
- Sugestão: rode corridas de confirmação no ótimo, com critério (PI95, limiar de resolução) registrado antes

### 2. [INFO] TERMOS_FIXOS: termos informados pelo usuário

- Evidência: o R² de predição trata os termos como fixados antes de ver os dados
- Consequência: se os termos foram escolhidos com estes mesmos dados, o R² de predição é otimista
- Sugestão: informe o modelo de partida com --selecao-de para refazer a seleção em cada dobra do LOO

## Testes e melhorias sugeridos

1. Registrar, antes das corridas, o critério de confirmação de cada ótimo (PI95 e limiar de resolução) e confirmar o ótimo do modelo FINAL, não de uma versão anterior.
2. Comparar o ótimo e a frente de Pareto entre especificações alternativas do modelo (sensibilidade).
3. Verificar se o ótimo está na fronteira da região ensaiada; se estiver, declarar o risco de extrapolação.
4. Reportar R², R² ajustado, R² de predição (LOO com reajuste de pesos e seleção) e falta de ajuste no texto.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
