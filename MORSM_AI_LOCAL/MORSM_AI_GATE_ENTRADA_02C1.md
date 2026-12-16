# MORSM-AI — Gate de Entrada Humano do Passo 02-C.1 (`MORSM_AI_GATE_ENTRADA_02C1.md`)

**Data de preparação:** 16/12/2026  
**Versão do protocolo alvo:** `02C1-local-1.0.0` (`02C1-eval-1.0.0` / `02C1-extract-1.0.0` / `02C1-analysis-1.0.0`)  
**Estado do gate:** **AGUARDANDO APROVAÇÃO HUMANA — BLOQUEADO (STOP ANTES DE QUALQUER SMOKE OU INFERÊNCIA DE LLM).**  
**Aviso normativo:** nenhum agente pode marcar este gate como aprovado. A geração (`step02c1.py smoke` / `generate`) possui travamento programático exigindo `MORSM_AI_LOCAL/decisions/02C1.md` com o SHA-256 congelado abaixo.

---

## 1. Decisão 02-C, Errata e Checkpoint Git Rastreados

| Item | Estado | Caminho canônico | SHA-256 / Commit |
|---|---|---|---|
| Decisão humana 02-C (`PASS COM RESSALVAS`) | CUMPRIDO | `MORSM_AI_LOCAL/decisions/02C.md` | `522c68efeee05ef0b8ba82a8f16bfe99cfecd680bdf5986d749b81b14266c0c7` |
| Errata científica/operacional H01–H09 | CUMPRIDO | `MORSM_AI_LOCAL/MORSM_AI_ERRATA_02C_v1_0.md` | `212ae5eca9b0689c75535950d50ad128b24e818460f6080c87a0ddfe4fac6c10` |
| Adendo 02-C `rev1` (decomposição `T_in`/`T_out`) | CUMPRIDO | `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C_rev1.md` | `68490780c3eed7732a44096afc89d317adc35ada7ea622af71e3490f21f9e90f` |
| Commit Git local seletivo (sem push) | CUMPRIDO | Branch `main` (local `[ahead 1]`) | `4ba45adf060c01352493801df2ff1f84dad63708` |
| Integridade do 02-C original preservado | CUMPRIDO | `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/` | Relatório `0fd8d07d...` · RFR `d722c332...` · ZIP `2902345c...` (inalterados) |

---

## 2. Corpus Novo: Procedência, Separação Física e Duplicação

- **Procedência:** construído deterministicamente por `MORSM_AI_LOCAL/build_corpus_02c1.py`, com todos os gabaritos gerados por oráculo independente em aritmética exata (`Fraction` / Python puro) e códigos iniciais validados pelo interpretador AST restrito.
- **Dimensão e diversidade:**
  - **Confirmatório (`data/corpus_02C1.json`, SHA-256 `91164718...`):** **48 casos inéditos** (8 famílias novas: `SPAN`, `BOT2_DIFF`, `TOP3_SUM`, `MEDIAN_ODD`, `TRIM_SUM`, `TAIL_DESC`, `INNER_MEAN`, `GAP_ENDS` × 6 defeitos distintos cobrindo 6 classes de defeito, dificuldades baixa/média/alta e saídas `int`, `float`, `list`).
  - **Desenvolvimento (`data/corpus_02C1_dev.json`, SHA-256 `79b2beef...`):** **8 casos separados** (1 por família), usados exclusivamente em testes unitários e fixtures sem LLM, excluídos da confirmação.
- **Separação física geração × avaliação:**
  - `data/corpus_02C1_generation.json` (`58fc454a...`): contém apenas requisitos, código inicial e 4 testes públicos (zero testes ocultos; verificado por teste automatizado).
  - `data/corpus_02C1_evaluation.json` (`fa45f913...`): contém os 4 testes públicos + 6 testes ocultos disjuntos e aprovações iniciais; nunca é aberto pelo processo de geração.
