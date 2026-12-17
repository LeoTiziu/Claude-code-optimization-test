# CHANGELOG HANDOFF — Evolução v1 → v2 → v3 → v4

## `v4_02c1_exec` (16/12/2026 — Execução completa do Passo 02-C.1 v2)
- Registrada autorização humana literal (`decisions/02C1.md`) e emenda técnica D72 (`protocol/FROZEN_02C1_v2_amend1.json`, `aa840db4...`: 1 linha funcional `local_only=True` + plumbing `amend1` + 1 teste de assinatura; `265 passed` sem LLM).
- Executados smoke GPU isolado (`smoke/02C1_v2_cuda_20261216/smoke.json`), piloto R0 (`288/288`, `gate_pilot` `8/8 OK`) e campanha completa (`864/864`, `gate_final` `8/8 OK`, perfil único CUDA FP16, `0` retries, sem fallback CPU).
- Produzidas análises primária e secundárias, sensibilidade por cluster de família (`G=12`, `ICC(1)` ANOVA por braço e nas diferenças pareadas, `DEFF`, LOFO), proxies exploratórios Fase 1, 6 figuras PNG+SVG (`G01–G06`), revisão adversarial independente (`REVISAO_ADVERSARIAL_02C1_V2.md`, `0 CRÍTICO`, todos os acionáveis remediados), `MANIFEST_02C1_V2.json` e `MORSM_AI_PASSO_02C1_V2_EVIDENCIAS.zip` (`2.654` membros verificados).
- Veredito primário congelado: **`INFERIORIDADE_FUNCIONAL_F2_VS_F0`** (`−13,43 p.p.`). **STOP obrigatório mantido antes do Passo 03.**

## `v3_escopo_v2` (16/12/2026 — Escopo MORSM-AI v2 e planejamento 02-C.1 v2)
- Consolidação do Escopo v2 (`ESCOPO_V2.md`, adendo matemático v2.0, matriz de rastreabilidade), corpus `J=72` (12 famílias), simulador auditado v2 (51 cenários), executor `step02c1_v2.py` e congelamento `FROZEN_02C1_v2.json` (`aeebdc1b...`). Preservado intacto.

## `v2_02c1` (16/12/2026 — Reajuste inicial 02-C.1 v1, J = 48)
- Corpus `J=48` (8 famílias), simulador v1 e congelamento `FROZEN_02C1.json` (`16ef1fd9...`). Preservado intacto.

## `v1` (`reports/handoff_antigravity/`, 16/12/2026 — Encerramento do Passo 02-C)
- Registro do encerramento `PASS COM RESSALVAS` do Passo 02-C (`decisions/02C.md`), errata H01–H09 e adendo matemático rev1. Preservado intacto.
