# MORSM-AI — Parecer Científico Escopo v2 e 02-C.1 v2 (`reports/handoff_antigravity_v3_escopo_v2/SCIENTIFIC_REVIEW_CURRENT_STEP.md`)

**Data:** 16/12/2026 · **Protocolo ativo em gate:** `02C1-local-1.1.0` (`FROZEN_02C1_v2.json`: `aeebdc1b...`)

## 1. Evidência Histórica Preservada (01–02-C)
- Passo 02-C encerrado como `PASS COM RESSALVAS` (`decisions/02C.md`): integridade computacional confirmada (`144/144`), eficácia confirmatória do feedback inconclusiva (`p_Holm = 1,000`, `S_estrito = 0/144`).
- Resultado negativo de Mahalanobis/kNN pré-geração (02-B.M) encerrado e preservado; linha de benchmarks de agentes (`86b2fc2`) separada; procedência C05 mantida como declaração de revisor único.

## 2. Reajuste Científico MORSM-AI v2 (Prospectivo, Sem Inferência Executada)
- **Escopo v2 (`decisions/ESCOPO_V2.md`, `MAT-24–30`):** otimização robusta multiobjetivo de qualidade, confiabilidade e eficiência informacional, minimizando consumo desnecessário, redundância informacional e retrabalho — evitando reduzir o projeto a mera compressão de tokens.
- **Justificativa estatística do `02-C.1 v2` (`J = 72, R = 3`, 12 famílias × 6 defeitos):**
  - Simulador auditado (`step02c1_power_v2.py`, `n_sim = 2000`, calibração marginal exata) mostra poder de superioridade funcional (`F2 − F0`) de **`90,2% ± 0,7%`** já em `ΔS = +15 p.p.` e **`99,3% ± 0,2%`** em `+20 p.p.`, com precisão **`±8,7 p.p.`** e erro Tipo I unilateral de `2,8% ± 0,4%`.
  - Comprova matematicamente que confirmar `CPS_reparo ≤ −10%` (`IC95%_sup ≤ −10%`) tem apenas `10,1%` de poder mesmo em `ΔS = +25 p.p.` (equilíbrio *break-even* em `p2 = 0,5532`, `−10%` exige `p2 ≥ 0,6147`); portanto, **`S_funcional` é o objetivo primário** do 02-C.1 e `CPS_reparo` é secundário econômico.
  - Proxies de redundância (`out_trigram_repeat_ratio`, `out_prose_char_ratio`, `fb_overhead_ratio`) são exclusivamente **exploratórios (Fase 1)**; `RI_validada` exige ablações pareadas causais futuras (Subestudo 03-R proposto).
