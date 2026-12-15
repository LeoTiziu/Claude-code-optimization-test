# Proposta de minipiloto complementar (protocolo v1.1, seção 13): para decisão do usuário

**Nada aqui está autorizado.** Cada bloco precisa de autorização escrita própria em `config/authorizations/<fase>.json` com `"authorized": true`. O saldo da autorização atual do piloto é de **618.379 tokens** (50.000.000 − 49.381.621), e nenhum bloco cabe nele.

Estimativas a partir dos 7 ensaios concluídos do desenho comparativo (média de 6,20 M tokens por ensaio, faixa de 4,15 a 10,01 M), em `budget_projection.csv`. Custo equivalente de API é hipotético (preço de lista; a assinatura Pro não é cobrada por token) e aparece só para comparação.

| Bloco | Ensaios | Objetivo científico | Tokens (ponto; faixa) | US$ eq. (5 min / 1 h) | Base da estimativa |
|---|---:|---|---|---|---|
| B1 | 1 | Completar P02 baixo consumo; PILOT-07 fica preservado como tentativa truncada (executor anterior a D22) | 9,02 M; 8,70–9,44 M | 2,11 / 2,41 | PILOT-06 × razão baixo/convencional dos 3 pares |
| B2 | 6 | Replicar centro e região informativa em 2 benchmarks A (estimar o CV real, hoje hipotético) | 37,2 M; 24,9–60,1 M | 8,71 / 9,93 | média e extremos por ensaio |
| B3 | 4 | Turnos restritivos (X2 = 6) para tornar falhas observáveis (L23) | 21,6 M; 8,3–40,0 M | 5,05 / 5,75 | X2 = 6 nunca observado: extrapolação de faixa larga |
| B4 | 4 | Compactação: A (padrão) vs B (nativa antecipada) ou A vs C (reinício com resumo externo) | não estimável; ≥ 16,6 M | — | exige histórico legítimo acima do limiar de compactação (L02) |
| B5 | 4 | Resposta final concisa vs convencional (objetivo original ainda não testado) | 24,8 M; 16,6–40,0 M | 5,81 / 6,62 | como B2 |
| Total | 19 | plano exploratório candidato, não análise de potência | 92,6 M sem B4; ≥ 109 M com o limite inferior de B4 | | |

Referência: a campanha de 64 corridas com o consumo observado por ensaio daria cerca de 397 M tokens (faixa 266–641 M), acima dos 356,9 M simulados no relatório anterior.

## Antes de pedir autorização de cada bloco (pendente)

- Matriz exata (projeto, X1, X2, c, Z1, Z2), pareamento, número de tarefas e critério de parada.
- Teto por ensaio e por projeto (`max_tokens_per_trial_by_project`, D22) e reserva de segurança: o corte é entre tarefas, e a última tarefa pode ultrapassar o teto.
- B4: confirmar na CLI instalada quais mecanismos de compactação são controláveis e observáveis; se só A vs C for viável, a política C recebe outro nome e modelo (não é compactação nativa).
- B3: extensões de manutenção dos benchmarks A (seção 6.1) ainda não foram criadas; sem elas, mesmo X2 = 6 pode não produzir falhas.
- Isolamento (G1) não aprovado: qualquer bloco rodaria como calibração exploratória no host.

## Ordem sugerida

B1 (menor e fecha o par P02) → B3 (informação sobre falhas, que decide se há modelo de sucesso) → B2 → B5 → B4. Os resultados decidem se a campanha de 64, um plano menor ou uma ampliação sequencial se justifica. O holdout (P05–P08) não é tocado.
