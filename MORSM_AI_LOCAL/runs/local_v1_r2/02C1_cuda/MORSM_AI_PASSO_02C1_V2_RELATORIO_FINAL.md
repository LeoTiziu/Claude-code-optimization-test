# MORSM-AI — Passo 02-C.1 v2: Relatório Científico Final (Execução Local)

**Protocolo:** `02C1-local-1.1.0` · **Avaliador:** `02C1-eval-1.0.0` · **Extrator:** `02C1-extract-1.0.0` · **Análise:** `02C1-analysis-1.1.0` · **Relatório:** `02C1-writer-1.1.0`
**Data UTC:** `2026-12-16T22:31:17Z` · **Emenda técnica congelada (D72):** `protocol/FROZEN_02C1_v2_amend1.json` (`aa840db4242123cceade54b9b81a7de6fef2d3805183e3f1800792dba5bfbb4b`)
**Autorização humana:** `decisions/02C1.md` (`5de3fa28b10d3cbcee7be9d00ca633558254bb34d868899075df01263d1919a9`) · **Escopo v2:** `decisions/ESCOPO_V2.md`
**Estado computacional:** **COMPUTACIONAL_COMPLETO** (864/864 tentativas válidas) · **Estado científico:** **REVISÃO HUMANA PENDENTE** · **STOP antes do Passo 03.**

---

## 1. Ambiente, Modelo, Orçamento e Gates Operacionais
- **Modelo congelado:** `Qwen/Qwen2.5-Coder-1.5B-Instruct`, revisão `2e1fd397ee46e1388853d2af2c993145b0f1098a`, template SHA-256 `cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f`.
- **Perfil efetivo (único em 864/864):** `cuda` / `torch.float16` — `NVIDIA GeForce RTX 5070 Laptop GPU`, PyTorch `2.14.1+cu130`, Transformers `4.57.1`, Python `3.11.9`. **Fallback CPU não acionado.**
- **Smoke isolado (não científico):** `smoke/02C1_v2_cuda_20261216/smoke.json` — `status = ok`, `288/288` prompts válidos, `determinism_same_seed = True`, `filter_delta = 1.075e-06`.
- **Orçamento efetivo vs. teto autorizado (`PROTOCOL_02C1_v2.md`):** chamadas = `864 + 2 smoke = 866 / 910` (`0` retries técnicos usados de 44 autorizados); tokens totais = `170.088 / 382.800` (abaixo do esperado ~207.360); tempo GPU efetivo de geração = `10,12 min` + avaliação `0,56 s`.
- **Integridade das dependências v1 importadas (`step02c1.py`, `step02c1_report.py`):** verificados bit-a-bit idênticos a `protocol/FROZEN_02C1.json` (`step02c1.py`: `f43070354c01…`, `step02c1_report.py`: `acf49d23cc74…`, cópia incluída em `repro/`).
- **Gate do piloto R0 (288 tentativas):**
```text
GATE PILOTO R0 (288 tentativas) — ok=true
G01 [OK] Cardinalidade e unicidade de run_id: esperado=288 encontrado=288
G02 [OK] Contabilidade de tokens T = T_in + T_out e |ids|: erros=0
G03 [OK] Regra EOS/truncamento = analysis_core.truncation_expected: erros=0
G04 [OK] Perfil único de hardware/dtype (sem mistura GPU/CPU): perfis=[('cuda', 'torch.float16')]
G05 [OK] Zero vazamento de testes ocultos nos prompts: vazamentos=0
G06 [OK] Avaliação 02C1-eval-1.0.0 completa e taxonomia válida: erros=0
G07 [OK] Pareamento completo (cada caso x semente com F0–F3): blocos=72/72
G08 [OK] Sem intenções órfãs em attempts/: orfas=0
```
- **Gate final (864 tentativas — piloto integrado sem nenhuma alteração de protocolo):**
```text
GATE FINAL (864 tentativas — piloto R0 integrado sem alteração) — ok=true
G01 [OK] Cardinalidade e unicidade de run_id: esperado=864 encontrado=864
G02 [OK] Contabilidade de tokens T = T_in + T_out e |ids|: erros=0
G03 [OK] Regra EOS/truncamento = analysis_core.truncation_expected: erros=0
G04 [OK] Perfil único de hardware/dtype (sem mistura GPU/CPU): perfis=[('cuda', 'torch.float16')]
G05 [OK] Zero vazamento de testes ocultos nos prompts: vazamentos=0
G06 [OK] Avaliação 02C1-eval-1.0.0 completa e taxonomia válida: erros=0
G07 [OK] Pareamento completo (cada caso x semente com F0–F3): blocos=216/216
G08 [OK] Sem intenções órfãs em attempts/: orfas=0
```

---

## 2. Desempenho por Braço (Desacoplamento Formato × Conteúdo e Eficiência)

