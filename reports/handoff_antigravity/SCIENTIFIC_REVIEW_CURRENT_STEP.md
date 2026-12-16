# MORSM-AI — Revisão Científica Crítica do Passo 02-C (`SCIENTIFIC_REVIEW_CURRENT_STEP.md`)

**Etapa auditada:** Passo 02-C local — normalização, feedback e reparo funcional (`02C-local-1.0.0`, `02C-eval-1.0.0`, `02C-retro-1.0.0`, `02C-analysis-1.0.0`)  
**Data da revisão:** 16/12/2026 (Antigravity / Gemini 4 Neon — revisão independente na transferência de agente)  
**Estado computacional verificado:** `COMPUTACIONAL_COMPLETO` (144/144 tentativas válidas, 0 erros de infraestrutura, 18/18 entrada, P01–P17 piloto, P01–P18 final, 234/234 testes automatizados aprovados nesta sessão).  
**Estado científico:** **REVISÃO HUMANA PENDENTE** (parecer técnico não substitui aprovação do responsável).  
**Parecer técnico proposto:** **PASS COM RESSALVAS** (aprovação operacional íntegra; evidência científica confirmatória sobre efeito do feedback em `S` é **inconclusiva** e contaminada por falha de formato; STOP mantido antes do Passo 03).

---

## 1. Separação Rigorosa: Validade Computacional vs. Conclusão Científica

| Dimensão | Avaliação | Base verificada |
|---|---|---|
| **Integridade computacional e operacional** | **PASS (íntegra)** | 144/144 registros `raw/*.json` = `eval/*.json` = `records.csv`; `T = T_in + T_out` exato; EOS somente na última posição; 0 truncamentos; `max(filter_delta) = 1,23e-6 ≤ 2e-4`; separação física de testes ocultos verificada por testes e P13; `MANIFEST_02C.json` e `EVIDENCIAS.zip` (556 membros) sem divergências; recálculo independente bate com precisão `1,42e-14`. |
| **Evidência científica confirmatória (Parte 2 — reparo)** | **INCONCLUSIVA (com ressalva grave de construto)** | Nenhum contraste de sucesso primário (`S`) exclui zero; ICs descritivos de ±28 a ±33 p.p. em `J = 12` casos construídos; `S_estrito = 0/144`; 55/144 em `invalida_sintaxe` (45 por prosa ao redor de 1 bloco de código). O desfecho primário `S` mede conformidade de formato e correção algorítmica acoplados. |
| **Evidência retrospectiva (Parte 1 — sem inferência)** | **CONFIRMADA (com limites declarados)** | Avaliador histórico reproduz 4.620/4.620 registros do 02-B; ampliação AST exploratória recupera +5/60 no código (`54→59`), mantém `393/720` no bloco principal (F08 exige formato `sqrt(n)`), atinge FP=0 e FN=9 contra a revisão cega (555 itens, revisor único por declaração C05), e reproduz exatamente os números do Colab (`277→389`, `59/60`, F08 `9/79/32`, `61.430` tokens). |

---

## 2. Classificação Completa dos Resultados do Passo 02-C

### 2.1 Resultados Positivos / Confirmados (Operacionais e Retrospectivos)
1. **Resolução operacional da campanha 02-C local:** diferentemente do Colab histórico interrompido em `0/144` (`AssertionError` em `transformers 5.24.1`), a execução local em CUDA FP16 (`Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397`, `transformers 4.57.1`) concluiu `144/144` tentativas sem falhas de infraestrutura, sem fallback para CPU e com `0` truncamentos no teto de 128 tokens.
2. **Isolamento seguro e reprodutibilidade:** separação física entre `corpus_02C_generation.json` (sem testes ocultos) e `corpus_02C_evaluation.json` (com 6 testes ocultos), avaliador AST restrito sem `eval`/`exec` validado por testes hostis, e conferência cruzada 144/144 com `run.eval_repair`.
3. **Auditoria retrospectiva sem inferência:**
   - Reprodução exata de `4.620/4.620` classificações históricas do 02-B.
   - Nos 780 preservados (`720` principais + `60` código), normalização congelada recupera `+114` no principal (`279→393`) e `+54` no código (`0→54`), com latência desprezível (`~0,0078 ms/registro` histórico; `~0,0092 ms/registro` na ampliação AST).
   - A ampliação AST exploratória (`extended=True`) reduz ND contra a revisão cega (555 itens) de 389 para 43 (`concordância 3-classes: 33,5% → 95,9%`, `FP = 0`, `FN: 36 → 9`), mantendo circularidade parcial e amostragem enriquecida explicitamente declaradas.
