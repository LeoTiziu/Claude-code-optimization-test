# Teste da otimização robusta com respostas simuladas (D23)

**Dados simulados (data_class = simulated). Nada aqui é resultado experimental.** A verdade dos tokens foi extrapolada de 8 ensaios do piloto (n = 1 por configuração) e a verdade da qualidade é hipotética.

## Níveis recalibrados

| Fator | Antes (2026-12-14) | Agora (D23) |
|---|---|---|
| X1 (tokens estimados) | 2000 / 6000 / 10000 | 1000 / 2000 / 3000 |
| Z1 (tokens estimados) | 5000 / 25000 / 45000 | 5000 / 15000 / 25000 |
| X2 (turnos) | 6 / 12 / 18 | sem mudança |
| Z2 (fração irrelevante) | 0.0 / 0.25 / 0.5 | sem mudança |

O delineamento codificado (64 corridas, critério D, D19) não muda; só a tradução para unidades naturais.

## Âncoras do piloto

- gamma = 1,663 tokens no contexto por token estimado do pacote (pares: Z (PILOT-05-R1 - PILOT-REF-R1) = 1,670; X1 (PILOT-08 - PILOT-03) = 1,660; X1 (PILOT-04 - PILOT-02) = 1,659).
- r(X2 = 12) = 0,893 requisições relativas ao convencional (pares: P01 0,860; P03 0,939; P04 0,881).
- Por projeto (ensaio convencional): P01 R = 50, A = 101,3 mil tokens/requisição; P02 R = 67, A = 107,8 mil tokens/requisição; P03 R = 33, A = 91,7 mil tokens/requisição; P04 R = 42, A = 103,2 mil tokens/requisição.

## Custo previsto da campanha de modelagem (64 corridas)

| Níveis | Total (M tokens) | Média por corrida (M) | Máximo por corrida (M) |
|---|---|---|---|
| antes | 418,6 | 6,54 | 12,91 |
| D23 | 356,9 | 5,58 | 10,23 |

Extrapolação do modelo de custo, não medição. A redução dos níveis encolhe o pacote, mas o contexto-base por requisição (A, ~92–108 mil tokens) domina o consumo.

## Monte Carlo

Ótimo verdadeiro (grade 41 x 41, c = ±1): x1 = -1,00 (1000 tokens), x2 = 0,45 (14,7 turnos), J = 6,44 M tokens.

| CV do resíduo de Y1 | Variante | Ótimo estimado viável na verdade | P(Q ≥ 95) verdadeira, mediana (p10) | Arrependimento entre os viáveis, mediana (p90) | x2 escolhido, mediana | x1 escolhido, mediana |
|---|---|---|---|---|---|---|
| 5 % | plug-in | 24 % | 0,929 (0,859) | 2,3 % (4,9 %) | 0,30 | -0,20 |
| 5 % | margem de incerteza dos coeficientes | 32 % | 0,940 (0,859) | 2,3 % (5,3 %) | 0,35 | -0,15 |
| 5 % | modelos reduzidos | 36 % | 0,940 (0,868) | 1,7 % (4,1 %) | 0,35 | -1,00 |
| 10 % | plug-in | 34 % | 0,940 (0,859) | 2,3 % (5,8 %) | 0,35 | -0,15 |
| 10 % | margem de incerteza dos coeficientes | 42 % | 0,950 (0,881) | 2,8 % (6,2 %) | 0,40 | -0,15 |
| 10 % | modelos reduzidos | 38 % | 0,940 (0,881) | 2,0 % (4,5 %) | 0,35 | -1,00 |

500 réplicas por linha; semente 20261215. R² de predição médio: CV 5 %: Y1 0,939, Q 0,792; CV 10 %: Y1 0,850, Q 0,792.

## Coeficientes de Y1 (M tokens por unidade codificada, CV 5 %)

| Termo | Verdadeiro (média dos projetos) | Ajuste sem ruído no CAD | Média estimada | DP |
|---|---|---|---|---|
| x1 | 0,071 | 0,088 | 0,090 | 0,040 |
| x2 | 0,668 | 0,664 | 0,663 | 0,041 |
| z1 | 0,713 | 0,715 | 0,716 | 0,039 |
| z2 | -0,000 | 0,024 | 0,024 | 0,040 |
| x1:x2 | 0,009 | -0,080 | -0,078 | 0,045 |
| x2:z1 | 0,085 | 0,069 | 0,070 | 0,042 |
| x1:z1 | 0,000 | -0,069 | -0,068 | 0,041 |
| x2^2 | 0,000 | -0,008 | -0,008 | 0,094 |
| c | 0,000 | 0,024 | 0,025 | 0,037 |

A diferença entre a coluna verdadeira e o ajuste sem ruído é viés de especificação: o efeito de X2 e dos pacotes escala com o número de requisições de cada projeto (interações bloco x fator), termos fora do modelo de 17 coeficientes.

