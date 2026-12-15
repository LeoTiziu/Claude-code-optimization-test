# Auditoria de linha de base (G0), protocolo v1.1

- Commit auditado: `c496580e531aa79d794286701ae4cdf56dfaf3a7` (o PDF reporta `c496580`; HEAD curto = `c496580`).
- Gerado por `scripts/audit_v1_1.py` (determinístico, sem chamadas à IA).

## Inventário e hashes (SHA-256)

| Arquivo | SHA-256 |
|---|---|
| `DECISIONS.md` | `0ad5ca06c3303380…` |
| `PROGRESS.md` | `2e56a3fc3d29135c…` |
| `NEXT_ACTIONS.md` | `0092ece2956fcf29…` |
| `PROJECT_STATE.json` | `2671c187961b764f…` |
| `reports/environment/limitations_register.md` | `15db5118535827dd…` |
| `experiment/design/cad_phase2.csv` | `8e427cd026a72da8…` |
| `experiment/design/cad_phase2_diagnostics.json` | `35f440d7cd80347f…` |
| `reports/pilot/pilot_comparison.csv` | `5758a288db564843…` |
| `reports/simulation/optimization_recovery.md` | `b5ee9b71d7bba89f…` |
| `reports/simulation/optimization_recovery.json` | `b326d3404586b2a5…` |
| `config/authorizations/pilot.json` | `49941ffe7eb6d6c5…` |
| `config/factors.yaml` | `e903a403ad9a0ba7…` |
| `config/noise.yaml` | `a82ad6b858c118be…` |
| `config/pricing/anthropic_api_2026-12-15.json` | `7767e13b20dca749…` |
| `evaluator/MANIFEST.sha256` | `AUSENTE…` |

## Origem dos dados do piloto

| Ensaio | Projeto | Status | data_kind | Y1 | Avaliadores |
|---|---|---|---|---|---|
| PILOT-03 | P01 | completed | real | 7.142.643 | v1, v2 |
| PILOT-08 | P01 | completed | real | 6.366.173 | v1, v2 |
| PILOT-06 | P02 | completed | real | 10.010.125 | v1, v2 |
| PILOT-07 | P02 | failed | real | 1.441.829 | v1 |
| PILOT-01 | P03 | completed | real | 4.150.140 | v1, v2 |
| PILOT-05 | P03 | blocked | real | 336.756 | v1 |
| PILOT-05-R1 | P03 | completed | real | 4.400.399 | v1, v2 |
| PILOT-REF | P03 | blocked | real | 0 | v1 |
| PILOT-REF-R1 | P03 | completed | real | 4.175.621 | v1, v2 |
| PILOT-02 | P04 | completed | real | 6.076.843 | v1, v2 |
| PILOT-04 | P04 | completed | real | 5.281.092 | v1, v2 |

## Reconciliação com a seção 2 do protocolo

| Item | Reportado (PDF) | Verificado no repositório |
|---|---|---|
| Orçamento | 49,38 M / 50 M | 49.381.621 tokens em 11 tentativas; saldo 618.379 |
| Pares completos | 17,62 M vs 15,80 M, ≈ 10,33 % | 17.619.885 vs 15.797.405: 10,34 % em Y1; 0,30 % em custo equivalente (5 min) |
| P02 baixo consumo | PILOT-07 truncado em T01 | confirmado: `status = failed`, 1 tarefa correta, sem snapshot final |
| Bloqueios | PILOT-05 e PILOT-REF | confirmado: `status = blocked`; repetidos como PILOT-05-R1 e PILOT-REF-R1 |
| Tentativas não concluídas | — | 1.778.585 tokens (custo operacional preservado) |
| Avaliador | v1 → v2 corrigiu PILOT-05-R1 | confirmado; todos os snapshots concluídos reavaliados com v2 nesta etapa (v1 preservado) |
| Leitura de cache | 95,4–97,8 % | ver `telemetry_audit.md` |
| Compactação | nenhuma | confirmado: `compaction_occurred = false` em todos os ensaios |
| DOE D-ótimo | 44 pontos, 20 g.l. de erro puro | 44 tratamentos sem bloco / 61 com bloco; erro puro 20 → 3 g.l. com bloco (ver `design_review.md`) |
| Codex CLI | ausente | não reverificado (L07 segue aberto) |
| Docker | daemon parado (L06) | daemon ativo nesta sessão (`docker info` retornou 0, servidor 29.9.3); isolamento ainda não implementado |

## Pares completos (dados brutos)

| Projeto | Baseline | Candidato | Y1 baseline | Y1 candidato | Economia (%) |
|---|---|---|---|---|---|
| P01 | PILOT-03 | PILOT-08 | 7.142.643 | 6.366.173 | 10,87 |
| P03 | PILOT-05-R1 | PILOT-01 | 4.400.399 | 4.150.140 | 5,69 |
| P04 | PILOT-02 | PILOT-04 | 6.076.843 | 5.281.092 | 13,09 |

A economia agregada é descritiva: n = 1 por condição, X1 e X2 mudaram juntos, e o P02 está incompleto. Não é significativa, robusta nem atribuível a um fator isolado. Selecionar só os ensaios bem-sucedidos para estimar a eficiência de uma política está vedado.

## Testes iniciais e finais

```
﻿Antes das mudanças (2026-12-15): 127 passed in 138.37s; validate_benchmarks 8/8 PASS, exit 0
Depois das mudanças (2026-12-15):
pytest -q:
........................................................................ [ 96%]
.....                                                                    [100%]
149 passed in 132.60s (0:02:12)
exit=0
validate_benchmarks.py:
accesscontrol    n=40 crit=5 refQ=100.0 starterQ=0.0 ret=True mutants_killed=5/5 PASS
dataanalyzer     n=40 crit=5 refQ=100.0 starterQ=0.0 ret=True mutants_killed=4/4 PASS
loganalyzer      n=40 crit=4 refQ=100.0 starterQ=0.0 ret=True mutants_killed=5/5 PASS
ordermanager     n=40 crit=4 refQ=100.0 starterQ=0.0 ret=True mutants_killed=4/4 PASS
routeoptimizer   n=40 crit=4 refQ=100.0 starterQ=0.0 ret=True mutants_killed=4/4 PASS
schedulemanager  n=40 crit=5 refQ=100.0 starterQ=0.0 ret=True mutants_killed=4/4 PASS
stockmanager     n=40 crit=4 refQ=100.0 starterQ=0.0 ret=True mutants_killed=3/3 PASS
taskmanager      n=40 crit=4 refQ=100.0 starterQ=0.0 ret=True mutants_killed=4/4 PASS
exit=0
```