| strategy | n | S_estrito | taxa_S_estrito | S_contrato | taxa_S_contrato | S_extraivel | taxa_S_extraivel | S_funcional | taxa_S_funcional | taxa_S_funcional_entre_extraiveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | 216 | 0 | 0,000 | 0 | 0,000 | 216 | 1,000 | 0 | 0,000 | 0,000 |
| F0 | 216 | 0 | 0,000 | 94 | 0,435 | 206 | 0,954 | 96 | 0,444 | 0,466 |
| F1 | 216 | 0 | 0,000 | 75 | 0,347 | 202 | 0,935 | 75 | 0,347 | 0,371 |
| F2 | 216 | 0 | 0,000 | 52 | 0,241 | 177 | 0,819 | 67 | 0,310 | 0,379 |
| F3 | 216 | 0 | 0,000 | 71 | 0,329 | 200 | 0,926 | 76 | 0,352 | 0,380 |

> **Explicação de `S_estrito = 0` em `864/864`:** o modelo retornou `0` respostas em código cru sem cerca (`extraction_mode`: `raw_code = 0`, `full_fence = 709`, `single_fenced_block = 76`, `none = 79`). Todas as saídas extraíveis vieram envoltas em cercas Markdown.

### 2.1 Recursos, CPS_reparo (razão de somas) e Regressão Funcional Oculta

| strategy | T_in_media | T_out_media | T_media | T_soma | CPS_reparo | reg_oc_any | reg_oc_den | reg_oc_pior_caso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | 0,000 | 0,000 | 0,000 | 0 | ND | NA | NA | NA |
| F0 | 111,569 | 24,551 | 136,120 | 29402 | 306,271 | 10 | 177 | 0,227 |
| F1 | 230,639 | 29,514 | 260,153 | 56193 | 749,240 | 9 | 132 | 0,431 |
| F2 | 149,167 | 53,329 | 202,495 | 43739 | 652,821 | 6 | 116 | 0,491 |
| F3 | 153,861 | 34,815 | 188,676 | 40754 | 536,237 | 7 | 138 | 0,394 |

> **Nota de protocolo (`B0`):** `B0` (sem retry, `T = 0`, `S_funcional = 0`) possui `CPS_reparo = ND` (`ΣS = 0`) e regressões = `NA` por construção (nenhuma edição executada).
> **Nota de denominador de regressão oculta (definição congelada vs. casos em risco `reg_conf_base > 0`):** `reg_oc_den` na tabela congelada inclui todas as tentativas determinadas (mesmo aquelas em que o código inicial já falhava todos os 6 testes ocultos, tornando regressão impossível), e `reg_oc_pior_caso` conta todas as indeterminadas como regressão. Condicionando estritamente aos casos em risco (`reg_conf_base > 0`): `F0`: `10/126` (7,9%) sobre casos em risco (`base > 0`, `3/39` indeterminadas tinham `base = 0`); `F1`: `9/92` (9,8%) sobre casos em risco (`base > 0`, `14/84` indeterminadas tinham `base = 0`); `F2`: `6/83` (7,2%) sobre casos em risco (`base > 0`, `21/100` indeterminadas tinham `base = 0`); `F3`: `7/98` (7,1%) sobre casos em risco (`base > 0`, `14/78` indeterminadas tinham `base = 0`).

### 2.2 Desfechos Secundários Adicionais Pré-Registrados (Avaliador Histórico `ext0`, Regressões Públicas, Latência e Entropia)

| strategy | n | S_hist_ext0 | taxa_S_hist_ext0 | S_contrato | taxa_S_contrato | reg_pub_any | reg_pub_den | reg_pub_pior_caso | gen_s_media | gen_s_mediana | gen_s_soma | H_raw_first_media | H_policy_first_media |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F0 | 216 | 20 | 0,093 | 94 | 0,435 | 11 | 177 | 0,231 | 0,489 | 0,440 | 105,672 | 2,153 | 0,470 |
| F1 | 216 | 17 | 0,079 | 75 | 0,347 | 10 | 132 | 0,435 | 0,587 | 0,480 | 126,760 | 2,590 | 0,478 |
| F2 | 216 | 11 | 0,051 | 52 | 0,241 | 8 | 116 | 0,500 | 1,040 | 0,682 | 224,674 | 2,589 | 1,239 |
| F3 | 216 | 16 | 0,074 | 71 | 0,329 | 8 | 138 | 0,398 | 0,694 | 0,489 | 149,830 | 2,622 | 0,815 |

> **Observação descritiva:** a comparação determinística `S_hist_ext0` (`extended=False`) vs. `S_contrato` (`extended=True`) confirma o salto estrutural esperado pelo conjunto de operadores de fatiamento/ordenação do corpus v2; `H_policy_first` saltou em `F2` (`1,239` vs. `0,470` em `F0`), coerente com a maior incerteza inicial e explosão de prosa em `F2`.

![Desacoplamento Formato x Conteúdo](figures/G01_sucesso_desacoplado.png)

![Decomposição de Tokens e CPS](figures/G04_tokens_decomposicao_cps.png)

---

## 3. Objetivo Primário e Contrastes Pareados (Unidade = Caso, J = 72)

