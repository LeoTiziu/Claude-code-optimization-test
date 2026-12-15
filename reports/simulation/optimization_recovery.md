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

Modelos de Y1: **linear 17** = 17 coeficientes + blocos (antes); **ln + bloco × X2** = ln(Y1) + blocos + bloco × X2 (D24), com média e variância por Z calculadas na escala original pela média dos projetos. Q fica no modelo de 17 coeficientes + blocos.

| CV do resíduo de Y1 | Modelo de Y1 | Estratégia para Q | Ótimo estimado viável na verdade | P(Q ≥ 95) verdadeira, mediana (p10) | Arrependimento entre os viáveis, mediana (p90) | Erro de previsão de J no ponto escolhido, mediana (p10; p90) | x2 escolhido, mediana | x1 escolhido, mediana | R² de predição de Y1 |
|---|---|---|---|---|---|---|---|---|---|
| 5 % | linear 17 | plug-in | 24 % | 0,929 (0,859) | 2,3 % (4,9 %) | -1,4 % (-4,3 %; 1,4 %) | 0,30 | -0,20 | 0,939 |
| 5 % | linear 17 | margem de incerteza dos coeficientes | 32 % | 0,940 (0,859) | 2,3 % (5,3 %) | -1,4 % (-4,3 %; 1,3 %) | 0,35 | -0,15 | 0,939 |
| 5 % | linear 17 | modelos reduzidos | 36 % (só 99,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,868) | 1,7 % (4,1 %) | -0,4 % (-3,2 %; 1,6 %) | 0,35 | -1,00 | 0,939 |
| 5 % | linear 17 | elipse de Bonferroni 95 % (Y1 e Q) | 100 % (só 1,0 % das réplicas tiveram ponto viável estimado) | 0,981 (0,981) | 5,6 % (6,1 %) | 14,2 % (8,9 %; 15,1 %) | 0,75 | -0,80 | 0,938 |
| 5 % | ln + bloco × X2 | plug-in | 24 % | 0,929 (0,859) | 1,6 % (3,5 %) | -1,3 % (-3,6 %; 1,2 %) | 0,30 | -0,75 | 0,967 |
| 5 % | ln + bloco × X2 | margem de incerteza dos coeficientes | 32 % | 0,940 (0,859) | 1,7 % (3,8 %) | -1,3 % (-3,6 %; 1,2 %) | 0,35 | -0,75 | 0,967 |
| 5 % | ln + bloco × X2 | modelos reduzidos | 37 % (só 99,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,881) | 1,2 % (3,5 %) | -0,7 % (-3,0 %; 1,4 %) | 0,35 | -1,00 | 0,967 |
| 5 % | ln + bloco × X2 | elipse de Bonferroni 95 % (Y1 e Q) | 100 % (só 1,0 % das réplicas tiveram ponto viável estimado) | 0,981 (0,981) | 5,6 % (6,1 %) | 20,8 % (15,3 %; 23,3 %) | 0,75 | -0,65 | 0,968 |
| 10 % | linear 17 | plug-in | 34 % | 0,940 (0,859) | 2,3 % (5,8 %) | -3,6 % (-8,0 %; 1,5 %) | 0,35 | -0,15 | 0,850 |
| 10 % | linear 17 | margem de incerteza dos coeficientes | 42 % | 0,950 (0,881) | 2,8 % (6,2 %) | -3,5 % (-8,1 %; 1,5 %) | 0,40 | -0,15 | 0,850 |
| 10 % | linear 17 | modelos reduzidos | 38 % (só 99,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,881) | 2,0 % (4,5 %) | -0,9 % (-5,3 %; 2,5 %) | 0,35 | -1,00 | 0,850 |
| 10 % | linear 17 | elipse de Bonferroni 95 % (Y1 e Q) | 100 % (só 1,0 % das réplicas tiveram ponto viável estimado) | 0,981 (0,981) | 5,6 % (6,1 %) | 21,8 % (13,2 %; 24,6 %) | 0,75 | -0,75 | 0,851 |
| 10 % | ln + bloco × X2 | plug-in | 35 % | 0,929 (0,859) | 2,3 % (5,8 %) | -3,5 % (-8,1 %; 1,4 %) | 0,30 | -0,50 | 0,873 |
| 10 % | ln + bloco × X2 | margem de incerteza dos coeficientes | 42 % | 0,940 (0,881) | 2,3 % (6,4 %) | -3,7 % (-8,0 %; 1,3 %) | 0,35 | -0,55 | 0,873 |
| 10 % | ln + bloco × X2 | modelos reduzidos | 38 % (só 99,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,881) | 1,7 % (4,0 %) | -0,9 % (-5,5 %; 2,4 %) | 0,35 | -1,00 | 0,873 |
| 10 % | ln + bloco × X2 | elipse de Bonferroni 95 % (Y1 e Q) | 100 % (só 1,0 % das réplicas tiveram ponto viável estimado) | 0,981 (0,981) | 5,6 % (6,1 %) | 47,2 % (33,1 %; 53,2 %) | 0,75 | -0,65 | 0,875 |

