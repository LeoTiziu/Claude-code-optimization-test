# Relatório de validação do controle de risco (L20), simulação v1.1

**Classe de dado: simulated.** Protocolo registrado antes da execução: `simulation_protocol_v1_1.md` (D30).
Execução: 500 réplicas por cenário e CV; margem m = 0.200 (calibração em S1 e S3, 200 réplicas cada, sementes separadas; 400 ajustes estimáveis; status: target_not_reached_with_nonempty_declarations: margem = fim da grade (abstenção)); tempo 262 s.

## Verdades (domínio executável de 78 candidatos)

| Cenário | p_s verdadeira (mín.–máx.) | candidatos viáveis | ótimo verdadeiro (X1, X2 turnos, c) | J* (M tokens) |
|---|---|---|---|---|
| S1 | 0.761–0.972 | 30 | (+1, 13, -1) | 7.644 |
| S2 | 0.989–0.997 | 78 | (-1, 6, -1) | 6.444 |
| S3 | 0.402–0.972 | 20 | (-1, 16, -1) | 7.898 |
| S4 | 0.665–0.977 | 26 | (+1, 12, +1) | 7.629 |
| S5 | 0.760–0.965 | 28 | (+1, 13, -1) | 7.529 |
| S6 | 0.683–0.913 | 0 | nenhum (região inviável) | — |

## Resultados, CV dos tokens = 5 %

Denominador: réplicas totais (n = 500), salvo a coluna 'viáveis entre declaradas'.

| Cenário | Procedimento | declara solução (%) | viáveis entre declaradas (%) | solução viável (%) | solução falsa (%) | nenhuma (%) | arrependimento mediano (%) |
|---|---|---|---|---|---|---|---|
| S1 | plug_in | 94,2 | 20,8 | 19,6 | 74,6 | 5,8 | 3,33 |
| S1 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S1 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S1 | plug_in+confirmation | 16,8 | 47,6 | 8,0 | 8,8 | 83,2 | 3,00 |
| S1 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S1 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S2 | plug_in | 29,6 | 100,0 | 29,6 | 0,0 | 70,4 | 0,00 |
| S2 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S2 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S2 | plug_in+confirmation | 77,0 | 100,0 | 77,0 | 0,0 | 23,0 | 0,00 |
| S2 | band+confirmation | 53,6 | 100,0 | 53,6 | 0,0 | 46,4 | 0,00 |
| S2 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S3 | plug_in | 88,2 | 40,4 | 35,6 | 52,6 | 11,8 | 2,44 |
| S3 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S3 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S3 | plug_in+confirmation | 20,8 | 66,3 | 13,8 | 7,0 | 79,2 | 3,08 |
| S3 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S3 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S4 | plug_in | 93,8 | 30,7 | 28,8 | 65,0 | 6,2 | 4,94 |
| S4 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S4 | simultaneous_band | 0,2 | 100,0 | 0,2 | 0,0 | 99,8 | 8,23 |
| S4 | plug_in+confirmation | 19,8 | 63,6 | 12,6 | 7,2 | 80,2 | 6,16 |
| S4 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S4 | sequential_band | 0,2 | 100,0 | 0,2 | 0,0 | 99,8 | 12,38 |
| S5 | plug_in | 91,0 | 17,4 | 15,8 | 75,2 | 9,0 | 4,22 |
| S5 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S5 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S5 | plug_in+confirmation | 14,6 | 49,3 | 7,2 | 7,4 | 85,4 | 6,18 |
| S5 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S5 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S6 | plug_in | 50,4 | 0,0 | 0,0 | 50,4 | 49,6 | — |
| S6 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S6 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S6 | plug_in+confirmation | 2,0 | 0,0 | 0,0 | 2,0 | 98,0 | — |
| S6 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S6 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |

Diagnóstico do modelo de sucesso e cobertura da banda:

| Cenário | réplicas sem falha nas 64 corridas (%) | status do ajuste logístico | cobertura simultânea da banda (nominal 95 %) |
|---|---|---|---|
| S1 | 0,0 | {'low_information': 146, 'separation': 321, 'ok': 33} | 99,8 (n = 500) |
| S2 | 70,4 | {'not_estimable': 352, 'separation': 148} | 100,0 (n = 148) |
| S3 | 0,0 | {'separation': 287, 'ok': 213} | 99,8 (n = 500) |
| S4 | 0,0 | {'separation': 323, 'ok': 35, 'low_information': 142} | 99,4 (n = 500) |
| S5 | 0,0 | {'separation': 321, 'low_information': 137, 'ok': 42} | 99,2 (n = 500) |
| S6 | 0,0 | {'ok': 311, 'low_information': 94, 'separation': 95} | 98,2 (n = 500) |

## Resultados, CV dos tokens = 10 %

Denominador: réplicas totais (n = 500), salvo a coluna 'viáveis entre declaradas'.