- **Veredito primário congelado (`F2 − F0` em `S_funcional`):** **`INFERIORIDADE_FUNCIONAL_F2_VS_F0`** (resultado negativo genuíno: `F2` apresentou desempenho funcional significativamente inferior a `F0`).
- **Estimativa pareada por caso (`J = 72`):** `ΔS_funcional(F2 − F0) = −13,43 p.p.` (`IC95% bootstrap = [−21,76; −4,63] p.p.`, casos `+/−/0 = 7/26/39`, `p_pareado` bilateral = `0,0040`, `p_Holm(5) = 0,0200`).
- **Sensibilidade cluster por família (`G = 12`, dependência intra-família):** `IC95% cluster família = [−24,54; −2,78] p.p.`, famílias `+/−/0 = 1/9/2`, `p_exato(2^12)` bilateral = `0,0488`, `p_Holm_fam(5) = 0,2441` (concordância direcional e `p_exato < 0,05`: `True`; após correção de Holm em 5 contrastes no nível de 12 famílias: `False`).
- **Nota sobre bilateralidade dos testes:** `p_pareado` (Monte Carlo, `10.000` inversões de sinal) e `p_exato_2p12` (`2^12 = 4.096` inversões exatas) são **bilaterais**, enquanto a regra de superioridade (`IC95%_inf > 0`) equivale a teste unilateral a `α = 0,025`.
- **Não inferioridade secundária (`δ_NI = −5 p.p.`):** **`False`** (limite inferior por caso = `−21,76 p.p.`).
- **Eficiência econômica secundária (`CPS_reparo` relativo `F2 − F0`):** `ΔCPS% = +113,15%` (`IC95% caso = [+66,38%; +175,77%]`; `IC95% cluster família = [+56,76%; +250,46%]`; `652,8` vs. `306,3` tokens/sucesso). Meta `−10%` é referência prospectiva, não gate confirmatório.
- **Contraste puro de formato (`F3 − F2`, mesmos campos em JSON compacto vs. texto natural):** em `S_funcional`, `Δ = +4,17 p.p.` (`IC95% caso [+0,00; +8,80] p.p.`, `p_pareado = 0,1080`, `p_Holm = 0,2160`; `IC95% família [−0,46; +9,26] p.p.`, `p_exato = 0,1953`, `p_Holm_fam = 0,4219` — **inconclusivo** em sucesso funcional); porém `F3` superou `F2` em **`S_extraivel`** (`+10,65 p.p.`, `p_Holm = 0,0005`, `p_exato = 0,0029`, `p_Holm_fam = 0,0146`, `11/12` famílias), **`S_contrato`** (`+8,80 p.p.`, `p_Holm = 0,0096`, `p_exato = 0,0156`, `p_Holm_fam = 0,0625` — marginal após Holm no nível família), **`T_out`** (`−18,51` tokens, `p_Holm = 0,0005`, `p_Holm_fam = 0,0024`, `12/12` famílias) e **`CPS_reparo`** (`−17,86%`, `IC95% caso [−28,43%; −5,83%]`, `IC95% família [−31,79%; −5,87%]`).
- **Outros braços com feedback (`F1 − F0` e `F3 − F0`):** ambos negativos em `S_funcional` (`−9,72 p.p.` e `−9,26 p.p.`, `p_pareado = 0,0299` e `0,0258`, não significativos após Holm em 5 contrastes: `p_Holm = 0,1032` / `0,1032` e `p_Holm_fam = 0,4141` / `0,4219`) e piores em `CPS_reparo` (`+144,63%` e `+75,09%`).

### 3.1 Tabela Completa de Contrastes Pareados por Caso (`J = 72`)

> **Notas metodológicas sobre o CSV congelado `contrastes_pareados.csv` (produzido por `step02c1_report.py`, não alterado):** (i) o campo `nota` repete o texto de diferença determinística tanto em `T_in` quanto em `T`; esclarece-se que apenas **`T_in`** é puramente aritmético por desenho do prompt, enquanto **`T = T_in + T_out`** combina a componente aritmética `T_in` com a componente estocástica `T_out` (inferência nas linhas de `T_out`); (ii) a coluna `papel_metrica` no CSV carrega o rótulo herdado `economica_primaria` em `F2-F0 / CPS_reparo_relativo` (da v1), porém sob o Protocolo v2 (`decisao_primaria_v2.json`) `CPS_reparo` é estritamente **secundário**; (iii) células sem aplicabilidade estatística por construção são exibidas como `NA` (reservando `ND` para indeterminação real) e notas vazias como `—`.