500 réplicas por linha; semente 20261215. R² de predição médio de Q: CV 5 %: 0,792; CV 10 %: 0,792. R² do ajuste sem ruído no CAD: linear 17 = 0,9867; ln + bloco × X2 = 0,9997.

## Coeficientes de Y1 no modelo linear 17 (M tokens por unidade codificada, CV 5 %)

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

A diferença entre a coluna verdadeira e o ajuste sem ruído é viés de especificação: o efeito de X2 e dos pacotes escala com o número de requisições de cada projeto (interações bloco x fator), termos fora do modelo de 17 coeficientes. O modelo ln + bloco × X2 (D24) representa esse efeito multiplicativo.

## Restrição esférica x'x ≤ ρ² (D25)

Mesma restrição imposta à verdade e à estimativa; modelo de Y1 ln + bloco × X2; CV 5 %. O arrependimento é medido contra o ótimo verdadeiro no quadrado do CAD (o que a restrição custa ou ganha).

| ρ | Ótimo verdadeiro na região (x1; x2; J, M tokens) | Estratégia para Q | Ótimo estimado viável na verdade | P(Q ≥ 95) verdadeira, mediana (p10) | Arrependimento vs quadrado entre os viáveis, mediana (p90) | x1 escolhido, mediana |
|---|---|---|---|---|---|---|
| quadrado | -1,00; 0,45; 6,440 | plug-in | 24 % | 0,929 (0,859) | 1,6 % (3,5 %) | -0,75 |
| quadrado | -1,00; 0,45; 6,440 | margem de incerteza dos coeficientes | 32 % | 0,940 (0,859) | 1,7 % (3,8 %) | -0,75 |
| quadrado | -1,00; 0,45; 6,440 | modelos reduzidos | 37 % (só 99,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,881) | 1,2 % (3,5 %) | -1,00 |
| quadrado | -1,00; 0,45; 6,440 | elipse de Bonferroni 95 % (Y1 e Q) | 100 % (só 1,0 % das réplicas tiveram ponto viável estimado) | 0,981 (0,981) | 5,6 % (6,1 %) | -0,65 |
| 1,0 | -0,85; 0,45; 6,452 | plug-in | 24 % (só 98,4 % das réplicas tiveram ponto viável estimado) | 0,929 (0,859) | 1,5 % (4,0 %) | -0,60 |
| 1,0 | -0,85; 0,45; 6,452 | margem de incerteza dos coeficientes | 30 % (só 97,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,859) | 1,9 % (3,8 %) | -0,65 |
| 1,0 | -0,85; 0,45; 6,452 | modelos reduzidos | 37 % (só 98,8 % das réplicas tiveram ponto viável estimado) | 0,940 (0,881) | 1,4 % (3,8 %) | -0,90 |
| 1,1 | -1,00; 0,45; 6,440 | plug-in | 23 % (só 99,8 % das réplicas tiveram ponto viável estimado) | 0,929 (0,859) | 1,4 % (3,8 %) | -0,70 |
| 1,1 | -1,00; 0,45; 6,440 | margem de incerteza dos coeficientes | 30 % (só 99,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,859) | 1,6 % (3,8 %) | -0,70 |
| 1,1 | -1,00; 0,45; 6,440 | modelos reduzidos | 36 % (só 99,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,881) | 1,3 % (3,6 %) | -1,00 |
| 1,1 | -1,00; 0,45; 6,440 | elipse de Bonferroni 95 % (Y1 e Q) | 100 % (só 0,4 % das réplicas tiveram ponto viável estimado) | 0,983 (0,982) | 5,9 % (6,1 %) | 0,12 |
| 1,2 | -1,00; 0,45; 6,440 | plug-in | 24 % (só 99,8 % das réplicas tiveram ponto viável estimado) | 0,929 (0,859) | 1,5 % (3,4 %) | -0,75 |
| 1,2 | -1,00; 0,45; 6,440 | margem de incerteza dos coeficientes | 32 % (só 99,8 % das réplicas tiveram ponto viável estimado) | 0,940 (0,859) | 1,7 % (3,6 %) | -0,75 |
| 1,2 | -1,00; 0,45; 6,440 | modelos reduzidos | 36 % (só 99,0 % das réplicas tiveram ponto viável estimado) | 0,940 (0,881) | 1,2 % (3,5 %) | -1,00 |
| 1,2 | -1,00; 0,45; 6,440 | elipse de Bonferroni 95 % (Y1 e Q) | 100 % (só 0,8 % das réplicas tiveram ponto viável estimado) | 0,982 (0,981) | 5,5 % (6,0 %) | 0,08 |

