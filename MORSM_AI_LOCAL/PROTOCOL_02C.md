# Protocolo do Passo 02-C local — normalização, feedback e reparo funcional

**Versão do protocolo:** `02C-local-1.0.0` · **Avaliador do reparo:** `02C-eval-1.0.0` · **Auditoria retrospectiva:** `02C-retro-1.0.0` · **Análise:** `02C-analysis-1.0.0`
**Autorização:** `decisions/02B.md` (16/12/2026). **Fontes do escopo:** parecer 02-B §4, parecer de encerramento §5, `prompts/PASSO_02_02B_02C.md` (seção 02-C), `MORSM_AI_PROMPT_PASSO_02C_LOCAL.md`, MAT-08 do referencial v1.1.
Este protocolo foi escrito e congelado (`protocol/FROZEN_02C.json`) **antes** de qualquer geração do 02-C. Alterá-lo depois exige nova versão e novo run-id.

## 1. Escopo e hipóteses

- **Parte 1, retrospectiva (sem inferência):** auditoria dos 780 registros preservados do 02-B local, com adendo `dev_new`/`ext_test` e `cap` separado e pareado. Já executada por `step02c_retro.py` em CPU, com saída em `runs/local_v1_r2/02C_retro_cpu/`.
- **Parte 2, reparo:** uma tentativa de correção por braço, em sessão limpa. Não é uma trajetória completa de agente.
- **Hipóteses (exploratórias, por contraste planejado a:b):** H0: Δ_S(a:b) = 0 e Δ_T(a:b) = 0; H1: diferente de zero. Os contrastes são F1−F0, F2−F0 e F3−F0 (estratégia), F3−F2 (representação com a mesma informação) e F1−F3 (conteúdo e volume dentro de JSON; não é efeito causal puro do número de tokens). Nenhum fator novo.

## 2. Unidade experimental e plano

- Unidade de inferência: **caso** (J = 12: TRIM, SECOND, DESC e MIDRANGE × 3 defeitos construídos). As sementes (R = 3) são réplicas dentro do caso, e as 144 tentativas não são independentes.
- O plano é idêntico a `run.plan('02C')` (teste automático): 12 casos × 4 estratégias × 3 sementes = 144, com run-id `<caso>_<estratégia>_R<r>`. A semente da tentativa é `int(sha256('20261220'+case_id+str(r))[:8], 16)` e é **a mesma para as quatro estratégias** do mesmo caso e réplica (pareamento). A ordem de execução é: piloto embaralhado com `random.Random(20261220)` e, em seguida, o restante embaralhado com o mesmo gerador.
- **Piloto:** são as 48 tentativas da réplica R0 (12 casos × 4 estratégias). **O piloto integra as 144** (como no 02 e no 02-B: mesmo run-id, perfil e código; a campanha retoma do checkpoint e nenhuma tentativa é executada duas vezes). Isso vale só se o protocolo não for alterado depois do piloto. Se o gate do piloto reprovar, ou se qualquer alteração de código, prompt, avaliador ou plano for necessária, a campanha para, o piloto fica preservado como dado de ajuste, e uma nova campanha recebe novo run-id. Esse piloto não entra na análise confirmatória.

## 3. Tratamentos e prompt (sem alteração em relação ao plano original)

O prompt é `run.repair_prompt(caso, estratégia)`, com requisito, código inicial e instruções comuns idênticos entre os braços; só o diagnóstico varia (`run.feedback`):
- **F0:** nenhum diagnóstico (retentativa sem informação).
- **F1:** todos os 4 testes públicos (entrada, esperado, obtido, aprovado) em JSON compacto, com contagem.
- **F2:** contagem de aprovações e primeiro contraexemplo (entrada, esperado, obtido ou erro, `passed=false`) em texto.
- **F3:** exatamente os mesmos campos de F2 em JSON compacto (teste automático de equivalência de campos).
- **B0:** baseline sem retentativa. É o código inicial, sem chamada ao modelo: 0 token adicional e 0 correção por construção, com CPS ND. É distinto de F0.

## 4. Separação física de materiais

- `data/corpus_02C_generation.json` traz, por caso, requisito, código inicial e resultados do código inicial nos 4 testes públicos. É o **único** arquivo de dados lido pelo processo de geração.
- `data/corpus_02C_evaluation.json` traz os testes públicos e os 6 testes ocultos (de confirmação) com as aprovações iniciais. É lido só pelo avaliador, em processo separado e depois da geração.
- Os dois arquivos derivam deterministicamente de `data/corpus_02C.json` (hash do congelamento do 02-B). Os testes ocultos não entram no prompt nem no feedback e não são usados para escolher prompt, feedback ou resposta.

