# MORSM-AI — Passo 02-C: normalização, feedback e reparo funcional (execução local)

Campanha `local_v1_r2/02C_cuda`; protocolo `02C-local-1.0.0`; avaliador `02C-eval-1.0.0`; análise `02C-analysis-1.0.0`; auditoria retrospectiva `02C-retro-1.0.0`. Gerado em 2026-12-16T19:13:47Z. Estado computacional: **COMPUTACIONAL_COMPLETO**; revisão científica: **PENDENTE**. Este relatório não é aprovação.

## 1. Escopo, autorização e hipóteses

Autorização: `decisions/02B.md` (SHA-256 `7d787b229b189c09bb52633f6ace40b7e06abd4af3d95c36192df26b9264fa3e`), texto do responsável de 16/12/2026; C05 por declaração do responsável (`decisions/02BH_procedencia.md`). Escopo congelado: auditoria retrospectiva sem inferência e reparo de 12 casos construídos com F0–F3 (uma tentativa por braço). Excluídos: Passo 03, RSM, misturas, otimização, Mahalanobis/kNN e fatores novos.

Hipóteses (exploratórias, por contraste planejado a:b): H0: Δ_S = 0 e Δ_T = 0; H1: Δ ≠ 0. Contrastes: F1−F0, F2−F0, F3−F0 (estratégia), F3−F2 (representação com a mesma informação), F1−F3 (conteúdo/volume em JSON; não é efeito causal puro do número de tokens).

## 2. Equações

$$T_{jra}=T_{in,jra}+T_{out,jra},\qquad S_{jra}=\mathbf 1\{\text{sucesso funcional}\},\qquad \widehat\Delta_{Y,a:b}=\frac1J\sum_{j=1}^J\frac1R\sum_{r=1}^R(Y_{jra}-Y_{jrb}),$$

$$R_{count}=\sum_i\mathbf 1(b_i=1,a_i=0),\quad R_{any}=\mathbf 1(R_{count}>0),\quad R_{rate}=R_{count}/\textstyle\sum_i b_i,\qquad E_a=\sum_{jr}T_{jra}\Big/\sum_{jr}S_{jra}.$$

Na primeira equação, $j$ é o caso (J = 12), $r$ a semente (R = 3) e $a$ o braço; $T_{in}$ conta o prompt renderizado com o template e $T_{out}$ inclui o EOS. $b_i$ e $a_i$ indicam a aprovação do teste $i$ antes e depois da correção, separadamente para os testes públicos e os ocultos. $R_{rate}$ é ND se $\sum_i b_i=0$ ou se a saída não é determinada; $E_a$ é ND se $\sum S=0$.

## 3. Ambiente

| item | valor |
| --- | --- |
| model | Qwen/Qwen2.5-Coder-1.5B-Instruct |
| revision | 2e1fd397ee46e1388853d2af2c993145b0f1098a |
| template_sha | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| device | cuda |
| dtype | torch.float16 |
| gpu | NVIDIA GeForce RTX 5070 Laptop GPU |
| torch | 2.14.1+cu130 |
| transformers | 4.57.1 |
| cuda | 13.0 |
| python | 3.11.9 (tags/v3.11.9:de54cf5, Apr  2 2024, 10:12:12) [MSC v.1938 64 bit (AMD64)] |
| platform | Windows-10-10.0.26300-SP0 |
| cpu_threads | 24 |
| vocab | 151936 |
| eos | [151645, 151643] |
| pad | 151643 |
| tokenizer_class | Qwen2TokenizerFast |
| sdpa | sdpa |

Congelamento: `protocol/FROZEN_02C.json` (SHA-256 `8a21345e6f2105c8dfcf6667f136b8443adcd777884fd5c6f5f4c1278062117b`), pytest `170 passed in 9.61s` (código 0). Bytes exatos dos arquivos congelados em `repro/`. Escrita local fora do OneDrive e exportação com SHA-256.

| arquivo | sha256 |
| --- | --- |
| step02c.py | 0aabec3d6636a29c5a72c91d082a29c2eb35080a2bcb1e7b70606d6df30f9a2c |
| run.py | 51818cd5b1d0607f97cd2e89bc0a7911842b9587bb0ef2d35dbf51e832642fce |
| engine.py | f183ae5d208f81f7816adc4c2b842a447af6e0ea0747881b82db0bd7ef7ca0b3 |
| evaluators.py | c406765551e0cbd1918364723bd242abd8ffc7d5a9e7074de7caf68082149052 |
| analysis_core.py | d3976367a7243fd14fbe3b724b4641b038bbcf7445d03e7759ff769fb147b052 |
| PROTOCOL_02C.md | 46d07f4e985471b715169ff9b6d6430700b0d49953082a2c9a1ca0823c8010ed |
| data/corpus_02C.json | ed82acca0aa654970a3b685a516829ff2c4e2fed9312d2ec19e56ef418053a0c |
| data/corpus_02C_generation.json | 4818b64705c314ed18cfc0fd201208298c5621ae52130010f63a2f489f46f09b |
| data/corpus_02C_evaluation.json | cc6d266347659cba191b7478ec606b4d42f7957254b6dd3cca54ead48e0241d6 |

## 4. Gates

**Entrada (gate 1.1.0, `runs/gate_02C_v1_1/`):** 18/18 condições cumpridas; bloqueios: nenhum.

| id | condicao | estado |
| --- | --- | --- |
| C01 | Parecer original do 02-B copiado para a raiz, sem substituição | CUMPRIDO |
| C02 | Relatórios de referência íntegros (02-B e 02-B.M originais) | CUMPRIDO |
| C03 | 02-B §3.1: G10 corrigida, predições individuais, consistência, AUC por família, limite do Brier no truncamento | CUMPRIDO |
| C04 | 02-B §3.2: cinco contrastes externos, replicação dos 17, métodos de intervalo e multiplicidade | CUMPRIDO |
| C05 | 02-B §3.3: auditoria humana independente e cega de F08/F01C/F10 e ND | CUMPRIDO |
| C06 | 02-B §3.4: variância em três níveis, Pareto externo, sensibilidade sem F08, custo × desempenho por família | CUMPRIDO |
| C07 | 02-B §3.5: gate de EOS corrigido com teste unitário do caso EOS no teto; o gate do 02-C usa a mesma função | CUMPRIDO |
| C08 | 02-B §3.5: versões de código de geração, avaliação e análise separadas; manifesto histórico e atual | CUMPRIDO |
| C09 | Revisão adversarial (reviewer2) do pacote de encerramento, com cada achado tratado | CUMPRIDO |
| C10 | Ajustes de encerramento do 02-B.M (F08, D46/D48, M08 OOF interno, M10, linguagem, rev1, manifesto) | CUMPRIDO |
| C11 | Referencial v1.1 consolidado; v1.0 e extensão preservados | CUMPRIDO |
| C12 | Decisão humana do 02-B.M registrada separadamente; decisions/02BM.md mantido | CUMPRIDO |
| C13 | Autorização humana real do 02-C em decisions/02B.md (data, texto do responsável, hashes do relatório e dos pareceres, escopo) | CUMPRIDO |
| C14 | Corpus do 02-C congelado e íntegro (hash), estrutura do plano original, oráculo independente, falha inicial reproduzida e materiais de geração/avaliação separados | CUMPRIDO |
| C15 | Plano 02-C 144 tentativas / piloto 48, adaptador do tokenizer (lista, mapping, tensor; rejeita lote, vazio, bool, IDs inválidos) e protocolo 02-C congelado | CUMPRIDO |
| C16 | GPU CUDA disponível; código de fallback automático para CPU presente (processo novo, perfil separado) | CUMPRIDO |
| C17 | Nenhum fator novo (kNN, Mahalanobis) acrescentado ao 02-C; nenhum script do encerramento carrega o modelo | CUMPRIDO |
| C18 | Testes automáticos do projeto | CUMPRIDO |

**Smoke (não científico, `smoke/02C_cuda_20261216T185528Z/smoke.json`):** estado ok; adaptador aceita {"list": true, "mapping": true, "tensor_1xn": true, "raw_return_type": "list", "dict_return_type": "BatchEncoding"} e rejeita {"empty": true, "bool_ids": true, "batch2": true, "negative": true, "floats": true, "tensor_2xn": true}; 48 prompts reais válidos (108–276 tokens); mesma semente → mesma saída: True; pico de VRAM 3157090304 bytes.

**Piloto (48, R0), gate congelado em `PROTOCOL_02C.md` §9:**

| id | condicao | estado | detalhe |
| --- | --- | --- | --- |
| P01 | Identidade tokenizer/modelo, template e revisão | OK | {"vocab": 151936, "eos": [151645, 151643], "unmapped": 271} |
| P02 | Hashes congelados = repro/ = arquivos atuais | OK | 9 arquivos |
| P03 | 48/48 registros válidos, únicos, do subconjunto, composição completa | OK | 48 registros; extras fora do plano: [] |
| P04 | Metadados = plano | OK | [] |
| P05 | T = T_in + T_out; contagens = \|ids\| | OK | [] |
| P06 | EOS só no fim; truncamento = analysis_core.truncation_expected; stop_reason coerente | OK | 0 truncadas; EOS exatamente no teto: 0; incoerentes: [] |
| P07 | Sem IDs não mapeados ou fora da cabeça | OK | [] |
| P08 | Auditoria da política ≤ 2e−4 (ou núcleo equivalente por empate) | OK | máx. filter_delta 8.610673031539395e-07; execuções com empate 0 |
| P09 | Sem defaults ocultos; T/top-p/top-k/teto/semente = plano | OK | [] |
| P10 | Prompt = repair_prompt(material de geração); SHA-256; input_ids = tokenização reconferida | OK | [] |
| P11 | F1–F3 = F0 + separador + diagnóstico; prompt igual entre sementes | OK | divergentes []; máx. prompts distintos por caso×estratégia 1 |
| P12 | Tokens marginais e do feedback isolado coerentes | OK | [] |
| P13 | Nenhum teste oculto no diagnóstico (entradas citadas ⊆ públicas) | OK | [] |
| P14 | Avaliador 02C-eval-1.0.0 em todos; conferência cruzada com run.eval_repair | OK | sem avaliação ou divergentes: [] |
| P15 | MAT-12: N_plan = válidos + falhos + pendentes + inválidos (falhos/pendentes/inválidos = 0) | OK | {"N_plan": 48, "N_valid": 48, "N_failed_attempts": 0, "N_pending": 0, "N_invalid": 0} |
| P16 | Sem intenção órfã | OK | [] |
| P17 | Um único perfil em todos os registros | OK | [('cuda', 'torch.float16')] |

**Gate final (144):**

| id | condicao | estado | detalhe |
| --- | --- | --- | --- |
| P01 | Identidade tokenizer/modelo, template e revisão | OK | {"vocab": 151936, "eos": [151645, 151643], "unmapped": 271} |
| P02 | Hashes congelados = repro/ = arquivos atuais | OK | 9 arquivos |
| P03 | 144/144 registros válidos, únicos, do subconjunto, composição completa | OK | 144 registros; extras fora do plano: [] |
| P04 | Metadados = plano | OK | [] |
| P05 | T = T_in + T_out; contagens = \|ids\| | OK | [] |
| P06 | EOS só no fim; truncamento = analysis_core.truncation_expected; stop_reason coerente | OK | 0 truncadas; EOS exatamente no teto: 0; incoerentes: [] |
| P07 | Sem IDs não mapeados ou fora da cabeça | OK | [] |
| P08 | Auditoria da política ≤ 2e−4 (ou núcleo equivalente por empate) | OK | máx. filter_delta 1.2302306287570453e-06; execuções com empate 0 |
| P09 | Sem defaults ocultos; T/top-p/top-k/teto/semente = plano | OK | [] |
| P10 | Prompt = repair_prompt(material de geração); SHA-256; input_ids = tokenização reconferida | OK | [] |
| P11 | F1–F3 = F0 + separador + diagnóstico; prompt igual entre sementes | OK | divergentes []; máx. prompts distintos por caso×estratégia 1 |
| P12 | Tokens marginais e do feedback isolado coerentes | OK | [] |
| P13 | Nenhum teste oculto no diagnóstico (entradas citadas ⊆ públicas) | OK | [] |
| P14 | Avaliador 02C-eval-1.0.0 em todos; conferência cruzada com run.eval_repair | OK | sem avaliação ou divergentes: [] |
| P15 | MAT-12: N_plan = válidos + falhos + pendentes + inválidos (falhos/pendentes/inválidos = 0) | OK | {"N_plan": 144, "N_valid": 144, "N_failed_attempts": 0, "N_pending": 0, "N_invalid": 0} |
| P16 | Sem intenção órfã | OK | [] |
| P17 | Um único perfil em todos os registros | OK | [('cuda', 'torch.float16')] |
| P18 | Pareamento completo: cada caso × réplica com os 4 braços | OK | 36/36 |

## 5. Desvios e decisões tomadas sem orientação explícita

- O protocolo existente não trazia gate de piloto explícito para o 02-C. O gate (P01–P17) foi transposto do gate congelado do 02-B e registrado em `PROTOCOL_02C.md` §9 **antes** da geração; ele verifica só a validade operacional (D56).
- O piloto (R0) integra as 144 tentativas, como no 02 e no 02-B. Isso foi resolvido documentalmente antes da geração, e o protocolo não foi alterado depois do piloto (D57).
- O executor do 02-C é `step02c.py`, e não o esboço de `run.py`, que avaliava no mesmo processo com o corpus completo, contava a regressão só nos ocultos e não media o tempo de avaliação. Os prompts, o plano e o avaliador do plano original são reusados e conferidos (P10, P14, testes) (D58).
- Os materiais de geração e de avaliação foram separados fisicamente em dois arquivos derivados de `corpus_02C.json` (D58).
- O REPORT_FOR_REVIEW do 02-B.H tinha inventário defasado. A causa foi identificada (ordem de escrita) e não é verificável byte a byte; foi gerado um manifesto novo, sem alterar os arquivos (D59).

## 6. Parte 1 — Auditoria retrospectiva (sem inferência)

Fonte: JSON brutos de `runs/local_v1_r2/02B_cuda` (4620 registros; os 780 preservados são 720 principais e 60 de código). Saída: `runs/local_v1_r2/02C_retro_cpu`. Verificações: 9/9.

