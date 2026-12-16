# MORSM-AI — Registro de Tarefas v3 (`reports/handoff_antigravity_v3_escopo_v2/TASK_LEDGER.md`)

**Data-base:** 16/12/2026

| ID | Tarefa | Status | Autorização | Evidência / Caminho Canônico | Dependência | Próxima Ação |
|---|---|---|---|---|---|---|
| T01 | Verificar integridade inicial, `FROZEN_02C1.json` e 258 testes sem LLM | **DONE** | `decisions/ESCOPO_V2.md` | `FROZEN_02C1` MATCH; `258 passed` (30,50 s) | — | Concluída |
| T02 | Registrar decisão literal de escopo v2, referencial aditivo v2.0 e matriz de rastreabilidade | **DONE** | `decisions/ESCOPO_V2.md` | `decisions/ESCOPO_V2.md`, `MORSM_AI_REFERENCIAL_MATEMATICO_v2_0_ADENDO_ESCOPO.md`, `MATRIZ_RASTREABILIDADE_V2.csv`, D67 | T01 | Concluída |
| T03 | Auditar e revisar simulador de poder (`step02c1_power_v2.py`, calibração marginal + MCSE + cobertura + orçamento) | **DONE** | `decisions/ESCOPO_V2.md` | `runs/planning_02C1_v2_cpu/` (51 cenários, P01–P03 PNG+SVG, `audit_v1_attenuation.csv`, `budget_scenarios_v2.csv`) | T02 | Concluída |
| T04 | Ampliar corpus genuinamente para `J = 72` (12 famílias × 6 defeitos) + 12 dev separados | **DONE** | `decisions/ESCOPO_V2.md` | `build_corpus_02c1_v2.py`, `data/corpus_02C1_v2*.json` (0% sobreposição 02-C) | T03 | Concluída |
| T05 | Finalizar executor completo `step02c1_v2.py` (loop `engine.Backend`, retries, fallback CPU), `step02c1_report_v2.py` e testes com mocks (`tests/test_step02c1_v2.py`) | **DONE** | `decisions/ESCOPO_V2.md` | **264 passed, 0 failed** nas 8 suítes (0 warnings nos 30 testes 02-C.1) | T04 | Concluída |
| T06 | Congelar `PROTOCOL_02C1_v2.md` + `protocol/FROZEN_02C1_v2.json` e redigir Gate v2, `DESENHO_PRELIMINAR_03_v2.md` e relatório consolidado | **DONE** | `decisions/ESCOPO_V2.md` | `FROZEN_02C1_v2.json` (`aeebdc1b...`), `MORSM_AI_GATE_ENTRADA_02C1_v2.md`, `DESENHO_PRELIMINAR_03_v2.md`, `MORSM_AI_RELATORIO_ESCOPO_V2_E_PLANEJAMENTO_02C1.md` | T05 | Concluída |
| T07 | Criar handoff versionado v3 e preservar tudo em commit Git local seletivo (sem push) | **DONE** | `decisions/02C.md` + `ESCOPO_V2.md` | `reports/handoff_antigravity_v3_escopo_v2/` + commit local v2 | T06 | Apresentar e aplicar **STOP** |
| T08 | Aprovação humana do Gate 02-C.1 v2 e registro em `MORSM_AI_LOCAL/decisions/02C1.md` | **BLOCKED** | **Exige nova decisão humana** | Ver §5 de `MORSM_AI_LOCAL/MORSM_AI_GATE_ENTRADA_02C1_v2.md` | T07 | Aguardar responsável |
| T09 | Execução controlada do Passo 02-C.1 v2 (`smoke → piloto R0 (288) → gate → campanha (864) → gate final → análise → revisão adversarial → STOP`) | **BLOCKED** | **PROIBIDO sem `decisions/02C1.md`** | Travado programaticamente em `step02c1_v2.py` | T08 | Aguardar aprovação |
| T10 | Finalização/congelamento do Passo 03 (RSM), Subestudo opcional 03-R e etapas 04–10 | **BLOCKED** | **PROIBIDO até conclusão do 02-C.1** | Ver §4 de `MORSM_AI_LOCAL/DESENHO_PRELIMINAR_03_v2.md` | T09 | Manter bloqueado |
