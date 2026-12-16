# MORSM-AI — Relatório de Reajuste Científico do 02-C, Protocolo 02-C.1 e Preparação do Passo 03

**Arquivo canônico:** `MORSM_AI_LOCAL/MORSM_AI_RELATORIO_REAJUSTE_02C1.md`  
**Data:** 16/12/2026 · **Agente:** Antigravity (Gemini 4 Neon)  
**Autorização de base:** `MORSM_AI_LOCAL/decisions/02C.md` (SHA-256 `522c68efeee05ef0b8ba82a8f16bfe99cfecd680bdf5986d749b81b14266c0c7`)  
**Modelo experimental congelado:** `Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397ee46e1388853d2af2c993145b0f1098a` (**0 inferências executadas nesta sessão**)

---

## 1. Classificação Epistêmica Rigorosa de Todo Conteúdo deste Relatório

| Categoria | Itens desta sessão |
|---|---|
| **Verificado diretamente nesta sessão** | Hashes SHA-256 dos 5 documentos críticos do 02-C (`match=True`), `git status`/`HEAD`, espaço livre em disco (`66,42 GB`), execução real das 6 suítes originais (`234 passed`) e das 7 suítes totais após `02-C.1` (`258 passed, 0 failed`), criação do commit local seletivo `4ba45adf060c01352493801df2ff1f84dad63708` (sem push), geração determinística e testes sem LLM do corpus `02-C.1` (`48` confirmatórios + `8` dev) e congelamento `FROZEN_02C1.json` (`16ef1fd9...`). |
| **Recuperado de evidência anterior** | Resultados da campanha 02-C local (`144/144`, `S`: F0 `13/36`, F1 `15/36`, F2 `11/36`, F3 `12/36`, `S_estrito = 0/144`), encerramento negativo do 02-B.M (Mahalanobis pré-geração), procedência C05 por declaração do responsável (`decisions/02BH_procedencia.md`) e histórico da linha de agentes no commit `86b2fc2`. |
| **Recalculado sem LLM** | CPS exploratório exato de D60 a partir dos inteiros brutos de `records.csv` (`F0 = 338,4667`, `F1 = 347,0370`, `F2 = 281,3600`, `F3 = 283,2400`; `F2` vs `F0 = −16,8722%`), p-valores brutos de Friedman (`S: p = 0,399959`; `T: p = 3,549194e-7`; `T_out: p = 1,989133e-5`), simulação determinística de poder/precisão do 02-C.1 (`34` cenários, `n_sim = 1000`, `runs/planning_02C1_cpu/`). |
| **Hipótese ou proposta** | Hipótese prospectiva do 02-C.1 (feedback compacto `F2` + extração segura reduz `CPS_reparo` sob não inferioridade em `S_funcional`), margens propostas (`δ_NI = −5,0 p.p.`, alvo `ΔCPS ≤ −10%`), todo o conteúdo de `DESENHO_PRELIMINAR_03.md` (RSM) e texto sugerido de autorização no Gate 02-C.1. |
| **Pendente de execução (STOP)** | Aprovação humana de `MORSM_AI_GATE_ENTRADA_02C1.md` (`decisions/02C1.md`), smoke isolado 02-C.1, piloto `R0` (192), campanha 02-C.1 (576), análise confirmatória 02-C.1, finalização/congelamento de `PROTOCOL_03.md` e execução dos Passos 03–10. |
| **Não observável (`ND`)** | Cota/telemetria consumida pelo agente anterior (Claude Code), consumo elétrico/energia da GPU durante inferência, custo monetário equivalente de API (inferência local = `$0` externo), e tempo real exato do fallback CPU no corpus 02-C.1 até eventual smoke CPU dedicado. |

---

## 2. Encerramento do 02-C, Errata H01–H09 e Preservação em Commit Local

1. **Decisão humana registrada:** `MORSM_AI_LOCAL/decisions/02C.md` registra literalmente o texto do responsável encerrando o 02-C como **PASS COM RESSALVAS** (integridade computacional confirmada; eficácia confirmatória do feedback mantida como **inconclusiva**).
2. **Errata versionada sem sobrescrever originais:** `MORSM_AI_LOCAL/MORSM_AI_ERRATA_02C_v1_0.md` e `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C_rev1.md` reconciliam H01–H09 e a referência L01 do `TASK_LEDGER.md`. **Zero números do 02-C foram alterados.**
3. **Commit Git local seletivo (`4ba45adf060c01352493801df2ff1f84dad63708`):** 578 arquivos commitados localmente na branch `main` (sem `git push`), preservando o checkpoint 02-C, errata e handoff v1. Permaneceram deliberadamente fora do Git (e documentados): `Dados anteriores/` (duplicatas Colab já versionadas em `MORSM_AI_LOCAL/historico/`), `MORSM_AI_LOCAL_PACOTE.zip` (pacote inicial), pesos HF (`~/.cache/huggingface`) e venv (`%LOCALAPPDATA%\morsm_ai\venv`).

