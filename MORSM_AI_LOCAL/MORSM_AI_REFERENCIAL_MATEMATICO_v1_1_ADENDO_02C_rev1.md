# MORSM-AI — Referencial matemático v1.1, adendo 02-C (MAT-08) — Revisão editorial `rev1` (`02C-errata-1.0.0`)

**Versão:** `02C-analysis-1.0.0 / errata-1.0.0 (rev1)` · **Data:** 16/12/2026  
**Preservação:** não altera o Referencial v1.1 (`4f5a86222dc22f585be364b59fa125271584f73a630e31eea625ff67785ebec3`) nem o Adendo 02-C original (`MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C.md`, SHA-256 `3267cbee2e456a04e364e00424b3f81aa10db1f18b839cda993b191a5da64d09`), que permanece preservado.  
**Motivo (H01):** separar explicitamente na tabela de contrastes a parcela determinística de entrada (`T_in`, fixada pelo desenho do prompt) da parcela estocástica de saída (`T_out`, exploratória), evitando que `p_holm = 0,002` na soma `T = T_in + T_out` seja lido como descoberta estocástica sobre o modelo.

---

## 1. Classificação Epistêmica das Equações (MAT-08)

| Item | Classe | Conteúdo / Estado no 02-C local |
|---|---|---|
| $T_{jra}=T_{in,jra}+T_{out,jra}$ | identidade de medida | verificada em 144/144 tentativas (P05) |
| $\Delta T_{in,a:b}$ | diferença aritmética de desenho | determinada pelo prompt congelado de cada caso; **não sujeita a inferência estocástica** |
| $\widehat\Delta_{Y,a:b}=J^{-1}\sum_j R^{-1}\sum_r (Y_{jra}-Y_{jrb})$ | identidade (estimador) | calculado por caso, $J = 12$ ($R = 3$ sementes pareadas) |
| $R_{count},R_{any},R_{rate}$ | identidade de medida | ND quando $\sum_i b_i=0$ ou saída não determinada; **NA em B0 por construção** |
| $E_a=\sum T/\sum S$ | identidade de medida | razão de somas; ND quando $\sum S=0$ (inclui B0); inclui tentativas sem sucesso |
| Bootstrap por caso ($B=2000$, percentis 2,5 %/97,5 %) | método testado (descritivo) | condicionado a 12 casos intencionais; IC degenerado quando $\le 3$ casos não nulos |
| $\Delta_S(a:b)\neq 0$ (feedback) | hipótese testada (exploratória) | **inconclusiva** no 02-C ($p_{\text{Holm}}=1,000$ em todos os 5 contrastes) |
| $\Delta_{T_{out}}(a:b)\neq 0$ (efeito estocástico na saída) | análise exploratória | ver decomposição abaixo (sem ajuste de multiplicidade na leitura principal; Holm exploratório informado) |
| $S_{\le r}$, $E[T_{acum}]$ com várias tentativas | proposta não testada | o 02-C executou 1 tentativa por braço |

---

## 2. Evidência Observada por Braço (Campanha Local `02C_cuda`, CUDA FP16)

| Braço | n | S | taxa_S | S_estrito | T_in médio | T_out médio | T médio | E_a (tokens/sucesso) | Regressão oculta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| B0 | 36 | 0 | 0,000 | 0 | 0,000 | 0,000 | 0,000 | ND | NA por construção |
| F0 | 36 | 13 | 0,361 | 0 | 117,917 | 23,111 | 141,028 | 390,538 | 3/20 (pior caso 0,528) |
| F1 | 36 | 15 | 0,417 | 0 | 229,333 | 30,944 | 260,278 | 624,667 | 3/21 (pior caso 0,500) |
| F2 | 36 | 11 | 0,306 | 0 | 159,583 | 35,806 | 195,389 | 639,455 | 4/18 (pior caso 0,611) |
| F3 | 36 | 12 | 0,333 | 0 | 159,750 | 36,944 | 196,694 | 590,083 | 4/19 (pior caso 0,583) |

