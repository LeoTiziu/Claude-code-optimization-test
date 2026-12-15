# Auditoria da telemetria (protocolo v1.1, seção 4; D27)

Fonte primária: transcript do Claude Code deduplicado por `requestId` (`telemetry.jsonl` de cada ensaio). Transcript, JSON de saída e OpenTelemetry não são somados entre si; o OTLP não foi validado em dados reais (L08).

## Verificações por ensaio

| Ensaio | Status | Eventos | IDs duplicados | Req. únicas | Sintéticos | Subagentes | Y1 (telemetria) | = usage.json | Soma por tarefa = Y1 |
|---|---|---|---|---|---|---|---|---|---|
| PILOT-03 | completed | 50 | 0 | 50 | 0 | 0 | 7.142.643 | sim | sim |
| PILOT-08 | completed | 43 | 0 | 43 | 0 | 0 | 6.366.173 | sim | sim |
| PILOT-06 | completed | 67 | 0 | 67 | 0 | 0 | 10.010.125 | sim | sim |
| PILOT-07 | failed | 12 | 0 | 12 | 0 | 0 | 1.441.829 | sim | sim |
| PILOT-01 | completed | 31 | 0 | 31 | 0 | 0 | 4.150.140 | sim | sim |
| PILOT-05 | blocked | 4 | 0 | 3 | 1 | 0 | 336.756 | sim | sim |
| PILOT-05-R1 | completed | 33 | 0 | 33 | 0 | 0 | 4.400.399 | sim | sim |
| PILOT-REF | blocked | 1 | 0 | 0 | 1 | 0 | 0 | sim | sim |
| PILOT-REF-R1 | completed | 44 | 0 | 44 | 0 | 0 | 4.175.621 | sim | sim |
| PILOT-02 | completed | 42 | 0 | 42 | 0 | 0 | 6.076.843 | sim | sim |
| PILOT-04 | completed | 37 | 0 | 37 | 0 | 0 | 5.281.092 | sim | sim |

## Componentes e custo equivalente

Custo equivalente = preço de lista da API (`config/pricing/anthropic_api_2026-12-15.json`, acesso 2026-12-15) aplicado por requisição; é hipotético e NÃO mede o uso da assinatura Pro (L03). O transcript não separa a criação de cache por TTL, então os dois regimes (todas as escritas a 5 min ou a 1 h) são limites. Tokens equivalentes = custo / US$ 2 por MTok (entrada do claude-sonnet-5-5).

| Ensaio | Entrada | Criação de cache | Leitura de cache | Saída | Leitura (% de Y1) | US$ eq. (5 min) | US$ eq. (1 h) | Tokens eq. (5 min) | Y1/tarefa correta |
|---|---|---|---|---|---|---|---|---|---|
| PILOT-03 | 120 | 133.556 | 6.962.354 | 46.613 | 97,5 | 1,50 | 1,70 | 748.248 | 714.264 |
| PILOT-08 | 106 | 136.917 | 6.170.923 | 58.227 | 96,9 | 1,54 | 1,75 | 770.933 | 636.617 |
| PILOT-06 | 154 | 150.587 | 9.789.330 | 70.054 | 97,8 | 2,06 | 2,28 | 1.028.124 | 1.001.012 |
| PILOT-07 | 24 | 71.576 | 1.364.121 | 6.108 | 94,6 | 0,38 | 0,48 | 188.240 | 1.441.829 |
| PILOT-01 | 82 | 156.462 | 3.960.684 | 32.912 | 95,4 | 1,12 | 1,35 | 558.254 | 415.014 |
| PILOT-05 | 8 | 61.786 | 270.484 | 4.478 | 80,3 | 0,23 | 0,32 | 113.155 | 336.756 |
| PILOT-05-R1 | 86 | 106.451 | 4.255.721 | 38.141 | 96,7 | 1,07 | 1,23 | 536.641 | 440.040 |
| PILOT-REF | 0 | 0 | 0 | 0 | — | 0,00 | 0,00 | 0 | — |
| PILOT-REF-R1 | 108 | 71.684 | 4.062.799 | 41.030 | 97,3 | 1,00 | 1,10 | 498.003 | 417.562 |
| PILOT-02 | 104 | 132.703 | 5.887.025 | 57.011 | 96,9 | 1,49 | 1,69 | 745.389 | 607.684 |
| PILOT-04 | 94 | 131.330 | 5.094.473 | 55.195 | 96,5 | 1,39 | 1,59 | 694.955 | 528.109 |

## Achados

- Leitura de cache entre 95,4 % e 97,8 % de Y1 nos ensaios concluídos (PDF: 95,4–97,8 %).
- Nenhum `request_id` duplicado nos arquivos deduplicados; eventos `<synthetic>` (mensagens locais do cliente, uso nulo) não contam como requisição.
- Nenhuma requisição de subagente (`isSidechain`) foi registrada no piloto; o caminho existe no parser e é coberto por teste.
- `tokens_per_correct_task` usa `tasks_correct` do avaliador v2 quando existe (D21); o v1 fica preservado em `result.json`.
- `final_response_tokens` e `plan_usage_observed`: não observados (motivo registrado em `costs.run_metrics`).
- Uma redução de Y1 não implica redução proporcional do custo equivalente: a leitura de cache custa 0,05x a entrada e a saída 5x; por isso Y1, custo equivalente e saída são reportados em paralelo, sem escolher a posteriori a métrica mais favorável.
- Calibração do pacote: razão observada/estimada ≈ 1,66 token por token estimado (3 pares, `optsim.pilot_anchors`), preliminar, não um conversor universal.
