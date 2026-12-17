# TASK LEDGER — Passo 02-C.1 v2 (Instruções 1–12 da Autorização Humana)

| # | Instrução Obrigatória da Autorização | Estado | Evidência / Observação |
| --- | --- | --- | --- |
| 1 | Registrar literalmente autorização em `decisions/02C1.md` | **CONCLUÍDA** | `MORSM_AI_LOCAL/decisions/02C1.md` (`5de3fa28...`), incluindo aprovação literal (`sim`) da emenda técnica D72 |
| 2 | Conferir hashes, seção 5 do gate, orçamento, premissas amostrais, separação ocultos e Git (`HEAD`) | **CONCLUÍDA** | Commit `af08b9f06ca6b3d0a95d904919bf8471044def48`; todos os hashes verificados; D72 congelada em `FROZEN_02C1_v2_amend1.json` (`aa840db4...`) preservando `aeebdc1b...` |
| 3 | Confirmar tratamento estatístico pareado por caso e dependência intra-família | **CONCLUÍDA** | Caso (`J=72`, bootstrap + permutação + Holm) + Família (`G=12`, cluster bootstrap + `2^12` exato + Holm + LOFO + variância 3 níveis + `ICC(1)` ANOVA por braço e nas diferenças pareadas + `DEFF`) |
| 4 | Reexecutar testes automatizados sem LLM antes do modelo | **CONCLUÍDA** | `265 passed, 0 failed` (8 suítes no venv oficial) |
| 5 | Smoke isolado em GPU | **CONCLUÍDA** | `smoke/02C1_v2_cuda_20261216/smoke.json` (`status=ok`, `288/288` prompts, `filter_delta=1.075e-6`, `15s`) |
| 6 | Executar piloto R0 (`288` tentativas) | **CONCLUÍDA** | `288/288` em GPU CUDA FP16 (`9m48s`, `0` retries, sem fallback) |
| 7 | Avaliar gate do piloto e, se aprovado sem alterações, integrar e executar `576` restantes | **CONCLUÍDA** | `gate_pilot.json`: `8/8 OK` (`G01–G08`); piloto integrado sem alteração; `576/576` restantes concluídas em `17m13s` (`864/864`, `0` retries) |
| 8 | Contingência CPU em perfil separado se GPU falhasse | **N/A (NÃO ACIONADA)** | GPU concluiu `864/864` sem erros; perfil único `('cuda', 'torch.float16')` |
| 9 | Gate final, análise primária/secundária, redundância exploratória e revisão adversarial | **CONCLUÍDA** | `gate_final.json` (`8/8 OK`); `analysis/*.csv`; `REVISAO_ADVERSARIAL_02C1_V2.md` (`0 CRÍTICO`, todos os acionáveis remediados sem alterar arquivos congelados) |
| 10 | Tabelas, gráficos PNG/SVG, dados brutos, relatório científico, manifesto SHA-256, `repro/` e ZIP | **CONCLUÍDA** | `runs/local_v1_r2/02C1_cuda/` (`6` figuras PNG+SVG, `RELATORIO_FINAL.md`, `REPORT_FOR_REVIEW.md`, `MANIFEST_02C1_V2.json`, `MORSM_AI_PASSO_02C1_V2_EVIDENCIAS.zip` com `2.654` membros verificados) |
| 11 | Produzir os 7 arquivos atualizados de handoff | **CONCLUÍDA** | `reports/handoff_antigravity_v4_02c1_exec/` (preservando v1, v2 e v3 intactos) |
| 12 | Apresentar resultados positivos, negativos e inconclusivos sem alterar critérios congelados; proxies exploratórios não tratados como validados; **STOP antes do Passo 03** | **CONCLUÍDA** | Veredito `INFERIORIDADE_FUNCIONAL_F2_VS_F0` reportado integralmente; proxies rotulados Fase 1 exploratórios; **STOP mantido** |
