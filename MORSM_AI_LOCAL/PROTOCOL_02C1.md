# Protocolo Prospectivo do Passo 02-C.1 — Desacoplamento Formato × Conteúdo, Normalização Segura e Feedback Compacto

**Versão do protocolo:** `02C1-local-1.0.0` · **Avaliador:** `02C1-eval-1.0.0` · **Extrator:** `02C1-extract-1.0.0` · **Análise:** `02C1-analysis-1.0.0`  
**Autorização de preparação:** `MORSM_AI_LOCAL/decisions/02C.md` (16/12/2026)  
**Estado de execução:** **PROTOCOLO CONGELADO AGUARDANDO GATE HUMANO (`MORSM_AI_GATE_ENTRADA_02C1.md`) — NENHUMA INFERÊNCIA EXECUTADA OU AUTORIZADA.**

---

## 1. Motivação, Objetivo e Separação Histórica

No Passo 02-C (`02C-local-1.0.0`), os contrastes sobre sucesso primário (`S`) foram **inconclusivos** (`J = 12` casos construídos, `p_Holm = 1,000`, `S_estrito = 0/144`), enquanto uma leitura exploratória pós-hoc (`D60`, fora de `S`) sugeriu que 45 de 55 falhas de sintaxe eram prosa envolvendo um único bloco de código e que `F2` apresentaria `CPS_ph = 281,36` vs. `F0 = 338,47` (`−16,9%`). O Passo 02-C **não é alterado nem reclassificado**.

O **Passo 02-C.1** não é uma replicação idêntica do 02-C (pois muda população de tarefas e pré-registra extração controlada separada do contrato original). Ele testa prospectivamente, em **tarefas inéditas**, duas questões científicas:

1. **Desacoplamento construto:** o efeito do feedback sobre correção algorítmica (`S_funcional`) difere do efeito sobre aderência ao contrato estrito (`S_contrato` / `S_estrito`)?
2. **Utilidade econômica prospectiva (hipótese falseável):** o feedback compacto (`F2`) combinado com extração determinística segura (`extract_controlled_v1`) reduz `CPS_reparo` em relação à retentativa sem diagnóstico (`F0`), mantendo não inferioridade em `S_funcional`?

---

## 2. População, Banco de Tarefas Novas e Separação de Splits

- **Unidade experimental e de inferência:** **caso** (`case_id`). Sementes (`R = 3`) são repetições estocásticas dentro do caso, não novos casos independentes.
- **Famílias novas (`8`, zero sobreposição com `TRIM`, `SECOND`, `DESC`, `MIDRANGE` do 02-C):**
  1. `SPAN` (baixa, `int`): amplitude `max(xs) - min(xs)`
  2. `BOT2_DIFF` (baixa, `int`): diferença entre o 2º menor e o menor elemento
  3. `TOP3_SUM` (média, `int`): soma dos 3 maiores elementos
  4. `MEDIAN_ODD` (média, `int`): mediana de lista de comprimento ímpar
  5. `TRIM_SUM` (média, `int`): soma descartando os 2 menores e 2 maiores
  6. `TAIL_DESC` (média, `list`): os 3 menores elementos em ordem decrescente
  7. `INNER_MEAN` (alta, `float`): média dos 2 elementos centrais de lista par
  8. `GAP_ENDS` (alta, `int`): diferença absoluta entre a soma dos 2 maiores e dos 2 menores
- **Splits estritamente separados:**
  - **Desenvolvimento (`data/corpus_02C1_dev.json`):** 8 casos (1 por família), usados apenas para testes automatizados, validação do extrator e fixtures sem LLM. **Excluídos da confirmação.**
  - **Confirmação (`data/corpus_02C1.json`):** **48 casos inéditos** (`8 famílias × 6 defeitos distintos` por família: `wrong_operator`, `off_by_one`, `wrong_slice_or_index`, `missing_sort`, `wrong_order_or_sign`, `wrong_agg_or_boundary`).
  - **Separação física obrigatória:**
    - `data/corpus_02C1_generation.json`: único arquivo lido na geração (requisitos, código inicial e resultados nos 4 testes públicos; **nenhum teste oculto**).
    - `data/corpus_02C1_evaluation.json`: lido somente em processo separado de avaliação (4 testes públicos + 6 testes ocultos disjuntos + aprovações iniciais).
  - **Validação estática:** 100% dos gabaritos recalculados por oráculo independente (`build_corpus_02c1.oracle_02c1`, aritmética exata `Fraction`); 100% dos códigos iniciais validados pelo AST restrito e reprovando ≥ 1 teste público; 0% de sobreposição de IDs, famílias ou requisitos com `corpus_02C.json`.
  - **Defeitos naturais (Bloco N opcional — não executado):** os 60 registros de código do 02-B já foram inspecionados na auditoria retrospectiva do 02-C e não podem ser reutilizados na confirmação. Caso o responsável deseje um bloco adicional de defeitos naturais gerados por LLM, ele exigirá subprotocolo de coleta sem vazamento aprovado no Gate 02-C.1 antes de qualquer chamada de modelo.

---

## 3. Braços, Controle Causal e Aleatorização