---

## 3. Síntese do Protocolo Prospectivo 02-C.1 (`02C1-local-1.0.0`)

- **Corpus inédito e fisicamente separado:** `48` casos confirmatórios (`8` novas famílias × `6` defeitos) + `8` casos de desenvolvimento separados, com `0%` de sobreposição com o 02-C, `4` testes públicos e `6` ocultos disjuntos, gabaritos via oráculo exato (`build_corpus_02c1.py`).
- **Desacoplamento formal de respostas (`step02c1_eval.py`):** mede simultaneamente `S_contrato`, `S_estrito`, `S_extraivel` (`extract_controlled_v1`, rejeitando ambiguidade, múltiplos blocos, blocos abertos, linguagens proibidas e truncamentos), `S_funcional` (global e entre extraíveis), taxonomia mutuamente exclusiva `failure_reason` e comparação pareada com o avaliador histórico.
- **Descoberta quantitativa do planejamento (`step02c1_power.py`):**
  - Em `J = 48, R = 3` (`576` tentativas), a semi-largura esperada do IC95% em `ΔS_funcional` cai de `±28 p.p.` para **`±10,6 p.p.`**, atingindo **`79,0%–90,8%`** de poder para superioridade em `ΔS ∈ [+20, +25] p.p.` e **`83,6%–98,6%`** para não inferioridade (`δ_NI = −5 p.p.`).
  - Pela identidade física $\text{CPS}_{F2}/\text{CPS}_{F0} = (\bar T_{F2}/\bar T_{F0})/(\bar S_{F2}/\bar S_{F0})$, com $\bar T_{F2}/\bar T_{F0} \approx 1,383$ e $p_0 = 0,40$, o ponto de equilíbrio de custo por sucesso exige **$\Delta S \ge +15,3$ p.p.** Além disso, a incerteza relativa do `CPS_reparo` (`±22%–29%` em `J = 48`) é declarada abertamente para que o responsável avalie no Gate se mantém o objetivo composto ou adota `S_funcional` como confirmatório e `CPS_reparo` como secundário econômico.
- **Congelamento e travamento programático:** `protocol/FROZEN_02C1.json` (`16ef1fd9...`) congelado com `160 passed` (`258 passed` no projeto completo); `step02c1.py` bloqueia automaticamente `smoke` e `generate` na ausência de `decisions/02C1.md`.

---

## 4. Preparação Preliminar do Passo 03 (RSM — Proposta Condicionada)

Documentada integralmente em `MORSM_AI_LOCAL/DESENHO_PRELIMINAR_03.md` (`12b60f47...`):
- Propõe fatores quantitativos controláveis (`temperature`, `top_p`, `max_new_tokens` inteiro) em desenho sequencial face-centrado (`α = 1`) ou I-ótimo blocado, evitando violação de fronteira física ($p \le 1$, $T > 0$) e proibindo converter `F0–F3` em escala contínua.
- Propõe GLMM binomial/logística regularizada para respostas binárias (`S_funcional`, `S_contrato`), modelo quadrático hierárquico em $\ln(T_{out})$ ou Gamma/log para tokens, regressão de dispersão para variabilidade em 3 níveis e formulação robusta preparatória sob restrição $Q_{\min}$ pré-especificada.
- Permanece **não congelado e bloqueado** até conclusão e decisão humana do Passo 02-C.1.

---

## 5. Artefatos Produzidos nesta Sessão e Estado de Parada

- Decisão e errata: `decisions/02C.md`, `MORSM_AI_ERRATA_02C_v1_0.md`, `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C_rev1.md`.
- Engenharia e protocolo 02-C.1 (sem LLM): `build_corpus_02c1.py`, `step02c1_power.py`, `step02c1_eval.py`, `step02c1.py`, `step02c1_report.py`, `tests/test_step02c1.py`, `PROTOCOL_02C1.md`, `protocol/FROZEN_02C1.json`, `data/corpus_02C1*.json`, `runs/planning_02C1_cpu/*`, `MORSM_AI_GATE_ENTRADA_02C1.md`.
- Preparação 03: `DESENHO_PRELIMINAR_03.md`.
- Novo handoff versionado (preservando v1): `reports/handoff_antigravity_v2_02c1/`.
- **Estado final:** **STOP NO GATE HUMANO 02-C.1.** Nenhuma inferência de LLM executada.
