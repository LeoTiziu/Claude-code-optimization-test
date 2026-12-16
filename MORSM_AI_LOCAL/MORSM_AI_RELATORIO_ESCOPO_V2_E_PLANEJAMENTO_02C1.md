# MORSM-AI — Relatório Consolidado: Escopo v2, Auditoria do Simulador e Planejamento 02-C.1 v2

**Arquivo canônico:** `MORSM_AI_LOCAL/MORSM_AI_RELATORIO_ESCOPO_V2_E_PLANEJAMENTO_02C1.md`  
**Data:** 16/12/2026 · **Agente:** Antigravity (Gemini 4 Neon)  
**Autorizações registradas:** `decisions/02C.md` (`522c68ef...`) + `decisions/ESCOPO_V2.md` (`7b79fee9...`)  
**Modelo experimental congelado:** `Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397ee46e1388853d2af2c993145b0f1098a` (**0 inferências executadas nesta sessão**)  
**Estado de parada:** **STOP NO GATE HUMANO 02-C.1 v2 (`FROZEN_02C1_v2.json`: `aeebdc1ba266fd918612d8f650daf5961f215115eaf0834f1cb932ff136afc65`).**

---

## 1. Tabela de Alterações Antes / Depois (Preservando 100% dos Originais)

| Dimensão | ANTES (v1 / `02C1-local-1.0.0`, preservado) | DEPOIS (v2 / `02C1-local-1.1.0`, aditivo) | Justificativa científica |
|---|---|---|---|
| **Escopo geral** | Foco primário em redução de tokens/variabilidade preservando qualidade | **MORSM-AI v2 (`decisions/ESCOPO_V2.md`):** otimização robusta multiobjetivo de **qualidade, confiabilidade e eficiência informacional**, minimizando consumo desnecessário, **redundância informacional** e retrabalho | Decisão explícita do responsável humano (16/12/2026); preservação integral do histórico 01–02-C |
| **Referencial matemático** | `v1_1.md` + `ADENDO_02C_rev1.md` | Acrescentado `MORSM_AI_REFERENCIAL_MATEMATICO_v2_0_ADENDO_ESCOPO.md` (MAT-24–MAT-30) + `MATRIZ_RASTREABILIDADE_V2.csv` | Formalizar `T_pipeline`, `CPS_pipeline`, `RI` em 2 fases, benefício marginal $\Delta Q/\Delta R$ e formulação multiobjetivo futura |
| **Objetivo primário 02-C.1** | Objetivo composto (NI `−5 p.p.` ∧ redução `CPS ≥ 10%`) | **Superioridade funcional `F2 − F0` (`ΔS_funcional > 0`)**; `CPS_reparo` (meta `−10%` como referência) e NI (`−5 p.p.`) como **secundários** | Auditoria do simulador demonstrou poder insuficiente para confirmação estrita de `CPS −10%` (`10,1%` mesmo em `ΔS=+25 p.p.`) |
| **Banco de tarefas 02-C.1** | `J = 48` (8 famílias × 6 defeitos) + 8 dev (`corpus_02C1.json`) | **`J = 72` (12 famílias × 6 defeitos)** + 12 dev (`corpus_02C1_v2.json`, +4 famílias genuinamente novas: `SUM_EXCEPT_MAX`, `TRIM_RANGE`, `TOP2_MEAN`, `MID3_ASC`) | Aumentar diversidade sem variantes superficiais e elevar poder de superioridade em `+15 p.p.` para `90,2%` (`±8,7 p.p.`) |
| **Simulador de poder** | `step02c1_power.py` (`n_sim=1000`, sem calibração marginal; nota dizia `>=80%` para `79,0%`) | **`step02c1_power_v2.py`** (`n_sim=2000`, calibração marginal exata Gauss-Hermite, MCSE explícito, cobertura IC95%, erro tipo I nas fronteiras, sensibilidade `p0`/`σ`/`tok_corr`) | Corrigir atenuação marginal de `−2,38` a `−5,86 p.p.` da v1 e corrigir a nota imprecisa de orçamento |
| **Executor 02-C.1** | `step02c1.py` (skeleton de `smoke`/`generate` sem loop `engine.Backend`) | **`step02c1_v2.py`** (loop completo `engine.Backend`, lock, `repro/`, intents, retries 5%, fallback CUDA→CPU em pasta separada, 6 testes com mocks) | Não congelar código incompleto como se fosse executável (§5.4) |
| **Redundância no 02-C.1** | Não prevista | Proxies descritivos determinísticos (`out_trigram_repeat_ratio`, `out_prose_char_ratio`, `fb_overhead_ratio`) gravados à parte em `step02c1_report_v2.py` | Fase 1 estritamente exploratória; validação causal `RI_validada` reservada a ablações futuras |
| **Passo 03 (RSM)** | `DESENHO_PRELIMINAR_03.md` (v1) | Acrescentado `DESENHO_PRELIMINAR_03_v2.md` com roadmap revisado e Subestudo opcional 03-R (ablação causal de redundância) | Alinhar RSM ao escopo v2 sem renumerar etapas nem congelar o Passo 03 prematuramente |

