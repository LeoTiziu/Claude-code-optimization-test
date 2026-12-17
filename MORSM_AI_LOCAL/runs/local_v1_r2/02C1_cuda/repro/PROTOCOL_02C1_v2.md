# Protocolo Prospectivo Revisado do Passo 02-C.1 v2 — Qualidade Funcional, Conformidade e Eficiência Informacional

**Versão do protocolo:** `02C1-local-1.1.0` (supera prospectivamente `02C1-local-1.0.0`, preservado em `PROTOCOL_02C1.md` / `protocol/FROZEN_02C1.json`)  
**Avaliador:** `02C1-eval-1.0.0` · **Extrator:** `02C1-extract-1.0.0` · **Análise:** `02C1-analysis-1.1.0`  
**Autorização de preparação:** `MORSM_AI_LOCAL/decisions/02C.md` + `MORSM_AI_LOCAL/decisions/ESCOPO_V2.md` (16/12/2026)  
**Estado:** **PROTOCOLO CONGELADO AGUARDANDO GATE HUMANO (`MORSM_AI_GATE_ENTRADA_02C1_v2.md`) — NENHUMA INFERÊNCIA EXECUTADA OU AUTORIZADA.**

---

## 1. Alinhamento com o Escopo MORSM-AI v2 e Objetivos

Sob o escopo ampliado (`decisions/ESCOPO_V2.md` e `MORSM_AI_REFERENCIAL_MATEMATICO_v2_0_ADENDO_ESCOPO.md`), o Passo 02-C.1 prioriza **validar experimentalmente qualidade funcional e aderência de formato** antes da confirmação econômica de `CPS`:

- **Objetivo primário pré-registrado:** testar **superioridade funcional de `F2` versus `F0`** ($\Delta S_{\text{funcional}}(F2 : F0) > 0$) em banco inédito de **`J = 72` casos**, usando contraste pareado por caso, IC95% bootstrap por caso ($B = 2000$, semente `20261222`) e teste pareado de inversão de sinais (`10.000` permutações).
- **Objetivos secundários pré-registrados:**
  1. Contrastes `F1−F0`, `F3−F0`, `F3−F2` e `F1−F3` (com controle de Holm nos 5 contrastes da família).
  2. Desacoplamento formato × conteúdo: `S_contrato`, `S_estrito`, `S_extraivel`, `taxa_S_funcional_entre_extraiveis` e comparação pareada determinística contra avaliador histórico (`extended=False` e contrato original).
  3. Não inferioridade secundária (`δ_NI = −5,0 p.p.` em `S_funcional`), sem declarar equivalência pela ausência de significância.
  4. Eficiência econômica (`CPS_reparo = ΣT / ΣS_funcional` com IC95% bootstrap, `ND` se `ΣS = 0`; meta `−10%` mantida apenas como **referência econômica prospectiva**, não gate confirmatório do 02-C.1).
  5. Decomposição de tokens (`T_in` aritmético sem p-valor substantivo; `T_out` estocástico), regressões públicas/ocultas (condicional + pior caso; `B0 = NA por construção`), latência e entropia (`H_raw_first`, `H_policy_first`).
- **Proxies descritivos exploratórios (Fase 1 de redundância informacional):** `out_trigram_repeat_ratio`, `out_prose_char_ratio` e `fb_overhead_ratio`, calculados deterministicamente em `step02c1_report_v2.py` sem alterar `S_funcional` nem constituir `RI_validada` (validação causal fica reservada a etapa futura de ablações pareadas).

---

## 2. Corpus Inédito v2 (`J = 72`, 12 Famílias × 6 Defeitos) e Separação Física

Para atingir `J = 72` sem fabricar variantes superficiais nas mesmas 8 famílias, o corpus foi ampliado com **+4 famílias algorítmicas genuinamente novas** (`build_corpus_02c1_v2.py`, zero sobreposição com o 02-C):

| # | Família | Complexidade | Tipo saída | Origem |
|---:|---|---|---|---|
| 1–8 | `SPAN`, `BOT2_DIFF`, `TOP3_SUM`, `MEDIAN_ODD`, `TRIM_SUM`, `TAIL_DESC`, `INNER_MEAN`, `GAP_ENDS` | Baixa a Alta | `int`, `float`, `list` | `corpus_02C1` (v1, preservado) |
| 9 | `SUM_EXCEPT_MAX` (`sum(xs) - max(xs)`) | Baixa | `int` | Nova v2 |
| 10 | `TRIM_RANGE` (`sorted(xs)[-2] - sorted(xs)[1]`) | Média | `int` | Nova v2 |
| 11 | `TOP2_MEAN` (`(sorted(xs)[-1] + sorted(xs)[-2]) / 2`) | Alta | `float` | Nova v2 |
| 12 | `MID3_ASC` (`sorted(xs)[len(xs)//2 - 1 : len(xs)//2 + 2]`) | Alta | `list` | Nova v2 |