| contraste | metrica | delta | ic95_inf | ic95_sup | casos_pos | casos_neg | casos_zero | p_pareado | p_holm_5 | nota |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F2-F0 | S_funcional | -0,1343 | -0,2176 | -0,0463 | 7 | 26 | 39 | 0,0040 | 0,0200 | — |
| F1-F0 | S_funcional | -0,0972 | -0,1759 | -0,0139 | 6 | 22 | 44 | 0,0299 | 0,1032 | — |
| F3-F0 | S_funcional | -0,0926 | -0,1713 | -0,0139 | 7 | 21 | 44 | 0,0258 | 0,1032 | — |
| F3-F2 | S_funcional | 0,0417 | 0,0000 | 0,0880 | 14 | 5 | 53 | 0,1080 | 0,2160 | — |
| F1-F3 | S_funcional | -0,0046 | -0,0370 | 0,0278 | 4 | 6 | 62 | 1,0000 | 1,0000 | — |
| F2-F0 | S_contrato | -0,1944 | -0,2778 | -0,1065 | 5 | 32 | 35 | 0,0001 | 0,0005 | — |
| F1-F0 | S_contrato | -0,0880 | -0,1667 | -0,0046 | 6 | 22 | 44 | 0,0442 | 0,0884 | — |
| F3-F0 | S_contrato | -0,1065 | -0,1852 | -0,0278 | 6 | 23 | 43 | 0,0090 | 0,0270 | — |
| F3-F2 | S_contrato | 0,0880 | 0,0370 | 0,1390 | 17 | 2 | 53 | 0,0024 | 0,0096 | — |
| F1-F3 | S_contrato | 0,0185 | -0,0185 | 0,0603 | 6 | 5 | 61 | 0,5104 | 0,5104 | — |
| F2-F0 | S_extraivel | -0,1343 | -0,1898 | -0,0833 | 3 | 26 | 43 | 0,0001 | 0,0005 | — |
| F1-F0 | S_extraivel | -0,0185 | -0,0463 | 0,0093 | 3 | 7 | 62 | 0,3428 | 0,6855 | — |
| F3-F0 | S_extraivel | -0,0278 | -0,0602 | 0,0046 | 4 | 10 | 58 | 0,1772 | 0,5315 | — |
| F3-F2 | S_extraivel | 0,1065 | 0,0602 | 0,1574 | 22 | 3 | 47 | 0,0001 | 0,0005 | — |
| F1-F3 | S_extraivel | 0,0093 | -0,0231 | 0,0417 | 7 | 5 | 60 | 0,7806 | 0,7806 | — |
| F2-F0 | T_in | 37,5972 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F1-F0 | T_in | 119,0694 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F3-F0 | T_in | 42,2917 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F3-F2 | T_in | 4,6944 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F1-F3 | T_in | 76,7778 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F2-F0 | T_out | 28,7778 | 23,6065 | 34,3937 | 61 | 2 | 9 | 0,0001 | 0,0005 | — |
| F1-F0 | T_out | 4,9630 | 2,5693 | 7,8019 | 41 | 7 | 24 | 0,0001 | 0,0005 | — |
| F3-F0 | T_out | 10,2639 | 6,6201 | 14,2133 | 45 | 5 | 22 | 0,0001 | 0,0005 | — |
| F3-F2 | T_out | -18,5139 | -23,8103 | -13,6197 | 7 | 50 | 15 | 0,0001 | 0,0005 | — |
| F1-F3 | T_out | -5,3009 | -8,6065 | -2,3703 | 13 | 23 | 36 | 0,0010 | 0,0010 | — |
| F2-F0 | T | 66,3750 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F1-F0 | T | 124,0324 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F3-F0 | T | 52,5556 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F3-F2 | T | -13,8194 | NA | NA | 28 | 44 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F1-F3 | T | 71,4769 | NA | NA | 72 | 0 | 0 | NA | NA | Diferença determinada pelo desenho do prompt (sem inferência estocástica) |
| F2-F0 | CPS_reparo_relativo | 1,1315 | 0,6638 | 1,7577 | NA | NA | NA | NA | NA | razão de somas pareada por caso (bootstrap percentílico) |
| F1-F0 | CPS_reparo_relativo | 1,4463 | 0,9756 | 2,0861 | NA | NA | NA | NA | NA | razão de somas pareada por caso (bootstrap percentílico) |
| F3-F0 | CPS_reparo_relativo | 0,7509 | 0,4227 | 1,1835 | NA | NA | NA | NA | NA | razão de somas pareada por caso (bootstrap percentílico) |
| F3-F2 | CPS_reparo_relativo | -0,1786 | -0,2843 | -0,0583 | NA | NA | NA | NA | NA | razão de somas pareada por caso (bootstrap percentílico) |
| F1-F3 | CPS_reparo_relativo | 0,3972 | 0,2624 | 0,5417 | NA | NA | NA | NA | NA | razão de somas pareada por caso (bootstrap percentílico) |

### 3.2 Sensibilidade à Dependência Intra-Família (`G = 12` Famílias)

