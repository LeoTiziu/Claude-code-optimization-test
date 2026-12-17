# MORSM-AI — Passo 02-C.1 v2: REPORT FOR REVIEW

Relatório completo: `MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md`, SHA-256 `34aff4ca0a525f164b4d9d1ee9a068ed6462823290a488eccf81a2d739f6bd81`.
Protocolo: `02C1-local-1.1.0` (emenda técnica D72 `protocol/FROZEN_02C1_v2_amend1.json`, SHA-256 `aa840db4242123cceade54b9b81a7de6fef2d3805183e3f1800792dba5bfbb4b`).
Perfil: `cuda` / `torch.float16` (`NVIDIA GeForce RTX 5070 Laptop GPU`, sem fallback). Estado computacional: **COMPUTACIONAL_COMPLETO** (864/864 válidas, 0 falhas de infra, piloto R0 288 integrado sem alteração de protocolo; `170.088` tokens / `382.800`, `10,12 min` GPU). Revisão científica humana: **PENDENTE**.

## Síntese por Braço (`n = 216` por braço; `J = 72` casos; `G = 12` famílias)

| strategy | S_estrito | S_contrato | S_extraivel | S_funcional | taxa_S_funcional | T_in_media | T_out_media | T_media | CPS_reparo | reg_oc_pior_caso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | 0 | 0 | 216 | 0 | 0,000 | 0,000 | 0,000 | 0,000 | ND | NA |
| F0 | 0 | 94 | 206 | 96 | 0,444 | 111,569 | 24,551 | 136,120 | 306,271 | 0,227 |
| F1 | 0 | 75 | 202 | 75 | 0,347 | 230,639 | 29,514 | 260,153 | 749,240 | 0,431 |
| F2 | 0 | 52 | 177 | 67 | 0,310 | 149,167 | 53,329 | 202,495 | 652,821 | 0,491 |
| F3 | 0 | 71 | 200 | 76 | 0,352 | 153,861 | 34,815 | 188,676 | 536,237 | 0,394 |

## Veredito Primário e Sensibilidade por Família
- **Objetivo primário (`F2 − F0`, `S_funcional`):** **`INFERIORIDADE_FUNCIONAL_F2_VS_F0`** (resultado negativo genuíno: `F2` apresentou desempenho funcional significativamente inferior a `F0`).
- **Por caso (`J = 72`):** `ΔS = −13,43 p.p.` (`IC95% [−21,76; −4,63] p.p.`, `+/−/0 = 7/26/39`, `p` bilateral = `0,0040`, `p_Holm = 0,0200`).
- **Por cluster de família (`G = 12`):** `IC95% [−24,54; −2,78] p.p.`, `+/−/0 = 1/9/2`, `p_exato(2^12)` bilateral = `0,0488`, `p_Holm_fam = 0,2441` (`ICC(1)` ANOVA por braço: `0,37` a `0,56`; `ICC(1)` das diferenças `F2−F0 = 0,136`, `DEFF = 1,68`; LOFO entre `−17,17` e `−10,10 p.p.`).
- **Secundário econômico (`CPS_reparo` relativo `F2 − F0`):** `+113,15%` (`IC95% caso [+66,38%; +175,77%]`, `IC95% família [+56,76%; +250,46%]`).
- **Contraste puro de formato (`F3 − F2`, JSON compacto vs. texto natural):** `ΔS_funcional = +4,17 p.p.` (`IC95% caso [+0,00; +8,80] p.p.`, `p = 0,1080`, `p_exato_fam = 0,1953` — inconclusivo em sucesso funcional), mas `F3` reduziu `T_out` em `−18,51` tokens (`12/12` famílias, `p_Holm = 0,0005`, `p_Holm_fam = 0,0024`), elevou `S_extraivel` em `+10,65 p.p.` (`11/12` famílias, `p_Holm = 0,0005`, `p_Holm_fam = 0,0146`), elevou `S_contrato` em `+8,80 p.p.` (`p_Holm = 0,0096`, `p_Holm_fam = 0,0625`) e reduziu `CPS_reparo` em `−17,86%` (`IC95% família [−31,79%; −5,87%]`).
- **Proxies de redundância (Fase 1):** estritamente exploratórios (`analysis/redundancia_proxies_exploratorios.csv`), não constituem `RI_validada` (ver ressalvas M02 no relatório completo).

**STOP obrigatório antes do Passo 03 (RSM).**
