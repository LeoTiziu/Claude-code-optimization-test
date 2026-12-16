# MORSM-AI — Gate de Entrada Humano Revisado do Passo 02-C.1 v2 (`MORSM_AI_GATE_ENTRADA_02C1_v2.md`)

**Data de preparação:** 16/12/2026  
**Versão do protocolo alvo:** `02C1-local-1.1.0` (`02C1-eval-1.0.0` / `02C1-extract-1.0.0` / `02C1-analysis-1.1.0`)  
**Congelamento v1 preservado:** `protocol/FROZEN_02C1.json` (`16ef1fd9...`)  
**Congelamento ativo para aprovação:** `MORSM_AI_LOCAL/protocol/FROZEN_02C1_v2.json` — SHA-256 **`aeebdc1ba266fd918612d8f650daf5961f215115eaf0834f1cb932ff136afc65`**  
**Estado do gate:** **AGUARDANDO APROVAÇÃO HUMANA — BLOQUEADO (STOP ANTES DE QUALQUER SMOKE REAL OU INFERÊNCIA DE LLM).**

---

## 1. Governança e Escopo v2 Rastreados

| Item | Estado | Caminho canônico | SHA-256 |
|---|---|---|---|
| Decisão 02-C (`PASS COM RESSALVAS`) | CUMPRIDO | `MORSM_AI_LOCAL/decisions/02C.md` | `522c68efeee05ef0b8ba82a8f16bfe99cfecd680bdf5986d749b81b14266c0c7` |
| Decisão Escopo v2 (texto literal) | CUMPRIDO | `MORSM_AI_LOCAL/decisions/ESCOPO_V2.md` | `7b79fee9cab9b11ab6fa11aa6611924eac61848a9dca9af70ba2cdc2a671bdb3` |
| Referencial Matemático v2.0 (Adendo) | CUMPRIDO | `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v2_0_ADENDO_ESCOPO.md` | `f528cd85d1022907fad5b1fcb331fa0bd8308454e6007946b323877b76a74202` |
| Matriz de Rastreabilidade v2 | CUMPRIDO | `MORSM_AI_LOCAL/MATRIZ_RASTREABILIDADE_V2.csv` | `3a30290df4fda7c3a89bb1146253f55a858d44c323d4e9f2657807871c821dce` |
| Protocolo 02-C.1 v2 (`02C1-local-1.1.0`) | CUMPRIDO | `MORSM_AI_LOCAL/PROTOCOL_02C1_v2.md` | `28e03bcd71059c7bb87439bbb484a41e96c4175592bbff78c73932dee49adf54` |
| Congelamento 02-C.1 v2 | CUMPRIDO | `MORSM_AI_LOCAL/protocol/FROZEN_02C1_v2.json` | **`aeebdc1ba266fd918612d8f650daf5961f215115eaf0834f1cb932ff136afc65`** |
| Proposta Passo 03 v2 (bloqueada) | PREPARADO | `MORSM_AI_LOCAL/DESENHO_PRELIMINAR_03_v2.md` | `64483d76113cb95466f0ec257351e879bd8a7258ba4fded29c2b7d140ae64446` |

---

## 2. Corpus Inédito v2 (`J = 72`, 12 Famílias × 6 Defeitos) e Controles de Procedência

- **Ampliação genuína (sem variantes superficiais):** às 8 famílias da v1 foram acrescentadas **4 famílias algorítmicas novas** (`SUM_EXCEPT_MAX`, `TRIM_RANGE`, `TOP2_MEAN`, `MID3_ASC`), todas com 6 classes de defeito distintas (`wrong_operator`, `wrong_order_or_sign`, `missing_sort`, `off_by_one`, `wrong_agg_or_boundary`, `wrong_slice_or_index`), cobrindo saídas `int` (8 famílias), `float` (2 famílias) e `list` (2 famílias).
- **Separação física verificada por testes automatizados:**
  - Confirmatório completo: `data/corpus_02C1_v2.json` (`1ddb2397...`, 72 casos).
  - Geração (zero testes ocultos): `data/corpus_02C1_v2_generation.json` (`6a66e3b3...`).
  - Avaliação (4 públicos + 6 ocultos disjuntos): `data/corpus_02C1_v2_evaluation.json` (`302866c8...`).
  - Desenvolvimento (12 casos, 1/família, fora da confirmação): `data/corpus_02C1_v2_dev.json` (`1c4b7e01...`).