---

## 3. Contrastes Pareados com Decomposição Obrigatória $T = T_{in} + T_{out}$ ($J = 12$)

### 3.1 Desfecho primário de sucesso (`S`, com ajuste de Holm sobre os 5 contrastes)

| Contraste | ΔS | IC95% bootstrap | Casos (+/−/0) | p exato | p Holm (5) | Leitura |
|---|---:|---:|---|---:|---:|---|
| F1−F0 | +0,056 | [−0,222; +0,333] | 4 / 3 / 5 | 0,859 | 1,000 | Inconclusivo |
| F2−F0 | −0,056 | [−0,333; +0,222] | 3 / 4 / 5 | 0,859 | 1,000 | Inconclusivo |
| F3−F0 | −0,028 | [−0,306; +0,278] | 3 / 4 / 5 | 1,000 | 1,000 | Inconclusivo |
| F3−F2 | +0,028 | degenerado (1 não nulo) | 1 / 0 / 11 | 1,000 | 1,000 | Inconclusivo (ler só contagens) |
| F1−F3 | +0,083 | degenerado (3 não nulos) | 3 / 0 / 9 | 0,250 | 1,000 | Inconclusivo (ler só contagens) |

### 3.2 Decomposição de tokens: entrada aritmética (`T_in`) vs. saída estocástica (`T_out`) vs. soma (`T`)

| Contraste | ΔT_in (aritmético, sem teste) | ΔT_out (exploratório) | IC95% ΔT_out (exploratório) | Casos ΔT_out (+/−/0) | p exato ΔT_out | p Holm exploratório ΔT_out (5) | ΔT = ΔT_in + ΔT_out | Nota sobre teste original em T |
|---|---:|---:|---:|---|---:|---:|---:|---|
| F1−F0 | +111,417 | +7,833 | [+4,028; +11,778] | 11 / 0 / 1 | 0,0010 | 0,0049 | +119,250 | `p_Holm(T)=0,0024` preservado no registro original, porém dominado por `ΔT_in` determinístico (não inferencial) |
| F2−F0 | +41,667 | +12,694 | [+6,499; +19,446] | 11 / 0 / 1 | 0,0010 | 0,0049 | +54,361 | `p_Holm(T)=0,0024` dominado por `ΔT_in` determinístico |
| F3−F0 | +41,833 | +13,833 | [+6,972; +21,056] | 11 / 0 / 1 | 0,0010 | 0,0049 | +55,667 | `p_Holm(T)=0,0024` dominado por `ΔT_in` determinístico |
| F3−F2 | +0,167 | +1,139 | [−1,528; +4,694] | 4 / 3 / 5 | 0,7031 | 0,7031 | +1,306 | `p_Holm(T)=0,5962` (entradas praticamente iguais por construção) |
| F1−F3 | +69,583 | −6,000 | [−12,002; −1,249] | 1 / 5 / 6 | 0,0625 | 0,1250 | +63,583 | `p_Holm(T)=0,0024` dominado por `ΔT_in` determinístico; em `T_out`, `p_Holm = 0,1250` |

**Nota do analisador estatístico (Friedman por blocos, $J = 12$):**
- `S`: $\chi^2_F = 2,946$, $p = 0,400$ (`0,399959`).
- `T`: $\chi^2_F = 32,800$, $p < 0,001$ (`3,549 × 10⁻⁷`; reflete sobretudo a diferença aritmética de `T_in`).
- `T_out` (exploratório): $\chi^2_F = 24,474$, $p < 0,001$ (`1,989 × 10⁻⁵`).

**Limite:** todos os intervalos são descritivos e condicionados aos 12 casos construídos (4 famílias × 3 casos) e a um único modelo local (`Qwen2.5-Coder-1.5B-Instruct`, CUDA FP16); não implicam cobertura populacional nem generalização a outros modelos ou ao Claude Code.