- **Análise de duplicação e contaminação:**
  - Sobreposição com `data/corpus_02C.json` (IDs, famílias, requisitos): **0 / 48**.
  - Sobreposição de entradas entre testes públicos e ocultos: **0 / 48**.
  - Unicidade de `(family, initial)` no split confirmatório: **48 / 48**.
  - **Defeitos naturais:** os 60 registros do 02-B já foram inspecionados na auditoria retrospectiva e não são reutilizados para evitar vazamento. Coleta de defeitos naturais gerados por LLM (Bloco N) permanece apenas como alternativa opcional sujeita a decisão humana abaixo (não executada).

---

## 3. Avaliador Prospectivo Validado e Regras de Segurança

- **Implementação:** `MORSM_AI_LOCAL/step02c1_eval.py` (`02C1-eval-1.0.0`, extrator `02C1-extract-1.0.0`).
- **Segurança:** sem `eval`, `exec`, `subprocess` ou importações; interpretador AST restrito (`evaluators.code_eval(extended=True)`); limite de tamanho (`8.192` bytes) e de nós AST (`≤ 100`). Validado por 7 testes hostis (`__import__("os")`, `open`, `eval`, `exec`, `10**10**10`, `xs.__class__`, `import os`) e 8 testes negativos do extrator (múltiplos blocos, cerca não fechada, linguagem proibida, `def solve` duplicado fora da cerca, prosa sem bloco, truncamento `eos=False`, excesso de tamanho, resposta vazia).
- **Respostas separadas:** `S_contrato`, `S_estrito`, `S_extraivel`, `S_funcional` (global + entre extraíveis), taxonomia mutuamente exclusiva `failure_reason` (9 categorias), regressões públicas/ocultas (condicional + pior caso; `B0 = NA`), comparação pareada determinística contra avaliador histórico (`extended=False` e `extended=True` contrato original).
- **Limitação declarada:** a promoção prospectiva de `extended=True` baseia-se em validação determinística na amostra 02-B.H (FP=0 em amostra enriquecida por divergências, revisor único por declaração C05) e não implica garantia universal; o avaliador histórico é mantido em paralelo para comparação.

---

## 4. Protocolo e Congelamento Verificados

- **Protocolo:** `MORSM_AI_LOCAL/PROTOCOL_02C1.md` (SHA-256 `3496b7d1ed86b1ac6b9042a7886c3b3fc01037d0463eb5dcc1942d6729bb1067`).
- **Congelamento:** `MORSM_AI_LOCAL/protocol/FROZEN_02C1.json` (SHA-256 **`16ef1fd9d8101e8354f0f45c0328ccabeccdf187d18282cfbf377b8af7ffe0f0`**), cobrindo 13 arquivos fonte/dados + 6 documentos de governança + `ENVIRONMENT.json`.
- **Testes no congelamento:** `tests_local.py` (136) + `tests/test_step02c1.py` (24) = **160 passed** (`protocol/pytest_02C1.log`, código 0).

---

## 5. Estimandos, Hipóteses, Margens e Análise de Poder/Precisão

- **Contraste primário:** **`F2 − F0`** (feedback compacto em texto vs. retentativa sem diagnóstico). Secundários: `F1 − F0`, `F3 − F0`, `F3 − F2`, `F1 − F3`.
- **Margens pré-especificadas (sujeitas à sua aprovação):**
  - Margem de não inferioridade em qualidade funcional: **`δ_NI = −5,0 p.p.`** (`IC95%_inf(ΔS_funcional) > −0,05`).
  - Redução economicamente relevante de `CPS_reparo`: **`≤ −10,0%`** com **`IC95%_sup(ΔCPS%) < 0,0%`**.
