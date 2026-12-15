# Análise estatística: sim_rep0_Y1_Mtokens

Modo: regressao. Uso declarado: otimizacao. Gerado em 2026-12-15T08:43:31 por `analise_estatistica.py` (determinístico).

**Veredito: APTO COM RESSALVAS para otimizacao** (0 erro(s), 2 aviso(s)).

## Modelo ajustado (OLS (sem pesos); fatores codificados em [−1, 1])

| termo | coeficiente | EP | t | p |
|---|---:|---:|---:|---:|
| constante | 5,6478 | 0,1590 | 35,52 | < 0,001 |
| x1 | 0,0920 | 0,0498 | 1,85 | 0,072 |
| x2 | 0,6639 | 0,0518 | 12,81 | < 0,001 |
| x1² | −0,1143 | 0,1389 | −0,82 | 0,415 |
| x2² | 0,1130 | 0,1232 | 0,92 | 0,364 |
| x1·x2 | −0,0673 | 0,0551 | −1,22 | 0,229 |
| z1 | 0,7255 | 0,0461 | 15,73 | < 0,001 |
| z2 | 0,0094 | 0,0465 | 0,20 | 0,840 |
| x1·z1 | −0,1234 | 0,0502 | −2,46 | 0,018 |
| x1·z2 | −0,1337 | 0,0502 | −2,66 | 0,011 |
| x2·z1 | 0,0541 | 0,0513 | 1,06 | 0,297 |
| x2·z2 | −0,0286 | 0,0516 | −0,55 | 0,583 |
| c | 0,0235 | 0,0463 | 0,51 | 0,614 |
| x1·c | 0,0382 | 0,0494 | 0,77 | 0,444 |
| x2·c | −0,0285 | 0,0517 | −0,55 | 0,584 |
| z1·c | 0,0016 | 0,0461 | 0,03 | 0,973 |
| z2·c | −0,0144 | 0,0469 | −0,31 | 0,760 |
| blkP01 | 0,2053 | 0,0816 | 2,52 | 0,016 |
| blkP02 | 2,5561 | 0,0803 | 31,83 | < 0,001 |
| blkP03 | −2,1427 | 0,0821 | −26,11 | < 0,001 |

## Ajuste e capacidade preditiva

| indicador | valor |
|---|---:|
| n / p / gl do resíduo | 64 / 20 / 44 |
| R² | 0,976 |
| R² ajustado | 0,966 |
| R² de predição (LOO) | 0,948 |
| falta de ajuste | F(41, 3) = 1,56; p = 0,407 |

## Corridas com os maiores resíduos

| corrida | y | ajustado | resíduo est. externo | alavancagem | Cook |
|---:|---:|---:|---:|---:|---:|
| linha 35 | 6,5638 | 7,2523 | −2,45 | 0,339 | 0,139 |
| linha 51 | 4,2339 | 4,9588 | −2,42 | 0,248 | 0,087 |
| linha 28 | 10,6044 | 9,9154 | 2,39 | 0,307 | 0,114 |
| linha 33 | 6,1122 | 6,7586 | −2,27 | 0,331 | 0,116 |
| linha 59 | 2,6620 | 2,0599 | 2,18 | 0,376 | 0,132 |
| linha 50 | 4,1565 | 4,7162 | −2,05 | 0,396 | 0,128 |
| linha 26 | 7,8475 | 8,4338 | −2,04 | 0,335 | 0,098 |
| linha 21 | 10,2806 | 9,7234 | 1,98 | 0,362 | 0,104 |

## Modelo reduzido (eliminação hierárquica, α = 0,10; LOO com reajuste da seleção)

| modelo | termos | R² de predição |
|---|---|---:|
| completo | 20 | 0,948 |
| reduzido | 10: constante, x1, x2, z1, z2, x1·z1, x1·z2, blkP01, blkP02, blkP03 | 0,962 |

## Achados

### 1. [AVISO] TRANSFORMACAO: o intervalo de Box–Cox não contém λ = 1

- Evidência: λ = 0,18 (IC95 −0,03 a 0,38)
- Consequência: a escala original não estabiliza a variância
- Sugestão: ajuste na escala sugerida (λ ≈ 0: logaritmo)

### 2. [AVISO] SEM_CONFIRMACAO: nenhum ponto externo de validação foi informado

- Evidência: --externos ausente
- Consequência: o ótimo previsto não foi testado fora dos dados do ajuste
- Sugestão: rode corridas de confirmação no ótimo, com critério (PI95, limiar de resolução) registrado antes

### 3. [INFO] TERMOS_FIXOS: termos informados pelo usuário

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