| verificacao | observado | ok |
| --- | --- | --- |
| registros planejados lidos dos JSON brutos (sem CSV) | 4620 | sim |
| run_id únicos (sem duplicação) | 4620 | sim |
| 780 preservados = 720 principais + 60 de código | {'main': 720, 'code': 60} | sim |
| avaliador histórico reaplicado reproduz os campos gravados (sucesso, normalizado, semântica, classe) | 4620 | sim |
| ampliação nunca retira sucesso estrito histórico | 0 | sim |
| ampliação nunca recupera truncamento | 0 | sim |
| torch/transformers não importados | [] | sim |
| figuras: marcas desenhadas = esperadas e > 0 | [{'figura': 'G01_retro_transicoes', 'marcas': 36, 'esperadas': 36}, {'figura': 'G02_retro_F08', 'marcas': 6, 'esperadas': 6}, {'figura': 'G03_retro_codigo', 'marcas': 12, 'esperadas': 12}] | sim |
| campanha 02-B inalterada (manifesto antes/depois) | 9426 | sim |

O avaliador histórico congelado (`extended=False`) é reaplicado e reproduz os campos gravados em todos os registros. A ampliação do 02-C (`extended=True`: equivalência aritmética da F08 por AST restrita, padrões lambda de C_SORT, índice, fatia e `sorted(reverse=)`) tem versão própria e é **exploratória**; nenhum sucesso histórico é redefinido.

| phase | n | hist_estrito | hist_normalizado | ext_normalizado | ext_sem_correta | ext_sem_incorreta | ext_sem_ND | hist_sem_ND | truncados | tokens | CPS_hist_estrito | CPS_hist_normalizado | CPS_ext_normalizado | recuperado_so_por_normalizacao | alterado_so_pela_ampliacao |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| code | 60 | 0 | 54 | 59 | 59 | 1 | 0 | 6 | 0 | 5913 | ND | 109,500 | 100,220 | 54 | 5 |
| main | 720 | 279 | 393 | 393 | 400 | 268 | 52 | 126 | 29 | 61452 | 220,258 | 156,366 | 156,366 | 114 | 0 |

| phase | family | n | hist_estrito | hist_normalizado | ext_normalizado | ext_sem_correta | ext_sem_incorreta | ext_sem_ND | hist_sem_ND | truncados | tokens | CPS_hist_estrito | CPS_hist_normalizado | CPS_ext_normalizado | recuperado_so_por_normalizacao | alterado_so_pela_ampliacao |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| code | C_MEAN | 20 | 0 | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 1950 | ND | 97,500 | 97,500 | 20 | 0 |
| code | C_RANGE | 20 | 0 | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 2000 | ND | 100,000 | 100,000 | 20 | 0 |
| code | C_SORT | 20 | 0 | 14 | 19 | 19 | 1 | 0 | 6 | 0 | 1963 | ND | 140,214 | 103,316 | 14 | 5 |
| main | F01C | 120 | 47 | 49 | 49 | 49 | 67 | 4 | 4 | 1 | 11442 | 243,447 | 233,510 | 233,510 | 2 | 0 |
| main | F04 | 120 | 0 | 105 | 105 | 105 | 13 | 2 | 2 | 0 | 10330 | ND | 98,381 | 98,381 | 105 | 0 |
| main | F07 | 120 | 44 | 44 | 44 | 44 | 70 | 6 | 6 | 1 | 8292 | 188,455 | 188,455 | 188,455 | 0 | 0 |
| main | F08 | 120 | 1 | 1 | 1 | 8 | 78 | 34 | 108 | 27 | 13517 | 13517,000 | 13517,000 | 13517,000 | 0 | 0 |
| main | F10 | 120 | 95 | 95 | 95 | 95 | 25 | 0 | 0 | 0 | 8760 | 92,211 | 92,211 | 92,211 | 0 | 0 |
| main | F12 | 120 | 92 | 99 | 99 | 99 | 15 | 6 | 6 | 0 | 9111 | 99,033 | 92,030 | 92,030 | 7 | 0 |

Distinções (780 preservados): normalização é a retirada de cerca integral, pela regra congelada; equivalência aritmética é o valor correto sem o formato exigido; correção procedimental só se avalia onde a revisão a classificou; reparo semântico **não** é feito, porque nenhuma regra altera conteúdo.

| distincao | n |
| --- | --- |
| ND por truncamento (não recuperável) | 29 |
| equivalência aritmética sem conformidade de formato | 7 |
| normalização (cerca integral, regra congelada) | 168 |
| recuperado só pela ampliação AST (exploratório) | 5 |
| sem recuperação | 292 |
| sucesso estrito histórico | 279 |

<p align="center">Figura 1 - Transições de classe entre o avaliador histórico e a ampliação do 02-C</p>

