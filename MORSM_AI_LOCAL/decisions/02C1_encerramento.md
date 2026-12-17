# Decisão Humana — Encerramento Científico do Passo 02-C.1 v2 e Preparação do Subestudo 03-R

**Data de recepção real:** `2026-12-16` (23:01 BRT / `2026-12-17T02:01Z`)  
**Protocolo encerrado:** `02C1-local-1.1.0` (emenda técnica `D72`, `protocol/FROZEN_02C1_v2_amend1.json`)  
**Referência ao parecer e entrega analisados:** `MORSM_AI_LOCAL/runs/local_v1_r2/02C1_cuda/MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md`, `MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md`, `REVISAO_ADVERSARIAL_02C1_V2.md`, `reports/handoff_antigravity_v4_02c1_exec/`  
**Escopo vigente:** `MORSM_AI_LOCAL/decisions/ESCOPO_V2.md` (permanece vigente)

---

## 1. Declaração Literal do Responsável Humano

> Concordo, crie o prompt completo em .md para encerrar o 02-C.1 e dar continuidade ao subestudo 03-R antes da RSM.

Recebida conjuntamente com a ordem direta `"execute o prompt"` contendo o **PROMPT MESTRE — MORSM-AI v2: Encerramento científico do 02-C.1 e Subestudo 03-R de eficiência informacional, antes da RSM**.

---

## 2. Classificação Científica Oficial de Encerramento

> **Computacionalmente completo; cientificamente aceito como resultado negativo sob o protocolo congelado, com ressalvas e sem generalização indevida.**

- **Veredito primário congelado preservado:** `INFERIORIDADE_FUNCIONAL_F2_VS_F0` (`decisao_primaria_v2.json`, SHA-256 `be5d32c517f7ae7094967ece4384aa868936cecc8dfdb0bb571ceccb5350eee5`).
- **Regra de não repetição / não adulteração:** o Passo 02-C.1 v2 **não** será repetido para buscar resultado positivo; nenhum dado bruto (`raw/`), avaliação (`eval/`), relatório congelado, hipótese, regra de decisão ou critério histórico foi alterado.

---

## 3. Resultados Canônicos Conferidos (864/864 Tentativas, Perfil Único CUDA FP16)

| Braço | Estratégia | Sucesso funcional (`S_funcional`) | `T` médio | Soma `T` de reparo | `CPS_reparo` |
| --- | --- | ---: | ---: | ---: | ---: |
| `F0` | Retentativa sem feedback | `96/216` (`44,44%`) | `136,120` | `29.402` | `306,271` |
| `F1` | Feedback detalhado (4 testes JSON) | `75/216` (`34,72%`) | `260,153` | `56.193` | `749,240` |
| `F2` | Feedback compacto em texto natural | `67/216` (`31,02%`) | `202,495` | `43.739` | `652,821` |
| `F3` | Feedback compacto em JSON | `76/216` (`35,19%`) | `188,676` | `40.754` | `536,237` |
| **Total (braços de geração)** | **`F0–F3` (`n = 864`)** | **`314/864`** | — | **`170.088`** | — |

*(Referência `B0` sem retentativa: não é braço de geração; `T = 0`, `S_funcional = 0`, `CPS_reparo = ND`, regressão = `NA`.)*

- **Contraste primário pareado por caso (`J = 72`):** `ΔS_funcional(F2 − F0) = −13,43 p.p.`, `IC95% [−21,76; −4,63] p.p.`, `p` bilateral = `0,0040`, `p_Holm(5) = 0,0200`.
- **Sensibilidade por cluster de família (`G = 12`):** `IC95% [−24,54; −2,78] p.p.`, `p` bilateral exato (`2^12`) = `0,0488`, `p_Holm_fam(5) = 0,2441` (direção negativa consistente, sem significância ajustada no nível família). `ICC(1)` das diferenças pareadas `F2 − F0 = 0,1362`, `DEFF = 1,6809`.
- **Secundários:** não inferioridade (`−5 p.p.`) não demonstrada; `F2` teve `+113,15%` de `CPS_reparo` frente a `F0` (`IC95% família [+56,76%; +250,46%]`); `F3 vs. F2` foi inconclusivo em `S_funcional` (`+4,17 p.p.`), com maior extratibilidade (`+10,65 p.p.`), menor `T_out` (`−18,51` tokens, `~34,7%`) e menor `CPS_reparo` (`−17,86%`, `IC95% família [−31,79%; −5,87%]`); `F0` domina `F1–F3` nas médias descritivas (sem generalização universal); `TAIL_DESC` (`16,7% → 50,0%`) é observação exploratória, não regra Adaptive validada; nenhum resultado atual valida causalmente redundância informacional (`RI_validada`).
- **Ressalvas e reconciliações registradas:** consolidadas em `MORSM_AI_LOCAL/MORSM_AI_ERRATA_02C1_V2_v1_0.md` e diagnóstico determinístico separado em `MORSM_AI_LOCAL/runs/local_v1_r2/02C1_audit_retro_cpu/`.