| contraste | metrica | delta | ic95_cluster_fam_inf | ic95_cluster_fam_sup | familias_pos | familias_neg | familias_zero | p_exato_2p12 | p_holm_5_fam |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F2-F0 | S_funcional | -0,1343 | -0,2454 | -0,0278 | 1 | 9 | 2 | 0,0488 | 0,2441 |
| F1-F0 | S_funcional | -0,0972 | -0,1991 | -0,0046 | 1 | 9 | 2 | 0,1035 | 0,4141 |
| F3-F0 | S_funcional | -0,0926 | -0,1944 | 0,0185 | 1 | 7 | 4 | 0,1406 | 0,4219 |
| F3-F2 | S_funcional | 0,0417 | -0,0046 | 0,0926 | 6 | 4 | 2 | 0,1953 | 0,4219 |
| F1-F3 | S_funcional | -0,0046 | -0,0370 | 0,0324 | 1 | 3 | 8 | 1,0000 | 1,0000 |
| F2-F0 | S_contrato | -0,1944 | -0,3056 | -0,0880 | 1 | 10 | 1 | 0,0088 | 0,0439 |
| F1-F0 | S_contrato | -0,0880 | -0,1852 | 0,0046 | 1 | 9 | 2 | 0,1270 | 0,2539 |
| F3-F0 | S_contrato | -0,1065 | -0,1992 | -0,0046 | 1 | 9 | 2 | 0,0762 | 0,2285 |
| F3-F2 | S_contrato | 0,0880 | 0,0370 | 0,1435 | 7 | 0 | 5 | 0,0156 | 0,0625 |
| F1-F3 | S_contrato | 0,0185 | -0,0185 | 0,0602 | 3 | 1 | 8 | 0,6250 | 0,6250 |
| F2-F0 | S_extraivel | -0,1343 | -0,2037 | -0,0648 | 1 | 9 | 2 | 0,0078 | 0,0312 |
| F1-F0 | S_extraivel | -0,0185 | -0,0509 | 0,0139 | 1 | 4 | 7 | 0,4375 | 0,9141 |
| F3-F0 | S_extraivel | -0,0278 | -0,0694 | 0,0093 | 3 | 5 | 4 | 0,3047 | 0,9141 |
| F3-F2 | S_extraivel | 0,1065 | 0,0648 | 0,1481 | 11 | 1 | 0 | 0,0029 | 0,0146 |
| F1-F3 | S_extraivel | 0,0093 | -0,0278 | 0,0463 | 6 | 4 | 2 | 0,8086 | 0,9141 |
| F2-F0 | T_out | 28,7778 | 21,3288 | 37,1668 | 12 | 0 | 0 | 0,0005 | 0,0024 |
| F1-F0 | T_out | 4,9630 | 2,5133 | 7,7778 | 10 | 2 | 0 | 0,0039 | 0,0078 |
| F3-F0 | T_out | 10,2639 | 7,6890 | 13,2131 | 12 | 0 | 0 | 0,0005 | 0,0024 |
| F3-F2 | T_out | -18,5139 | -25,0233 | -12,6666 | 0 | 12 | 0 | 0,0005 | 0,0024 |
| F1-F3 | T_out | -5,3009 | -8,0233 | -2,5925 | 3 | 9 | 0 | 0,0059 | 0,0078 |
| F2-F0 | T_in | 37,5972 | NA | NA | 12 | 0 | 0 | NA | NA |
| F1-F0 | T_in | 119,0694 | NA | NA | 12 | 0 | 0 | NA | NA |
| F3-F0 | T_in | 42,2917 | NA | NA | 12 | 0 | 0 | NA | NA |
| F3-F2 | T_in | 4,6944 | NA | NA | 12 | 0 | 0 | NA | NA |
| F1-F3 | T_in | 76,7778 | NA | NA | 12 | 0 | 0 | NA | NA |
| F2-F0 | CPS_reparo_relativo | 1,1315 | 0,5676 | 2,5046 | NA | NA | NA | NA | NA |
| F1-F0 | CPS_reparo_relativo | 1,4463 | 0,9492 | 2,6187 | NA | NA | NA | NA | NA |
| F3-F0 | CPS_reparo_relativo | 0,7509 | 0,3261 | 1,6459 | NA | NA | NA | NA | NA |
| F3-F2 | CPS_reparo_relativo | -0,1786 | -0,3179 | -0,0587 | NA | NA | NA | NA | NA |
| F1-F3 | CPS_reparo_relativo | 0,3972 | 0,2457 | 0,5397 | NA | NA | NA | NA | NA |

![Contrastes Caso vs Cluster Família](figures/G03_contrastes_caso_vs_familia.png)

---

## 4. Heterogeneidade por Família, LOFO, Variância em 3 Níveis, ICC(1) ANOVA e Piloto vs. Restante

### 4.0 Taxa `S_funcional` por Família (`12 famílias × 4 braços`, `n = 18` tentativas/célula)