![Transições de classe entre o avaliador histórico e a ampliação do 02-C](figures/G01_retro_transicoes.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-B local (sem nova inferência).

A Figura 1 cruza a classe dada pelo avaliador histórico (linhas) com a classe dada pela ampliação (colunas) nos 780 registros preservados; a diagonal são os registros que não mudam. A Figura 2 mostra a F08, e a Figura 3 as respostas de código.

<p align="center">Figura 2 - Classes semânticas da F08 pelos dois avaliadores</p>

![Classes semânticas da F08 pelos dois avaliadores](figures/G02_retro_F08.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-B local (sem nova inferência).

<p align="center">Figura 3 - Respostas de código suportadas e com sucesso normalizado</p>

![Respostas de código suportadas e com sucesso normalizado](figures/G03_retro_codigo.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-B local (sem nova inferência).

**Contra a referência independente (revisão cega de 555 itens, revisor único, declaração do responsável):**

| avaliador | recorte | n | concordancia_3 | FP | FN | avaliador_ND | revisao_ND | n_determinados_ambos | concordancia_determinados |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| histórico (extended=False) | todos | 555 | 0,335 | 0 | 36 | 389 | 20 | 166 | 1,000 |
| histórico (extended=False) | F08 | 382 | 0,065 | 0 | 30 | 377 | 20 | 5 | 1,000 |
| histórico (extended=False) | sem F08 | 173 | 0,931 | 0 | 6 | 12 | 0 | 161 | 1,000 |
| ampliação 02-C (extended=True) | todos | 555 | 0,959 | 0 | 9 | 43 | 20 | 512 | 1,000 |
| ampliação 02-C (extended=True) | F08 | 382 | 0,971 | 0 | 3 | 31 | 20 | 351 | 1,000 |
| ampliação 02-C (extended=True) | sem F08 | 173 | 0,931 | 0 | 6 | 12 | 0 | 161 | 1,000 |

Equivalência pela ampliação × categoria de procedimento da F08 atribuída na auditoria do 02-B.H:

| categoria | ext_semantic | n |
| --- | --- | --- |
| denominador fora da raiz | incorreta | 123 |
| desvios incorretos (termos ausentes ou entre pares) | incorreta | 88 |
| erro de cálculo da média | incorreta | 56 |
| erro de cálculo da variância (aritmético) | incorreta | 4 |
| erro de cálculo da variância (divisor) | incorreta | 40 |
| erro de cálculo da variância (soma já calculada errada, divisor correto) | incorreta | 7 |
| erro de precedência (divisão só do último termo) | incorreta | 4 |
| expressão fora do subconjunto analisável (texto, funções, domínio inválido) | ND | 8 |
| expressão matematicamente equivalente | correta | 28 |
| outros | incorreta | 1 |
| representação em LaTeX (fora do subconjunto analisável) | ND | 3 |
| truncamento | ND | 20 |

Circularidade parcial: a classe "sucesso apenas normalizado" da revisão foi derivada pela regra congelada aplicada com o oráculo, e a auditoria F08 do 02-B.H usa o mesmo parser aritmético do oráculo. A concordância nessas partes não prova independência. A equivalência do valor final não valida o procedimento: as categorias de procedimento acima vêm da revisão e não do avaliador.

Custo computacional da avaliação (CPU, não são tokens de LLM): | avaliador | registros | segundos_total | ms_por_registro | ms_p95 |
| --- | --- | --- | --- | --- |
| histórico | 4620 | 0,036 | 0,008 | 0,012 |
| ampliação 02-C | 4620 | 0,042 | 0,009 | 0,047 |

**Teste de referência contra o Colab** (780 registros do Colab reconstruídos do Markdown de `historico/02C.md` §8; **não** são os bytes originais: `<br>` virou quebra de linha, o preenchimento das células foi retirado, e `<br>` literal ou espaços nas bordas são irrecuperáveis):

| item | colab | reavaliacao_local | confere |
| --- | --- | --- | --- |
| main_old_success | 277 | 277 | sim |
| main_new_success | 389 | 389 | sim |
| main_semantic_correct | 397 | 397 | sim |
| main_semantic_pending | 49 | 49 | sim |
| main_semantic_incorrect | 274 | 274 | sim |
| code_new_success | 59 | 59 | sim |
| code_n | 60 | 60 | sim |
| F08_semantic_correct | 9 | 9 | sim |
| F08_semantic_incorrect | 79 | 79 | sim |
| F08_semantic_pending | 32 | 32 | sim |
| main_tokens | 61430 | 61430 | sim |

Concordância linha a linha: sucesso 780/780, sucesso novo 780/780, semântica revista 780/780. As taxas do Colab **não** são metas da campanha local, e os dados das duas fontes não foram concatenados.

Adendo `dev_new`/`ext_test` (2400 registros), separado:

| block | family | n | hist_estrito | hist_normalizado | ext_normalizado | ext_sem_correta | ext_sem_incorreta | ext_sem_ND | hist_sem_ND | truncados | tokens | CPS_hist_estrito | CPS_hist_normalizado | CPS_ext_normalizado | recuperado_so_por_normalizacao | alterado_so_pela_ampliacao |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dev_new | F01C | 240 | 107 | 112 | 112 | 114 | 120 | 6 | 6 | 0 | 23126 | 216,131 | 206,482 | 206,482 | 5 | 0 |
| dev_new | F04 | 240 | 3 | 169 | 169 | 169 | 62 | 9 | 9 | 1 | 21961 | 7320,333 | 129,947 | 129,947 | 166 | 0 |
| dev_new | F07 | 240 | 88 | 88 | 88 | 88 | 145 | 7 | 7 | 2 | 16653 | 189,239 | 189,239 | 189,239 | 0 | 0 |
| dev_new | F08 | 240 | 0 | 0 | 0 | 9 | 134 | 97 | 223 | 65 | 29924 | ND | ND | ND | 0 | 0 |
| dev_new | F10 | 240 | 180 | 181 | 181 | 181 | 59 | 0 | 0 | 0 | 17605 | 97,806 | 97,265 | 97,265 | 1 | 0 |
| dev_new | F12 | 240 | 141 | 151 | 151 | 151 | 83 | 6 | 6 | 0 | 18561 | 131,638 | 122,921 | 122,921 | 10 | 0 |
| ext_test | X01 | 240 | 78 | 78 | 78 | 78 | 160 | 2 | 2 | 0 | 15277 | 195,859 | 195,859 | 195,859 | 0 | 0 |
| ext_test | X02 | 240 | 1 | 56 | 56 | 56 | 174 | 10 | 10 | 3 | 21196 | 21196,000 | 378,500 | 378,500 | 55 | 0 |
| ext_test | X03 | 240 | 112 | 113 | 113 | 113 | 121 | 6 | 6 | 0 | 19384 | 173,071 | 171,540 | 171,540 | 1 | 0 |
| ext_test | X04 | 240 | 194 | 223 | 223 | 223 | 15 | 2 | 2 | 0 | 20661 | 106,500 | 92,650 | 92,650 | 29 | 0 |

Bloco de teto (1440 registros pareados por trajetória com a execução principal; não são independentes), separado:

| cap | family | n | hist_estrito | hist_normalizado | ext_normalizado | ext_sem_correta | ext_sem_incorreta | ext_sem_ND | hist_sem_ND | truncados | tokens | CPS_hist_estrito | CPS_hist_normalizado | CPS_ext_normalizado | recuperado_so_por_normalizacao | alterado_so_pela_ampliacao |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 48 | F01C | 120 | 47 | 49 | 49 | 49 | 67 | 4 | 4 | 1 | 11394 | 242,426 | 232,531 | 232,531 | 2 | 0 |
| 48 | F04 | 120 | 0 | 105 | 105 | 105 | 13 | 2 | 2 | 0 | 10330 | ND | 98,381 | 98,381 | 105 | 0 |
| 48 | F07 | 120 | 44 | 44 | 44 | 44 | 70 | 6 | 6 | 2 | 8231 | 187,068 | 187,068 | 187,068 | 0 | 0 |
| 48 | F08 | 120 | 1 | 1 | 1 | 8 | 76 | 36 | 108 | 29 | 12209 | 12209,000 | 12209,000 | 12209,000 | 0 | 0 |
| 48 | F10 | 120 | 95 | 95 | 95 | 95 | 25 | 0 | 0 | 0 | 8760 | 92,211 | 92,211 | 92,211 | 0 | 0 |
| 48 | F12 | 120 | 92 | 99 | 99 | 99 | 15 | 6 | 6 | 0 | 9111 | 99,033 | 92,030 | 92,030 | 7 | 0 |
| 192 | F01C | 120 | 47 | 49 | 49 | 49 | 67 | 4 | 4 | 1 | 11538 | 245,489 | 235,469 | 235,469 | 2 | 0 |
| 192 | F04 | 120 | 0 | 105 | 105 | 105 | 13 | 2 | 2 | 0 | 10330 | ND | 98,381 | 98,381 | 105 | 0 |
| 192 | F07 | 120 | 44 | 44 | 44 | 44 | 70 | 6 | 6 | 0 | 8309 | 188,841 | 188,841 | 188,841 | 0 | 0 |
| 192 | F08 | 120 | 1 | 1 | 1 | 8 | 78 | 34 | 108 | 27 | 16109 | 16109,000 | 16109,000 | 16109,000 | 0 | 0 |
| 192 | F10 | 120 | 95 | 95 | 95 | 95 | 25 | 0 | 0 | 0 | 8760 | 92,211 | 92,211 | 92,211 | 0 | 0 |
| 192 | F12 | 120 | 92 | 99 | 99 | 99 | 15 | 6 | 6 | 0 | 9111 | 99,033 | 92,030 | 92,030 | 7 | 0 |

Limites da inferência retrospectiva: as classes dependem dos avaliadores; a revisão é de uma pessoa e é enriquecida por divergências; a ampliação recupera só o que a AST restrita suporta; nada disso é nova evidência de geração.

## 7. Parte 2 — Métodos do reparo

Descritos em `PROTOCOL_02C.md` §2–§8 e congelados. Resumo: 12 casos × 4 estratégias × 3 sementes pareadas = 144 tentativas, com piloto R0 = 48 integrado; T = 0,3, top-p = 1, top-k = 0 e teto de 128 tokens; sessão limpa por tentativa; ordem aleatorizada com semente 20261220. Os 4 testes públicos alimentam o diagnóstico; os 6 ocultos ficam num material separado e são avaliados em processo separado. Avaliação por AST restrita, sem execução do código candidato. Unidade de inferência: o caso.

## 8. Resultados

**Completude:** 144/144 tentativas válidas e avaliadas; erros de infraestrutura: 0 (MAT-12 no gate final). Denominadores por braço: 36 tentativas, 12 casos.

### 8.1 Por braço

| strategy | n | S | taxa_S | S_estrito | ND_truncamento | ND_nao_suportado | invalida_sintaxe | invalida_estrutura | falha_testes | publicos_todos | ocultos_todos | T_in_media | T_out_media | T_media | T_mediana | T_dp | E_tokens_por_sucesso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | 36 | 0 | 0,000 | 0 | 0 | 0 | 0 | 0 | 36 | 0 | 0 | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 | ND |
| F0 | 36 | 13 | 0,361 | 0 | 0 | 3 | 13 | 0 | 7 | 13 | 13 | 117,917 | 23,111 | 141,028 | 140,500 | 10,374 | 390,538 |
| F1 | 36 | 15 | 0,417 | 0 | 0 | 3 | 12 | 0 | 6 | 15 | 15 | 229,333 | 30,944 | 260,278 | 252,000 | 31,241 | 624,667 |
| F2 | 36 | 11 | 0,306 | 0 | 0 | 2 | 16 | 0 | 7 | 11 | 11 | 159,583 | 35,806 | 195,389 | 192,000 | 23,368 | 639,455 |
| F3 | 36 | 12 | 0,333 | 0 | 0 | 3 | 14 | 0 | 7 | 12 | 12 | 159,750 | 36,944 | 196,694 | 190,000 | 25,295 | 590,083 |

B0 é o baseline sem retentativa, isto é, o código inicial sem chamada ao modelo: 0 token adicional e 0 correção por construção, com CPS (E) ND. F0 é uma retentativa sem diagnóstico, distinta de B0. E (tokens observados de reparo por sucesso) inclui as tentativas sem sucesso, é ND quando não há sucesso e não é o custo de uma política de retentativas ilimitadas. O custo de gerar o código inicial não existe (código construído), então não há economia de ponta a ponta medida.

<p align="center">Figura 4 - Aprovação nos testes públicos e ocultos e sucesso funcional por braço</p>

![Aprovação nos testes públicos e ocultos e sucesso funcional por braço](figures/G04_sucesso_publico_oculto.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

A Figura 4 mostra, por braço, a proporção de tentativas que aprovaram os 4 testes públicos, os 6 ocultos e os 10 juntos (sucesso S). Os losangos marcam a taxa S só do piloto (R0, 12 tentativas por braço). A taxa de testes aprovados e a taxa de casos totalmente corrigidos são medidas diferentes.

<p align="center">Figura 5 - Decomposição dos tokens por tentativa</p>

![Decomposição dos tokens por tentativa](figures/G05_tokens_decomposicao.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

Na Figura 5, cada barra empilha o prompt comum (F0 renderizado), o acréscimo do diagnóstico no prompt (diferença exata entre prompts renderizados) e a saída com EOS. Os tokens do diagnóstico isolado não se somam de novo, porque já estão no prompt.

| strategy | feedback_isolado_media | marginal_media | lat_ger_media_s | lat_ger_mediana_s | aval_ms_media |
| --- | --- | --- | --- | --- | --- |
| B0 | 0,000 | 0,000 | 0,000 | 0,000 | ND |
| F0 | 0,000 | 0,000 | 0,557 | 0,459 | 0,331 |
| F1 | 107,417 | 111,417 | 0,708 | 0,563 | 0,319 |
| F2 | 37,667 | 41,667 | 0,741 | 0,632 | 0,371 |
| F3 | 37,833 | 41,833 | 0,759 | 0,615 | 0,317 |

<p align="center">Figura 6 - Distribuição dos tokens totais por braço</p>

![Distribuição dos tokens totais por braço](figures/G06_tokens_boxplot.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

A Figura 6 sobrepõe aos boxplots cada tentativa; os losangos são do piloto e os círculos das réplicas R1–R2. A Figura 7 mostra a média por caso, para separar a variação entre casos da variação entre braços.

<p align="center">Figura 7 - Tokens totais médios por caso e braço</p>

![Tokens totais médios por caso e braço](figures/G07_tokens_por_caso.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

### 8.2 Por família (sensibilidade)

| strategy | family | n | S | taxa_S | T_media | ND_truncamento | ND_nao_suportado | E_tokens_por_sucesso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | TRIM | 9 | 3 | 0,333 | 303,111 | 0 | 1 | 909,333 |
| F1 | MIDRANGE | 9 | 7 | 0,778 | 250,556 | 0 | 0 | 322,143 |
| F1 | DESC | 9 | 2 | 0,222 | 247,000 | 0 | 0 | 1111,500 |
| F0 | SECOND | 9 | 1 | 0,111 | 139,111 | 0 | 3 | 1252,000 |
| F0 | MIDRANGE | 9 | 3 | 0,333 | 141,444 | 0 | 0 | 424,333 |
| F2 | DESC | 9 | 1 | 0,111 | 194,111 | 0 | 0 | 1747,000 |
| F3 | TRIM | 9 | 2 | 0,222 | 211,889 | 0 | 1 | 953,500 |
| F1 | SECOND | 9 | 3 | 0,333 | 240,444 | 0 | 2 | 721,333 |
| F0 | DESC | 9 | 6 | 0,667 | 130,222 | 0 | 0 | 195,333 |
| F3 | MIDRANGE | 9 | 7 | 0,778 | 189,222 | 0 | 0 | 243,286 |
| F0 | TRIM | 9 | 3 | 0,333 | 153,333 | 0 | 0 | 460,000 |
| F3 | DESC | 9 | 1 | 0,111 | 188,667 | 0 | 0 | 1698,000 |
| F2 | MIDRANGE | 9 | 7 | 0,778 | 187,556 | 0 | 0 | 241,143 |
| F2 | TRIM | 9 | 2 | 0,222 | 210,556 | 0 | 0 | 947,500 |
| F3 | SECOND | 9 | 2 | 0,222 | 197,000 | 0 | 2 | 886,500 |
| F2 | SECOND | 9 | 1 | 0,111 | 189,333 | 0 | 2 | 1704,000 |

<p align="center">Figura 8 - Sucessos por caso e estratégia em três sementes</p>

![Sucessos por caso e estratégia em três sementes](figures/G11_heatmap_caso_estrategia.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

A Figura 8 mostra, para cada caso e estratégia, quantas das 3 sementes terminaram em sucesso funcional.

### 8.3 Variância (lei da variância total, ddof = 0)

| strategy | metrica | var_total | var_dentro_caso | var_entre_casos | soma | identidade_ok |
| --- | --- | --- | --- | --- | --- | --- |
| F0 | T | 104,638 | 28,185 | 76,453 | 104,638 | sim |
| F0 | S | 0,231 | 0,093 | 0,138 | 0,231 | sim |
| F1 | T | 948,867 | 163,759 | 785,108 | 948,867 | sim |
| F1 | S | 0,243 | 0,111 | 0,132 | 0,243 | sim |
| F2 | T | 530,904 | 322,056 | 208,849 | 530,904 | sim |
| F2 | S | 0,212 | 0,074 | 0,138 | 0,212 | sim |
| F3 | T | 622,046 | 385,889 | 236,157 | 622,046 | sim |
| F3 | S | 0,222 | 0,074 | 0,148 | 0,222 | sim |

Com ddof = 0 e R = 3 sementes, a variância dentro do caso fica subestimada por um fator de cerca de (R − 1)/R; a identidade total = dentro + entre só vale nessa convenção. É descritiva e não é usada para decidir nada.

### 8.4 Contrastes pareados (unidade = caso, J = 12)

| contraste | metrica | J_efetivo | delta | ic95_inf | ic95_sup | casos_pos | casos_neg | casos_zero | p_inversao_sinais | p_holm_5_contrastes | nota |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1-F0 | S | 12 | 0,0556 | -0,2222 | 0,3333 | 4 | 3 | 5 | 0,8594 | 1,0000 |  |
| F1-F0 | S_strict | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F0 | T | 12 | 119,2500 | 108,3333 | 132,3611 | 12 | 0 | 0 | 0,0005 | 0,0024 |  |
| F1-F0 | T_in | 12 | 111,4167 | 102,4146 | 122,0875 | 12 | 0 | 0 | 0,0005 | ND | T_in determinado pelo desenho: diferença aritmética, sem inferência |
| F1-F0 | T_out | 12 | 7,8333 | 4,0278 | 11,7778 | 11 | 0 | 1 | 0,0010 | ND |  |
| F1-F0 | gen_seconds | 12 | 0,1503 | 0,0646 | 0,2428 | 11 | 1 | 0 | 0,0029 | ND |  |
| F1-F0 | truncated | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F0 | public_frac | 8 | 0,0469 | 0,0000 | 0,1406 | 1 | 0 | 7 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F0 | hidden_frac | 8 | 0,0521 | 0,0000 | 0,1562 | 1 | 0 | 7 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F0 | reg_public_any | 8 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 8 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F0 | reg_conf_any | 8 | -0,0625 | -0,1875 | 0,0000 | 0 | 1 | 7 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F2-F0 | S | 12 | -0,0556 | -0,3333 | 0,2222 | 3 | 4 | 5 | 0,8594 | 1,0000 |  |
| F2-F0 | S_strict | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F2-F0 | T | 12 | 54,3611 | 46,7493 | 62,5563 | 12 | 0 | 0 | 0,0005 | 0,0024 |  |
| F2-F0 | T_in | 12 | 41,6667 | 38,0000 | 45,7500 | 12 | 0 | 0 | 0,0005 | ND | T_in determinado pelo desenho: diferença aritmética, sem inferência |
| F2-F0 | T_out | 12 | 12,6944 | 6,4993 | 19,4458 | 11 | 0 | 1 | 0,0010 | ND |  |
| F2-F0 | gen_seconds | 12 | 0,1839 | 0,0554 | 0,3301 | 9 | 3 | 0 | 0,0146 | ND |  |
| F2-F0 | truncated | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F2-F0 | public_frac | 8 | 0,0469 | -0,0625 | 0,1719 | 2 | 1 | 5 | 0,7500 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F2-F0 | hidden_frac | 8 | 0,0521 | -0,0417 | 0,1771 | 2 | 1 | 5 | 0,7500 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F2-F0 | reg_public_any | 8 | 0,0000 | -0,3750 | 0,3750 | 1 | 1 | 6 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F2-F0 | reg_conf_any | 8 | -0,0625 | -0,4375 | 0,3125 | 1 | 2 | 5 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F0 | S | 12 | -0,0278 | -0,3056 | 0,2778 | 3 | 4 | 5 | 1,0000 | 1,0000 |  |
| F3-F0 | S_strict | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F0 | T | 12 | 55,6667 | 48,0264 | 63,5576 | 12 | 0 | 0 | 0,0005 | 0,0024 |  |
| F3-F0 | T_in | 12 | 41,8333 | 38,6667 | 45,9167 | 12 | 0 | 0 | 0,0005 | ND | T_in determinado pelo desenho: diferença aritmética, sem inferência |
| F3-F0 | T_out | 12 | 13,8333 | 6,9715 | 21,0562 | 11 | 0 | 1 | 0,0010 | ND |  |
| F3-F0 | gen_seconds | 12 | 0,2016 | 0,0641 | 0,3588 | 10 | 2 | 0 | 0,0210 | ND |  |
| F3-F0 | truncated | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F0 | public_frac | 7 | 0,0536 | 0,0000 | 0,1607 | 1 | 0 | 6 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F0 | hidden_frac | 7 | 0,0595 | 0,0000 | 0,1786 | 1 | 0 | 6 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F0 | reg_public_any | 7 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 7 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F0 | reg_conf_any | 7 | -0,0714 | -0,2143 | 0,0000 | 0 | 1 | 6 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F2 | S | 12 | 0,0278 | 0,0000 | 0,0833 | 1 | 0 | 11 | 1,0000 | 1,0000 | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F2 | S_strict | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F2 | T | 12 | 1,3056 | -2,0278 | 5,1389 | 8 | 4 | 0 | 0,5962 | 0,5962 |  |
| F3-F2 | T_in | 12 | 0,1667 | -0,9167 | 1,0833 | 8 | 3 | 1 | 0,8730 | ND | T_in determinado pelo desenho: diferença aritmética, sem inferência |
| F3-F2 | T_out | 12 | 1,1389 | -1,5278 | 4,6944 | 4 | 3 | 5 | 0,7031 | ND |  |
| F3-F2 | gen_seconds | 12 | 0,0176 | -0,0333 | 0,0802 | 6 | 6 | 0 | 0,6460 | ND |  |
| F3-F2 | truncated | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F2 | public_frac | 9 | -0,0139 | -0,0417 | 0,0000 | 0 | 1 | 8 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F2 | hidden_frac | 9 | -0,0185 | -0,0556 | 0,0000 | 0 | 1 | 8 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F2 | reg_public_any | 9 | 0,0556 | 0,0000 | 0,1667 | 1 | 0 | 8 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F3-F2 | reg_conf_any | 9 | 0,0556 | 0,0000 | 0,1667 | 1 | 0 | 8 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F3 | S | 12 | 0,0833 | 0,0000 | 0,1667 | 3 | 0 | 9 | 0,2500 | 1,0000 | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F3 | S_strict | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F3 | T | 12 | 63,5833 | 52,7458 | 74,7236 | 12 | 0 | 0 | 0,0005 | 0,0024 |  |
| F1-F3 | T_in | 12 | 69,5833 | 62,2500 | 78,3354 | 12 | 0 | 0 | 0,0005 | ND | T_in determinado pelo desenho: diferença aritmética, sem inferência |
| F1-F3 | T_out | 12 | -6,0000 | -12,0021 | -1,2493 | 1 | 5 | 6 | 0,0625 | ND |  |
| F1-F3 | gen_seconds | 12 | -0,0513 | -0,2160 | 0,1307 | 4 | 8 | 0 | 0,6162 | ND |  |
| F1-F3 | truncated | 12 | 0,0000 | 0,0000 | 0,0000 | 0 | 0 | 12 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F3 | public_frac | 9 | 0,0694 | 0,0000 | 0,1806 | 2 | 0 | 7 | 0,5000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F3 | hidden_frac | 9 | 0,0556 | 0,0000 | 0,1667 | 1 | 0 | 8 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F3 | reg_public_any | 9 | -0,1111 | -0,2778 | 0,0000 | 0 | 2 | 7 | 0,5000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |
| F1-F3 | reg_conf_any | 9 | -0,0556 | -0,1667 | 0,0000 | 0 | 1 | 8 | 1,0000 | ND | IC degenerado (≤ 3 casos não nulos): ler só contagens e p exato |

Leitura da tabela: (i) a diferença de **T_in** é determinada pelo desenho (o prompt com diagnóstico é maior); o p mínimo possível (1/2^11) nas linhas de T_in e de T reflete essa aritmética e não é evidência empírica. A informação empírica sobre custo está em **T_out** e na latência. (ii) Onde a nota diz "IC degenerado", há no máximo 3 casos com diferença não nula; o limite 0 do intervalo é fronteira do bootstrap, não evidência. (iii) As métricas de testes aprovados e de regressão usam só as tentativas determinadas (ou com estrutura válida), uma seleção pós-tratamento que difere entre braços; o J efetivo de cada linha diz quantos casos entram.

IC95 % bootstrap percentílico com 2000 reamostragens de casos (semente 20261220, o mesmo índice para todos os contrastes com J = 12), descritivo e condicionado aos 12 casos intencionais. O p exato vem da inversão de sinais das diferenças por caso (2^J arranjos). O ajuste de Holm é feito sobre os 5 contrastes planejados em S e em T; nas demais métricas, o p não é ajustado e é só exploratório. Em total são 55 intervalos (5 contrastes × 11 métricas), e não se seleciona resultado positivo.

<p align="center">Figura 9 - Contrastes pareados de sucesso e de tokens com intervalo de 95 %</p>

![Contrastes pareados de sucesso e de tokens com intervalo de 95 %](figures/G08_contrastes.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

Na Figura 9, cada ponto é a diferença média por caso entre dois braços, e a barra é o IC95 % bootstrap; a linha tracejada marca a ausência de diferença. O painel da esquerda está em pontos percentuais de S, e o da direita em tokens totais.

Contra o baseline sem retentativa (B0):

| contraste | metrica | delta | J | nota |
| --- | --- | --- | --- | --- |
| F0-B0 | S | 0,361 | 12 | B0: 0 token adicional e 0 correção por construção; Δ = valor do braço |
| F0-B0 | T | 141,028 | 12 | B0: 0 token adicional e 0 correção por construção; Δ = valor do braço |
| F1-B0 | S | 0,417 | 12 | B0: 0 token adicional e 0 correção por construção; Δ = valor do braço |
| F1-B0 | T | 260,278 | 12 | B0: 0 token adicional e 0 correção por construção; Δ = valor do braço |
| F2-B0 | S | 0,306 | 12 | B0: 0 token adicional e 0 correção por construção; Δ = valor do braço |
| F2-B0 | T | 195,389 | 12 | B0: 0 token adicional e 0 correção por construção; Δ = valor do braço |
| F3-B0 | S | 0,333 | 12 | B0: 0 token adicional e 0 correção por construção; Δ = valor do braço |
| F3-B0 | T | 196,694 | 12 | B0: 0 token adicional e 0 correção por construção; Δ = valor do braço |

Esse contraste é **trivial**: os 12 casos foram construídos para falhar, então B0 tem S = 0 por definição, e qualquer retentativa o supera em S. Ele só informa o custo incremental de uma tentativa. A utilidade do diagnóstico se lê na comparação entre F0 e F1–F3.

Sensibilidade por família (média dos 3 casos da família e média sem a família):

| contraste | metrica | familia | delta_familia | min_caso | max_caso | n_casos | delta_sem_familia | n_casos_sem |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1-F0 | S | TRIM | 0,000 | -0,333 | 0,333 | 3 | 0,074 | 9 |
| F1-F0 | S | SECOND | 0,222 | 0,000 | 0,667 | 3 | -0,000 | 9 |
| F1-F0 | S | DESC | -0,444 | -1,000 | 0,000 | 3 | 0,222 | 9 |
| F1-F0 | S | MIDRANGE | 0,444 | 0,000 | 1,000 | 3 | -0,074 | 9 |
| F1-F0 | T | TRIM | 149,778 | 118,000 | 171,000 | 3 | 109,074 | 9 |
| F1-F0 | T | SECOND | 101,333 | 96,000 | 106,000 | 3 | 125,222 | 9 |
| F1-F0 | T | DESC | 116,778 | 109,333 | 125,667 | 3 | 120,074 | 9 |
| F1-F0 | T | MIDRANGE | 109,111 | 100,000 | 120,667 | 3 | 122,630 | 9 |
| F2-F0 | S | TRIM | -0,111 | -0,333 | 0,000 | 3 | -0,037 | 9 |
| F2-F0 | S | SECOND | 0,000 | -0,333 | 0,333 | 3 | -0,074 | 9 |
| F2-F0 | S | DESC | -0,556 | -1,000 | 0,000 | 3 | 0,111 | 9 |
| F2-F0 | S | MIDRANGE | 0,444 | 0,000 | 1,000 | 3 | -0,222 | 9 |
| F2-F0 | T | TRIM | 57,222 | 39,000 | 66,667 | 3 | 53,407 | 9 |
| F2-F0 | T | SECOND | 50,222 | 39,333 | 71,000 | 3 | 55,741 | 9 |
| F2-F0 | T | DESC | 63,889 | 52,333 | 84,000 | 3 | 51,185 | 9 |
| F2-F0 | T | MIDRANGE | 46,111 | 38,000 | 55,667 | 3 | 57,111 | 9 |
| F3-F0 | S | TRIM | -0,111 | -0,333 | 0,000 | 3 | 0,000 | 9 |
| F3-F0 | S | SECOND | 0,111 | -0,333 | 0,667 | 3 | -0,074 | 9 |
| F3-F0 | S | DESC | -0,556 | -1,000 | 0,000 | 3 | 0,148 | 9 |
| F3-F0 | S | MIDRANGE | 0,444 | 0,000 | 1,000 | 3 | -0,185 | 9 |
| F3-F0 | T | TRIM | 58,556 | 40,000 | 68,333 | 3 | 54,704 | 9 |
| F3-F0 | T | SECOND | 57,889 | 38,000 | 76,667 | 3 | 54,926 | 9 |
| F3-F0 | T | DESC | 58,444 | 43,667 | 79,333 | 3 | 54,741 | 9 |
| F3-F0 | T | MIDRANGE | 47,778 | 40,000 | 56,667 | 3 | 58,296 | 9 |
| F3-F2 | S | TRIM | 0,000 | 0,000 | 0,000 | 3 | 0,037 | 9 |
| F3-F2 | S | SECOND | 0,111 | 0,000 | 0,333 | 3 | 0,000 | 9 |
| F3-F2 | S | DESC | 0,000 | 0,000 | 0,000 | 3 | 0,037 | 9 |
| F3-F2 | S | MIDRANGE | 0,000 | 0,000 | 0,000 | 3 | 0,037 | 9 |
| F3-F2 | T | TRIM | 1,333 | 1,000 | 1,667 | 3 | 1,296 | 9 |
| F3-F2 | T | SECOND | 7,667 | -1,333 | 18,667 | 3 | -0,815 | 9 |
| F3-F2 | T | DESC | -5,444 | -8,667 | -3,000 | 3 | 3,556 | 9 |
| F3-F2 | T | MIDRANGE | 1,667 | 1,000 | 2,000 | 3 | 1,185 | 9 |
| F1-F3 | S | TRIM | 0,111 | 0,000 | 0,333 | 3 | 0,074 | 9 |
| F1-F3 | S | SECOND | 0,111 | 0,000 | 0,333 | 3 | 0,074 | 9 |
| F1-F3 | S | DESC | 0,111 | 0,000 | 0,333 | 3 | 0,074 | 9 |
| F1-F3 | S | MIDRANGE | 0,000 | 0,000 | 0,000 | 3 | 0,111 | 9 |
| F1-F3 | T | TRIM | 91,222 | 78,000 | 103,667 | 3 | 54,370 | 9 |
| F1-F3 | T | SECOND | 43,444 | 25,333 | 58,000 | 3 | 70,296 | 9 |
| F1-F3 | T | DESC | 58,333 | 46,333 | 65,667 | 3 | 65,333 | 9 |
| F1-F3 | T | MIDRANGE | 61,333 | 60,000 | 64,000 | 3 | 64,333 | 9 |

### 8.5 Regressão

| strategy | reg_pub_qualquer | reg_pub_denominador | reg_pub_taxa_agregada | reg_pub_pior_caso | reg_oc_qualquer | reg_oc_denominador | reg_oc_contagem | reg_oc_base | reg_oc_taxa_agregada | reg_oc_pior_caso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F0 | 1 | 20 | 0,040 | 0,472 | 3 | 20 | 3,000 | 43,000 | 0,070 | 0,528 |
| F1 | 2 | 21 | 0,067 | 0,472 | 3 | 21 | 3,000 | 39,000 | 0,077 | 0,500 |
| F2 | 4 | 18 | 0,154 | 0,611 | 4 | 18 | 4,000 | 34,000 | 0,118 | 0,611 |
| F3 | 4 | 19 | 0,148 | 0,583 | 4 | 19 | 4,000 | 34,000 | 0,118 | 0,583 |

B0 fica fora desta tabela: a regressão é "não aplicável por construção" (é o próprio código inicial). O denominador de R_any são as tentativas determinadas; o de R_rate agregado é Σ b_i delas. Uma tentativa não determinada (truncada, inválida ou não suportada) tem regressão ND e sai do denominador. Isso é uma seleção pós-tratamento: os braços diferem em quem entra (de 18 a 21 de 36), e as saídas inválidas, que perdem todos os testes, ficam de fora. Por isso há também o **pior caso** (`*_pior_caso`), em que toda tentativa não determinada conta como regressão, sobre as 36 tentativas.

<p align="center">Figura 10 - Proporção de tentativas com regressão por braço</p>

![Proporção de tentativas com regressão por braço](figures/G09_regressoes.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

A Figura 10 mostra, por braço, a proporção de tentativas determinadas em que pelo menos um teste aprovado pelo código inicial passou a falhar, separando os testes públicos dos ocultos; os rótulos dão o numerador e o denominador.

### 8.6 Pareto empírico e sensibilidade a ND

| strategy | T_media | taxa_S | reg_oc_taxa_agregada | reg_pub_taxa_agregada | falha | V_dentro_caso_T | nao_dominado | nota |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | 0,000 | 0,000 | 0,000 | 0,000 | 1,000 | ND | ND | referência: fora da dominância |
| F0 | 141,028 | 0,361 | 0,070 | 0,040 | 0,639 | 28,185 | sim | dominância sobre médias, sem incerteza |
| F1 | 260,278 | 0,417 | 0,077 | 0,067 | 0,583 | 163,759 | sim | dominância sobre médias, sem incerteza |
| F2 | 195,389 | 0,306 | 0,118 | 0,154 | 0,694 | 322,056 | não | dominância sobre médias, sem incerteza |
| F3 | 196,694 | 0,333 | 0,118 | 0,148 | 0,667 | 385,889 | não | dominância sobre médias, sem incerteza |

<p align="center">Figura 11 - Pareto empírico entre tokens e falha</p>

![Pareto empírico entre tokens e falha](figures/G10_pareto.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

Na Figura 11, cada braço é um ponto (tokens médios por tentativa × proporção sem sucesso); o contorno preto e o asterisco marcam os pontos não dominados nessas duas dimensões. B0 (quadrado) é só referência, fora da comparação de dominância. A dominância é calculada sobre médias, sem incerteza, e as diferenças de S entre F0–F3 estão dentro do ruído (§8.4); a marcação não ordena as estratégias. A variância dos tokens dentro do caso e a taxa de regressão estão na tabela como dimensões adicionais. Não se declara ótimo global.

| strategy | taxa_S | taxa_S_determinados | taxa_S_limite_superior | determinados |
| --- | --- | --- | --- | --- |
| B0 | 0,000 | 0,000 | 0,000 | 36 |
| F0 | 0,361 | 0,650 | 0,444 | 20 |
| F1 | 0,417 | 0,714 | 0,500 | 21 |
| F2 | 0,306 | 0,611 | 0,361 | 18 |
| F3 | 0,333 | 0,632 | 0,417 | 19 |

### 8.7 Piloto × campanha (descritivo)

| bloco | strategy | n | S | taxa_S | T_media | ND_truncamento | ND_nao_suportado |
| --- | --- | --- | --- | --- | --- | --- | --- |
| piloto R0 | F1 | 12 | 7 | 0,583 | 254,500 | 0 | 2 |
| piloto R0 | F0 | 12 | 6 | 0,500 | 141,000 | 0 | 1 |
| piloto R0 | F2 | 12 | 5 | 0,417 | 194,417 | 0 | 1 |
| piloto R0 | F3 | 12 | 6 | 0,500 | 192,500 | 0 | 2 |
| campanha R1–R2 | F0 | 24 | 7 | 0,292 | 141,042 | 0 | 2 |
| campanha R1–R2 | F3 | 24 | 6 | 0,250 | 198,792 | 0 | 1 |
| campanha R1–R2 | F2 | 24 | 6 | 0,250 | 195,875 | 0 | 1 |
| campanha R1–R2 | F1 | 24 | 8 | 0,333 | 263,167 | 0 | 1 |

<p align="center">Figura 12 - Piloto (R0): sucesso e tokens por estratégia</p>

![Piloto (R0): sucesso e tokens por estratégia](figures/G00_piloto.png)

Fonte: elaboração própria a partir dos registros brutos do Passo 02-C local (Qwen2.5-Coder-1.5B-Instruct, perfil CUDA FP16).

A Figura 12 resume só o piloto (12 tentativas por braço). O piloto integra a campanha porque o protocolo não mudou depois dele; essa comparação é descritiva e não testa nada.

### 8.8 Análise post hoc exploratória (D60): falha de formato × falha de conteúdo

**Decidida depois de ver os resultados** (`02C-posthoc-1.0.0`), não pré-registrada e **fora de S**. A regra congelada só retira cerca integral e nunca remove explicação, por isso respostas com prosa e um bloco de código caem em `invalida_sintaxe`. Aqui, só nessas respostas, extrai-se o conteúdo quando há **exatamente um** bloco cercado e ele é avaliado pelo mesmo interpretador AST. A análise mostra quanto da falha é de formato, e não de conteúdo; não é regra de avaliação, e nenhum sucesso é redefinido.

| strategy | n | S | invalida_sintaxe | S_ph (exploratório) | recuperáveis (exploratório) | taxa_S | taxa S_ph (exploratório) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F0 | 36 | 13 | 13 | 15 | 2 | 0,361 | 0,417 |
| F1 | 36 | 15 | 12 | 27 | 12 | 0,417 | 0,750 |
| F2 | 36 | 11 | 16 | 25 | 14 | 0,306 | 0,694 |
| F3 | 36 | 12 | 14 | 25 | 13 | 0,333 | 0,694 |

| strategy | tipo | outcome_post_hoc | n |
| --- | --- | --- | --- |
| F0 | cerca integral (já normalizada; conteúdo inválido) | não aplicável | 10 |
| F0 | prosa + 1 bloco cercado | ND_nao_suportado | 1 |
| F0 | prosa + 1 bloco cercado | sucesso | 2 |
| F1 | prosa + 1 bloco cercado | sucesso | 12 |
| F2 | prosa + 1 bloco cercado | ND_nao_suportado | 1 |
| F2 | prosa + 1 bloco cercado | falha_testes | 1 |
| F2 | prosa + 1 bloco cercado | sucesso | 14 |
| F3 | prosa + 1 bloco cercado | ND_nao_suportado | 1 |
| F3 | prosa + 1 bloco cercado | sucesso | 13 |

Diferenças pareadas em S_ph, só com contagens por caso (sem IC nem p, porque a regra foi escolhida depois de ver os dados):

| contraste | J_efetivo | delta | casos_pos | casos_neg | casos_zero |
| --- | --- | --- | --- | --- | --- |
| F1-F0 | 12 | 0,3333 | 7 | 0 | 5 |
| F2-F0 | 12 | 0,2778 | 5 | 0 | 7 |
| F3-F0 | 12 | 0,2778 | 5 | 0 | 7 |
| F3-F2 | 12 | 0,0000 | 0 | 0 | 12 |
| F1-F3 | 12 | 0,0556 | 2 | 0 | 10 |

### 8.9 Analisador estatístico obrigatório

| metrica | codigo_saida | veredito | teste | p | efeito | achados |
| --- | --- | --- | --- | --- | --- | --- |
| S | 0 | SEM PROBLEMAS DETECTADOS | Friedman (blocos) | 0,400 | — | INFO MULTIPLICIDADE: 4 grupos: comparações par a par exigem correção |
| T | 0 | SEM PROBLEMAS DETECTADOS | Friedman (blocos) | < 0,001 | — | INFO MULTIPLICIDADE: 4 grupos: comparações par a par exigem correção |

O veredito "sem problemas detectados" refere-se só aos pressupostos do teste de Friedman sobre as médias por caso. Ele não avalia a validade do desenho (casos intencionais; T_in determinado pelo desenho), e o p de T reflete sobretudo a aritmética do prompt.

## 9. Interpretação

**Achados (números desta campanha):**

- **F1−F0:** ΔS = +5,6 p.p. (IC95 % bootstrap [-22,2; +33,3]; casos +/−/0 = 4/3/5; p exato 0,859, Holm 1,000). ΔT = +119,2 tokens, dos quais +111,4 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = +7,8 tokens ([+4,0; +11,8]; exploratório, sem ajuste).
- **F2−F0:** ΔS = -5,6 p.p. (IC95 % bootstrap [-33,3; +22,2]; casos +/−/0 = 3/4/5; p exato 0,859, Holm 1,000). ΔT = +54,4 tokens, dos quais +41,7 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = +12,7 tokens ([+6,5; +19,4]; exploratório, sem ajuste).
- **F3−F0:** ΔS = -2,8 p.p. (IC95 % bootstrap [-30,6; +27,8]; casos +/−/0 = 3/4/5; p exato 1,000, Holm 1,000). ΔT = +55,7 tokens, dos quais +41,8 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = +13,8 tokens ([+7,0; +21,1]; exploratório, sem ajuste).
- **F3−F2:** ΔS = +2,8 p.p. (IC degenerado, 1 caso(s) não nulo(s): só contagens; casos +/−/0 = 1/0/11; p exato 1,000, Holm 1,000). ΔT = +1,3 tokens, dos quais +0,2 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = +1,1 tokens ([-1,5; +4,7]; exploratório, sem ajuste).
- **F1−F3:** ΔS = +8,3 p.p. (IC degenerado, 3 caso(s) não nulo(s): só contagens; casos +/−/0 = 3/0/9; p exato 0,250, Holm 1,000). ΔT = +63,6 tokens, dos quais +69,6 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = -6,0 tokens ([-12,0; -1,2]; exploratório, sem ajuste).

**Interpretação.** Nos 12 casos construídos, o IC95 % descritivo de ΔS exclui zero em: nenhum contraste. O resultado confirmatório sobre o sucesso é **inconclusivo, e não nulo**: os intervalos de F1/F2/F3−F0 têm amplitude de 55,6 a 58,3 p.p., e o desenho não exclui efeitos da ordem de ±30 p.p. O custo de entrada cresce por construção; na saída, o IC de ΔT_out exclui zero em: F1−F0, F2−F0, F3−F0, F1−F3 (exploratório). Com J = 12 e uma tentativa por braço, essas diferenças descrevem este conjunto de defeitos, este modelo e esta configuração, e não são estimativas de efeito populacional. F1−F3 confunde volume e conteúdo do diagnóstico; F3−F2 só compara representação porque os campos são os mesmos (teste automático).

**O que S mede.** O sucesso estrito é 0 em 144 tentativas: todo sucesso exigiu retirar a cerca Markdown. Além disso, 55 das 144 tentativas caem em `invalida_sintaxe`. S mede, portanto, conformidade de formato e correção do conteúdo **ao mesmo tempo**, e não só o reparo; isso fragiliza o construto da pergunta "o feedback melhora o reparo?" neste desenho.

**Falha de formato (leitura post hoc, D60).** A classe de falha mais frequente é `invalida_sintaxe` (F0 13/36, F1 12/36, F2 16/36, F3 14/36). Das 55 respostas dessa classe, 45 têm prosa em volta de um único bloco de código, que a regra congelada não normaliza (por desenho), e 10 são um bloco cercado integral cujo conteúdo não é uma função válida (por exemplo, só `return …`), sem recuperação possível. Extraído esse bloco, passariam nos 10 testes: F0 2, F1 12, F2 14, F3 13. Há uma diferença **descritiva** na composição das falhas: em F0, 10 das 13 falhas de sintaxe são cerca integral com conteúdo inválido, contra 0 das 42 nos braços com diagnóstico, cujas falhas são quase só prosa em volta de um bloco. Com a extração, as diferenças com F0 ficariam F1-F0: +33,3 p.p. (casos +/−/0 = 7/0/5); F2-F0: +27,8 p.p. (casos +/−/0 = 5/0/7); F3-F0: +27,8 p.p. (casos +/−/0 = 5/0/7). Os dados **não distinguem** se o diagnóstico melhora o conteúdo ou se muda só o modo de falha: não há como ver o conteúdo que F0 teria produzido nas respostas sem função. **Não é efeito estimado nem resultado principal:** a extração foi escolhida depois de ver os dados (uma única variante considerada: exatamente um bloco com rótulo `python`, `py` ou sem rótulo), não é regra congelada e, por isso, não tem IC nem p. Serve só para motivar um protocolo futuro, com formato e conteúdo como respostas separadas e pré-registradas.

**Comparação histórica.** No Colab, o 02-C não produziu tentativas (0/144, bloqueio `AssertionError` sem mensagem, com transformers 5.24.1 e Tesla T4). A campanha local tem 144/144, com transformers 4.57.1. O smoke mostra que `apply_chat_template(..., return_dict=True)` devolve um `BatchEncoding` (mapping), e o adaptador local aceita lista, mapping e tensor. Isso é compatível com a hipótese de formato de retorno do tokenizer no Colab, **mas a causa não foi confirmada**: o código e o traceback do Colab não estão disponíveis, e o transformers 5.x não foi instalado aqui. A auditoria retrospectiva reproduz exatamente os números do Colab a partir do Markdown.

**Limitações.**
- Os 12 defeitos são construídos e não representam a distribuição natural de erros; os 4 casos por família são intencionais.
- Há uma tentativa por braço, sem trajetória de agente; o custo medido é só o de reparo.
- O modelo é aberto e pequeno (1,5B), com um único perfil; nada se generaliza ao Claude Code comercial nem a outros modelos.
- Os intervalos são descritivos, com poucos clusters; os testes múltiplos têm ajuste só nas métricas primárias.
- A avaliação depende do interpretador AST restrito: o que ele não suporta fica ND (sensibilidade em §8.6).
- A revisão cega da parte 1 é de revisor único, por declaração do responsável, com circularidade parcial.
- O desfecho primário S confunde formato e conteúdo (sucesso estrito = 0; muitas respostas inválidas por prosa em volta do código).
- Não houve cálculo de poder nem de menor efeito detectável; a ausência de diferença em S não é evidência de equivalência.
- As métricas de testes aprovados e de regressão condicionam em saídas determinadas (seleção pós-tratamento); há pior caso em §8.5.
- As tabelas deste relatório técnico não seguem o estilo de três filetes; isso precisa ser adaptado se forem para manuscrito.

## 10. Decisão proposta

**PASS COM RESSALVAS** (proposta ao avaliador humano). Justificativa: o PASS é **operacional**: todos os gates (entrada 18/18, piloto, final) passaram, as 144 tentativas e a auditoria retrospectiva estão completas, e as análises pedidas foram produzidas; a execução é íntegra. Cientificamente, o resultado confirmatório sobre S é **inconclusivo** (intervalos largos, J = 12). O único sinal de diferença entre estratégias vem de uma análise post hoc (D60), que não é efeito estimado. O construto S mistura formato e conteúdo. Essas ressalvas, mais as limitações acima, condicionam qualquer uso no Passo 03. Um gate computacional completo não equivale a aprovação científica.

## 11. Recomendações condicionais para o Passo 03 (não executar sem nova decisão)

- Se o feedback for levado a RSM ou a misturas, tratar a estratégia como fator categórico (contrastes), e não como contínuo; o volume do diagnóstico só vira fator contínuo com desenho que o separe do conteúdo (núcleo fixo + orçamento explícito).
- Pré-registrar conformidade de formato e correção do conteúdo como respostas **separadas** (na leitura post hoc D60, a composição das falhas difere entre F0 e os braços com diagnóstico; os dados não distinguem melhora de conteúdo de mudança no modo de falha), mantendo a regra de normalização congelada como critério primário.
- Aumentar o número de casos e famílias com defeitos amostrados, e não só construídos, e definir a qualidade mínima antes de otimizar.
- Medir trajetórias com várias tentativas ($S_{\le r}$, $E[T_{acum}]$) só em protocolo próprio, sem supor independência entre tentativas.
- Manter os testes ocultos fisicamente separados e o avaliador por AST restrita; ampliar o subconjunto suportado só com versão nova e teste.

## 12. Registros individuais (144 tentativas)

| run_id | case | strategy | rep | seed | T_in | T_out | T | eos | outcome | public_passed | confirmation_passed | S | S_strict | reg_public_count | reg_conf_count | gen_seconds | response |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DESC_1_F0_R0 | DESC_1 | F0 | 0 | 3987172560 | 111 | 17 | 128 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,357 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F0_R1 | DESC_1 | F0 | 1 | 52209142 | 111 | 17 | 128 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,357 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F0_R2 | DESC_1 | F0 | 2 | 3144677878 | 111 | 17 | 128 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,373 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F1_R0 | DESC_1 | F1 | 0 | 3987172560 | 224 | 17 | 241 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,351 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F1_R1 | DESC_1 | F1 | 1 | 52209142 | 224 | 17 | 241 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,350 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F1_R2 | DESC_1 | F1 | 2 | 3144677878 | 224 | 24 | 248 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,540 | Here is the corrected Python function:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F2_R0 | DESC_1 | F2 | 0 | 3987172560 | 158 | 17 | 175 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,351 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F2_R1 | DESC_1 | F2 | 1 | 52209142 | 158 | 35 | 193 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,735 | Here is the Python function that sorts the input list in descending order while retaining duplicate elements:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F2_R2 | DESC_1 | F2 | 2 | 3144677878 | 158 | 24 | 182 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,492 | Here is the corrected Python function:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F3_R0 | DESC_1 | F3 | 0 | 3987172560 | 155 | 17 | 172 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,336 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F3_R1 | DESC_1 | F3 | 1 | 52209142 | 155 | 35 | 190 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,722 | Here is the Python function that sorts the input list in descending order while retaining duplicate elements:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_1_F3_R2 | DESC_1 | F3 | 2 | 3144677878 | 155 | 24 | 179 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,609 | Here is the corrected Python function:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F0_R0 | DESC_2 | F0 | 0 | 1933163864 | 112 | 17 | 129 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,356 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F0_R1 | DESC_2 | F0 | 1 | 1837077529 | 112 | 17 | 129 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,357 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F0_R2 | DESC_2 | F0 | 2 | 102552359 | 112 | 17 | 129 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,345 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F1_R0 | DESC_2 | F1 | 0 | 1933163864 | 225 | 35 | 260 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,695 | Here is the Python function that sorts the input list in descending order and retains duplicate elements:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F1_R1 | DESC_2 | F1 | 1 | 1837077529 | 225 | 27 | 252 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,545 | Here is the Python function that solves the problem:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F1_R2 | DESC_2 | F1 | 2 | 102552359 | 225 | 27 | 252 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,554 | Here is the Python function that solves the problem:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F2_R0 | DESC_2 | F2 | 0 | 1933163864 | 159 | 36 | 195 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,767 | Here is the Python function that sorts the input list xs in descending order while retaining duplicate elements:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F2_R1 | DESC_2 | F2 | 1 | 1837077529 | 159 | 62 | 221 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,185 | Here is the corrected Python function:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>```<br><br>This function uses the built-in `sorted` function to sort the list `xs` in descending order. The `reverse=True` argument specifies that the sorting should be in descending order. |
| DESC_2_F2_R2 | DESC_2 | F2 | 2 | 102552359 | 159 | 64 | 223 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,258 | Here is the corrected Python function:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>```<br><br>This function uses the built-in `sorted` function in Python, which returns a new sorted list from the elements of the iterable. The `reverse=True` argument sorts the list in descending order. |
| DESC_2_F3_R0 | DESC_2 | F3 | 0 | 1933163864 | 156 | 36 | 192 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,777 | Here is the Python function that sorts the input list xs in descending order while retaining duplicate elements:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F3_R1 | DESC_2 | F3 | 1 | 1837077529 | 156 | 27 | 183 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,613 | Here is the Python function that solves the problem:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>``` |
| DESC_2_F3_R2 | DESC_2 | F3 | 2 | 102552359 | 156 | 94 | 250 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,820 | Here is the Python function that solves the problem:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)<br>```<br><br>This function takes a list of integers `xs` as input and returns a new list of the integers sorted in descending order. The `sorted` function is used to sort the list in ascending order, and the `reverse=True` parameter is used to sort it in descending order. The sorted list is then returned as the output. |
| DESC_3_F0_R0 | DESC_3 | F0 | 0 | 887801227 | 116 | 19 | 135 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,396 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[1:]<br>``` |
| DESC_3_F0_R1 | DESC_3 | F0 | 1 | 2479445793 | 116 | 19 | 135 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,399 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[1:]<br>``` |
| DESC_3_F0_R2 | DESC_3 | F0 | 2 | 3899470593 | 116 | 15 | 131 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,333 | ```python<br>return sorted(xs, reverse=True)[:-1]<br>``` |
| DESC_3_F1_R0 | DESC_3 | F1 | 0 | 887801227 | 223 | 20 | 243 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,406 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[:-1]<br>``` |
| DESC_3_F1_R1 | DESC_3 | F1 | 1 | 2479445793 | 223 | 20 | 243 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,400 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[:-1]<br>``` |
| DESC_3_F1_R2 | DESC_3 | F1 | 2 | 3899470593 | 223 | 20 | 243 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,400 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[:-1]<br>``` |
| DESC_3_F2_R0 | DESC_3 | F2 | 0 | 887801227 | 160 | 19 | 179 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,383 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[1:]<br>``` |
| DESC_3_F2_R1 | DESC_3 | F2 | 1 | 2479445793 | 160 | 19 | 179 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,502 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[1:]<br>``` |
| DESC_3_F2_R2 | DESC_3 | F2 | 2 | 3899470593 | 160 | 40 | 200 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,798 | Here's the Python function that solves the problem with one return expression and no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[:-1]<br>``` |
| DESC_3_F3_R0 | DESC_3 | F3 | 0 | 887801227 | 158 | 19 | 177 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,389 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[1:]<br>``` |
| DESC_3_F3_R1 | DESC_3 | F3 | 1 | 2479445793 | 158 | 19 | 177 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,410 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[1:]<br>``` |
| DESC_3_F3_R2 | DESC_3 | F3 | 2 | 3899470593 | 158 | 20 | 178 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 0,000 | 0,425 | ```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[:-1]<br>``` |
| MIDRANGE_1_F0_R0 | MIDRANGE_1 | F0 | 0 | 1160521518 | 120 | 23 | 143 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,476 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_1_F0_R1 | MIDRANGE_1 | F0 | 1 | 594403204 | 120 | 19 | 139 | sim | falha_testes | 3,000 | 4,000 | 0 | 0 | 0,000 | 1,000 | 0,414 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)) / len(xs)<br>``` |
| MIDRANGE_1_F0_R2 | MIDRANGE_1 | F0 | 2 | 97822442 | 120 | 18 | 138 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,436 | ```python<br>return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_1_F1_R0 | MIDRANGE_1 | F1 | 0 | 1160521518 | 216 | 23 | 239 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,486 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_1_F1_R1 | MIDRANGE_1 | F1 | 1 | 594403204 | 216 | 30 | 246 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,589 | Here is the modified Python function:<br><br>```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_1_F1_R2 | MIDRANGE_1 | F1 | 2 | 97822442 | 216 | 39 | 255 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,861 | Here is the Python function with one return expression, no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_1_F2_R0 | MIDRANGE_1 | F2 | 0 | 1160521518 | 154 | 23 | 177 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,466 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_1_F2_R1 | MIDRANGE_1 | F2 | 1 | 594403204 | 154 | 30 | 184 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,649 | Here is the modified Python function:<br><br>```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_1_F2_R2 | MIDRANGE_1 | F2 | 2 | 97822442 | 154 | 39 | 193 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,796 | Here is the Python function with one return expression, no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_1_F3_R0 | MIDRANGE_1 | F3 | 0 | 1160521518 | 156 | 23 | 179 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,483 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_1_F3_R1 | MIDRANGE_1 | F3 | 1 | 594403204 | 156 | 30 | 186 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,608 | Here is the modified Python function:<br><br>```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_1_F3_R2 | MIDRANGE_1 | F3 | 2 | 97822442 | 156 | 39 | 195 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,776 | Here is the Python function with one return expression, no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_2_F0_R0 | MIDRANGE_2 | F0 | 0 | 2295926509 | 124 | 23 | 147 | sim | falha_testes | 2,000 | 3,000 | 0 | 0 | 0,000 | 0,000 | 0,457 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) // 2<br>``` |
| MIDRANGE_2_F0_R1 | MIDRANGE_2 | F0 | 1 | 2937170717 | 124 | 14 | 138 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,373 | ```python<br>return sum(sorted(xs)) / len(xs)<br>``` |
| MIDRANGE_2_F0_R2 | MIDRANGE_2 | F0 | 2 | 2675888977 | 124 | 20 | 144 | sim | falha_testes | 3,000 | 4,000 | 0 | 0 | 0,000 | 1,000 | 0,461 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)) / len(sorted(xs))<br>``` |
| MIDRANGE_2_F1_R0 | MIDRANGE_2 | F1 | 0 | 2295926509 | 220 | 23 | 243 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,498 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_2_F1_R1 | MIDRANGE_2 | F1 | 1 | 2937170717 | 220 | 23 | 243 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,468 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_2_F1_R2 | MIDRANGE_2 | F1 | 2 | 2675888977 | 220 | 23 | 243 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,494 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_2_F2_R0 | MIDRANGE_2 | F2 | 0 | 2295926509 | 158 | 23 | 181 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,461 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_2_F2_R1 | MIDRANGE_2 | F2 | 1 | 2937170717 | 158 | 23 | 181 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,476 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_2_F2_R2 | MIDRANGE_2 | F2 | 2 | 2675888977 | 158 | 23 | 181 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,523 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_2_F3_R0 | MIDRANGE_2 | F3 | 0 | 2295926509 | 160 | 23 | 183 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,512 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_2_F3_R1 | MIDRANGE_2 | F3 | 1 | 2937170717 | 160 | 23 | 183 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,457 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_2_F3_R2 | MIDRANGE_2 | F3 | 2 | 2675888977 | 160 | 23 | 183 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,502 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_3_F0_R0 | MIDRANGE_3 | F0 | 0 | 4151023436 | 120 | 23 | 143 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,461 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_3_F0_R1 | MIDRANGE_3 | F0 | 1 | 3416419790 | 120 | 23 | 143 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,466 | ```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_3_F0_R2 | MIDRANGE_3 | F0 | 2 | 3606584579 | 120 | 18 | 138 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,375 | ```python<br>return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_3_F1_R0 | MIDRANGE_3 | F1 | 0 | 4151023436 | 239 | 23 | 262 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,503 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_3_F1_R1 | MIDRANGE_3 | F1 | 1 | 3416419790 | 239 | 23 | 262 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,491 | ```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_3_F1_R2 | MIDRANGE_3 | F1 | 2 | 3606584579 | 239 | 23 | 262 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,533 | ```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_3_F2_R0 | MIDRANGE_3 | F2 | 0 | 4151023436 | 174 | 23 | 197 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,465 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_3_F2_R1 | MIDRANGE_3 | F2 | 1 | 3416419790 | 174 | 23 | 197 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,471 | ```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_3_F2_R2 | MIDRANGE_3 | F2 | 2 | 3606584579 | 174 | 23 | 197 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,475 | ```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_3_F3_R0 | MIDRANGE_3 | F3 | 0 | 4151023436 | 175 | 23 | 198 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,494 | ```python<br>def solve(xs):<br>    return (max(xs) + min(xs)) / 2<br>``` |
| MIDRANGE_3_F3_R1 | MIDRANGE_3 | F3 | 1 | 3416419790 | 175 | 23 | 198 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,585 | ```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| MIDRANGE_3_F3_R2 | MIDRANGE_3 | F3 | 2 | 3606584579 | 175 | 23 | 198 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,460 | ```python<br>def solve(xs):<br>    return (min(xs) + max(xs)) / 2<br>``` |
| SECOND_1_F0_R0 | SECOND_1 | F0 | 0 | 2922983235 | 108 | 23 | 131 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,473 | ```python<br>return sorted(xs)[-2] if len(set(xs)) > 1 else max(xs)<br>``` |
| SECOND_1_F0_R1 | SECOND_1 | F0 | 1 | 1662503126 | 108 | 49 | 157 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,264 | Here is the Python function that returns the second largest integer in xs, counting duplicates as separate occurrences:<br><br>```python<br>def solve(xs):<br>    return sorted(xs, reverse=True)[1] if len(xs) > 1 else None<br>``` |
| SECOND_1_F0_R2 | SECOND_1 | F0 | 2 | 2688839435 | 108 | 21 | 129 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,452 | ```python<br>return sorted(xs)[-2] if len(xs) > 1 else None<br>``` |
| SECOND_1_F1_R0 | SECOND_1 | F1 | 0 | 2922983235 | 202 | 16 | 218 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,329 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_1_F1_R1 | SECOND_1 | F1 | 1 | 1662503126 | 202 | 67 | 269 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,330 | Here is the Python function that returns the second largest integer in xs, counting duplicates as separate occurrences:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>```<br><br>This function first sorts the list xs in ascending order using the sorted function, and then returns the second last element in the sorted list using negative indexing. |
| SECOND_1_F1_R2 | SECOND_1 | F1 | 2 | 2688839435 | 202 | 16 | 218 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,360 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_1_F2_R0 | SECOND_1 | F2 | 0 | 2922983235 | 143 | 23 | 166 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,474 | Here's the corrected Python function:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_1_F2_R1 | SECOND_1 | F2 | 1 | 1662503126 | 143 | 67 | 210 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,371 | Here is the Python function that returns the second largest integer in xs, counting duplicates as separate occurrences:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>```<br><br>This function first sorts the list xs in ascending order using the sorted function, and then returns the second last element in the sorted list using negative indexing. |
| SECOND_1_F2_R2 | SECOND_1 | F2 | 2 | 2688839435 | 143 | 16 | 159 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,333 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_1_F3_R0 | SECOND_1 | F3 | 0 | 2922983235 | 144 | 16 | 160 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,332 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_1_F3_R1 | SECOND_1 | F3 | 1 | 1662503126 | 144 | 67 | 211 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,338 | Here is the Python function that returns the second largest integer in xs, counting duplicates as separate occurrences:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>```<br><br>This function first sorts the list xs in ascending order using the sorted function, and then returns the second last element in the sorted list using negative indexing. |
| SECOND_1_F3_R2 | SECOND_1 | F3 | 2 | 2688839435 | 144 | 16 | 160 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,333 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F0_R0 | SECOND_2 | F0 | 0 | 4259744392 | 110 | 16 | 126 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,328 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F0_R1 | SECOND_2 | F0 | 1 | 1029268913 | 110 | 26 | 136 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,534 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(xs) > 1 else None<br>``` |
| SECOND_2_F0_R2 | SECOND_2 | F0 | 2 | 815907138 | 110 | 32 | 142 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,755 | Here is the Python function with one return expression, no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F1_R0 | SECOND_2 | F1 | 0 | 4259744392 | 204 | 16 | 220 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,340 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F1_R1 | SECOND_2 | F1 | 1 | 1029268913 | 204 | 56 | 260 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,134 | Here is the Python function that returns the second largest integer in xs, counting duplicates as separate occurrences. It uses the built-in `sorted` function to sort the list and then returns the second element.<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F1_R2 | SECOND_2 | F1 | 2 | 815907138 | 204 | 26 | 230 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,571 | Here is the Python function that solves the problem:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F2_R0 | SECOND_2 | F2 | 0 | 4259744392 | 148 | 124 | 272 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 2,417 | Here's a Python function that returns the second largest integer in xs, counting duplicates as separate occurrences. This function uses the built-in `sorted` function to sort the list, then returns the second element of the sorted list.<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>```<br><br>This function works by first sorting the list `xs` in ascending order using the `sorted` function. The `sorted` function returns a new list that is sorted in ascending order. The `-2` index is used to access the second last element of the sorted list, which is the second largest integer. |
| SECOND_2_F2_R1 | SECOND_2 | F2 | 1 | 1029268913 | 148 | 26 | 174 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,530 | Here is the Python function that solves the problem:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F2_R2 | SECOND_2 | F2 | 2 | 815907138 | 148 | 23 | 171 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,639 | Here is the corrected Python function:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F3_R0 | SECOND_2 | F3 | 0 | 4259744392 | 148 | 111 | 259 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 2,158 | Here's the Python function that returns the second largest integer in xs, counting duplicates as separate occurrences. It uses the built-in `sorted` function to sort the list and then returns the second element of the sorted list.<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>```<br><br>This function works by first sorting the list `xs` in ascending order using the `sorted` function. The `-2` index is used to get the second last element of the sorted list, which is the second largest integer in the original list. |
| SECOND_2_F3_R1 | SECOND_2 | F3 | 1 | 1029268913 | 148 | 56 | 204 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,127 | Here is the Python function that returns the second largest integer in xs, counting duplicates as separate occurrences. It uses the built-in `sorted` function to sort the list and then returns the second element.<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_2_F3_R2 | SECOND_2 | F3 | 2 | 815907138 | 148 | 23 | 171 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,480 | Here is the corrected Python function:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_3_F0_R0 | SECOND_3 | F0 | 0 | 3246556472 | 114 | 34 | 148 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,666 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else sorted(xs)[-1] - 1<br>``` |
| SECOND_3_F0_R1 | SECOND_3 | F0 | 1 | 2741057544 | 114 | 22 | 136 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,477 | ```python<br>return sorted(xs)[-2] if len(xs) > 1 else 0<br>``` |
| SECOND_3_F0_R2 | SECOND_3 | F0 | 2 | 2797442225 | 114 | 33 | 147 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,683 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else xs[-1] - 1<br>``` |
| SECOND_3_F1_R0 | SECOND_3 | F1 | 0 | 3246556472 | 208 | 32 | 240 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,665 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else max(xs) - 1<br>``` |
| SECOND_3_F1_R1 | SECOND_3 | F1 | 1 | 2741057544 | 208 | 60 | 268 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,224 | Here is the Python function that returns the second largest integer in xs, counting duplicates as separate occurrences. The function uses the built-in sorted() function to sort the list in ascending order, then returns the second last element.<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2]<br>``` |
| SECOND_3_F1_R2 | SECOND_3 | F1 | 2 | 2797442225 | 208 | 33 | 241 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,719 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else xs[-1] - 1<br>``` |
| SECOND_3_F2_R0 | SECOND_3 | F2 | 0 | 3246556472 | 149 | 34 | 183 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,729 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else sorted(xs)[-1] - 1<br>``` |
| SECOND_3_F2_R1 | SECOND_3 | F2 | 1 | 2741057544 | 149 | 42 | 191 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,884 | Here is the Python function that solves the problem:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else max(xs) - 1<br>``` |
| SECOND_3_F2_R2 | SECOND_3 | F2 | 2 | 2797442225 | 149 | 29 | 178 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,603 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else xs[-1]<br>``` |
| SECOND_3_F3_R0 | SECOND_3 | F3 | 0 | 3246556472 | 150 | 32 | 182 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,645 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else max(xs) - 1<br>``` |
| SECOND_3_F3_R1 | SECOND_3 | F3 | 1 | 2741057544 | 150 | 97 | 247 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,853 | Here is the Python function that solves the problem:<br><br>```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else max(xs)<br>```<br><br>This function first removes duplicates from the list using the `set` function, which returns a new list with unique elements. If the length of the set is greater than 1, it returns the second last element of the sorted list. Otherwise, it returns the maximum element of the list. |
| SECOND_3_F3_R2 | SECOND_3 | F3 | 2 | 2797442225 | 150 | 29 | 179 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,625 | ```python<br>def solve(xs):<br>    return sorted(xs)[-2] if len(set(xs)) > 1 else xs[-1]<br>``` |
| TRIM_1_F0_R0 | TRIM_1 | F0 | 0 | 2967656089 | 122 | 28 | 150 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,544 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F0_R1 | TRIM_1 | F0 | 1 | 3316880893 | 122 | 28 | 150 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,609 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F0_R2 | TRIM_1 | F0 | 2 | 3573967569 | 122 | 44 | 166 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,914 | Here is the Python function with one return expression, no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F1_R0 | TRIM_1 | F1 | 0 | 2967656089 | 240 | 28 | 268 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,577 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F1_R1 | TRIM_1 | F1 | 1 | 3316880893 | 240 | 28 | 268 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,610 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F1_R2 | TRIM_1 | F1 | 2 | 3573967569 | 240 | 44 | 284 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,899 | Here is the Python function with one return expression, no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F2_R0 | TRIM_1 | F2 | 0 | 2967656089 | 161 | 28 | 189 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,551 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F2_R1 | TRIM_1 | F2 | 1 | 3316880893 | 161 | 28 | 189 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,605 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F2_R2 | TRIM_1 | F2 | 2 | 3573967569 | 161 | 44 | 205 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,869 | Here is the Python function with one return expression, no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F3_R0 | TRIM_1 | F3 | 0 | 2967656089 | 162 | 28 | 190 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,633 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F3_R1 | TRIM_1 | F3 | 1 | 3316880893 | 162 | 28 | 190 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,587 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_1_F3_R2 | TRIM_1 | F3 | 2 | 3573967569 | 162 | 44 | 206 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,939 | Here is the Python function with one return expression, no imports, no explanation:<br><br>```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_2_F0_R0 | TRIM_2 | F0 | 0 | 2992196001 | 129 | 23 | 152 | sim | falha_testes | 1,000 | 1,000 | 0 | 0 | 0,000 | 0,000 | 0,450 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(xs)<br>``` |
| TRIM_2_F0_R1 | TRIM_2 | F0 | 1 | 4287970711 | 129 | 18 | 147 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,362 | ```python<br>return sum(sorted(xs)[1:-1]) / len(xs)<br>``` |
| TRIM_2_F0_R2 | TRIM_2 | F0 | 2 | 181376120 | 129 | 17 | 146 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 0,560 | ```python<br>return sum(sorted(xs)[1:-1])/len(xs)<br>``` |
| TRIM_2_F1_R0 | TRIM_2 | F1 | 0 | 2992196001 | 276 | 38 | 314 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,790 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(xs) if len(xs) > 2 else sum(xs) / len(xs)<br>``` |
| TRIM_2_F1_R1 | TRIM_2 | F1 | 1 | 4287970711 | 276 | 32 | 308 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,649 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) - min(xs) - max(xs)) / len(xs)<br>``` |
| TRIM_2_F1_R2 | TRIM_2 | F1 | 2 | 181376120 | 276 | 28 | 304 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,605 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(sorted(xs)[1:-1])<br>``` |
| TRIM_2_F2_R0 | TRIM_2 | F2 | 0 | 2992196001 | 183 | 32 | 215 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,684 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) - min(xs) - max(xs)) / len(xs)<br>``` |
| TRIM_2_F2_R1 | TRIM_2 | F2 | 1 | 4287970711 | 183 | 32 | 215 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,624 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) - min(xs) - max(xs)) / len(xs)<br>``` |
| TRIM_2_F2_R2 | TRIM_2 | F2 | 2 | 181376120 | 183 | 32 | 215 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,809 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) - min(xs) - max(xs)) / len(xs)<br>``` |
| TRIM_2_F3_R0 | TRIM_2 | F3 | 0 | 2992196001 | 184 | 34 | 218 | sim | ND_nao_suportado | ND | ND | 0 | 0 | ND | ND | 0,734 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(xs) if len(xs) > 2 else 0<br>``` |
| TRIM_2_F3_R1 | TRIM_2 | F3 | 1 | 4287970711 | 184 | 32 | 216 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,617 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) - min(xs) - max(xs)) / len(xs)<br>``` |
| TRIM_2_F3_R2 | TRIM_2 | F3 | 2 | 181376120 | 184 | 32 | 216 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,661 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) - min(xs) - max(xs)) / len(xs)<br>``` |
| TRIM_3_F0_R0 | TRIM_3 | F0 | 0 | 4269954340 | 129 | 31 | 160 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,636 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(xs) - max(xs) - min(xs)<br>``` |
| TRIM_3_F0_R1 | TRIM_3 | F0 | 1 | 2235754487 | 129 | 28 | 157 | sim | sucesso | 4,000 | 6,000 | 1 | 0 | 0,000 | 0,000 | 0,545 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / (len(xs) - 2)<br>``` |
| TRIM_3_F0_R2 | TRIM_3 | F0 | 2 | 1039536861 | 129 | 23 | 152 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 2,626 | ```python<br>return sum(sorted(xs)[1:-1]) / (len(xs) - 2)<br>``` |
| TRIM_3_F1_R0 | TRIM_3 | F1 | 0 | 4269954340 | 275 | 31 | 306 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 2,690 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(xs) - max(xs) - min(xs)<br>``` |
| TRIM_3_F1_R1 | TRIM_3 | F1 | 1 | 2235754487 | 275 | 92 | 367 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 2,098 | Here is a Python function that solves the problem using a single return expression:<br><br>```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / (len(xs) - 2)<br>```<br><br>This function first sorts the list `xs`, then calculates the sum of the elements from the second to the second last (excluding the smallest and largest values), and finally divides by the number of elements minus two (since we removed two values). |
| TRIM_3_F1_R2 | TRIM_3 | F1 | 2 | 1039536861 | 275 | 34 | 309 | sim | falha_testes | 1,000 | 0,000 | 0 | 0 | 0,000 | 1,000 | 0,725 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) + xs[0] + xs[-1]) / 3<br>``` |
| TRIM_3_F2_R0 | TRIM_3 | F2 | 0 | 4269954340 | 168 | 36 | 204 | sim | falha_testes | 1,000 | 1,000 | 0 | 0 | 0,000 | 0,000 | 0,754 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) + abs(xs[0]) + abs(xs[-1])) / len(xs)<br>``` |
| TRIM_3_F2_R1 | TRIM_3 | F2 | 1 | 2235754487 | 168 | 92 | 260 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,885 | Here is a Python function that solves the problem using a single return expression:<br><br>```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / (len(xs) - 2)<br>```<br><br>This function first sorts the list `xs`, then calculates the sum of the elements from the second to the second last (excluding the smallest and largest values), and finally divides by the number of elements minus two (since we removed two values). |
| TRIM_3_F2_R2 | TRIM_3 | F2 | 2 | 1039536861 | 168 | 35 | 203 | sim | falha_testes | 0,000 | 1,000 | 0 | 0 | 1,000 | 1,000 | 0,680 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) + abs(xs[0] - xs[-1])) / len(xs)<br>``` |
| TRIM_3_F3_R0 | TRIM_3 | F3 | 0 | 4269954340 | 169 | 31 | 200 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,652 | ```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / len(xs) - max(xs) - min(xs)<br>``` |
| TRIM_3_F3_R1 | TRIM_3 | F3 | 1 | 2235754487 | 169 | 92 | 261 | sim | invalida_sintaxe | ND | ND | 0 | 0 | ND | ND | 1,823 | Here is a Python function that solves the problem using a single return expression:<br><br>```python<br>def solve(xs):<br>    return sum(sorted(xs)[1:-1]) / (len(xs) - 2)<br>```<br><br>This function first sorts the list `xs`, then calculates the sum of the elements from the second to the second last (excluding the smallest and largest values), and finally divides by the number of elements minus two (since we removed two values). |
| TRIM_3_F3_R2 | TRIM_3 | F3 | 2 | 1039536861 | 169 | 41 | 210 | sim | falha_testes | 0,000 | 0,000 | 0 | 0 | 1,000 | 1,000 | 0,810 | ```python<br>def solve(xs):<br>    return (sum(sorted(xs)[1:-1]) + abs(xs[0]) + abs(xs[-1])) / (len(xs) - 2)<br>``` |