- **Braços congelados (semântica preservada do 02-C):**
  - `F0`: retentativa sem diagnóstico (controle ativo).
  - `F1`: todos os 4 testes públicos em JSON compacto com contagem.
  - `F2`: contagem de aprovações + primeiro contraexemplo público em texto (**braço candidato principal**).
  - `F3`: exatamente os mesmos campos de `F2` em JSON compacto (teste automático de equivalência).
  - `B0`: estado inicial sem retentativa (`0` tokens adicionais, `0` correções por construção, `CPS = ND`, regressão `NA por construção`).
- **Limitação causal preservada:** `F1−F3` confunde volume de tokens e informação adicional (4 testes vs. 1 contraexemplo) e não identifica efeito causal puro de comprimento. A separação entre volume e conteúdo exige desenho fatorial dedicado caso seja desejada no futuro.
- **Desenho pareado e aleatorização:**
  - `J = 48` casos × `4` braços × `R = 3` sementes pareadas = **`576` tentativas**.
  - Semente pareada determinística `seed_of(case_id, rep) = int(sha256("20261221|" + case_id + "|" + str(rep))[:8], 16)` idêntica entre `F0–F3` no mesmo caso e réplica.
  - Ordem de execução aleatorizada com `random.Random(20261221)`, executando primeiro o piloto `R0` (`192` tentativas) e depois `R1–R2` (`384` tentativas).
  - **Regra do piloto interno:** o piloto `R0` (`192` tentativas) integra as `576` **somente se** o gate operacional do piloto passar sem qualquer alteração de código, prompt, extrator, avaliador ou plano. Se qualquer alteração for necessária, o piloto é preservado como ajuste, excluído da análise confirmatória e uma nova campanha recebe novo `run_id` e novo congelamento.

---

## 4. Análise de Poder, Precisão e Identidade Física de Custo

Simulação determinística Monte Carlo (`step02c1_power.py`, `n_sim = 1000`, `B = 400`, `seed = 20261221`, sem LLM, artefatos em `runs/planning_02C1_cpu/`) sob heterogeneidade realista caso × braço (`σ_case = 1,15`, `ρ_arm = 0,50`, `p0 = 0,40`) e identidade física exata:

$$\frac{\text{CPS}_{F2}}{\text{CPS}_{F0}} = \frac{\bar T_{F2}/\bar T_{F0}}{\bar S_{F2}/\bar S_{F0}}$$

Com $\bar T_{F0} \approx 141$ e $\bar T_{F2} \approx 195$ ($\bar T_{F2}/\bar T_{F0} \approx 1,383$), o **ponto de equilíbrio (*break-even*) de custo por sucesso** em $p_0 = 0,40$ exige $\bar S_{F2} \ge 0,553$ (**$\Delta S \ge +15,3$ p.p.**). Abaixo desse ganho, `F2` tende matematicamente a ter `CPS_reparo` maior que `F0`.

| Cenário (`J = 48, R = 3`, 576 tentativas) | `ΔS_funcional` real | `ΔCPS` implícito | Poder superioridade `S` | Poder NI (`ΔS > −5 p.p.`) | Semi-largura IC95% (`ΔS`) | Semi-largura IC95% (`ΔCPS%`) |
|---|---:|---:|---:|---:|---:|---:|
| Nulo (controle erro tipo I) | `0,0 p.p.` | `+38,3%` | `3,6%` | `18,7%` | `±10,6 p.p.` | `±37,2%` |
| Conservador | `+10,0 p.p.` | `+10,6%` | `27,3%` | `63,5%` | `±10,7 p.p.` | `±29,2%` |
| Próximo ao *break-even* | `+15,0 p.p.` | `+0,6%` | `53,0%` | `83,6%` | `±10,8 p.p.` | `±26,5%` |
| Moderado-alto | `+20,0 p.p.` | `−7,8%` | `79,0%` | `94,8%` | `±10,4 p.p.` | `±23,5%` |
| Forte | `+25,0 p.p.` | `−14,9%` | `90,8%` | `98,6%` | `±10,6 p.p.` | `±21,9%` |

- **Justificativa transparente de `J = 48, R = 3` (Cenário Médio — Recomendado):** reduz pela metade a imprecisão em `ΔS_funcional` (`±28 p.p.` no 02-C → **`±10,6 p.p.`**), atinge `79%–91%` de poder para superioridade em `ΔS ∈ [+20, +25] p.p.` e `84%–99%` para não inferioridade (`δ_NI = −5 p.p.`). Ao mesmo tempo, evidencia honestamente que a incerteza da razão de somas `CPS_reparo` permanece larga (`±22%` a `±29%`) em `J = 48`: o estudo decide com rigor o desacoplamento formato × conteúdo e o ganho funcional, e estima `CPS_reparo` com transparência sem prometer poder irreal sobre razão de somas.

---

## 5. Avaliador, Extrator Seguro e Respostas Pré-Registradas

Implementado em `step02c1_eval.py` (`02C1-eval-1.0.0`, `02C1-extract-1.0.0`), **sem `eval`, `exec`, `subprocess` ou importações**:

1. **`S_contrato`:** sucesso sob a regra original congelada do 02-C (`unwrap` cerca integral + `code_eval(..., extended=True)`).
2. **`S_estrito`:** `S_contrato = 1` sem cerca Markdown (`removed_fence = False`).
3. **`S_extraivel`:** existência de código inequívoco pela regra congelada `extract_controlled_v1` (`raw_code`, `full_fence`, ou `single_fenced_block` com rótulo em `{"", "python", "py"}`, rejeitando truncamento `eos=False`, múltiplos blocos, cercas abertas, linguagens proibidas, `def solve(` duplicado fora da cerca e respostas > 8.192 bytes).
4. **`S_funcional`:** sucesso em 4/4 testes públicos e 6/6 ocultos após `extract_controlled_v1` + AST restrito (`extended=True`). Falhas, respostas não extraíveis e ND entram como `0` no denominador global (análise por intenção de tratar). Reportam-se simultaneamente: taxa de extração, sucesso funcional entre extraíveis e sucesso funcional global.
5. **`failure_reason` (mutuamente exclusiva):** `none`, `infra_error`, `ND_truncamento`, `formato_nao_extraivel`, `invalida_sintaxe`, `invalida_estrutura`, `ND_ast_nao_suportado`, `falha_testes_publicos`, `falha_testes_ocultos_apenas`.
6. **Regressão funcional (`reg_public_*`, `reg_conf_*`):** contagem, qualquer regressão, taxa sobre base inicial (ND se base=0 ou não determinada) + sensibilidade pessimista (`pior_caso` contando todas as não determinadas como regressão sobre o total `n`). `B0` marcado como `NA por construção`.
7. **Tokens e Custo:** `T = T_in + T_out` (EOS incluído em `T_out`; feedback não duplicado); `CPS_reparo = ΣT / ΣS_funcional` (razão de somas, `ND` se `ΣS_funcional = 0`); grandezas de custo ponta a ponta não medidas (energia, custo monetário de API, geração inicial artificial) registradas como `ND` explícito.
8. **Entropia (`H`):** `H_raw_first` e `H_policy_first` (em bits, suporte mapeado) registrados onde logits estiverem disponíveis; não confundir distribuição crua com filtrada nem assumir minimização universal.
9. **Comparação pareada de avaliadores:** a mesma resposta é avaliada deterministicamente por `extended=False`, `extended=True` (contrato original) e `02C1-eval-1.0.0`, distinguindo contraste de avaliação do efeito da geração.

---

## 6. Plano Estatístico Pré-Registrado e Regra de Decisão

- **Contraste primário:** **`F2 − F0`**. Contrastes secundários: `F1 − F0`, `F3 − F0`, `F3 − F2`, `F1 − F3`.
- **Unidade de incerteza:** caso (`J = 48`). Bootstrap percentílico pareado por caso (`B = 2000`, `seed = 20261221`) + teste pareado de inversão de sinais (`10.000` permutações para `J > 14`).
- **Multiplicidade:** ajuste de Holm sobre os 5 contrastes dentro de cada métrica estocástica (`S_funcional`, `S_contrato`, `S_extraivel`, `T_out`). **Nenhum teste inferencial substantivo é aplicado a `ΔT_in` ou à soma `ΔT` dominada por `T_in`** (registradas como diferenças aritméticas de desenho).
- **Objetivo primário composto (`F2 − F0`):**
  - `APROVADO_EFICIENCIA_COM_NAO_INFERIORIDADE`: `IC95%_inf(ΔS_funcional) > −5,0 p.p.` **E** `ΔCPS_reparo% ≤ −10,0%` **E** `IC95%_sup(ΔCPS_reparo%) < 0,0%`.
  - `REJEITADO_PIOR_QUALIDADE_OU_CUSTO`: `IC95%_sup(ΔS_funcional) < −5,0 p.p.` **OU** `IC95%_inf(ΔCPS_reparo%) > 0,0%`.
  - `INCONCLUSIVO`: qualquer outro resultado (nunca redefinir endpoint nem promover análise exploratória).

---

## 7. Hardware, Fallback e Política de Execução

- **Modelo congelado:** `Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397ee46e1388853d2af2c993145b0f1098a`, `T = 0,3`, `top_p = 1,0`, `top_k = 0`, `cap = 128`, `batch = 1`, `use_model_defaults = False`, `trust_remote_code = False`.
- **Perfil preferencial:** CUDA FP16 (`RTX 5070 Laptop`, VRAM pico esperada `~3,2 GB`, tempo estimado `~8,6 min` para 576 tentativas).
- **Fallback CPU FP32:** somente por indisponibilidade real de CUDA ou erro genuíno de recurso GPU (ex.: OOM irresolvível); preserva campanha parcial + traceback, abre novo processo em pasta separada `02C1_cpu/`, executa smoke CPU dedicado e exige novo gate. Nunca misturar GPU e CPU na mesma estimativa.
- **Sequência obrigatória pós-aprovação humana (`decisions/02C1.md`):**
  `testes sem IA → smoke isolado → piloto R0 (192) → gate do piloto → campanha (576) → gate final → análise → revisão adversarial → parecer humano → STOP`.