| family | difficulty | F0 | F1 | F2 | F3 | delta_F2_F0 | delta_F3_F2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BOT2_DIFF | low | 0,556 | 0,222 | 0,056 | 0,222 | -0,500 | 0,167 |
| GAP_ENDS | high | 0,222 | 0,167 | 0,222 | 0,167 | 0,000 | -0,056 |
| INNER_MEAN | high | 0,389 | 0,389 | 0,333 | 0,389 | -0,056 | 0,056 |
| MEDIAN_ODD | medium | 0,778 | 0,722 | 0,611 | 0,556 | -0,167 | -0,056 |
| MID3_ASC | high | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 |
| SPAN | low | 1,000 | 0,944 | 0,833 | 1,000 | -0,167 | 0,167 |
| SUM_EXCEPT_MAX | low | 0,278 | 0,000 | 0,056 | 0,000 | -0,222 | -0,056 |
| TAIL_DESC | medium | 0,167 | 0,444 | 0,444 | 0,500 | 0,278 | 0,056 |
| TOP2_MEAN | high | 0,389 | 0,333 | 0,167 | 0,333 | -0,222 | 0,167 |
| TOP3_SUM | medium | 0,944 | 0,833 | 0,833 | 0,944 | -0,111 | 0,111 |
| TRIM_RANGE | medium | 0,444 | 0,056 | 0,056 | 0,056 | -0,389 | 0,000 |
| TRIM_SUM | medium | 0,167 | 0,056 | 0,111 | 0,056 | -0,056 | -0,056 |

### 4.1 Leave-One-Family-Out (`F2 − F0` em `S_funcional`)

| familia_excluida | delta_F2_F0_na_familia | delta_F2_F0_sem_familia | n_familias_restantes |
| --- | --- | --- | --- |
| BOT2_DIFF | -0,5000 | -0,1010 | 11 |
| GAP_ENDS | 0,0000 | -0,1465 | 11 |
| INNER_MEAN | -0,0556 | -0,1414 | 11 |
| MEDIAN_ODD | -0,1667 | -0,1313 | 11 |
| MID3_ASC | 0,0000 | -0,1465 | 11 |
| SPAN | -0,1667 | -0,1313 | 11 |
| SUM_EXCEPT_MAX | -0,2222 | -0,1263 | 11 |
| TAIL_DESC | 0,2778 | -0,1717 | 11 |
| TOP2_MEAN | -0,2222 | -0,1263 | 11 |
| TOP3_SUM | -0,1111 | -0,1364 | 11 |
| TRIM_RANGE | -0,3889 | -0,1111 | 11 |
| TRIM_SUM | -0,0556 | -0,1414 | 11 |

### 4.2 Decomposição de Variância em 3 Níveis (`ddof = 0`), $\eta^2$ e `ICC(1)` ANOVA por Braço

> **Nota estatística (M01):** `eta2_entre_familias_ddof0` (`v_fam / (v_fam + e_f_v_i)`) é a fração descritiva ingênua (`η²`) das médias de caso; `ICC1_ANOVA_casos` é o estimador não-viesado `ICC(1)` de ANOVA one-way de efeitos aleatórios (`(MSB − MSW) / (MSB + (m − 1)·MSW)` com `m = 6`), variando em `S_funcional` de `0,366` a `0,558` (`η²`: `0,450` a `0,611`).

| metrica | strategy | Var_total_ddof0 | E_F_E_I_Var_seed | E_F_Var_I_E_seed | Var_F_E_I_E_seed | soma_componentes | eta2_entre_familias_ddof0 | ICC1_ANOVA_casos | DEFF_casos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S_funcional | F0 | 0,2469 | 0,0401 | 0,1137 | 0,0931 | 0,2469 | 0,4502 | 0,3662 | 2,8312 |
| S_funcional | F1 | 0,2267 | 0,0494 | 0,0769 | 0,1004 | 0,2267 | 0,5662 | 0,5049 | 3,5246 |
| S_funcional | F2 | 0,2140 | 0,0679 | 0,0615 | 0,0846 | 0,2140 | 0,5792 | 0,5203 | 3,6013 |
| S_funcional | F3 | 0,2281 | 0,0494 | 0,0694 | 0,1092 | 0,2281 | 0,6113 | 0,5581 | 3,7907 |
| T_out | F0 | 68,4974 | 21,0988 | 17,6011 | 29,7976 | 68,4974 | 0,6287 | 0,5785 | 3,8924 |
| T_out | F1 | 437,5091 | 270,4722 | 115,2971 | 51,7398 | 437,5091 | 0,3098 | 0,1944 | 1,9719 |
| T_out | F2 | 1428,1003 | 849,8735 | 318,5599 | 259,6669 | 1428,1003 | 0,4491 | 0,3648 | 2,8241 |
| T_out | F3 | 734,9842 | 419,1019 | 245,5226 | 70,3597 | 734,9842 | 0,2227 | 0,0858 | 1,4290 |
| T | F0 | 239,4855 | 21,0988 | 46,2423 | 172,1445 | 239,4855 | 0,7883 | 0,7629 | 4,8145 |
| T | F1 | 970,5461 | 270,4722 | 163,7662 | 536,3077 | 970,5461 | 0,7661 | 0,7376 | 4,6878 |
| T | F2 | 1607,3333 | 849,8735 | 345,7436 | 411,7163 | 1607,3333 | 0,5435 | 0,4780 | 3,3902 |
| T | F3 | 944,8765 | 419,1019 | 260,1337 | 265,6409 | 944,8765 | 0,5052 | 0,4324 | 3,1618 |