- **Identidade física de equilíbrio (descoberta do simulador `step02c1_power.py`):** com `T_F0 ≈ 141` e `T_F2 ≈ 195` (`T_F2/T_F0 ≈ 1,383`) e baseline `p0 = 0,40`, o *break-even* de `CPS_reparo` ocorre em **`ΔS_funcional ≈ +15,3 p.p.`**.
- **Resumo do poder/precisão (`J = 48, R = 3`, 576 tentativas, `runs/planning_02C1_cpu/power_precision_scenarios.csv`):**
  - Semi-largura média do IC95% em `ΔS_funcional`: **`±10,4 a ±10,8 p.p.`** (metade da imprecisão de `J = 12`).
  - Poder para superioridade em `ΔS_funcional`: `3,6%` (nulo), `27,3%` (+10 p.p.), `53,0%` (+15 p.p.), **`79,0%`** (+20 p.p.), **`90,8%`** (+25 p.p.).
  - Poder para não inferioridade (`−5 p.p.`): **`83,6%`** (+15 p.p.), **`94,8%`** (+20 p.p.), **`98,6%`** (+25 p.p.).
  - Incerteza relativa em `CPS_reparo`: **`±21,9% a ±29,2%`** (honestamente larga para razão de somas; o desenho tem alto poder sobre `S_funcional` e estimativa transparente — não confirmatória de pequenos ganhos — sobre `CPS_reparo`).
- **Figuras de planejamento (sem LLM):** `runs/planning_02C1_cpu/figures/P01_poder_precisao_02C1.{png,svg}` e `P02_poder_cps_ni_02C1.{png,svg}`.

---

## 6. Orçamento Máximo, Hardware e Plano de Fallback CPU

Fonte: `MORSM_AI_LOCAL/runs/planning_02C1_cpu/budget_scenarios.csv` (`SHA-256: d6a0ce35...`).

| Cenário | Casos (`J`) | Sementes (`R`) | Piloto `R0` | Tentativas totais | Tokens esperados | Teto máx. tokens | Tempo GPU est. (RTX 5070) | Tempo CPU fallback est. | Custo API externa |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baixo | 24 | 3 | 96 | 288 | ~69.120 | 129.600 | ~4,3 min | ~96 min | `$0,00` |
| **Médio (Recomendado)** | **48** | **3** | **192** | **576** | **~138.240** | **259.200** | **~8,6 min** | **~192 min** | **`$0,00`** |
| Alto (`J=72, R=3`) | 72 | 3 | 288 | 864 | ~207.360 | 388.800 | ~13,0 min | ~288 min | `$0,00` |
| Alto (`J=48, R=5`) | 48 | 5 | 192 | 960 | ~230.400 | 432.000 | ~14,4 min | ~320 min | `$0,00` |

- **Hardware verificado:** `NVIDIA GeForce RTX 5070 Laptop GPU` (7,93 GiB VRAM; pico esperado `~3,2 GiB`), ~31,4 GiB RAM, `66,42 GiB` livres em disco; evidências estimadas `~51 MB`. Energia e telemetria elétrica: `ND` (não observáveis no host).
- **Plano CPU FP32 (somente falha genuína de GPU/OOM):** preserva execução GPU parcial + traceback, abre novo processo em pasta separada `runs/local_v1_r2/02C1_cpu/`, executa smoke CPU dedicado e novo gate; nunca mistura perfis nem substitui o modelo `Qwen2.5-Coder-1.5B-Instruct`.

---

## 7. Testes sem LLM Aprovados

Execução integral no venv oficial (`C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe`, 16/12/2026):
- **Total global das 7 suítes:** **258 passed, 0 failed, código de saída 0** em 33,14 s (234 do checkpoint 02-C + **24 novos** em `tests/test_step02c1.py` com **0 warnings**).
- **Log de congelamento:** `MORSM_AI_LOCAL/protocol/pytest_02C1.log` (`160 passed in 10.43s`, SHA-256 `0787a72a...`).

---

## 8. Condições de Parada, Comparação Primária e Critérios de Conclusão