A violação da restrição de qualidade (L20) acontece ao longo de x2, na fronteira de Q, dentro da esfera; a esfera só corta o canto de x1. Por isso a restrição esférica não corrige L20 e, com ρ = 1, ainda exclui o ótimo verdadeiro.

## Elipse de confiança de Bonferroni de 95 % (D26)

Confiança conjunta de 95 % nas duas respostas (Y1 e Q), 97,5 % em cada (Bonferroni). Em cada resposta, o pior caso dentro do elipsoide de confiança dos coeficientes, (b − β)ᵀ(XᵀX)(b − β) ≤ p s² F(0,975; p, gl), é x'b ∓ k·ep(x'b) com k = √(p F): limite inferior de μQ na restrição de qualidade e limite superior de Y1 no objetivo (no modelo ln, limite superior de η em cada ponto, conservador).

- Raio com 64 corridas: k = 6,38 para Q (p = 20, gl = 44) e k = 6,80 para ln(Y1) (p = 23, gl = 41).
- Resultado (500 réplicas por CV, os dois modelos de Y1): 99 % das réplicas não têm nenhum ponto viável; nas demais (1 %), o ponto escolhido é viável na verdade, mas mais caro (tabela do Monte Carlo). Melhor limite inferior de Q alcançável na grade (μQ no pior caso − z₀,₉₅ σQ), mediana (p10; p90): CV 5 %: 92,6 (91,5; 93,9); CV 10 %: 92,6 (91,5; 93,9). Na verdade (hipotética), o melhor valor possível é 96,14: sobra só 1,14 ponto para a incerteza dos coeficientes.
- Seriam necessárias 11 réplicas do CAD (704 corridas; k = 5,88) para que algum ponto ficasse viável, e só perto de x2 = 0,95 (σ de Q conhecido, igual à verdade hipotética).

A elipse garante a restrição para todos os coeficientes compatíveis com os dados, mas com 20 coeficientes o elipsoide é largo demais para o orçamento de 64 corridas: com o CAD atual, a regra quase nunca tem ponto viável.

