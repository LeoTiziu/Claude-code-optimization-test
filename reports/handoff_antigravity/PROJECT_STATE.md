# MORSM-AI — Estado Operacional do Projeto (`PROJECT_STATE.md`)

**Atualizado em:** 2026-12-16T19:43:00Z (16/12/2026 ~16:43 -03:00)  
**Agente de desenvolvimento atual:** Antigravity (Gemini 4 Neon)  
**Modelo experimental (campanha local):** `Qwen/Qwen2.5-Coder-1.5B-Instruct` · revisão `2e1fd397ee46e1388853d2af2c993145b0f1098a` · template SHA-256 `cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f`

---

## 1. Objetivo do Projeto

Desenvolver, testar e validar metodologias cientificamente fundamentadas de configuração de agentes e modelos de IA (DOE, RSM, misturas, estatística multivariada e otimização robusta multiobjetivo) para reduzir consumo de tokens, custo, variabilidade e retrabalho preservando ou melhorando qualidade e confiabilidade — culminando em **MORSM-AI Static** (política congelada com validação independente), **MORSM-AI Adaptive** (atualização prospectiva prequencial com custos contabilizados), software/skill, evidências e artigo científico.

---

## 2. Estado do Controle de Versão (Git)

- **Workspace:** `C:\Users\leona\OneDrive\Desktop\MORSM-AI`
- **Branch:** `main` (`origin/main`)
- **HEAD:** `4528027` (*Passo 02-B.H: auditoria dos avaliadores por revisao cega (C05 parcialmente cumprido)*)
- **Alterações não commitadas (checkpoint 02-C pendente de commit):**
  - 4 modificados em `MORSM_AI_LOCAL/`: `CHANGELOG.md`, `DECISIONS.md` (até D60), `LIMITATIONS.md`, `gate_02c.py` (v1.1.0).
  - Artefatos novos do encerramento 02-B.H (`decisions/02BH_procedencia.md`, `closing_02bh.py`, `runs/02BH_cpu/02bh_v1_encerramento/`), autorização 02-C (`decisions/02B.md`), gate 02-C v1.1 (`runs/gate_02C_v1_1/`), protocolo e dados separados 02-C (`PROTOCOL_02C.md`, `protocol/FROZEN_02C.json`, `data/corpus_02C_generation.json`, `data/corpus_02C_evaluation.json`), scripts e testes 02-C (`step02c*.py`, `tests/test_step02c*.py`), campanhas (`runs/local_v1_r2/02C_retro_cpu/`, `runs/local_v1_r2/02C_cuda/`, `smoke/02C_cuda_20261216T185528Z/`), e adendo matemático (`MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C.md`).
  - Artefatos de transferência novos em `reports/handoff_antigravity/` (7 entregáveis desta auditoria).
- **Linha histórica de agentes (Claude Code / P01–P08 / M1 / Docker):** preservada intacta no histórico do Git até o commit `86b2fc2`. Não misturada à linha local Qwen.

---

## 3. Linha do Tempo e Estado das Etapas (Campanha Local Qwen)

| Etapa | Estado Computacional | Estado Científico / Decisão Humana | Artefato Canônico |
|---|---|---|---|
| **01** (`01-local-1.0.0`, `01-analysis-1.0.2`) | COMPLETO | Aprovado (`decisions/01.md`) | `MORSM_AI_LOCAL/runs/local_v1/01_cuda/` · `entregas/PASSO_01/` |
| **01-B** (`01B-local-1.1.0`, `local_v1_r2`) | COMPLETO (1.0.0 preservado) | Aprovado (`decisions/01B.md`) | `MORSM_AI_LOCAL/runs/local_v1_r2/01B_cuda/` · `entregas/PASSO_01B/` |
| **02** (`02-local-1.0.1`, `02-analysis-1.0.1`) | COMPLETO (`local_v1` 149/504 interrompido preservado) | Aprovado (`decisions/02.md`, D34) | `MORSM_AI_LOCAL/runs/local_v1_r2/02_cuda/` · `entregas/PASSO_02/` |
| **02-B** (`02B-local-1.0.0`, adendo `02B-addendum-1.0.0`) | COMPLETO (4.620 registros) | Encerrado com ressalva D44 aceita (`decisions/02B.md`) | `MORSM_AI_LOCAL/runs/local_v1_r2/02B_cuda/` · `runs/02B_addendum_cpu/02b_add_v1/` |
| **02-B.M** (`02BM-local-1.0.0`, `rev1`) | COMPLETO (CPU, sem LLM) | **ENCERRADO — resultado negativo aceito** (`decisions/02BM_encerramento.md`, D46/D48 aceitas em `decisions/02B.md`) | `MORSM_AI_LOCAL/runs/02BM_cpu/02bm_v1_rev1/` |
| **02-B.H** (`02BH-local-1.0.0`, encerramento `02BH-closing-1.0.0`) | COMPLETO (555 itens, 47/47 conferências) | C05 encerrado por declaração do responsável (`decisions/02BH_procedencia.md`, D59) | `MORSM_AI_LOCAL/runs/02BH_cpu/02bh_v1/` · `runs/02BH_cpu/02bh_v1_encerramento/` |
| **02-C** (`02C-local-1.0.0`, `02C-retro-1.0.0`, `02C-analysis-1.0.0`) | **COMPUTACIONAL_COMPLETO** (144/144 CUDA FP16 + retro 4.620/780; 234/234 testes OK) | **REVISÃO HUMANA PENDENTE** (proposta: `PASS COM RESSALVAS`; sem `decisions/02C.md`) | `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/` · `runs/local_v1_r2/02C_retro_cpu/` |
| **03 (RSM) e posteriores (04–10)** | **NÃO INICIADO** | **STOP BLOQUEADO — SEM AUTORIZAÇÃO HUMANA** | — |

