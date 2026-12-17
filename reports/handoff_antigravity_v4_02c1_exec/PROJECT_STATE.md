# PROJECT STATE — MORSM-AI (Snapshot Pós-Execução Passo 02-C.1 v2)

**Data UTC:** `2026-12-16`
**Workspace ativo:** `C:\Users\leona\OneDrive\Desktop\MORSM-AI`
**Linha científica ativa:** `MORSM_AI_LOCAL/` (`Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev `2e1fd397ee46e1388853d2af2c993145b0f1098a`, GPU local `RTX 5070 Laptop`, CUDA 13.0, FP16)

---

## Mapa de Etapas

| Etapa | Protocolo | Estado Computacional | Estado Científico | Fonte Canônica |
| --- | --- | --- | --- | --- |
| Passo 01 / 01-B | `01-local-1.0.0` / `01B-local-1.1.0` | Completo | Aprovado | `MORSM_AI_LOCAL/runs/local_v1_r2/01B_cuda/` |
| Passo 02 / 02-B / 02-B.M / 02-B.H | `02*` | Completo | Encerrado | `MORSM_AI_LOCAL/runs/` |
| Passo 02-C | `02C-local-1.0.0` + `02C-errata-1.0.0` | Completo (`144/144`) | **PASS COM RESSALVAS (Encerrado)** | `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/` + `decisions/02C.md` |
| Escopo MORSM-AI v2 | `ESCOPO_V2` | Completo | **APROVADO** | `MORSM_AI_LOCAL/decisions/ESCOPO_V2.md` |
| **Passo 02-C.1 v2** | **`02C1-local-1.1.0` (emenda D72 `amend1`)** | **`COMPUTACIONAL_COMPLETO` (`864/864`)** | **`REVISÃO HUMANA PENDENTE`** (`INFERIORIDADE_FUNCIONAL_F2_VS_F0`) | `MORSM_AI_LOCAL/runs/local_v1_r2/02C1_cuda/` |
| Passo 03 (RSM) | Proposta `DESENHO_PRELIMINAR_03_v2.md` | **NÃO INICIADO** | **BLOQUEADO (STOP obrigatório)** | `MORSM_AI_LOCAL/DESENHO_PRELIMINAR_03_v2.md` |

---

## Ambiente Verificado

- Venv oficial: `C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe` (`Python 3.11.9`, `torch 2.14.1+cu130`, `transformers 4.57.1`, `pytest 9.2.0`).
- Workdir local fora do OneDrive: `C:\Users\leona\AppData\Local\morsm_ai\work\local_v1_r2_02c1v2\02C1_cuda` (exportado com SHA-256 verificado para `MORSM_AI_LOCAL\runs\local_v1_r2\02C1_cuda`).
- Testes automatizados sem LLM: `265 passed, 0 failed` (8 suítes).
- Git: último commit local `af08b9f06ca6b3d0a95d904919bf8471044def48`; alterações do 02-C.1 v2 prontas no diretório local (sem `git push`).