## 5. Geração (perfil e política)

- Modelo `Qwen/Qwen2.5-Coder-1.5B-Instruct`, revisão `2e1fd397ee46e1388853d2af2c993145b0f1098a`, template SHA-256 `cd8e9439…527f`, `trust_remote_code=False`, pesos do cache local (`local_files_only`).
- Amostragem com T = 0,3, top-p = 1 e top-k = 0 (desativado), `max_new_tokens` = 128, `repetition_penalty` = 1,0, `num_beams` = 1, `use_model_defaults=False`, IDs não mapeados suprimidos e parada só por EOS (151645, 151643) ou teto.
- Batch 1; uma chamada por tentativa, sem histórico de conversa; a semente é fixada antes de cada chamada.
- **Perfil preferencial:** CUDA FP16. Se houver indisponibilidade ou falha genuína de recurso (`BackendUnavailable`, OOM, erro CUDA), a exceção é registrada, a campanha parcial fica preservada e a etapa recomeça **inteira** em CPU FP32, em processo novo e pasta `02C_cpu`. Os perfis não se misturam. Erros de I/O, lógica, asserção ou avaliador não acionam o fallback: o processo para para diagnóstico.
- Cada tentativa é gravada com checkpoint atômico (intenção, depois registro bruto). A retomada só acontece no mesmo perfil e protocolo, e tentativa interrompida recebe novo `attempt` sem duplicar o registro válido. Os bytes exatos dos arquivos congelados são copiados para `repro/` da campanha.

## 6. Avaliação (`02C-eval-1.0.0`)

Sem execução de código candidato: `ast.parse` e `compile` servem só para sintaxe, e um interpretador AST restrito (`evaluators.code_eval`, `extended=True`, o mesmo do código inicial) cobre `sum`, `len`, `min`, `max`, `sorted` (com `reverse`), `abs`, índice, fatia e aritmética, com limites de tamanho, nós e valores. Não há `eval`, `exec`, `subprocess` nem importação.

Classes de resultado, em ordem:
1. `ND_truncamento`: sem EOS.
2. `invalida_sintaxe`.
3. `invalida_estrutura`: o código não é exatamente `def solve(xs)` com um `return`.
4. `ND_nao_suportado`: expressão fora do interpretador; pode estar correta.
5. `sucesso`: os 4 testes públicos e os 6 ocultos aprovados.
6. `falha_testes`.

A remoção de uma cerca Markdown integral é permitida (normalização congelada).
- **Sucesso funcional primário (`S`)** = classe `sucesso`. ND conta como não sucesso, o que dá o limite inferior. Sensibilidades: ND como sucesso (limite superior) e sucesso entre os determinados.
- **Sucesso estrito** = `S` e sem cerca.
- **Regressão (MAT-08)**, por conjunto (públicos e ocultos separados), com b_i a aprovação do código inicial e a_i a aprovação após a correção: R_count = Σ 1(b_i = 1, a_i = 0), R_any = 1(R_count > 0) e R_rate = R_count / Σ b_i. É ND se Σ b_i = 0, ou se a saída não é determinada (truncada, inválida ou não suportada).
- **Conferência cruzada:** S e o sucesso estrito devem coincidir com `run.eval_repair` (código do plano original) em todas as tentativas.

## 7. Tokens e custo

T_in = tokens do prompt renderizado com o template; T_out = tokens gerados, com o EOS incluído; T = T_in + T_out. Os tokens do feedback isolado (`feedback_tokens_standalone`) são só descritivos e **não** se somam a T, porque já estão no prompt. O custo marginal de entrada é a diferença exata entre o prompt renderizado do braço e o F0 do mesmo caso. Custo por sucesso: E_a = Σ T / Σ S (ND se Σ S = 0). Inclui as tentativas malsucedidas, mede só o custo de reparo de uma tentativa e não é custo de trajetória completa nem de política de retentativas ilimitadas (o código inicial artificial não teve custo de geração).

## 8. Análise (`02C-analysis-1.0.0`)