### 4.2b `ICC(1)` ANOVA e Efeito de Desenho (`DEFF`) das Diferenças Pareadas por Caso ($\Delta_{f,i}$ em `S_funcional`)

> Em delineamento pareado, o alargamento da incerteza sob dependência intra-família é governado pelo `ICC(1)` das **diferenças pareadas** $\Delta_{f,i}$: em `F2 − F0`, `ICC(1) = 0,1362`, `DEFF = 1,681` (`√DEFF = 1,297`), explicando diretamente o alargamento do IC95% entre o bootstrap por caso e o cluster bootstrap por família.

| contraste | metrica | G_familias | m_casos_por_familia | eta2_ddof0_diff | ICC1_ANOVA_diff | DEFF_diff | sqrt_DEFF_diff |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F2-F0 | S_funcional | 12 | 6 | 0,2629 | 0,1362 | 1,6809 | 1,2965 |
| F1-F0 | S_funcional | 12 | 6 | 0,2217 | 0,0845 | 1,4226 | 1,1927 |
| F3-F0 | S_funcional | 12 | 6 | 0,3098 | 0,1945 | 1,9723 | 1,4044 |
| F3-F2 | S_funcional | 12 | 6 | 0,2112 | 0,0712 | 1,3562 | 1,1645 |
| F1-F3 | S_funcional | 12 | 6 | 0,1914 | 0,0463 | 1,2317 | 1,1098 |

### 4.3 Piloto R0 (288) vs. Restante R1–R2 (576) — Descritivo

| bloco | strategy | n | S_contrato | S_funcional | taxa_S_funcional | T_media | CPS_reparo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| piloto_R0_288 | F0 | 72 | 33 | 34 | 0,4722 | 137,4028 | 290,9706 |
| piloto_R0_288 | F1 | 72 | 27 | 27 | 0,3750 | 261,8056 | 698,1481 |
| piloto_R0_288 | F2 | 72 | 18 | 20 | 0,2778 | 206,5556 | 743,6000 |
| piloto_R0_288 | F3 | 72 | 25 | 27 | 0,3750 | 191,5278 | 510,7407 |
| restante_R1_R2_576 | F0 | 144 | 61 | 62 | 0,4306 | 135,4792 | 314,6613 |
| restante_R1_R2_576 | F1 | 144 | 48 | 48 | 0,3333 | 259,3264 | 777,9792 |
| restante_R1_R2_576 | F2 | 144 | 34 | 47 | 0,3264 | 200,4653 | 614,1915 |
| restante_R1_R2_576 | F3 | 144 | 46 | 49 | 0,3403 | 187,2500 | 550,2857 |

![Heterogeneidade nas 12 Famílias](figures/G05_heterogeneidade_12_familias.png)

---

## 5. Composição de Falhas, Regressões e Pareto Empírico Descritivo

| strategy | failure_reason | n |
| --- | --- | --- |
| F0 | none | 96 |
| F0 | falha_testes_publicos | 81 |
| F0 | invalida_estrutura | 28 |
| F0 | formato_nao_extraivel | 10 |
| F0 | ND_ast_nao_suportado | 1 |
| F1 | none | 75 |
| F1 | invalida_estrutura | 69 |
| F1 | falha_testes_publicos | 57 |
| F1 | formato_nao_extraivel | 8 |
| F1 | ND_truncamento | 6 |
| F1 | ND_ast_nao_suportado | 1 |
| F2 | none | 67 |
| F2 | invalida_estrutura | 60 |
| F2 | falha_testes_publicos | 49 |
| F2 | ND_truncamento | 22 |
| F2 | formato_nao_extraivel | 17 |
| F2 | ND_ast_nao_suportado | 1 |
| F3 | none | 76 |
| F3 | falha_testes_publicos | 62 |
| F3 | invalida_estrutura | 61 |
| F3 | formato_nao_extraivel | 11 |
| F3 | ND_truncamento | 5 |
| F3 | ND_ast_nao_suportado | 1 |

### 5.1 Diagnóstico Pós-Hoc Exploratório de `invalida_estrutura` (AST somente leitura, sem alterar critérios congelados)

> **AVISO EPISTÊMICO:** análise estritamente **exploratória/diagnóstica pós-hoc** sobre as saídas que falharam a restrição estrutural congelada (`def solve(xs):` com única instrução `return`, explicitamente pedida no prompt). Nenhum critério congelado foi alterado e este diagnóstico não relativiza nem desculpa o resultado negativo primário.

| strategy | n_invalida_estrutura | solve_Expr_Return | solve_Assign_Return | solve_Assign_Expr_Return | outros |
| --- | --- | --- | --- | --- | --- |
| F0 | 28 | 16 | 11 | 1 | 0 |
| F1 | 69 | 49 | 18 | 2 | 0 |
| F2 | 60 | 40 | 14 | 6 | 0 |
| F3 | 61 | 40 | 17 | 4 | 0 |