- **Procedência e zero vazamento:** 100% dos gabaritos recalculados por oráculo exato (`Fraction`), 72/72 códigos iniciais reprovam ≥ 1 teste público sob AST restrito, `0%` sobreposição com `corpus_02C.json`.

---

## 3. Estimandos, Auditoria do Simulador, Poder e Precisão

Fonte: `MORSM_AI_LOCAL/runs/planning_02C1_v2_cpu/` (`step02c1_power_v2.py`, `n_sim = 2000`, calibração marginal exata Gauss-Hermite, `PLANNING_MANIFEST_V2.json` SHA-256 `2e9e4151...`).

- **Achado da auditoria v1:** o simulador v1 atenuava o efeito marginal verdadeiro em `−2,38` a `−5,86 p.p.` por não calibrar o intercepto sob efeitos aleatórios logísticos, e a nota de orçamento v1 continha a imprecisão `"poder >= 80%"` para `J=48` quando a simulação v1 reportara `79,0%`. Ambos corrigidos na v2.
- **Objetivo primário (`F2 − F0`):** **superioridade funcional (`ΔS_funcional > 0`)**.
- **Desfechos secundários:** `F1/F3`, `S_contrato`, `S_estrito`, `S_extraivel`, não inferioridade secundária (`δ_NI = −5 p.p.`), `T_in` (aritmético, sem p-valor), `T_out` (estocástico), `CPS_reparo` (razão de somas com IC95%; meta `−10%` como referência econômica prospectiva, não gate confirmatório), regressões (`B0 = NA`), entropia e proxies descritivos exploratórios de redundância (`out_trigram_repeat_ratio`, `out_prose_char_ratio`, `fb_overhead_ratio`).
- **Métricas calibradas para `J = 72, R = 3` (`864` tentativas, `p0 = 0,40`, `σ_case = 1,15`, `ρ_arm = 0,50`):**
  - Erro Tipo I fronteira superioridade (`ΔS = 0`): `2,8% ± 0,4%` (cobertura IC95% = `93,9%`).
  - Erro Tipo I fronteira NI (`ΔS = −5 p.p.`): `3,2%` (cobertura IC95% = `94,3%`).
  - Poder superioridade `S_funcional`: `60,2% ± 1,1%` (`+10 p.p.`), **`90,2% ± 0,7%`** (`+15 p.p.`), **`99,3% ± 0,2%`** (`+20 p.p.`), **`100,0% ± 0,1%`** (`+25 p.p.`).
  - Precisão esperada (semi-largura IC95% em `ΔS`): **`±8,56 a ±8,79 p.p.`**
  - Limite estrutural de `CPS_reparo`: equilíbrio em `p2 = 0,5532` (`+15,32 p.p.`); `−10%` CPS exige `p2 ≥ 0,6147` (`+21,47 p.p.`); poder composto estrito (`IC95%_sup ≤ −10%`) = `10,1%` mesmo em `+25 p.p.` (semi-largura `±16,0%`), validando a decisão de manter CPS como secundário.

---

## 4. Executor Completo, Testes sem LLM e Orçamento Máximo

- **Executor completo e testado por mocks (`step02c1_v2.py`):** loop completo `engine.Backend`, lock, `repro/`, intents em `attempts/`, escrita atômica, retries técnicos (teto 5% = 44 retries, máx. 2/run), fallback CUDA → CPU em pasta separada (`02C1_cpu`) com smoke CPU próprio + `FALLBACK_EVENT.json`, e trava programática exigindo `decisions/02C1.md` com o hash `aeebdc1b...`.
- **Testes sem LLM aprovados (venv oficial Python 3.11.9):**
  - Congelamento (`protocol/pytest_02C1_v2.log`): **166 passed in 11,89 s** (código `0`).
  - Todas as 8 suítes do projeto: **264 passed, 0 failed, 1 warning** (código `0`; **0 warnings** nos 30 testes 02-C.1 v1+v2).
- **Orçamento máximo (`budget_scenarios_v2.csv`, SHA-256 `c5a562bc...`):**