---

## 4. Hashes SHA-256 Conferidos no Encerramento (`10/10` Idênticos)

| Artefato | SHA-256 verificado |
| --- | --- |
| `protocol/FROZEN_02C.json` | `8a21345e6f2105c8dfcf6667f136b8443adcd777884fd5c6f5f4c1278062117b` |
| `protocol/FROZEN_02C1.json` (v1) | `16ef1fd9d8101e8354f0f45c0328ccabeccdf187d18282cfbf377b8af7ffe0f0` |
| `protocol/FROZEN_02C1_v2.json` | `aeebdc1ba266fd918612d8f650daf5961f215115eaf0834f1cb932ff136afc65` |
| `protocol/FROZEN_02C1_v2_amend1.json` (D72) | `aa840db4242123cceade54b9b81a7de6fef2d3805183e3f1800792dba5bfbb4b` |
| `decisions/02C1.md` | `5de3fa28b10d3cbcee7be9d00ca633558254bb34d868899075df01263d1919a9` |
| `runs/local_v1_r2/02C1_cuda/MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md` | `34aff4ca0a525f164b4d9d1ee9a068ed6462823290a488eccf81a2d739f6bd81` |
| `runs/local_v1_r2/02C1_cuda/MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md` | `27b1db120e79251c69dfdd17eab1a65193f609ca87c0bddbf9098c51c4305093` |
| `runs/local_v1_r2/02C1_cuda/REVISAO_ADVERSARIAL_02C1_V2.md` | `f56ba3524a5bbad35543465a75a21ce6b438197dbbdf06e90d00016de6e11976` |
| `runs/local_v1_r2/02C1_cuda/MANIFEST_02C1_V2.json` | `dd18cbd1f5aad1e2bdfd0d2a1415b2b55ecc34848a7efcb6abee60b5ba92f37a` |
| `runs/local_v1_r2/02C1_cuda/MORSM_AI_PASSO_02C1_V2_EVIDENCIAS.zip` | `f950738f55bff33085c1d1fdd1e3beac1144b471dfb5751781e87f5fe684229d` |

- Integridade completa verificada em 16/12/2026: `2.653` arquivos do manifesto + `1` manifesto = `2.654` membros no ZIP (`0` erros de CRC, `0` divergências SHA-256 em disco ou no ZIP), `864` registros em `216` blocos pareados, `265 passed, 0 failed, 1 warning` nas 8 suítes oficiais sem LLM (`venv` Python 3.11.9).

---

## 5. Autorização de Continuidade e Barreiras de STOP

1. **Autorizado nesta sessão (sem inferência LLM):**
   - Encerramento formal do Passo 02-C.1 v2, errata/reconciliações e commit Git local seletivo (sem `git push`);
   - Preparação científica e computacional completa do **Subestudo 03-R** (referencial, protocolos `03-R` / `03-R.A` / `03-R.B` preliminar, corpus independente, avaliador seguro prospectivo, auditoria de mutantes, simulação de poder, executor com mocks, testes sem LLM, congelamento `FROZEN_03RA.json`, gate de entrada `03-R.A`, desenho preliminar `03` v3 e handoff `v5`).
2. **BLOQUEADO (STOP obrigatório):**
   - Nenhuma inferência real do **03-R.A** ou **03-R.B** pode iniciar sem nova aprovação humana expressa contendo o hash SHA-256 final do protocolo congelado, tamanho amostral e orçamento máximo.
   - O **Passo 03 principal (RSM)** permanece bloqueado até o encerramento científico do **03-R** e nova decisão humana específica.