Observam-se dois mecanismos distintos associados à degradação sob feedback em `Qwen2.5-Coder-1.5B-Instruct`: (i) qualquer bloco de falha de teste (`F1`, `F2`, `F3`) mais que dobrou `invalida_estrutura` frente a `F0` (`69/60/61` vs. `28`), majoritariamente por reescritas multi-linha com `xs.sort(); return ...` (`Expr+Return`) ou atribuição intermediária (`Assign+Return`) em desacordo com o contrato de `return` único pedido no prompt; (ii) especificamente em `F2` (texto natural), houve explosão de prosa e verborragia (`T_out = 53,3` vs. `34,8` em `F3` e `24,6` em `F0`), elevando `ND_truncamento` (`cap = 128`) para `22/216` (`10,2%`) e `formato_nao_extraivel` para `17/216` (`7,9%`). O total de falhas exclusivas em testes ocultos (`falha_testes_ocultos_apenas`) foi `0` em todos os braços.

![Composição de Falhas](figures/G02_composicao_falhas.png)

![Regressões e Pareto Empírico](figures/G06_regressoes_e_pareto.png)

---

## 6. Análise Exploratória de Redundância Informacional (Fase 1 — Proxies Descritivos, NÃO `RI_validada`)

> **AVISO EPISTÊMICO OBRIGATÓRIO:** os indicadores abaixo são proxies lexicais/estruturais puramente determinísticos e **estritamente exploratórios**. Não medem `RI_validada`, não provam ausência de contribuição semântica e não penalizam repetições necessárias à segurança/robustez. A validação causal de redundância pertence a ablações pareadas futuras.

| strategy | n | out_trigram_repeat_media | out_prose_char_ratio_media | n_extraiveis_prose | fb_overhead_ratio_media | classe_epistemica |
| --- | --- | --- | --- | --- | --- | --- |
| F0 | 216 | 0,0290 | 0,2084 | 206 | 0,0000 | proxy_descritivo_exploratorio_NAO_RI_validada |
| F1 | 216 | 0,0327 | 0,1980 | 202 | 1,0693 | proxy_descritivo_exploratorio_NAO_RI_validada |
| F2 | 216 | 0,0437 | 0,3827 | 177 | 0,3381 | proxy_descritivo_exploratorio_NAO_RI_validada |
| F3 | 216 | 0,0337 | 0,2481 | 200 | 0,3805 | proxy_descritivo_exploratorio_NAO_RI_validada |

> **Ressalvas metodológicas de `out_prose_char_ratio` (M02 — módulo congelado `step02c1_report_v2.py` não alterado):** (i) a definição `(len(resp) − len(code)) / len(resp)` conta os caracteres dos próprios delimitadores de cerca Markdown (```` ```python\n...\n``` ````), impondo piso basal de `~0,20` mesmo em respostas `full_fence` sem prosa (`F0 = 203`, `F1 = 201`, `F2 = 122`, `F3 = 183`); (ii) respostas com prosa externa real (`single_fenced_block`) ocorreram em `F0 = 3`, `F1 = 1`, `F2 = 55`, `F3 = 17`; (iii) o indicador exclui (`NaN`) as respostas não extraíveis (`F0 = 10`, `F1 = 14`, `F2 = 39`, `F3 = 16`), introduzindo viés de seleção em `F2` (as respostas mais verborrágicas/truncadas ficam fora da média).

---

## 7. Verificação de Figuras, Limitações e Parada Obrigatória (STOP)

| figura | marcas | esperadas |
| --- | --- | --- |
| G01_sucesso_desacoplado | 16 | 16 |
| G02_composicao_falhas | 24 | 24 |
| G03_contrastes_caso_vs_familia | 10 | 10 |
| G04_tokens_decomposicao_cps | 12 | 12 |
| G05_heterogeneidade_12_familias | 48 | 48 |
| G06_regressoes_e_pareto | 13 | 13 |

### Limitações declaradas
- Os 72 casos são defeitos construídos inéditos em 12 famílias (não defeitos naturais gerados por LLM).
- Cada tentativa executa `K = 1` passo de reparo (não é trajetória multi-tentativa de agente; custo de geração inicial do código artificial não foi incorrido).
- `F1−F3` confunde volume de tokens e informação adicional (4 testes públicos vs. 1 contraexemplo).
- Resultados obtidos em um único modelo aberto local (`Qwen2.5-Coder-1.5B-Instruct`, CUDA FP16); não generalizam automaticamente a outros modelos ou ao Claude Code.
- Proxies de redundância são estritamente exploratórios (Fase 1), não medidas validadas.
- Energia elétrica e custo monetário equivalente de API são `ND`.

**STOP OBRIGATÓRIO:** revisão humana pendente. Nenhuma execução do Passo 03 (RSM) foi iniciada.
