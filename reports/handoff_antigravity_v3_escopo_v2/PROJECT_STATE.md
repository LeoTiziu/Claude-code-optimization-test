# MORSM-AI — Estado Operacional do Projeto v3 (`reports/handoff_antigravity_v3_escopo_v2/PROJECT_STATE.md`)

**Atualizado em:** 16/12/2026 · **Agente:** Antigravity (Gemini 4 Neon)  
**Modelo experimental congelado:** `Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397ee46e1388853d2af2c993145b0f1098a`  
**Venv oficial:** `C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe` (Python `3.11.9`, RTX 5070 Laptop CUDA `13.0`)

## Estado Consolidado das Etapas
| Etapa | Computacional | Científico / Gate | Caminho Canônico |
|---|---|---|---|
| **01 → 02-B.H** | COMPLETO | Encerrados (02-B.M negativo aceito; C05 por declaração) | `MORSM_AI_LOCAL/runs/` |
| **02-C** | COMPLETO (`144/144`) | **ENCERRADO: PASS COM RESSALVAS** (`decisions/02C.md`, commit `4ba45ad`) | `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/` |
| **Escopo v2** | CONCLUÍDO | **DECISÃO REGISTRADA** (`decisions/ESCOPO_V2.md`, D67) | `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v2_0_ADENDO_ESCOPO.md` |
| **02-C.1 v2** (`02C1-local-1.1.0`) | **IMPLEMENTADO, TESTADO (264/264) E CONGELADO SEM LLM** (`FROZEN_02C1_v2.json`: `aeebdc1b...`) | **STOP — AGUARDANDO GATE HUMANO (`MORSM_AI_GATE_ENTRADA_02C1_v2.md`)** | `MORSM_AI_LOCAL/PROTOCOL_02C1_v2.md` · `MORSM_AI_GATE_ENTRADA_02C1_v2.md` |
| **03 (RSM) / 03-R / 04–10** | NÃO INICIADOS | **BLOQUEADOS** (`DESENHO_PRELIMINAR_03_v2.md` apenas proposta) | `MORSM_AI_LOCAL/DESENHO_PRELIMINAR_03_v2.md` |

## Limites Ativos
- **STOP obrigatório** antes de qualquer smoke real ou inferência do 02-C.1 (`step02c1_v2.py` bloqueia sem `decisions/02C1.md` com hash `aeebdc1b...`).
- **PROIBIDO** reexecutar 02-C, fazer `git push`, iniciar Passo 03 ou reabrir Mahalanobis/kNN pré-geração.