## 13. Erros, ND e respostas inválidas

| run_id | case | strategy | rep | outcome | diagnostic | technical_errors | truncated | public_passed | confirmation_passed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TRIM_3_F1_R0 | TRIM_3 | F1 | 0 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| DESC_2_F1_R0 | DESC_2 | F1 | 0 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_1_F0_R0 | SECOND_1 | F0 | 0 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| TRIM_3_F3_R0 | TRIM_3 | F3 | 0 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| SECOND_3_F1_R0 | SECOND_3 | F1 | 0 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| DESC_3_F0_R0 | DESC_3 | F0 | 0 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| DESC_3_F1_R0 | DESC_3 | F1 | 0 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| TRIM_2_F0_R0 | TRIM_2 | F0 | 0 | falha_testes |  | 0 | não | 1,000 | 1,000 |
| MIDRANGE_2_F0_R0 | MIDRANGE_2 | F0 | 0 | falha_testes |  | 0 | não | 2,000 | 3,000 |
| SECOND_3_F0_R0 | SECOND_3 | F0 | 0 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| DESC_2_F2_R0 | DESC_2 | F2 | 0 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_2_F3_R0 | TRIM_2 | F3 | 0 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| TRIM_3_F0_R0 | TRIM_3 | F0 | 0 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| DESC_2_F3_R0 | DESC_2 | F3 | 0 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_3_F3_R0 | SECOND_3 | F3 | 0 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| SECOND_2_F3_R0 | SECOND_2 | F3 | 0 | invalida_sintaxe | unterminated string literal (detected at line 1) (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_3_F2_R0 | TRIM_3 | F2 | 0 | falha_testes |  | 0 | não | 1,000 | 1,000 |
| SECOND_3_F2_R0 | SECOND_3 | F2 | 0 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| SECOND_1_F2_R0 | SECOND_1 | F2 | 0 | invalida_sintaxe | unterminated string literal (detected at line 1) (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_3_F3_R0 | DESC_3 | F3 | 0 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| SECOND_2_F2_R0 | SECOND_2 | F2 | 0 | invalida_sintaxe | unterminated string literal (detected at line 1) (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_2_F2_R0 | TRIM_2 | F2 | 0 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| DESC_3_F2_R0 | DESC_3 | F2 | 0 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| TRIM_2_F1_R0 | TRIM_2 | F1 | 0 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| TRIM_3_F0_R2 | TRIM_3 | F0 | 2 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| SECOND_3_F3_R2 | SECOND_3 | F3 | 2 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| DESC_1_F2_R1 | DESC_1 | F2 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_1_F3_R1 | MIDRANGE_1 | F3 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_2_F0_R1 | SECOND_2 | F0 | 1 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| DESC_1_F3_R2 | DESC_1 | F3 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_3_F1_R1 | TRIM_3 | F1 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_2_F0_R2 | MIDRANGE_2 | F0 | 2 | falha_testes |  | 0 | não | 3,000 | 4,000 |
| TRIM_3_F2_R1 | TRIM_3 | F2 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_2_F0_R1 | MIDRANGE_2 | F0 | 1 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| TRIM_2_F2_R2 | TRIM_2 | F2 | 2 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| SECOND_2_F0_R2 | SECOND_2 | F0 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_2_F0_R2 | TRIM_2 | F0 | 2 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| DESC_2_F3_R1 | DESC_2 | F3 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_1_F0_R2 | MIDRANGE_1 | F0 | 2 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| DESC_3_F3_R2 | DESC_3 | F3 | 2 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| DESC_2_F2_R2 | DESC_2 | F2 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_2_F1_R1 | TRIM_2 | F1 | 1 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| DESC_3_F1_R1 | DESC_3 | F1 | 1 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| TRIM_1_F1_R2 | TRIM_1 | F1 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_1_F1_R1 | MIDRANGE_1 | F1 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_1_F0_R1 | MIDRANGE_1 | F0 | 1 | falha_testes |  | 0 | não | 3,000 | 4,000 |
| TRIM_1_F3_R2 | TRIM_1 | F3 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_1_F0_R2 | SECOND_1 | F0 | 2 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| DESC_3_F0_R2 | DESC_3 | F0 | 2 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| TRIM_3_F2_R2 | TRIM_3 | F2 | 2 | falha_testes |  | 0 | não | 0,000 | 1,000 |
| SECOND_2_F2_R2 | SECOND_2 | F2 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_3_F2_R1 | DESC_3 | F2 | 1 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| DESC_1_F3_R1 | DESC_1 | F3 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_2_F1_R2 | SECOND_2 | F1 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_2_F3_R1 | TRIM_2 | F3 | 1 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| DESC_3_F0_R1 | DESC_3 | F0 | 1 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| TRIM_1_F0_R2 | TRIM_1 | F0 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_3_F3_R1 | TRIM_3 | F3 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_3_F1_R2 | DESC_3 | F1 | 2 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| TRIM_2_F2_R1 | TRIM_2 | F2 | 1 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| DESC_2_F1_R2 | DESC_2 | F1 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_2_F3_R2 | DESC_2 | F3 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_3_F3_R1 | SECOND_3 | F3 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_1_F3_R2 | MIDRANGE_1 | F3 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_1_F3_R1 | SECOND_1 | F3 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_1_F2_R2 | DESC_1 | F2 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_2_F0_R1 | TRIM_2 | F0 | 1 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| SECOND_2_F2_R1 | SECOND_2 | F2 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_3_F1_R2 | SECOND_3 | F1 | 2 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| SECOND_3_F1_R1 | SECOND_3 | F1 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_1_F1_R1 | SECOND_1 | F1 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_1_F1_R2 | DESC_1 | F1 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_3_F0_R1 | SECOND_3 | F0 | 1 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| SECOND_3_F0_R2 | SECOND_3 | F0 | 2 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| TRIM_1_F2_R2 | TRIM_1 | F2 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_2_F3_R2 | SECOND_2 | F3 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_2_F1_R1 | SECOND_2 | F1 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_2_F3_R2 | TRIM_2 | F3 | 2 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| DESC_2_F1_R1 | DESC_2 | F1 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_3_F2_R2 | DESC_3 | F2 | 2 | invalida_sintaxe | unterminated string literal (detected at line 1) (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_1_F1_R2 | MIDRANGE_1 | F1 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_3_F3_R1 | DESC_3 | F3 | 1 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| SECOND_3_F2_R1 | SECOND_3 | F2 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_1_F2_R2 | MIDRANGE_1 | F2 | 2 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| MIDRANGE_1_F2_R1 | MIDRANGE_1 | F2 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_1_F2_R1 | SECOND_1 | F2 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| SECOND_1_F0_R1 | SECOND_1 | F0 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| DESC_2_F2_R1 | DESC_2 | F2 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |
| TRIM_3_F1_R2 | TRIM_3 | F1 | 2 | falha_testes |  | 0 | não | 1,000 | 0,000 |
| MIDRANGE_3_F0_R2 | MIDRANGE_3 | F0 | 2 | invalida_sintaxe | 'return' outside function (<candidate>, line 1) | 0 | não | ND | ND |
| SECOND_3_F2_R2 | SECOND_3 | F2 | 2 | ND_nao_suportado | unsupported expression | 0 | não | ND | ND |
| TRIM_3_F3_R2 | TRIM_3 | F3 | 2 | falha_testes |  | 0 | não | 0,000 | 0,000 |
| SECOND_2_F3_R1 | SECOND_2 | F3 | 1 | invalida_sintaxe | invalid syntax (<unknown>, line 1) | 0 | não | ND | ND |

## 14. Inventário (SHA-256)

| arquivo | bytes | sha256 |
| --- | --- | --- |
| ADENDO_ANALISE_ESTATISTICA.md | 1230 | 039e5bc1226f89f70064cbdd635832441e50547fbeea3b399a3acab16fa0e7cf |
| analysis/analisador_estatistico.csv | 352 | a320a7c960c1f0457f043cfa556ddedf1a794da3cf83dd356d20384b68922ba9 |
| analysis/caso_braco.csv | 2436 | c2036b492d3182b9199521c44895d3786587f2e3e4e86543656286dce4c64d60 |
| analysis/contraste_baseline_B0.csv | 879 | c42c9288cceea9a498f17efa6f00dd4fa7fdbf655d0e61bae9f641af2236022f |
| analysis/contrastes_pareados.csv | 9691 | 9ed8119496c429694fe6a09d31147225cb8f75f7ea81003420bfd2b4106c8cee |
| analysis/contrastes_por_familia.csv | 3088 | 6ddefb5c088e15d9f8bb17fcf4daa57891f57d0de52ba9f83635c2ef74b73120 |
| analysis/erros.csv | 21569 | bcbb61111404901042762f988b44acc6298228d5fe0bb9ba53d25b736e86ec03 |
| analysis/eval_summary.json | 147 | f5d5a70bfdc7e5f21e8229ffd808cad1364d80fbfa631ebcaaff9f7b9c27feae |
| analysis/figure_checks.csv | 244 | 765b5eed2f7bc7d8d117ec07b936a09bbe00a613e9c366f09e1377003c400042 |
| analysis/pareto.csv | 817 | 69d1369e2c2388d3520611c9f3d7ddfa441ec586893479b0b03b35134131eb07 |
| analysis/piloto_vs_campanha.csv | 465 | fe9095196a05e9db22ea7b18fbdf6df47534437cd96fd3820d7f75f8302a5365 |
| analysis/post_hoc_D60_contrastes.csv | 250 | 49994ea6401824558a89d50fb05c096838f22fc2a69e055aee7ccdf7dadcc778 |
| analysis/post_hoc_D60_por_braco.csv | 305 | 253ab4317ef3eb862308a5a6a09cfd64d140912898d0b2d33d91bb54fc593f41 |
| analysis/post_hoc_D60_tentativas.csv | 4172 | 763090ad532162d1c4fb48e5e916abde2f7e8f603268e2f9f9058cbc35d66b28 |
| analysis/regressao.csv | 10151 | 9734a146e57e1165292a3e63dbcfdecb3bb69aa3a7a7019ef9c16c84519cd8fa |
| analysis/stats/in_S.csv | 1051 | ab3b3dba321bb025030a27162e18651915992d50d07df0f007cf9c659255340a |
| analysis/stats/in_T.csv | 1249 | 4e687e5ba3d60438f9de0fec55566c3105ba7f8ffb0a79d1cf95241c5a3f1d69 |
| analysis/stats/passo02c_S.json | 1120 | f4a10bca1efb391561940b467a4bf28c44cf47e829a86ef053f55d4ea3ee7d86 |
| analysis/stats/passo02c_S.md | 1434 | 227cb18e3a5fb5fe145980bdce8b250a4bf00e04c48c7332b71e3bec973d8348 |
| analysis/stats/passo02c_T.json | 1123 | 1fa362cfc272fba7bdbdc62bd6137b6fad80bbb91b232d1afbcd4f92f1590e98 |
| analysis/stats/passo02c_T.md | 1456 | 6faee99e3c24b53accb9333289b0f3409771573834a81600036435817481a136 |
| analysis/sumario_braco.csv | 2520 | 4c4ceb35e5c25500085807ad25bfbddc2a6d0fbd557c2770f823b0ea9c7585a7 |
| analysis/sumario_braco_familia.csv | 6361 | 3a775c9c851f97a72988b1ff01392e21cf7e1d84af982a00cd3b22466ddbb1d7 |
| analysis/tentativas.csv | 45306 | 138be52428b2969368e4684f8b314ffa4f58aa32a6e71403ec2c00d85151d896 |
| analysis/variancia.csv | 764 | 42cb41a4716da7136821f594cb3451badef387ad1803a08dc6e662fdab3eaf39 |
| figures/G00_piloto.png | 45604 | ae19c260e47b0dd8ded0ab141d8c2dbe2568d03a507f1d4cfd94ca49f75921b1 |
| figures/G00_piloto.svg | 47356 | 00bbb70c78fa4beac098f78c330fd61fe08890e78b54b9f87763d1f1e7ca6bd1 |
| figures/G04_sucesso_publico_oculto.png | 45366 | 9a382db5e0355317ef9146aeb3e263b0a6a421e482338fa77fae87b57b0a0188 |
| figures/G04_sucesso_publico_oculto.svg | 48223 | 3dbedee039582496aa907e1a6d31060803c4e5fbdb9187e71fe583fdb86cb0a3 |
| figures/G05_tokens_decomposicao.png | 34012 | cc143f416bccbcfc876dd97cb55f3654b11f24c5cd017616b1efcdd10117ef9b |
| figures/G05_tokens_decomposicao.svg | 34010 | 68c74e6356a02c6a369380bcfc8247701d0997362e61153524f9a2bbcdd1c7fe |
| figures/G06_tokens_boxplot.png | 60348 | 38e3d27702fc1228303ba65f9d410717daee036e6eaac7c08ac2649beeff11a5 |
| figures/G06_tokens_boxplot.svg | 55924 | b352193a6bac9f87397e423075613b5fb99a8f83bfcd0d04327d2c56fc40c728 |
| figures/G07_tokens_por_caso.png | 62560 | 77f8e34005fbb0ca475d04bd92e876580f0570d551c2e6e36347d502798cc6f7 |
| figures/G07_tokens_por_caso.svg | 43843 | a60940789e963c262ad5b13efbde3d134b332242c80cf181db4f69976db73e44 |
| figures/G08_contrastes.png | 41648 | 62a2097b1408953e5728c464b23ebecafc769a5ed8f31d579e3961ff0f3fcc7b |
| figures/G08_contrastes.svg | 41146 | 2da8aa6262ebea5e8dd62e7f41395cec6b5750045b1ccf1bb246e476bbad16c0 |
| figures/G09_regressoes.png | 43588 | c0d77830ca775e8e5d2224fc67267663b8fa859c3358b5a520464abcf4ff805d |
| figures/G09_regressoes.svg | 37467 | 3c0719c3be793bbb2a9b516ee7a96b5cf6eac8cac3f9dde589f425adeb07d9bf |
| figures/G10_pareto.png | 37051 | c3057bb57dd4ebe798b868e50bcdef270741714e18b95aa81f0f58b92e4c77ad |
| figures/G10_pareto.svg | 37957 | d476a9b5efab9d9460948d048af2224ea5a4397f0169ba690658f0dadac0de48 |
| figures/G11_heatmap_caso_estrategia.png | 88059 | 5b8379decad5df3ef8dcfadef33405a8ac3ab379d6f5af3d3181d1e1f44107b4 |
| figures/G11_heatmap_caso_estrategia.svg | 55857 | 0622f5d03d59740d865a5cd8a73ed497bce94ab9dcd25ce4cfe389b464a6e635 |
| gate_final.csv | 1708 | e22d1bcc14189b2b5c4784febcc99cfd0deaae5316bf131a0cf7b6da67a135fd |
| gate_final.txt | 3803 | 5c93e1ee9f531f35d12bf41cc62a20b84f5473258c37353d3fd90b01d6e2e80b |
| gate_pilot.csv | 1629 | 7c88e87a8345c94e611aab0b7f91a8007f46606a62bbe46a5dddee0dc1216d87 |
| gate_pilot.txt | 3568 | cc36ea9185906ad253c06965cf278438b45de7a46cc6a7514b9ed4eaa930bbd7 |
| MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C.md | 2415 | 3267cbee2e456a04e364e00424b3f81aa10db1f18b839cda993b191a5da64d09 |
| plan.json | 35127 | ee2db2594bc0ec5405b599a3cc1b025d41c40fbddbdd9490fc687eb7f50c3bb1 |
| profile.json | 4759 | 99ba112cc21293058b4b31265211b7bfdf05c06aaf760fa209d96fe04b95d1ab |
| records.csv | 62612 | aa7f7863a489ae0d680be4617a8fa8d39dd46ddfd93723894d8c0ed421065e8e |
| repro/analysis_core.py | 11377 | d3976367a7243fd14fbe3b724b4641b038bbcf7445d03e7759ff769fb147b052 |
| repro/data/corpus_02C.json | 32563 | ed82acca0aa654970a3b685a516829ff2c4e2fed9312d2ec19e56ef418053a0c |
| repro/data/corpus_02C_evaluation.json | 14405 | cc6d266347659cba191b7478ec606b4d42f7957254b6dd3cca54ead48e0241d6 |
| repro/data/corpus_02C_generation.json | 10758 | 4818b64705c314ed18cfc0fd201208298c5621ae52130010f63a2f489f46f09b |
| repro/engine.py | 17324 | f183ae5d208f81f7816adc4c2b842a447af6e0ea0747881b82db0bd7ef7ca0b3 |
| repro/evaluators.py | 8591 | c406765551e0cbd1918364723bd242abd8ffc7d5a9e7074de7caf68082149052 |
| repro/protocol/FROZEN_02C.json | 2370 | 8a21345e6f2105c8dfcf6667f136b8443adcd777884fd5c6f5f4c1278062117b |
| repro/PROTOCOL_02C.md | 11851 | 46d07f4e985471b715169ff9b6d6430700b0d49953082a2c9a1ca0823c8010ed |
| repro/run.py | 27879 | 51818cd5b1d0607f97cd2e89bc0a7911842b9587bb0ef2d35dbf51e832642fce |
| repro/step02c.py | 32210 | 0aabec3d6636a29c5a72c91d082a29c2eb35080a2bcb1e7b70606d6df30f9a2c |
| REVISAO_ADVERSARIAL_02C.md | 4807 | f9d4f1f1b7f8fee277755e42be1b01ccf0068b5e1a8f6d2a4c3b19cbe3e127aa |

Os arquivos de `raw/`, `eval/` e `attempts/` (434 arquivos) estão em `MANIFEST_02C.json` com SHA-256 e bytes. Este relatório, o REPORT_FOR_REVIEW, o manifesto e o ZIP são escritos **depois** deste inventário e não constam nele.

Separação no ZIP: `geracao/` guarda o material visto pelo modelo e os registros brutos; `avaliacao/` guarda os testes ocultos, as avaliações e os bytes congelados que contêm testes ocultos (`repro/data/corpus_02C.json` e `corpus_02C_evaluation.json`). O processo de geração copiou esses bytes para `repro/` sem lê-los nem interpretá-los (`snapshot_repro`).