- Por braço e por família: n, S, estrito, ND por motivo, truncamento, aprovação pública e oculta, tokens (média, mediana, desvio-padrão, quantis), latência de geração e de avaliação, E_a e regressões com denominadores. Variância dos tokens dentro do caso (entre sementes) e entre casos (ddof = 0, lei da variância total).
- **Contrastes:** Δ̂_Y = (1/J) Σ_j (1/R) Σ_r (Y_jra − Y_jrb) para S, sucesso estrito, T, T_in, T_out, latência e truncamento. Bootstrap pareado por caso com 2000 reamostragens (`numpy.random.default_rng(20261220)`), mantendo sementes e braços do caso; intervalo percentílico de 95 %, descritivo e condicionado a 12 casos intencionais. Há também um teste exato de inversão de sinais das 12 diferenças por caso (2¹² arranjos), exploratório, com ajuste de Holm sobre os 5 contrastes em cada métrica primária (S e T). Sensibilidade por família: Δ por família e Δ excluindo uma família de cada vez.
- **Pareto empírico** (T médio × 1 − S), com variabilidade de tokens e regressão como dimensões adicionais declaradas; B0 entra como ponto de referência. Não se declara ótimo global.
- O analisador estatístico obrigatório (`analise_estatistica.py grupos`, `--uso explicacao`, bloco = caso) roda sobre as médias por caso. Veredito, achados e código de saída vão para `ADENDO_ANALISE_ESTATISTICA.md`.

## 9. Gate do piloto (congelado aqui; verifica só a validade operacional)

O gate é aplicado às 48 tentativas R0 e **não** exige ganho do feedback. Todas as condições são bloqueantes:

| ID | Condição |
|---|---|
| P01 | Identidade do tokenizer e do modelo (cabeça 151936, 271 IDs não mapeados, EOS {151645, 151643}), template e revisão congelados |
| P02 | Código e dados com os hashes de `protocol/FROZEN_02C.json`; cópia em `repro/` com os mesmos bytes |
| P03 | 48/48 registros válidos, run-id únicos, todos do subconjunto piloto, composição de 12 casos × 4 estratégias em R0 |
| P04 | Metadados (semente, teto, T, estratégia, caso, réplica) iguais ao plano |
| P05 | Contabilidade: T = T_in + T_out, T_in = \|input_ids\| e T_out = \|output_ids\| |
| P06 | EOS só na última posição; truncamento igual a `analysis_core.truncation_expected` (EOS exatamente no teto não é truncamento); `stop_reason` coerente |
| P07 | Nenhum ID não mapeado ou fora da cabeça na entrada ou na saída |
| P08 | Auditoria da política (scores do HF × política independente) ≤ 2e−4, ou núcleo equivalente por empate |
| P09 | Sem defaults ocultos: `repetition_penalty` 1,0, `num_beams` 1, `use_model_defaults=False`, T/top-p/top-k/teto/semente iguais ao plano |
| P10 | O prompt é idêntico a `repair_prompt(material de geração)`; os SHA-256 conferem; `input_ids` = tokenização do prompt renderizado, reconferida com o tokenizer |
| P11 | F1–F3 = prompt F0 + `\nPublic test diagnostic:\n` + diagnóstico; prompts iguais entre sementes do mesmo caso e estratégia |
| P12 | Tokens marginais = T_in − T_in(F0 do caso); 0 em F0 e > 0 em F1–F3; tokens do feedback isolado = 0 em F0 e > 0 nos demais |
| P13 | Nenhum teste oculto no prompt: entradas citadas no diagnóstico ⊆ entradas públicas, e nenhuma entrada oculta serializada no texto do diagnóstico |
| P14 | Avaliador `02C-eval-1.0.0` aplicado a 48/48 sem erro de infraestrutura; conferência cruzada com `run.eval_repair` sem divergência |
| P15 | MAT-12: N_plan = N_válido + N_falho + N_pendente + N_inválido, com N_falho = N_pendente = N_inválido = 0 |
| P16 | Nenhuma intenção órfã (toda intenção iniciada tem registro concluído ou falha registrada) |
| P17 | Um único perfil (dispositivo e dtype) em todos os registros |

Gate final da campanha: as mesmas condições sobre 144/144, mais a completude do pareamento (cada caso × réplica com os 4 braços).

## 10. Parada e limites

STOP ao fim do 02-C. Não há Passo 03, RSM, misturas, otimização, novo teste de Mahalanobis ou kNN, nem fator novo. Os 12 defeitos são construídos e não representam a distribuição natural de erros. O modelo é aberto e local, e nada se generaliza ao Claude Code comercial.