---

## 4. Caminhos Canônicos

- **Regras originais (preservadas):** `MORSM_AI_LOCAL/CLAUDE.md`, `MORSM_AI_LOCAL/README.md`
- **Governança (aditivos):** `MORSM_AI_LOCAL/DECISIONS.md` (D01–D60), `MORSM_AI_LOCAL/LIMITATIONS.md`, `MORSM_AI_LOCAL/CHANGELOG.md`
- **Referencial Matemático:** `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md` (+ `v1_0.md`, `EXTENSAO_02BM.md`, `ADENDO_02C.md`)
- **Decisões Humanas:** `MORSM_AI_LOCAL/decisions/` (`01.md`, `01B.md`, `02.md`, `02B.md`, `02BH.md`, `02BH_procedencia.md`, `02BM.md`, `02BM_encerramento.md`)
- **Protocolo e congelamento 02-C:** `MORSM_AI_LOCAL/PROTOCOL_02C.md`, `MORSM_AI_LOCAL/protocol/FROZEN_02C.json`, `MORSM_AI_LOCAL/protocol/ENVIRONMENT.json`
- **Relatórios 02-C:** `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/MORSM_AI_PASSO_02C_RELATORIO_FINAL.md` e `MORSM_AI_PASSO_02C_REPORT_FOR_REVIEW.md`
- **Ambiente virtual oficial:** `C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe` (Python 3.11.9, RTX 5070 Laptop CUDA 13.0)
- **Entregáveis de transferência Antigravity:** `reports/handoff_antigravity/`

---

## 5. Próximos Passos Permitidos vs. Proibições Ativas

### Permitidos (sem nova inferência)
1. Apresentar o parecer técnico e os entregáveis de transferência ao responsável humano.
2. Aguardar e registrar a decisão humana formal do Passo 02-C em `MORSM_AI_LOCAL/decisions/02C.md` (quando fornecida pelo responsável).
3. Somente após autorização explícita do responsável: (a) commit Git preservando o checkpoint 02-C; (b) eventual errata versionada de redação (H01, H03–H06, H08) sem sobrescrever arquivos congelados; (c) desenho e congelamento do protocolo do Passo 03.

### Proibições Invioláveis (STOP ATIVO)
- **PROIBIDO** iniciar Passo 03 (RSM), Passo 04 (misturas), Passo 05–10 ou qualquer nova inferência de LLM sem `decisions/02C.md` e protocolo congelado.
- **PROIBIDO** reabrir Mahalanobis ou kNN como preditor pré-geração (encerrado por decisão humana).
- **PROIBIDO** substituir `Qwen/Qwen2.5-Coder-1.5B-Instruct` por Gemini, Claude ou outro modelo na campanha local.
- **PROIBIDO** reescrever, renumerar, apagar ou sobrescrever resultados históricos, relatórios, `raw/`, `eval/`, manifestos ou `FROZEN_*.json`.
- **PROIBIDO** executar código arbitrário de modelo via `eval`/`exec`/`subprocess` ou expor `corpus_02C_evaluation.json` a processos de geração.
- **PROIBIDO** inventar aprovações humanas, assinaturas, datas, métricas ou telemetria ausente.