| Cenário | `J` × `R` | Piloto `R0` | Restante | Smoke + Retries (5%) | Chamadas máx. | Tokens esperados | Teto máx. tokens | Tempo GPU est. / máx. | Fallback CPU est. | Disco / API / Energia |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Intermediário | 48 × 3 | 192 | 384 | 2 + 29 | 607 | ~138.240 | 255.540 | 8,6 / 9,1 min | ~192 min | 52 MB / `$0` / `ND` |
| **Prioritário (Recomendado)** | **72 × 3** | **288** | **576** | **2 + 44** | **910** | **~207.360** | **382.800** | **13,0 / 13,7 min** | **~288 min** | **75 MB / `$0` / `ND`** |
| Alto (`R=5`) | 72 × 5 | 288 | 1.152 | 2 + 72 | 1.514 | ~345.600 | 636.480 | 21,6 / 22,7 min | ~480 min | 121 MB / `$0` / `ND` |

---

## 5. Decisões Humanas Pendentes e Consequências de Cada Opção

1. **Tamanho amostral (`J = 72, R = 3` recomendado vs. `J = 48, R = 3`):**
   - *Opção A (Recomendada — `72 × 3 = 864` tentativas, ~13 min GPU):* poder `90,2%` já para `ΔS = +15 p.p.`, precisão `±8,7 p.p.`, 12 famílias diversas.
   - *Opção B (`48 × 3 = 576` tentativas, ~8,6 min GPU):* economiza ~4,4 min GPU, mas reduz poder em `+15 p.p.` e alarga IC para `±10,7 p.p.`.
2. **Hierarquia de objetivos (`S_funcional` primário + `CPS_reparo` secundário vs. objetivo composto):**
   - *Opção A (Recomendada — `02C1-local-1.1.0`):* testa superioridade funcional `F2 − F0` com poder ≥ 90% em `+15 p.p.` e reporta `CPS_reparo` com IC95% como secundário econômico (evitando falso negativo por baixa potência da razão de somas).
   - *Opção B:* exigir confirmação de `CPS ≤ −10%` como gate do 02-C.1 exigiria novo dimensionamento (`J >> 100`) antes de executar.
3. **Piloto interno `R0 = 288` integrado vs. piloto totalmente separado:**
   - *Opção A (Recomendada):* `R0` integra as 864 tentativas apenas se o gate `G01–G08` passar sem nenhuma mudança de protocolo/código (se mudar, piloto é descartado da confirmação e exige novo congelamento).
   - *Opção B:* piloto separado acrescentaria +288 chamadas ao orçamento total (`1.152` tentativas).
4. **Bloco N (defeitos naturais gerados por LLM):**
   - *Opção A (Recomendada):* manter o 02-C.1 nos 72 casos construídos inéditos e avaliar necessidade de defeitos naturais após ver o resultado.
   - *Opção B:* abrir subprotocolo prévio de geração de defeitos naturais antes de executar 02-C.1 (exigiria orçamento extra de LLM e novo congelamento).

---

## Texto de Autorização Sugerido para a Próxima Sessão *(APENAS SUGESTÃO — NÃO REGISTRADA COMO DECISÃO)*

> Aprovo o Gate de Entrada do Passo 02-C.1 v2 (`MORSM_AI_GATE_ENTRADA_02C1_v2.md`), protocolo `02C1-local-1.1.0` congelado em `protocol/FROZEN_02C1_v2.json` (SHA-256 `aeebdc1ba266fd918612d8f650daf5961f215115eaf0834f1cb932ff136afc65`). Autorizo a execução no cenário prioritário (`J = 72` casos inéditos em 12 famílias, `R = 3` sementes, 864 tentativas planejadas, piloto interno `R0 = 288` integrado somente sem alteração de protocolo, teto máximo de 910 chamadas incluindo 2 smoke e até 44 retries técnicos), com objetivo primário de superioridade funcional `F2 − F0` (`ΔS_funcional > 0`), `CPS_reparo` e não inferioridade (`−5 p.p.`) como secundários, proxies determinísticos de redundância estritamente exploratórios, e perfil preferencial CUDA FP16 (`Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397ee46e1388853d2af2c993145b0f1098a`, com fallback CPU FP32 isolado em pasta separada se necessário). Registre esta autorização em `MORSM_AI_LOCAL/decisions/02C1.md` e siga obrigatoriamente `testes sem IA → smoke isolado → piloto R0 → gate piloto → campanha → gate final → análise → revisão adversarial → parecer humano → STOP`. Não autorizo iniciar o Passo 03 nem fazer push Git.