- **Split confirmatório:** `data/corpus_02C1_v2.json` (**72 casos** = 12 famílias × 6 classes de defeito distintas), fisicamente separado em `data/corpus_02C1_v2_generation.json` (zero testes ocultos) e `data/corpus_02C1_v2_evaluation.json` (4 públicos + 6 ocultos disjuntos).
- **Split de desenvolvimento:** `data/corpus_02C1_v2_dev.json` (**12 casos**, 1 por família), usado exclusivamente para testes unitários/mocks e excluído da confirmação.
- **Defeitos naturais:** não coletados por LLM antes de autorização humana (permanece opção de Bloco N futuro).

---

## 3. Auditoria de Poder, Precisão e Justificativa do `J = 72, R = 3`

Simulador auditado `step02c1_power_v2.py` (`n_sim = 2000`, `B = 400`, `seed = 20261222`, calibração marginal exata por quadratura de Gauss-Hermite, artefatos em `runs/planning_02C1_v2_cpu/`):

- **Auditoria do simulador v1:** identificou atenuação marginal de `−2,38` a `−5,86 p.p.` na v1 por não calibrar o intercepto sob efeitos aleatórios logísticos, além de corrigir a nota imprecisa de orçamento da v1 (`79,0%` ≠ `≥ 80%` em `J = 48`).
- **Desempenho calibrado em `J = 72, R = 3` (`864` tentativas; `p0 = 0,40`, `σ_case = 1,15`, `ρ_arm = 0,50`):**
  - Fronteira nula (`ΔS = 0,00`): erro Tipo I unilateral = `2,8% ± 0,4%` (cobertura IC95% = `93,9%`).
  - Fronteira NI (`ΔS = −5,0 p.p.`): erro Tipo I NI = `3,2%` (cobertura IC95% = `94,3%`).
  - Poder de **superioridade funcional (`ΔS_funcional > 0`)**: `60,2% ± 1,1%` (`+10 p.p.`), **`90,2% ± 0,7%`** (`+15 p.p.`), **`99,3% ± 0,2%`** (`+20 p.p.`), **`100,0% ± 0,1%`** (`+25 p.p.`).
  - Precisão (semi-largura média do IC95% em `ΔS`): **`±8,56 a ±8,79 p.p.`** (`±10,6 p.p.` em `J = 48`; `±28 p.p.` no 02-C).
  - **Limite estrutural do `CPS_reparo`:** com `T_F0 = 141`, `T_F2 = 195` e `p0 = 0,40`, o equilíbrio ocorre em `p2 = 0,5532` (`+15,32 p.p.`) e redução `≥ 10%` exige `p2 ≥ 0,6147` (`+21,47 p.p.`). Mesmo em `ΔS = +25 p.p.`, o poder do critério composto moderado é `43,1%` e do estrito (`IC95%_sup ≤ −10%`) é `10,1%` (semi-largura `±16,0%`), justificando manter `CPS_reparo` como desfecho econômico secundário com IC95%.

---

## 4. Executor Completo, Piloto, Orçamento e Fallback GPU → CPU

- **Executor completo e testado por mocks:** `step02c1_v2.py` implementa o loop completo sobre `engine.Backend`, lock de pasta, `repro/`, intents em `attempts/`, escrita atômica, retries técnicos com teto de `5%` (`44` retries máx. para `864` tentativas, máx. 2/run), travamento programático por `decisions/02C1.md` e fallback CUDA → CPU em pasta separada (`02C1_cpu/`) com smoke CPU próprio e preservação de `FALLBACK_EVENT.json`.
- **Piloto interno `R0` (`288` tentativas = 72 casos × 4 braços):** integra as `864` tentativas (restando `576` em `R1–R2`) **somente se** o gate operacional do piloto (`G01–G08`) aprovar sem nenhuma alteração em desenho, código, modelo, extrator, avaliador ou regras; qualquer alteração exige excluir o piloto da confirmação e criar novo congelamento/run-id.
- **Orçamento máximo (`J = 72, R = 3`):**
  - Planejado: `864` tentativas (`288` piloto + `576` restante) + `2` chamadas de smoke + até `44` retries técnicos = **`910` chamadas máximas autorizadas**.
  - Tokens: `~207.360` esperados (`864 × 240`) | teto máximo com smoke e retries: **`382.800` tokens**.
  - Tempo estimado: **`~13,0 min`** em RTX 5070 Laptop CUDA FP16 (`~13,7 min` com teto de retries; fallback CPU FP32 estimado `~288 min`). VRAM pico `~3,2 GB`, RAM `~6 GB`, disco `~75 MB`, custo API `$0,00`, energia `ND`.
- **Sequência obrigatória pós-aprovação humana (`decisions/02C1.md`):**
  `testes sem IA → smoke isolado → piloto R0 (288) → gate piloto (G01–G08) → campanha (864) → gate final → análise (step02c1_report_v2.py) → revisão adversarial → parecer humano → STOP`.