4. **Custo adicional de entrada e saída (custo de reparo):**
   - `T_in` cresce deterministicamente por desenho (`F1−F0 = +111,4`, `F2−F0 = +41,7`, `F3−F0 = +41,8`, `F1−F3 = +69,6` tokens).
   - Em **`T_out`** (efeito estocástico exploratório, sem ajuste de multiplicidade): `F1−F0 = +7,83` tokens (`IC95% [+4,03; +11,78]`), `F2−F0 = +12,69` (`[+6,50; +19,45]`), `F3−F0 = +13,83` (`[+6,97; +21,06]`) e `F1−F3 = -6,00` (`[-12,00; -1,25]`). Diagnósticos em F1–F3 elevaram o comprimento da saída (em boa parte pela geração de prosa explicativa em torno do bloco de código).
   - Em `E_a = ΣT / ΣS` (tokens totais de reparo por sucesso, incluindo falhas): `F0 = 390,5`, `F3 = 590,1`, `F1 = 624,7`, `F2 = 639,5` (`B0 = ND`). Sob a métrica primária congelada `S`, todos os braços com feedback tiveram pior custo por sucesso observado do que a retentativa simples `F0`.

### 2.2 Resultados Negativos e Restrições Críticas
1. **Zero sucessos estritos (`S_estrito = 0/144`):** em 100% das tentativas bem-sucedidas (`51/144`), o modelo emitiu cerca Markdown (` ```python ... ``` `), exigindo normalização. Sob critério estrito sem normalização, todas as estratégias teriam taxa `0,0%` e `CPS = ND`.
2. **Acoplamento severo entre formato e conteúdo em `S`:** `55/144` tentativas (`38,2%`) falharam por `invalida_sintaxe`. Em F1–F3, 42 de 42 falhas de sintaxe foram **prosa envolvendo um único bloco de código**, enquanto em F0, 10 de 13 foram cerca integral com corpo inválido (ex.: apenas `return ...`). A regra congelada de normalização (`CLAUDE.md` regra 5) corretamente rejeita prosa — o que revela que `S` não isola capacidade de reparo algorítmico da aderência ao contrato de saída.
3. **Regressões funcionais não desprezíveis e seleção pós-tratamento:** entre tentativas determinadas (`18` a `21` de `36` por braço), regressões em testes ocultos ocorreram em `3/20` (F0), `3/21` (F1), `4/18` (F2) e `4/19` (F3). Sob a métrica de pior caso (contando não determinadas como regressão sobre `n = 36`), a taxa vai de `50,0%` (F1) a `61,1%` (F2).
4. **Limitação estrutural de `F1−F3`:** o contraste confunde volume de tokens e informação adicional (4 testes públicos completos vs. contagem + primeiro contraexemplo); não identifica efeito causal puro de comprimento do diagnóstico.
5. **Preservação do negativo 02-B.M:** nenhum novo teste de Mahalanobis/kNN foi introduzido; o resultado negativo pré-geração do 02-B.M permanece intacto e encerrado.

### 2.3 Resultados Inconclusivos e Exploratórios (Não Promover a Confirmatórios)
1. **Contrastes de sucesso primário (`ΔS`) — INCONCLUSIVOS (não nulos, não prova de equivalência):**
   - `F1−F0`: `+5,6 p.p.` (`IC95% [-22,2; +33,3]`, casos `+/−/0 = 4/3/5`, `p_exato = 0,859`, `p_Holm = 1,000`).
   - `F2−F0`: `-5,6 p.p.` (`IC95% [-33,3; +22,2]`, `3/4/5`, `p_exato = 0,859`, `p_Holm = 1,000`).
   - `F3−F0`: `-2,8 p.p.` (`IC95% [-30,6; +27,8]`, `3/4/5`, `p_exato = 1,000`, `p_Holm = 1,000`).
   - `F3−F2`: `+2,8 p.p.` (`IC degenerado`, `1/0/11`, `p_exato = 1,000`, `p_Holm = 1,000`).
   - `F1−F3`: `+8,3 p.p.` (`IC degenerado`, `3/0/9`, `p_exato = 0,250`, `p_Holm = 1,000`).
   - Forte heterogeneidade entre famílias: em `DESC`, F1/F2/F3 ficaram `-44,4` a `-55,6 p.p.` abaixo de F0; em `MIDRANGE`, `+44,4 p.p.` acima de F0. Com `J = 12` casos intencionais (3 por família) e sem cálculo de poder, o estudo não descarta diferenças reais da ordem de ±30 p.p.
2. **Análise post hoc D60 (`02C-posthoc-1.0.0`) — EXCLUSIVAMENTE EXPLORATÓRIA / GERADORA DE HIPÓTESES:**
   - Extraindo o único bloco cercado em respostas com prosa, `S_ph` sobe para `F0=15/36 (41,7%)`, `F1=27/36 (75,0%)`, `F2=25/36 (69,4%)`, `F3=25/36 (69,4%)` (`F1−F0: +33,3 p.p., 7/0/5`; `F2/F3−F0: +27,8 p.p., 5/0/7`; `F3−F2: 0,0 p.p., 0/0/12`).
   - Como regra escolhida após ver os dados, **não** redefine `S`, **não** recebe IC/p confirmatório e **não** distingue melhora real de conteúdo de mudança no modo de falha (pois 10/13 falhas de F0 não tinham função válida).
3. **Pareto empírico (`F0` e `F1` não dominados em médias):** dominância pontual sem bandas de incerteza; dado que `ΔS` está imerso em ruído amplo, **não** ordena estratégias nem identifica ótimo.

---

## 3. Auditoria das Reconciliações Exigidas pelo Prompt Mestre