- **Sequência obrigatória após autorização humana:** `testes sem IA → smoke isolado → piloto R0 (192) → gate do piloto (G01–G07) → campanha (576) → gate final → análise (step02c1_report.py) → revisão adversarial → parecer humano → STOP`.
- **Parada antecipada obrigatória:** qualquer falha de gate operacional (`G01–G07`), vazamento de teste oculto, erro de `filter_delta > 2e-4`, divergência de `FROZEN_02C1.json` ou falha de infraestrutura não resolúvel encerra imediatamente com preservação parcial e relatório.
- **Critério de conclusão científica:** resultado classificado exclusivamente como `APROVADO_EFICIENCIA_COM_NAO_INFERIORIDADE`, `REJEITADO_PIOR_QUALIDADE_OU_CUSTO` ou `INCONCLUSIVO` conforme §6 do `PROTOCOL_02C1.md`. **STOP antes do Passo 03.**

---

## 9. Questões que Exigem Decisão Humana (Recomendação + Alternativas)

1. **Cenário de amostra e orçamento:**
   - **Recomendado:** Cenário **Médio (`J = 48`, `R = 3`, 576 tentativas, piloto `R0 = 192`, ~8,6 min GPU)**.
   - *Alternativas:* Cenário Baixo (`J = 24`, 288 tentativas, menor precisão `±16 p.p.`) ou Alto (`J = 72`, exige construir +24 casos novos e recongelar).
2. **Contraste primário e margens de decisão:**
   - **Recomendado:** `F2 − F0` como contraste primário, `δ_NI = −5,0 p.p.` em `S_funcional` e alvo econômico `ΔCPS_reparo ≤ −10,0%` (`IC95%_sup < 0%`), mantendo `F1/F3` como secundários.
   - *Alternativa:* adotar apenas superioridade/não inferioridade em `S_funcional` como desfecho confirmatório primário e deixar `CPS_reparo` como desfecho secundário econômico (dada a largura `±22%` do IC da razão de somas em `J = 48`).
3. **Política do piloto interno (`R0 = 192`):**
   - **Recomendado:** integrar `R0` às 576 tentativas somente se o protocolo não sofrer nenhuma alteração após o gate do piloto (excluir da confirmação se houver qualquer mudança).
   - *Alternativa:* piloto totalmente separado (não incluído nas 576).
4. **Bloco opcional de defeitos naturais (Bloco N):**
   - **Recomendado:** executar primeiro os 48 casos construídos inéditos do `02-C.1` e decidir após análise se vale abrir coleta de defeitos naturais por LLM em subprotocolo próprio.
   - *Alternativa:* adicionar fase prévia de geração de defeitos naturais antes de executar `02-C.1`.

---

## Texto de Autorização Sugerido para a Próxima Sessão *(APENAS SUGESTÃO — NÃO REGISTRADA COMO DECISÃO)*

> Aprovo o Gate de Entrada do Passo 02-C.1 (`MORSM_AI_GATE_ENTRADA_02C1.md`), congelado em `protocol/FROZEN_02C1.json` (SHA-256 `16ef1fd9d8101e8354f0f45c0328ccabeccdf187d18282cfbf377b8af7ffe0f0`). Autorizo a execução no Cenário Médio (`J = 48` casos, `R = 3` sementes, 576 tentativas totais, piloto interno `R0 = 192` integrado apenas sem alteração de protocolo), com contraste primário `F2 − F0`, margem de não inferioridade `−5,0 p.p.` em `S_funcional` e perfil preferencial CUDA FP16 (`Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397ee46e1388853d2af2c993145b0f1098a`, com fallback CPU FP32 isolado se necessário). Registre esta autorização em `MORSM_AI_LOCAL/decisions/02C1.md` e siga estritamente `testes sem IA → smoke isolado → piloto → gate de piloto → campanha → gate final → análise → revisão adversarial → STOP`. Não autorizo iniciar o Passo 03 nem fazer push Git.
