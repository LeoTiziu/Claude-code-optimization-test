# SCIENTIFIC REVIEW CURRENT STEP — Passo 02-C.1 v2 (`02C1-local-1.1.0`)

**Estado computacional:** `COMPUTACIONAL_COMPLETO` (`864/864` tentativas válidas, perfil único GPU CUDA FP16, `G01–G08 = OK` no piloto 288 e no final 864)
**Estado científico:** `REVISÃO HUMANA PENDENTE` · **STOP antes do Passo 03 (RSM).**

---

## 1. Achado Primário Confirmatório (Negativo Genuíno)

Sob o critério congelado `02C1-analysis-1.1.0` (`F2 − F0` em `S_funcional`), o veredito é **`INFERIORIDADE_FUNCIONAL_F2_VS_F0`**:
- **Taxas funcionais (`n = 216` por braço):** `F0 = 44,4%` (`96/216`) > `F3 = 35,2%` (`76/216`) ≈ `F1 = 34,7%` (`75/216`) > `F2 = 31,0%` (`67/216`). `S_estrito = 0/216` em todos os braços (100% das saídas extraíveis vieram em cerca Markdown).
- **Contraste primário pareado por caso (`J = 72`):** `ΔS_funcional(F2 − F0) = −13,43 p.p.`, `IC95% = [−21,76; −4,63] p.p.`, casos `+/−/0 = 7/26/39`, `p_pareado` bilateral = `0,0040`, `p_Holm(5) = 0,0200`.
- **Sensibilidade cluster por família (`G = 12`):** `IC95% = [−24,54; −2,78] p.p.`, famílias `+/−/0 = 1/9/2`, `p_exato(2^12)` bilateral = `0,0488`, `p_Holm_fam(5) = 0,2441`. A direção negativa mantém-se em 100% dos recortes `Leave-One-Family-Out` (`−17,17` a `−10,10 p.p.`).
- **Estrutura de dependência intra-família:** `ICC(1)` ANOVA por braço em `S_funcional` = `0,37` a `0,56` (`η² = 0,45` a `0,61`); nas **diferenças pareadas** `F2 − F0`, `ICC(1) = 0,136`, `DEFF = 1,68` (`√DEFF = 1,30`), explicando exatamente o alargamento de `1,27×` do IC95% por família.
- **Não inferioridade secundária (`−5 p.p.`):** falhou (`False`; limite inferior `−21,76 p.p.`).
- **Eficiência econômica secundária (`CPS_reparo`):** `F0` venceu por ampla margem (`306,3` tokens/sucesso) contra `F3` (`536,2`; `+75,1%`), `F2` (`652,8`; `+113,2%`, `IC95% caso [+66,4%; +175,8%]`) e `F1` (`749,2`; `+144,6%`). `B0` tem `CPS = ND` e regressão `NA`.

---

## 2. Achados Positivos, Negativos e Inconclusivos (Relato Simétrico)

- **Negativos claros:** `F2` foi inferior a `F0` em `S_funcional` (`−13,43 p.p.`), `S_contrato` (`−19,44 p.p.`, `p_Holm_fam = 0,0439`), `S_extraivel` (`−13,43 p.p.`, `p_Holm_fam = 0,0312`), `T_out` (`+28,78` tokens, `12/12` famílias) e `CPS_reparo` (`+113,15%`). No Pareto empírico descritivo, `F0` dominou estritamente `F1`, `F2` e `F3`.
- **Inconclusivos:** `F1 − F0` (`−9,72 p.p.`, `p_Holm = 0,1032`) e `F3 − F0` (`−9,26 p.p.`, `p_Holm = 0,1032`) em `S_funcional` após correção de Holm (ambos negativos pontualmente); `F3 − F2` em `S_funcional` (`+4,17 p.p.`, `IC95% caso [+0,00; +8,80]`, `p = 0,1080`, `p_exato_fam = 0,1953`); `F1 − F3` em `S_funcional` (`−0,46 p.p.`, `p = 1,0000`).
- **Positivo específico de formato (`F3` JSON compacto vs. `F2` texto natural, mesmos campos):** `F3` superou `F2` em `T_out` (`−18,51` tokens, `12/12` famílias, `p_Holm_fam = 0,0024`), `S_extraivel` (`+10,65 p.p.`, `11/12` famílias, `p_Holm_fam = 0,0146`), `S_contrato` (`+8,80 p.p.`, `p_Holm = 0,0096`, marginal em família `p_Holm_fam = 0,0625`) e `CPS_reparo` (`−17,86%`, `IC95% família [−31,79%; −5,87%]`).

---

## 3. Diagnóstico Mecanístico (Pós-Hoc Exploratório) e Proxies de Redundância (Fase 1)

1. **Quebra da restrição estrutural sob feedback (`invalida_estrutura`):** apesar de o prompt pedir explicitamente uma única instrução `return`, qualquer bloco de falha de teste mais que dobrou `invalida_estrutura` (`F0 = 28` vs. `F1 = 69`, `F2 = 60`, `F3 = 61`), predominantemente por reescritas multi-linha (`xs.sort(); return ...` ou `Assign+Return`).
2. **Explosão de prosa específica de texto natural (`F2`):** `F2` quase triplicou `H_policy_first` (`1,239` vs. `0,470` em `F0`), dobrou `T_out` (`53,3` vs. `24,6`) e elevou truncamentos (`22/216` vs. `0/216` em `F0` e `5/216` em `F3`) e respostas com prosa externa (`single_fenced_block`: `F2 = 55` vs. `F3 = 17`, `F0 = 3`, `F1 = 1`).
3. **Proxies de redundância (Fase 1 — NÃO `RI_validada`):** `out_trigram_repeat_media` (`F0=0,0290`, `F1=0,0327`, `F2=0,0437`, `F3=0,0337`) e `out_prose_char_ratio_media` (`0,2084`, `0,1980`, `0,3827`, `0,2481` — sujeito ao piso basal de cerca `~0,20` e ao viés de seleção de `39` não extraíveis em `F2`, ressalva M02). Não devem ser tratados como medida validada de redundância.

---

## 4. Implicação Direta para o Passo 03 (RSM — Não Iniciado)

Como o Passo 02-C.1 v2 refutou a superioridade funcional de `F2` sobre `F0` em `Qwen2.5-Coder-1.5B-Instruct` (e revelou que formato JSON compacto `F3` supera texto natural `F2` em extratibilidade e tokens, mas ainda perde para `F0` sob contrato de `return` único), **o Passo 03 (RSM) não deve partir da premissa de que feedback textual melhora reparo neste modelo**. A decisão sobre redesenho do contrato/prompt de feedback, mudança de modelo/escala ou entrada no Passo 03 pertence exclusivamente à revisão humana.