1. **Adendo matemático 02-C vs. REPORT FOR REVIEW sobre testes em `T`:**
   - **Achado confirmado (MAIOR — H01):** `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C.md` tabula `p_holm_5_contrastes = 0,002` para `T` (`F1-F0`, `F2-F0`, `F3-F0`, `F1-F3`) sem separar `T_in` (aritmético por desenho) de `T_out` (estocástico exploratório) e sem a nota de advertência adotada no `RELATORIO_FINAL.md` §8.4/§9 e `REPORT_FOR_REVIEW.md`.
   - **Recomendação:** emitir adendo de redação versionado (`ADENDO_02C_rev1` ou errata) após ratificação humana, mantendo a versão atual preservada, para acrescentar a decomposição `T = T_in (determinístico) + T_out (estocástico)` e remover a aparência de teste inferencial substantivo em `T_in`.
2. **Adendo do analisador estatístico (`ADENDO_ANALISE_ESTATISTICA.md`) vs. §8.9 do Relatório Final:**
   - **Achado confirmado (MENOR — H03):** `ADENDO_ANALISE_ESTATISTICA.md` exibe `p = 0,000` para Friedman de `T`, enquanto §8.9 exibe `< 0,001` com explicação. Registrar em errata editorial.
3. **CPS ND e B0:**
   - `E_a = ND` corretamente aplicado para `B0` (`ΣS = 0`) em `sumario_braco.csv`, `RELATORIO_FINAL.md`, `REPORT_FOR_REVIEW.md` e `ADENDO_02C`.
   - **Achado menor (H04):** na tabela resumo de `REPORT_FOR_REVIEW.md`, `B0` ainda exibe `reg_oc_qualquer = 0` e `reg_oc_denominador = 36`, apesar de §8.5 retirar `B0` da regressão por ser "não aplicável por construção".
4. **Casos degenerados de IC:** corretamente sinalizados em `RELATORIO_FINAL.md` §8.4 e `REPORT_FOR_REVIEW.md` (`≤ 3` casos não nulos em `F3-F2` e `F1-F3` para `S`, e em métricas secundárias), sem serem citados como exclusão de zero.
5. **Regras de EOS e truncamento:** `analysis_core.truncation_expected` verificada por teste unitário (`test_eos_at_cap_is_not_truncation`) e por recálculo direto dos 144 `raw/*.json` (0 divergências, 0 truncamentos, 0 EOS no teto).
6. **Procedência C05:** encerrada formalmente por **declaração do responsável** (`decisions/02BH_procedencia.md`) + 47/47 conferências determinísticas (`ADENDO_ENCERRAMENTO_02BH.md`), mantendo explicitamente que houve revisor único sem identificador pseudonimizado, amostra enriquecida por divergências e circularidade parcial na classe "sucesso apenas normalizado". Nenhuma independência foi inventada pelo software.

---

## 4. Gates Obrigatórios para Avançar ao Passo 03 (STOP ATIVO)

O Passo 03 (RSM — Superfície de Resposta) **NÃO PODE SER INICIADO** sem decisão humana expressa registrada em `MORSM_AI_LOCAL/decisions/02C.md` contendo:

1. **Decisão formal sobre o Passo 02-C:** aprovação (ou recusa/condições) da proposta `PASS COM RESSALVAS`, citando o SHA-256 completo do relatório `0fd8d07d719910dffd625fab0778c4ce184b88fe38d5ad76b9f17d3df35c980b`, do `REPORT_FOR_REVIEW.md` (`d722c332...`) e das ressalvas H01–H08.
2. **Definição de desenho de resposta (separação formato × conteúdo):** decidir se no Passo 03 conformidade de formato (`S_formato` / `S_estrito` / extração controlada) e correção funcional do conteúdo serão respostas pré-registradas separadas, preservando a regra congelada como referência.
3. **Decisão sobre o papel do feedback no Passo 03:**
   - Opção recomendada: manter o Passo 03 (RSM) focado nos fatores quantitativos fisicamente controláveis com ≥ 3 níveis reais para identificar curvatura (ex.: temperatura `T`, `top_p` ou orçamento/teto bem definidos em escala contínua, mais fatores categóricos tratados por contrastes e interações), sem tratar `F0–F3` como variável contínua de volume.
   - Se o feedback for incluído, decidir se entra como fator categórico ou se exige desenho prévio dedicado que separe volume vs. conteúdo e controle formato.
4. **Decisão sobre ampliação AST (`extended=True`):** decidir se a ampliação exploratória validada na Parte 1 passa a avaliador primário versionado (`eval-2.0.0`) somente prospectivamente (sem reclassificar 02-B).
5. **Decisão sobre amostra de tarefas/defeitos:** definir ampliação de `J` (casos e famílias, incluindo defeitos naturais/amostrados além dos 12 construídos) com análise de potência/precisão mínima e restrição mínima de qualidade pré-especificada antes de qualquer ajuste de superfície.
6. **Congelamento de protocolo 03 (`PROTOCOL_03.md` + `FROZEN_03.json`) e commit Git do checkpoint 02-C** antes de qualquer nova inferência.
