# Análise estatística: sim_rep0_lnY1_blockx2

Modo: regressao. Uso declarado: otimizacao. Gerado em 2026-12-15T09:07:32 por `analise_estatistica.py` (determinístico).

**Veredito: APTO COM RESSALVAS para otimizacao** (0 erro(s), 2 aviso(s)).

## Modelo ajustado (OLS (sem pesos), resposta em ln; fatores codificados em [−1, 1])

| termo | coeficiente | EP | t | p |
|---|---:|---:|---:|---:|
| constante | 1,6640 | 0,0219 | 76,02 | < 0,001 |
| x1 | 0,0145 | 0,0068 | 2,13 | 0,039 |
| x2 | 0,1213 | 0,0070 | 17,23 | < 0,001 |
| x1² | −0,0067 | 0,0194 | −0,35 | 0,730 |
| x2² | 0,0171 | 0,0169 | 1,01 | 0,316 |
| x1·x2 | 0,0037 | 0,0076 | 0,48 | 0,633 |
| z1 | 0,1293 | 0,0063 | 20,65 | < 0,001 |
| z2 | −0,0042 | 0,0063 | −0,67 | 0,508 |
| x1·z1 | −0,0156 | 0,0078 | −2,01 | 0,050 |
| x1·z2 | −0,0170 | 0,0073 | −2,33 | 0,025 |
| x2·z1 | −0,0064 | 0,0070 | −0,92 | 0,365 |
| x2·z2 | −0,0071 | 0,0071 | −1,01 | 0,320 |
| c | 0,0007 | 0,0063 | 0,11 | 0,911 |
| x1·c | −0,0025 | 0,0068 | −0,36 | 0,722 |
| x2·c | −0,0031 | 0,0071 | −0,44 | 0,664 |
| z1·c | 0,0029 | 0,0064 | 0,45 | 0,654 |
| z2·c | −0,0082 | 0,0065 | −1,25 | 0,218 |
| blkP01 | 0,0823 | 0,0113 | 7,30 | < 0,001 |
| blkP02 | 0,4177 | 0,0109 | 38,25 | < 0,001 |
| blkP03 | −0,4250 | 0,0112 | −37,85 | < 0,001 |
| x2·blkP01 | −0,0102 | 0,0140 | −0,73 | 0,468 |
| x2·blkP02 | −0,0152 | 0,0126 | −1,21 | 0,235 |
| x2·blkP03 | 0,0221 | 0,0134 | 1,65 | 0,107 |

## Ajuste e capacidade preditiva

| indicador | valor |
|---|---:|
| n / p / gl do resíduo | 64 / 23 / 41 |
| R² | 0,987 |
| R² ajustado | 0,980 |
| R² de predição (LOO) | 0,969 |
| falta de ajuste | F(38, 3) = 0,68; p = 0,761 |

## Corridas com os maiores resíduos

| corrida | y | ajustado | resíduo est. externo | alavancagem | Cook |
|---:|---:|---:|---:|---:|---:|
| linha 35 | 1,8816 | 1,9937 | −3,22 | 0,392 | 0,237 |
| linha 42 | 1,7000 | 1,5850 | 2,88 | 0,231 | 0,092 |
| linha 3 | 1,3236 | 1,4277 | −2,62 | 0,260 | 0,092 |
| linha 12 | 1,9266 | 1,8499 | 2,11 | 0,415 | 0,127 |
| linha 26 | 2,0602 | 2,1378 | −2,11 | 0,397 | 0,117 |
| linha 56 | 1,4704 | 1,3910 | 1,95 | 0,278 | 0,060 |
| linha 34 | 1,7970 | 1,7344 | 1,67 | 0,403 | 0,079 |
| linha 50 | 1,4247 | 1,4796 | −1,53 | 0,453 | 0,081 |

## Modelo reduzido (eliminação hierárquica, α = 0,10; LOO com reajuste da seleção)

| modelo | termos | R² de predição |
|---|---|---:|
| completo | 23 | 0,969 |
| reduzido | 12: constante, x1, x2, z1, z2, x1·z1, x1·z2, c, z2·c, blkP01, blkP02, blkP03 | 0,962 |

## Achados

### 1. [AVISO] RESIDUO_ALTO: resíduos estudentizados externos acima de 2,5 sem significância de Bonferroni

- Evidência: linha 3: −2,62; linha 35: −3,22; linha 42: 2,88
- Consequência: possíveis corridas atípicas
- Sugestão: verifique essas corridas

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