---

## 2. Auditoria do Simulador de Poder: Resultados Verificados (Sem LLM)

Fonte: `runs/planning_02C1_v2_cpu/` (`51` cenários, `n_sim = 2000`, `B = 400`, tempo `17,23 s`, `seed = 20261222`):

1. **Atenuação marginal descoberta na v1 (`audit_v1_attenuation.csv`):** sob $\sigma_{\text{tot}} = 1,286$, usar $\text{logit}(p_a)$ diretamente atenuou $\Delta S = +10, +15, +20, +25\text{ p.p.}$ para $+7,62, +11,40, +15,23, +19,14\text{ p.p.}$ (`−2,38` a `−5,86 p.p.`). A v2 resolve exatamente o intercepto condicional via Gauss-Hermite (erro `< 10⁻⁹`, validado em `test_power_v2_marginal_calibration_accuracy`).
2. **Controle de erro Tipo I e cobertura do IC95% (`J = 72, R = 3`):**
   - Fronteira nula ($\Delta S = 0$): erro Tipo I unilateral = `2,8% ± 0,4%`; cobertura IC95% em $\Delta S$ = `93,9%`.
   - Fronteira NI ($\Delta S = -5\text{ p.p.}$): erro Tipo I NI = `3,2%`; cobertura IC95% em $\Delta S$ = `94,3%`.
3. **Poder calibrado em `J = 72, R = 3` (`864` tentativas, `p0 = 0,40`):**
   - $\Delta S = +10\text{ p.p.}$: superioridade `60,2% ± 1,1%` | NI `89,8%` | semi-largura `±8,79 p.p.`
   - $\Delta S = +15\text{ p.p.}$: superioridade **`90,2% ± 0,7%`** | NI `99,2%` | semi-largura `±8,74 p.p.`
   - $\Delta S = +20\text{ p.p.}$: superioridade **`99,3% ± 0,2%`** | NI `100,0%` | semi-largura `±8,71 p.p.`
   - $\Delta S = +25\text{ p.p.}$: superioridade **`100,0% ± 0,1%`** | NI `100,0%` | semi-largura `±8,56 p.p.`
4. **Confirmação de `CPS_reparo`:** com $T_{F0}=141, T_{F2}=195, p_0=0,40$, equilíbrio em $p_2 = 0,5532$ ($+15,32\text{ p.p.}$) e redução $\ge 10\%$ exige $p_2 \ge 0,6147$ ($+21,47\text{ p.p.}$). Em $\Delta S = +25\text{ p.p.}$ ($\Delta\text{CPS} = -14,9\%$), poder composto moderado = `43,1%` e estrito (`IC95%_sup ≤ −10%`) = `10,1%` (semi-largura relativa `±16,0%`).
5. **Figuras de planejamento (PNG+SVG, sem resultados experimentais):**
   - `runs/planning_02C1_v2_cpu/figures/P01_v2_poder_precisao.{png,svg}`
   - `runs/planning_02C1_v2_cpu/figures/P02_v2_sensibilidade_p0_cps.{png,svg}`
   - `runs/planning_02C1_v2_cpu/figures/P03_v2_calibracao_erro_tipo1.{png,svg}`

---

## 3. Separação Epistêmica dos Elementos desta Entrega

- **Verificados diretamente nesta sessão:** integridade de `FROZEN_02C.json` e `FROZEN_02C1.json`; execução real de **264/264 testes** nas 8 suítes (código `0`; 30 testes 02-C.1 com **0 warnings**); congelamento `FROZEN_02C1_v2.json` (`aeebdc1b...`); corpus `72` confirmatórios + `12` dev validado por oráculo exato.
- **Recalculados / Simulados sem LLM:** auditoria de atenuação v1 (`audit_v1_attenuation.csv`), 51 cenários do simulador v2 (`power_precision_scenarios_v2.csv`) e orçamento revisado (`budget_scenarios_v2.csv`).
- **Hipóteses / Propostas (não resultados):** superioridade funcional `F2 − F0` no 02-C.1, proxies descritivos de redundância Fase 1, `RI_validada` Fase 2, `DESENHO_PRELIMINAR_03_v2.md` e texto sugerido de autorização no Gate v2.
- **Pendentes (STOP):** aprovação humana de `MORSM_AI_GATE_ENTRADA_02C1_v2.md` (`decisions/02C1.md`), execução do 02-C.1 e Passos 03–10.
- **Não observáveis (`ND`):** consumo elétrico/energia local, custo monetário equivalente de API e tempo real de fallback CPU até smoke dedicado.
