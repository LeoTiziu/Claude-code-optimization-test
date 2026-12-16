# MORSM-AI — Estado Operacional do Projeto v2 (`reports/handoff_antigravity_v2_02c1/PROJECT_STATE.md`)

**Atualizado em:** 16/12/2026 · **Agente:** Antigravity (Gemini 4 Neon)  
**Branch / HEAD local:** `main` · commit `4ba45adf060c01352493801df2ff1f84dad63708` (`[ahead 1]`, sem push)  
**Modelo experimental (local):** `Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397ee46e1388853d2af2c993145b0f1098a`  
**Venv oficial:** `C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe` (Python `3.11.9`, RTX 5070 Laptop CUDA `13.0`)

---

## Estado das Etapas

| Etapa | Estado Computacional | Estado Científico / Gate Humano | Caminho Canônico |
|---|---|---|---|
| **01 → 02-B.H** | COMPLETO | Encerrados (02-B.M negativo aceito; C05 por declaração) | `MORSM_AI_LOCAL/runs/` |
| **02-C** (`02C-local-1.0.0`) | COMPLETO (144/144 + retro) | **ENCERRADO: PASS COM RESSALVAS** (`decisions/02C.md` + errata H01–H09 + commit `4ba45ad`) | `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/` · `MORSM_AI_ERRATA_02C_v1_0.md` |
| **02-C.1** (`02C1-local-1.0.0`) | **PREPARADO E CONGELADO SEM LLM** (`FROZEN_02C1.json` `16ef1fd9...`; 258/258 testes OK) | **STOP — AGUARDANDO APROVAÇÃO HUMANA DO GATE (`MORSM_AI_GATE_ENTRADA_02C1.md`)** | `MORSM_AI_LOCAL/PROTOCOL_02C1.md` · `MORSM_AI_GATE_ENTRADA_02C1.md` |
| **03 (RSM)** | NÃO INICIADO | **BLOQUEADO** (apenas proposta preliminar `DESENHO_PRELIMINAR_03.md`) | `MORSM_AI_LOCAL/DESENHO_PRELIMINAR_03.md` |
| **04–10** | NÃO INICIADO | **BLOQUEADO** (sequência `04 Misturas → 05 Robustez → 06 Otimização → 07–10`) | `MORSM_AI_LOCAL/CLAUDE.md` |

## Limites Invioláveis Ativos
- **STOP** antes de qualquer smoke com modelo real, piloto ou inferência do 02-C.1 (travado programaticamente até existir `MORSM_AI_LOCAL/decisions/02C1.md`).
- **PROIBIDO** reexecutar ou alterar resultados do 02-C, fazer `git push`, iniciar Passo 03 ou reabrir Mahalanobis/kNN pré-geração.
- **PROIBIDO** misturar a linha histórica de benchmarks de agentes (`86b2fc2`) com a linha local Qwen.