| Cenário | Procedimento | declara solução (%) | viáveis entre declaradas (%) | solução viável (%) | solução falsa (%) | nenhuma (%) | arrependimento mediano (%) |
|---|---|---|---|---|---|---|---|
| S1 | plug_in | 92,4 | 25,3 | 23,4 | 69,0 | 7,6 | 3,32 |
| S1 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S1 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S1 | plug_in+confirmation | 15,2 | 55,3 | 8,4 | 6,8 | 84,8 | 5,23 |
| S1 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S1 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S2 | plug_in | 39,2 | 100,0 | 39,2 | 0,0 | 60,8 | 1,22 |
| S2 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S2 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S2 | plug_in+confirmation | 80,2 | 100,0 | 80,2 | 0,0 | 19,8 | 1,22 |
| S2 | band+confirmation | 49,2 | 100,0 | 49,2 | 0,0 | 50,8 | 1,22 |
| S2 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S3 | plug_in | 83,8 | 43,7 | 36,6 | 47,2 | 16,2 | 2,44 |
| S3 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S3 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S3 | plug_in+confirmation | 22,8 | 68,4 | 15,6 | 7,2 | 77,2 | 3,08 |
| S3 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S3 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S4 | plug_in | 93,0 | 34,4 | 32,0 | 61,0 | 7,0 | 4,44 |
| S4 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S4 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S4 | plug_in+confirmation | 20,0 | 68,0 | 13,6 | 6,4 | 80,0 | 5,98 |
| S4 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S4 | sequential_band | 0,2 | 100,0 | 0,2 | 0,0 | 99,8 | 11,30 |
| S5 | plug_in | 90,6 | 20,3 | 18,4 | 72,2 | 9,4 | 5,85 |
| S5 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S5 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S5 | plug_in+confirmation | 13,6 | 48,5 | 6,6 | 7,0 | 86,4 | 7,80 |
| S5 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S5 | sequential_band | 0,2 | 100,0 | 0,2 | 0,0 | 99,8 | 9,74 |
| S6 | plug_in | 50,8 | 0,0 | 0,0 | 50,8 | 49,2 | — |
| S6 | calibrated_margin | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S6 | simultaneous_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S6 | plug_in+confirmation | 2,8 | 0,0 | 0,0 | 2,8 | 97,2 | — |
| S6 | band+confirmation | 0,0 | — | 0,0 | 0,0 | 100,0 | — |
| S6 | sequential_band | 0,0 | — | 0,0 | 0,0 | 100,0 | — |

Diagnóstico do modelo de sucesso e cobertura da banda:

| Cenário | réplicas sem falha nas 64 corridas (%) | status do ajuste logístico | cobertura simultânea da banda (nominal 95 %) |
|---|---|---|---|
| S1 | 0,0 | {'separation': 327, 'low_information': 129, 'ok': 44} | 99,8 (n = 500) |
| S2 | 60,8 | {'separation': 196, 'not_estimable': 304} | 100,0 (n = 196) |
| S3 | 0,0 | {'ok': 240, 'separation': 260} | 99,6 (n = 500) |
| S4 | 0,2 | {'separation': 353, 'low_information': 123, 'ok': 23, 'not_estimable': 1} | 99,8 (n = 499) |
| S5 | 0,0 | {'separation': 322, 'low_information': 142, 'ok': 36} | 99,8 (n = 500) |
| S6 | 0,0 | {'ok': 310, 'low_information': 89, 'separation': 101} | 98,6 (n = 500) |

## Critérios pré-registrados

| Procedimento | C1 (falsas ≤ 10 % em S1–S5) | C2 (falsas ≤ 5 % em S6) | Classificação |
|---|---|---|---|
| plug_in | não | não | does_not_meet_C1_C2|conservative_abstinent |
| calibrated_margin | sim | sim | mitigates_L20_in_simulation|conservative_abstinent |
| simultaneous_band | sim | sim | mitigates_L20_in_simulation|conservative_abstinent |
| plug_in+confirmation | sim | sim | mitigates_L20_in_simulation|conservative_abstinent |
| band+confirmation | sim | sim | mitigates_L20_in_simulation|conservative_abstinent |
| sequential_band | sim | sim | mitigates_L20_in_simulation|conservative_abstinent |

## S0: regressão da simulação original

Reexecução com 500 réplicas (CV 5 %) idêntica ao arquivo de D23–D26: **sim**. Os números de S0 continuam valendo apenas para a qualidade normal contínua hipotética; elipse e esfera ficam como comparadores históricos.

## Parecer sobre a L20

Plug-in: solução falsa em 47,2–75,2 % das réplicas em S1, S3–S5 e 50,4–50,8 % em S6. A L20 se reproduz com a qualidade discreta e o modelo de sucesso. Margem calibrada: nenhuma margem atingiu o alvo com declarações não vazias na calibração (m = 0,04: 25,3 % de falsas entre as declaradas; a partir de m = 0,05 nenhuma declaração); pela regra registrada, a margem foi para o fim da grade (m = 0,2), o que equivale a abstenção total. Banda simultânea (64 corridas) e ampliação sequencial (88): quase sempre se abstêm (solução viável em 0,0–0,2 %), com cobertura simultânea acima da nominal: a banda é conservadora. Plug-in + confirmação (24 corridas novas, 0 falhas): solução falsa em 6,4–8,8 % (S1, S3–S5) e 2,0–2,8 % (S6); solução viável em 6,6–15,6 % quando a fronteira está perto de p_min e 77,0–80,2 % em S2 (folga ampla). Atendem C1 e C2: calibrated_margin, simultaneous_band, plug_in+confirmation, band+confirmation, sequential_band; todos são classificados como conservadores/abstinentes (C3). Conclusão: em simulação, o risco de solução falsa só fica controlado pela confirmação independente ou pela abstenção; com 64 (+24) corridas e a verdadeira fronteira perto de p_min = 0,95, o procedimento raramente entrega um candidato validado. A L20 passa a 'mitigada em simulação ao custo de alta abstenção; validação empírica pendente'. Isso não é validação empírica: vale para as verdades S1–S6, a população dos 4 projetos A, a distribuição de referência dos ruídos e CV de 5 % e 10 %. Decisões que cabem ao usuário antes da fase confirmatória: aceitar a taxa de abstenção, aumentar a informação perto da fronteira (mais corridas ou workloads com falhas observáveis) ou rever p_min, sempre antes de ver dados confirmatórios.

Figura: `simulation/F09_l20_outcomes.png` (CV 5 %; barras empilhadas: solução viável, solução falsa, nenhuma solução; linha tracejada em 10 %).
