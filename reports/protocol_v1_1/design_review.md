# Revisão do delineamento (protocolo v1.1, seção 12; D31)

Recalculado de `experiment/design/cad_phase2.csv` (o CAD de 64 corridas é preservado como candidato principal, não definitivo).

## Reprodução dos diagnósticos arquivados

| Diagnóstico | Arquivado (D19) | Recalculado do CSV |
|---|---|---|
| distinct_points | 44,00 | 44,00 |
| df_pure_error | 20,00 | 20,00 |
| condition_number | 7,09 | 7,09 |
| max_VIF | 1,62 | 1,62 |

## Erro puro: a identificação de réplicas precisa incluir o bloco

- Tratamentos distintos ignorando o projeto: 44 ⇒ 20 g.l. de erro puro (o número do relatório).
- Incluindo o projeto (bloco) na identidade da condição: 61 ⇒ **3 g.l.** de erro puro.
- Só condições idênticas (tratamento, bloco e workload) geram erro puro. As réplicas de `add_replicates` foram postas no bloco seguinte de propósito, o que as torna inúteis como erro puro num modelo com efeito de bloco. O CAD também tem pontos repetidos dentro do mesmo bloco gerados pela troca de Fedorov, e são esses que dão o erro puro real:

  - x1 = +1, x2 = -1, z1 = -1, z2 = -1, c = -1, P04: 2 cópias
  - x1 = -1, x2 = -1, z1 = -1, z2 = -1, c = +1, P02: 2 cópias
  - x1 = -1, x2 = +0, z1 = -1, z2 = +1, c = +1, P01: 2 cópias

## Estimabilidade e variância de predição em toda a região (X em grade 5 × 5, Z1 e Z2 em −1/0/+1, c = ±1, cada projeto)

| Modelo | p | posto | g.l. resid. | condição | VIF máx. | v/σ² máx. (região) | v/σ² máx. (Z = 0) | v/σ² máx. (Z nos extremos) |
|---|---|---|---|---|---|---|---|---|
| lin_17+blocks (Q, Y1 linear) | 20 | 20 | 44 | 7,09 | 1,62 | 0,401 | 0,272 | 0,401 |
| log_17+blocks+blockxX2 (ln Y1, D24) | 23 | 23 | 41 | 7,25 | 2,03 | 0,617 | 0,429 | 0,617 |

Erro-padrão relativo (ep/σ) das interações controle × ruído e c × ruído:

- lin_17+blocks (Q, Y1 linear): x1:z1 0,138, x1:z2 0,138, x2:z1 0,141, x2:z2 0,142, c:z1 0,127, c:z2 0,129
- log_17+blocks+blockxX2 (ln Y1, D24): x1:z1 0,157, x1:z2 0,148, x2:z1 0,142, x2:z2 0,143, c:z1 0,130, c:z2 0,132

## Achados e recomendações

- O critério D19 avaliou a variância de predição só em Z = 0 e c = 0, e c = 0 não é executável. A variância máxima nos extremos de ruído e por categoria real de c está acima; a comparação D/Ds/I precisa ser refeita nessa região antes de aprovar a matriz.
- Com bloco na identidade, restam 3 g.l. de erro puro: a falta de ajuste fica pouco testável. Replicações independentes devem ser distribuídas por região e projeto, não só no centro (seção 12, item 3).
- Posto completo não garante eventos suficientes para a regressão logística do sucesso: o delineamento das respostas contínuas e a informação para a probabilidade de sucesso são planejados separadamente (seção 12, item 5; ver simulação v1.1).
- Se C1 não produzir tratamentos distintos (seção 10), o CAD precisa ser reconstruído sem c e seus termos; a matriz antiga fica arquivada.
- Nenhuma matriz nova foi gerada nesta etapa: a revisão depende do minipiloto (níveis, replicações, compactação).
