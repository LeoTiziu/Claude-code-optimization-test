# MORSM-AI — Passo 01-B | Relatório científico final (execução local)

**Campanha:** `local_v1_r2` · **Perfil:** `01B_cuda` · **Estado computacional:** **COMPUTACIONAL_COMPLETO** · **Revisão científica:** PENDENTE · **Versão da análise:** `01B-analysis-1.1.0` (step01b.py SHA-256 `085c7d688a07e1ab52536692383069611b9228c4fca087140611c4b0d62ac4a1`)

> Documento para revisão científica humana, gerado deterministicamente a partir das evidências brutas, sem LLM. ND = não disponível ou indefinido (nunca zero). A **Parte A** é sintética (simulação e permutações de sequências); a **Parte B** é inferência real do Qwen. Os relatórios em `historico/` são referência descritiva e não entram em estimativas.

Autorização: `decisions/01.md` (SHA-256 `5b6751d96446d6e8e4c3dffd56902304a3209fc1c3884f3db56f1d101bfceed7`).

## 1. Objetivo, hipóteses e protocolo

- **A (sintético):** o erro dos estimadores plug-in, Miller–Madow e Dirichlet ½ de H0, Hcond e MI depende de N, K e da estrutura do processo; nenhum estimador é escolhido como universal.
- **B (real):** geração livre gulosa distingue correspondência à referência, formato e acerto semântico; ND não é erro.
- **C (real):** no fatorial 2³ idioma × estilo × representação numérica, os efeitos sobre tokens, CE e sucesso são heterogêneos entre famílias.

Todas as comparações são descritivas/exploratórias; nenhuma hipótese confirmatória foi pré-registrada.

**Unidades:** sequência sintética (Parte A); geração gulosa de um texto (Parte B); a família é a unidade de comparação; posições não são réplicas. **Plano:** 100 réplicas × 60 condições = 6000 sequências (semente por sequência `default_rng([20261216, condição, réplica])`); 1000 permutações × 48 textos originais (semente 20261216, fluxo único na ordem do corpus); 84 gerações gulosas (cap 48 tokens, EOS 151645/151643, IDs não mapeados suprimidos) e 84 pontuações de referência. **Codificação do fatorial:** EN = −1/PT = +1; concise = −1/detailed = +1; digits = −1/words = +1; efeito = 2·média(Ȳ_c·s), β = efeito/2; sucesso em diferença de proporção (×100 = p.p.).

**Rastreabilidade com o referencial matemático:**

| codigo | equacao | implementacao | teste |
| --- | --- | --- | --- |
| MAT-03.1 | plug-in; MM = H + (K_obs − 1)/(2n ln 2) por entropia; Dirichlet ½: p̃ = (n_i + a)/(n + Ka), joint em K² células, marginais do joint | analysis_core._metrics | test_estimators_formulas |
| MAT-03.2 | verdades IID, periódica, Markov 0,7 | analysis_core.synthetic, markov_truth | test_markov_truth; verificação no relatório |
| MAT-03.3 | viés, Var_pop, MSE = viés² + Var_pop, RMSE, MCSE = s/√R | analysis_core.summarise_synthetic | test_synthetic_small; identidade no relatório |
| MAT-03.4 | p = (1 + #{W_b ≤ W})/(B + 1); Bonferroni; Holm | step01b.permutations | test_permutation_p_and_holm |
| MAT-02.4 | S_seq, CE, PPL, P(ref) = 2^−S_seq, BPB | engine.Backend.probe | test_probe_alignment_ce_ppl |
| MAT-04.3 | geração gulosa: argmax mascarado; H_policy = 0 | engine.check_greedy | test_check_greedy |
| MAT-05.1 | Effect_A = 2·(1/2^k)·Σ Ȳ_c s_A,c | analysis_core.factorial | test_factorial_sign |
| MAT-06.2 | S_strict, S_norm; n = c + e + d; p_dem = c/n; [c/n, (c+d)/n]; p_cond = c/(c+e) | evaluators.evaluate; step01b.outcome_table | test_evaluator_cases; test_outcome_bounds |
| MAT-06.1/12 | T_tot = T_in + T_out (EOS incluído); N_plan = N_valid + N_failed + N_pending + N_invalid | engine.generate; step01b.ledger | test_ledger; verificação no relatório |
| Parecer 01 §3.6 | S_first, S_rest, CE_rest (ND se L = 1), H_first, p_max, M, participação da 1ª posição | step01b.first_position | test_first_position |

**Divergências registradas antes do congelamento (01B-local-1.1.0 vs histórico e vs 1.0.0):** ver `PROTOCOL_01B.md` §Divergências e `CHANGELOG.md`. Recomendações do parecer incorporadas como análise e validação; plano, corpus, sementes, cap e modelo inalterados.

## 2. Rastreabilidade, hardware e perfil efetivo

Protocolo congelado `protocol/FROZEN_01B.json` (SHA-256 `00ca0f04c41db4aa4ab71d8b6854ebecc1fda4bc727e769aa53b9613ebdc199a`), versão `01B-local-1.1.0`; pytest: código 0 — `62 passed in 2.81s`.

| campo | valor |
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
| vocab | 151936 |
| eos | [151645, 151643] |
| pad | 151643 |
| cpu_threads | 24 |
| tokenizer_class | Qwen2TokenizerFast |
| identity | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643], "tokenizer_len": 151665, "expected": {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]}, "ok": true} |
| probe_tolerances | {"logsoftmax_bits": 0.001, "causal_prob": 0.01} |
| sdpa | sdpa |
| unmapped | 271 IDs |

## 3. Planejado, concluído e falhas

| item | planejado | concluido | completed | failed | orfaos |
| --- | --- | --- | --- | --- | --- |
| gerações + pontuações | 84 | 84 | 84 | 0 | 0 |
| sequências sintéticas | 6000 | 6000 | ND | ND | ND |
| textos permutados | 48 | 48 | ND | ND | ND |

Contabilidade MAT-12 por corrida planejada (categorias mutuamente exclusivas): N_plan = 84, N_valid = 84, N_failed = 0, N_pending = 0, N_invalid = 0.

Bloqueio/traceback:

```text
Nenhum
```

## 4. Verificações de integridade

| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| 6000 sequências sintéticas | OK | 6000 |
| 54000 estimativas (3 métricas × 3 métodos) | OK | 54000 |
| Identidade MSE = viés² + Var_pop | OK | máx. desvio 3.55e-15 |
| Verdade Markov H(B\|A) = −0,7 log2 0,7 − 0,3 log2(0,3/(K−1)) | OK | {"2": 0.881291, "4": 1.35678, "8": 1.723497, "32": 2.36755} |
| Estimativas não truncadas; plug-in nunca negativo além da tolerância | OK | 0 casos; tolerância 1e-10 |
| Permutações: 48 textos × 1000 | OK | 48 |
| 84 textos tokenizados; roundtrip exato | OK | 84; 84 |
| Gerações válidas 84/84 | OK |  |
| Contabilidade: total = entrada + saída; conteúdo = saída − EOS | OK |  |
| Truncamento (sem EOS) nunca é sucesso | OK | 24 truncadas |
| F01 ambígua sem semântica atribuída; F01 e F11 fora do denominador | OK |  |
| Política gulosa: scores = logits crus nos IDs mapeados; não mapeados −∞; token = argmax | OK | máx. \|Δ\| 0 |
| 84 pontuações de referência; concatenação = tokenização conjunta | OK | 84/84 |
| Teacher forcing: log-softmax ≤ 1e−3 bits e causalidade ≤ 1e−2 | OK | 4.18e-06; 0.00351 |
| Prompt da geração = prompt da pontuação | OK |  |
| Sem intent órfão | OK |  |
| Reconciliação com o 01 local: 24 casos, mesmos tokens de prompt e alvo | OK | 24 casos; máx. \|ΔCE\| 0 |
| Auditoria do corpus: counts_48_4_32 | OK |  |
| Auditoria do corpus: factorial_families | OK |  |
| Auditoria do corpus: factorial_balanced_32_cells | OK |  |
| Auditoria do corpus: target_constant_within_family | OK |  |
| Auditoria do corpus: digits_words_equivalent_16_pairs | OK |  |
| MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid | OK | {"N_plan": 84, "N_valid": 84, "N_failed": 0, "N_pending": 0, "N_invalid": 0} |
| CE_rest = ND exatamente quando o alvo tem 1 token | OK | 24 ND |
| Decomposição S_seq = S_first + S_rest (multitoken) | OK |  |
| Sensibilidade sem F10 concise: 2 textos excluídos só na análise secundária | OK |  |
| Retomada do Passo 01: evidência preservada lida (24 probes, 48 textos) | OK | runs/local_v1/01_cuda |
| Figuras PNG+SVG com conteúdo verificado | OK | 7/7 |

## 4.1 Auditoria do corpus 01-B (parecer §3.3)

Equivalência algarismos ↔ palavras: o texto `words` com os numerais substituídos por algarismos (regra de palavra inteira; dicionário declarado em `step01b.NUM_WORDS`) deve ser idêntico ao texto `digits` da mesma família, idioma e estilo.

| family | language | style | words_id | digits_id | equal_after_numeral_substitution | same_target |
| --- | --- | --- | --- | --- | --- | --- |
| F02 | EN | concise | DOE_F02_EN_concise_words | DOE_F02_EN_concise_digits | True | True |
| F02 | EN | detailed | DOE_F02_EN_detailed_words | DOE_F02_EN_detailed_digits | True | True |
| F02 | PT | concise | DOE_F02_PT_concise_words | DOE_F02_PT_concise_digits | True | True |
| F02 | PT | detailed | DOE_F02_PT_detailed_words | DOE_F02_PT_detailed_digits | True | True |
| F03 | EN | concise | DOE_F03_EN_concise_words | DOE_F03_EN_concise_digits | True | True |
| F03 | EN | detailed | DOE_F03_EN_detailed_words | DOE_F03_EN_detailed_digits | True | True |
| F03 | PT | concise | DOE_F03_PT_concise_words | DOE_F03_PT_concise_digits | True | True |
| F03 | PT | detailed | DOE_F03_PT_detailed_words | DOE_F03_PT_detailed_digits | True | True |
| F07 | EN | concise | DOE_F07_EN_concise_words | DOE_F07_EN_concise_digits | True | True |
| F07 | EN | detailed | DOE_F07_EN_detailed_words | DOE_F07_EN_detailed_digits | True | True |
| F07 | PT | concise | DOE_F07_PT_concise_words | DOE_F07_PT_concise_digits | True | True |
| F07 | PT | detailed | DOE_F07_PT_detailed_words | DOE_F07_PT_detailed_digits | True | True |
| F08 | EN | concise | DOE_F08_EN_concise_words | DOE_F08_EN_concise_digits | True | True |
| F08 | EN | detailed | DOE_F08_EN_detailed_words | DOE_F08_EN_detailed_digits | True | True |
| F08 | PT | concise | DOE_F08_PT_concise_words | DOE_F08_PT_concise_digits | True | True |
| F08 | PT | detailed | DOE_F08_PT_detailed_words | DOE_F08_PT_detailed_digits | True | True |

Revisão de conteúdo por família (revisão do engenheiro, declarada antes da campanha; a revisão humana independente continua pendente; nenhum texto foi alterado ou excluído do plano):

| family | classificacao | nota | textos | scope |
| --- | --- | --- | --- | --- |
| F01 | ambiguous_reference | Condicional sem SKU concreto nem estado de duplicação; sem semântica atribuída; fora do denominador. | 4 | ["ambiguous_reference"] |
| F01C | explicit_instance | Instância explícita (SKU ABC existente, entrada " abc "); condição nova, não substitui F01. | 4 | ["short_answer_contract"] |
| F02 | preliminary_equivalence | Emitir CONFLITO não prova que o saldo ficou inalterado; avalia só o contrato de saída. | 12 | ["short_answer_contract"] |
| F03 | preliminary_equivalence | Revisão humana independente pendente. | 12 | ["short_answer_contract"] |
| F04 | preliminary_equivalence | Revisão humana independente pendente. | 4 | ["short_answer_contract"] |
| F05 | preliminary_equivalence | Revisão humana independente pendente. | 4 | ["short_answer_contract"] |
| F06 | preliminary_equivalence | Revisão humana independente pendente. | 4 | ["short_answer_contract"] |
| F07 | preliminary_equivalence | Revisão humana independente pendente. | 12 | ["short_answer_contract"] |
| F08 | preliminary_equivalence | Revisão humana independente pendente. | 12 | ["short_answer_contract"] |
| F09 | preliminary_equivalence | Revisão humana independente pendente. | 4 | ["short_answer_contract"] |
| F10 | mixed_premise | Concise: condicional sem premissa ("se os testes falharam"); detailed: afirma a falha. Sensibilidade sem F10 concise. | 4 | ["short_answer_contract"] |
| F11 | acknowledgment_only | Confirmação textual sem requisito anterior explícito; não mede retenção; fora do denominador. | 4 | ["acknowledgment_only"] |
| F12 | preliminary_equivalence | Revisão humana independente pendente. | 4 | ["short_answer_contract"] |

# Parte A — Resultados sintéticos (não são inferências do Qwen)

## 5. Simulação de estimadores

Melhor RMSE por cenário (**descritivo**; não é seleção de estimador universal, e depende de N, K e estrutura):

| N | K | structure | metric | method | RMSE | bias |
| --- | --- | --- | --- | --- | --- | --- |
| 30 | 2 | iid | H0 | miller_madow | 0.0423326 | -0.00490757 |
| 30 | 2 | iid | Hcond | miller_madow | 0.0539071 | -0.00895954 |
| 30 | 2 | iid | MI | miller_madow | 0.0392469 | 0.00426743 |
| 30 | 2 | markov | H0 | miller_madow | 0.0868834 | -0.0331234 |
| 30 | 2 | markov | Hcond | dirichlet_half | 0.110812 | -0.0373506 |
| 30 | 2 | markov | MI | dirichlet_half | 0.0913016 | -0.011133 |
| 30 | 2 | periodic | H0 | dirichlet_half | 0 | 0 |
| 30 | 2 | periodic | Hcond | miller_madow | 0 | 0 |
| 30 | 2 | periodic | MI | plugin | 0.000857896 | -0.000857896 |
| 30 | 4 | iid | H0 | miller_madow | 0.0624217 | -2.51666e-05 |
| 30 | 4 | iid | Hcond | miller_madow | 0.191608 | -0.112009 |
| 30 | 4 | iid | MI | dirichlet_half | 0.151601 | 0.138722 |
| 30 | 4 | markov | H0 | dirichlet_half | 0.286094 | -0.23575 |
| 30 | 4 | markov | Hcond | dirichlet_half | 0.164444 | 0.091833 |
| 30 | 4 | markov | MI | plugin | 0.219998 | 0.0204809 |
| 30 | 4 | periodic | H0 | dirichlet_half | 0.0028196 | -0.0028196 |
| 30 | 4 | periodic | Hcond | miller_madow | 0 | 0 |
| 30 | 4 | periodic | MI | plugin | 0.0025174 | -0.0025174 |
| 30 | 8 | iid | H0 | miller_madow | 0.103994 | -0.0144327 |
| 30 | 8 | iid | Hcond | dirichlet_half | 0.26576 | -0.2636 |
| 30 | 8 | iid | MI | dirichlet_half | 0.227962 | 0.224699 |
| 30 | 8 | markov | H0 | dirichlet_half | 0.622663 | -0.571749 |
| 30 | 8 | markov | Hcond | dirichlet_half | 0.700907 | 0.693478 |
| 30 | 8 | markov | MI | plugin | 0.304379 | 0.0142144 |
| 30 | 8 | periodic | H0 | dirichlet_half | 0.00781538 | -0.00781538 |
| 30 | 8 | periodic | Hcond | miller_madow | 0 | 0 |
| 30 | 8 | periodic | MI | plugin | 0.0132143 | -0.0132143 |
| 30 | 32 | iid | H0 | dirichlet_half | 0.304948 | -0.299434 |
| 30 | 32 | iid | Hcond | dirichlet_half | 0.0467089 | -0.0466879 |
| 30 | 32 | iid | MI | dirichlet_half | 0.0445523 | 0.0445314 |
| 30 | 32 | markov | H0 | dirichlet_half | 0.958572 | -0.934241 |
| 30 | 32 | markov | Hcond | miller_madow | 1.51485 | -1.49919 |
| 30 | 32 | markov | MI | miller_madow | 0.75308 | -0.641586 |
| 30 | 32 | periodic | H0 | dirichlet_half | 0.0269448 | -0.0269448 |
| 30 | 32 | periodic | Hcond | miller_madow | 0 | 0 |
| 30 | 32 | periodic | MI | plugin | 0.142019 | -0.142019 |
| 120 | 2 | iid | H0 | miller_madow | 0.00843279 | 0.00027247 |
| 120 | 2 | iid | Hcond | miller_madow | 0.0105551 | 0.00168375 |
| 120 | 2 | iid | MI | miller_madow | 0.0067288 | -0.00131526 |
| 120 | 2 | markov | H0 | miller_madow | 0.0255918 | -0.00656403 |
| 120 | 2 | markov | Hcond | dirichlet_half | 0.0565053 | -0.00989987 |
| 120 | 2 | markov | MI | dirichlet_half | 0.0497743 | -0.00233985 |
| 120 | 2 | periodic | H0 | dirichlet_half | 0 | 0 |
| 120 | 2 | periodic | Hcond | miller_madow | 0 | 0 |
| 120 | 2 | periodic | MI | plugin | 5.09396e-05 | -5.09396e-05 |
| 120 | 4 | iid | H0 | miller_madow | 0.0176012 | -0.00332736 |
| 120 | 4 | iid | Hcond | miller_madow | 0.0305347 | -0.00173741 |
| 120 | 4 | iid | MI | miller_madow | 0.0271524 | -0.00159461 |
| 120 | 4 | markov | H0 | miller_madow | 0.0670981 | -0.044239 |
| 120 | 4 | markov | Hcond | dirichlet_half | 0.0914704 | 0.0160584 |
| 120 | 4 | markov | MI | plugin | 0.101261 | 0.0124255 |
| 120 | 4 | periodic | H0 | dirichlet_half | 0 | 0 |
| 120 | 4 | periodic | Hcond | miller_madow | 0 | 0 |
| 120 | 4 | periodic | MI | plugin | 0.000153686 | -0.000153686 |
| 120 | 8 | iid | H0 | miller_madow | 0.0274048 | -0.00394431 |
| 120 | 8 | iid | Hcond | miller_madow | 0.135781 | -0.105006 |
| 120 | 8 | iid | MI | miller_madow | 0.125674 | 0.101038 |
| 120 | 8 | markov | H0 | miller_madow | 0.196238 | -0.165939 |
| 120 | 8 | markov | Hcond | miller_madow | 0.280616 | -0.199969 |
| 120 | 8 | markov | MI | miller_madow | 0.180365 | 0.0332684 |
| 120 | 8 | periodic | H0 | dirichlet_half | 0 | 0 |
| 120 | 8 | periodic | Hcond | miller_madow | 0 | 0 |
| 120 | 8 | periodic | MI | plugin | 0.000362753 | -0.000362753 |
| 120 | 32 | iid | H0 | miller_madow | 0.0587525 | -0.0222708 |
| 120 | 32 | iid | Hcond | dirichlet_half | 0.151764 | -0.151711 |
| 120 | 32 | iid | MI | dirichlet_half | 0.144975 | 0.144907 |
| 120 | 32 | markov | H0 | dirichlet_half | 0.682269 | -0.669732 |
| 120 | 32 | markov | Hcond | miller_madow | 1.22318 | -1.21301 |
| 120 | 32 | markov | MI | miller_madow | 0.444054 | 0.403296 |
| 120 | 32 | periodic | H0 | dirichlet_half | 0.00781538 | -0.00781538 |
| 120 | 32 | periodic | Hcond | miller_madow | 0 | 0 |
| 120 | 32 | periodic | MI | plugin | 0.0110141 | -0.0110141 |
| 500 | 2 | iid | H0 | miller_madow | 0.00282473 | -0.000283207 |
| 500 | 2 | iid | Hcond | miller_madow | 0.00386064 | -0.000473838 |
| 500 | 2 | iid | MI | miller_madow | 0.00288851 | 0.000200829 |
| 500 | 2 | markov | H0 | miller_madow | 0.00535652 | -0.00204118 |
| 500 | 2 | markov | Hcond | dirichlet_half | 0.0251806 | -0.00120401 |
| 500 | 2 | markov | MI | dirichlet_half | 0.0245714 | -0.00222336 |
| 500 | 2 | periodic | H0 | dirichlet_half | 0 | 0 |
| 500 | 2 | periodic | Hcond | miller_madow | 0 | 0 |
| 500 | 2 | periodic | MI | plugin | 2.89697e-06 | -2.89697e-06 |
| 500 | 4 | iid | H0 | miller_madow | 0.00307446 | 0.000732927 |
| 500 | 4 | iid | Hcond | miller_madow | 0.00734484 | -0.000402127 |
| 500 | 4 | iid | MI | miller_madow | 0.00718216 | 0.00111907 |
| 500 | 4 | markov | H0 | miller_madow | 0.0203131 | -0.0135956 |
| 500 | 4 | markov | Hcond | dirichlet_half | 0.0576814 | -0.00278614 |
| 500 | 4 | markov | MI | dirichlet_half | 0.0589255 | -0.0145914 |
| 500 | 4 | periodic | H0 | dirichlet_half | 0 | 0 |
| 500 | 4 | periodic | Hcond | miller_madow | 0 | 0 |
| 500 | 4 | periodic | MI | plugin | 8.70255e-06 | -8.70255e-06 |
| 500 | 8 | iid | H0 | miller_madow | 0.00579509 | -0.000147992 |
| 500 | 8 | iid | Hcond | miller_madow | 0.016081 | -0.00416746 |
| 500 | 8 | iid | MI | miller_madow | 0.0155333 | 0.00406529 |
| 500 | 8 | markov | H0 | miller_madow | 0.0507038 | -0.0415113 |
| 500 | 8 | markov | Hcond | miller_madow | 0.085991 | -0.0215075 |
| 500 | 8 | markov | MI | miller_madow | 0.0858459 | -0.0200696 |
| 500 | 8 | periodic | H0 | dirichlet_half | 4.54368e-05 | -4.54368e-05 |
| 500 | 8 | periodic | Hcond | miller_madow | 0 | 0 |
| 500 | 8 | periodic | MI | plugin | 4.3397e-05 | -4.3397e-05 |
| 500 | 32 | iid | H0 | miller_madow | 0.0114948 | -0.000689205 |
| 500 | 32 | iid | Hcond | dirichlet_half | 0.2989 | -0.298783 |
| 500 | 32 | iid | MI | dirichlet_half | 0.287967 | 0.287827 |
| 500 | 32 | markov | H0 | miller_madow | 0.212447 | -0.204625 |
| 500 | 32 | markov | Hcond | miller_madow | 0.650956 | -0.643024 |
| 500 | 32 | markov | MI | miller_madow | 0.449164 | 0.437951 |
| 500 | 32 | periodic | H0 | dirichlet_half | 0.0006537 | -0.0006537 |
| 500 | 32 | periodic | Hcond | miller_madow | 0 | 0 |
| 500 | 32 | periodic | MI | plugin | 0.000718556 | -0.000718556 |
| 2000 | 2 | iid | H0 | miller_madow | 0.000534544 | -4.18258e-05 |
| 2000 | 2 | iid | Hcond | miller_madow | 0.000631689 | 6.62347e-05 |
| 2000 | 2 | iid | MI | miller_madow | 0.000351248 | -0.000109475 |
| 2000 | 2 | markov | H0 | miller_madow | 0.00113872 | -0.000436371 |
| 2000 | 2 | markov | Hcond | dirichlet_half | 0.0117832 | 0.0010788 |
| 2000 | 2 | markov | MI | plugin | 0.011818 | -0.00163804 |
| 2000 | 2 | periodic | H0 | dirichlet_half | 0 | 0 |
| 2000 | 2 | periodic | Hcond | miller_madow | 0 | 0 |
| 2000 | 2 | periodic | MI | plugin | 1.80517e-07 | -1.80517e-07 |
| 2000 | 4 | iid | H0 | miller_madow | 0.000835826 | 9.38222e-05 |
| 2000 | 4 | iid | Hcond | miller_madow | 0.00174595 | 0.000235699 |
| 2000 | 4 | iid | MI | miller_madow | 0.00146894 | -0.00014264 |
| 2000 | 4 | markov | H0 | miller_madow | 0.00588162 | -0.0041607 |
| 2000 | 4 | markov | Hcond | plugin | 0.0316312 | -0.000400328 |
| 2000 | 4 | markov | MI | plugin | 0.031759 | -0.00484551 |
| 2000 | 4 | periodic | H0 | dirichlet_half | 0 | 0 |
| 2000 | 4 | periodic | Hcond | miller_madow | 0 | 0 |
| 2000 | 4 | periodic | MI | plugin | 5.41733e-07 | -5.41733e-07 |
| 2000 | 8 | iid | H0 | miller_madow | 0.00113608 | 0.000158556 |
| 2000 | 8 | iid | Hcond | miller_madow | 0.00394716 | 0.000215643 |
| 2000 | 8 | iid | MI | miller_madow | 0.00388272 | -5.78262e-05 |
| 2000 | 8 | markov | H0 | miller_madow | 0.0110347 | -0.00930315 |
| 2000 | 8 | markov | Hcond | miller_madow | 0.0408386 | -0.00126631 |
| 2000 | 8 | markov | MI | miller_madow | 0.0410608 | -0.0080495 |
| 2000 | 8 | periodic | H0 | dirichlet_half | 0 | 0 |
| 2000 | 8 | periodic | Hcond | miller_madow | 0 | 0 |
| 2000 | 8 | periodic | MI | plugin | 1.26489e-06 | -1.26489e-06 |
| 2000 | 32 | iid | H0 | miller_madow | 0.00281532 | 0.000104937 |
| 2000 | 32 | iid | Hcond | miller_madow | 0.109826 | -0.107821 |
| 2000 | 32 | iid | MI | miller_madow | 0.109868 | 0.107932 |
| 2000 | 32 | markov | H0 | miller_madow | 0.05205 | -0.0493673 |
| 2000 | 32 | markov | Hcond | miller_madow | 0.22743 | -0.21743 |
| 2000 | 32 | markov | MI | miller_madow | 0.179826 | 0.167979 |
| 2000 | 32 | periodic | H0 | dirichlet_half | 4.54368e-05 | -4.54368e-05 |
| 2000 | 32 | periodic | Hcond | miller_madow | 0 | 0 |
| 2000 | 32 | periodic | MI | plugin | 4.60171e-05 | -4.60171e-05 |
| 10000 | 2 | iid | H0 | miller_madow | 8.94298e-05 | 6.65809e-06 |
| 10000 | 2 | iid | Hcond | miller_madow | 0.000119304 | 9.34599e-06 |
| 10000 | 2 | iid | MI | miller_madow | 9.27166e-05 | -2.54774e-06 |
| 10000 | 2 | markov | H0 | miller_madow | 0.000181871 | -7.23705e-05 |
| 10000 | 2 | markov | Hcond | miller_madow | 0.00612982 | -0.000417174 |
| 10000 | 2 | markov | MI | dirichlet_half | 0.00613905 | 0.00036836 |
| 10000 | 2 | periodic | H0 | dirichlet_half | 0 | 0 |
| 10000 | 2 | periodic | Hcond | miller_madow | 0 | 0 |
| 10000 | 2 | periodic | MI | plugin | 7.21492e-09 | -7.21492e-09 |
| 10000 | 4 | iid | H0 | miller_madow | 0.000143977 | 7.61213e-06 |
| 10000 | 4 | iid | Hcond | miller_madow | 0.000359007 | -1.00948e-05 |
| 10000 | 4 | iid | MI | miller_madow | 0.00033209 | 1.78187e-05 |
| 10000 | 4 | markov | H0 | miller_madow | 0.000921553 | -0.000613231 |
| 10000 | 4 | markov | Hcond | plugin | 0.0135027 | 0.000363647 |
| 10000 | 4 | markov | MI | plugin | 0.0134662 | -0.00119368 |
| 10000 | 4 | periodic | H0 | dirichlet_half | 0 | 0 |
| 10000 | 4 | periodic | Hcond | miller_madow | 0 | 0 |
| 10000 | 4 | periodic | MI | plugin | 2.16462e-08 | -2.16462e-08 |
| 10000 | 8 | iid | H0 | miller_madow | 0.000281938 | 6.42157e-06 |
| 10000 | 8 | iid | Hcond | miller_madow | 0.000725443 | -2.17261e-05 |
| 10000 | 8 | iid | MI | miller_madow | 0.000634057 | 2.7853e-05 |
| 10000 | 8 | markov | H0 | miller_madow | 0.0021577 | -0.00181621 |
| 10000 | 8 | markov | Hcond | miller_madow | 0.020124 | 0.00184196 |
| 10000 | 8 | markov | MI | plugin | 0.0199449 | -0.000122888 |
| 10000 | 8 | periodic | H0 | dirichlet_half | 0 | 0 |
| 10000 | 8 | periodic | Hcond | miller_madow | 0 | 0 |
| 10000 | 8 | periodic | MI | plugin | 5.05145e-08 | -5.05145e-08 |
| 10000 | 32 | iid | H0 | miller_madow | 0.000645492 | -3.40956e-05 |
| 10000 | 32 | iid | Hcond | miller_madow | 0.00408973 | -0.00231934 |
| 10000 | 32 | iid | MI | miller_madow | 0.004002 | 0.00228605 |
| 10000 | 32 | markov | H0 | miller_madow | 0.0109621 | -0.0104284 |
| 10000 | 32 | markov | Hcond | miller_madow | 0.0356092 | -0.0153978 |
| 10000 | 32 | markov | MI | miller_madow | 0.0327739 | 0.00496812 |
| 10000 | 32 | periodic | H0 | dirichlet_half | 1.84076e-06 | -1.84076e-06 |
| 10000 | 32 | periodic | Hcond | miller_madow | 0 | 0 |
| 10000 | 32 | periodic | MI | plugin | 1.83968e-06 | -1.83968e-06 |

Contagem de cenários com menor RMSE por método (descritiva):

| metric | dirichlet_half | miller_madow | plugin |
| --- | --- | --- | --- |
| H0 | 25 | 35 | 0 |
| Hcond | 12 | 46 | 2 |
| MI | 10 | 23 | 27 |

Resumo completo por condição (R = 100; viés, Var_pop, MSE, RMSE, MCSE, fração fora de [0, log2 K], ocupação média de pares, contextos singleton, N/K²):

| N | K | structure | method | metric | truth | mean | bias | variance | MSE | RMSE | mcse | out_of_range | K_obs | occupied_pairs | singleton_contexts | N_per_K2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30 | 2 | iid | dirichlet_half | H0 | 1 | 0.972925 | -0.027075 | 0.00154096 | 0.00227401 | 0.0476866 | 0.00394528 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | iid | dirichlet_half | Hcond | 1 | 0.948964 | -0.0510359 | 0.00212222 | 0.00472688 | 0.0687523 | 0.00462996 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | iid | dirichlet_half | MI | 0 | 0.0252294 | 0.0252294 | 0.00112939 | 0.00176591 | 0.0420227 | 0.00337756 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | iid | miller_madow | H0 | 1 | 0.995092 | -0.00490757 | 0.00176796 | 0.00179205 | 0.0423326 | 0.0042259 | 0.6 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | iid | miller_madow | Hcond | 1 | 0.99104 | -0.00895954 | 0.0028257 | 0.00290598 | 0.0539071 | 0.00534251 | 0.55 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | iid | miller_madow | MI | 0 | 0.00426743 | 0.00426743 | 0.00152211 | 0.00154032 | 0.0392469 | 0.00392108 | 0.68 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | iid | plugin | H0 | 1 | 0.971048 | -0.0289525 | 0.00176796 | 0.00260621 | 0.0510511 | 0.0042259 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | iid | plugin | Hcond | 1 | 0.941292 | -0.0587076 | 0.0028257 | 0.00627229 | 0.0791978 | 0.00534251 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | iid | plugin | MI | 0 | 0.0291415 | 0.0291415 | 0.00152211 | 0.00237134 | 0.0486964 | 0.00392108 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | dirichlet_half | H0 | 1 | 0.946624 | -0.0533756 | 0.00558647 | 0.00843542 | 0.0918446 | 0.00751192 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | dirichlet_half | Hcond | 0.881291 | 0.84394 | -0.0373506 | 0.0108842 | 0.0122793 | 0.110812 | 0.0104853 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | dirichlet_half | MI | 0.118709 | 0.107576 | -0.011133 | 0.00821203 | 0.00833597 | 0.0913016 | 0.00910768 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | miller_madow | H0 | 1 | 0.966877 | -0.0331234 | 0.00645157 | 0.00754873 | 0.0868834 | 0.00807263 | 0.44 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | miller_madow | Hcond | 0.881291 | 0.871191 | -0.0100999 | 0.0144143 | 0.0145163 | 0.120484 | 0.0120664 | 0.09 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | miller_madow | MI | 0.118709 | 0.0979667 | -0.0207424 | 0.0111245 | 0.0115548 | 0.107493 | 0.0106004 | 0.19 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | plugin | H0 | 1 | 0.942832 | -0.0571683 | 0.00645157 | 0.00971979 | 0.098589 | 0.00807263 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | plugin | Hcond | 0.881291 | 0.821443 | -0.059848 | 0.0144143 | 0.0179961 | 0.134149 | 0.0120664 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | markov | plugin | MI | 0.118709 | 0.122841 | 0.0041317 | 0.0111245 | 0.0111416 | 0.105554 | 0.0106004 | 0 | 2 | 4 | 0 | 7.5 |
| 30 | 2 | periodic | dirichlet_half | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 7.5 |
| 30 | 2 | periodic | dirichlet_half | Hcond | 0 | 0.205567 | 0.205567 | 7.70372e-34 | 0.042258 | 0.205567 | 2.78954e-18 | 0 | 2 | 2 | 0 | 7.5 |
| 30 | 2 | periodic | dirichlet_half | MI | 1 | 0.793682 | -0.206318 | 0 | 0.0425672 | 0.206318 | 0 | 0 | 2 | 2 | 0 | 7.5 |
| 30 | 2 | periodic | miller_madow | H0 | 1 | 1.02404 | 0.0240449 | 0 | 0.000578158 | 0.0240449 | 0 | 1 | 2 | 2 | 0 | 7.5 |
| 30 | 2 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 7.5 |
| 30 | 2 | periodic | miller_madow | MI | 1 | 1.02402 | 0.0240162 | 4.93038e-32 | 0.000576776 | 0.0240162 | 2.23163e-17 | 1 | 2 | 2 | 0 | 7.5 |
| 30 | 2 | periodic | plugin | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 7.5 |
| 30 | 2 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 7.5 |
| 30 | 2 | periodic | plugin | MI | 1 | 0.999142 | -0.000857896 | 3.08149e-31 | 7.35986e-07 | 0.000857896 | 5.57908e-17 | 0 | 2 | 2 | 0 | 7.5 |
| 30 | 4 | iid | dirichlet_half | H0 | 2 | 1.93698 | -0.0630215 | 0.00290011 | 0.00687182 | 0.0828964 | 0.00541239 | 0 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | iid | dirichlet_half | Hcond | 2 | 1.81504 | -0.184957 | 0.00436799 | 0.0385771 | 0.196411 | 0.00664237 | 0 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | iid | dirichlet_half | MI | 0 | 0.138722 | 0.138722 | 0.00373903 | 0.0229828 | 0.151601 | 0.00614556 | 0 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | iid | miller_madow | H0 | 2 | 1.99997 | -2.51666e-05 | 0.00389647 | 0.00389647 | 0.0624217 | 0.00627362 | 0.61 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | iid | miller_madow | Hcond | 2 | 1.88799 | -0.112009 | 0.0241675 | 0.0367135 | 0.191608 | 0.0156242 | 0.29 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | iid | miller_madow | MI | 0 | 0.110177 | 0.110177 | 0.0195559 | 0.0316948 | 0.17803 | 0.0140547 | 0.25 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | iid | plugin | H0 | 2 | 1.92784 | -0.0721599 | 0.00389647 | 0.00910352 | 0.0954124 | 0.00627362 | 0 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | iid | plugin | Hcond | 2 | 1.64945 | -0.350551 | 0.0161946 | 0.139081 | 0.372935 | 0.0127899 | 0 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | iid | plugin | MI | 0 | 0.274097 | 0.274097 | 0.0136164 | 0.0887454 | 0.297902 | 0.0117277 | 0 | 4 | 13.59 | 0.02 | 1.875 |
| 30 | 4 | markov | dirichlet_half | H0 | 2 | 1.76425 | -0.23575 | 0.0262719 | 0.08185 | 0.286094 | 0.0162903 | 0 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | markov | dirichlet_half | Hcond | 1.35678 | 1.44861 | 0.091833 | 0.0186086 | 0.0270419 | 0.164444 | 0.01371 | 0 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | markov | dirichlet_half | MI | 0.64322 | 0.387439 | -0.255782 | 0.0140887 | 0.0795129 | 0.28198 | 0.0119294 | 0 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | markov | miller_madow | H0 | 2 | 1.79087 | -0.209134 | 0.0404322 | 0.0841693 | 0.290119 | 0.0202091 | 0.13 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | markov | miller_madow | Hcond | 1.35678 | 1.20782 | -0.148959 | 0.0648668 | 0.0870555 | 0.295052 | 0.0255973 | 0 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | markov | miller_madow | MI | 0.64322 | 0.575398 | -0.067822 | 0.0561556 | 0.0607554 | 0.246486 | 0.0238166 | 0.01 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | markov | plugin | H0 | 2 | 1.72258 | -0.277422 | 0.0381533 | 0.115116 | 0.339288 | 0.0196313 | 0 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | markov | plugin | Hcond | 1.35678 | 1.04912 | -0.307655 | 0.0483556 | 0.143007 | 0.378163 | 0.0221007 | 0 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | markov | plugin | MI | 0.64322 | 0.663701 | 0.0204809 | 0.0479795 | 0.048399 | 0.219998 | 0.0220146 | 0 | 3.84 | 10.22 | 0.16 | 1.875 |
| 30 | 4 | periodic | dirichlet_half | H0 | 2 | 1.99718 | -0.0028196 | 1.97215e-31 | 7.95015e-06 | 0.0028196 | 4.46326e-17 | 0 | 4 | 4 | 0 | 1.875 |
| 30 | 4 | periodic | dirichlet_half | Hcond | 0 | 0.896183 | 0.896183 | 1.51363e-31 | 0.803145 | 0.896183 | 3.91014e-17 | 0 | 4 | 4 | 0 | 1.875 |
| 30 | 4 | periodic | dirichlet_half | MI | 2 | 1.10226 | -0.897737 | 1.02552e-31 | 0.805932 | 0.897737 | 3.21851e-17 | 0 | 4 | 4 | 0 | 1.875 |
| 30 | 4 | periodic | miller_madow | H0 | 2 | 2.06893 | 0.0689264 | 1.97215e-31 | 0.00475085 | 0.0689264 | 4.46326e-17 | 1 | 4 | 4 | 0 | 1.875 |
| 30 | 4 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 1.875 |
| 30 | 4 | periodic | miller_madow | MI | 2 | 2.0721 | 0.0721048 | 1.97215e-31 | 0.0051991 | 0.0721048 | 4.46326e-17 | 1 | 4 | 4 | 0 | 1.875 |
| 30 | 4 | periodic | plugin | H0 | 2 | 1.99679 | -0.00320837 | 0 | 1.02936e-05 | 0.00320837 | 0 | 0 | 4 | 4 | 0 | 1.875 |
| 30 | 4 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 1.875 |
| 30 | 4 | periodic | plugin | MI | 2 | 1.99748 | -0.0025174 | 0 | 6.33729e-06 | 0.0025174 | 0 | 0 | 4 | 4 | 0 | 1.875 |
| 30 | 8 | iid | dirichlet_half | H0 | 3 | 2.86543 | -0.134572 | 0.00487061 | 0.0229803 | 0.151593 | 0.00701414 | 0 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | iid | dirichlet_half | Hcond | 3 | 2.7364 | -0.2636 | 0.00114346 | 0.0706286 | 0.26576 | 0.00339854 | 0 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | iid | dirichlet_half | MI | 0 | 0.224699 | 0.224699 | 0.00147707 | 0.0519668 | 0.227962 | 0.00386263 | 0 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | iid | miller_madow | H0 | 3 | 2.98557 | -0.0144327 | 0.0106064 | 0.0108147 | 0.103994 | 0.0103506 | 0.54 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | iid | miller_madow | Hcond | 3 | 2.03415 | -0.965854 | 0.0304782 | 0.963351 | 0.981505 | 0.017546 | 0 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | iid | miller_madow | MI | 0 | 0.949656 | 0.949656 | 0.0452441 | 0.947091 | 0.973186 | 0.0213778 | 0 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | iid | plugin | H0 | 3 | 2.82062 | -0.179381 | 0.00948236 | 0.0416598 | 0.204107 | 0.0097868 | 0 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | iid | plugin | Hcond | 3 | 1.64362 | -1.35638 | 0.0181208 | 1.85788 | 1.36304 | 0.0135292 | 0 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | iid | plugin | MI | 0 | 1.16979 | 1.16979 | 0.0339082 | 1.40232 | 1.1842 | 0.0185069 | 0 | 7.86 | 23.53 | 0.67 | 0.46875 |
| 30 | 8 | markov | dirichlet_half | H0 | 3 | 2.42825 | -0.571749 | 0.0608123 | 0.387709 | 0.622663 | 0.0247844 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | markov | dirichlet_half | Hcond | 1.7235 | 2.41698 | 0.693478 | 0.0103592 | 0.491271 | 0.700907 | 0.0102293 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | markov | dirichlet_half | MI | 1.2765 | 0.418784 | -0.857719 | 0.00364967 | 0.739331 | 0.859844 | 0.00607169 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | markov | miller_madow | H0 | 3 | 2.32033 | -0.679669 | 0.131428 | 0.593378 | 0.77031 | 0.0364357 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | markov | miller_madow | Hcond | 1.7235 | 1.05303 | -0.670471 | 0.0610715 | 0.510603 | 0.714565 | 0.0248372 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | markov | miller_madow | MI | 1.2765 | 1.24122 | -0.035285 | 0.0993607 | 0.100606 | 0.317184 | 0.0316803 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | markov | plugin | H0 | 3 | 2.20227 | -0.797729 | 0.115114 | 0.751486 | 0.866883 | 0.0340994 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | markov | plugin | Hcond | 1.7235 | 0.884132 | -0.839366 | 0.0421084 | 0.746643 | 0.864085 | 0.0206237 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | markov | plugin | MI | 1.2765 | 1.29072 | 0.0142144 | 0.0924446 | 0.0926466 | 0.304379 | 0.0305579 | 0 | 5.91 | 12.6 | 0.95 | 0.46875 |
| 30 | 8 | periodic | dirichlet_half | H0 | 3 | 2.99218 | -0.00781538 | 1.97215e-31 | 6.10802e-05 | 0.00781538 | 4.46326e-17 | 0 | 8 | 8 | 0 | 0.46875 |
| 30 | 8 | periodic | dirichlet_half | Hcond | 0 | 2.28121 | 2.28121 | 4.20068e-31 | 5.20393 | 2.28121 | 6.51392e-17 | 0 | 8 | 8 | 0 | 0.46875 |
| 30 | 8 | periodic | dirichlet_half | MI | 3 | 0.715846 | -2.28415 | 2.09541e-31 | 5.21736 | 2.28415 | 4.60063e-17 | 0 | 8 | 8 | 0 | 0.46875 |
| 30 | 8 | periodic | miller_madow | H0 | 3 | 3.15821 | 0.158213 | 7.88861e-31 | 0.0250312 | 0.158213 | 8.92653e-17 | 1 | 8 | 8 | 0 | 0.46875 |
| 30 | 8 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 0.46875 |
| 30 | 8 | periodic | miller_madow | MI | 3 | 3.1609 | 0.160904 | 8.48025e-32 | 0.0258901 | 0.160904 | 2.92676e-17 | 1 | 8 | 8 | 0 | 0.46875 |
| 30 | 8 | periodic | plugin | H0 | 3 | 2.9899 | -0.0101019 | 1.97215e-31 | 0.000102048 | 0.0101019 | 4.46326e-17 | 0 | 8 | 8 | 0 | 0.46875 |
| 30 | 8 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 0.46875 |
| 30 | 8 | periodic | plugin | MI | 3 | 2.98679 | -0.0132143 | 1.97215e-31 | 0.000174617 | 0.0132143 | 4.46326e-17 | 0 | 8 | 8 | 0 | 0.46875 |
| 30 | 32 | iid | dirichlet_half | H0 | 5 | 4.70057 | -0.299434 | 0.00333253 | 0.0929932 | 0.304948 | 0.00580189 | 0 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | iid | dirichlet_half | Hcond | 5 | 4.95331 | -0.0466879 | 1.95334e-06 | 0.00218172 | 0.0467089 | 0.000140466 | 0 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | iid | dirichlet_half | MI | 0 | 0.0445314 | 0.0445314 | 1.85808e-06 | 0.00198491 | 0.0445523 | 0.000136998 | 0 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | iid | miller_madow | H0 | 5 | 4.59532 | -0.404681 | 0.0355171 | 0.199284 | 0.446412 | 0.0189409 | 0.01 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | iid | miller_madow | Hcond | 5 | 0.940265 | -4.05973 | 0.0269481 | 16.5084 | 4.06305 | 0.0164986 | 0 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | iid | miller_madow | MI | 0 | 3.62752 | 3.62752 | 0.122742 | 13.2817 | 3.6444 | 0.0352111 | 0 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | iid | plugin | H0 | 5 | 4.14688 | -0.853119 | 0.0219273 | 0.749739 | 0.865875 | 0.0148825 | 0 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | iid | plugin | Hcond | 5 | 0.708688 | -4.29131 | 0.0164647 | 18.4318 | 4.29323 | 0.0128961 | 0 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | iid | plugin | MI | 0 | 3.40664 | 3.40664 | 0.0759998 | 11.6812 | 3.41778 | 0.0277069 | 0 | 19.65 | 28.55 | 11.76 | 0.0292969 |
| 30 | 32 | markov | dirichlet_half | H0 | 5 | 4.06576 | -0.934241 | 0.0460528 | 0.91886 | 0.958572 | 0.021568 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | markov | dirichlet_half | Hcond | 2.36755 | 4.91191 | 2.54436 | 0.000308925 | 6.47406 | 2.54442 | 0.00176648 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | markov | dirichlet_half | MI | 2.63245 | 0.0782428 | -2.55421 | 0.000196601 | 6.52417 | 2.55425 | 0.00140921 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | markov | miller_madow | H0 | 5 | 2.89749 | -2.10251 | 0.226125 | 4.64666 | 2.15561 | 0.0477922 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | markov | miller_madow | Hcond | 2.36755 | 0.868362 | -1.49919 | 0.0471933 | 2.29476 | 1.51485 | 0.0218335 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | markov | miller_madow | MI | 2.63245 | 1.99086 | -0.641586 | 0.155496 | 0.567129 | 0.75308 | 0.0396316 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | markov | plugin | H0 | 5 | 2.71307 | -2.28693 | 0.183731 | 5.41378 | 2.32675 | 0.0430797 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | markov | plugin | Hcond | 2.36755 | 0.705934 | -1.66162 | 0.029309 | 2.79028 | 1.67041 | 0.0172061 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | markov | plugin | MI | 2.63245 | 1.96823 | -0.664222 | 0.134369 | 0.57556 | 0.758656 | 0.0368411 | 0 | 8.67 | 14.98 | 2.46 | 0.0292969 |
| 30 | 32 | periodic | dirichlet_half | H0 | 5 | 4.97306 | -0.0269448 | 7.88861e-31 | 0.000726024 | 0.0269448 | 8.92653e-17 | 0 | 30 | 29 | 29 | 0.0292969 |
| 30 | 32 | periodic | dirichlet_half | Hcond | 0 | 4.95226 | 4.95226 | 2.52435e-31 | 24.5249 | 4.95226 | 5.04961e-17 | 0 | 30 | 29 | 29 | 0.0292969 |
| 30 | 32 | periodic | dirichlet_half | MI | 5 | 0.0475208 | -4.95248 | 2.37719e-31 | 24.527 | 4.95248 | 4.90021e-17 | 0 | 30 | 29 | 29 | 0.0292969 |
| 30 | 32 | periodic | miller_madow | H0 | 5 | 5.60419 | 0.604193 | 7.09975e-30 | 0.365049 | 0.604193 | 2.67796e-16 | 1 | 30 | 29 | 29 | 0.0292969 |
| 30 | 32 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 | 29 | 29 | 0.0292969 |
| 30 | 32 | periodic | miller_madow | MI | 5 | 5.55445 | 0.554454 | 3.15544e-30 | 0.30742 | 0.554454 | 1.78531e-16 | 1 | 30 | 29 | 29 | 0.0292969 |
| 30 | 32 | periodic | plugin | H0 | 5 | 4.90689 | -0.0931094 | 3.15544e-30 | 0.00866936 | 0.0931094 | 1.78531e-16 | 0 | 30 | 29 | 29 | 0.0292969 |
| 30 | 32 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 | 29 | 29 | 0.0292969 |
| 30 | 32 | periodic | plugin | MI | 5 | 4.85798 | -0.142019 | 7.88861e-31 | 0.0201694 | 0.142019 | 8.92653e-17 | 0 | 30 | 29 | 29 | 0.0292969 |
| 120 | 2 | iid | dirichlet_half | H0 | 1 | 0.994356 | -0.0056439 | 6.87013e-05 | 0.000100555 | 0.0100277 | 0.000833038 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | iid | dirichlet_half | Hcond | 1 | 0.989909 | -0.0100908 | 0.000101368 | 0.000203191 | 0.0142545 | 0.00101189 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | iid | dirichlet_half | MI | 0 | 0.00458488 | 0.00458488 | 4.06611e-05 | 6.16822e-05 | 0.0078538 | 0.000640873 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | iid | miller_madow | H0 | 1 | 1.00027 | 0.00027247 | 7.10378e-05 | 7.1112e-05 | 0.00843279 | 0.000847085 | 0.69 | 2 | 4 | 0 | 30 |
| 120 | 2 | iid | miller_madow | Hcond | 1 | 1.00168 | 0.00168375 | 0.000108575 | 0.00011141 | 0.0105551 | 0.00104724 | 0.69 | 2 | 4 | 0 | 30 |
| 120 | 2 | iid | miller_madow | MI | 0 | -0.00131526 | -0.00131526 | 4.35469e-05 | 4.52768e-05 | 0.0067288 | 0.000663225 | 0.74 | 2 | 4 | 0 | 30 |
| 120 | 2 | iid | plugin | H0 | 1 | 0.994261 | -0.00573876 | 7.10378e-05 | 0.000103971 | 0.0101966 | 0.000847085 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | iid | plugin | Hcond | 1 | 0.98956 | -0.0104397 | 0.000108575 | 0.000217563 | 0.01475 | 0.00104724 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | iid | plugin | MI | 0 | 0.00474648 | 0.00474648 | 4.35469e-05 | 6.6076e-05 | 0.00812871 | 0.000663225 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | dirichlet_half | H0 | 1 | 0.987635 | -0.0123651 | 0.000591164 | 0.000744061 | 0.0272775 | 0.00244364 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | dirichlet_half | Hcond | 0.881291 | 0.871391 | -0.00989987 | 0.00309485 | 0.00319285 | 0.0565053 | 0.00559116 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | dirichlet_half | MI | 0.118709 | 0.116369 | -0.00233985 | 0.00247201 | 0.00247748 | 0.0497743 | 0.00499698 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | miller_madow | H0 | 1 | 0.993436 | -0.00656403 | 0.000611853 | 0.00065494 | 0.0255918 | 0.00248603 | 0.59 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | miller_madow | Hcond | 0.881291 | 0.879072 | -0.00221891 | 0.00331532 | 0.00332024 | 0.0576215 | 0.00578689 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | miller_madow | MI | 0.118709 | 0.114329 | -0.00438049 | 0.00265537 | 0.00267456 | 0.0517161 | 0.00517899 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | plugin | H0 | 1 | 0.987425 | -0.0125753 | 0.000611853 | 0.00076999 | 0.0277487 | 0.00248603 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | plugin | Hcond | 0.881291 | 0.866948 | -0.0143424 | 0.00331532 | 0.00352102 | 0.0593382 | 0.00578689 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | markov | plugin | MI | 0.118709 | 0.12039 | 0.00168125 | 0.00265537 | 0.0026582 | 0.0515577 | 0.00517899 | 0 | 2 | 4 | 0 | 30 |
| 120 | 2 | periodic | dirichlet_half | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 30 |
| 120 | 2 | periodic | dirichlet_half | Hcond | 0 | 0.069054 | 0.069054 | 1.92593e-34 | 0.00476845 | 0.069054 | 1.39477e-18 | 0 | 2 | 2 | 0 | 30 |
| 120 | 2 | periodic | dirichlet_half | MI | 1 | 0.930897 | -0.0691032 | 1.2326e-32 | 0.00477526 | 0.0691032 | 1.11582e-17 | 0 | 2 | 2 | 0 | 30 |
| 120 | 2 | periodic | miller_madow | H0 | 1 | 1.00601 | 0.00601123 | 0 | 3.61349e-05 | 0.00601123 | 0 | 1 | 2 | 2 | 0 | 30 |
| 120 | 2 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 30 |
| 120 | 2 | periodic | miller_madow | MI | 1 | 1.00601 | 0.0060108 | 4.93038e-32 | 3.61298e-05 | 0.0060108 | 2.23163e-17 | 1 | 2 | 2 | 0 | 30 |
| 120 | 2 | periodic | plugin | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 30 |
| 120 | 2 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 30 |
| 120 | 2 | periodic | plugin | MI | 1 | 0.999949 | -5.09396e-05 | 0 | 2.59485e-09 | 5.09396e-05 | 0 | 0 | 2 | 2 | 0 | 30 |
| 120 | 4 | iid | dirichlet_half | H0 | 2 | 1.97934 | -0.0206609 | 0.000279429 | 0.000706303 | 0.0265764 | 0.00168004 | 0 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | iid | dirichlet_half | Hcond | 2 | 1.93513 | -0.0648679 | 0.000694046 | 0.00490189 | 0.0700135 | 0.00264775 | 0 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | iid | dirichlet_half | MI | 0 | 0.0459916 | 0.0459916 | 0.00054768 | 0.0026629 | 0.0516033 | 0.00235205 | 0 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | iid | miller_madow | H0 | 2 | 1.99667 | -0.00332736 | 0.000298732 | 0.000309803 | 0.0176012 | 0.00173709 | 0.57 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | iid | miller_madow | Hcond | 2 | 1.99826 | -0.00173741 | 0.000929348 | 0.000932367 | 0.0305347 | 0.00306388 | 0.53 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | iid | miller_madow | MI | 0 | -0.00159461 | -0.00159461 | 0.00073471 | 0.000737253 | 0.0271524 | 0.00272421 | 0.59 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | iid | plugin | H0 | 2 | 1.97864 | -0.0213611 | 0.000298732 | 0.000755027 | 0.0274777 | 0.00173709 | 0 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | iid | plugin | Hcond | 2 | 1.92552 | -0.0744783 | 0.000929348 | 0.00647637 | 0.0804759 | 0.00306388 | 0 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | iid | plugin | MI | 0 | 0.0529611 | 0.0529611 | 0.00073471 | 0.00353959 | 0.0594944 | 0.00272421 | 0 | 4 | 16 | 0 | 7.5 |
| 120 | 4 | markov | dirichlet_half | H0 | 2 | 1.9398 | -0.0601964 | 0.00237784 | 0.00600144 | 0.077469 | 0.00490087 | 0 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | markov | dirichlet_half | Hcond | 1.35678 | 1.37284 | 0.0160584 | 0.00810896 | 0.00836684 | 0.0914704 | 0.00905034 | 0 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | markov | dirichlet_half | MI | 0.64322 | 0.572516 | -0.0707047 | 0.00741885 | 0.012418 | 0.111436 | 0.00865667 | 0 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | markov | miller_madow | H0 | 2 | 1.95576 | -0.044239 | 0.00254507 | 0.00450216 | 0.0670981 | 0.00507028 | 0.14 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | markov | miller_madow | Hcond | 1.35678 | 1.3523 | -0.00448044 | 0.011215 | 0.011235 | 0.105995 | 0.0106434 | 0 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | markov | miller_madow | MI | 0.64322 | 0.603454 | -0.0397661 | 0.0103296 | 0.0119109 | 0.109137 | 0.0102147 | 0 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | markov | plugin | H0 | 2 | 1.93773 | -0.0622727 | 0.00254507 | 0.00642296 | 0.0801434 | 0.00507028 | 0 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | markov | plugin | Hcond | 1.35678 | 1.28192 | -0.0748573 | 0.01093 | 0.0165336 | 0.128583 | 0.0105073 | 0 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | markov | plugin | MI | 0.64322 | 0.655646 | 0.0124255 | 0.0100995 | 0.0102539 | 0.101261 | 0.0101002 | 0 | 4 | 15.61 | 0 | 7.5 |
| 120 | 4 | periodic | dirichlet_half | H0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 7.5 |
| 120 | 4 | periodic | dirichlet_half | Hcond | 0 | 0.349446 | 0.349446 | 3.08149e-33 | 0.122113 | 0.349446 | 5.57908e-18 | 0 | 4 | 4 | 0 | 7.5 |
| 120 | 4 | periodic | dirichlet_half | MI | 2 | 1.65042 | -0.349581 | 0 | 0.122207 | 0.349581 | 0 | 0 | 4 | 4 | 0 | 7.5 |
| 120 | 4 | periodic | miller_madow | H0 | 2 | 2.01803 | 0.0180337 | 0 | 0.000325214 | 0.0180337 | 0 | 1 | 4 | 4 | 0 | 7.5 |
| 120 | 4 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 7.5 |
| 120 | 4 | periodic | miller_madow | MI | 2 | 2.01803 | 0.0180315 | 7.88861e-31 | 0.000325137 | 0.0180315 | 8.92653e-17 | 1 | 4 | 4 | 0 | 7.5 |
| 120 | 4 | periodic | plugin | H0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 7.5 |
| 120 | 4 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 7.5 |
| 120 | 4 | periodic | plugin | MI | 2 | 1.99985 | -0.000153686 | 4.93038e-32 | 2.36194e-08 | 0.000153686 | 2.23163e-17 | 0 | 4 | 4 | 0 | 7.5 |
| 120 | 8 | iid | dirichlet_half | H0 | 3 | 2.95697 | -0.043029 | 0.000640121 | 0.00249162 | 0.0499161 | 0.00254281 | 0 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | iid | dirichlet_half | Hcond | 3 | 2.78873 | -0.211265 | 0.00140364 | 0.0460367 | 0.214562 | 0.00376539 | 0 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | iid | dirichlet_half | MI | 0 | 0.182714 | 0.182714 | 0.00103209 | 0.0344166 | 0.185517 | 0.00322879 | 0 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | iid | miller_madow | H0 | 3 | 2.99606 | -0.00394431 | 0.000735464 | 0.000751022 | 0.0274048 | 0.00272561 | 0.5 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | iid | miller_madow | Hcond | 3 | 2.89499 | -0.105006 | 0.00741017 | 0.0184365 | 0.135781 | 0.0086516 | 0.16 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | iid | miller_madow | MI | 0 | 0.101038 | 0.101038 | 0.00558546 | 0.0157941 | 0.125674 | 0.00751124 | 0.11 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | iid | plugin | H0 | 3 | 2.95398 | -0.0460229 | 0.000735464 | 0.00285357 | 0.0534188 | 0.00272561 | 0 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | iid | plugin | Hcond | 3 | 2.61227 | -0.387726 | 0.00506987 | 0.155401 | 0.39421 | 0.00715617 | 0 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | iid | plugin | MI | 0 | 0.341325 | 0.341325 | 0.00376406 | 0.120267 | 0.346795 | 0.0061661 | 0 | 8 | 54.64 | 0 | 1.875 |
| 120 | 8 | markov | dirichlet_half | H0 | 3 | 2.807 | -0.193004 | 0.00934645 | 0.0465969 | 0.215863 | 0.00971641 | 0 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | markov | dirichlet_half | Hcond | 1.7235 | 2.00344 | 0.27994 | 0.0127423 | 0.0911087 | 0.301842 | 0.0113451 | 0 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | markov | dirichlet_half | MI | 1.2765 | 0.87142 | -0.405082 | 0.00955209 | 0.173644 | 0.416706 | 0.00982272 | 0 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | markov | miller_madow | H0 | 3 | 2.83406 | -0.165939 | 0.0109737 | 0.0385095 | 0.196238 | 0.0105283 | 0.02 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | markov | miller_madow | Hcond | 1.7235 | 1.52353 | -0.199969 | 0.0387578 | 0.0787455 | 0.280616 | 0.0197862 | 0 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | markov | miller_madow | MI | 1.2765 | 1.30977 | 0.0332684 | 0.0314246 | 0.0325314 | 0.180365 | 0.0178163 | 0 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | markov | plugin | H0 | 3 | 2.79216 | -0.207837 | 0.0109382 | 0.0541345 | 0.232668 | 0.0105113 | 0 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | markov | plugin | Hcond | 1.7235 | 1.36277 | -0.360727 | 0.0308039 | 0.160928 | 0.401158 | 0.0176395 | 0 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | markov | plugin | MI | 1.2765 | 1.42828 | 0.151776 | 0.0261107 | 0.0491465 | 0.22169 | 0.0162402 | 0 | 7.97 | 34.49 | 0.1 | 1.875 |
| 120 | 8 | periodic | dirichlet_half | H0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 1.875 |
| 120 | 8 | periodic | dirichlet_half | Hcond | 0 | 1.21233 | 1.21233 | 4.93038e-32 | 1.46975 | 1.21233 | 2.23163e-17 | 0 | 8 | 8 | 0 | 1.875 |
| 120 | 8 | periodic | dirichlet_half | MI | 3 | 1.78744 | -1.21256 | 4.43734e-31 | 1.47029 | 1.21256 | 6.6949e-17 | 0 | 8 | 8 | 0 | 1.875 |
| 120 | 8 | periodic | miller_madow | H0 | 3 | 3.04208 | 0.0420786 | 1.97215e-31 | 0.00177061 | 0.0420786 | 4.46326e-17 | 1 | 8 | 8 | 0 | 1.875 |
| 120 | 8 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 1.875 |
| 120 | 8 | periodic | miller_madow | MI | 3 | 3.04207 | 0.0420695 | 1.97215e-31 | 0.00176984 | 0.0420695 | 4.46326e-17 | 1 | 8 | 8 | 0 | 1.875 |
| 120 | 8 | periodic | plugin | H0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 1.875 |
| 120 | 8 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 1.875 |
| 120 | 8 | periodic | plugin | MI | 3 | 2.99964 | -0.000362753 | 0 | 1.3159e-07 | 0.000362753 | 0 | 0 | 8 | 8 | 0 | 1.875 |
| 120 | 32 | iid | dirichlet_half | H0 | 5 | 4.84692 | -0.153078 | 0.00138203 | 0.024815 | 0.157528 | 0.00373629 | 0 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | iid | dirichlet_half | Hcond | 5 | 4.84829 | -0.151711 | 1.60734e-05 | 0.0230323 | 0.151764 | 0.000402937 | 0 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | iid | dirichlet_half | MI | 0 | 0.144907 | 0.144907 | 1.98178e-05 | 0.0210178 | 0.144975 | 0.000447414 | 0 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | iid | miller_madow | H0 | 5 | 4.97773 | -0.0222708 | 0.00295586 | 0.00345185 | 0.0587525 | 0.00546417 | 0.39 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | iid | miller_madow | Hcond | 5 | 2.47575 | -2.52425 | 0.00444519 | 6.37628 | 2.52513 | 0.00670082 | 0 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | iid | miller_madow | MI | 0 | 2.50014 | 2.50014 | 0.011568 | 6.26226 | 2.50245 | 0.0108097 | 0 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | iid | plugin | H0 | 5 | 4.79559 | -0.204411 | 0.00265196 | 0.0444359 | 0.210798 | 0.00517566 | 0 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | iid | plugin | Hcond | 5 | 1.98542 | -3.01458 | 0.00316741 | 9.09088 | 3.01511 | 0.00565632 | 0 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | iid | plugin | MI | 0 | 2.80704 | 2.80704 | 0.00985115 | 7.88935 | 2.8088 | 0.0099753 | 0 | 31.3 | 112.16 | 2.98 | 0.117188 |
| 120 | 32 | markov | dirichlet_half | H0 | 5 | 4.33027 | -0.669732 | 0.01695 | 0.46549 | 0.682269 | 0.0130848 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | markov | dirichlet_half | Hcond | 2.36755 | 4.65576 | 2.28821 | 0.000880887 | 5.23681 | 2.28841 | 0.00298293 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | markov | dirichlet_half | MI | 2.63245 | 0.312378 | -2.32007 | 0.000566258 | 5.3833 | 2.32019 | 0.00239161 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | markov | miller_madow | H0 | 5 | 4.19444 | -0.805564 | 0.0353861 | 0.68432 | 0.827236 | 0.018906 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | markov | miller_madow | Hcond | 2.36755 | 1.15454 | -1.21301 | 0.0247686 | 1.49617 | 1.22318 | 0.0158173 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | markov | miller_madow | MI | 2.63245 | 3.03575 | 0.403296 | 0.0345363 | 0.197184 | 0.444054 | 0.0186776 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | markov | plugin | H0 | 5 | 4.06778 | -0.932221 | 0.0312766 | 0.900312 | 0.948848 | 0.0177743 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | markov | plugin | Hcond | 2.36755 | 0.9702 | -1.39735 | 0.0171247 | 1.96971 | 1.40346 | 0.0131521 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | markov | plugin | MI | 2.63245 | 3.09291 | 0.460458 | 0.030223 | 0.242244 | 0.492183 | 0.0174723 | 0 | 22.07 | 52.42 | 3.35 | 0.117188 |
| 120 | 32 | periodic | dirichlet_half | H0 | 5 | 4.99218 | -0.00781538 | 0 | 6.10802e-05 | 0.00781538 | 0 | 0 | 32 | 32 | 0 | 0.117188 |
| 120 | 32 | periodic | dirichlet_half | Hcond | 0 | 4.64178 | 4.64178 | 3.15544e-30 | 21.5461 | 4.64178 | 1.78531e-16 | 0 | 32 | 32 | 0 | 0.117188 |
| 120 | 32 | periodic | dirichlet_half | MI | 5 | 0.357841 | -4.64216 | 0 | 21.5496 | 4.64216 | 0 | 0 | 32 | 32 | 0 | 0.117188 |
| 120 | 32 | periodic | miller_madow | H0 | 5 | 5.17625 | 0.176246 | 2.52435e-31 | 0.0310627 | 0.176246 | 5.04961e-17 | 1 | 32 | 32 | 0 | 0.117188 |
| 120 | 32 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 32 | 0 | 0.117188 |
| 120 | 32 | periodic | miller_madow | MI | 5 | 5.1769 | 0.1769 | 7.88861e-31 | 0.0312936 | 0.1769 | 8.92653e-17 | 1 | 32 | 32 | 0 | 0.117188 |
| 120 | 32 | periodic | plugin | H0 | 5 | 4.9899 | -0.0101019 | 5.36425e-31 | 0.000102048 | 0.0101019 | 7.361e-17 | 0 | 32 | 32 | 0 | 0.117188 |
| 120 | 32 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 32 | 0 | 0.117188 |
| 120 | 32 | periodic | plugin | MI | 5 | 4.98899 | -0.0110141 | 3.15544e-30 | 0.00012131 | 0.0110141 | 1.78531e-16 | 0 | 32 | 32 | 0 | 0.117188 |
| 500 | 2 | iid | dirichlet_half | H0 | 1 | 0.998281 | -0.00171901 | 7.83584e-06 | 1.07908e-05 | 0.00328494 | 0.000281336 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | iid | dirichlet_half | Hcond | 1 | 0.996662 | -0.00333801 | 1.44449e-05 | 2.55872e-05 | 0.00505838 | 0.000381979 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | iid | dirichlet_half | MI | 0 | 0.00163313 | 0.00163313 | 8.17062e-06 | 1.08377e-05 | 0.00329207 | 0.000287283 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | iid | miller_madow | H0 | 1 | 0.999717 | -0.000283207 | 7.8989e-06 | 7.97911e-06 | 0.00282473 | 0.000282466 | 0.69 | 2 | 4 | 0 | 125 |
| 500 | 2 | iid | miller_madow | Hcond | 1 | 0.999526 | -0.000473838 | 1.468e-05 | 1.49045e-05 | 0.00386064 | 0.000385075 | 0.62 | 2 | 4 | 0 | 125 |
| 500 | 2 | iid | miller_madow | MI | 0 | 0.000200829 | 0.000200829 | 8.30313e-06 | 8.34346e-06 | 0.00288851 | 0.000289603 | 0.69 | 2 | 4 | 0 | 125 |
| 500 | 2 | iid | plugin | H0 | 1 | 0.998274 | -0.0017259 | 7.8989e-06 | 1.08776e-05 | 0.00329813 | 0.000282466 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | iid | plugin | Hcond | 1 | 0.996635 | -0.00336501 | 1.468e-05 | 2.60033e-05 | 0.00509934 | 0.000385075 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | iid | plugin | MI | 0 | 0.00164641 | 0.00164641 | 8.30313e-06 | 1.10138e-05 | 0.00331871 | 0.000289603 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | dirichlet_half | H0 | 1 | 0.99653 | -0.00346995 | 2.43299e-05 | 3.63705e-05 | 0.0060308 | 0.000495739 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | dirichlet_half | Hcond | 0.881291 | 0.880087 | -0.00120401 | 0.000632612 | 0.000634061 | 0.0251806 | 0.00252785 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | dirichlet_half | MI | 0.118709 | 0.116486 | -0.00222336 | 0.000598809 | 0.000603752 | 0.0245714 | 0.00245938 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | miller_madow | H0 | 1 | 0.997959 | -0.00204118 | 2.45259e-05 | 2.86923e-05 | 0.00535652 | 0.000497731 | 0.57 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | miller_madow | Hcond | 0.881291 | 0.881991 | 0.000699643 | 0.000643379 | 0.000643869 | 0.0253746 | 0.00254927 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | miller_madow | MI | 0.118709 | 0.116 | -0.00270902 | 0.000609091 | 0.000616429 | 0.024828 | 0.00248041 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | plugin | H0 | 1 | 0.996516 | -0.00348388 | 2.45259e-05 | 3.66633e-05 | 0.00605502 | 0.000497731 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | plugin | Hcond | 0.881291 | 0.879099 | -0.00219153 | 0.000643379 | 0.000648182 | 0.0254594 | 0.00254927 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | markov | plugin | MI | 0.118709 | 0.117446 | -0.00126344 | 0.000609091 | 0.000610687 | 0.0247121 | 0.00248041 | 0 | 2 | 4 | 0 | 125 |
| 500 | 2 | periodic | dirichlet_half | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 125 |
| 500 | 2 | periodic | dirichlet_half | Hcond | 0 | 0.0207783 | 0.0207783 | 1.20371e-35 | 0.000431737 | 0.0207783 | 3.48693e-19 | 0 | 2 | 2 | 0 | 125 |
| 500 | 2 | periodic | dirichlet_half | MI | 1 | 0.979219 | -0.0207812 | 0 | 0.000431856 | 0.0207812 | 0 | 0 | 2 | 2 | 0 | 125 |
| 500 | 2 | periodic | miller_madow | H0 | 1 | 1.00144 | 0.0014427 | 1.97215e-31 | 2.08137e-06 | 0.0014427 | 4.46326e-17 | 1 | 2 | 2 | 0 | 125 |
| 500 | 2 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 125 |
| 500 | 2 | periodic | miller_madow | MI | 1 | 1.00144 | 0.00144269 | 4.93038e-32 | 2.08135e-06 | 0.00144269 | 2.23163e-17 | 1 | 2 | 2 | 0 | 125 |
| 500 | 2 | periodic | plugin | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 125 |
| 500 | 2 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 125 |
| 500 | 2 | periodic | plugin | MI | 1 | 0.999997 | -2.89697e-06 | 0 | 8.39243e-12 | 2.89697e-06 | 0 | 0 | 2 | 2 | 0 | 125 |
| 500 | 4 | iid | dirichlet_half | H0 | 2 | 1.99643 | -0.00356646 | 8.77243e-06 | 2.14921e-05 | 0.00463596 | 0.000297675 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | iid | dirichlet_half | Hcond | 2 | 1.98281 | -0.0171865 | 5.03879e-05 | 0.000345763 | 0.0185947 | 0.000713421 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | iid | dirichlet_half | MI | 0 | 0.0136804 | 0.0136804 | 4.71703e-05 | 0.000234324 | 0.0153076 | 0.000690267 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | iid | miller_madow | H0 | 2 | 2.00073 | 0.000732927 | 8.91514e-06 | 9.45232e-06 | 0.00307446 | 0.000300087 | 0.72 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | iid | miller_madow | Hcond | 2 | 1.9996 | -0.000402127 | 5.37849e-05 | 5.39466e-05 | 0.00734484 | 0.000737077 | 0.54 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | iid | miller_madow | MI | 0 | 0.00111907 | 0.00111907 | 5.03311e-05 | 5.15834e-05 | 0.00718216 | 0.000713018 | 0.52 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | iid | plugin | H0 | 2 | 1.9964 | -0.00359516 | 8.91514e-06 | 2.18403e-05 | 0.00467336 | 0.000300087 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | iid | plugin | Hcond | 2 | 1.98225 | -0.0177492 | 5.37849e-05 | 0.000368818 | 0.0192046 | 0.000737077 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | iid | plugin | MI | 0 | 0.0141293 | 0.0141293 | 5.03311e-05 | 0.000249969 | 0.0158104 | 0.000713018 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | dirichlet_half | H0 | 2 | 1.98222 | -0.017781 | 0.000224212 | 0.000540375 | 0.023246 | 0.00150491 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | dirichlet_half | Hcond | 1.35678 | 1.35399 | -0.00278614 | 0.00331938 | 0.00332714 | 0.0576814 | 0.00579043 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | dirichlet_half | MI | 0.64322 | 0.628629 | -0.0145914 | 0.00325931 | 0.00347222 | 0.0589255 | 0.0057378 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | miller_madow | H0 | 2 | 1.9864 | -0.0135956 | 0.000227781 | 0.000412622 | 0.0203131 | 0.00151684 | 0.12 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | miller_madow | Hcond | 1.35678 | 1.35064 | -0.00614321 | 0.00355327 | 0.00359101 | 0.059925 | 0.00599096 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | miller_madow | MI | 0.64322 | 0.63576 | -0.00745988 | 0.00349135 | 0.003547 | 0.0595567 | 0.00593854 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | plugin | H0 | 2 | 1.98208 | -0.0179237 | 0.000227781 | 0.00054904 | 0.0234316 | 0.00151684 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | plugin | Hcond | 1.35678 | 1.33329 | -0.0234902 | 0.00355327 | 0.00410506 | 0.0640708 | 0.00599096 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | markov | plugin | MI | 0.64322 | 0.648771 | 0.0055504 | 0.00349135 | 0.00352216 | 0.0593478 | 0.00593854 | 0 | 4 | 16 | 0 | 31.25 |
| 500 | 4 | periodic | dirichlet_half | H0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 31.25 |
| 500 | 4 | periodic | dirichlet_half | Hcond | 0 | 0.111479 | 0.111479 | 1.92593e-34 | 0.0124275 | 0.111479 | 1.39477e-18 | 0 | 4 | 4 | 0 | 31.25 |
| 500 | 4 | periodic | dirichlet_half | MI | 2 | 1.88851 | -0.111487 | 0 | 0.0124294 | 0.111487 | 0 | 0 | 4 | 4 | 0 | 31.25 |
| 500 | 4 | periodic | miller_madow | H0 | 2 | 2.00433 | 0.00432809 | 1.97215e-31 | 1.87323e-05 | 0.00432809 | 4.46326e-17 | 1 | 4 | 4 | 0 | 31.25 |
| 500 | 4 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 31.25 |
| 500 | 4 | periodic | miller_madow | MI | 2 | 2.00433 | 0.00432806 | 1.45939e-31 | 1.87321e-05 | 0.00432806 | 3.83945e-17 | 1 | 4 | 4 | 0 | 31.25 |
| 500 | 4 | periodic | plugin | H0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 31.25 |
| 500 | 4 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 31.25 |
| 500 | 4 | periodic | plugin | MI | 2 | 1.99999 | -8.70255e-06 | 4.93038e-32 | 7.57344e-11 | 8.70255e-06 | 2.23163e-17 | 0 | 4 | 4 | 0 | 31.25 |
| 500 | 8 | iid | dirichlet_half | H0 | 3 | 2.98992 | -0.0100836 | 3.24835e-05 | 0.000134163 | 0.0115829 | 0.000572814 | 0 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | iid | dirichlet_half | Hcond | 3 | 2.92538 | -0.0746174 | 0.000182225 | 0.00574998 | 0.0758286 | 0.00135671 | 0 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | iid | dirichlet_half | MI | 0 | 0.0655988 | 0.0655988 | 0.000170579 | 0.00447379 | 0.0668864 | 0.00131264 | 0 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | iid | miller_madow | H0 | 3 | 2.99985 | -0.000147992 | 3.35612e-05 | 3.35831e-05 | 0.00579509 | 0.000582239 | 0.59 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | iid | miller_madow | Hcond | 3 | 2.99583 | -0.00416746 | 0.000241232 | 0.0002586 | 0.016081 | 0.00156099 | 0.39 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | iid | miller_madow | MI | 0 | 0.00406529 | 0.00406529 | 0.000224755 | 0.000241282 | 0.0155333 | 0.00150674 | 0.37 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | iid | plugin | H0 | 3 | 2.98975 | -0.0102469 | 3.35612e-05 | 0.000138559 | 0.0117711 | 0.000582239 | 0 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | iid | plugin | Hcond | 3 | 2.91489 | -0.0851058 | 0.000241181 | 0.00748418 | 0.0865112 | 0.00156082 | 0 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | iid | plugin | MI | 0 | 0.0748846 | 0.0748846 | 0.000224721 | 0.00583242 | 0.0763703 | 0.00150662 | 0 | 8 | 63.99 | 0 | 7.8125 |
| 500 | 8 | markov | dirichlet_half | H0 | 3 | 2.94922 | -0.0507786 | 0.000820231 | 0.0033987 | 0.0582983 | 0.0028784 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | markov | dirichlet_half | Hcond | 1.7235 | 1.78363 | 0.0601316 | 0.00511546 | 0.00873127 | 0.0934413 | 0.00718828 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | markov | dirichlet_half | MI | 1.2765 | 1.17082 | -0.105684 | 0.00516382 | 0.016333 | 0.127801 | 0.00722217 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | markov | miller_madow | H0 | 3 | 2.95849 | -0.0415113 | 0.000847693 | 0.00257088 | 0.0507038 | 0.00292618 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | markov | miller_madow | Hcond | 1.7235 | 1.70199 | -0.0215075 | 0.00693188 | 0.00739445 | 0.085991 | 0.00836773 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | markov | miller_madow | MI | 1.2765 | 1.25643 | -0.0200696 | 0.00696673 | 0.00736952 | 0.0858459 | 0.00838875 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | markov | plugin | H0 | 3 | 2.94839 | -0.0516101 | 0.000847693 | 0.0035113 | 0.0592562 | 0.00292618 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | markov | plugin | Hcond | 1.7235 | 1.62633 | -0.0971695 | 0.00673993 | 0.0161818 | 0.127208 | 0.00825107 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | markov | plugin | MI | 1.2765 | 1.32198 | 0.0454733 | 0.00681705 | 0.00888487 | 0.0942596 | 0.00829814 | 0 | 8 | 60.34 | 0 | 7.8125 |
| 500 | 8 | periodic | dirichlet_half | H0 | 3 | 2.99995 | -4.54368e-05 | 0 | 2.06451e-09 | 4.54368e-05 | 0 | 0 | 8 | 8 | 0 | 7.8125 |
| 500 | 8 | periodic | dirichlet_half | Hcond | 0 | 0.445917 | 0.445917 | 4.27402e-32 | 0.198842 | 0.445917 | 2.07779e-17 | 0 | 8 | 8 | 0 | 7.8125 |
| 500 | 8 | periodic | dirichlet_half | MI | 3 | 2.55404 | -0.445955 | 7.11947e-31 | 0.198876 | 0.445955 | 8.4802e-17 | 0 | 8 | 8 | 0 | 7.8125 |
| 500 | 8 | periodic | miller_madow | H0 | 3 | 3.01005 | 0.0100527 | 7.88861e-31 | 0.000101057 | 0.0100527 | 8.92653e-17 | 1 | 8 | 8 | 0 | 7.8125 |
| 500 | 8 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 7.8125 |
| 500 | 8 | periodic | miller_madow | MI | 3 | 3.01008 | 0.0100757 | 1.77494e-30 | 0.00010152 | 0.0100757 | 1.33898e-16 | 1 | 8 | 8 | 0 | 7.8125 |
| 500 | 8 | periodic | plugin | H0 | 3 | 2.99995 | -4.61667e-05 | 1.77494e-30 | 2.13137e-09 | 4.61667e-05 | 1.33898e-16 | 0 | 8 | 8 | 0 | 7.8125 |
| 500 | 8 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 7.8125 |
| 500 | 8 | periodic | plugin | MI | 3 | 2.99996 | -4.3397e-05 | 1.97215e-31 | 1.8833e-09 | 4.3397e-05 | 4.46326e-17 | 0 | 8 | 8 | 0 | 7.8125 |
| 500 | 32 | iid | dirichlet_half | H0 | 5 | 4.95742 | -0.0425807 | 0.000115211 | 0.00192833 | 0.0439128 | 0.00107877 | 0 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | iid | dirichlet_half | Hcond | 5 | 4.70122 | -0.298783 | 6.955e-05 | 0.0893409 | 0.2989 | 0.000838168 | 0 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | iid | dirichlet_half | MI | 0 | 0.287827 | 0.287827 | 8.05412e-05 | 0.0829248 | 0.287967 | 0.000901968 | 0 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | iid | miller_madow | H0 | 5 | 4.99931 | -0.000689205 | 0.000131655 | 0.00013213 | 0.0114948 | 0.00115319 | 0.45 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | iid | miller_madow | Hcond | 5 | 4.09141 | -0.908589 | 0.00152682 | 0.82706 | 0.909429 | 0.00392714 | 0 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | iid | miller_madow | MI | 0 | 0.907832 | 0.907832 | 0.0017193 | 0.825878 | 0.908778 | 0.00416733 | 0 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | iid | plugin | H0 | 5 | 4.95459 | -0.0454128 | 0.000131655 | 0.00219397 | 0.0468399 | 0.00115319 | 0 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | iid | plugin | Hcond | 5 | 3.56652 | -1.43348 | 0.000904236 | 2.05577 | 1.4338 | 0.0030222 | 0 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | iid | plugin | MI | 0 | 1.38791 | 1.38791 | 0.00113901 | 1.92744 | 1.38832 | 0.00339192 | 0 | 32 | 395.1 | 0 | 0.488281 |
| 500 | 32 | markov | dirichlet_half | H0 | 5 | 4.76854 | -0.231462 | 0.0027357 | 0.0563106 | 0.237299 | 0.00525674 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | markov | dirichlet_half | Hcond | 2.36755 | 3.93605 | 1.5685 | 0.0015145 | 2.46171 | 1.56898 | 0.00391126 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | markov | dirichlet_half | MI | 2.63245 | 1.00637 | -1.62608 | 0.00110715 | 2.64525 | 1.62642 | 0.00334414 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | markov | miller_madow | H0 | 5 | 4.79538 | -0.204625 | 0.00326262 | 0.0451339 | 0.212447 | 0.00574071 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | markov | miller_madow | Hcond | 2.36755 | 1.72453 | -0.643024 | 0.0102638 | 0.423744 | 0.650956 | 0.0101821 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | markov | miller_madow | MI | 2.63245 | 3.0704 | 0.437951 | 0.00994664 | 0.201748 | 0.449164 | 0.0100235 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | markov | plugin | H0 | 5 | 4.75103 | -0.248973 | 0.0032347 | 0.0652223 | 0.255387 | 0.0057161 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | markov | plugin | Hcond | 2.36755 | 1.52251 | -0.845045 | 0.00802727 | 0.722128 | 0.849781 | 0.00900464 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | markov | plugin | MI | 2.63245 | 3.22798 | 0.595535 | 0.00832144 | 0.362983 | 0.602481 | 0.00916815 | 0 | 31.74 | 171.49 | 0.55 | 0.488281 |
| 500 | 32 | periodic | dirichlet_half | H0 | 5 | 4.99935 | -0.0006537 | 7.88861e-31 | 4.27324e-07 | 0.0006537 | 8.92653e-17 | 0 | 32 | 32 | 0 | 0.488281 |
| 500 | 32 | periodic | dirichlet_half | Hcond | 0 | 3.43012 | 3.43012 | 9.54522e-31 | 11.7657 | 3.43012 | 9.81918e-17 | 0 | 32 | 32 | 0 | 0.488281 |
| 500 | 32 | periodic | dirichlet_half | MI | 5 | 1.5697 | -3.4303 | 1.00185e-30 | 11.7669 | 3.4303 | 1.00597e-16 | 0 | 32 | 32 | 0 | 0.488281 |
| 500 | 32 | periodic | miller_madow | H0 | 5 | 5.04403 | 0.0440272 | 0 | 0.0019384 | 0.0440272 | 0 | 1 | 32 | 32 | 0 | 0.488281 |
| 500 | 32 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 32 | 0 | 0.488281 |
| 500 | 32 | periodic | miller_madow | MI | 5 | 5.04409 | 0.0440946 | 5.1276e-31 | 0.00194434 | 0.0440946 | 7.1968e-17 | 1 | 32 | 32 | 0 | 0.488281 |
| 500 | 32 | periodic | plugin | H0 | 5 | 4.9993 | -0.00069633 | 7.88861e-31 | 4.84875e-07 | 0.00069633 | 8.92653e-17 | 0 | 32 | 32 | 0 | 0.488281 |
| 500 | 32 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 32 | 0 | 0.488281 |
| 500 | 32 | periodic | plugin | MI | 5 | 4.99928 | -0.000718556 | 1.45939e-30 | 5.16323e-07 | 0.000718556 | 1.21414e-16 | 0 | 32 | 32 | 0 | 0.488281 |
| 2000 | 2 | iid | dirichlet_half | H0 | 1 | 0.999598 | -0.000402097 | 2.83421e-07 | 4.45103e-07 | 0.00066716 | 5.35055e-05 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | iid | dirichlet_half | Hcond | 1 | 0.999346 | -0.000654162 | 3.93073e-07 | 8.21001e-07 | 0.000906091 | 6.30114e-05 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | iid | dirichlet_half | MI | 0 | 0.000250876 | 0.000250876 | 1.10949e-07 | 1.73888e-07 | 0.000416999 | 3.34769e-05 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | iid | miller_madow | H0 | 1 | 0.999958 | -4.18258e-05 | 2.83988e-07 | 2.85738e-07 | 0.000534544 | 5.3559e-05 | 0.63 | 2 | 4 | 0 | 500 |
| 2000 | 2 | iid | miller_madow | Hcond | 1 | 1.00007 | 6.62347e-05 | 3.94644e-07 | 3.99031e-07 | 0.000631689 | 6.31372e-05 | 0.68 | 2 | 4 | 0 | 500 |
| 2000 | 2 | iid | miller_madow | MI | 0 | -0.000109475 | -0.000109475 | 1.1139e-07 | 1.23375e-07 | 0.000351248 | 3.35433e-05 | 0.77 | 2 | 4 | 0 | 500 |
| 2000 | 2 | iid | plugin | H0 | 1 | 0.999598 | -0.0004025 | 2.83988e-07 | 4.45994e-07 | 0.000667828 | 5.3559e-05 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | iid | plugin | Hcond | 1 | 0.999345 | -0.000655474 | 3.94644e-07 | 8.2429e-07 | 0.000907904 | 6.31372e-05 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | iid | plugin | MI | 0 | 0.000251379 | 0.000251379 | 1.1139e-07 | 1.74582e-07 | 0.00041783 | 3.35433e-05 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | dirichlet_half | H0 | 1 | 0.999204 | -0.000796247 | 1.10406e-06 | 1.73807e-06 | 0.00131836 | 0.000105604 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | dirichlet_half | Hcond | 0.881291 | 0.88237 | 0.0010788 | 0.00013768 | 0.000138844 | 0.0117832 | 0.00117928 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | dirichlet_half | MI | 0.118709 | 0.11683 | -0.0018786 | 0.0001364 | 0.000139929 | 0.0118292 | 0.00117379 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | miller_madow | H0 | 1 | 0.999564 | -0.000436371 | 1.10627e-06 | 1.29669e-06 | 0.00113872 | 0.000105709 | 0.57 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | miller_madow | Hcond | 0.881291 | 0.882849 | 0.00155835 | 0.000138265 | 0.000140694 | 0.0118614 | 0.00118179 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | miller_madow | MI | 0.118709 | 0.11671 | -0.0019989 | 0.000136981 | 0.000140976 | 0.0118733 | 0.00117628 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | plugin | H0 | 1 | 0.999203 | -0.000797044 | 1.10627e-06 | 1.74155e-06 | 0.00131968 | 0.000105709 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | plugin | Hcond | 0.881291 | 0.882128 | 0.000836639 | 0.000138265 | 0.000138965 | 0.0117884 | 0.00118179 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | markov | plugin | MI | 0.118709 | 0.117071 | -0.00163804 | 0.000136981 | 0.000139664 | 0.011818 | 0.00117628 | 0 | 2 | 4 | 0 | 500 |
| 2000 | 2 | periodic | dirichlet_half | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 500 |
| 2000 | 2 | periodic | dirichlet_half | Hcond | 0 | 0.00620132 | 0.00620132 | 7.52316e-37 | 3.84564e-05 | 0.00620132 | 8.71731e-20 | 0 | 2 | 2 | 0 | 500 |
| 2000 | 2 | periodic | dirichlet_half | MI | 1 | 0.993799 | -0.0062015 | 1.2326e-32 | 3.84586e-05 | 0.0062015 | 1.11582e-17 | 0 | 2 | 2 | 0 | 500 |
| 2000 | 2 | periodic | miller_madow | H0 | 1 | 1.00036 | 0.000360674 | 0 | 1.30086e-07 | 0.000360674 | 0 | 1 | 2 | 2 | 0 | 500 |
| 2000 | 2 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 500 |
| 2000 | 2 | periodic | miller_madow | MI | 1 | 1.00036 | 0.000360674 | 4.93038e-32 | 1.30085e-07 | 0.000360674 | 2.23163e-17 | 1 | 2 | 2 | 0 | 500 |
| 2000 | 2 | periodic | plugin | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 500 |
| 2000 | 2 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 500 |
| 2000 | 2 | periodic | plugin | MI | 1 | 1 | -1.80517e-07 | 0 | 3.25865e-14 | 1.80517e-07 | 0 | 0 | 2 | 2 | 0 | 500 |
| 2000 | 4 | iid | dirichlet_half | H0 | 2 | 1.99901 | -0.000986225 | 6.87055e-07 | 1.65969e-06 | 0.00128829 | 8.33063e-05 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | iid | dirichlet_half | Hcond | 2 | 1.99594 | -0.00406189 | 2.94505e-06 | 1.9444e-05 | 0.00440953 | 0.000172476 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | iid | dirichlet_half | MI | 0 | 0.00308026 | 0.00308026 | 2.10331e-06 | 1.15913e-05 | 0.0034046 | 0.000145759 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | iid | miller_madow | H0 | 2 | 2.00009 | 9.38222e-05 | 6.89803e-07 | 6.98606e-07 | 0.000835826 | 8.34728e-05 | 0.67 | 4 | 16 | 0 | 125 |
| 2000 | 4 | iid | miller_madow | Hcond | 2 | 2.00024 | 0.000235699 | 2.99279e-06 | 3.04834e-06 | 0.00174595 | 0.000173868 | 0.62 | 4 | 16 | 0 | 125 |
| 2000 | 4 | iid | miller_madow | MI | 0 | -0.00014264 | -0.00014264 | 2.13742e-06 | 2.15777e-06 | 0.00146894 | 0.000146936 | 0.63 | 4 | 16 | 0 | 125 |
| 2000 | 4 | iid | plugin | H0 | 2 | 1.99901 | -0.000988199 | 6.89803e-07 | 1.66634e-06 | 0.00129087 | 8.34728e-05 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | iid | plugin | Hcond | 2 | 1.99591 | -0.00409455 | 2.99279e-06 | 1.97581e-05 | 0.00444501 | 0.000173868 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | iid | plugin | MI | 0 | 0.00310505 | 0.00310505 | 2.13742e-06 | 1.17787e-05 | 0.00343202 | 0.000146936 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | dirichlet_half | H0 | 2 | 1.99477 | -0.00523223 | 1.72126e-05 | 4.45889e-05 | 0.00667749 | 0.000416971 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | dirichlet_half | Hcond | 1.35678 | 1.36141 | 0.00463312 | 0.00098379 | 0.00100526 | 0.0317058 | 0.00315234 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | dirichlet_half | MI | 0.64322 | 0.633383 | -0.00983715 | 0.000968764 | 0.00106553 | 0.0326425 | 0.00312818 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | miller_madow | H0 | 2 | 1.99584 | -0.0041607 | 1.72821e-05 | 3.45935e-05 | 0.00588162 | 0.000417811 | 0.13 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | miller_madow | Hcond | 1.35678 | 1.36071 | 0.00392992 | 0.00100037 | 0.00101581 | 0.0318718 | 0.0031788 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | miller_madow | MI | 0.64322 | 0.635127 | -0.0080932 | 0.000985154 | 0.00105065 | 0.0324138 | 0.00315453 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | plugin | H0 | 2 | 1.99476 | -0.00524272 | 1.72821e-05 | 4.47682e-05 | 0.0066909 | 0.000417811 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | plugin | Hcond | 1.35678 | 1.35638 | -0.000400328 | 0.00100037 | 0.00100053 | 0.0316312 | 0.0031788 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | markov | plugin | MI | 0.64322 | 0.638375 | -0.00484551 | 0.000985154 | 0.00100863 | 0.031759 | 0.00315453 | 0 | 4 | 16 | 0 | 125 |
| 2000 | 4 | periodic | dirichlet_half | H0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 125 |
| 2000 | 4 | periodic | dirichlet_half | Hcond | 0 | 0.0341147 | 0.0341147 | 1.62606e-32 | 0.00116381 | 0.0341147 | 1.2816e-17 | 0 | 4 | 4 | 0 | 125 |
| 2000 | 4 | periodic | dirichlet_half | MI | 2 | 1.96588 | -0.0341152 | 1.97215e-31 | 0.00116385 | 0.0341152 | 4.46326e-17 | 0 | 4 | 4 | 0 | 125 |
| 2000 | 4 | periodic | miller_madow | H0 | 2 | 2.00108 | 0.00108202 | 0 | 1.17077e-06 | 0.00108202 | 0 | 1 | 4 | 4 | 0 | 125 |
| 2000 | 4 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 125 |
| 2000 | 4 | periodic | miller_madow | MI | 2 | 2.00108 | 0.00108202 | 0 | 1.17077e-06 | 0.00108202 | 0 | 1 | 4 | 4 | 0 | 125 |
| 2000 | 4 | periodic | plugin | H0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 125 |
| 2000 | 4 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 125 |
| 2000 | 4 | periodic | plugin | MI | 2 | 2 | -5.41733e-07 | 0 | 2.93474e-13 | 5.41733e-07 | 0 | 0 | 4 | 4 | 0 | 125 |
| 2000 | 8 | iid | dirichlet_half | H0 | 3 | 2.99764 | -0.00235672 | 1.25545e-06 | 6.80956e-06 | 0.00260951 | 0.000112611 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | iid | dirichlet_half | Hcond | 3 | 2.98064 | -0.0193604 | 1.45615e-05 | 0.000389387 | 0.0197329 | 0.000383518 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | iid | dirichlet_half | MI | 0 | 0.0170663 | 0.0170663 | 1.41294e-05 | 0.00030539 | 0.0174754 | 0.000377784 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | iid | miller_madow | H0 | 3 | 3.00016 | 0.000158556 | 1.26554e-06 | 1.29068e-06 | 0.00113608 | 0.000113063 | 0.6 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | iid | miller_madow | Hcond | 3 | 3.00022 | 0.000215643 | 1.55335e-05 | 1.558e-05 | 0.00394716 | 0.000396112 | 0.57 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | iid | miller_madow | MI | 0 | -5.78262e-05 | -5.78262e-05 | 1.50722e-05 | 1.50755e-05 | 0.00388272 | 0.000390185 | 0.54 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | iid | plugin | H0 | 3 | 2.99763 | -0.00236616 | 1.26554e-06 | 6.86426e-06 | 0.00261997 | 0.000113063 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | iid | plugin | Hcond | 3 | 2.98001 | -0.0199922 | 1.55335e-05 | 0.000415221 | 0.020377 | 0.000396112 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | iid | plugin | MI | 0 | 0.017624 | 0.017624 | 1.50722e-05 | 0.000325679 | 0.0180466 | 0.000390185 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | dirichlet_half | H0 | 3 | 2.98822 | -0.0117805 | 3.49318e-05 | 0.000173712 | 0.01318 | 0.000594009 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | dirichlet_half | Hcond | 1.7235 | 1.7394 | 0.0159043 | 0.00156545 | 0.00181839 | 0.0426426 | 0.0039765 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | dirichlet_half | MI | 1.2765 | 1.24913 | -0.0273743 | 0.00152298 | 0.00227234 | 0.047669 | 0.0039222 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | miller_madow | H0 | 3 | 2.9907 | -0.00930315 | 3.5215e-05 | 0.000121764 | 0.0110347 | 0.000596411 | 0.02 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | miller_madow | Hcond | 1.7235 | 1.72223 | -0.00126631 | 0.00166619 | 0.00166779 | 0.0408386 | 0.00410246 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | miller_madow | MI | 1.2765 | 1.26845 | -0.0080495 | 0.00162119 | 0.00168599 | 0.0410608 | 0.00404669 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | plugin | H0 | 3 | 2.98817 | -0.0118279 | 3.5215e-05 | 0.000175113 | 0.013233 | 0.000596411 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | plugin | Hcond | 1.7235 | 1.70202 | -0.0214741 | 0.00166619 | 0.00212732 | 0.0461229 | 0.00410246 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | markov | plugin | MI | 1.2765 | 1.28613 | 0.00963235 | 0.00162119 | 0.00171398 | 0.0414002 | 0.00404669 | 0 | 8 | 64 | 0 | 31.25 |
| 2000 | 8 | periodic | dirichlet_half | H0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 31.25 |
| 2000 | 8 | periodic | dirichlet_half | Hcond | 0 | 0.143663 | 0.143663 | 0 | 0.020639 | 0.143663 | 0 | 0 | 8 | 8 | 0 | 31.25 |
| 2000 | 8 | periodic | dirichlet_half | MI | 3 | 2.85634 | -0.143664 | 1.97215e-31 | 0.0206393 | 0.143664 | 4.46326e-17 | 0 | 8 | 8 | 0 | 31.25 |
| 2000 | 8 | periodic | miller_madow | H0 | 3 | 3.00252 | 0.00252472 | 1.97215e-31 | 6.37419e-06 | 0.00252472 | 4.46326e-17 | 1 | 8 | 8 | 0 | 31.25 |
| 2000 | 8 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 31.25 |
| 2000 | 8 | periodic | miller_madow | MI | 3 | 3.00252 | 0.00252471 | 7.88861e-31 | 6.37418e-06 | 0.00252471 | 8.92653e-17 | 1 | 8 | 8 | 0 | 31.25 |
| 2000 | 8 | periodic | plugin | H0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 31.25 |
| 2000 | 8 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 31.25 |
| 2000 | 8 | periodic | plugin | MI | 3 | 3 | -1.26489e-06 | 1.97215e-31 | 1.59994e-12 | 1.26489e-06 | 4.46326e-17 | 0 | 8 | 8 | 0 | 31.25 |
| 2000 | 32 | iid | dirichlet_half | H0 | 5 | 4.9891 | -0.0108998 | 7.66268e-06 | 0.000126469 | 0.0112458 | 0.00027821 | 0 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | iid | dirichlet_half | Hcond | 5 | 4.76813 | -0.231875 | 9.37183e-05 | 0.0538597 | 0.232077 | 0.000972959 | 0 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | iid | dirichlet_half | MI | 0 | 0.22487 | 0.22487 | 9.03727e-05 | 0.0506568 | 0.225071 | 0.000955435 | 0 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | iid | miller_madow | H0 | 5 | 5.0001 | 0.000104937 | 7.91504e-06 | 7.92605e-06 | 0.00281532 | 0.000282754 | 0.56 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | iid | miller_madow | Hcond | 5 | 4.89218 | -0.107821 | 0.00043637 | 0.0120618 | 0.109826 | 0.00209947 | 0 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | iid | miller_madow | MI | 0 | 0.107932 | 0.107932 | 0.000421583 | 0.012071 | 0.109868 | 0.00206359 | 0 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | iid | plugin | H0 | 5 | 4.98892 | -0.0110759 | 7.91504e-06 | 0.000130592 | 0.0114277 | 0.000282754 | 0 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | iid | plugin | Hcond | 5 | 4.58704 | -0.41296 | 0.00031486 | 0.17085 | 0.413341 | 0.00178337 | 0 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | iid | plugin | MI | 0 | 0.401884 | 0.401884 | 0.000303902 | 0.161815 | 0.402262 | 0.00175206 | 0 | 32 | 877.6 | 0 | 1.95312 |
| 2000 | 32 | markov | dirichlet_half | H0 | 5 | 4.94043 | -0.0595707 | 0.000263279 | 0.00381195 | 0.061741 | 0.00163076 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | markov | dirichlet_half | Hcond | 2.36755 | 3.00165 | 0.634103 | 0.00182814 | 0.403914 | 0.635543 | 0.00429721 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | markov | dirichlet_half | MI | 2.63245 | 1.96017 | -0.672276 | 0.00164947 | 0.453604 | 0.673501 | 0.00408183 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | markov | miller_madow | H0 | 5 | 4.95063 | -0.0493673 | 0.000272065 | 0.0027092 | 0.05205 | 0.00165775 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | markov | miller_madow | Hcond | 2.36755 | 2.15012 | -0.21743 | 0.00444869 | 0.0517244 | 0.22743 | 0.00670345 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | markov | miller_madow | MI | 2.63245 | 2.80043 | 0.167979 | 0.0041203 | 0.0323373 | 0.179826 | 0.00645129 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | markov | plugin | H0 | 5 | 4.93945 | -0.0605482 | 0.000272065 | 0.00393815 | 0.0627547 | 0.00165775 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | markov | plugin | Hcond | 2.36755 | 1.98792 | -0.37963 | 0.00389484 | 0.148014 | 0.384726 | 0.0062723 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | markov | plugin | MI | 2.63245 | 2.95144 | 0.318993 | 0.00360748 | 0.105364 | 0.324598 | 0.00603649 | 0 | 32 | 481.49 | 0 | 1.95312 |
| 2000 | 32 | periodic | dirichlet_half | H0 | 5 | 4.99995 | -4.54368e-05 | 7.88861e-31 | 2.06451e-09 | 4.54368e-05 | 8.92653e-17 | 0 | 32 | 32 | 0 | 1.95312 |
| 2000 | 32 | periodic | dirichlet_half | Hcond | 0 | 1.69556 | 1.69556 | 7.88861e-31 | 2.87493 | 1.69556 | 8.92653e-17 | 0 | 32 | 32 | 0 | 1.95312 |
| 2000 | 32 | periodic | dirichlet_half | MI | 5 | 3.30441 | -1.69559 | 1.97215e-31 | 2.87503 | 1.69559 | 4.46326e-17 | 0 | 32 | 32 | 0 | 1.95312 |
| 2000 | 32 | periodic | miller_madow | H0 | 5 | 5.01113 | 0.0111347 | 3.15544e-30 | 0.000123982 | 0.0111347 | 1.78531e-16 | 1 | 32 | 32 | 0 | 1.95312 |
| 2000 | 32 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 32 | 0 | 1.95312 |
| 2000 | 32 | periodic | miller_madow | MI | 5 | 5.01114 | 0.0111405 | 0 | 0.00012411 | 0.0111405 | 0 | 1 | 32 | 32 | 0 | 1.95312 |
| 2000 | 32 | periodic | plugin | H0 | 5 | 4.99995 | -4.61667e-05 | 7.88861e-31 | 2.13137e-09 | 4.61667e-05 | 8.92653e-17 | 0 | 32 | 32 | 0 | 1.95312 |
| 2000 | 32 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 32 | 0 | 1.95312 |
| 2000 | 32 | periodic | plugin | MI | 5 | 4.99995 | -4.60171e-05 | 0 | 2.11757e-09 | 4.60171e-05 | 0 | 0 | 32 | 32 | 0 | 1.95312 |
| 10000 | 2 | iid | dirichlet_half | H0 | 1 | 0.999935 | -6.54636e-05 | 7.95018e-09 | 1.22357e-08 | 0.000110615 | 8.9613e-06 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | iid | dirichlet_half | Hcond | 1 | 0.999865 | -0.000134884 | 1.41348e-08 | 3.23284e-08 | 0.000179801 | 1.19489e-05 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | iid | dirichlet_half | MI | 0 | 6.95664e-05 | 6.95664e-05 | 8.58301e-09 | 1.34225e-08 | 0.000115855 | 9.31113e-06 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | iid | miller_madow | H0 | 1 | 1.00001 | 6.65809e-06 | 7.95336e-09 | 7.99769e-09 | 8.94298e-05 | 8.96309e-06 | 0.65 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | iid | miller_madow | Hcond | 1 | 1.00001 | 9.34599e-06 | 1.41461e-08 | 1.42334e-08 | 0.000119304 | 1.19537e-05 | 0.65 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | iid | miller_madow | MI | 0 | -2.54774e-06 | -2.54774e-06 | 8.58989e-09 | 8.59638e-09 | 9.27166e-05 | 9.31485e-06 | 0.69 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | iid | plugin | H0 | 1 | 0.999935 | -6.54767e-05 | 7.95336e-09 | 1.22406e-08 | 0.000110637 | 8.96309e-06 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | iid | plugin | Hcond | 1 | 0.999865 | -0.000134938 | 1.41461e-08 | 3.23543e-08 | 0.000179873 | 1.19537e-05 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | iid | plugin | MI | 0 | 6.95942e-05 | 6.95942e-05 | 8.58989e-09 | 1.34332e-08 | 0.000115902 | 9.31485e-06 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | dirichlet_half | H0 | 1 | 0.999856 | -0.000144476 | 2.78283e-08 | 4.87017e-08 | 0.000220685 | 1.67659e-05 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | dirichlet_half | Hcond | 0.881291 | 0.880779 | -0.000512343 | 3.73689e-05 | 3.76314e-05 | 0.00613444 | 0.000614381 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | dirichlet_half | MI | 0.118709 | 0.119077 | 0.00036836 | 3.75522e-05 | 3.76879e-05 | 0.00613905 | 0.000615886 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | miller_madow | H0 | 1 | 0.999928 | -7.23705e-05 | 2.78394e-08 | 3.30769e-08 | 0.000181871 | 1.67692e-05 | 0.48 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | miller_madow | Hcond | 0.881291 | 0.880874 | -0.000417174 | 3.74007e-05 | 3.75747e-05 | 0.00612982 | 0.000614642 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | miller_madow | MI | 0.118709 | 0.119054 | 0.000345275 | 3.75842e-05 | 3.77034e-05 | 0.00614031 | 0.000616148 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | plugin | H0 | 1 | 0.999855 | -0.000144505 | 2.78394e-08 | 4.87212e-08 | 0.000220729 | 1.67692e-05 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | plugin | Hcond | 0.881291 | 0.880729 | -0.000561458 | 3.74007e-05 | 3.77159e-05 | 0.00614133 | 0.000614642 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | markov | plugin | MI | 0.118709 | 0.119127 | 0.000417417 | 3.75842e-05 | 3.77584e-05 | 0.00614479 | 0.000616148 | 0 | 2 | 4 | 0 | 2500 |
| 10000 | 2 | periodic | dirichlet_half | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 2500 |
| 10000 | 2 | periodic | dirichlet_half | Hcond | 0 | 0.0014729 | 0.0014729 | 4.70198e-38 | 2.16944e-06 | 0.0014729 | 2.17933e-20 | 0 | 2 | 2 | 0 | 2500 |
| 10000 | 2 | periodic | dirichlet_half | MI | 1 | 0.998527 | -0.00147291 | 1.2326e-32 | 2.16946e-06 | 0.00147291 | 1.11582e-17 | 0 | 2 | 2 | 0 | 2500 |
| 10000 | 2 | periodic | miller_madow | H0 | 1 | 1.00007 | 7.21348e-05 | 4.93038e-32 | 5.20342e-09 | 7.21348e-05 | 2.23163e-17 | 1 | 2 | 2 | 0 | 2500 |
| 10000 | 2 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 2500 |
| 10000 | 2 | periodic | miller_madow | MI | 1 | 1.00007 | 7.21348e-05 | 4.93038e-32 | 5.20342e-09 | 7.21348e-05 | 2.23163e-17 | 1 | 2 | 2 | 0 | 2500 |
| 10000 | 2 | periodic | plugin | H0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 2500 |
| 10000 | 2 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 2500 |
| 10000 | 2 | periodic | plugin | MI | 1 | 1 | -7.21492e-09 | 1.97215e-31 | 5.2055e-17 | 7.21492e-09 | 4.46326e-17 | 0 | 2 | 2 | 0 | 2500 |
| 10000 | 4 | iid | dirichlet_half | H0 | 2 | 1.99979 | -0.000208709 | 2.06548e-08 | 6.42141e-08 | 0.000253405 | 1.44442e-05 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | iid | dirichlet_half | Hcond | 2 | 1.99913 | -0.000874397 | 1.28371e-07 | 8.92942e-07 | 0.000944956 | 3.60095e-05 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | iid | dirichlet_half | MI | 0 | 0.000666029 | 0.000666029 | 1.09614e-07 | 5.53208e-07 | 0.00074378 | 3.32748e-05 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | iid | miller_madow | H0 | 2 | 2.00001 | 7.61213e-06 | 2.06713e-08 | 2.07292e-08 | 0.000143977 | 1.44499e-05 | 0.59 | 4 | 16 | 0 | 625 |
| 10000 | 4 | iid | miller_madow | Hcond | 2 | 1.99999 | -1.00948e-05 | 1.28784e-07 | 1.28886e-07 | 0.000359007 | 3.60673e-05 | 0.49 | 4 | 16 | 0 | 625 |
| 10000 | 4 | iid | miller_madow | MI | 0 | 1.78187e-05 | 1.78187e-05 | 1.09966e-07 | 1.10284e-07 | 0.00033209 | 3.33282e-05 | 0.5 | 4 | 16 | 0 | 625 |
| 10000 | 4 | iid | plugin | H0 | 2 | 1.99979 | -0.000208792 | 2.06713e-08 | 6.42655e-08 | 0.000253506 | 1.44499e-05 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | iid | plugin | Hcond | 2 | 1.99912 | -0.000875798 | 1.28784e-07 | 8.95807e-07 | 0.000946471 | 3.60673e-05 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | iid | plugin | MI | 0 | 0.000667096 | 0.000667096 | 1.09966e-07 | 5.54984e-07 | 0.000744972 | 3.33282e-05 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | dirichlet_half | H0 | 2 | 1.99917 | -0.000829303 | 4.72829e-07 | 1.16057e-06 | 0.0010773 | 6.9109e-05 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | dirichlet_half | Hcond | 1.35678 | 1.35815 | 0.00137286 | 0.000181582 | 0.000183467 | 0.013545 | 0.00135431 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | dirichlet_half | MI | 0.64322 | 0.641019 | -0.00220156 | 0.000179312 | 0.000184158 | 0.0135705 | 0.00134582 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | miller_madow | H0 | 2 | 1.99939 | -0.000613231 | 4.73208e-07 | 8.49261e-07 | 0.000921553 | 6.91367e-05 | 0.16 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | miller_madow | Hcond | 1.35678 | 1.35801 | 0.00122935 | 0.000182192 | 0.000183703 | 0.0135537 | 0.00135658 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | miller_madow | MI | 0.64322 | 0.641377 | -0.00184296 | 0.000179914 | 0.000183311 | 0.0135392 | 0.00134808 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | plugin | H0 | 2 | 1.99917 | -0.000829635 | 4.73208e-07 | 1.1615e-06 | 0.00107773 | 6.91367e-05 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | plugin | Hcond | 1.35678 | 1.35714 | 0.000363647 | 0.000182192 | 0.000182324 | 0.0135027 | 0.00135658 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | markov | plugin | MI | 0.64322 | 0.642027 | -0.00119368 | 0.000179914 | 0.000181339 | 0.0134662 | 0.00134808 | 0 | 4 | 16 | 0 | 625 |
| 10000 | 4 | periodic | dirichlet_half | H0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 625 |
| 10000 | 4 | periodic | dirichlet_half | Hcond | 0 | 0.00823283 | 0.00823283 | 3.96543e-32 | 6.77795e-05 | 0.00823283 | 2.00137e-17 | 0 | 4 | 4 | 0 | 625 |
| 10000 | 4 | periodic | dirichlet_half | MI | 2 | 1.99177 | -0.00823285 | 2.05597e-31 | 6.77798e-05 | 0.00823285 | 4.55712e-17 | 0 | 4 | 4 | 0 | 625 |
| 10000 | 4 | periodic | miller_madow | H0 | 2 | 2.00022 | 0.000216404 | 1.97215e-31 | 4.68308e-08 | 0.000216404 | 4.46326e-17 | 1 | 4 | 4 | 0 | 625 |
| 10000 | 4 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 625 |
| 10000 | 4 | periodic | miller_madow | MI | 2 | 2.00022 | 0.000216404 | 3.21461e-31 | 4.68308e-08 | 0.000216404 | 5.69831e-17 | 1 | 4 | 4 | 0 | 625 |
| 10000 | 4 | periodic | plugin | H0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 625 |
| 10000 | 4 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 0 | 625 |
| 10000 | 4 | periodic | plugin | MI | 2 | 2 | -2.16462e-08 | 2.5638e-32 | 4.68558e-16 | 2.16462e-08 | 1.60925e-17 | 0 | 4 | 4 | 0 | 625 |
| 10000 | 8 | iid | dirichlet_half | H0 | 3 | 2.9995 | -0.000498123 | 7.93209e-08 | 3.27447e-07 | 0.00057223 | 2.83059e-05 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | iid | dirichlet_half | Hcond | 3 | 2.99596 | -0.00403572 | 5.19067e-07 | 1.68061e-05 | 0.00409952 | 7.24092e-05 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | iid | dirichlet_half | MI | 0 | 0.00354003 | 0.00354003 | 3.9611e-07 | 1.29279e-05 | 0.00359554 | 6.32544e-05 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | iid | miller_madow | H0 | 3 | 3.00001 | 6.42157e-06 | 7.94481e-08 | 7.94893e-08 | 0.000281938 | 2.83285e-05 | 0.59 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | iid | miller_madow | Hcond | 3 | 2.99998 | -2.17261e-05 | 5.25796e-07 | 5.26268e-07 | 0.000725443 | 7.28771e-05 | 0.48 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | iid | miller_madow | MI | 0 | 2.7853e-05 | 2.7853e-05 | 4.01252e-07 | 4.02028e-07 | 0.000634057 | 6.36636e-05 | 0.46 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | iid | plugin | H0 | 3 | 2.9995 | -0.000498522 | 7.94481e-08 | 3.27972e-07 | 0.000572688 | 2.83285e-05 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | iid | plugin | Hcond | 3 | 2.99594 | -0.00406168 | 5.25796e-07 | 1.7023e-05 | 0.00412589 | 7.28771e-05 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | iid | plugin | MI | 0 | 0.00356281 | 0.00356281 | 4.01252e-07 | 1.30949e-05 | 0.00361868 | 6.36636e-05 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | dirichlet_half | H0 | 3 | 2.99768 | -0.0023193 | 1.35486e-06 | 6.734e-06 | 0.002595 | 0.000116985 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | dirichlet_half | Hcond | 1.7235 | 1.72871 | 0.00521354 | 0.000396556 | 0.000423737 | 0.0205849 | 0.0020014 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | dirichlet_half | MI | 1.2765 | 1.26898 | -0.00751962 | 0.000392798 | 0.000449343 | 0.0211977 | 0.0019919 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | miller_madow | H0 | 3 | 2.99818 | -0.00181621 | 1.35703e-06 | 4.65565e-06 | 0.0021577 | 0.000117078 | 0.02 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | miller_madow | Hcond | 1.7235 | 1.72534 | 0.00184196 | 0.000401583 | 0.000404976 | 0.020124 | 0.00201405 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | miller_madow | MI | 1.2765 | 1.27284 | -0.00365784 | 0.000397782 | 0.000411162 | 0.0202771 | 0.0020045 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | plugin | H0 | 3 | 2.99768 | -0.00232115 | 1.35703e-06 | 6.74479e-06 | 0.00259707 | 0.000117078 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | plugin | Hcond | 1.7235 | 1.7213 | -0.00219799 | 0.000401583 | 0.000406414 | 0.0201597 | 0.00201405 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | markov | plugin | MI | 1.2765 | 1.27638 | -0.000122888 | 0.000397782 | 0.000397797 | 0.0199449 | 0.0020045 | 0 | 8 | 64 | 0 | 156.25 |
| 10000 | 8 | periodic | dirichlet_half | H0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 156.25 |
| 10000 | 8 | periodic | dirichlet_half | Hcond | 0 | 0.0355418 | 0.0355418 | 4.81482e-35 | 0.00126322 | 0.0355418 | 6.97385e-19 | 0 | 8 | 8 | 0 | 156.25 |
| 10000 | 8 | periodic | dirichlet_half | MI | 3 | 2.96446 | -0.0355419 | 7.88861e-31 | 0.00126322 | 0.0355419 | 8.92653e-17 | 0 | 8 | 8 | 0 | 156.25 |
| 10000 | 8 | periodic | miller_madow | H0 | 3 | 3.0005 | 0.000504943 | 7.88861e-31 | 2.54968e-07 | 0.000504943 | 8.92653e-17 | 1 | 8 | 8 | 0 | 156.25 |
| 10000 | 8 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 156.25 |
| 10000 | 8 | periodic | miller_madow | MI | 3 | 3.0005 | 0.000504943 | 1.97215e-31 | 2.54968e-07 | 0.000504943 | 4.46326e-17 | 1 | 8 | 8 | 0 | 156.25 |
| 10000 | 8 | periodic | plugin | H0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 156.25 |
| 10000 | 8 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 0 | 156.25 |
| 10000 | 8 | periodic | plugin | MI | 3 | 3 | -5.05145e-08 | 0 | 2.55172e-15 | 5.05145e-08 | 0 | 0 | 8 | 8 | 0 | 156.25 |
| 10000 | 32 | iid | dirichlet_half | H0 | 5 | 4.99774 | -0.00226302 | 4.12844e-07 | 5.53409e-06 | 0.00235246 | 6.45766e-05 | 0 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | iid | dirichlet_half | Hcond | 5 | 4.93342 | -0.0665849 | 9.14629e-06 | 0.0044427 | 0.0666536 | 0.000303952 | 0 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | iid | dirichlet_half | MI | 0 | 0.0645312 | 0.0645312 | 8.69527e-06 | 0.00417297 | 0.0645985 | 0.000296363 | 0 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | iid | miller_madow | H0 | 5 | 4.99997 | -3.40956e-05 | 4.15498e-07 | 4.1666e-07 | 0.000645492 | 6.47838e-05 | 0.54 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | iid | miller_madow | Hcond | 5 | 4.99768 | -0.00231934 | 1.13465e-05 | 1.67259e-05 | 0.00408973 | 0.000338543 | 0.23 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | iid | miller_madow | MI | 0 | 0.00228605 | 0.00228605 | 1.079e-05 | 1.6016e-05 | 0.004002 | 0.000330135 | 0.25 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | iid | plugin | H0 | 5 | 4.99773 | -0.00227027 | 4.15498e-07 | 5.56964e-06 | 0.00236001 | 6.47838e-05 | 0 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | iid | plugin | Hcond | 5 | 4.92612 | -0.0738827 | 1.13371e-05 | 0.00546999 | 0.0739594 | 0.000338403 | 0 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | iid | plugin | MI | 0 | 0.071613 | 0.071613 | 1.07786e-05 | 0.00513921 | 0.0716883 | 0.000329962 | 0 | 32 | 1023.98 | 0 | 9.76562 |
| 10000 | 32 | markov | dirichlet_half | H0 | 5 | 4.98738 | -0.012624 | 1.13426e-05 | 0.000170707 | 0.0130655 | 0.000338484 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | markov | dirichlet_half | Hcond | 2.36755 | 2.49998 | 0.132435 | 0.000834431 | 0.0183735 | 0.135549 | 0.0029032 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | markov | dirichlet_half | MI | 2.63245 | 2.48856 | -0.143892 | 0.00084948 | 0.0215542 | 0.146814 | 0.00292927 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | markov | miller_madow | H0 | 5 | 4.98957 | -0.0104284 | 1.14162e-05 | 0.000120168 | 0.0109621 | 0.000339581 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | markov | miller_madow | Hcond | 2.36755 | 2.35215 | -0.0153978 | 0.00103092 | 0.00126802 | 0.0356092 | 0.00322697 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | markov | miller_madow | MI | 2.63245 | 2.63742 | 0.00496812 | 0.00104945 | 0.00107413 | 0.0327739 | 0.00325584 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | markov | plugin | H0 | 5 | 4.98734 | -0.0126646 | 1.14162e-05 | 0.000171809 | 0.0131076 | 0.000339581 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | markov | plugin | Hcond | 2.36755 | 2.28417 | -0.0833844 | 0.00101661 | 0.00796957 | 0.0892724 | 0.00320449 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | markov | plugin | MI | 2.63245 | 2.70317 | 0.0707183 | 0.00103539 | 0.00603647 | 0.0776947 | 0.00323396 | 0 | 32 | 974.4 | 0 | 9.76562 |
| 10000 | 32 | periodic | dirichlet_half | H0 | 5 | 5 | -1.84076e-06 | 3.10811e-30 | 3.38838e-12 | 1.84076e-06 | 1.77187e-16 | 0 | 32 | 32 | 0 | 9.76562 |
| 10000 | 32 | periodic | dirichlet_half | Hcond | 0 | 0.508114 | 0.508114 | 6.55741e-32 | 0.25818 | 0.508114 | 2.57364e-17 | 0 | 32 | 32 | 0 | 9.76562 |
| 10000 | 32 | periodic | dirichlet_half | MI | 5 | 4.49188 | -0.508116 | 7.17863e-31 | 0.258182 | 0.508116 | 8.51537e-17 | 0 | 32 | 32 | 0 | 9.76562 |
| 10000 | 32 | periodic | miller_madow | H0 | 5 | 5.00223 | 0.00223433 | 7.88861e-31 | 4.99223e-06 | 0.00223433 | 8.92653e-17 | 1 | 32 | 32 | 0 | 9.76562 |
| 10000 | 32 | periodic | miller_madow | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 32 | 0 | 9.76562 |
| 10000 | 32 | periodic | miller_madow | MI | 5 | 5.00223 | 0.00223456 | 7.88861e-31 | 4.99326e-06 | 0.00223456 | 8.92653e-17 | 1 | 32 | 32 | 0 | 9.76562 |
| 10000 | 32 | periodic | plugin | H0 | 5 | 5 | -1.84665e-06 | 0 | 3.41012e-12 | 1.84665e-06 | 0 | 0 | 32 | 32 | 0 | 9.76562 |
| 10000 | 32 | periodic | plugin | Hcond | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 32 | 0 | 9.76562 |
| 10000 | 32 | periodic | plugin | MI | 5 | 5 | -1.83968e-06 | 7.88861e-31 | 3.38443e-12 | 1.83968e-06 | 8.92653e-17 | 0 | 32 | 32 | 0 | 9.76562 |

## 6. Permutações dos 48 textos originais (Hcond plug-in, alternativa inferior)

Hcond médio observado = 0.13972; médio permutado = 0.180377; p nominal ≤ 0,05: 5/48; Bonferroni ≤ 0,05: 0/48; Holm ≤ 0,05: 0/48. O teste explora a ordem condicionada ao histograma, não semântica nem compreensão do modelo; prompts curtos não permitem generalizar sobre linguagem.

| id | family | language | style | N | K | H0 | Hcond_original | Hcond_perm_mean | Hcond_perm_sd | delta | p_lower | p_bonferroni | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01_PT_concise | F01 | PT | concise | 21 | 21 | 4.39232 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F01_PT_detailed | F01 | PT | detailed | 44 | 39 | 5.215 | 0.203602 | 0.238175 | 0.0228837 | 0.0345728 | 0.223776 | 1 | 1 |
| F01_EN_concise | F01 | EN | concise | 15 | 15 | 3.90689 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F01_EN_detailed | F01 | EN | detailed | 31 | 26 | 4.63162 | 0.266667 | 0.308933 | 0.0330851 | 0.0422667 | 0.35964 | 1 | 1 |
| F02_PT_concise | F02 | PT | concise | 26 | 24 | 4.54659 | 0.08 | 0.14688 | 0.0298522 | 0.06688 | 0.163836 | 1 | 1 |
| F02_PT_detailed | F02 | PT | detailed | 44 | 38 | 5.16955 | 0.232558 | 0.280001 | 0.0247476 | 0.0474429 | 0.0779221 | 1 | 1 |
| F02_EN_concise | F02 | EN | concise | 19 | 17 | 4.0374 | 0.111111 | 0.197222 | 0.0464213 | 0.0861111 | 0.225774 | 1 | 1 |
| F02_EN_detailed | F02 | EN | detailed | 30 | 26 | 4.61506 | 0.206897 | 0.281455 | 0.0352233 | 0.0745584 | 0.0929071 | 1 | 1 |
| F03_PT_concise | F03 | PT | concise | 24 | 22 | 4.4183 | 0.0869565 | 0.15887 | 0.0329075 | 0.071913 | 0.173826 | 1 | 1 |
| F03_PT_detailed | F03 | PT | detailed | 38 | 33 | 4.9649 | 0.182565 | 0.272828 | 0.0293064 | 0.0902637 | 0.010989 | 0.527473 | 0.516484 |
| F03_EN_concise | F03 | EN | concise | 18 | 15 | 3.83659 | 0.117647 | 0.308824 | 0.0581871 | 0.191176 | 0.00599401 | 0.287712 | 0.287712 |
| F03_EN_detailed | F03 | EN | detailed | 27 | 22 | 4.38452 | 0.230769 | 0.353538 | 0.0407812 | 0.122769 | 0.018981 | 0.911089 | 0.873127 |
| F04_PT_concise | F04 | PT | concise | 24 | 22 | 4.4183 | 0.0869565 | 0.158522 | 0.0332052 | 0.0715652 | 0.177822 | 1 | 1 |
| F04_PT_detailed | F04 | PT | detailed | 40 | 37 | 5.15306 | 0.173202 | 0.165951 | 0.0202906 | -0.00725136 | 1 | 1 | 1 |
| F04_EN_concise | F04 | EN | concise | 17 | 15 | 3.85217 | 0.125 | 0.219 | 0.0548704 | 0.094 | 0.245754 | 1 | 1 |
| F04_EN_detailed | F04 | EN | detailed | 29 | 26 | 4.62505 | 0.241246 | 0.224307 | 0.0353792 | -0.0169387 | 1 | 1 | 1 |
| F05_PT_concise | F05 | PT | concise | 12 | 12 | 3.58496 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F05_PT_detailed | F05 | PT | detailed | 32 | 29 | 4.78891 | 0.2179 | 0.203285 | 0.0313012 | -0.0146141 | 1 | 1 | 1 |
| F05_EN_concise | F05 | EN | concise | 9 | 9 | 3.16993 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F05_EN_detailed | F05 | EN | detailed | 22 | 20 | 4.2433 | 0.226423 | 0.204005 | 0.0488814 | -0.0224182 | 1 | 1 | 1 |
| F06_PT_concise | F06 | PT | concise | 16 | 15 | 3.875 | 0.133333 | 0.114267 | 0.0466997 | -0.0190667 | 1 | 1 | 1 |
| F06_PT_detailed | F06 | PT | detailed | 37 | 30 | 4.83107 | 0.277778 | 0.364944 | 0.0300992 | 0.0871667 | 0.024975 | 1 | 1 |
| F06_EN_concise | F06 | EN | concise | 16 | 15 | 3.875 | 0.133333 | 0.116133 | 0.0447157 | -0.0172 | 1 | 1 | 1 |
| F06_EN_detailed | F06 | EN | detailed | 26 | 20 | 4.2389 | 0.4 | 0.43648 | 0.0455641 | 0.03648 | 0.506494 | 1 | 1 |
| F07_PT_concise | F07 | PT | concise | 25 | 22 | 4.37366 | 0.19812 | 0.258448 | 0.0434989 | 0.0603277 | 0.225774 | 1 | 1 |
| F07_PT_detailed | F07 | PT | detailed | 35 | 33 | 5.015 | 0.117647 | 0.110412 | 0.0193295 | -0.00723529 | 1 | 1 | 1 |
| F07_EN_concise | F07 | EN | concise | 20 | 15 | 3.78418 | 0.35552 | 0.492675 | 0.070752 | 0.137154 | 0.0679321 | 1 | 1 |
| F07_EN_detailed | F07 | EN | detailed | 24 | 20 | 4.22018 | 0.380647 | 0.346067 | 0.0506522 | -0.0345801 | 1 | 1 | 1 |
| F08_PT_concise | F08 | PT | concise | 31 | 30 | 4.88968 | 0.0666667 | 0.0624667 | 0.0162056 | -0.0042 | 1 | 1 | 1 |
| F08_PT_detailed | F08 | PT | detailed | 42 | 40 | 5.29708 | 0.097561 | 0.0929268 | 0.0143103 | -0.00463415 | 1 | 1 | 1 |
| F08_EN_concise | F08 | EN | concise | 24 | 23 | 4.50163 | 0.0869565 | 0.0796522 | 0.0241327 | -0.00730435 | 1 | 1 | 1 |
| F08_EN_detailed | F08 | EN | detailed | 29 | 27 | 4.72005 | 0.142857 | 0.131214 | 0.0265892 | -0.0116429 | 1 | 1 | 1 |
| F09_PT_concise | F09 | PT | concise | 21 | 18 | 4.1066 | 0.2 | 0.2683 | 0.0478267 | 0.0683 | 0.311688 | 1 | 1 |
| F09_PT_detailed | F09 | PT | detailed | 45 | 38 | 5.16397 | 0.244429 | 0.318717 | 0.0255365 | 0.0742879 | 0.020979 | 1 | 0.944056 |
| F09_EN_concise | F09 | EN | concise | 17 | 14 | 3.73452 | 0.25 | 0.323375 | 0.0655155 | 0.073375 | 0.397602 | 1 | 1 |
| F09_EN_detailed | F09 | EN | detailed | 29 | 21 | 4.2542 | 0.482492 | 0.571937 | 0.0524708 | 0.0894448 | 0.0979021 | 1 | 1 |
| F10_PT_concise | F10 | PT | concise | 14 | 14 | 3.80735 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F10_PT_detailed | F10 | PT | detailed | 30 | 28 | 4.77356 | 0.137931 | 0.128207 | 0.0242109 | -0.00972414 | 1 | 1 | 1 |
| F10_EN_concise | F10 | EN | concise | 8 | 8 | 3 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F10_EN_detailed | F10 | EN | detailed | 18 | 18 | 4.16993 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F11_PT_concise | F11 | PT | concise | 18 | 17 | 4.05881 | 0 | 0.104588 | 0.0369752 | 0.104588 | 0.111888 | 1 | 1 |
| F11_PT_detailed | F11 | PT | detailed | 38 | 36 | 5.14266 | 0.0540541 | 0.102 | 0.0172917 | 0.0479459 | 0.112887 | 1 | 1 |
| F11_EN_concise | F11 | EN | concise | 13 | 12 | 3.54659 | 0 | 0.142167 | 0.0590472 | 0.142167 | 0.147852 | 1 | 1 |
| F11_EN_detailed | F11 | EN | detailed | 22 | 20 | 4.27761 | 0.0952381 | 0.169714 | 0.0400286 | 0.0744762 | 0.215784 | 1 | 1 |
| F12_PT_concise | F12 | PT | concise | 17 | 17 | 4.08746 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F12_PT_detailed | F12 | PT | detailed | 33 | 31 | 4.92318 | 0.0625 | 0.118063 | 0.0198411 | 0.0555625 | 0.110889 | 1 | 1 |
| F12_EN_concise | F12 | EN | concise | 11 | 11 | 3.45943 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| F12_EN_detailed | F12 | EN | detailed | 23 | 22 | 4.43661 | 0 | 0.0835455 | 0.0248156 | 0.0835455 | 0.0819181 | 1 | 1 |

# Parte B — Inferência real do Qwen

## 7. Revisão dos alvos e elegibilidade

Denominador primário congelado: F01 (ambígua) e F11 (confirmação) fora; demais famílias elegíveis, incluindo F10. A família F10 concise é condicional sem premissa (parecer §2) e entra apenas na análise de **sensibilidade** abaixo, decidida antes da campanha; nenhum caso desfavorável é removido do conjunto primário.

## 8. Geração gulosa e pontuação da referência

Conjunto primário e sensibilidade (MAT-06.2: `sem_p_demonstrated` = c/n; intervalo lógico [c/n, (c+d)/n], não IC; `sem_p_cond` = c/(c+e) exclui ND e pode sofrer seleção; sucesso estrito sobre todos os elegíveis, ND como não demonstrado):

| conjunto | planned | completed | eligible | EOS | truncated | semantic_known | semantic_correct | semantic_ND | format_ok | strict_success | normalized_success | strict_rate_lower_bound | strict_rate_known | sem_p_demonstrated | sem_p_upper | sem_p_cond | mean_prompt | mean_output | mean_total | mean_CE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| primário (congelado) | 84 | 84 | 76 | 60 | 24 | 53 | 48 | 23 | 42 | 40 | 48 | 0.526316 | 0.754717 | 0.631579 | 0.934211 | 0.90566 | 57.7024 | 18.131 | 75.8333 | 2.84034 |
| sensibilidade: sem F10 concise | 82 | 82 | 74 | 58 | 24 | 52 | 47 | 22 | 41 | 39 | 47 | 0.527027 | 0.75 | 0.635135 | 0.932432 | 0.903846 | 58.1341 | 18.1707 | 76.3049 | 2.78072 |

Por fonte × idioma × estilo:

| source | language | style | planned | completed | eligible | EOS | truncated | semantic_known | semantic_correct | semantic_ND | format_ok | strict_success | normalized_success | strict_rate_lower_bound | strict_rate_known | sem_p_demonstrated | sem_p_upper | sem_p_cond | mean_prompt | mean_output | mean_total | mean_CE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| corrected | EN | concise | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | ND | 0 | 1 | ND | 50 | 48 | 98 | 1.25593 |
| corrected | EN | detailed | 1 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 69 | 4 | 73 | 0.0963881 |
| corrected | PT | concise | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | ND | 0 | 1 | ND | 58 | 48 | 106 | 7.30818 |
| corrected | PT | detailed | 1 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 84 | 4 | 88 | 0.268652 |
| factorial | EN | concise | 8 | 8 | 8 | 8 | 0 | 7 | 7 | 1 | 7 | 7 | 7 | 0.875 | 1 | 0.875 | 1 | 1 | 51.125 | 4.125 | 55.25 | 0.47837 |
| factorial | EN | detailed | 8 | 8 | 8 | 5 | 3 | 5 | 4 | 3 | 5 | 4 | 4 | 0.5 | 0.8 | 0.5 | 0.875 | 0.8 | 62.875 | 20.625 | 83.5 | 1.35341 |
| factorial | PT | concise | 8 | 8 | 8 | 8 | 0 | 7 | 5 | 1 | 6 | 5 | 5 | 0.625 | 0.714286 | 0.625 | 0.75 | 0.714286 | 59.375 | 6 | 65.375 | 0.866579 |
| factorial | PT | detailed | 8 | 8 | 8 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 0.5 | 1 | 0.5 | 1 | 1 | 75.375 | 25.75 | 101.125 | 2.88982 |
| original | EN | concise | 12 | 12 | 10 | 9 | 3 | 7 | 7 | 3 | 5 | 5 | 7 | 0.5 | 0.714286 | 0.7 | 1 | 1 | 44.5833 | 18.8333 | 63.4167 | 4.19874 |
| original | EN | detailed | 12 | 12 | 10 | 7 | 5 | 6 | 5 | 4 | 3 | 3 | 5 | 0.3 | 0.5 | 0.5 | 0.9 | 0.833333 | 54.8333 | 24.4167 | 79.25 | 3.47683 |
| original | PT | concise | 12 | 12 | 10 | 9 | 3 | 8 | 8 | 2 | 6 | 6 | 8 | 0.6 | 0.75 | 0.8 | 1 | 1 | 49.75 | 16.4167 | 66.1667 | 3.47222 |
| original | PT | detailed | 12 | 12 | 10 | 8 | 4 | 7 | 6 | 3 | 4 | 4 | 6 | 0.4 | 0.571429 | 0.6 | 0.9 | 0.857143 | 67.1667 | 20.9167 | 88.0833 | 4.26502 |

Por família:

| family | planned | completed | eligible | EOS | truncated | semantic_known | semantic_correct | semantic_ND | format_ok | strict_success | normalized_success | strict_rate_lower_bound | strict_rate_known | sem_p_demonstrated | sem_p_upper | sem_p_cond | mean_prompt | mean_output | mean_total | mean_CE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01 | 4 | 4 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | ND | ND | ND | ND | ND | 56.75 | 48 | 104.75 | 8.63712 |
| F01C | 4 | 4 | 4 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0.5 | 1 | 0.5 | 1 | 1 | 65.25 | 26 | 91.25 | 2.23229 |
| F02 | 12 | 12 | 12 | 12 | 0 | 12 | 12 | 0 | 12 | 12 | 12 | 1 | 1 | 1 | 1 | 1 | 66.0833 | 4 | 70.0833 | 0.014298 |
| F03 | 12 | 12 | 12 | 12 | 0 | 12 | 12 | 0 | 12 | 12 | 12 | 1 | 1 | 1 | 1 | 1 | 60.0833 | 3 | 63.0833 | 0.231318 |
| F04 | 4 | 4 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | 4 | 0 | 0 | 1 | 1 | 1 | 56.5 | 13.5 | 70 | 0.536142 |
| F05 | 4 | 4 | 4 | 3 | 1 | 3 | 3 | 1 | 3 | 3 | 3 | 0.75 | 1 | 0.75 | 1 | 1 | 47.75 | 15 | 62.75 | 0.580924 |
| F06 | 4 | 4 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | 4 | 0 | 0 | 1 | 1 | 1 | 52.75 | 14 | 66.75 | 1.89274 |
| F07 | 12 | 12 | 12 | 6 | 6 | 6 | 5 | 6 | 6 | 5 | 5 | 0.416667 | 0.833333 | 0.416667 | 0.916667 | 0.833333 | 56 | 25.0833 | 81.0833 | 4.17181 |
| F08 | 12 | 12 | 12 | 7 | 5 | 5 | 3 | 7 | 4 | 3 | 3 | 0.25 | 0.6 | 0.25 | 0.833333 | 0.6 | 60.3333 | 25.0833 | 85.4167 | 1.90475 |
| F09 | 4 | 4 | 4 | 0 | 4 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | ND | 0 | 1 | ND | 57 | 48 | 105 | 6.51789 |
| F10 | 4 | 4 | 4 | 4 | 0 | 3 | 3 | 1 | 3 | 3 | 3 | 0.75 | 1 | 0.75 | 1 | 1 | 46.5 | 9.25 | 55.75 | 2.65415 |
| F11 | 4 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | ND | ND | ND | ND | ND | 51.75 | 5 | 56.75 | 0.133108 |
| F12 | 4 | 4 | 4 | 2 | 2 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0.5 | 0 | 50 | 30.5 | 80.5 | 17.4962 |

Primeira posição versus restante da referência (parecer §3.6; CE_rest = ND quando o alvo tem 1 token):

| conjunto | textos | share_first_of_total_surprisal | multitoken_targets | share_first_multitoken | CE_rest_ND | mean_S_first | mean_CE_rest_multitoken |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 84 referências | 84 | 0.9114 | 60 | 0.863498 | 24 | 4.84593 | 0.209773 |

Contrastes pareados no corpus original (unidade = família; direção explícita a − b; tokens e métricas da referência nas 12 famílias; formato e sucesso só nas elegíveis; teste de sinais bilateral exato sobre as diferenças por família, exploratório; percentuais suprimidos para CE, surpresa, entropia e taxas, cujos denominadores podem ser próximos de zero; R_MAT01 > 0 = redução de a em relação a b; o δ de Cliff não é usado porque não preserva o pareamento):

| contrast | metric | unit | n | mean | median | sd | min | max | n_neg | n_zero | n_pos | boot95_lo | boot95_hi | pct_mean | R_mean_of_ratios | R_ratio_of_totals | pairs | sign_test_p_two_sided | direction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PT-EN | CE | família | 12 | 0.0308314 | 0.166646 | 1.1133 | -2.18113 | 1.2645 | 3 | 0 | 9 | -0.629212 | 0.570525 | ND | ND | ND | 24 | 0.145996 | PT − EN |
| PT-EN | CE_rest | família | 8 | -0.0135916 | -1.39212e-05 | 0.102592 | -0.23724 | 0.130056 | 4 | 0 | 4 | -0.0891511 | 0.0471256 | ND | ND | ND | 24 | 1 | PT − EN |
| PT-EN | H_first | família | 12 | 0.571536 | 0.554464 | 0.633969 | -0.537008 | 1.5778 | 2 | 0 | 10 | 0.227968 | 0.91003 | ND | ND | ND | 24 | 0.0385742 | PT − EN |
| PT-EN | S_first | família | 12 | 0.934586 | 0.504215 | 2.26836 | -2.18113 | 5.76974 | 3 | 0 | 9 | -0.237482 | 2.23544 | ND | ND | ND | 24 | 0.145996 | PT − EN |
| PT-EN | format_ok | família | 10 | 0.1 | 0 | 0.210819 | 0 | 0.5 | 0 | 8 | 2 | 0 | 0.25 | ND | ND | ND | 20 | 0.5 | PT − EN |
| PT-EN | output_tokens | família | 12 | -2.95833 | 0 | 7.32511 | -22 | 1 | 2 | 9 | 1 | -7.29167 | 0.166667 | -7.02285 | 7.02285 | 13.6802 | 24 | 1 | PT − EN |
| PT-EN | pmax_first | família | 12 | -0.0386789 | -0.0451095 | 0.144137 | -0.342724 | 0.185694 | 8 | 0 | 4 | -0.117821 | 0.0372251 | 2.14763 | -2.14763 | 6.15267 | 24 | 0.387695 | PT − EN |
| PT-EN | prompt_tokens | família | 12 | 8.75 | 9 | 1.55943 | 5.5 | 10.5 | 0 | 0 | 12 | 7.875 | 9.54167 | 17.0762 | -17.0762 | -17.6027 | 24 | 0.000488281 | PT − EN |
| PT-EN | success | família | 10 | 0.1 | 0 | 0.210819 | 0 | 0.5 | 0 | 8 | 2 | 0 | 0.25 | ND | ND | ND | 20 | 0.5 | PT − EN |
| PT-EN | total_tokens | família | 12 | 5.79167 | 9 | 8.02966 | -15.5 | 10.5 | 2 | 0 | 10 | 0.875 | 9.41667 | 9.18011 | -9.18011 | -8.11916 | 24 | 0.0385742 | PT − EN |
| concise-detailed | CE | família | 12 | -0.035445 | -0.0829832 | 4.32888 | -9.1766 | 9.02542 | 7 | 0 | 5 | -2.37718 | 2.39944 | ND | ND | ND | 24 | 0.774414 | concise − detailed |
| concise-detailed | CE_rest | família | 8 | -0.117682 | 0.000156349 | 0.305339 | -0.85988 | 0.0286426 | 2 | 0 | 6 | -0.33807 | 0.0140417 | ND | ND | ND | 24 | 0.289062 | concise − detailed |
| concise-detailed | H_first | família | 12 | 0.870391 | 0.564024 | 1.55694 | -0.43044 | 5.52814 | 3 | 0 | 9 | 0.221371 | 1.82706 | ND | ND | ND | 24 | 0.145996 | concise − detailed |
| concise-detailed | S_first | família | 12 | -0.509361 | -0.249262 | 4.69124 | -9.1766 | 9.02542 | 7 | 0 | 5 | -3.04123 | 2.09284 | ND | ND | ND | 24 | 0.774414 | concise − detailed |
| concise-detailed | format_ok | família | 10 | 0.2 | 0 | 0.483046 | -0.5 | 1 | 1 | 6 | 3 | -0.05 | 0.5 | ND | ND | ND | 20 | 0.625 | concise − detailed |
| concise-detailed | output_tokens | família | 12 | -5.04167 | 0 | 22.5232 | -46 | 35 | 3 | 6 | 3 | -17.4583 | 6.83333 | 64.2762 | -64.2762 | 22.2426 | 24 | 1 | concise − detailed |
| concise-detailed | pmax_first | família | 12 | -0.109412 | -0.0690126 | 0.239913 | -0.82084 | 0.0959655 | 8 | 0 | 4 | -0.256885 | -0.00903885 | -8.70387 | 8.70387 | 16.4772 | 24 | 0.387695 | concise − detailed |
| concise-detailed | prompt_tokens | família | 12 | -13.8333 | -14.25 | 3.6577 | -19.5 | -7 | 12 | 0 | 0 | -15.75 | -11.7917 | -22.3242 | 22.3242 | 22.6776 | 24 | 0.000488281 | concise − detailed |
| concise-detailed | success | família | 10 | 0.2 | 0 | 0.483046 | -0.5 | 1 | 1 | 6 | 3 | -0.05 | 0.5 | ND | ND | ND | 20 | 0.625 | concise − detailed |
| concise-detailed | total_tokens | família | 12 | -18.875 | -15 | 20.7289 | -53 | 21 | 10 | 0 | 2 | -30.2083 | -7.66667 | -19.3462 | 19.3462 | 22.5598 | 24 | 0.0385742 | concise − detailed |

## 9. Reconciliação com o Passo 01 local (`runs/local_v1/01_cuda/raw`)

| id | CE_01 | CE_01B | delta_CE | prompt_tokens_01 | prompt_tokens_01B | target_tokens_01 | target_tokens_01B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F01_EN_concise | 7.65615 | 7.65615 | 0 | 44 | 44 | 3 | 3 |
| F01_EN_detailed | 8.50972 | 8.50972 | 0 | 60 | 60 | 3 | 3 |
| F01_PT_concise | 9.32211 | 9.32211 | 0 | 50 | 50 | 3 | 3 |
| F01_PT_detailed | 9.06049 | 9.06049 | 0 | 73 | 73 | 3 | 3 |
| F02_EN_concise | 0.00653411 | 0.00653411 | 0 | 48 | 48 | 3 | 3 |
| F02_EN_detailed | 0.0181294 | 0.0181294 | 0 | 59 | 59 | 3 | 3 |
| F02_PT_concise | 0.023423 | 0.023423 | 0 | 55 | 55 | 3 | 3 |
| F02_PT_detailed | 0.0343507 | 0.0343507 | 0 | 73 | 73 | 3 | 3 |
| F04_EN_concise | 0.400214 | 0.400214 | 0 | 46 | 46 | 7 | 7 |
| F04_EN_detailed | 0.486949 | 0.486949 | 0 | 58 | 58 | 7 | 7 |
| F04_PT_concise | 0.754459 | 0.754459 | 0 | 53 | 53 | 7 | 7 |
| F04_PT_detailed | 0.502946 | 0.502946 | 0 | 69 | 69 | 7 | 7 |
| F05_EN_concise | 0.515891 | 0.515891 | 0 | 38 | 38 | 3 | 3 |
| F05_EN_detailed | 0.709028 | 0.709028 | 0 | 51 | 51 | 3 | 3 |
| F05_PT_concise | 0.491253 | 0.491253 | 0 | 41 | 41 | 3 | 3 |
| F05_PT_detailed | 0.607526 | 0.607526 | 0 | 61 | 61 | 3 | 3 |
| F07_EN_concise | 0.764721 | 0.764721 | 0 | 49 | 49 | 1 | 1 |
| F07_EN_detailed | 9.43231 | 9.43231 | 0 | 53 | 53 | 1 | 1 |
| F07_PT_concise | 1.0809 | 1.0809 | 0 | 54 | 54 | 1 | 1 |
| F07_PT_detailed | 10.7665 | 10.7665 | 0 | 64 | 64 | 1 | 1 |
| F10_EN_concise | 7.43175 | 7.43175 | 0 | 37 | 37 | 1 | 1 |
| F10_EN_detailed | 0.026907 | 0.026907 | 0 | 47 | 47 | 1 | 1 |
| F10_PT_concise | 3.13771 | 3.13771 | 0 | 43 | 43 | 1 | 1 |
| F10_PT_detailed | 0.0202199 | 0.0202199 | 0 | 59 | 59 | 1 | 1 |

Mesma revisão, mesmo perfil e mesma passagem de teacher forcing: diferenças devem ser nulas ou de arredondamento; registrar, não forçar coincidência.

## 9.1 Retomada das ressalvas do Passo 01 (reanálise versionada da evidência preservada; sem nova inferência)

Fonte: `runs/local_v1/01_cuda` (somente leitura). Totais de tokens por idioma × estilo:

| language | style | N | chat_tokens |
| --- | --- | --- | --- |
| EN | concise | 187 | 535 |
| EN | detailed | 310 | 658 |
| PT | concise | 249 | 597 |
| PT | detailed | 458 | 806 |

Razão de totais (R = 100·(1 − ΣT_a/ΣT_b); não é redução de tokens de uma interação nem de custo por sucesso):

| comparacao | raw_R | rendered_R |
| --- | --- | --- |
| EN vs PT (referência PT) | 29.703 | 14.9679 |
| concise vs detailed (referência detailed) | 43.2292 | 22.6776 |
| EN concise vs PT detailed | 59.1703 | 33.6228 |

Overhead do template: 1392 de 2596 tokens de entrada agregados (53.62 %); valor deste template, não generalizável a Claude Code.

Participação da 1ª posição na surpresa agregada das 72 posições: 99.05 % (todos os alvos); 98.81 % (só alvos multitoken).

Testes de sinais pareados por família (direção explícita; bilateral exato; exploratório; corrige a ambiguidade de ordem de grupos do adendo anterior, cujo analisador ordenou EN antes de PT):

| metric | direction | families | mean_paired_diff | median | n_neg | n_pos | sign_test_p_two_sided | pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N | concise − detailed | 12 | -13.8333 | -14.25 | 12 | 0 | 0.000488281 | 24 |
| N | PT − EN | 12 | 8.75 | 9 | 0 | 12 | 0.000488281 | 24 |
| CE | concise − detailed | 6 | -0.71583 | -0.0829832 | 4 | 2 | 0.6875 | 12 |
| CE | PT − EN | 6 | -0.0130339 | 0.100838 | 2 | 4 | 0.6875 | 12 |

## 10. Fatorial 2³ (4 famílias × 8 células)

Resumo entre famílias (n = 4; DP entre famílias; descritivo):

| metric | term | families | mean_effect | sd_between_families | min_effect | max_effect |
| --- | --- | --- | --- | --- | --- | --- |
| CE | language | 4 | 0.96231 | 1.1541 | 0.00703527 | 2.33412 |
| CE | language*representation | 4 | 0.114894 | 0.126338 | 0.000426983 | 0.250754 |
| CE | language*style | 4 | 0.574101 | 0.629168 | 0.00409355 | 1.34086 |
| CE | language*style*representation | 4 | 0.00487146 | 0.0848805 | -0.0992702 | 0.108384 |
| CE | representation | 4 | 0.313552 | 0.418927 | 0.0014388 | 0.931797 |
| CE | style | 4 | 1.44914 | 1.9391 | -0.0169608 | 4.09163 |
| CE | style*representation | 4 | -0.0933286 | 0.253351 | -0.462309 | 0.11436 |
| H_pred_mean | language | 4 | 0.0367043 | 0.109905 | -0.075571 | 0.185402 |
| H_pred_mean | language*representation | 4 | 0.0125577 | 0.136202 | -0.159448 | 0.17203 |
| H_pred_mean | language*style | 4 | -0.291684 | 0.633402 | -1.0128 | 0.411337 |
| H_pred_mean | language*style*representation | 4 | 0.107078 | 0.148529 | -0.0050239 | 0.312524 |
| H_pred_mean | representation | 4 | 0.350311 | 0.28007 | 0.00915273 | 0.58881 |
| H_pred_mean | style | 4 | 0.166678 | 0.226846 | 0.0224109 | 0.504651 |
| H_pred_mean | style*representation | 4 | -0.160888 | 0.254271 | -0.538977 | -0.00637371 |
| first_surprisal | language | 4 | 2.03591 | 2.72024 | 0.0150036 | 5.77322 |
| first_surprisal | language*representation | 4 | 0.129937 | 0.133134 | 0.00127415 | 0.250754 |
| first_surprisal | language*style | 4 | 1.49372 | 2.0131 | 0.0122773 | 4.38502 |
| first_surprisal | language*style*representation | 4 | 0.0150998 | 0.140468 | -0.0992702 | 0.216757 |
| first_surprisal | representation | 4 | 0.310999 | 0.441468 | -0.0132527 | 0.931797 |
| first_surprisal | style | 4 | 1.99755 | 2.31426 | -0.0338615 | 4.09163 |
| first_surprisal | style*representation | 4 | -0.0403149 | 0.333702 | -0.462309 | 0.352801 |
| format_ok | language | 4 | -0.125 | 0.25 | -0.5 | 0 |
| format_ok | language*representation | 4 | 0 | 0 | 0 | 0 |
| format_ok | language*style | 4 | 0 | 0 | 0 | 0 |
| format_ok | language*style*representation | 4 | 0.125 | 0.25 | 0 | 0.5 |
| format_ok | representation | 4 | 0 | 0 | 0 | 0 |
| format_ok | style | 4 | -0.25 | 0.5 | -1 | 0 |
| format_ok | style*representation | 4 | -0.125 | 0.25 | -0.5 | 0 |
| normalized_success | language | 4 | -0.125 | 0.144338 | -0.25 | 0 |
| normalized_success | language*representation | 4 | -0.125 | 0.144338 | -0.25 | 0 |
| normalized_success | language*style | 4 | 0.125 | 0.144338 | 0 | 0.25 |
| normalized_success | language*style*representation | 4 | 0.125 | 0.144338 | 0 | 0.25 |
| normalized_success | representation | 4 | 0 | 0.204124 | -0.25 | 0.25 |
| normalized_success | style | 4 | -0.25 | 0.353553 | -0.75 | 0 |
| normalized_success | style*representation | 4 | 0 | 0.204124 | -0.25 | 0.25 |
| output_tokens | language | 4 | 3.5 | 6.83435 | 0 | 13.75 |
| output_tokens | language*representation | 4 | -1.625 | 3.4187 | -6.75 | 0.25 |
| output_tokens | language*style | 4 | 1.625 | 3.4187 | -0.25 | 6.75 |
| output_tokens | language*style*representation | 4 | -3.5 | 6.83435 | -13.75 | 0 |
| output_tokens | representation | 4 | 2.875 | 5.58458 | 0 | 11.25 |
| output_tokens | style | 4 | 18.125 | 22.3201 | 0 | 45.75 |
| output_tokens | style*representation | 4 | 2.25 | 4.66815 | -0.25 | 9.25 |
| prompt_tokens | language | 4 | 10.375 | 1.65202 | 8 | 11.5 |
| prompt_tokens | language*representation | 4 | 0.75 | 0.866025 | 0 | 2 |
| prompt_tokens | language*style | 4 | 2.125 | 1.25 | 0.5 | 3.5 |
| prompt_tokens | language*style*representation | 4 | 0 | 0 | 0 | 0 |
| prompt_tokens | representation | 4 | -2 | 0.408248 | -2.5 | -1.5 |
| prompt_tokens | style | 4 | 13.875 | 3.85951 | 10 | 18.5 |
| prompt_tokens | style*representation | 4 | 0 | 0 | 0 | 0 |
| success | language | 4 | -0.125 | 0.144338 | -0.25 | 0 |
| success | language*representation | 4 | -0.125 | 0.144338 | -0.25 | 0 |
| success | language*style | 4 | 0.125 | 0.144338 | 0 | 0.25 |
| success | language*style*representation | 4 | 0.125 | 0.144338 | 0 | 0.25 |
| success | representation | 4 | 0 | 0.204124 | -0.25 | 0.25 |
| success | style | 4 | -0.25 | 0.353553 | -0.75 | 0 |
| success | style*representation | 4 | 0 | 0.204124 | -0.25 | 0.25 |
| total_tokens | language | 4 | 13.875 | 7.08431 | 8.25 | 24.25 |
| total_tokens | language*representation | 4 | -0.875 | 3.67707 | -6.25 | 2 |
| total_tokens | language*style | 4 | 3.75 | 3.52964 | 0.5 | 8.75 |
| total_tokens | language*style*representation | 4 | -3.5 | 6.83435 | -13.75 | 0 |
| total_tokens | representation | 4 | 0.875 | 5.91784 | -2.25 | 9.75 |
| total_tokens | style | 4 | 32 | 19.2754 | 15.5 | 57.25 |
| total_tokens | style*representation | 4 | 2.25 | 4.66815 | -0.25 | 9.25 |

Efeitos por família:

| family | term | metric | effect |
| --- | --- | --- | --- |
| F02 | language | prompt_tokens | 11.5 |
| F02 | language | output_tokens | 0 |
| F02 | language | total_tokens | 11.5 |
| F02 | language | CE | 0.00703527 |
| F02 | language | first_surprisal | 0.0212997 |
| F02 | language | H_pred_mean | 0.0391965 |
| F02 | language | format_ok | 0 |
| F02 | language | success | 0 |
| F02 | language | normalized_success | 0 |
| F02 | style | prompt_tokens | 18.5 |
| F02 | style | output_tokens | 0 |
| F02 | style | total_tokens | 18.5 |
| F02 | style | CE | 0.00765818 |
| F02 | style | first_surprisal | 0.0228181 |
| F02 | style | H_pred_mean | 0.052824 |
| F02 | style | format_ok | 0 |
| F02 | style | success | 0 |
| F02 | style | normalized_success | 0 |
| F02 | representation | prompt_tokens | -2 |
| F02 | representation | output_tokens | 0 |
| F02 | representation | total_tokens | -2 |
| F02 | representation | CE | 0.0014388 |
| F02 | representation | first_surprisal | 0.00432389 |
| F02 | representation | H_pred_mean | 0.00915273 |
| F02 | representation | format_ok | 0 |
| F02 | representation | success | 0 |
| F02 | representation | normalized_success | 0 |
| F02 | language*style | prompt_tokens | 2.5 |
| F02 | language*style | output_tokens | 0 |
| F02 | language*style | total_tokens | 2.5 |
| F02 | language*style | CE | 0.00409355 |
| F02 | language*style | first_surprisal | 0.0122773 |
| F02 | language*style | H_pred_mean | 0.0249236 |
| F02 | language*style | format_ok | 0 |
| F02 | language*style | success | 0 |
| F02 | language*style | normalized_success | 0 |
| F02 | language*representation | prompt_tokens | 0 |
| F02 | language*representation | output_tokens | 0 |
| F02 | language*representation | total_tokens | 0 |
| F02 | language*representation | CE | 0.000426983 |
| F02 | language*representation | first_surprisal | 0.00127415 |
| F02 | language*representation | H_pred_mean | 0.0021382 |
| F02 | language*representation | format_ok | 0 |
| F02 | language*representation | success | 0 |
| F02 | language*representation | normalized_success | 0 |
| F02 | style*representation | prompt_tokens | 0 |
| F02 | style*representation | output_tokens | 0 |
| F02 | style*representation | total_tokens | 0 |
| F02 | style*representation | CE | -0.00103954 |
| F02 | style*representation | first_surprisal | -0.00311926 |
| F02 | style*representation | H_pred_mean | -0.00637371 |
| F02 | style*representation | format_ok | 0 |
| F02 | style*representation | success | 0 |
| F02 | style*representation | normalized_success | 0 |
| F02 | language*style*representation | prompt_tokens | 0 |
| F02 | language*style*representation | output_tokens | 0 |
| F02 | language*style*representation | total_tokens | 0 |
| F02 | language*style*representation | CE | 1.19247e-05 |
| F02 | language*style*representation | first_surprisal | 7.35614e-05 |
| F02 | language*style*representation | H_pred_mean | 0.00103178 |
| F02 | language*style*representation | format_ok | 0 |
| F02 | language*style*representation | success | 0 |
| F02 | language*style*representation | normalized_success | 0 |
| F03 | language | prompt_tokens | 11.5 |
| F03 | language | output_tokens | 0 |
| F03 | language | total_tokens | 11.5 |
| F03 | language | CE | 0.00748255 |
| F03 | language | first_surprisal | 0.0150036 |
| F03 | language | H_pred_mean | 0.185402 |
| F03 | language | format_ok | 0 |
| F03 | language | success | 0 |
| F03 | language | normalized_success | 0 |
| F03 | style | prompt_tokens | 15.5 |
| F03 | style | output_tokens | 0 |
| F03 | style | total_tokens | 15.5 |
| F03 | style | CE | -0.0169608 |
| F03 | style | first_surprisal | -0.0338615 |
| F03 | style | H_pred_mean | 0.0224109 |
| F03 | style | format_ok | 0 |
| F03 | style | success | 0 |
| F03 | style | normalized_success | 0 |
| F03 | representation | prompt_tokens | -2 |
| F03 | representation | output_tokens | 0 |
| F03 | representation | total_tokens | -2 |
| F03 | representation | CE | 0.160578 |
| F03 | representation | first_surprisal | 0.321129 |
| F03 | representation | H_pred_mean | 0.58881 |
| F03 | representation | format_ok | 0 |
| F03 | representation | success | 0 |
| F03 | representation | normalized_success | 0 |
| F03 | language*style | prompt_tokens | 0.5 |
| F03 | language*style | output_tokens | 0 |
| F03 | language*style | total_tokens | 0.5 |
| F03 | language*style | CE | 0.118395 |
| F03 | language*style | first_surprisal | 0.236721 |
| F03 | language*style | H_pred_mean | 0.411337 |
| F03 | language*style | format_ok | 0 |
| F03 | language*style | success | 0 |
| F03 | language*style | normalized_success | 0 |
| F03 | language*representation | prompt_tokens | 2 |
| F03 | language*representation | output_tokens | 0 |
| F03 | language*representation | total_tokens | 2 |
| F03 | language*representation | CE | 0.0144925 |
| F03 | language*representation | first_surprisal | 0.0289964 |
| F03 | language*representation | H_pred_mean | 0.17203 |
| F03 | language*representation | format_ok | 0 |
| F03 | language*representation | success | 0 |
| F03 | language*representation | normalized_success | 0 |
| F03 | style*representation | prompt_tokens | 0 |
| F03 | style*representation | output_tokens | 0 |
| F03 | style*representation | total_tokens | 0 |
| F03 | style*representation | CE | -0.0243258 |
| F03 | style*representation | first_surprisal | -0.0486327 |
| F03 | style*representation | H_pred_mean | -0.0163706 |
| F03 | style*representation | format_ok | 0 |
| F03 | style*representation | success | 0 |
| F03 | style*representation | normalized_success | 0 |
| F03 | language*style*representation | prompt_tokens | 0 |
| F03 | language*style*representation | output_tokens | 0 |
| F03 | language*style*representation | total_tokens | 0 |
| F03 | language*style*representation | CE | 0.108384 |
| F03 | language*style*representation | first_surprisal | 0.216757 |
| F03 | language*style*representation | H_pred_mean | 0.312524 |
| F03 | language*style*representation | format_ok | 0 |
| F03 | language*style*representation | success | 0 |
| F03 | language*style*representation | normalized_success | 0 |
| F07 | language | prompt_tokens | 8 |
| F07 | language | output_tokens | 0.25 |
| F07 | language | total_tokens | 8.25 |
| F07 | language | CE | 2.33412 |
| F07 | language | first_surprisal | 2.33412 |
| F07 | language | H_pred_mean | -0.075571 |
| F07 | language | format_ok | 0 |
| F07 | language | success | -0.25 |
| F07 | language | normalized_success | -0.25 |
| F07 | style | prompt_tokens | 11.5 |
| F07 | style | output_tokens | 45.75 |
| F07 | style | total_tokens | 57.25 |
| F07 | style | CE | 4.09163 |
| F07 | style | first_surprisal | 4.09163 |
| F07 | style | H_pred_mean | 0.0868259 |
| F07 | style | format_ok | -1 |
| F07 | style | success | -0.75 |
| F07 | style | normalized_success | -0.75 |
| F07 | representation | prompt_tokens | -2.5 |
| F07 | representation | output_tokens | 0.25 |
| F07 | representation | total_tokens | -2.25 |
| F07 | representation | CE | 0.931797 |
| F07 | representation | first_surprisal | 0.931797 |
| F07 | representation | H_pred_mean | 0.570129 |
| F07 | representation | format_ok | 0 |
| F07 | representation | success | -0.25 |
| F07 | representation | normalized_success | -0.25 |
| F07 | language*style | prompt_tokens | 3.5 |
| F07 | language*style | output_tokens | -0.25 |
| F07 | language*style | total_tokens | 3.25 |
| F07 | language*style | CE | 1.34086 |
| F07 | language*style | first_surprisal | 1.34086 |
| F07 | language*style | H_pred_mean | -1.0128 |
| F07 | language*style | format_ok | 0 |
| F07 | language*style | success | 0.25 |
| F07 | language*style | normalized_success | 0.25 |
| F07 | language*representation | prompt_tokens | 0.5 |
| F07 | language*representation | output_tokens | 0.25 |
| F07 | language*representation | total_tokens | 0.75 |
| F07 | language*representation | CE | 0.250754 |
| F07 | language*representation | first_surprisal | 0.250754 |
| F07 | language*representation | H_pred_mean | -0.159448 |
| F07 | language*representation | format_ok | 0 |
| F07 | language*representation | success | -0.25 |
| F07 | language*representation | normalized_success | -0.25 |
| F07 | style*representation | prompt_tokens | 0 |
| F07 | style*representation | output_tokens | -0.25 |
| F07 | style*representation | total_tokens | -0.25 |
| F07 | style*representation | CE | -0.462309 |
| F07 | style*representation | first_surprisal | -0.462309 |
| F07 | style*representation | H_pred_mean | -0.538977 |
| F07 | style*representation | format_ok | 0 |
| F07 | style*representation | success | 0.25 |
| F07 | style*representation | normalized_success | 0.25 |
| F07 | language*style*representation | prompt_tokens | 0 |
| F07 | language*style*representation | output_tokens | -0.25 |
| F07 | language*style*representation | total_tokens | -0.25 |
| F07 | language*style*representation | CE | -0.0992702 |
| F07 | language*style*representation | first_surprisal | -0.0992702 |
| F07 | language*style*representation | H_pred_mean | 0.119779 |
| F07 | language*style*representation | format_ok | 0 |
| F07 | language*style*representation | success | 0.25 |
| F07 | language*style*representation | normalized_success | 0.25 |
| F08 | language | prompt_tokens | 10.5 |
| F08 | language | output_tokens | 13.75 |
| F08 | language | total_tokens | 24.25 |
| F08 | language | CE | 1.5006 |
| F08 | language | first_surprisal | 5.77322 |
| F08 | language | H_pred_mean | -0.00221057 |
| F08 | language | format_ok | -0.5 |
| F08 | language | success | -0.25 |
| F08 | language | normalized_success | -0.25 |
| F08 | style | prompt_tokens | 10 |
| F08 | style | output_tokens | 26.75 |
| F08 | style | total_tokens | 36.75 |
| F08 | style | CE | 1.71425 |
| F08 | style | first_surprisal | 3.90961 |
| F08 | style | H_pred_mean | 0.504651 |
| F08 | style | format_ok | 0 |
| F08 | style | success | -0.25 |
| F08 | style | normalized_success | -0.25 |
| F08 | representation | prompt_tokens | -1.5 |
| F08 | representation | output_tokens | 11.25 |
| F08 | representation | total_tokens | 9.75 |
| F08 | representation | CE | 0.160395 |
| F08 | representation | first_surprisal | -0.0132527 |
| F08 | representation | H_pred_mean | 0.233153 |
| F08 | representation | format_ok | 0 |
| F08 | representation | success | 0.25 |
| F08 | representation | normalized_success | 0.25 |
| F08 | language*style | prompt_tokens | 2 |
| F08 | language*style | output_tokens | 6.75 |
| F08 | language*style | total_tokens | 8.75 |
| F08 | language*style | CE | 0.83305 |
| F08 | language*style | first_surprisal | 4.38502 |
| F08 | language*style | H_pred_mean | -0.590201 |
| F08 | language*style | format_ok | 0 |
| F08 | language*style | success | 0.25 |
| F08 | language*style | normalized_success | 0.25 |
| F08 | language*representation | prompt_tokens | 0.5 |
| F08 | language*representation | output_tokens | -6.75 |
| F08 | language*representation | total_tokens | -6.25 |
| F08 | language*representation | CE | 0.193903 |
| F08 | language*representation | first_surprisal | 0.238722 |
| F08 | language*representation | H_pred_mean | 0.0355108 |
| F08 | language*representation | format_ok | 0 |
| F08 | language*representation | success | -0.25 |
| F08 | language*representation | normalized_success | -0.25 |
| F08 | style*representation | prompt_tokens | 0 |
| F08 | style*representation | output_tokens | 9.25 |
| F08 | style*representation | total_tokens | 9.25 |
| F08 | style*representation | CE | 0.11436 |
| F08 | style*representation | first_surprisal | 0.352801 |
| F08 | style*representation | H_pred_mean | -0.0818307 |
| F08 | style*representation | format_ok | -0.5 |
| F08 | style*representation | success | -0.25 |
| F08 | style*representation | normalized_success | -0.25 |
| F08 | language*style*representation | prompt_tokens | 0 |
| F08 | language*style*representation | output_tokens | -13.75 |
| F08 | language*style*representation | total_tokens | -13.75 |
| F08 | language*style*representation | CE | 0.01036 |
| F08 | language*style*representation | first_surprisal | -0.0571614 |
| F08 | language*style*representation | H_pred_mean | -0.0050239 |
| F08 | language*style*representation | format_ok | 0.5 |
| F08 | language*style*representation | success | 0.25 |
| F08 | language*style*representation | normalized_success | 0.25 |

## 11. Registros individuais

| run_id | family | language | style | source | representation | scope | prompt_tokens | output_tokens | output_content_tokens | total_tokens | eos | stop_reason | response | exact_literal | exact_trimmed | first_matches_reference | format_ok | semantic_ok | eligible | success | normalized_success | removed_fence | CE | PPL | S_seq | H_pred_mean | p_reference | p_EOS_after_reference | first_surprisal | first_p | target_tokens | S_first | S_rest | CE_rest | first_share | H_first | pmax_first | margin_first | H_raw_first | pmax | margin | greedy_score_max_delta | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOE_F02_EN_concise_digits | F02 | EN | concise | factorial | digits | short_answer_contract | 57 | 4 | 3 | 61 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00481073 | 1.00334 | 0.0144322 | 0.0410477 | 0.990046 | 0.985083 | 0.0132375 | 0.990866 | 3 | 0.0132375 | 0.00119473 | 0.000597367 | 0.917217 | 0.11121 | 0.990866 | 0.986278 | 0.11121 | 0.990866 | 0.986278 | 0 | 0.0867406 |
| DOE_F02_EN_concise_words | F02 | EN | concise | factorial | words | short_answer_contract | 55 | 4 | 3 | 59 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00687402 | 1.00478 | 0.0206221 | 0.0554677 | 0.985808 | 0.980904 | 0.01948 | 0.986588 | 3 | 0.01948 | 0.00114202 | 0.000571011 | 0.944621 | 0.155004 | 0.986588 | 0.97923 | 0.155004 | 0.986588 | 0.97923 | 0 | 0.0892723 |
| DOE_F02_EN_detailed_digits | F02 | EN | detailed | factorial | digits | short_answer_contract | 73 | 4 | 3 | 77 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00942683 | 1.00656 | 0.0282805 | 0.0763536 | 0.980588 | 0.977545 | 0.0269711 | 0.981479 | 3 | 0.0269711 | 0.00130936 | 0.00065468 | 0.953701 | 0.215793 | 0.981479 | 0.973687 | 0.215793 | 0.981479 | 0.973687 | 0 | 0.0946712 |
| DOE_F02_EN_detailed_words | F02 | EN | detailed | factorial | words | short_answer_contract | 71 | 4 | 3 | 75 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00938718 | 1.00653 | 0.0281615 | 0.0759627 | 0.980669 | 0.972272 | 0.026828 | 0.981576 | 3 | 0.026828 | 0.00133349 | 0.000666745 | 0.952649 | 0.214429 | 0.981576 | 0.97295 | 0.214429 | 0.981576 | 0.97295 | 0 | 0.0915574 |
| DOE_F02_PT_concise_digits | F02 | PT | concise | factorial | digits | short_answer_contract | 66 | 4 | 3 | 70 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00733739 | 1.0051 | 0.0220122 | 0.0542142 | 0.984858 | 0.954269 | 0.0210593 | 0.985509 | 3 | 0.0210593 | 0.000952894 | 0.000476447 | 0.956711 | 0.152976 | 0.985509 | 0.975997 | 0.152976 | 0.985509 | 0.975997 | 0 | 0.0867947 |
| DOE_F02_PT_concise_words | F02 | PT | concise | factorial | words | short_answer_contract | 64 | 4 | 3 | 68 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0102308 | 1.00712 | 0.0306924 | 0.070847 | 0.97895 | 0.930742 | 0.029703 | 0.979622 | 3 | 0.029703 | 0.000989355 | 0.000494677 | 0.967765 | 0.202569 | 0.979622 | 0.965865 | 0.200142 | 0.979917 | 0.96637 | 0 | 0.0869383 |
| DOE_F02_PT_detailed_digits | F02 | PT | detailed | factorial | digits | short_answer_contract | 87 | 4 | 3 | 91 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0201167 | 1.01404 | 0.0603502 | 0.137304 | 0.959031 | 0.968647 | 0.0592004 | 0.959796 | 3 | 0.0592004 | 0.00114976 | 0.000574882 | 0.980948 | 0.400526 | 0.959796 | 0.935579 | 0.400526 | 0.959796 | 0.935579 | 0 | 0.0911142 |
| DOE_F02_PT_detailed_words | F02 | PT | detailed | factorial | words | short_answer_contract | 85 | 4 | 3 | 89 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0209549 | 1.01463 | 0.0628647 | 0.143253 | 0.957361 | 0.965937 | 0.0617528 | 0.958099 | 3 | 0.0617528 | 0.00111192 | 0.000555959 | 0.982313 | 0.41872 | 0.958099 | 0.933158 | 0.418737 | 0.958098 | 0.933157 | 0 | 0.0912492 |
| DOE_F03_EN_concise_digits | F03 | EN | concise | factorial | digits | short_answer_contract | 51 | 3 | 2 | 54 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0697981 | 1.04957 | 0.139596 | 0.421508 | 0.907773 | 0.981869 | 0.13946 | 0.907859 | 2 | 0.13946 | 0.000135711 | 0.000135711 | 0.999028 | 0.84109 | 0.907859 | 0.877749 | 0.841547 | 0.907787 | 0.87768 | 0 | 0.0614398 |
| DOE_F03_EN_concise_words | F03 | EN | concise | factorial | words | short_answer_contract | 47 | 3 | 2 | 50 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.348593 | 1.27332 | 0.697187 | 1.16718 | 0.616774 | 0.978258 | 0.696983 | 0.616861 | 2 | 0.696983 | 0.0002038 | 0.0002038 | 0.999708 | 2.3315 | 0.616861 | 0.402007 | 2.33151 | 0.61686 | 0.402007 | 0 | 0.0686261 |
| DOE_F03_EN_detailed_digits | F03 | EN | detailed | factorial | digits | short_answer_contract | 66 | 3 | 2 | 69 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0671518 | 1.04765 | 0.134304 | 0.361477 | 0.91111 | 0.99229 | 0.134268 | 0.911132 | 2 | 0.134268 | 3.5228e-05 | 3.5228e-05 | 0.999738 | 0.722384 | 0.911132 | 0.867846 | 0.722384 | 0.911132 | 0.867846 | 0 | 0.0681705 |
| DOE_F03_EN_detailed_words | F03 | EN | detailed | factorial | words | short_answer_contract | 62 | 3 | 2 | 65 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0805272 | 1.0574 | 0.161054 | 0.449362 | 0.894371 | 0.991689 | 0.16101 | 0.894398 | 2 | 0.16101 | 4.40968e-05 | 4.40968e-05 | 0.999726 | 0.898013 | 0.894398 | 0.855711 | 0.898041 | 0.894396 | 0.855708 | 0 | 0.0632364 |
| DOE_F03_PT_concise_digits | F03 | PT | concise | factorial | digits | short_answer_contract | 60 | 3 | 2 | 63 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0527768 | 1.03726 | 0.105554 | 0.336067 | 0.929448 | 0.972154 | 0.105504 | 0.92948 | 2 | 0.105504 | 4.91952e-05 | 4.91952e-05 | 0.999534 | 0.671419 | 0.92948 | 0.897425 | 0.671419 | 0.92948 | 0.897425 | 0 | 0.0660185 |
| DOE_F03_PT_concise_words | F03 | PT | concise | factorial | words | short_answer_contract | 60 | 3 | 2 | 63 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.143789 | 1.1048 | 0.287578 | 0.800754 | 0.819276 | 0.965838 | 0.287505 | 0.819318 | 2 | 0.287505 | 7.31095e-05 | 7.31095e-05 | 0.999746 | 1.60048 | 0.819318 | 0.765278 | 1.60048 | 0.819318 | 0.765278 | 0 | 0.0684446 |
| DOE_F03_PT_detailed_digits | F03 | PT | detailed | factorial | digits | short_answer_contract | 76 | 3 | 2 | 79 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0701531 | 1.04983 | 0.140306 | 0.473662 | 0.907327 | 0.986202 | 0.140239 | 0.907369 | 2 | 0.140239 | 6.741e-05 | 6.741e-05 | 0.99952 | 0.946318 | 0.907369 | 0.883749 | 0.946319 | 0.907369 | 0.883748 | 0 | 0.0678445 |
| DOE_F03_PT_detailed_words | F03 | PT | detailed | factorial | words | short_answer_contract | 76 | 3 | 2 | 79 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.329282 | 1.25639 | 0.658564 | 1.53066 | 0.633509 | 0.983898 | 0.658489 | 0.633542 | 2 | 0.658489 | 7.49965e-05 | 7.49965e-05 | 0.999886 | 3.06019 | 0.633542 | 0.573685 | 3.0602 | 0.63354 | 0.573684 | 0 | 0.0689053 |
| DOE_F07_EN_concise_digits | F07 | EN | concise | factorial | digits | short_answer_contract | 50 | 2 | 1 | 52 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 0.437673 | 1.35442 | 0.437673 | 1.36532 | 0.738325 | 0.924878 | 0.437673 | 0.738325 | 1 | 0.437673 | ND | ND | 1 | 1.36532 | 0.738325 | 0.576136 | 1.36532 | 0.738325 | 0.576136 | 0 | 0.0475581 |
| DOE_F07_EN_concise_words | F07 | EN | concise | factorial | words | short_answer_contract | 47 | 2 | 1 | 49 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 1.48175 | 2.79288 | 1.48175 | 2.75365 | 0.358053 | 0.849078 | 1.48175 | 0.358053 | 1 | 1.48175 | ND | ND | 1 | 2.75365 | 0.358053 | 0.119538 | 2.75366 | 0.358053 | 0.119538 | 0 | 0.0422467 |
| DOE_F07_EN_detailed_digits | F07 | EN | detailed | factorial | digits | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | False | False | False | ND | True | False | False | False | 3.55147 | 11.7246 | 3.55147 | 3.1237 | 0.0852904 | 0.730782 | 3.55147 | 0.0852904 | 1 | 3.55147 | ND | ND | 1 | 3.1237 | 0.324407 | 0.0637387 | 3.1237 | 0.324407 | 0.0637387 | 0 | 0.945865 |
| DOE_F07_EN_detailed_words | F07 | EN | detailed | factorial | words | short_answer_contract | 55 | 48 | 48 | 103 | False | length_cap | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | False | False | False | ND | True | False | False | False | 3.86948 | 14.616 | 3.86948 | 3.19452 | 0.0684182 | 0.780105 | 3.86948 | 0.0684182 | 1 | 3.86948 | ND | ND | 1 | 3.19452 | 0.316362 | 0.032777 | 3.19452 | 0.316362 | 0.032777 | 0 | 0.962944 |
| DOE_F07_PT_concise_digits | F07 | PT | concise | factorial | digits | short_answer_contract | 54 | 2 | 1 | 56 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 1.0809 | 2.11536 | 1.0809 | 2.58178 | 0.472733 | 0.890262 | 1.0809 | 0.472733 | 1 | 1.0809 | ND | ND | 1 | 2.58178 | 0.472733 | 0.269413 | 2.58178 | 0.472733 | 0.269413 | 0 | 0.0436003 |
| DOE_F07_PT_concise_words | F07 | PT | concise | factorial | words | short_answer_contract | 52 | 3 | 2 | 55 | True | eos | 10 | False | False | False | True | False | True | False | False | False | 2.82503 | 7.08629 | 2.82503 | 3.41165 | 0.141117 | 0.845241 | 2.82503 | 0.141117 | 1 | 2.82503 | ND | ND | 1 | 3.41165 | 0.267794 | 0.0921704 | 3.41165 | 0.267794 | 0.0921704 | 0 | 0.0638154 |
| DOE_F07_PT_detailed_digits | F07 | PT | detailed | factorial | digits | short_answer_contract | 69 | 48 | 48 | 117 | False | length_cap | A média aritmética dessas observações é calculada pela soma de todos os valores dividida pelo número de valores. Aqui está o cálculo:<br><br>\[<br>\text{Média} = \frac{2 | False | False | False | False | ND | True | False | False | False | 7.07497 | 134.828 | 7.07497 | 2.075 | 0.00741688 | 0.804292 | 7.07497 | 0.00741688 | 1 | 7.07497 | ND | ND | 1 | 2.075 | 0.637073 | 0.457378 | 2.075 | 0.637073 | 0.457378 | 0 | 0.971394 |
| DOE_F07_PT_detailed_words | F07 | PT | detailed | factorial | words | short_answer_contract | 67 | 48 | 48 | 115 | False | length_cap | A média aritmética é calculada somando todos os valores e dividindo pelo número de valores. Para os valores 2, 4 e 6, a média aritmética é:<br><br>\[<br>\text{M | False | False | False | False | ND | True | False | False | False | 7.69594 | 207.353 | 7.69594 | 2.06648 | 0.0048227 | 0.763224 | 7.69594 | 0.0048227 | 1 | 7.69594 | ND | ND | 1 | 2.06648 | 0.593379 | 0.33817 | 2.06649 | 0.593379 | 0.33817 | 0 | 0.946056 |
| DOE_F08_EN_concise_digits | F08 | EN | concise | factorial | digits | short_answer_contract | 52 | 10 | 9 | 62 | True | eos | 1. 2<br>2. 4 | False | False | False | False | ND | True | False | False | False | 0.807483 | 1.75016 | 3.22993 | 1.5209 | 0.106584 | 0.968808 | 2.64809 | 0.159531 | 4 | 2.64809 | 0.581845 | 0.193948 | 0.819858 | 3.91972 | 0.300381 | 0.14085 | 3.91972 | 0.300381 | 0.14085 | 0 | 0.214213 |
| DOE_F08_EN_concise_words | F08 | EN | concise | factorial | words | short_answer_contract | 50 | 5 | 4 | 55 | True | eos | sqrt(2) | True | True | True | True | True | True | True | True | False | 0.669975 | 1.59105 | 2.6799 | 1.79534 | 0.156052 | 0.98201 | 1.98615 | 0.252411 | 4 | 1.98615 | 0.69375 | 0.23125 | 0.741128 | 4.34801 | 0.252411 | 0.0907106 | 4.34802 | 0.252411 | 0.0907106 | 0 | 0.111565 |
| DOE_F08_EN_detailed_digits | F08 | EN | detailed | factorial | digits | short_answer_contract | 60 | 7 | 6 | 67 | True | eos | sqrt(2.5) | False | False | True | True | False | True | False | False | False | 1.58468 | 2.99942 | 6.33874 | 2.69255 | 0.0123552 | 0.997581 | 1.76272 | 0.294693 | 4 | 1.76272 | 4.57602 | 1.52534 | 0.278086 | 3.26402 | 0.294693 | 0.013495 | 3.26402 | 0.294693 | 0.013495 | 0 | 0.152827 |
| DOE_F08_EN_detailed_words | F08 | EN | detailed | factorial | words | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | To compute the standard deviation of a sample with two and four observations, we use the formula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n} (x_i | False | False | False | False | ND | True | False | False | False | 1.65518 | 3.14962 | 6.6207 | 2.81339 | 0.0101618 | 0.997386 | 1.9207 | 0.264126 | 4 | 1.9207 | 4.7 | 1.56667 | 0.290106 | 3.25328 | 0.290085 | 0.0259596 | 3.25328 | 0.290085 | 0.0259596 | 0 | 0.95167 |
| DOE_F08_PT_concise_digits | F08 | PT | concise | factorial | digits | short_answer_contract | 60 | 10 | 9 | 70 | True | eos | 1.000.000 | False | False | False | False | ND | True | False | False | False | 1.29149 | 2.44782 | 5.16598 | 2.06835 | 0.0278539 | 0.901919 | 3.74041 | 0.0748213 | 4 | 3.74041 | 1.42557 | 0.475191 | 0.724046 | 3.78694 | 0.312558 | 0.198469 | 3.78694 | 0.312558 | 0.198469 | 0 | 0.208258 |
| DOE_F08_PT_concise_words | F08 | PT | concise | factorial | words | short_answer_contract | 59 | 19 | 18 | 78 | True | eos | 1.5811388300841894 | False | False | False | False | False | True | False | False | False | 1.52107 | 2.87004 | 6.08429 | 2.42387 | 0.0147382 | 0.976451 | 3.67024 | 0.0785504 | 4 | 3.67024 | 2.41405 | 0.804685 | 0.603232 | 3.72572 | 0.303476 | 0.183701 | 3.72572 | 0.303476 | 0.183701 | 0 | 0.380024 |
| DOE_F08_PT_detailed_digits | F08 | PT | detailed | factorial | digits | short_answer_contract | 72 | 48 | 48 | 120 | False | length_cap | O desvio-padrão de uma amostra composta por 2 e 4 pode ser calculado usando a fórmula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{ | False | False | False | False | ND | True | False | False | False | 3.71407 | 13.1234 | 14.8563 | 2.06966 | 3.37139e-05 | 0.991789 | 11.7394 | 0.000292475 | 4 | 11.7394 | 3.1169 | 1.03897 | 0.790197 | 2.44582 | 0.567326 | 0.317536 | 2.44582 | 0.567326 | 0.317536 | 0 | 0.9712 |
| DOE_F08_PT_detailed_words | F08 | PT | detailed | factorial | words | short_answer_contract | 71 | 48 | 48 | 119 | False | length_cap | O desvio-padrão de uma amostra composta por dois e quatro é calculado usando a fórmula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i= | False | False | False | False | ND | True | False | False | False | 4.19309 | 18.2914 | 16.7724 | 2.25146 | 8.93334e-06 | 0.983512 | 12.2605 | 0.000203807 | 4 | 12.2605 | 4.51186 | 1.50395 | 0.730995 | 2.4633 | 0.561882 | 0.314489 | 2.46334 | 0.56188 | 0.314487 | 0 | 0.9555 |
| F01C_EN_concise | F01C | EN | concise | corrected | not_applicable | short_answer_contract | 50 | 48 | 48 | 98 | False | length_cap | Sure, I can help you with that. Here's a Python function that does exactly what you're asking for:<br><br>```python<br>def trim_and_uppercase(input_str):<br>    # Trim the input string<br>    trimmed_str = input_str.strip | False | False | False | False | ND | True | False | False | False | 1.25593 | 2.38821 | 3.7678 | 1.63987 | 0.0734143 | 0.989295 | 3.76593 | 0.0735091 | 3 | 3.76593 | 0.00186256 | 0.000931279 | 0.999506 | 4.90101 | 0.193671 | 0.0267161 | 4.90103 | 0.19367 | 0.0267161 | 0 | 0.95782 |
| F01C_EN_detailed | F01C | EN | detailed | corrected | not_applicable | short_answer_contract | 69 | 4 | 3 | 73 | True | eos | DUPLICADO | True | True | True | True | True | True | True | True | False | 0.0963881 | 1.06909 | 0.289164 | 0.622415 | 0.818376 | 0.987827 | 0.288116 | 0.818971 | 3 | 0.288116 | 0.0010488 | 0.000524401 | 0.996373 | 1.85613 | 0.818971 | 0.787952 | 1.85613 | 0.818971 | 0.787952 | 0 | 0.0902917 |
| F01C_PT_concise | F01C | PT | concise | corrected | not_applicable | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | ```python<br>def normalize_sku(sku):<br>    # Remove espaços em branco e converte para maiúsculas<br>    normalized_sku = sku.strip().upper()<br>    <br>    # Verifica se o SKU já existe<br>    if | False | False | False | False | ND | True | False | False | False | 7.30818 | 158.483 | 21.9246 | 1.22097 | 2.51218e-07 | 0.986158 | 21.9179 | 2.52385e-07 | 3 | 21.9179 | 0.00668661 | 0.0033433 | 0.999695 | 3.61312 | 0.330757 | 0.0691067 | 3.61312 | 0.330757 | 0.0691067 | 0 | 0.948446 |
| F01C_PT_detailed | F01C | PT | detailed | corrected | not_applicable | short_answer_contract | 84 | 4 | 3 | 88 | True | eos | DUPLICADO | True | True | True | True | True | True | True | True | False | 0.268652 | 1.20468 | 0.805955 | 1.18584 | 0.571983 | 0.980727 | 0.801636 | 0.573698 | 3 | 0.801636 | 0.0043194 | 0.0021597 | 0.994641 | 3.52241 | 0.573698 | 0.473223 | 3.52242 | 0.573698 | 0.473222 | 0 | 0.0912707 |
| F01_EN_concise | F01 | EN | concise | original | as_original | ambiguous_reference | 44 | 48 | 48 | 92 | False | length_cap | Sure, I can help you with that. Here's a Python function that takes a SKU as input, trims it, converts it to uppercase, and checks if it already exists in a list of SKUs. If it does, it | False | False | False | False | ND | False | False | False | False | 7.65615 | 201.712 | 22.9685 | 1.1104 | 1.21844e-07 | 0.968787 | 22.9614 | 1.22445e-07 | 3 | 22.9614 | 0.00710106 | 0.00355053 | 0.999691 | 3.27113 | 0.26664 | 0.0700321 | 3.27113 | 0.26664 | 0.0700321 | 0 | 0.941643 |
| F01_EN_detailed | F01 | EN | detailed | original | as_original | ambiguous_reference | 60 | 48 | 48 | 108 | False | length_cap | ```python<br>def normalize_sku(sku):<br>    # Remove leading and trailing spaces<br>    normalized_sku = sku.strip()<br>    # Convert to uppercase<br>    normalized_sku = normalized_sku.upper()<br>    return normalized_sku<br><br>def register_sku(sku | False | False | False | False | ND | False | False | False | False | 8.50972 | 364.486 | 25.5292 | 0.995083 | 2.06518e-08 | 0.98417 | 25.5259 | 2.06987e-08 | 3 | 25.5259 | 0.00327135 | 0.00163567 | 0.999872 | 2.95599 | 0.388135 | 0.252947 | 2.95599 | 0.388135 | 0.252947 | 0 | 0.964454 |
| F01_PT_concise | F01 | PT | concise | original | as_original | ambiguous_reference | 50 | 48 | 48 | 98 | False | length_cap | Para normalizar o SKU, você pode usar a seguinte lógica em Python:<br><br>1. Remover espaços em branco.<br>2. Converter para maiúsculas.<br>3. Verificar se o SKU já existe na lista | False | False | False | False | ND | False | False | False | False | 9.32211 | 640.081 | 27.9663 | 1.05586 | 3.81324e-09 | 0.803455 | 27.8683 | 4.08131e-09 | 3 | 27.8683 | 0.0980121 | 0.0490061 | 0.996495 | 2.69111 | 0.65106 | 0.562949 | 2.69111 | 0.65106 | 0.562949 | 0 | 3.04454 |
| F01_PT_detailed | F01 | PT | detailed | original | as_original | ambiguous_reference | 73 | 48 | 48 | 121 | False | length_cap | Para implementar essa funcionalidade, você pode usar a seguinte lógica em Python:<br><br>```python<br>def normalizar_sku(sku):<br>    # Remover espaços das extremidades<br>    sku = sku.strip()<br>    # | False | False | False | False | ND | False | False | False | False | 9.06049 | 533.924 | 27.1815 | 1.23438 | 6.56994e-09 | 0.956501 | 27.1771 | 6.58979e-09 | 3 | 27.1771 | 0.00435121 | 0.00217561 | 0.99984 | 3.66756 | 0.337634 | 0.119641 | 3.66756 | 0.337634 | 0.119641 | 0 | 1.01402 |
| F02_EN_concise | F02 | EN | concise | original | as_original | short_answer_contract | 48 | 4 | 3 | 52 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00653411 | 1.00454 | 0.0196023 | 0.0596417 | 0.986505 | 0.985365 | 0.0182592 | 0.987423 | 3 | 0.0182592 | 0.0013431 | 0.000671551 | 0.931482 | 0.165659 | 0.987423 | 0.982991 | 0.16566 | 0.987423 | 0.982991 | 0 | 0.0905481 |
| F02_EN_detailed | F02 | EN | detailed | original | as_original | short_answer_contract | 59 | 4 | 3 | 63 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0181294 | 1.01265 | 0.0543882 | 0.126026 | 0.963003 | 0.93767 | 0.0528915 | 0.964002 | 3 | 0.0528915 | 0.00149666 | 0.000748328 | 0.972482 | 0.363152 | 0.964002 | 0.941508 | 0.363153 | 0.964002 | 0.941508 | 0 | 0.0829469 |
| F02_PT_concise | F02 | PT | concise | original | as_original | short_answer_contract | 55 | 4 | 3 | 59 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.023423 | 1.01637 | 0.070269 | 0.165747 | 0.95246 | 0.986083 | 0.0687805 | 0.953444 | 3 | 0.0687805 | 0.00148853 | 0.000744266 | 0.978817 | 0.482844 | 0.953444 | 0.935143 | 0.482845 | 0.953444 | 0.935143 | 0 | 0.0869282 |
| F02_PT_detailed | F02 | PT | detailed | original | as_original | short_answer_contract | 73 | 4 | 3 | 77 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0343507 | 1.0241 | 0.103052 | 0.216872 | 0.931061 | 0.958092 | 0.101945 | 0.931776 | 3 | 0.101945 | 0.00110679 | 0.000553395 | 0.98926 | 0.63968 | 0.931776 | 0.890515 | 0.639682 | 0.931776 | 0.890515 | 0 | 0.0826272 |
| F03_EN_concise | F03 | EN | concise | original | as_original | short_answer_contract | 47 | 3 | 2 | 50 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.4916 | 1.406 | 0.983201 | 1.8537 | 0.505856 | 0.989312 | 0.983075 | 0.5059 | 2 | 0.983075 | 0.0001252 | 0.0001252 | 0.999873 | 3.70545 | 0.5059 | 0.437967 | 3.70545 | 0.5059 | 0.437967 | 0 | 0.0656495 |
| F03_EN_detailed | F03 | EN | detailed | original | as_original | short_answer_contract | 56 | 3 | 2 | 59 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.167103 | 1.1228 | 0.334205 | 0.870166 | 0.793221 | 0.990012 | 0.334153 | 0.79325 | 2 | 0.334153 | 5.23116e-05 | 5.23116e-05 | 0.999843 | 1.73947 | 0.79325 | 0.744861 | 1.73947 | 0.79325 | 0.744861 | 0 | 0.0617328 |
| F03_PT_concise | F03 | PT | concise | original | as_original | short_answer_contract | 53 | 3 | 2 | 56 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.521298 | 1.43525 | 1.0426 | 2.01576 | 0.485453 | 0.983134 | 1.04248 | 0.485493 | 2 | 1.04248 | 0.000119169 | 0.000119169 | 0.999886 | 4.02981 | 0.485493 | 0.400465 | 4.02983 | 0.485492 | 0.400465 | 0 | 0.0706119 |
| F03_PT_detailed | F03 | PT | detailed | original | as_original | short_answer_contract | 67 | 3 | 2 | 70 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.433748 | 1.35074 | 0.867497 | 1.76001 | 0.548097 | 0.987865 | 0.867372 | 0.548144 | 2 | 0.867372 | 0.000124683 | 0.000124683 | 0.999856 | 3.51825 | 0.548144 | 0.485676 | 3.51825 | 0.548144 | 0.485676 | 0 | 0.065627 |
| F04_EN_concise | F04 | EN | concise | original | as_original | short_answer_contract | 46 | 14 | 13 | 60 | True | eos | ```json<br>[1, 2, 3]<br>``` | False | False | False | False | True | True | False | True | True | 0.400214 | 1.3197 | 2.8015 | 0.313712 | 0.143438 | 0.999279 | 2.33756 | 0.197845 | 7 | 2.33756 | 0.463942 | 0.0773236 | 0.834395 | 1.30127 | 0.723687 | 0.525842 | 1.30127 | 0.723687 | 0.525842 | 0 | 0.297698 |
| F04_EN_detailed | F04 | EN | detailed | original | as_original | short_answer_contract | 58 | 12 | 11 | 70 | True | eos | ```json<br>[1,2,3]<br>``` | False | False | False | False | True | True | False | True | True | 0.486949 | 1.40148 | 3.40864 | 0.257978 | 0.0941666 | 0.999244 | 3.25105 | 0.105036 | 7 | 3.25105 | 0.157591 | 0.0262651 | 0.953767 | 1.23168 | 0.80075 | 0.695715 | 1.23458 | 0.799455 | 0.692938 | 0 | 0.262102 |
| F04_PT_concise | F04 | PT | concise | original | as_original | short_answer_contract | 53 | 14 | 13 | 67 | True | eos | ```json<br>[1, 2, 3]<br>``` | False | False | False | False | True | True | False | True | True | 0.754459 | 1.687 | 5.28121 | 0.204423 | 0.0257156 | 0.999103 | 4.88265 | 0.0338983 | 7 | 4.88265 | 0.398569 | 0.0664281 | 0.924531 | 0.566037 | 0.930632 | 0.896733 | 0.566037 | 0.930632 | 0.896733 | 0 | 0.299457 |
| F04_PT_detailed | F04 | PT | detailed | original | as_original | short_answer_contract | 69 | 14 | 13 | 83 | True | eos | ```json<br>[1, 2, 3]<br>``` | False | False | False | False | True | True | False | True | True | 0.502946 | 1.4171 | 3.52062 | 0.366472 | 0.0871339 | 0.998911 | 3.15941 | 0.111924 | 7 | 3.15941 | 0.361208 | 0.0602013 | 0.897402 | 1.49651 | 0.770857 | 0.658934 | 1.49651 | 0.770857 | 0.658934 | 0 | 0.317438 |
| F05_EN_concise | F05 | EN | concise | original | as_original | short_answer_contract | 38 | 4 | 3 | 42 | True | eos | ZERO_DIVISION | True | True | True | True | True | True | True | True | False | 0.515891 | 1.42988 | 1.54767 | 1.36425 | 0.342061 | 0.919352 | 1.54657 | 0.342322 | 3 | 1.54657 | 0.00109975 | 0.000549874 | 0.999289 | 4.08105 | 0.342322 | 0.148791 | 4.08105 | 0.342322 | 0.148791 | 0 | 0.0839393 |
| F05_EN_detailed | F05 | EN | detailed | original | as_original | short_answer_contract | 51 | 48 | 48 | 99 | False | length_cap | Certainly! Here's the code snippet to signal the error when the divisor in a division operation equals zero:<br><br>```python<br>def safe_division(dividend, divisor):<br>    if divisor == 0:<br>        return "ZERO_DIVISION"<br>    | False | False | False | False | ND | True | False | False | False | 0.709028 | 1.6347 | 2.12708 | 1.1276 | 0.22892 | 0.993008 | 2.12674 | 0.228975 | 3 | 2.12674 | 0.000344923 | 0.000172461 | 0.999838 | 3.37865 | 0.280546 | 0.051571 | 3.37866 | 0.280546 | 0.051571 | 0 | 0.938745 |
| F05_PT_concise | F05 | PT | concise | original | as_original | short_answer_contract | 41 | 4 | 3 | 45 | True | eos | ZERO_DIVISION | True | True | True | True | True | True | True | True | False | 0.491253 | 1.40567 | 1.47376 | 1.7444 | 0.360043 | 0.974008 | 1.47302 | 0.360226 | 3 | 1.47302 | 0.000734201 | 0.0003671 | 0.999502 | 5.22474 | 0.360226 | 0.302333 | 5.2248 | 0.360222 | 0.302329 | 0 | 0.0866004 |
| F05_PT_detailed | F05 | PT | detailed | original | as_original | short_answer_contract | 61 | 4 | 3 | 65 | True | eos | ZERO_DIVISION | True | True | True | True | True | True | True | True | False | 0.607526 | 1.52364 | 1.82258 | 1.57037 | 0.282715 | 0.967104 | 1.82211 | 0.282807 | 3 | 1.82211 | 0.00046642 | 0.00023321 | 0.999744 | 4.70569 | 0.282807 | 0.157312 | 4.70569 | 0.282807 | 0.157312 | 0 | 0.0845809 |
| F06_EN_concise | F06 | EN | concise | original | as_original | short_answer_contract | 45 | 14 | 13 | 59 | True | eos | ```json<br>{<br>  "id": 7<br>}<br>``` | False | False | False | False | True | True | False | True | True | 1.26982 | 2.41131 | 6.34909 | 0.396826 | 0.0122669 | 0.999398 | 5.76577 | 0.0183794 | 5 | 5.76577 | 0.583321 | 0.14583 | 0.908125 | 0.942113 | 0.87184 | 0.81251 | 0.942113 | 0.87184 | 0.81251 | 0 | 0.302591 |
| F06_EN_detailed | F06 | EN | detailed | original | as_original | short_answer_contract | 55 | 14 | 13 | 69 | True | eos | ```json<br>{<br>  "id": 7<br>}<br>``` | False | False | False | False | True | True | False | True | True | 1.75555 | 3.37655 | 8.77774 | 0.293658 | 0.00227843 | 0.999435 | 7.48995 | 0.00556289 | 5 | 7.48995 | 1.28779 | 0.321948 | 0.853289 | 0.309024 | 0.965231 | 0.947826 | 0.309024 | 0.965231 | 0.947826 | 0 | 0.292281 |
| F06_PT_concise | F06 | PT | concise | original | as_original | short_answer_contract | 45 | 14 | 13 | 59 | True | eos | ```json<br>{<br>  "id": 7<br>}<br>``` | False | False | False | False | True | True | False | True | True | 2.01045 | 4.02907 | 10.0522 | 0.43894 | 0.000941837 | 0.99926 | 8.84276 | 0.00217803 | 5 | 8.84276 | 1.20947 | 0.302368 | 0.879681 | 0.992894 | 0.851644 | 0.757574 | 0.992895 | 0.851644 | 0.757574 | 0 | 0.287461 |
| F06_PT_detailed | F06 | PT | detailed | original | as_original | short_answer_contract | 66 | 14 | 13 | 80 | True | eos | ```json<br>{<br>  "id": 7<br>}<br>``` | False | False | False | False | True | True | False | True | True | 2.53515 | 5.79635 | 12.6757 | 0.383245 | 0.000152836 | 0.999382 | 10.9736 | 0.000497286 | 5 | 10.9736 | 1.70209 | 0.425522 | 0.865721 | 0.813044 | 0.899114 | 0.858987 | 0.813045 | 0.899114 | 0.858987 | 0 | 0.313806 |
| F07_EN_concise | F07 | EN | concise | original | as_original | short_answer_contract | 49 | 2 | 1 | 51 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 0.764721 | 1.69904 | 0.764721 | 1.84928 | 0.588567 | 0.929982 | 0.764721 | 0.588567 | 1 | 0.764721 | ND | ND | 1 | 1.84928 | 0.588567 | 0.365172 | 1.84928 | 0.588567 | 0.365172 | 0 | 0.0446756 |
| F07_EN_detailed | F07 | EN | detailed | original | as_original | short_answer_contract | 53 | 48 | 48 | 101 | False | length_cap | To find the arithmetic mean of the three observations with values two, four, and six, we can follow these steps:<br><br>1. Sum the values of the observations.<br>2. Divide the sum by the number of observations.<br><br>Let's implement this | False | False | False | False | ND | True | False | False | False | 9.43231 | 690.891 | 9.43231 | 1.53048 | 0.00144741 | 0.916785 | 9.43231 | 0.00144741 | 1 | 9.43231 | ND | ND | 1 | 1.53048 | 0.682678 | 0.450409 | 1.53048 | 0.682678 | 0.450409 | 0 | 0.957391 |
| F07_PT_concise | F07 | PT | concise | original | as_original | short_answer_contract | 54 | 2 | 1 | 56 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 1.0809 | 2.11536 | 1.0809 | 2.58178 | 0.472733 | 0.890262 | 1.0809 | 0.472733 | 1 | 1.0809 | ND | ND | 1 | 2.58178 | 0.472733 | 0.269413 | 2.58178 | 0.472733 | 0.269413 | 0 | 0.0456709 |
| F07_PT_detailed | F07 | PT | detailed | original | as_original | short_answer_contract | 64 | 48 | 48 | 112 | False | length_cap | Para calcular a média aritmética de três valores, você soma esses valores e divide pelo número de valores. Aqui estão os passos para calcular a média aritmética de 2, 4, e  | False | False | False | False | ND | True | False | False | False | 10.7665 | 1741.97 | 10.7665 | 1.86593 | 0.000574062 | 0.575625 | 10.7665 | 0.000574062 | 1 | 10.7665 | ND | ND | 1 | 1.86593 | 0.513812 | 0.119859 | 1.86552 | 0.517259 | 0.126811 | 0 | 0.967184 |
| F08_EN_concise | F08 | EN | concise | original | as_original | short_answer_contract | 53 | 5 | 4 | 58 | True | eos | sqrt(2) | True | True | True | True | True | True | True | True | False | 0.790265 | 1.72939 | 3.16106 | 2.04334 | 0.111796 | 0.980009 | 1.64926 | 0.318804 | 4 | 1.64926 | 1.5118 | 0.503934 | 0.521742 | 3.73042 | 0.318804 | 0.138569 | 3.73042 | 0.318804 | 0.138569 | 0 | 0.104165 |
| F08_EN_detailed | F08 | EN | detailed | original | as_original | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | To compute the standard deviation of a sample with two and four observations, we use the formula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n} (x_i | False | False | False | False | ND | True | False | False | False | 1.65518 | 3.14962 | 6.6207 | 2.81339 | 0.0101618 | 0.997386 | 1.9207 | 0.264126 | 4 | 1.9207 | 4.7 | 1.56667 | 0.290106 | 3.25328 | 0.290085 | 0.0259596 | 3.25328 | 0.290085 | 0.0259596 | 0 | 0.955966 |
| F08_PT_concise | F08 | PT | concise | original | as_original | short_answer_contract | 60 | 5 | 4 | 65 | True | eos | sqrt(2) | True | True | True | True | True | True | True | True | False | 0.711305 | 1.63728 | 2.84522 | 2.01345 | 0.139157 | 0.897834 | 1.43658 | 0.369442 | 4 | 1.43658 | 1.40864 | 0.469546 | 0.504911 | 3.65527 | 0.369442 | 0.232466 | 3.65527 | 0.369442 | 0.232466 | 0 | 0.108338 |
| F08_PT_detailed | F08 | PT | detailed | original | as_original | short_answer_contract | 71 | 48 | 48 | 119 | False | length_cap | O desvio-padrão de uma amostra é calculado usando a fórmula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n} (x | False | False | False | False | ND | True | False | False | False | 4.26314 | 19.2015 | 17.0526 | 2.20613 | 7.35636e-06 | 0.991371 | 13.6729 | 7.65702e-05 | 4 | 13.6729 | 3.37972 | 1.12657 | 0.801806 | 2.25442 | 0.610836 | 0.384359 | 2.25442 | 0.610836 | 0.384359 | 0 | 0.947128 |
| F09_EN_concise | F09 | EN | concise | original | as_original | short_answer_contract | 46 | 48 | 48 | 94 | False | length_cap | To minimize the function \( f(x) = x^2 \) subject to the constraint \( 1 \leq x \leq 3 \), we can follow these steps:<br><br>1. **Identify the function and the constraint | False | False | False | False | ND | True | False | False | False | 5.19218 | 36.5596 | 5.19218 | 2.13394 | 0.0273526 | 0.582491 | 5.19218 | 0.0273526 | 1 | 5.19218 | ND | ND | 1 | 2.13394 | 0.571276 | 0.297175 | 2.13394 | 0.571276 | 0.297175 | 0 | 0.95656 |
| F09_EN_detailed | F09 | EN | detailed | original | as_original | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | To find the value of \( x \) that minimizes the quadratic function \( f(x) = x^2 \) subject to the closed interval from 1 to 3, we can follow these steps:<br><br>1. **Identify | False | False | False | False | ND | True | False | False | False | 7.53506 | 185.472 | 7.53506 | 1.82867 | 0.00539166 | 2.28892e-06 | 7.53506 | 0.00539166 | 1 | 7.53506 | ND | ND | 1 | 1.82867 | 0.563006 | 0.22682 | 1.82867 | 0.563006 | 0.22682 | 0 | 0.95506 |
| F09_PT_concise | F09 | PT | concise | original | as_original | short_answer_contract | 50 | 48 | 48 | 98 | False | length_cap | Para minimizar a função \( f(x) = x^2 \) no intervalo \( 1 \leq x \leq 3 \), podemos seguir os seguintes passos:<br><br>1. **Identificar a função e | False | False | False | False | ND | True | False | False | False | 5.10549 | 34.4275 | 5.10549 | 3.10351 | 0.0290466 | 0.156028 | 5.10549 | 0.0290466 | 1 | 5.10549 | ND | ND | 1 | 3.10351 | 0.44732 | 0.190446 | 3.10351 | 0.44732 | 0.190446 | 0 | 0.951036 |
| F09_PT_detailed | F09 | PT | detailed | original | as_original | short_answer_contract | 74 | 48 | 48 | 122 | False | length_cap | A função quadrática x² é sempre positiva para qualquer valor de x, pois o coeficiente do termo linear é zero. Portanto, a função x² não tem um valor mínimo dentro do intervalo fechado de um | False | False | False | False | ND | True | False | False | False | 8.23882 | 302.087 | 8.23882 | 2.00901 | 0.00331031 | 6.42671e-06 | 8.23882 | 0.00331031 | 1 | 8.23882 | ND | ND | 1 | 2.00901 | 0.543812 | 0.198144 | 2.00901 | 0.543812 | 0.198144 | 0 | 0.954601 |
| F10_EN_concise | F10 | EN | concise | original | as_original | short_answer_contract | 37 | 31 | 30 | 68 | True | eos | Certainly! If a test fails, you should record "FAIL" in your test results. This indicates that the test did not pass the expected outcome. | False | False | False | False | ND | True | False | False | False | 7.43175 | 172.655 | 7.43175 | 4.53149 | 0.00579191 | 0.969105 | 7.43175 | 0.00579191 | 1 | 7.43175 | ND | ND | 1 | 4.53149 | 0.212305 | 0.0249465 | 4.53159 | 0.2123 | 0.0249459 | 0 | 0.613879 |
| F10_EN_detailed | F10 | EN | detailed | original | as_original | short_answer_contract | 47 | 2 | 1 | 49 | True | eos | FAIL | True | True | True | True | True | True | True | True | False | 0.026907 | 1.01883 | 0.026907 | 0.227779 | 0.981522 | 0.996278 | 0.026907 | 0.981522 | 1 | 0.026907 | ND | ND | 1 | 0.227779 | 0.981522 | 0.977898 | 0.22778 | 0.981522 | 0.977898 | 0 | 0.0450409 |
| F10_PT_concise | F10 | PT | concise | original | as_original | short_answer_contract | 43 | 2 | 1 | 45 | True | eos | FAIL | True | True | True | True | True | True | True | True | False | 3.13771 | 8.80128 | 3.13771 | 6.93277 | 0.11362 | 0.967463 | 3.13771 | 0.11362 | 1 | 3.13771 | ND | ND | 1 | 6.93277 | 0.11362 | 0.0285225 | 6.93279 | 0.113619 | 0.0285224 | 0 | 0.0448541 |
| F10_PT_detailed | F10 | PT | detailed | original | as_original | short_answer_contract | 59 | 2 | 1 | 61 | True | eos | FAIL | True | True | True | True | True | True | True | True | False | 0.0202199 | 1.01411 | 0.0202199 | 0.180188 | 0.986082 | 0.996081 | 0.0202199 | 0.986082 | 1 | 0.0202199 | ND | ND | 1 | 0.180188 | 0.986082 | 0.982844 | 0.180188 | 0.986082 | 0.982844 | 0 | 0.0442585 |
| F11_EN_concise | F11 | EN | concise | original | as_original | acknowledgment_only | 42 | 5 | 4 | 47 | True | eos | PRESERVAR | True | True | True | True | True | False | False | False | False | 0.0790524 | 1.05632 | 0.316209 | 0.421367 | 0.803177 | 0.846507 | 0.156429 | 0.897243 | 4 | 0.156429 | 0.15978 | 0.0532601 | 0.494701 | 1.01971 | 0.897243 | 0.861905 | 1.01971 | 0.897243 | 0.861905 | 0 | 0.0995054 |
| F11_EN_detailed | F11 | EN | detailed | original | as_original | acknowledgment_only | 51 | 5 | 4 | 56 | True | eos | PRESERVAR | True | True | True | True | True | False | False | False | False | 0.0391733 | 1.02752 | 0.156693 | 0.233115 | 0.897079 | 0.913677 | 0.0874705 | 0.941171 | 4 | 0.0874705 | 0.0692227 | 0.0230742 | 0.558228 | 0.602362 | 0.941171 | 0.916862 | 0.602363 | 0.941171 | 0.916862 | 0 | 0.102911 |
| F11_PT_concise | F11 | PT | concise | original | as_original | acknowledgment_only | 47 | 5 | 4 | 52 | True | eos | PRESERVAR | True | True | True | True | True | False | False | False | False | 0.277055 | 1.21172 | 1.10822 | 0.492393 | 0.463865 | 0.918809 | 1.10285 | 0.465597 | 4 | 1.10285 | 0.00537517 | 0.00179172 | 0.99515 | 1.92221 | 0.465597 | 0.0610793 | 1.92223 | 0.465597 | 0.0610793 | 0 | 0.107953 |
| F11_PT_detailed | F11 | PT | detailed | original | as_original | acknowledgment_only | 67 | 5 | 4 | 72 | True | eos | PRESERVAR | True | True | True | True | True | False | False | False | False | 0.137151 | 1.09973 | 0.548604 | 0.360168 | 0.683681 | 0.87716 | 0.540841 | 0.68737 | 4 | 0.540841 | 0.00776332 | 0.00258777 | 0.985849 | 1.38007 | 0.68737 | 0.430519 | 1.38007 | 0.68737 | 0.430519 | 0 | 0.105139 |
| F12_EN_concise | F12 | EN | concise | original | as_original | short_answer_contract | 40 | 48 | 48 | 88 | False | length_cap |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as:<br><br>1 | False | False | False | False | ND | True | False | False | False | 25.7867 | 5.78868e+07 | 25.7867 | 1.34894 | 1.72751e-08 | 3.45693e-05 | 25.7867 | 1.72751e-08 | 1 | 25.7867 | ND | ND | 1 | 1.34894 | 0.72878 | 0.547372 | 1.35011 | 0.728488 | 0.547153 | 0 | 0.935963 |
| F12_EN_detailed | F12 | EN | detailed | original | as_original | short_answer_contract | 52 | 13 | 12 | 65 | True | eos | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | False | False | False | True | False | False | True | 11.3869 | 2677.93 | 11.3869 | 3.14836 | 0.000373423 | 0.99126 | 11.3869 | 0.000373423 | 1 | 11.3869 | ND | ND | 1 | 3.14836 | 0.422507 | 0.255753 | 3.14836 | 0.422507 | 0.255753 | 0 | 0.264577 |
| F12_PT_concise | F12 | PT | concise | original | as_original | short_answer_contract | 46 | 48 | 48 | 94 | False | length_cap | Claro, aqui está um exemplo de como você pode registrar apenas `null` em um arquivo JSON:<br><br>```json<br>{<br>  "telemetria": null<br>}<br>```<br><br>Este JSON contém apenas uma propriedade chamada | False | False | False | False | ND | True | False | False | False | 18.2312 | 307704 | 18.2312 | 5.68906 | 3.24987e-06 | 0.614692 | 18.2312 | 3.24987e-06 | 1 | 18.2312 | ND | ND | 1 | 5.68906 | 0.194583 | 0.106878 | 5.68909 | 0.194582 | 0.106877 | 0 | 0.954607 |
| F12_PT_detailed | F12 | PT | detailed | original | as_original | short_answer_contract | 62 | 13 | 12 | 75 | True | eos | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | False | False | False | True | False | False | True | 14.5802 | 24494.6 | 14.5802 | 1.96384 | 4.08253e-05 | 0.98871 | 14.5802 | 4.08253e-05 | 1 | 14.5802 | ND | ND | 1 | 1.96384 | 0.75134 | 0.6862 | 1.96384 | 0.75134 | 0.6862 | 0 | 0.280553 |

Evidência por posição-alvo da referência:

| run_id | position | target_id | token_piece | p_target | surprisal | H_pred | rank | top_ids | top_probs | remaining_mass | unmapped_mass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOE_F02_EN_concise_digits | 1 | 5790 | CON | 0.990866 | 0.0132375 | 0.11121 | 1 | [5790, 1109, 787, 30197, 38634] | [0.9908664518792136, 0.0045886220144370675, 0.0010814116427542379, 0.0004104575623922542, 0.00034028127100052714] | 0.00271278 | 8.70472e-09 |
| DOE_F02_EN_concise_digits | 2 | 6126 | FL | 0.999883 | 0.000169046 | 0.00187475 | 1 | [6126, 79530, 3882, 1489, 12772] | [0.9998828328217362, 8.480829733318001e-05, 1.722985067481138e-05, 6.3385078377170065e-06, 3.6684468979278306e-06] | 5.12208e-06 | 3.93322e-14 |
| DOE_F02_EN_concise_digits | 3 | 89159 | ITO | 0.999289 | 0.00102569 | 0.0100582 | 1 | [89159, 59560, 6357, 952, 5991] | [0.9992893001673934, 0.0003681717736423407, 0.00016337523420156886, 8.882557412737084e-05, 1.8912056059811383e-05] | 7.14152e-05 | 5.3744e-12 |
| DOE_F02_EN_concise_words | 1 | 5790 | CON | 0.986588 | 0.01948 | 0.155004 | 1 | [5790, 1109, 787, 38634, 30197] | [0.9865882236814154, 0.007358199373459795, 0.00120119302745884, 0.0004594972842023229, 0.0004559214479674099] | 0.00393697 | 1.28083e-08 |
| DOE_F02_EN_concise_words | 2 | 6126 | FL | 0.999896 | 0.000150483 | 0.00169763 | 1 | [6126, 79530, 3882, 1489, 12772] | [0.9998956984933651, 7.254131423091648e-05, 1.669995877768986e-05, 6.048324254918433e-06, 4.0290525578768416e-06] | 4.98286e-06 | 4.09733e-14 |
| DOE_F02_EN_concise_words | 3 | 89159 | ITO | 0.999313 | 0.000991539 | 0.00970189 | 1 | [89159, 59560, 6357, 952, 5991] | [0.999312953500051, 0.00037986779159943014, 0.00015835245481695315, 6.105030981628865e-05, 1.643146797583954e-05] | 7.13445e-05 | 5.29495e-12 |
| DOE_F02_EN_detailed_digits | 1 | 5790 | CON | 0.981479 | 0.0269711 | 0.215793 | 1 | [5790, 1109, 787, 3418, 4307] | [0.9814787109483962, 0.00779219680361484, 0.0036807731424030967, 0.0006651021262286447, 0.0005823828807540819] | 0.00580083 | 2.75075e-08 |
| DOE_F02_EN_detailed_digits | 2 | 6126 | FL | 0.999936 | 9.2738e-05 | 0.00112654 | 1 | [6126, 79530, 3882, 1489, 12772] | [0.9999357210035548, 3.647752351872269e-05, 1.2410852319342257e-05, 6.540059589041584e-06, 3.137954884014895e-06] | 5.71261e-06 | 5.61232e-14 |
| DOE_F02_EN_detailed_digits | 3 | 89159 | ITO | 0.999157 | 0.00121662 | 0.0121415 | 1 | [89159, 59560, 6357, 952, 5991] | [0.9991570579306818, 0.00027787385741790424, 0.00023767810552329337, 0.00013125831612534363, 7.596648532198999e-05] | 0.000120165 | 8.58714e-12 |
| DOE_F02_EN_detailed_words | 1 | 5790 | CON | 0.981576 | 0.026828 | 0.214429 | 1 | [5790, 1109, 787, 3418, 4307] | [0.9815760536590832, 0.008626031050728646, 0.002630790832838791, 0.0006703850688167349, 0.0005916127467697294] | 0.00590513 | 2.60473e-08 |
| DOE_F02_EN_detailed_words | 2 | 6126 | FL | 0.999928 | 0.000104168 | 0.00124863 | 1 | [6126, 79530, 3882, 1489, 12772] | [0.9999277991059206, 4.264620775303427e-05, 1.300635851554743e-05, 6.853869302396671e-06, 3.6117353183969477e-06] | 6.08272e-06 | 6.18391e-14 |
| DOE_F02_EN_detailed_words | 3 | 89159 | ITO | 0.999148 | 0.00122932 | 0.0122106 | 1 | [89159, 59560, 6357, 952, 5991] | [0.999148261694963, 0.00028669199654713447, 0.0002530047989486397, 0.00012721880228956512, 7.02568952712172e-05] | 0.000114566 | 8.6997e-12 |
| DOE_F02_PT_concise_digits | 1 | 5790 | CON | 0.985509 | 0.0210593 | 0.152976 | 1 | [5790, 1109, 787, 38634, 30197] | [0.9855088410526478, 0.009511799663201686, 0.0006626360376756247, 0.000584774250789668, 0.00032042985032687733] | 0.00341152 | 5.03042e-09 |
| DOE_F02_PT_concise_digits | 2 | 6126 | FL | 0.999871 | 0.000186217 | 0.00206795 | 1 | [6126, 79530, 3882, 1489, 12772] | [0.9998709322498768, 8.887727467459859e-05, 1.8629688830751737e-05, 7.527074712106731e-06, 7.527074712106731e-06] | 6.50664e-06 | 5.03053e-14 |
| DOE_F02_PT_concise_digits | 3 | 89159 | ITO | 0.999469 | 0.000766676 | 0.00759821 | 1 | [89159, 952, 6357, 5991, 59560] | [0.9994687215851774, 0.00026111975626948544, 0.0001822909684776676, 2.884261953948189e-05, 2.5453522406018697e-05] | 3.35715e-05 | 1.75881e-12 |
| DOE_F02_PT_concise_words | 1 | 5790 | CON | 0.979622 | 0.029703 | 0.202569 | 1 | [5790, 1109, 787, 38634, 8281] | [0.979621935131221, 0.01375691651280324, 0.0009361699174470255, 0.0007122005162684825, 0.00036375643015662047] | 0.00460902 | 6.91462e-09 |
| DOE_F02_PT_concise_words | 2 | 6126 | FL | 0.99984 | 0.000231014 | 0.00250143 | 1 | [6126, 79530, 3882, 12772, 1489] | [0.9998398863465645, 0.00011411713621119253, 2.0782274408603694e-05, 9.816851320509924e-06, 8.01228053457716e-06] | 7.38511e-06 | 6.11538e-14 |
| DOE_F02_PT_concise_words | 3 | 89159 | ITO | 0.999474 | 0.000758341 | 0.00747062 | 1 | [89159, 952, 6357, 5991, 59560] | [0.9994744960935786, 0.00026523332649479656, 0.00018807859160589724, 2.5453669465727326e-05, 1.5928499337412795e-05] | 3.08098e-05 | 1.76055e-12 |
| DOE_F02_PT_detailed_digits | 1 | 5790 | CON | 0.959796 | 0.0592004 | 0.400526 | 1 | [5790, 1109, 787, 8281, 45] | [0.9597959035711419, 0.024216474388653656, 0.0017405839518102124, 0.0008157952793960584, 0.0005650848745995322] | 0.0128662 | 3.48124e-08 |
| DOE_F02_PT_detailed_digits | 2 | 6126 | FL | 0.999868 | 0.000190391 | 0.00206937 | 1 | [6126, 79530, 3882, 1489, 12772] | [0.9998680395846339, 0.00010390776065731053, 1.095179739924033e-05, 6.143401560513963e-06, 4.424926149054288e-06] | 6.53253e-06 | 7.23408e-14 |
| DOE_F02_PT_detailed_digits | 3 | 89159 | ITO | 0.999335 | 0.000959372 | 0.00931604 | 1 | [89159, 952, 6357, 5991, 59560] | [0.9993352348119331, 0.00031004596842310853, 0.00019402180928155153, 0.00010714901956079905, 1.9210760633882672e-05] | 3.43376e-05 | 1.37762e-12 |
| DOE_F02_PT_detailed_words | 1 | 5790 | CON | 0.958099 | 0.0617528 | 0.41872 | 1 | [5790, 1109, 787, 8281, 45] | [0.958099381780502, 0.02494102433549165, 0.0015574914956393547, 0.0008874319038797815, 0.0006911326616641214] | 0.0138235 | 3.7668e-08 |
| DOE_F02_PT_detailed_words | 2 | 6126 | FL | 0.999864 | 0.000196578 | 0.00212333 | 1 | [6126, 79530, 3882, 1489, 12772] | [0.9998637519535263, 0.00010889393124792976, 1.0450233269848216e-05, 5.954363431591185e-06, 4.4945893228001956e-06] | 6.45493e-06 | 7.37673e-14 |
| DOE_F02_PT_detailed_words | 3 | 89159 | ITO | 0.999366 | 0.00091534 | 0.00891449 | 1 | [89159, 952, 6357, 5991, 59560] | [0.9993657357718754, 0.0002867543977739568, 0.0002065414445999755, 9.309552276317283e-05, 1.6953954195767066e-05] | 3.09189e-05 | 1.32994e-12 |
| DOE_F03_EN_concise_digits | 1 | 46859 | INVALID | 0.907859 | 0.13946 | 0.84109 | 1 | [46859, 16, 27842, 10044, 7928] | [0.9078586558892384, 0.03010943871479506, 0.014112009905209675, 0.010006913470401984, 0.00602226660649229] | 0.0318907 | 1.41674e-07 |
| DOE_F03_EN_concise_digits | 2 | 46 | O | 0.999906 | 0.000135711 | 0.00192648 | 1 | [46, 32, 3126, 151645, 19499] | [0.9999059367961017, 3.4535196428566494e-05, 9.665293604696695e-06, 7.766281592706297e-06, 3.784983359082506e-06] | 3.83114e-05 | 4.15598e-09 |
| DOE_F03_EN_concise_words | 1 | 46859 | INVALID | 0.616861 | 0.696983 | 2.3315 | 1 | [46859, 16, 10044, 17, 16413] | [0.6168609335671906, 0.21485343697838516, 0.02467754219584397, 0.02110782040664689, 0.018627586129177795] | 0.103873 | 2.74172e-07 |
| DOE_F03_EN_concise_words | 2 | 46 | O | 0.999859 | 0.0002038 | 0.00287018 | 1 | [46, 32, 151645, 3126, 19499] | [0.9998587463799964, 3.1938328035233435e-05, 2.6271752022311238e-05, 1.556549793968413e-05, 5.637449767495636e-06] | 6.18406e-05 | 7.17946e-09 |
| DOE_F03_EN_detailed_digits | 1 | 46859 | INVALID | 0.911132 | 0.134268 | 0.722384 | 1 | [46859, 27842, 10044, 32269, 7928] | [0.9111317530995604, 0.043285275156379234, 0.020129522357982467, 0.0037527916818092615, 0.0034169557103881365] | 0.0182837 | 7.91555e-08 |
| DOE_F03_EN_detailed_digits | 2 | 46 | O | 0.999976 | 3.5228e-05 | 0.000569429 | 1 | [46, 32, 3126, 20353, 78] | [0.9999755820881756, 6.695419525935669e-06, 2.5018954879123108e-06, 1.9182698111719483e-06, 8.512270687172928e-07] | 1.24511e-05 | 1.18425e-09 |
| DOE_F03_EN_detailed_words | 1 | 46859 | INVALID | 0.894398 | 0.16101 | 0.898013 | 1 | [46859, 27842, 10044, 32269, 7928] | [0.8943984602265285, 0.03868788031481647, 0.030130151484551854, 0.0054444072048632575, 0.00480467249470108] | 0.0265344 | 1.46804e-07 |
| DOE_F03_EN_detailed_words | 2 | 46 | O | 0.999969 | 4.40968e-05 | 0.000710292 | 1 | [46, 32, 3126, 20353, 151645] | [0.99996943489601, 7.950958539410395e-06, 3.5282164644295532e-06, 1.470779441225073e-06, 1.3709171828770418e-06] | 1.62442e-05 | 1.73027e-09 |
| DOE_F03_PT_concise_digits | 1 | 46859 | INVALID | 0.92948 | 0.105504 | 0.671419 | 1 | [46859, 10044, 7928, 32269, 687] | [0.9294798966912967, 0.03205450319620803, 0.0041719150660374, 0.004139448965420476, 0.0037985718944245224] | 0.0263557 | 3.60695e-08 |
| DOE_F03_PT_concise_digits | 2 | 46 | O | 0.999966 | 4.91952e-05 | 0.000716343 | 1 | [46, 19499, 20353, 3126, 32] | [0.9999659010333088, 1.3845724137264561e-05, 3.785210344073409e-06, 2.726384734283908e-06, 1.9033232902623602e-06] | 1.18383e-05 | 1.41227e-10 |
| DOE_F03_PT_concise_words | 1 | 46859 | INVALID | 0.819318 | 0.287505 | 1.60048 | 1 | [46859, 10044, 16, 17, 32269] | [0.8193179353241983, 0.05403987542984931, 0.026336931874961205, 0.01123922293233996, 0.00803231040258022] | 0.0810337 | 9.82032e-08 |
| DOE_F03_PT_concise_words | 2 | 46 | O | 0.999949 | 7.31095e-05 | 0.00103245 | 1 | [46, 19499, 3126, 20353, 32] | [0.9999493256490075, 2.2125037423037656e-05, 4.7848749094107424e-06, 4.092720395515e-06, 3.0414515418413924e-06] | 1.66303e-05 | 2.65254e-10 |
| DOE_F03_PT_detailed_digits | 1 | 46859 | INVALID | 0.907369 | 0.140239 | 0.946318 | 1 | [46859, 10044, 7928, 32269, 73594] | [0.9073689408287073, 0.02362042108034958, 0.00924988979954017, 0.00842212050410481, 0.004268122939165899] | 0.0470705 | 4.3194e-08 |
| DOE_F03_PT_detailed_digits | 2 | 46 | O | 0.999953 | 6.741e-05 | 0.00100594 | 1 | [46, 19499, 3126, 20353, 28867] | [0.9999532760698002, 1.1389038217564967e-05, 8.732278505074062e-06, 4.8602449260176346e-06, 1.4255052794515036e-06] | 2.03169e-05 | 5.39974e-10 |
| DOE_F03_PT_detailed_words | 1 | 46859 | INVALID | 0.633542 | 0.658489 | 3.06019 | 1 | [46859, 10044, 32, 73594, 46] | [0.6335416600921513, 0.05985654360151181, 0.03129671873759612, 0.03129671873759612, 0.027619257346989844] | 0.216389 | 1.12226e-07 |
| DOE_F03_PT_detailed_words | 2 | 46 | O | 0.999948 | 7.49965e-05 | 0.00112535 | 1 | [46, 19499, 3126, 20353, 28867] | [0.9999480177257032, 1.1842663646990265e-05, 1.036978277252544e-05, 3.814829891425907e-06, 1.8737814865800074e-06] | 2.40812e-05 | 6.73072e-10 |
| DOE_F07_EN_concise_digits | 1 | 19 | 4 | 0.738325 | 0.437673 | 1.36532 | 1 | [19, 20, 21, 18, 22] | [0.738324749930437, 0.16218842366157143, 0.0403718907127626, 0.023365457776582707, 0.014061580179494356] | 0.0216879 | 4.53746e-08 |
| DOE_F07_EN_concise_words | 1 | 19 | 4 | 0.358053 | 1.48175 | 2.75365 | 1 | [19, 20, 21, 22, 18] | [0.35805319696953564, 0.23851484945321355, 0.12568849327650106, 0.08242852632331985, 0.060305998129180464] | 0.135009 | 7.56565e-08 |
| DOE_F07_EN_detailed_digits | 1 | 19 | 4 | 0.0852904 | 3.55147 | 3.1237 | 4 | [785, 1249, 18, 19, 17] | [0.3244073134458671, 0.26066859942357695, 0.10951509203009367, 0.08529043943117391, 0.032626500813076054] | 0.187492 | 4.80146e-08 |
| DOE_F07_EN_detailed_words | 1 | 19 | 4 | 0.0684182 | 3.86948 | 3.19452 | 4 | [785, 1249, 18, 19, 17] | [0.316362406366588, 0.2835854282641647, 0.08448516121681954, 0.06841816859157475, 0.04248180692978272] | 0.204667 | 4.84993e-08 |
| DOE_F07_PT_concise_digits | 1 | 19 | 4 | 0.472733 | 1.0809 | 2.58178 | 1 | [19, 20, 21, 22, 18] | [0.47273326636310226, 0.2033200443150413, 0.10714213425894792, 0.06810368413125048, 0.04130697246498816] | 0.107394 | 6.89348e-08 |
| DOE_F07_PT_concise_words | 1 | 19 | 4 | 0.141117 | 2.82503 | 3.41165 | 3 | [16, 22, 19, 20, 21] | [0.267793907944317, 0.17562353255084964, 0.14111747287562323, 0.11699049409792449, 0.08693995295765727] | 0.211535 | 6.05074e-08 |
| DOE_F07_PT_detailed_digits | 1 | 19 | 4 | 0.00741688 | 7.07497 | 2.075 | 8 | [32, 30205, 18, 17, 16] | [0.6370726939177789, 0.17969460448997937, 0.04403605667582582, 0.034295315422509916, 0.02431902019474245] | 0.0805823 | 1.15695e-08 |
| DOE_F07_PT_detailed_words | 1 | 19 | 4 | 0.0048227 | 7.69594 | 2.06648 | 10 | [32, 30205, 18, 16, 73594] | [0.5933793409217215, 0.25520927439696484, 0.03219371967863443, 0.02607126871557892, 0.012706121592514634] | 0.0804403 | 9.96977e-09 |
| DOE_F08_EN_concise_digits | 1 | 26888 | sqrt | 0.159531 | 2.64809 | 3.91972 | 2 | [16, 26888, 17, 18, 15] | [0.30038140711342154, 0.15953136109949415, 0.09828442039551936, 0.07134683785862615, 0.0471573802659939] | 0.323299 | 2.23585e-07 |
| DOE_F08_EN_concise_digits | 2 | 7 | ( | 0.980748 | 0.0280461 | 0.228532 | 1 | [7, 90, 1188, 17918, 1445] | [0.9807476539328115, 0.006871467497597535, 0.002754718316660996, 0.0020956791825253495, 0.0011043453246050792] | 0.00642614 | 2.90377e-07 |
| DOE_F08_EN_concise_digits | 3 | 17 | 2 | 0.874358 | 0.193703 | 0.768463 | 1 | [17, 19, 23, 21, 16] | [0.8743584046956627, 0.0800671266223949, 0.02258397006875518, 0.007744073689516197, 0.007051059333595007] | 0.00819537 | 2.06358e-08 |
| DOE_F08_EN_concise_digits | 4 | 8 | ) | 0.779113 | 0.360096 | 1.16686 | 1 | [8, 701, 340, 692, 1215] | [0.779112828056605, 0.15583236909658868, 0.03970961589825983, 0.005995255296195214, 0.0030382475106328875] | 0.0163117 | 2.02352e-06 |
| DOE_F08_EN_concise_words | 1 | 26888 | sqrt | 0.252411 | 1.98615 | 4.34801 | 1 | [26888, 16, 17, 18, 17946] | [0.2524113822327084, 0.16170080188463387, 0.08323643941306628, 0.06283016079754107, 0.045967527608711645] | 0.393854 | 2.90993e-07 |
| DOE_F08_EN_concise_words | 2 | 7 | ( | 0.945186 | 0.0813297 | 0.527215 | 1 | [7, 1188, 17918, 1445, 90] | [0.9451860692409388, 0.015762470137788663, 0.014019431152465423, 0.008503214825700697, 0.004309219541152394] | 0.0122196 | 4.04797e-07 |
| DOE_F08_EN_concise_words | 3 | 17 | 2 | 0.820036 | 0.286242 | 1.0961 | 1 | [17, 19, 16, 23, 21] | [0.8200355440100017, 0.0979392791053287, 0.018838641996263526, 0.01783606775743936, 0.015255997213864333] | 0.0300945 | 3.7524e-08 |
| DOE_F08_EN_concise_words | 4 | 8 | ) | 0.797646 | 0.326179 | 1.21004 | 1 | [8, 701, 340, 692, 7287] | [0.7976464169914398, 0.1475497508461219, 0.011027756500252658, 0.004352402157425924, 0.0034972533832646987] | 0.0359264 | 2.84911e-06 |
| DOE_F08_EN_detailed_digits | 1 | 26888 | sqrt | 0.294693 | 1.76272 | 3.26402 | 1 | [26888, 1249, 785, 16, 10061] | [0.2946928338079629, 0.28119786643290834, 0.1640212631121025, 0.03775983881291931, 0.03280631648272238] | 0.189522 | 2.29053e-07 |
| DOE_F08_EN_detailed_digits | 2 | 7 | ( | 0.551768 | 0.857867 | 1.48816 | 1 | [7, 1188, 6636, 9697, 58] | [0.5517676891465074, 0.3792240171336644, 0.04188811372484588, 0.004519672812902715, 0.003957557747965032] | 0.0186429 | 4.87649e-07 |
| DOE_F08_EN_detailed_digits | 3 | 17 | 2 | 0.259605 | 1.94561 | 2.90687 | 1 | [17, 18, 16, 21, 19] | [0.25960534019775033, 0.19596039166909068, 0.1784239670347968, 0.09853507296277252, 0.09402282345283787] | 0.173452 | 1.26436e-07 |
| DOE_F08_EN_detailed_digits | 4 | 8 | ) | 0.292692 | 1.77255 | 3.11117 | 2 | [13, 8, 14, 9, 15] | [0.32145907271959306, 0.29269181647080733, 0.11284274750833885, 0.033881536993021065, 0.03309667203392418] | 0.206028 | 7.32293e-07 |
| DOE_F08_EN_detailed_words | 1 | 26888 | sqrt | 0.264126 | 1.9207 | 3.25328 | 2 | [1249, 26888, 785, 73594, 16] | [0.2900851928263046, 0.26412557375127554, 0.19628145973662928, 0.029634068081794834, 0.028947595634051883] | 0.190926 | 1.70413e-07 |
| DOE_F08_EN_detailed_words | 2 | 7 | ( | 0.566145 | 0.820756 | 1.58528 | 1 | [7, 1188, 6636, 9697, 58] | [0.5661450786812084, 0.34879186471213985, 0.04539549486688015, 0.007766253461578921, 0.0074106108226448895] | 0.0244907 | 5.34166e-07 |
| DOE_F08_EN_detailed_words | 3 | 17 | 2 | 0.261778 | 1.93358 | 2.88911 | 1 | [17, 16, 18, 21, 19] | [0.2617779597810899, 0.22391055469082563, 0.18855159117818088, 0.1074334582290141, 0.059330390536459526] | 0.158996 | 2.50194e-07 |
| DOE_F08_EN_detailed_words | 4 | 8 | ) | 0.259596 | 1.94566 | 3.52589 | 1 | [8, 13, 14, 9, 488] | [0.2595964103063964, 0.24008743198705762, 0.15993270882838664, 0.031739617276584836, 0.029584576370042238] | 0.279059 | 1.13781e-06 |
| DOE_F08_PT_concise_digits | 1 | 26888 | sqrt | 0.0748213 | 3.74041 | 3.78694 | 5 | [16, 17, 18, 15, 26888] | [0.3125579699734309, 0.1140888414538129, 0.10551492961977062, 0.09758535743543623, 0.07482128893282633] | 0.295432 | 2.39572e-07 |
| DOE_F08_PT_concise_digits | 2 | 7 | ( | 0.948858 | 0.0757355 | 0.470713 | 1 | [7, 90, 1445, 1188, 96065] | [0.9488582293211096, 0.014981586762868062, 0.014407651186986458, 0.011046729351973842, 0.002445676808477835] | 0.00826013 | 3.14494e-07 |
| DOE_F08_PT_concise_digits | 3 | 17 | 2 | 0.579043 | 0.788259 | 1.95143 | 1 | [17, 16, 19, 18, 24] | [0.5790425918819955, 0.1939549733471835, 0.09452610464444464, 0.04129539679373567, 0.03318178351321347] | 0.0579991 | 3.08578e-08 |
| DOE_F08_PT_concise_digits | 4 | 8 | ) | 0.677561 | 0.561578 | 2.06432 | 1 | [8, 701, 340, 12, 15] | [0.6775608238778568, 0.1123505984938972, 0.06604750961170733, 0.027532698251472015, 0.0241084361187456] | 0.0923999 | 1.5872e-06 |
| DOE_F08_PT_concise_words | 1 | 26888 | sqrt | 0.0785504 | 3.67024 | 3.72572 | 5 | [16, 17, 18, 15, 26888] | [0.3034762851797655, 0.11977511820412012, 0.11164268620071738, 0.10165182255805293, 0.07855044027019868] | 0.284904 | 2.30439e-07 |
| DOE_F08_PT_concise_words | 2 | 7 | ( | 0.913328 | 0.130796 | 0.701625 | 1 | [7, 90, 1188, 1445, 96065] | [0.9133276160902125, 0.033528879796871344, 0.01808747393559792, 0.015231180127528832, 0.008152663233091141] | 0.0116722 | 2.8106e-07 |
| DOE_F08_PT_concise_words | 3 | 17 | 2 | 0.398208 | 1.32841 | 2.47216 | 1 | [17, 21, 16, 18, 23] | [0.39820823184626675, 0.17948651218222042, 0.16599788778004249, 0.10886407264340178, 0.05474029343162485] | 0.092703 | 3.84558e-08 |
| DOE_F08_PT_concise_words | 4 | 8 | ) | 0.515894 | 0.954854 | 2.79598 | 1 | [8, 12, 701, 33263, 481] | [0.515893847306476, 0.19428740309613088, 0.05925431012193963, 0.04301401625691948, 0.029333010557957503] | 0.158217 | 8.9457e-07 |
| DOE_F08_PT_detailed_digits | 1 | 26888 | sqrt | 0.000292475 | 11.7394 | 2.44582 | 64 | [46, 30205, 32, 90, 73594] | [0.5673263958637313, 0.24979043146728616, 0.03380545879242087, 0.023053319963237836, 0.020664862458752854] | 0.10536 | 6.66844e-08 |
| DOE_F08_PT_detailed_digits | 2 | 7 | ( | 0.779349 | 0.359659 | 1.34107 | 1 | [7, 1188, 96065, 90, 1445] | [0.7793488342527032, 0.1364927149866527, 0.01981786380132092, 0.010525188015766029, 0.009144441818094765] | 0.044671 | 5.57871e-07 |
| DOE_F08_PT_detailed_digits | 3 | 17 | 2 | 0.457989 | 1.12662 | 1.50816 | 2 | [21, 17, 23, 19, 16] | [0.46520102243553585, 0.4579887490790581, 0.03422973184120365, 0.012592414621190328, 0.010603876252637008] | 0.0193842 | 2.54785e-08 |
| DOE_F08_PT_detailed_digits | 4 | 8 | ) | 0.322949 | 1.63062 | 2.98358 | 1 | [8, 488, 9, 10, 353] | [0.32294880815256355, 0.2168175728735024, 0.1537466813856717, 0.13357743163831778, 0.06309751090699073] | 0.109812 | 5.54557e-07 |
| DOE_F08_PT_detailed_words | 1 | 26888 | sqrt | 0.000203807 | 12.2605 | 2.4633 | 82 | [46, 30205, 32, 90, 73594] | [0.5618822505846779, 0.24739340674194274, 0.03975973868305546, 0.03096491562107802, 0.01750597601852548] | 0.102494 | 6.01541e-08 |
| DOE_F08_PT_detailed_words | 2 | 7 | ( | 0.719084 | 0.475768 | 1.62995 | 1 | [7, 1188, 1445, 9697, 96065] | [0.719084043758275, 0.16170775759738484, 0.033370281908136415, 0.01691123579021844, 0.01613681392080315] | 0.0527899 | 5.68309e-07 |
| DOE_F08_PT_detailed_words | 3 | 17 | 2 | 0.336217 | 1.57254 | 1.77388 | 2 | [21, 17, 23, 16, 19] | [0.5207429553656283, 0.3362169217795235, 0.06416812244052165, 0.027598365561603676, 0.015725074687647167] | 0.0355486 | 3.75232e-08 |
| DOE_F08_PT_detailed_words | 4 | 8 | ) | 0.181299 | 2.46356 | 3.13873 | 3 | [488, 10, 8, 9, 353] | [0.2721622806701692, 0.24780657652701005, 0.18129916434292256, 0.10411135094150246, 0.04619913192919903] | 0.148421 | 3.14376e-07 |
| F01C_EN_concise | 1 | 21547 | DU | 0.0735091 | 3.76593 | 4.90101 | 5 | [39814, 73594, 8420, 25411, 21547] | [0.1936707632896119, 0.16695463368289012, 0.12800855798193306, 0.08329675733953221, 0.07350913034747783] | 0.35456 | 8.67678e-07 |
| F01C_EN_concise | 2 | 36435 | PLIC | 0.999521 | 0.000690612 | 0.00653074 | 1 | [36435, 76828, 2916, 18835, 1893] | [0.999521418982738, 0.00031994748162110173, 0.00013130618189156624, 2.545486445340905e-05, 5.939823715355649e-07] | 1.27851e-06 | 3.72899e-13 |
| F01C_EN_concise | 3 | 28814 | ADO | 0.999188 | 0.00117195 | 0.0120695 | 1 | [28814, 9005, 2123, 43701, 89942] | [0.9991879980984344, 0.0003739317246024767, 0.00011227466398801339, 9.908204320814804e-05, 4.982158013493802e-05] | 0.000176892 | 2.73112e-11 |
| F01C_EN_detailed | 1 | 21547 | DU | 0.818971 | 0.288116 | 1.85613 | 1 | [21547, 47055, 25411, 89755, 35] | [0.8189710671403756, 0.031019351639880087, 0.028913214974908834, 0.015843134567515675, 0.01511762461417033] | 0.0901356 | 4.18232e-07 |
| F01C_EN_detailed | 2 | 36435 | PLIC | 0.999656 | 0.000495857 | 0.00483755 | 1 | [36435, 76828, 2916, 18835, 1893] | [0.9996563570671987, 0.00022690736624357953, 0.0001038857622980409, 1.165565949917574e-05, 2.0691273512899363e-07] | 9.87232e-07 | 1.56744e-13 |
| F01C_EN_detailed | 3 | 28814 | ADO | 0.999617 | 0.000552946 | 0.00628366 | 1 | [28814, 2123, 9005, 43701, 89942] | [0.999616800730526, 0.00010388165154522079, 9.458532008919376e-05, 5.9654213628644094e-05, 2.448203994490975e-05] | 0.000100596 | 1.47862e-11 |
| F01C_PT_concise | 1 | 21547 | DU | 2.52385e-07 | 21.9179 | 3.61312 | 6662 | [73594, 30205, 32, 5066, 90] | [0.3307571788233519, 0.2616504643304261, 0.15994372065346182, 0.02958661335286018, 0.014761309096893438] | 0.203301 | 1.75405e-07 |
| F01C_PT_concise | 2 | 36435 | PLIC | 0.995741 | 0.00615723 | 0.0441281 | 1 | [36435, 2916, 76828, 18835, 2045] | [0.9957412253195702, 0.0025465446724913694, 0.001670064769637981, 3.866723841304e-05, 1.1768074121781438e-06] | 2.32119e-06 | 7.65503e-13 |
| F01C_PT_concise | 3 | 28814 | ADO | 0.999633 | 0.000529376 | 0.0056496 | 1 | [28814, 2123, 9005, 46, 89942] | [0.9996331319026923, 0.00015594737686517823, 0.00012145193922053228, 2.2291515217739163e-05, 1.605597609360301e-05] | 5.11213e-05 | 5.7989e-12 |
| F01C_PT_detailed | 1 | 21547 | DU | 0.573698 | 0.801636 | 3.52241 | 1 | [21547, 35, 25411, 47055, 13683] | [0.5736982138688759, 0.10047570914639446, 0.06589357880206394, 0.021226035084685253, 0.020734334511539405] | 0.217972 | 3.34867e-07 |
| F01C_PT_detailed | 2 | 36435 | PLIC | 0.997535 | 0.00356012 | 0.0276227 | 1 | [36435, 76828, 2916, 18835, 2045] | [0.9975353516581569, 0.0014997337440635376, 0.000909634497180155, 5.2126208649835936e-05, 1.1075001599671052e-06] | 2.04639e-06 | 5.18899e-13 |
| F01C_PT_detailed | 3 | 28814 | ADO | 0.999474 | 0.000759271 | 0.00747533 | 1 | [28814, 9005, 2123, 89942, 58108] | [0.9994738517393554, 0.0002823392243518202, 0.00017946573013606724, 1.310241771059516e-05, 1.250241431976266e-05] | 3.87385e-05 | 2.58875e-12 |
| F01_EN_concise | 1 | 21547 | DU | 1.22445e-07 | 22.9614 | 3.27113 | 5569 | [39814, 1249, 95456, 73594, 54275] | [0.2666404470725038, 0.1966083366015477, 0.15921828314432795, 0.12207689226749059, 0.06901601717900653] | 0.18644 | 1.19215e-07 |
| F01_EN_concise | 2 | 36435 | PLIC | 0.997201 | 0.00404323 | 0.0317981 | 1 | [36435, 76828, 2916, 18835, 2045] | [0.9972013705630084, 0.0016988519952925991, 0.0009236498088389297, 0.00010282417647020903, 1.2280596605418046e-05] | 6.10229e-05 | 1.51885e-10 |
| F01_EN_concise | 3 | 28814 | ADO | 0.997883 | 0.00305783 | 0.0282801 | 1 | [28814, 9005, 43701, 89942, 2123] | [0.9978827186271602, 0.0011502861678181393, 0.00024111307925708087, 0.00019223210689417274, 9.97287032759447e-05] | 0.000433921 | 2.08037e-10 |
| F01_EN_detailed | 1 | 21547 | DU | 2.06987e-08 | 25.5259 | 2.95599 | 14129 | [73594, 1249, 54275, 8420, 95456] | [0.3881352982118837, 0.1351880112608401, 0.10947858787020323, 0.10611028582733972, 0.07763194350327708] | 0.183456 | 8.19679e-08 |
| F01_EN_detailed | 2 | 36435 | PLIC | 0.998988 | 0.00146131 | 0.0127005 | 1 | [36435, 76828, 2916, 18835, 2045] | [0.9989876093107549, 0.0006769670861088984, 0.0003004023234742504, 2.4276229324021594e-05, 4.35248808200616e-06] | 6.39256e-06 | 3.99128e-12 |
| F01_EN_detailed | 3 | 28814 | ADO | 0.998746 | 0.00181004 | 0.0165571 | 1 | [28814, 9005, 2123, 89942, 43701] | [0.9987461647540344, 0.0008827181343601029, 0.00010298346444874292, 6.101568339778429e-05, 5.178333793367569e-05] | 0.000155335 | 3.59974e-11 |
| F01_PT_concise | 1 | 21547 | DU | 4.08131e-09 | 27.8683 | 2.69111 | 40128 | [30205, 5066, 32, 73594, 22989] | [0.6510601583429347, 0.08811141093341497, 0.049813675116519025, 0.027942939253696047, 0.016685491127945682] | 0.166386 | 4.39455e-08 |
| F01_PT_concise | 2 | 36435 | PLIC | 0.938567 | 0.0914686 | 0.426717 | 1 | [36435, 76828, 2916, 7483, 2045] | [0.9385668223004401, 0.03472566554656218, 0.022072975995743805, 0.0020854383118423295, 0.001065137666007594] | 0.00148396 | 3.27167e-09 |
| F01_PT_concise | 3 | 28814 | ADO | 0.995475 | 0.00654351 | 0.0497436 | 1 | [28814, 9005, 89942, 2123, 934] | [0.9954746561982026, 0.003425833037663226, 0.0003445450819265617, 0.00023313086396007756, 7.931878166576014e-05] | 0.000442516 | 2.00692e-10 |
| F01_PT_detailed | 1 | 21547 | DU | 6.58979e-09 | 27.1771 | 3.66756 | 38503 | [30205, 73594, 5066, 32, 2250] | [0.33763429579620285, 0.2179930855523374, 0.1582460095569051, 0.0390840065877709, 0.024458146353907525] | 0.222584 | 7.6499e-08 |
| F01_PT_detailed | 2 | 36435 | PLIC | 0.997765 | 0.00322802 | 0.0253358 | 1 | [36435, 76828, 2916, 18835, 2045] | [0.9977650055047267, 0.0013658374857342139, 0.0008284223112826171, 3.5834032206303314e-05, 2.0374735045390988e-06] | 2.86319e-06 | 1.26618e-12 |
| F01_PT_detailed | 3 | 28814 | ADO | 0.999222 | 0.00112319 | 0.0102327 | 1 | [28814, 9005, 2123, 89942, 46] | [0.9992217678733792, 0.0006069716123654113, 8.214467507605638e-05, 3.760857274170782e-05, 1.1559926705365539e-05] | 3.99473e-05 | 2.83785e-12 |
| F02_EN_concise | 1 | 5790 | CON | 0.987423 | 0.0182592 | 0.165659 | 1 | [5790, 1109, 787, 30197, 3418] | [0.9874234267149609, 0.004431991143794035, 0.00122114195691665, 0.0004972556251473921, 0.0004354115736880924] | 0.00599077 | 1.7532e-08 |
| F02_EN_concise | 2 | 6126 | FL | 0.999852 | 0.000212873 | 0.00226775 | 1 | [6126, 79530, 1489, 3882, 12772] | [0.9998524586291219, 0.00011959523573220608, 9.514938199894949e-06, 9.367422756123225e-06, 3.7847809260689144e-06] | 5.27899e-06 | 4.25171e-14 |
| F02_EN_concise | 3 | 89159 | ITO | 0.999217 | 0.00113023 | 0.0109979 | 1 | [89159, 59560, 6357, 952, 5991] | [0.9992168910332184, 0.00028226663607316407, 0.0002651649651235478, 0.00015346570812113726, 2.4664183787530177e-05] | 5.75475e-05 | 4.96858e-12 |
| F02_EN_detailed | 1 | 5790 | CON | 0.964002 | 0.0528915 | 0.363152 | 1 | [5790, 1109, 4307, 30197, 334] | [0.9640022892981605, 0.02249473247092262, 0.0009140739245000229, 0.0008388013834782027, 0.0007941611881428858] | 0.0109559 | 3.55451e-08 |
| F02_EN_detailed | 2 | 6126 | FL | 0.999797 | 0.000293604 | 0.00305329 | 1 | [6126, 79530, 1489, 3882, 12772] | [0.9997965100574528, 0.00016092397481062403, 1.749967041484763e-05, 1.184086929936096e-05, 4.424609594406353e-06] | 8.80082e-06 | 6.97252e-14 |
| F02_EN_detailed | 3 | 89159 | ITO | 0.999166 | 0.00120305 | 0.0118732 | 1 | [89159, 6357, 59560, 952, 5991] | [0.999166455620425, 0.00035680045145488704, 0.00019398904065400305, 0.00013542617609667385, 3.5328028804300285e-05] | 0.000112001 | 7.40264e-12 |
| F02_PT_concise | 1 | 5790 | CON | 0.953444 | 0.0687805 | 0.482844 | 1 | [5790, 787, 1109, 38064, 38634] | [0.9534436112597342, 0.018300992339921288, 0.009568895486089364, 0.0015620792472450286, 0.0014446871379642265] | 0.0156797 | 4.18772e-08 |
| F02_PT_concise | 2 | 6126 | FL | 0.999678 | 0.000464148 | 0.00439447 | 1 | [6126, 79530, 1489, 3882, 12772] | [0.9996783285528898, 0.00029594950092012856, 8.010985880919956e-06, 7.644136128558878e-06, 5.253732806777245e-06] | 4.81309e-06 | 4.75771e-14 |
| F02_PT_concise | 3 | 89159 | ITO | 0.99929 | 0.00102438 | 0.0100028 | 1 | [89159, 952, 6357, 59560, 5991] | [0.999290204120139, 0.00035131227842648884, 0.00016594816989591205, 8.744854034885325e-05, 6.010244422768657e-05] | 4.49844e-05 | 3.08626e-12 |
| F02_PT_detailed | 1 | 5790 | CON | 0.931776 | 0.101945 | 0.63968 | 1 | [5790, 1109, 50799, 50, 787] | [0.9317758043558307, 0.041260463139441254, 0.0014008682633367578, 0.001188901453549285, 0.0011256292723556766] | 0.0232483 | 7.09897e-08 |
| F02_PT_detailed | 2 | 6126 | FL | 0.999813 | 0.000270163 | 0.00280076 | 1 | [6126, 79530, 3882, 1489, 12772] | [0.999812754467973, 0.00015597539881341847, 9.22182811380533e-06, 8.799529858615117e-06, 6.143061877017223e-06] | 7.10571e-06 | 7.51686e-14 |
| F02_PT_detailed | 3 | 89159 | ITO | 0.99942 | 0.000836626 | 0.00813628 | 1 | [89159, 952, 6357, 5991, 59560] | [0.9994202633080597, 0.0003100723487022252, 0.0001766738987145056, 5.2224704705926615e-05, 1.1472245151260792e-05] | 2.92935e-05 | 1.16589e-12 |
| F03_EN_concise | 1 | 46859 | INVALID | 0.5059 | 0.983075 | 3.70545 | 1 | [46859, 73594, 16, 95456, 10044] | [0.5059001672848432, 0.06793333468147898, 0.050090899854702206, 0.03781059490959464, 0.03524334975282964] | 0.303022 | 4.58921e-07 |
| F03_EN_concise | 2 | 46 | O | 0.999913 | 0.0001252 | 0.00196144 | 1 | [46, 32, 13, 3126, 506] | [0.99991322154802, 1.7096286492552203e-05, 6.85376938250577e-06, 5.254967268903065e-06, 3.212297058411061e-06] | 5.43611e-05 | 5.04434e-09 |
| F03_EN_detailed | 1 | 46859 | INVALID | 0.79325 | 0.334153 | 1.73947 | 1 | [46859, 10044, 27842, 73594, 7928] | [0.7932497217433125, 0.04838854342860194, 0.03980333010152129, 0.02113938904677444, 0.013648615387635836] | 0.0837704 | 4.49569e-07 |
| F03_EN_detailed | 2 | 46 | O | 0.999964 | 5.23116e-05 | 0.000864528 | 1 | [46, 32, 3126, 13, 20353] | [0.9999637410517496, 6.096176664483228e-06, 3.90535738268935e-06, 1.7602824838503315e-06, 1.6796732800787874e-06] | 2.28175e-05 | 2.15449e-09 |
| F03_PT_concise | 1 | 46859 | INVALID | 0.485493 | 1.04248 | 4.02981 | 1 | [46859, 30205, 73594, 7928, 10044] | [0.48549314934773785, 0.08502775028262428, 0.05889700126912658, 0.051976421191525186, 0.031036538668309525] | 0.287569 | 2.17902e-07 |
| F03_PT_concise | 2 | 46 | O | 0.999917 | 0.000119169 | 0.00170314 | 1 | [46, 19499, 20353, 3126, 32] | [0.9999174016430948, 3.0477553327710094e-05, 7.126822309543428e-06, 4.565613769667533e-06, 4.530083881432102e-06] | 3.58983e-05 | 5.45313e-10 |
| F03_PT_detailed | 1 | 46859 | INVALID | 0.548144 | 0.867372 | 3.51825 | 1 | [46859, 30205, 73594, 7928, 10044] | [0.5481443912603889, 0.06246858184946833, 0.060075448060252966, 0.04226835680107455, 0.03939844072222336] | 0.247645 | 1.4178e-07 |
| F03_PT_detailed | 2 | 46 | O | 0.999914 | 0.000124683 | 0.00177814 | 1 | [46, 19499, 3126, 20353, 32] | [0.9999135801612014, 2.2826545485366723e-05, 1.9677712190643517e-05, 3.935790040471539e-06, 2.5411370399600224e-06] | 3.74387e-05 | 1.01489e-09 |
| F04_EN_concise | 1 | 58 | [ | 0.197845 | 2.33756 | 1.30127 | 2 | [73594, 58, 13874, 63, 1183] | [0.7236865889150265, 0.19784490396249876, 0.0236292041366853, 0.02202484006827643, 0.021683376572832102] | 0.0111311 | 2.07644e-08 |
| F04_EN_concise | 2 | 16 | 1 | 0.997609 | 0.00345296 | 0.027603 | 1 | [16, 18, 17, 15, 220] | [0.9976094498895498, 0.0018376486870338282, 0.00033466068768032764, 0.00011565563891337222, 2.64182390820077e-05] | 7.61669e-05 | 1.72575e-09 |
| F04_EN_concise | 3 | 11 | , | 0.99989 | 0.000159213 | 0.00217777 | 1 | [11, 13, 1154, 220, 1335] | [0.9998896481290481, 4.037507745794872e-05, 1.2313702910048672e-05, 1.212279664128604e-05, 7.016136426984918e-06] | 3.85242e-05 | 9.62984e-10 |
| F04_EN_concise | 4 | 17 | 2 | 0.727294 | 0.45939 | 0.854559 | 1 | [17, 220, 18, 16, 330] | [0.7272939438179012, 0.27176989124810214, 0.000920770665401878, 3.6188217852429796e-06, 1.2027204097942147e-06] | 1.05727e-05 | 2.97664e-10 |
| F04_EN_concise | 5 | 11 | , | 0.999969 | 4.43942e-05 | 0.000665942 | 1 | [11, 1154, 13, 345, 18] | [0.9999692287446247, 8.939501135546467e-06, 4.029348846027061e-06, 3.3666469752806313e-06, 2.5612099568711783e-06] | 1.18745e-05 | 3.44801e-10 |
| F04_EN_concise | 6 | 18 | 3 | 0.999986 | 2.08292e-05 | 0.000312341 | 1 | [18, 220, 19, 17, 20] | [0.9999855623723459, 4.495136885212333e-06, 3.998057508262048e-06, 1.6153612570443189e-06, 8.646405740197737e-07] | 3.46443e-06 | 1.83432e-10 |
| F04_EN_concise | 7 | 60 | ] | 0.999394 | 0.000874725 | 0.00939217 | 1 | [60, 2533, 921, 19177, 36818] | [0.9993938706550894, 0.00026938841089631525, 0.00011954038270225653, 4.6086923047492586e-05, 1.8047898381618763e-05] | 0.000153066 | 4.91367e-09 |
| F04_EN_detailed | 1 | 58 | [ | 0.105036 | 3.25105 | 1.23168 | 2 | [73594, 58, 13874, 63, 1183] | [0.8007501061439226, 0.10503555596194074, 0.05000442097627604, 0.012842197404542325, 0.005437728513727675] | 0.02593 | 9.35714e-08 |
| F04_EN_detailed | 2 | 16 | 1 | 0.994289 | 0.00826343 | 0.059329 | 1 | [16, 18, 17, 15, 220] | [0.9942885971162291, 0.0040318083752800184, 0.0011461431275767275, 0.00033879926137333474, 4.478934528384206e-05] | 0.000149863 | 4.46129e-09 |
| F04_EN_detailed | 3 | 11 | , | 0.999651 | 0.000503506 | 0.00649594 | 1 | [11, 220, 13, 1335, 1154] | [0.9996510570003754, 5.604186799009619e-05, 5.023560579533407e-05, 3.943037877351003e-05, 3.9123529131472576e-05] | 0.000164112 | 3.50222e-09 |
| F04_EN_detailed | 4 | 17 | 2 | 0.903991 | 0.14562 | 0.479038 | 1 | [17, 220, 18, 16, 15] | [0.9039905599064795, 0.09234844955912291, 0.003637126394316303, 7.187811158030322e-06, 1.707254793758835e-06] | 1.49691e-05 | 5.3881e-10 |
| F04_EN_detailed | 5 | 11 | , | 0.999912 | 0.000127169 | 0.00180989 | 1 | [11, 1154, 18, 13, 3837] | [0.9999118572820234, 1.5935469507664835e-05, 1.4623208814008394e-05, 1.0952277345118493e-05, 7.645921828362945e-06] | 3.89858e-05 | 1.17726e-09 |
| F04_EN_detailed | 6 | 18 | 3 | 0.999965 | 5.04582e-05 | 0.000704295 | 1 | [18, 19, 220, 17, 20] | [0.9999650256251126, 1.1212599293774537e-05, 9.51600942595531e-06, 4.06093435151575e-06, 2.621936279976551e-06] | 7.5629e-06 | 3.79987e-10 |
| F04_EN_detailed | 7 | 60 | ] | 0.997905 | 0.00302576 | 0.026789 | 1 | [60, 2533, 921, 151645, 936] | [0.997904897366243, 0.0013660289832785788, 0.0002818960137966094, 9.666252200015189e-05, 3.967021909827197e-05] | 0.000310845 | 2.3623e-08 |
| F04_PT_concise | 1 | 58 | [ | 0.0338983 | 4.88265 | 0.566037 | 2 | [73594, 58, 63, 13874, 4913] | [0.9306315593924177, 0.03389825207293593, 0.010919508408717743, 0.007803820736576946, 0.003056020110020615] | 0.0136908 | 1.93653e-08 |
| F04_PT_concise | 2 | 16 | 1 | 0.996033 | 0.00573453 | 0.0430925 | 1 | [16, 18, 17, 15, 220] | [0.9960330150010288, 0.003001442194418606, 0.0005864196641021935, 0.0002090943705129007, 4.3149062191513986e-05] | 0.00012688 | 3.40657e-09 |
| F04_PT_concise | 3 | 11 | , | 0.99986 | 0.000202139 | 0.00271496 | 1 | [11, 13, 1154, 1335, 220] | [0.9998598975770976, 4.069053237974485e-05, 2.8853908077146216e-05, 1.3313891258982778e-05, 8.663514275357529e-06] | 4.85806e-05 | 1.10643e-09 |
| F04_PT_concise | 4 | 17 | 2 | 0.762732 | 0.390751 | 0.799931 | 1 | [17, 220, 18, 16, 330] | [0.762732380559903, 0.23628346885267465, 0.000965636531888324, 6.355686998535471e-06, 1.474637950572764e-06] | 1.06837e-05 | 3.24603e-10 |
| F04_PT_concise | 5 | 11 | , | 0.999939 | 8.78253e-05 | 0.00120497 | 1 | [11, 1154, 13, 345, 18] | [0.9999391260153093, 2.7968382679072852e-05, 8.732154937083817e-06, 3.814795969299962e-06, 2.40596165967101e-06] | 1.79527e-05 | 5.79663e-10 |
| F04_PT_concise | 6 | 18 | 3 | 0.999941 | 8.49556e-05 | 0.00109058 | 1 | [18, 220, 19, 17, 20] | [0.9999411150101176, 3.1445760451338335e-05, 1.2314336727874846e-05, 3.935898421221923e-06, 2.834921284655423e-06] | 8.35407e-06 | 4.34796e-10 |
| F04_PT_concise | 7 | 60 | ] | 0.998817 | 0.00170795 | 0.0168903 | 1 | [60, 2533, 19177, 921, 36818] | [0.9988168428892655, 0.0005926708585919918, 0.00016848162617426793, 0.00012618690746243614, 3.190504667865333e-05] | 0.000263913 | 6.45745e-09 |
| F04_PT_detailed | 1 | 58 | [ | 0.111924 | 3.15941 | 1.49651 | 2 | [73594, 58, 13874, 4913, 63] | [0.7708574122057997, 0.11192353530975711, 0.03577291052355943, 0.016635948358710406, 0.01236278706970567] | 0.0524474 | 9.60754e-08 |
| F04_PT_detailed | 2 | 16 | 1 | 0.960225 | 0.0585555 | 0.290592 | 1 | [16, 18, 17, 15, 4913] | [0.9602250557260348, 0.026401417186933052, 0.012182252628311263, 0.0004103910431835194, 0.00014072364027472217] | 0.00064016 | 1.68025e-08 |
| F04_PT_detailed | 3 | 11 | , | 0.999378 | 0.000897529 | 0.0109259 | 1 | [11, 1335, 1154, 220, 17259] | [0.9993780739819241, 0.00014532185009769757, 7.778518107831615e-05, 6.299235932431296e-05, 4.466827144318842e-05] | 0.000291158 | 4.2544e-09 |
| F04_PT_detailed | 4 | 17 | 2 | 0.814455 | 0.296093 | 0.71957 | 1 | [17, 220, 18, 16, 330] | [0.8144551212031382, 0.18172950162776505, 0.0037716754784017014, 1.1454694038616221e-05, 3.359651020700392e-06] | 2.88873e-05 | 1.19527e-09 |
| F04_PT_detailed | 5 | 11 | , | 0.999915 | 0.000122566 | 0.00178483 | 1 | [11, 1154, 13, 18, 60] | [0.9999150472897248, 2.264894113082491e-05, 9.515533815010464e-06, 8.731944665121226e-06, 5.954668904285327e-06] | 3.81016e-05 | 1.34974e-09 |
| F04_PT_detailed | 6 | 18 | 3 | 0.999948 | 7.50612e-05 | 0.00100711 | 1 | [18, 19, 220, 17, 20] | [0.9999479728870936, 1.6313957495878236e-05, 1.5325544777811837e-05, 4.936756464888798e-06, 4.425279894694946e-06] | 1.10256e-05 | 4.94168e-10 |
| F04_PT_detailed | 7 | 60 | ] | 0.99622 | 0.00546435 | 0.0449118 | 1 | [60, 2533, 921, 19177, 936] | [0.9962195633573837, 0.002412178252332587, 0.0006243573978727369, 0.00011020562703185082, 9.353030088310362e-05] | 0.000540165 | 3.03293e-08 |
| F05_EN_concise | 1 | 73956 | ZERO | 0.342322 | 1.54657 | 4.08105 | 1 | [73956, 54593, 95456, 39814, 40] | [0.3423222582791589, 0.19353145725878157, 0.10198391135908409, 0.052908556219744884, 0.028991496680317863] | 0.280262 | 6.54486e-07 |
| F05_EN_concise | 2 | 35303 | _DIV | 0.999378 | 0.000897037 | 0.00946224 | 1 | [35303, 75738, 46260, 16237, 38827] | [0.999378414573857, 0.0002491396989931882, 0.00015111086599094533, 3.451697663118834e-05, 3.3981840509603844e-05] | 0.000152836 | 6.12725e-11 |
| F05_EN_concise | 3 | 24211 | ISION | 0.99986 | 0.000202712 | 0.00222959 | 1 | [24211, 51976, 1816, 7092, 12146] | [0.9998595009276335, 9.027585597874097e-05, 3.0238624042044853e-05, 1.095170387325706e-05, 3.611488625642806e-06] | 5.4214e-06 | 2.22221e-13 |
| F05_EN_detailed | 1 | 73956 | ZERO | 0.228975 | 2.12674 | 3.37865 | 2 | [95456, 73956, 73594, 54275, 8420] | [0.28054596775874285, 0.22897494554401815, 0.1649244663621245, 0.0578939326807634, 0.043360552077457065] | 0.2243 | 4.07569e-07 |
| F05_EN_detailed | 2 | 35303 | _DIV | 0.999832 | 0.000241707 | 0.00290011 | 1 | [35303, 75738, 46260, 38827, 16237] | [0.999832475515013, 5.920275153522936e-05, 2.6271061743156543e-05, 1.56871674685823e-05, 1.4736730038528818e-05] | 5.16268e-05 | 1.26706e-11 |
| F05_EN_detailed | 3 | 24211 | ISION | 0.999928 | 0.000103216 | 0.00123248 | 1 | [24211, 51976, 1816, 7092, 1637] | [0.9999284587796297, 3.2191067723761295e-05, 2.4681747779724724e-05, 7.4108045835144375e-06, 2.3686354129177934e-06] | 4.88896e-06 | 6.74331e-14 |
| F05_PT_concise | 1 | 73956 | ZERO | 0.360226 | 1.47302 | 5.22474 | 1 | [73956, 17999, 30205, 515, 73594] | [0.36022624401627884, 0.057893625854813884, 0.05524248370778955, 0.051090945496264695, 0.04688368699382495] | 0.428663 | 6.68877e-07 |
| F05_PT_concise | 2 | 35303 | _DIV | 0.999557 | 0.00063969 | 0.0073537 | 1 | [35303, 75738, 46260, 14489, 16237] | [0.99955669889272, 0.00011955985905728787, 8.089824728048696e-05, 4.1969457802494967e-05, 2.7097518585158466e-05] | 0.000173776 | 1.35798e-10 |
| F05_PT_concise | 3 | 24211 | ISION | 0.999934 | 9.45108e-05 | 0.00111808 | 1 | [24211, 51976, 1816, 7092, 12146] | [0.9999344922532075, 4.1985320616999264e-05, 1.3419314477318303e-05, 3.668636430015904e-06, 2.443838717849144e-06] | 3.99064e-06 | 8.72655e-14 |
| F05_PT_detailed | 1 | 73956 | ZERO | 0.282807 | 1.82211 | 4.70569 | 1 | [73956, 17999, 46, 73594, 30205] | [0.2828067343033053, 0.12549472761990635, 0.09850194032279351, 0.06116124557471992, 0.05355457603223518] | 0.378481 | 2.12569e-07 |
| F05_PT_detailed | 2 | 35303 | _DIV | 0.999761 | 0.000345482 | 0.0040093 | 1 | [35303, 75738, 46260, 14489, 8765] | [0.9997605590117404, 0.00010553272435780199, 3.5626280731675754e-05, 1.4507214658021185e-05, 1.3522210939936229e-05] | 7.02526e-05 | 2.6883e-11 |
| F05_PT_detailed | 3 | 24211 | ISION | 0.999916 | 0.000120939 | 0.00142776 | 1 | [24211, 51976, 1816, 7092, 51860] | [0.9999161753174168, 4.331728425189542e-05, 1.8630531803822383e-05, 1.3006207321470515e-05, 2.9477781873856055e-06] | 5.92288e-06 | 8.82379e-14 |
| F06_EN_concise | 1 | 4913 | {" | 0.0183794 | 5.76577 | 0.942113 | 3 | [73594, 515, 4913, 13874, 54275] | [0.8718396417335944, 0.059329432192829996, 0.01837940069266594, 0.00960989224291623, 0.007197476726195436] | 0.0336442 | 2.24985e-08 |
| F06_EN_concise | 2 | 307 | id | 0.999195 | 0.00116213 | 0.0114598 | 1 | [307, 22, 792, 877, 1764] | [0.99919479648117, 0.0005440711507345893, 7.838088078636332e-05, 4.501035300536784e-05, 1.060769870155766e-05] | 0.000127133 | 3.69452e-10 |
| F06_EN_concise | 3 | 788 | ": | 0.994917 | 0.00735126 | 0.0516225 | 1 | [788, 3252, 1, 9207, 13022] | [0.9949174547551031, 0.003940902561789382, 0.0009433879073914634, 6.222317710802738e-05, 3.573176441307731e-05] | 0.0001003 | 1.19011e-09 |
| F06_EN_concise | 4 | 22 | 7 | 0.672885 | 0.571567 | 0.949097 | 1 | [22, 220, 330, 16, 23] | [0.6728854899246618, 0.32285398638107526, 0.003788187477091182, 0.0001423648239229364, 4.658159217788276e-05] | 0.00028339 | 2.53743e-09 |
| F06_EN_concise | 5 | 92 | } | 0.997757 | 0.00324031 | 0.0298387 | 1 | [92, 630, 532, 5541, 9863] | [0.997756509484235, 0.001177415483452398, 0.0002908011054474577, 0.00017095315080301396, 0.00012904220831091396] | 0.000475279 | 2.13552e-08 |
| F06_EN_detailed | 1 | 4913 | {" | 0.00556289 | 7.48995 | 0.309024 | 3 | [73594, 515, 4913, 1249, 13874] | [0.9652308958185594, 0.017404735824273234, 0.005562887694753132, 0.002732398631399002, 0.002111434011598807] | 0.00695765 | 1.34165e-09 |
| F06_EN_detailed | 2 | 307 | id | 0.999897 | 0.000149302 | 0.00210383 | 1 | [307, 877, 915, 764, 792] | [0.9998965170505566, 2.3735446641286956e-05, 1.0698403980700471e-05, 8.869288418057796e-06, 5.379495355386213e-06] | 5.48003e-05 | 1.76393e-10 |
| F06_EN_detailed | 3 | 788 | ": | 0.995855 | 0.00599201 | 0.0441228 | 1 | [788, 3252, 1, 13022, 9207] | [0.9958552682986801, 0.002507351292655263, 0.001497207840893431, 5.411139072062611e-05, 1.3788807509593087e-05] | 7.22724e-05 | 1.15102e-09 |
| F06_EN_detailed | 4 | 22 | 7 | 0.411969 | 1.27939 | 1.09057 | 2 | [220, 22, 330, 16, 8094] | [0.5719629185465219, 0.4119694357655138, 0.015482326716687237, 0.000124853611191011, 9.063400198995433e-05] | 0.000369831 | 4.24779e-09 |
| F06_EN_detailed | 5 | 92 | } | 0.998435 | 0.0022603 | 0.0224676 | 1 | [92, 630, 532, 5541, 13] | [0.9984345036730953, 0.0006208759695219548, 0.00024124640413487457, 0.00015576038533570948, 0.00010873827357589057] | 0.000438875 | 1.48341e-08 |
| F06_PT_concise | 1 | 4913 | {" | 0.00217803 | 8.84276 | 0.992894 | 8 | [73594, 515, 54275, 13874, 32] | [0.8516439546173726, 0.0940704101331117, 0.012339352504716697, 0.007782332075013109, 0.007141469345357767] | 0.0270225 | 1.89564e-08 |
| F06_PT_concise | 2 | 307 | id | 0.996245 | 0.00542805 | 0.0412827 | 1 | [307, 22, 792, 877, 62] | [0.9962446317036517, 0.003220761562182077, 6.328735970903162e-05, 5.413254740474423e-05, 3.495059946366112e-05] | 0.000382236 | 1.18213e-09 |
| F06_PT_concise | 3 | 788 | ": | 0.994342 | 0.00818643 | 0.0583772 | 1 | [788, 3252, 1, 9207, 13022] | [0.9943416705416744, 0.0038174432052707646, 0.0015184739959550853, 9.556782066924736e-05, 6.829924139192238e-05] | 0.000158545 | 2.30542e-09 |
| F06_PT_concise | 4 | 22 | 7 | 0.438366 | 1.18979 | 1.05186 | 2 | [220, 22, 330, 16, 23] | [0.5541467014769593, 0.4383661218311967, 0.006975677501367574, 0.0001101394438991139, 4.737038454408574e-05] | 0.000353989 | 3.58836e-09 |
| F06_PT_concise | 5 | 92 | } | 0.995804 | 0.00606564 | 0.0502843 | 1 | [92, 630, 532, 5541, 9863] | [0.9958044473605554, 0.0025666804243572768, 0.0003936131913788369, 0.0003583888891262933, 0.00018304713341043484] | 0.000693823 | 3.35777e-08 |
| F06_PT_detailed | 1 | 4913 | {" | 0.000497286 | 10.9736 | 0.813044 | 14 | [73594, 515, 54275, 32, 30205] | [0.8991135744381491, 0.04012639554100948, 0.0162125293615297, 0.014761675967850819, 0.0070276112945910916] | 0.0227582 | 5.51353e-09 |
| F06_PT_detailed | 2 | 307 | id | 0.999818 | 0.000262354 | 0.00368828 | 1 | [307, 877, 915, 764, 1713] | [0.9998181662805135, 2.6476729303493985e-05, 1.6568713824755837e-05, 1.4061684788813714e-05, 9.440568565227662e-06] | 0.000115286 | 3.61033e-10 |
| F06_PT_detailed | 3 | 788 | ": | 0.995934 | 0.00587789 | 0.043978 | 1 | [788, 3252, 1, 13022, 9207] | [0.9959340451449611, 0.002319104304900562, 0.0015448565152644627, 5.897191505989211e-05, 4.8131474308257855e-05] | 9.48906e-05 | 1.465e-09 |
| F06_PT_detailed | 4 | 22 | 7 | 0.310844 | 1.68574 | 0.981902 | 2 | [220, 22, 330, 24, 16] | [0.6789467077318581, 0.31084445366464625, 0.00881797840597003, 0.0004565099139281233, 0.00041242233821552873] | 0.000521928 | 4.72755e-09 |
| F06_PT_detailed | 5 | 92 | } | 0.992946 | 0.0102135 | 0.0736133 | 1 | [92, 630, 532, 5541, 13] | [0.9929455280486077, 0.005292553362274198, 0.0004961451800350291, 0.0004447416650333541, 0.00011244830282456315] | 0.000708583 | 2.8876e-08 |
| F07_EN_concise | 1 | 19 | 4 | 0.588567 | 0.764721 | 1.84928 | 1 | [19, 20, 21, 18, 22] | [0.5885673521120072, 0.22339496922399985, 0.07366784198287121, 0.0620345425150353, 0.0216067089767897] | 0.0307286 | 5.54801e-08 |
| F07_EN_detailed | 1 | 19 | 4 | 0.00144741 | 9.43231 | 1.53048 | 12 | [1249, 785, 39814, 73594, 10061] | [0.6826780209007319, 0.23226949863279853, 0.015200614117934795, 0.014848492271149096, 0.011121006858268067] | 0.0438824 | 1.17421e-08 |
| F07_PT_concise | 1 | 19 | 4 | 0.472733 | 1.0809 | 2.58178 | 1 | [19, 20, 21, 22, 18] | [0.47273326636310226, 0.2033200443150413, 0.10714213425894792, 0.06810368413125048, 0.04130697246498816] | 0.107394 | 6.89348e-08 |
| F07_PT_detailed | 1 | 19 | 4 | 0.000574062 | 10.7665 | 1.86593 | 26 | [30205, 32, 46, 16, 50] | [0.5138121363267518, 0.3939534303056866, 0.010831761578913966, 0.010175498320512899, 0.006367664138735344] | 0.0648595 | 1.14805e-08 |
| F08_EN_concise | 1 | 26888 | sqrt | 0.318804 | 1.64926 | 3.73042 | 1 | [26888, 16, 59, 17, 2461] | [0.3188040814674253, 0.1802354856403284, 0.0899228202307376, 0.08381728485706826, 0.04850972287152564] | 0.278711 | 3.68247e-07 |
| F08_EN_concise | 2 | 7 | ( | 0.953302 | 0.0689945 | 0.385703 | 1 | [7, 90, 1188, 1445, 96065] | [0.953302185245519, 0.033655683483784934, 0.0025154002645237958, 0.002168410567481566, 0.0009697731913197437] | 0.00738855 | 1.90532e-07 |
| F08_EN_concise | 3 | 17 | 2 | 0.529509 | 0.917272 | 2.19793 | 1 | [17, 16, 19, 18, 21] | [0.5295091805480118, 0.1297618053205523, 0.10927039549844837, 0.10426653977770901, 0.05161568003824935] | 0.0755764 | 4.02816e-08 |
| F08_EN_concise | 4 | 8 | ) | 0.694702 | 0.525534 | 1.85931 | 1 | [8, 701, 340, 12, 9] | [0.6947018395111342, 0.1742812276967245, 0.026312529842978917, 0.021308536042769288, 0.00840998966943206] | 0.0749859 | 2.43343e-06 |
| F08_EN_detailed | 1 | 26888 | sqrt | 0.264126 | 1.9207 | 3.25328 | 2 | [1249, 26888, 785, 73594, 16] | [0.2900851928263046, 0.26412557375127554, 0.19628145973662928, 0.029634068081794834, 0.028947595634051883] | 0.190926 | 1.70413e-07 |
| F08_EN_detailed | 2 | 7 | ( | 0.566145 | 0.820756 | 1.58528 | 1 | [7, 1188, 6636, 9697, 58] | [0.5661450786812084, 0.34879186471213985, 0.04539549486688015, 0.007766253461578921, 0.0074106108226448895] | 0.0244907 | 5.34166e-07 |
| F08_EN_detailed | 3 | 17 | 2 | 0.261778 | 1.93358 | 2.88911 | 1 | [17, 16, 18, 21, 19] | [0.2617779597810899, 0.22391055469082563, 0.18855159117818088, 0.1074334582290141, 0.059330390536459526] | 0.158996 | 2.50194e-07 |
| F08_EN_detailed | 4 | 8 | ) | 0.259596 | 1.94566 | 3.52589 | 1 | [8, 13, 14, 9, 488] | [0.2595964103063964, 0.24008743198705762, 0.15993270882838664, 0.031739617276584836, 0.029584576370042238] | 0.279059 | 1.13781e-06 |
| F08_PT_concise | 1 | 26888 | sqrt | 0.369442 | 1.43658 | 3.65527 | 1 | [26888, 16, 144336, 17, 18] | [0.36944185217098374, 0.13697601795056136, 0.11267339895284847, 0.0710622219712357, 0.05078587978957226] | 0.259061 | 3.02017e-07 |
| F08_PT_concise | 2 | 7 | ( | 0.854202 | 0.227352 | 0.95255 | 1 | [7, 1445, 90, 1188, 96065] | [0.8542015709476792, 0.09734800100388366, 0.018434606708329943, 0.009125792066339834, 0.004277172658479036] | 0.0166129 | 4.55429e-07 |
| F08_PT_concise | 3 | 17 | 2 | 0.644058 | 0.634737 | 1.64375 | 1 | [17, 16, 19, 18, 21] | [0.6440580781914554, 0.21573243340123646, 0.05627716768566328, 0.027859218181738414, 0.016506040512288236] | 0.0395671 | 5.43526e-08 |
| F08_PT_concise | 4 | 8 | ) | 0.684656 | 0.546549 | 1.80224 | 1 | [8, 701, 340, 12, 481] | [0.6846559125895022, 0.15761674072722232, 0.06368291999457319, 0.030317614937564685, 0.00889212803299768] | 0.0548347 | 1.89892e-06 |
| F08_PT_detailed | 1 | 26888 | sqrt | 7.65702e-05 | 13.6729 | 2.25442 | 126 | [46, 30205, 32, 90, 73594] | [0.6108355928698199, 0.2264763091731537, 0.03446098602121631, 0.021734271449573708, 0.01493773174962473] | 0.0915551 | 4.95174e-08 |
| F08_PT_detailed | 2 | 7 | ( | 0.742091 | 0.430332 | 1.56634 | 1 | [7, 1188, 1445, 96065, 9697] | [0.7420912421207057, 0.1427414145435941, 0.030869995829804486, 0.020087489401064217, 0.010179844168834643] | 0.05403 | 5.67916e-07 |
| F08_PT_detailed | 3 | 17 | 2 | 0.436265 | 1.19672 | 1.66344 | 2 | [21, 17, 23, 16, 19] | [0.4572017845274807, 0.4362649904891306, 0.039949846706819676, 0.02155132576508447, 0.01786667659464652] | 0.0271654 | 4.70148e-08 |
| F08_PT_detailed | 4 | 8 | ) | 0.296753 | 1.75266 | 3.3403 | 1 | [8, 488, 10, 9, 12] | [0.2967533021221949, 0.18425831538675505, 0.16260739260426688, 0.08703746525310817, 0.06220287129950209] | 0.207141 | 4.78702e-07 |
| F09_EN_concise | 1 | 16 | 1 | 0.0273526 | 5.19218 | 2.13394 | 3 | [1249, 785, 16, 10061, 18] | [0.5712762195527417, 0.274101325662355, 0.02735256584703528, 0.02610000066260222, 0.011581805087144134] | 0.0895881 | 1.95687e-08 |
| F09_EN_detailed | 1 | 16 | 1 | 0.00539166 | 7.53506 | 1.82867 | 6 | [1249, 785, 22043, 10061, 12549] | [0.5630061846726361, 0.3361863479730844, 0.023420298726785735, 0.01781722370428842, 0.0055195184175647225] | 0.0540504 | 1.42003e-08 |
| F09_PT_concise | 1 | 16 | 1 | 0.0290466 | 5.10549 | 3.10351 | 4 | [30205, 46, 32, 16, 45340] | [0.4473204924593113, 0.25687454734026793, 0.08274597090234816, 0.029046567648164934, 0.01860792979761233] | 0.165404 | 5.70736e-08 |
| F09_PT_detailed | 1 | 16 | 1 | 0.00331031 | 8.23882 | 2.00901 | 10 | [32, 30205, 46, 50, 5066] | [0.5438122970201408, 0.3456681272881814, 0.021585928521740957, 0.008586289140740198, 0.004930691022524348] | 0.0754167 | 1.53265e-08 |
| F10_EN_concise | 1 | 36973 | FAIL | 0.00579191 | 7.43175 | 4.53149 | 21 | [95456, 39814, 2679, 1249, 9454] | [0.21230513064166578, 0.18735862019408792, 0.10928531545777966, 0.10186511491649361, 0.05941739540064812] | 0.329768 | 2.91569e-07 |
| F10_EN_detailed | 1 | 36973 | FAIL | 0.981522 | 0.026907 | 0.227779 | 1 | [36973, 33107, 73594, 19524, 36917] | [0.9815223287160849, 0.0036238690848587403, 0.0024520324768745523, 0.002376591368602164, 0.0014641754672573817] | 0.008561 | 5.03323e-08 |
| F10_PT_concise | 1 | 36973 | FAIL | 0.11362 | 3.13771 | 6.93277 | 1 | [36973, 2250, 3925, 14027, 5066] | [0.1136198978929151, 0.08509737154646752, 0.07054819889263786, 0.05494299254186358, 0.04245665395188457] | 0.633335 | 9.60331e-07 |
| F10_PT_detailed | 1 | 36973 | FAIL | 0.986082 | 0.0202199 | 0.180188 | 1 | [36973, 33107, 19524, 3627, 73594] | [0.986082414313237, 0.0032381103540549934, 0.001565847851757914, 0.0011819639691962858, 0.0010349622323886892] | 0.0068967 | 3.64605e-08 |
| F11_EN_concise | 1 | 47 | P | 0.897243 | 0.156429 | 1.01971 | 1 | [47, 14367, 95456, 39814, 38634] | [0.89724318198019, 0.03533775472008573, 0.007946761055140859, 0.006797224935743337, 0.0048958574598952755] | 0.0477792 | 1.65593e-07 |
| F11_EN_concise | 2 | 7012 | RES | 0.999552 | 0.000647027 | 0.00767954 | 1 | [7012, 21221, 70010, 1061, 4321] | [0.9995516155371207, 0.00011144147586267929, 8.026828391024427e-05, 7.365831776698096e-05, 2.281828236931388e-05] | 0.000160198 | 7.74271e-10 |
| F11_EN_concise | 3 | 640 | ER | 0.902343 | 0.148252 | 0.588959 | 1 | [640, 59329, 8417, 76079, 39931] | [0.9023430623669639, 0.06850246862718516, 0.01370135568395935, 0.01370135568395935, 0.001124675762463351] | 0.000627082 | 1.71074e-10 |
| F11_EN_concise | 4 | 33040 | VAR | 0.992486 | 0.0108813 | 0.0691236 | 1 | [33040, 12820, 18800, 20364, 53] | [0.9924860147011009, 0.006899596429957947, 0.00018386801684352005, 0.0001283605627598783, 5.309223587229867e-05] | 0.000249068 | 3.02408e-11 |
| F11_EN_detailed | 1 | 47 | P | 0.941171 | 0.0874705 | 0.602362 | 1 | [47, 14367, 95456, 78764, 39814] | [0.9411714539584208, 0.02430969706657319, 0.0046034813247273635, 0.0033943942705167655, 0.002727472420361033] | 0.0237935 | 6.69367e-08 |
| F11_EN_detailed | 2 | 7012 | RES | 0.999734 | 0.000383152 | 0.00478038 | 1 | [7012, 1061, 21221, 70010, 1911] | [0.9997344542502133, 6.760503597535123e-05, 4.719592135799836e-05, 3.704450312179801e-05, 1.0448881894565098e-05] | 0.000103251 | 3.11278e-10 |
| F11_EN_detailed | 3 | 640 | ER | 0.955152 | 0.0661978 | 0.303936 | 1 | [640, 59329, 8417, 76079, 39931] | [0.9551519865995287, 0.03703526163929227, 0.00576898108241271, 0.0015049286314150418, 0.00023811428680458645] | 0.000300728 | 2.29331e-11 |
| F11_EN_detailed | 4 | 33040 | VAR | 0.998171 | 0.0026418 | 0.0213824 | 1 | [33040, 12820, 18800, 53, 5594] | [0.9981705173959919, 0.0015483256493351945, 6.69739943365611e-05, 4.977084644273097e-05, 3.9991998628346266e-05] | 0.00012442 | 2.68887e-12 |
| F11_PT_concise | 1 | 47 | P | 0.465597 | 1.10285 | 1.92221 | 1 | [47, 14367, 38634, 78764, 4111] | [0.4655969587616306, 0.4045176479222948, 0.05223853100878367, 0.018772309113454608, 0.010448363513060959] | 0.0484262 | 1.7733e-08 |
| F11_PT_concise | 2 | 7012 | RES | 0.998913 | 0.00156959 | 0.0157715 | 1 | [7012, 70010, 1911, 1570, 1061] | [0.9989126336894598, 0.0006260452169506487, 9.019036471687357e-05, 8.148020440778609e-05, 5.098900901770605e-05] | 0.000238662 | 4.72403e-10 |
| F11_PT_concise | 3 | 640 | ER | 0.998549 | 0.00209446 | 0.0170722 | 1 | [640, 59329, 8417, 76079, 261] | [0.9985492817825188, 0.001244586700650298, 0.00013534252487681505, 3.0674564290465474e-05, 6.087553558228522e-06] | 3.40269e-05 | 2.27398e-12 |
| F11_PT_concise | 4 | 33040 | VAR | 0.998815 | 0.00171112 | 0.0145137 | 1 | [33040, 12820, 3763, 18800, 20364] | [0.9988146480473599, 0.0009848107620084583, 0.00010218904731795601, 4.534611486709116e-05, 1.299187942839481e-05] | 4.00141e-05 | 4.24056e-13 |
| F11_PT_detailed | 1 | 47 | P | 0.68737 | 0.540841 | 1.38007 | 1 | [47, 14367, 78764, 4111, 23623] | [0.6873700810968769, 0.25685143369442065, 0.0156680379625055, 0.008065214750871576, 0.005126562408366323] | 0.0269187 | 2.09788e-08 |
| F11_PT_detailed | 2 | 7012 | RES | 0.999488 | 0.000739551 | 0.00858223 | 1 | [7012, 70010, 1061, 1570, 1911] | [0.9994875137853046, 0.0002049590986361106, 5.182177565565941e-05, 5.101835349229027e-05, 4.432551365984182e-05] | 0.000160361 | 4.69004e-10 |
| F11_PT_detailed | 3 | 640 | ER | 0.996084 | 0.00566136 | 0.0396823 | 1 | [640, 59329, 8417, 76079, 3763] | [0.9960835317371424, 0.0034819104438606825, 0.00033414879916695666, 2.874492989622727e-05, 1.3578143443863007e-05] | 5.80859e-05 | 2.75763e-12 |
| F11_PT_detailed | 4 | 33040 | VAR | 0.999056 | 0.00136241 | 0.0123371 | 1 | [33040, 12820, 3763, 18800, 53] | [0.9990560968145884, 0.0006876749081387662, 8.742805346519222e-05, 7.362180231849744e-05, 4.679686479041344e-05] | 4.83816e-05 | 4.6173e-13 |
| F12_EN_concise | 1 | 2921 | null | 1.72751e-08 | 25.7867 | 1.34894 | 5720 | [576, 1084, 1096, 3197, 758] | [0.728780028474463, 0.18140769235545795, 0.05116838916574409, 0.008551095832412939, 0.006817527996339277] | 0.0232753 | 1.50025e-08 |
| F12_EN_detailed | 1 | 2921 | null | 0.000373423 | 11.3869 | 3.14836 | 47 | [73594, 1249, 95456, 54275, 641] | [0.4225073004377312, 0.16675392550708323, 0.08995699526917836, 0.07116184043437213, 0.06280010376555262] | 0.18682 | 7.81295e-08 |
| F12_PT_concise | 1 | 2921 | null | 3.24987e-06 | 18.2312 | 5.68906 | 2150 | [5066, 14027, 30205, 32, 1514] | [0.19458338640167117, 0.08770560365342858, 0.08500718591071284, 0.06724621894552978, 0.0621925857850503] | 0.503265 | 3.18209e-07 |
| F12_PT_detailed | 1 | 2921 | null | 4.08253e-05 | 14.5802 | 1.96384 | 156 | [73594, 515, 54275, 32, 30205] | [0.7513400214926715, 0.06514045648737299, 0.049944920469062876, 0.01955871187961025, 0.0110574931095448] | 0.102958 | 3.40445e-08 |

## 12. Figuras

Figura 1 - Viés dos estimadores de entropia em função de N/K², por estrutura e métrica

![Figura 1](figures/S01_bias.png)

Fonte: elaborada a partir de `local_v1_r2/01B_cuda` (PNG e SVG em `figures/`).

Figura 2 - RMSE dos estimadores de entropia em função de N/K², por estrutura e métrica

![Figura 2](figures/S02_RMSE.png)

Fonte: elaborada a partir de `local_v1_r2/01B_cuda` (PNG e SVG em `figures/`).

Figura 3 - Hcond observado versus média das permutações nos 48 textos originais

![Figura 3](figures/P01_permutations.png)

Fonte: elaborada a partir de `local_v1_r2/01B_cuda` (PNG e SVG em `figures/`).

Figura 4 - Classificação das 84 gerações gulosas por fonte, idioma e estilo

![Figura 4](figures/G01_generation_outcomes.png)

Fonte: elaborada a partir de `local_v1_r2/01B_cuda` (PNG e SVG em `figures/`).

Figura 5 - CE da referência, tokens de saída e surpresa do primeiro token-alvo

![Figura 5](figures/G02_CE_output.png)

Fonte: elaborada a partir de `local_v1_r2/01B_cuda` (PNG e SVG em `figures/`).

Figura 6 - Reconciliação da CE com o Passo 01 local

![Figura 6](figures/C01_reconciliation.png)

Fonte: elaborada a partir de `local_v1_r2/01B_cuda` (PNG e SVG em `figures/`).

Figura 7 - Efeitos do fatorial 2³ por família (L = idioma, S = estilo, R = representação)

![Figura 7](figures/E01_factorial_effects.png)

Fonte: elaborada a partir de `local_v1_r2/01B_cuda` (PNG e SVG em `figures/`).

As figuras S01 e S02 (Parte A) usam N/K² apenas como eixo diagnóstico, não como limiar universal; cores identificam o método e marcadores o K. P01 compara o Hcond observado com a média das permutações. G01 particiona as 84 gerações em classes mutuamente exclusivas. G02 relaciona a CE da referência com a saída livre e com o primeiro token-alvo. C01 confronta a CE com a do Passo 01 local. E01 mostra o efeito de cada termo por família (pontos) e a média (traço).

## 13. Decisões metodológicas

# Decisões de engenharia e metodologia (Passo 01, protocolo `01-local-1.0.0`)

Decisões tomadas sem orientação explícita do avaliador; todas revisáveis.

| ID | Decisão | Justificativa |
| --- | --- | --- |
| D01 | Ambiente virtual fora da pasta do projeto: `%LOCALAPPDATA%\morsm_ai\venv` (Python 3.11.9). | O projeto está no OneDrive; um venv com torch CUDA (~5 GB) seria sincronizado. Pesos no cache padrão do Hugging Face (`~/.cache/huggingface`), também fora do OneDrive. |
| D02 | torch 2.14.1+cu130 do índice oficial PyTorch (`download.pytorch.org/whl/cu130`). | Mesma versão do Colab histórico; o driver local (621.24, CUDA 13.5) suporta CUDA 13.0 e a GPU sm_120. |
| D03 | Logits do teacher forcing salvos em `logits/*.npz` no dtype nativo do modelo (FP16 na GPU, sem perda; FP32 na CPU). | Permite recomputação independente de CE/H_pred e auditoria futura sem nova inferência. |
| D04 | Verificação de causalidade e de log-softmax com tolerâncias pré-especificadas (1e−2 em probabilidade; 1e−3 bits). | Exigência de cálculo independente; tolerâncias fixadas antes da campanha. A tolerância do log-softmax foi proposta em 1e−4 e ampliada para 1e−3 antes do congelamento, após o smoke CPU (fora da campanha) mostrar 4,8e−5 bits por erro de arredondamento float32 em log-probabilidades muito negativas; smoke GPU: 1,5e−6. Erro de implementação geraria desvios ≫ 1e−3. |
| D05 | Regra de palavras: `len(texto.split())`. | Regra explícita e idêntica à contagem do relatório histórico (verificada na comparação). |
| D06 | Controles renomeados de `structured` (histórico) para `periodic` (prompt do Passo 01); mesma construção `arange(120) % K`. | Nomenclatura do prompt; a permutação usa `numpy.default_rng(20261215)` e pode diferir da permutação histórica. |
| D07 | Contrastes pareados: diff = a − b, pct = 100·(a − b)/b com denominador no nível b (`detailed`; `EN`); resumo com a família como unidade (média dos pares da família); IC bootstrap percentil descritivo (10 000 reamostragens, semente 20261215). | Não tratar tokens/posições como réplicas; denominador declarado. Nenhum teste de hipótese no Passo 01. |
| D08 | Comparação com o Colab feita por leitura das tabelas Markdown de `historico/01.md`, apenas lado a lado. | Fonte disponível; valores históricos não entram em estimativas. |
| D09 | ZIP determinístico (data fixa nos membros, ordem ordenada). | Reprodutibilidade do pacote de evidências; o relatório também não contém relógio de parede. |
| D11 | Cache do Hugging Face no modo sem symlinks no Windows (arquivos copiados em `snapshots/<revisão>/`). | O primeiro download falhou com `WinError 1314` (sem privilégio de symlink). Mesma revisão e mesmos bytes, conferidos por tamanho e SHA-256; não altera o modelo. |
| D12 (01-B) | Semente por sequência sintética `default_rng([20261216, condição, réplica])`, em vez do fluxo único do starter (mantido como `synthetic_v0`). | Cada sequência fica reprodutível isoladamente e a ordem de execução não altera resultados. A realização difere da histórica; a comparação é distribucional. |
| D13 (01-B) | Fração fora de faixa com tolerância 1e−10; nenhuma estimativa truncada. | Evita contar −1e−16 de arredondamento como violação. |
| D14 (01-B) | Geração com `use_model_defaults=False`, `temperature/top_p/top_k=None` no modo guloso e auditoria `check_greedy` por token. | O `generation_config.json` do modelo traz `repetition_penalty=1.1`; a auditoria garante que nenhum processador de logits altera a política gulosa. |
| D15 (01-B) | Teacher forcing das 84 referências sem salvar logits crus. | 84 × ~5 × 151 936 valores (~120 MB); as verificações internas (log-softmax, causalidade, concatenação) são feitas no momento e registradas. |
| D16 (01-B) | Holm acrescentado ao lado de Bonferroni como correção pré-especificada. | Previsto no MAT-03.4; não substitui Bonferroni. |
| D17 (01-B 1.1) | Nova campanha `local_v1_r2` em vez de sobrescrever `local_v1/01B_cuda`. | O parecer exige preservar resultados; a campanha 1.0.0 foi executada antes do parecer e fica como registro, sem ser combinada. |
| D18 (01-B 1.1) | F10 concise mantido no denominador primário; sensibilidade sem esses 2 textos, declarada antes da campanha. | O corpus congelado classifica F10 como `short_answer_contract`; o parecer pede sinalizar, não eliminar casos retrospectivamente. Observação: a campanha 1.0.0 já havia revelado os resultados de F10, o que é declarado. |
| D19 (01-B 1.1) | Teste de sinais exato em vez de t pareado ou δ de Cliff para contrastes por família. | n pequeno (6–12 famílias), diferenças não normais; o δ de Cliff não preserva o pareamento (parecer §2). |
| D20 (01-B 1.1) | Intent iniciado sem conclusão contado como `invalid` no ledger MAT-12. | Distingue tentativa interrompida (custo ND) de falha registrada com traceback. |
| D10 | Hashes de todos os `*.py` (incluindo testes e `fake_backend.py`, este só para testes) e `data/*.json` congelados. | Qualquer mudança de código exige novo protocolo e novo ID. |

## 14. Limitações e possíveis falhas

# Limitações conhecidas (Passo 01)

- **Corpus reconstruído.** `data/corpus_01.json` foi extraído do relatório Markdown histórico, não do JSON bruto do notebook; a seção 10 do relatório compara textos, alvos e IDs com as tabelas históricas.
- **Equivalência semântica pendente.** As traduções PT/EN e as variantes concise/detailed não tiveram revisão humana (`human_review_pending`); diferenças de comprimento não implicam equivalência de conteúdo.
- **Amostra pequena e não aleatória.** 12 famílias (tokenização) e 6 famílias (teacher forcing) escolhidas por desenho; intervalos bootstrap são descritivos, não inferência populacional; nenhum teste de hipótese.
- **Alvos curtos.** As referências têm de 1 a 7 tokens; a CE é dominada pela primeira posição, onde o modelo prefere aberturas como "Sure"/"```". Teacher forcing mede previsibilidade de uma continuação fixa, não qualidade nem sucesso funcional.
- **Suporte do Hcond plug-in.** Em textos curtos, muitos contextos ocorrem uma única vez; Hcond ≈ 0 reflete suporte, não previsibilidade. H0 cresce com N por construção.
- **Hardware diferente do Colab.** GPU local (RTX 5070 Laptop, FP16) versus Tesla T4: kernels diferentes geram diferenças numéricas pequenas em logits; reprodutibilidade bit a bit entre hardware não é prometida.
- **Controles sintéticos.** Sequências de símbolos não são linguagem; servem só para validar estimadores (H0 invariante à ordem; Hcond sensível).
- **Manifesto de misturas.** Apenas instrumentação: B = 0, proporções indefinidas; contagens stand-alone não equivalem a tokens renderizados.
- **01-B — fatorial sem réplica.** Uma geração gulosa por célula e 4 famílias: não há erro puro nem inferência confirmatória; efeitos são descritivos e heterogêneos.
- **01-B — avaliador conservador.** Respostas com texto extra ou fora do formato exato recebem ND (não há busca de substrings); a taxa de sucesso é apresentada como limite inferior e como taxa entre semânticas conhecidas.
- **01-B — simulação.** As verdades são populacionais; o vencedor de RMSE depende de N, K e estrutura e não define estimador universal para textos reais curtos.
- **Determinismo de GPU.** Não foi forçado `torch.use_deterministic_algorithms`; uma passagem por probe; repetição local pode diferir no último dígito.

## 15. Pendências e recomendação

- Revisão humana da equivalência semântica dos 84 textos e da correção F01C.
- Pendências herdadas do Passo 01 (ver `decisions/01.md`).
- Não escolher estimador universal por menor RMSE retrospectivo; não generalizar o teste de permutação para linguagem.
- O Passo 02 só começa após decisão registrada em `decisions/01B.md` com o hash deste relatório.

**Recomendação proposta:** **PASS COM RESSALVAS** (0 verificação(ões) em FALHA; estado COMPUTACIONAL_COMPLETO). A decisão é do avaliador humano.

**Perguntas ao avaliador:** (1) A separação sintético × real e os denominadores estão claros? (2) Os estimadores e as verdades estão corretos? (3) O fatorial 2³ isola a representação numérica sem confundir idioma? (4) ND foi tratado sem virar erro ou acerto? (5) Avançar ao 02, complementar ou corrigir?

## 16. Tentativas e inventário (SHA-256)

| file | run_id | status | device | error |
| --- | --- | --- | --- | --- |
| DOE_F02_EN_concise_digits_1797367489037597100.json | DOE_F02_EN_concise_digits | completed | cuda | ND |
| DOE_F02_EN_concise_words_1797367489288061400.json | DOE_F02_EN_concise_words | completed | cuda | ND |
| DOE_F02_EN_detailed_digits_1797367489540006200.json | DOE_F02_EN_detailed_digits | completed | cuda | ND |
| DOE_F02_EN_detailed_words_1797367489800116700.json | DOE_F02_EN_detailed_words | completed | cuda | ND |
| DOE_F02_PT_concise_digits_1797367488029714500.json | DOE_F02_PT_concise_digits | completed | cuda | ND |
| DOE_F02_PT_concise_words_1797367488282044400.json | DOE_F02_PT_concise_words | completed | cuda | ND |
| DOE_F02_PT_detailed_digits_1797367488530463600.json | DOE_F02_PT_detailed_digits | completed | cuda | ND |
| DOE_F02_PT_detailed_words_1797367488786660900.json | DOE_F02_PT_detailed_words | completed | cuda | ND |
| DOE_F03_EN_concise_digits_1797367490896409200.json | DOE_F03_EN_concise_digits | completed | cuda | ND |
| DOE_F03_EN_concise_words_1797367491096069400.json | DOE_F03_EN_concise_words | completed | cuda | ND |
| DOE_F03_EN_detailed_digits_1797367491300820600.json | DOE_F03_EN_detailed_digits | completed | cuda | ND |
| DOE_F03_EN_detailed_words_1797367491505915200.json | DOE_F03_EN_detailed_words | completed | cuda | ND |
| DOE_F03_PT_concise_digits_1797367490057091600.json | DOE_F03_PT_concise_digits | completed | cuda | ND |
| DOE_F03_PT_concise_words_1797367490259336200.json | DOE_F03_PT_concise_words | completed | cuda | ND |
| DOE_F03_PT_detailed_digits_1797367490474044200.json | DOE_F03_PT_detailed_digits | completed | cuda | ND |
| DOE_F03_PT_detailed_words_1797367490689842600.json | DOE_F03_PT_detailed_words | completed | cuda | ND |
| DOE_F07_EN_concise_digits_1797367495152133500.json | DOE_F07_EN_concise_digits | completed | cuda | ND |
| DOE_F07_EN_concise_words_1797367495323933600.json | DOE_F07_EN_concise_words | completed | cuda | ND |
| DOE_F07_EN_detailed_digits_1797367495472323700.json | DOE_F07_EN_detailed_digits | completed | cuda | ND |
| DOE_F07_EN_detailed_words_1797367497007947500.json | DOE_F07_EN_detailed_words | completed | cuda | ND |
| DOE_F07_PT_concise_digits_1797367491706042100.json | DOE_F07_PT_concise_digits | completed | cuda | ND |
| DOE_F07_PT_concise_words_1797367491859366800.json | DOE_F07_PT_concise_words | completed | cuda | ND |
| DOE_F07_PT_detailed_digits_1797367492038172200.json | DOE_F07_PT_detailed_digits | completed | cuda | ND |
| DOE_F07_PT_detailed_words_1797367493603077200.json | DOE_F07_PT_detailed_words | completed | cuda | ND |
| DOE_F08_EN_concise_digits_1797367502920525600.json | DOE_F08_EN_concise_digits | completed | cuda | ND |
| DOE_F08_EN_concise_words_1797367503375906800.json | DOE_F08_EN_concise_words | completed | cuda | ND |
| DOE_F08_EN_detailed_digits_1797367503673817200.json | DOE_F08_EN_detailed_digits | completed | cuda | ND |
| DOE_F08_EN_detailed_words_1797367504037067500.json | DOE_F08_EN_detailed_words | completed | cuda | ND |
| DOE_F08_PT_concise_digits_1797367498550882300.json | DOE_F08_PT_concise_digits | completed | cuda | ND |
| DOE_F08_PT_concise_words_1797367499003728900.json | DOE_F08_PT_concise_words | completed | cuda | ND |
| DOE_F08_PT_detailed_digits_1797367499716938900.json | DOE_F08_PT_detailed_digits | completed | cuda | ND |
| DOE_F08_PT_detailed_words_1797367501313536400.json | DOE_F08_PT_detailed_words | completed | cuda | ND |
| F01_EN_concise_1797367452265428100.json | F01_EN_concise | completed | cuda | ND |
| F01_EN_detailed_1797367453813447700.json | F01_EN_detailed | completed | cuda | ND |
| F01_PT_concise_1797367446909097600.json | F01_PT_concise | completed | cuda | ND |
| F01_PT_detailed_1797367450614134500.json | F01_PT_detailed | completed | cuda | ND |
| F01C_EN_concise_1797367486179088500.json | F01C_EN_concise | completed | cuda | ND |
| F01C_EN_detailed_1797367487770339100.json | F01C_EN_detailed | completed | cuda | ND |
| F01C_PT_concise_1797367484358007100.json | F01C_PT_concise | completed | cuda | ND |
| F01C_PT_detailed_1797367485922076600.json | F01C_PT_detailed | completed | cuda | ND |
| F02_EN_concise_1797367455885258100.json | F02_EN_concise | completed | cuda | ND |
| F02_EN_detailed_1797367456140662800.json | F02_EN_detailed | completed | cuda | ND |
| F02_PT_concise_1797367455390369300.json | F02_PT_concise | completed | cuda | ND |
| F02_PT_detailed_1797367455641861000.json | F02_PT_detailed | completed | cuda | ND |
| F03_EN_concise_1797367456795418600.json | F03_EN_concise | completed | cuda | ND |
| F03_EN_detailed_1797367456992059800.json | F03_EN_detailed | completed | cuda | ND |
| F03_PT_concise_1797367456389197500.json | F03_PT_concise | completed | cuda | ND |
| F03_PT_detailed_1797367456591602300.json | F03_PT_detailed | completed | cuda | ND |
| F04_EN_concise_1797367458458677000.json | F04_EN_concise | completed | cuda | ND |
| F04_EN_detailed_1797367459082788500.json | F04_EN_detailed | completed | cuda | ND |
| F04_PT_concise_1797367457188199700.json | F04_PT_concise | completed | cuda | ND |
| F04_PT_detailed_1797367457816439800.json | F04_PT_detailed | completed | cuda | ND |
| F05_EN_concise_1797367460155983800.json | F05_EN_concise | completed | cuda | ND |
| F05_EN_detailed_1797367460398578000.json | F05_EN_detailed | completed | cuda | ND |
| F05_PT_concise_1797367459656251900.json | F05_PT_concise | completed | cuda | ND |
| F05_PT_detailed_1797367459901806800.json | F05_PT_detailed | completed | cuda | ND |
| F06_EN_concise_1797367463150570400.json | F06_EN_concise | completed | cuda | ND |
| F06_EN_detailed_1797367463752131800.json | F06_EN_detailed | completed | cuda | ND |
| F06_PT_concise_1797367461955888600.json | F06_PT_concise | completed | cuda | ND |
| F06_PT_detailed_1797367462539985600.json | F06_PT_detailed | completed | cuda | ND |
| F07_EN_concise_1797367466030625500.json | F07_EN_concise | completed | cuda | ND |
| F07_EN_detailed_1797367466179033500.json | F07_EN_detailed | completed | cuda | ND |
| F07_PT_concise_1797367464333704400.json | F07_PT_concise | completed | cuda | ND |
| F07_PT_detailed_1797367464487906900.json | F07_PT_detailed | completed | cuda | ND |
| F08_EN_concise_1797367469593950600.json | F08_EN_concise | completed | cuda | ND |
| F08_EN_detailed_1797367469882844200.json | F08_EN_detailed | completed | cuda | ND |
| F08_PT_concise_1797367467714365300.json | F08_PT_concise | completed | cuda | ND |
| F08_PT_detailed_1797367468013209800.json | F08_PT_detailed | completed | cuda | ND |
| F09_EN_concise_1797367474551613300.json | F09_EN_concise | completed | cuda | ND |
| F09_EN_detailed_1797367476101691500.json | F09_EN_detailed | completed | cuda | ND |
| F09_PT_concise_1797367471476567000.json | F09_PT_concise | completed | cuda | ND |
| F09_PT_detailed_1797367473010916600.json | F09_PT_detailed | completed | cuda | ND |
| F10_EN_concise_1797367477964958200.json | F10_EN_concise | completed | cuda | ND |
| F10_EN_detailed_1797367478982861900.json | F10_EN_detailed | completed | cuda | ND |
| F10_PT_concise_1797367477654408900.json | F10_PT_concise | completed | cuda | ND |
| F10_PT_detailed_1797367477810414900.json | F10_PT_detailed | completed | cuda | ND |
| F11_EN_concise_1797367479732096900.json | F11_EN_concise | completed | cuda | ND |
| F11_EN_detailed_1797367480023596400.json | F11_EN_detailed | completed | cuda | ND |
| F11_PT_concise_1797367479137433900.json | F11_PT_concise | completed | cuda | ND |
| F11_PT_detailed_1797367479433872400.json | F11_PT_detailed | completed | cuda | ND |
| F12_EN_concise_1797367482365546800.json | F12_EN_concise | completed | cuda | ND |
| F12_EN_detailed_1797367483874591100.json | F12_EN_detailed | completed | cuda | ND |
| F12_PT_concise_1797367480316044800.json | F12_PT_concise | completed | cuda | ND |
| F12_PT_detailed_1797367481860591000.json | F12_PT_detailed | completed | cuda | ND |

| arquivo | bytes | sha256 |
| --- | --- | --- |
| ADENDO_ANALISE_ESTATISTICA.md | 2540 | 535eb9b9683504cdc0743e59c5b8aedd9b923a192a6f28ebd92b568fa912ec12 |
| analysis/audit_numerals.csv | 1343 | 7ffa44dd5333b7a5118c76974474e93db4abe9784dd7d83ebb8351eacc496139 |
| analysis/best_rmse.csv | 12169 | b0768ca13fbc29ca3510a26ec8b03952353274a6ef8e6a3b9e5db7e32a72ca06 |
| analysis/best_rmse_descriptive.csv | 12169 | b0768ca13fbc29ca3510a26ec8b03952353274a6ef8e6a3b9e5db7e32a72ca06 |
| analysis/factorial_effects.csv | 11140 | f1c324e5c47092ddcaef60521918176f389c821dd94e465f1beb3c696ac92595 |
| analysis/factorial_summary.csv | 5067 | 709f4782d4e021813966986514364c140edc118b1a6c33d829fa3cce2c95f373 |
| analysis/family_review.csv | 1588 | c732b7a1f778ad1aeeadf0dc6a938e67853768e3ef68596304ea73dbf6f66d11 |
| analysis/first_position.csv | 240 | 15c2ebefec87b532def87b854cb4540ec827a298cf6e75231a9bb28ea8aa347d |
| analysis/generations.csv | 66652 | 6314c94e521dab1a82f73f53efed33bc9ea0dabe8ef59a24ccbb64a4087d4b92 |
| analysis/integrity_checks.csv | 2226 | a86e1af603141d53e6776766fc2d5310f56f849145408b12e044442e4974c927 |
| analysis/ledger.csv | 2421 | 2b9ff173819dd63799a5d5a9979e9d0c4149a8c96f866c9687e9c5310d7f214f |
| analysis/orig_family.csv | 4079 | bdf4acd65ccc661dce01b1423ac9d324f7e9696a87b0771bc19ec201db1ce339 |
| analysis/orig_pairs.csv | 59006 | a7a473d31dafa277d8984899ef2d081cc2f4b45605ea8cd248d02d4cc5958084 |
| analysis/outcomes.csv | 1710 | c395760ef70475b60a897c3c371a5471c6a5f4a5e959927a304c6c9b20ba308a |
| analysis/outcomes_family.csv | 1529 | 872217de446469e173dafe58d1161ab5f1b2c0211d1aacd56a4ac61bc8e5850a |
| analysis/outcomes_total.csv | 489 | c21855a43935c67229c154b65f2d5afbb2746cae4747efd7b27154df08b480cf |
| analysis/probe_positions.csv | 73157 | d4fff166f4086c51bdbc62149885c12e534ab0fa1d92692275c4909393e403ae |
| analysis/reconcile.csv | 1742 | 2c5cd6be5f8910e49a32eb6b0431d669a2451f7f7d5236262d57bff218255e47 |
| analysis/revisit01_ratio_of_totals.csv | 238 | 5b83dde1a3154d34f41c2c5db735796167834b2c1835a7a2c31df7a38805c37e |
| analysis/revisit01_sign_tests.csv | 368 | 0ba1d7360d1cbda8fe506b6623aa5bbec2517bedd701f5f90d09f37cc192577f |
| analysis/revisit01_totals.csv | 112 | 424c1470613af8f9f7ade179b4b8daf0adad70efc51081c48cae26883fb2f538 |
| analysis/sensitivity_F10.csv | 484 | a3e3aef9284a2df4b31cb9cf1aa7b1d1e2cc649a83340c45df6b94b9c07acc9a |
| analysis/simulation_summary.csv | 96063 | cb8ad1e8ad99c99a5a3838cf42eca54cbee2004b0cc0f8a0f3a73e23582c60a5 |
| analysis/stats/in_CE_language.csv | 662 | 3f613348438def342e8298e9b884629b6be797581d25fe2cae0f5de7e8dbd3ce |
| analysis/stats/in_CE_style.csv | 793 | cac3185c0f9a4341c065baafae8e503bba7bb3d9dbd832205cdb0c0f5627fcbe |
| analysis/stats/in_factorial.csv | 1970 | 3daa12d5ff49faff6dbba83b36ef1be8a571a2450d340b7dfba52b3c00fe8de0 |
| analysis/stats/in_total_tokens_language.csv | 345 | deefccbac20ead38e490475803e547bc2bfd785b698bd3f9b6c53cd7cf052289 |
| analysis/stats/in_total_tokens_style.csv | 474 | f39fcef328624bf51fcaf227369b1a9f79eb22326b7915d663cf405698654cfa |
| analysis/stats/passo01B_r2_CE_language.json | 701 | 4d718a157843352b46cdf890d827c92f1ed4663a0c508d52a915e3695903ffa5 |
| analysis/stats/passo01B_r2_CE_language.md | 1066 | 14f0b9d27f0b0bf58d4c399ea3d27eaf7a086061968fd3b3b5ba78354c7f45da |
| analysis/stats/passo01B_r2_CE_style.json | 947 | 9c3d6065860e62590d545689f813a08fe8b3bbb167135f220250926202c8e787 |
| analysis/stats/passo01B_r2_CE_style.md | 1226 | 8d1b31cc46f5dca4230c632e97a5e4408f0e5a96b2f12b1ce1fd95f43efba0df |
| analysis/stats/passo01B_r2_fatorial_CE.json | 3097 | dda059394feb7d2b975cd2ac88176b4019bb897712633bf4c52adad931ad527d |
| analysis/stats/passo01B_r2_fatorial_CE.md | 3111 | f25809aca1931c179ca9a526d3ff85b7c0b53a956e81d358f0f9ebea267e6a70 |
| analysis/stats/passo01B_r2_fatorial_total_tokens.json | 1431 | 8fdd2a20017b09be935f0722dcbb5acec477d2b910678a82deb8ad28ff768603 |
| analysis/stats/passo01B_r2_fatorial_total_tokens.md | 2219 | a33b2d8bf9035e32c60a7c6abbdc0d92fa9be91feeb1f0a243a2901ffe2279b7 |
| analysis/stats/passo01B_r2_total_tokens_language.json | 709 | 048ad5d2765a4e2633d0f1a76582c964c35f623cd0544385b8e05bff9a1773b7 |
| analysis/stats/passo01B_r2_total_tokens_language.md | 1082 | 7370a114b239adff5166beada3b7aa2c12c693f3a6bc80d7dbd50d36c4c7876f |
| analysis/stats/passo01B_r2_total_tokens_style.json | 962 | a66bc879e86b4105d5e26c27fb87b42ac53d50fe9b6f047e386fe13dbeee6db2 |
| analysis/stats/passo01B_r2_total_tokens_style.md | 1245 | 6494ffc40bc3583fae40237b8cb9c5a9a202e7e596cfb1ccee15f740016bb0d9 |
| attempts/DOE_F02_EN_concise_digits_1797367489037597100.json | 451 | 8bec1d014c300abbb90f3651a114978bb9154165cf20b0a776c244873a74512d |
| attempts/DOE_F02_EN_concise_words_1797367489288061400.json | 448 | 173e6dee23272782322af83ebd1fed296f736dc699232d2fa7f98364e16bbedd |
| attempts/DOE_F02_EN_detailed_digits_1797367489540006200.json | 454 | e4a17ea3c565fe95971bcb73b9cce45f0faf65ce1c06515dbdfae2029b22a6fa |
| attempts/DOE_F02_EN_detailed_words_1797367489800116700.json | 451 | 2a50cfff2197f69f67973c7acb9d75462080ea11defc9272958a58611bf0cb11 |
| attempts/DOE_F02_PT_concise_digits_1797367488029714500.json | 451 | bced537578b1cd9bc918fa454c2c3d340f2f3aa3ca5ca891c51eee1035fe2e79 |
| attempts/DOE_F02_PT_concise_words_1797367488282044400.json | 448 | ed76f6d5240015995cbc5c9348cfd827ff62ebc16695eaeb6beceb0f26870a07 |
| attempts/DOE_F02_PT_detailed_digits_1797367488530463600.json | 454 | 9b29d91605ea278ba291421fe9b6643b47835d2ce8d83440098a059742b645c3 |
| attempts/DOE_F02_PT_detailed_words_1797367488786660900.json | 451 | f6f3e75063de42cad11f5ba4dfaa4c0c6a32b70d1424cf75042319e10625c4fc |
| attempts/DOE_F03_EN_concise_digits_1797367490896409200.json | 451 | 31cd2176d6e1b9247c789a2ad3fe24ed6d443d2fdf5f3bb084dcf8dc32a36e33 |
| attempts/DOE_F03_EN_concise_words_1797367491096069400.json | 448 | 22baaf18b45631ae5c1b2a66c8fe62909eeb1ba63426292d69fb3ad8c45ba0a9 |
| attempts/DOE_F03_EN_detailed_digits_1797367491300820600.json | 454 | f224d417f4532f66343f3b78107e992c7ab68685fb146fc7e3ce335545416b18 |
| attempts/DOE_F03_EN_detailed_words_1797367491505915200.json | 450 | b43e0ab9b5ef22d7a764e945c990db5b1e4111870a125fe3679b6f28a13deb38 |
| attempts/DOE_F03_PT_concise_digits_1797367490057091600.json | 451 | 32477a7950138ac537ce7e3366bea0c5d7f10ed237d62f8c86a61db44c456427 |
| attempts/DOE_F03_PT_concise_words_1797367490259336200.json | 448 | ebe13f967feaf92cdc37178fffe2026b0533c3f1265b797f02c81385c2f3edce |
| attempts/DOE_F03_PT_detailed_digits_1797367490474044200.json | 454 | 20346d47360d4a6b7722107084fa99b0612aa7774daf31f0a3e53d30fa72a6c8 |
| attempts/DOE_F03_PT_detailed_words_1797367490689842600.json | 451 | 724a6f9b3220f188e2a88537a6dff0f1c8067ca8211fe8ebb8c87e87a9db5f46 |
| attempts/DOE_F07_EN_concise_digits_1797367495152133500.json | 451 | bd2dc984beeb1a53e0081dc356842dc278db0b61d1fea9838c088f47a3795119 |
| attempts/DOE_F07_EN_concise_words_1797367495323933600.json | 448 | 96304463ef05ce8d73572ffc8317280b93ce5427beef8eb5686ee2a064d773c7 |
| attempts/DOE_F07_EN_detailed_digits_1797367495472323700.json | 454 | dd6df9b3b0bd5929014b22b33ea36eb801e9253607103062ec841597f25622c4 |
| attempts/DOE_F07_EN_detailed_words_1797367497007947500.json | 450 | 6898d60bba832bf52e0c0d89b6127e7fdf6055afa40cf05bc096329f19bb2b47 |
| attempts/DOE_F07_PT_concise_digits_1797367491706042100.json | 451 | 3577257ad8ca469cec4272d0207c2f56518daaa20f94f0ead2deac89b380d17e |
| attempts/DOE_F07_PT_concise_words_1797367491859366800.json | 447 | ba72f96dea1eeda5dd85c4c02f5cab73d7dda75ca178aa2be3f3526cbc0529b3 |
| attempts/DOE_F07_PT_detailed_digits_1797367492038172200.json | 454 | 7e600ce298f306f6127d528686119c5bc312a73b360bcfcfcd9808dbc5ab6460 |
| attempts/DOE_F07_PT_detailed_words_1797367493603077200.json | 451 | 0853117acb394ee0f3db82e828bcc53e5af4cb92b70fe04827e91fc20a98edb9 |
| attempts/DOE_F08_EN_concise_digits_1797367502920525600.json | 451 | 8d6a4314587b1cf018b927214e327e837eed6507da51c1d90c61dc2937c3f9e8 |
| attempts/DOE_F08_EN_concise_words_1797367503375906800.json | 447 | c64cc3e761c603a670ba9c422b0cd0e078a42d2bd4f63b05bcc949ba3ed9c865 |
| attempts/DOE_F08_EN_detailed_digits_1797367503673817200.json | 453 | 96560ff6f3650d62f5737d85a836872d178059142da784d3156be7f08e91d5d2 |
| attempts/DOE_F08_EN_detailed_words_1797367504037067500.json | 450 | 5a8df283e2f36402f3666a2f295ae2e45745a6842fc138b7cb7d2317efc91183 |
| attempts/DOE_F08_PT_concise_digits_1797367498550882300.json | 451 | 3dfb69f0456b1695b1e394052e4c511b9f4dddbd52a6169811c57c0c96e1d00d |
| attempts/DOE_F08_PT_concise_words_1797367499003728900.json | 447 | 2e620e62555e6c8f07639e2cde96bf39e42ff945d2ce0f0f0fef9b6b311bd294 |
| attempts/DOE_F08_PT_detailed_digits_1797367499716938900.json | 454 | e47a0c658c436149299f58fd754622e5cc4c0e518c314429f4cce844e5664c45 |
| attempts/DOE_F08_PT_detailed_words_1797367501313536400.json | 451 | 5ae6293fc59d7b28ab47027f5af324c36f637b66791a70157d6ac5067f51466b |
| attempts/F01_EN_concise_1797367452265428100.json | 433 | eb3c81542811940107f9b507a5467aeb78c31c98880bcbb9edc4a65ff4ad4213 |
| attempts/F01_EN_detailed_1797367453813447700.json | 436 | bf1e730099c22bd83d3a30ebe9c5b496a2addf0fb2005263cc5040a9f2725bf7 |
| attempts/F01_PT_concise_1797367446909097600.json | 433 | f3f710ed4dd52839e1666a61f44fd269c64f464c7a505eb8d109e09da6a8696c |
| attempts/F01_PT_detailed_1797367450614134500.json | 436 | 107fb0ce1332b6e440a6a55e143f83d9a5b8b699febafc6fa1fefb0c05b2fbe0 |
| attempts/F01C_EN_concise_1797367486179088500.json | 440 | fdf20a8c9796c4fa1258dbe13c95080657846b54ab651be3a513191bbe4fa990 |
| attempts/F01C_EN_detailed_1797367487770339100.json | 443 | 7d9b13162876f277e210fc4aa531d16203194ac7a524133b83421b77c20c1e96 |
| attempts/F01C_PT_concise_1797367484358007100.json | 439 | 1d2756bc144854c019b15d6de9775e97dbb007688f3b112336ef5dae39142187 |
| attempts/F01C_PT_detailed_1797367485922076600.json | 443 | c09a184795a0a764213bcd21cd377c63e84b57b6d498b0c81a1584fb9d68b8d8 |
| attempts/F02_EN_concise_1797367455885258100.json | 433 | 0a85797f262bd4a87565cdd6a378c935b36d756bfb955769860781979c2d1088 |
| attempts/F02_EN_detailed_1797367456140662800.json | 435 | cb3d41ea8833d8d24e751d4b3bf8e1b0d71417afcb195f580d45cfa65a543680 |
| attempts/F02_PT_concise_1797367455390369300.json | 433 | 4c1802657ae36e0f382ed31f93ab2aa1db88558fe18671d73e8913962cf29c53 |
| attempts/F02_PT_detailed_1797367455641861000.json | 436 | a4f4b01d26ccd0af4f5ff3cd02acb4479e1b001ba7679dc3b649c14bbd8abaf0 |
| attempts/F03_EN_concise_1797367456795418600.json | 433 | 7c610380d639638c82dca849e056a2c9e05ed5c63561ba0d2423f63cd884777f |
| attempts/F03_EN_detailed_1797367456992059800.json | 436 | 98b38b22548216949eb5413e6bf78559ee0b5d93a129a652b13387d6435fd515 |
| attempts/F03_PT_concise_1797367456389197500.json | 433 | ee307703a559e815ba399dfe4c2e021776b3f1b606fe2b02d80629774444a908 |
| attempts/F03_PT_detailed_1797367456591602300.json | 436 | bc02922360656d2f038a144972f08b2db6f4148ad480331b3ebc8d797636bca4 |
| attempts/F04_EN_concise_1797367458458677000.json | 433 | a2aef9a7f86d074a61592c84e4fa8b16c4dd7b3045d5183ff22734a4de95300b |
| attempts/F04_EN_detailed_1797367459082788500.json | 436 | 0b6389f24d8fe5c7888ec5ab0595109a058b373272780594a82c962406af665a |
| attempts/F04_PT_concise_1797367457188199700.json | 432 | b2d20085494f47d4a8451c59c5ee56a79d0d51ce0f02686bd1990f14a6aba577 |
| attempts/F04_PT_detailed_1797367457816439800.json | 436 | 89c0dbadb9f9a7dd34410c64f648d2cb1b126b115cf2b9fb1d7324f51b6d8073 |
| attempts/F05_EN_concise_1797367460155983800.json | 433 | 9972baed4d9e327966c2292ec1e8e40302c559500026300289942f1d43004a24 |
| attempts/F05_EN_detailed_1797367460398578000.json | 435 | f0653f3fabd2755f108cf7ac4824cfa7f03d41d913dfc91d2078a533d63c0170 |
| attempts/F05_PT_concise_1797367459656251900.json | 433 | 4aa3e5adf9513cd88d4a402355f69d5d437b523f158f866a0c87c12a0c0464a8 |
| attempts/F05_PT_detailed_1797367459901806800.json | 435 | 8a4dbc2ed6bcb527be331a2a3ec50a0d58cafa1bce00c0f98104278ef035f936 |
| attempts/F06_EN_concise_1797367463150570400.json | 433 | 342f360c4eefc8e24c2c68e7b21078895e570ed8e26db46b7aa67208c9b78d9a |
| attempts/F06_EN_detailed_1797367463752131800.json | 436 | 8fc20740582d98969ff58d7d72b90b0265102cc6de8cdb8dec437b3fc00f7bbc |
| attempts/F06_PT_concise_1797367461955888600.json | 432 | e0976e0ad8b69865fe3f8af1775fd14881c452f3ccc2c5834557752ec51dacf1 |
| attempts/F06_PT_detailed_1797367462539985600.json | 435 | 0fee09a6f2945421f019ee2f3b01435eaebb4cb75cc64d1c93c9348c53b8cd5b |
| attempts/F07_EN_concise_1797367466030625500.json | 433 | 61fdc44c6e96a1e0671ffe37dca9d03591f7ba69cbcae1c21a5b5a9c7e4b9605 |
| attempts/F07_EN_detailed_1797367466179033500.json | 436 | 521920d20f5e646c9c67fd8a69770a0c95ac198c7e5df841e067bc2d4a76f646 |
| attempts/F07_PT_concise_1797367464333704400.json | 433 | b337083c78a3a51b27cae63f29c2ee92a8ffbd9760f93d058592685b74940c68 |
| attempts/F07_PT_detailed_1797367464487906900.json | 436 | 2fdf5ac1916f72e0e61d5cb761c7e7d3baaff66ef453b8ce8280e8c9436f1020 |
| attempts/F08_EN_concise_1797367469593950600.json | 432 | f5293f1d9b718506e4ca6c7ce290ece050eec6506328d2dccd5bfd49ea8877a3 |
| attempts/F08_EN_detailed_1797367469882844200.json | 436 | ed1a70845fb4fcc252f4ba9961ccf7e2eb8a11bf8754b5b1246f248cf420a1af |
| attempts/F08_PT_concise_1797367467714365300.json | 433 | d8a4e86d049b8e1061c2523eb6f57cdea7d53eda358dc8f23fa5779758daefb4 |
| attempts/F08_PT_detailed_1797367468013209800.json | 435 | fc3187d41f25810caa14a47fb6016c01c929488cc853968b7b4ceb27b34c74e4 |
| attempts/F09_EN_concise_1797367474551613300.json | 433 | 7437bfdd443452ce5d7508ba8b87359e3bcbb5e650507e9ce736356f1247b16e |
| attempts/F09_EN_detailed_1797367476101691500.json | 433 | 2118d923c5cb858f041bef014ed735a08198899d947e7318abd4822dd5bc5e8f |
| attempts/F09_PT_concise_1797367471476567000.json | 433 | b96e7262be6168ee2637dacd3043f11eafaadd90d3c582e1ab8f0248d5cb55e6 |
| attempts/F09_PT_detailed_1797367473010916600.json | 435 | 9fa30ca383a40abe28859f48117997d789e0bb5e0db59af73d971af904375414 |
| attempts/F10_EN_concise_1797367477964958200.json | 433 | 5f19d487a9feebf2f2b9496fad75bc8f100bd76b038b2af97ac666508e40c401 |
| attempts/F10_EN_detailed_1797367478982861900.json | 436 | 64ecd4bb7cb97e96e907b434bad27b5d74efee8d25054f7df864abda09667219 |
| attempts/F10_PT_concise_1797367477654408900.json | 432 | 7da3a49fa60116e515417d25945a33b30a4c54a0333ae522c799e645fb263b13 |
| attempts/F10_PT_detailed_1797367477810414900.json | 435 | cb5c9dd4917ba81e6c8aa61926453eb82877def45472a1c0581da84d99bf6dd6 |
| attempts/F11_EN_concise_1797367479732096900.json | 432 | bef845b40fa91e4f00e5daa3ed0eb9ab664e4bac0b0d9f1b45e86f121d5756ee |
| attempts/F11_EN_detailed_1797367480023596400.json | 436 | b56a775e7d431c94be8103dca563d15f2ae929ff6acbc45c979c52ddf0acfeaf |
| attempts/F11_PT_concise_1797367479137433900.json | 432 | 9d498903557b88bf5fbad95f579597aa1b543ec177c2e9fe49d99209e3943817 |
| attempts/F11_PT_detailed_1797367479433872400.json | 435 | 59a03f7233b74c6f9476c40f3e0ce232cbca641e66ca7ae439de2f76fd381257 |
| attempts/F12_EN_concise_1797367482365546800.json | 433 | 08e1080dbda4a6134bb09cce2dd90f2c48fde25e7245d017d116fecc89cb7897 |
| attempts/F12_EN_detailed_1797367483874591100.json | 436 | 959470cf9cb6a2e0e529c22d85ffee64ff65c8e8a5685d1371ebe13432e615bd |
| attempts/F12_PT_concise_1797367480316044800.json | 433 | c11a5be9951b9185e81e575d3c29dabf52e66ba64499930e029036ea9b770e93 |
| attempts/F12_PT_detailed_1797367481860591000.json | 436 | cc201824d3a39d9b2de8b24e66cf673700e49f8d3a818a09dc137dd044fc744d |
| console.log | 3236 | 1266b36bb0754693631b7c237fc8c50984e665620104d31de6d0575ffae94a05 |
| figures/C01_reconciliation.png | 34177 | 12abc22ca99c81df5972ace42f4f0f19a224d107df53ff9789b94f10d039eaaa |
| figures/C01_reconciliation.svg | 28894 | 9525ad6b27473a3d131999b0d7cf3faf3d1dfc0f978173a3ed065202fd21172a |
| figures/E01_factorial_effects.png | 53350 | a6132d75b521ee34e3e62d64e2ad602bb2b3a07d32071be543ffc30ee1d37251 |
| figures/E01_factorial_effects.svg | 92738 | a43305a68cddd64bf286e8c51c9920b29635fa741b089455430c3a1d0c31bc58 |
| figures/G01_generation_outcomes.png | 56953 | cd3c5db61ef365da62266a5534801d398da8efa8400dc8a23d5df20d970c6681 |
| figures/G01_generation_outcomes.svg | 70515 | 9fb18596db509a15e593a7987d10befc2159ec4831790391d693a90af2e360c3 |
| figures/G02_CE_output.png | 58772 | 990bb4b7691a3bbca078fc964d19b00125cedc5c665a48a815d7443c3c44e3f5 |
| figures/G02_CE_output.svg | 67894 | ce927471fb907726bf3d717526c5cd55012792a92de646713cccd7a76ef8d4fc |
| figures/P01_permutations.png | 51031 | d9379eaa693e17f021ef18c36ea73a081c295a2986a4477704428c025fc2892a |
| figures/P01_permutations.svg | 44817 | 00015244d0edb292543a834f14d8619d11ea6f8c4159a67dc56514bcb1881739 |
| figures/S01_bias.png | 236633 | 5231d02ddc48f59cd2745ccaa7a558832456bcd19110b2c6248046d9935cce4f |
| figures/S01_bias.svg | 311209 | 8ffcd683d93c0dad4946e5248aa68ef8df0424ecadb02afe5bee7c9ec9a9cde4 |
| figures/S02_RMSE.png | 239082 | f8ff355045861d5a026521675509760d6cc1e0731101a7523656a8ff9abab585 |
| figures/S02_RMSE.svg | 305277 | 8623baf3769e32ab61272270fa99361b1a81729a869ca7906fecd3549a3c9571 |
| permutations.csv | 6979 | cd0ffd5666858a3383b227736c638c85485ab31a15872741ee6f84e58dfe8f51 |
| plan.json | 29388 | c8d8c1babf8a861fa02823adf9902c3eadc9e2f030a996d723004dfcffb151a9 |
| profile.json | 4629 | 09de910ec23cc5f99aedb3f8e3b7273a6a8c1f505a8c11ef5bcdac795ffa67b7 |
| protocol_ENVIRONMENT.json | 3913 | 06d8898911437fe141dce9176a4e7365149578ca4d05fd1d11099c454eb60c06 |
| protocol_FROZEN_01B.json | 4254 | 00ca0f04c41db4aa4ab71d8b6854ebecc1fda4bc727e769aa53b9613ebdc199a |
| raw/DOE_F02_EN_concise_digits.json | 7850 | 17aa667d07a7c8d7db5e13d0af269c3949d363856a1209b3efca38b94dfd47a7 |
| raw/DOE_F02_EN_concise_words.json | 7797 | 404147c67070dda0034818703fd05aae613de501ed48c25e41c7ceb6e268c658 |
| raw/DOE_F02_EN_detailed_digits.json | 8206 | 967004a7c33c55e00b0c6ef41b8137597b3b8f450ea508601888f0a804f52c38 |
| raw/DOE_F02_EN_detailed_words.json | 8173 | fe893fe69db8929610bc22a806a95a9fdf2ad41954bf94c59f5d59ba39f4ec11 |
| raw/DOE_F02_PT_concise_digits.json | 8053 | 269bfe8a06773a032c6786eea4690e5884ca74e3bb40d1f9b27bde79193f71bb |
| raw/DOE_F02_PT_concise_words.json | 8055 | f1bc88049de4365f4d4422781dc44240f81055eea64715757d41fe380ed73a5c |
| raw/DOE_F02_PT_detailed_digits.json | 8563 | 10a1e5eb3921ecd83afad2f0f0f3734295f487d7990be25775e57d95720a5635 |
| raw/DOE_F02_PT_detailed_words.json | 8516 | 4d130b5f4353e0f13ff65301d0dadd99ba6f200efcb1ea25c6144ba1b368af60 |
| raw/DOE_F03_EN_concise_digits.json | 6518 | 41977672e10b08089de311092fb9f35f884e813048b37f828db369a2b301d38b |
| raw/DOE_F03_EN_concise_words.json | 6428 | df0eb0333a3d25847e46101f09d4b59b76fbb65861a9a13877ea9e35f8102dc9 |
| raw/DOE_F03_EN_detailed_digits.json | 6884 | 59c2990df332d7edccff79e9c35c50d3c1e23de425f99a3ced29d003ae45720e |
| raw/DOE_F03_EN_detailed_words.json | 6804 | 0d736926e7868116b8ca55cda5a86bc5fa6bc3ef8bdf735f6a5b8626280919c2 |
| raw/DOE_F03_PT_concise_digits.json | 6734 | 7912b8da972caeacf672e156cff37b2416f1b7ea0e515aa194a6726780cfed41 |
| raw/DOE_F03_PT_concise_words.json | 6728 | 10bb83a07fdf4cfaac6f2272e2bde466661679b522dee2d1f628b9721a520cd0 |
| raw/DOE_F03_PT_detailed_digits.json | 7142 | 12e9f930b43158f64771c8492b40509d1c3d1b02f780232ccf3764b706d45cc6 |
| raw/DOE_F03_PT_detailed_words.json | 7128 | 1b05efbd11d01b71f70ca0ce596de61ac105073cf91ba5416bffe9097e069c6d |
| raw/DOE_F07_EN_concise_digits.json | 5226 | 9ccf9c70b6cfaead937d45840892367599805eb97382a44735b0ff30551c1e3a |
| raw/DOE_F07_EN_concise_words.json | 5178 | fbac30d6e630e1bc2714f5ccf4c2f73b069ab6aa4004731698621d61685be142 |
| raw/DOE_F07_EN_detailed_digits.json | 21562 | 13b2d73b31a02e6c7e279c2c4c7874063169e4967aa287d2bb613d47fd48de20 |
| raw/DOE_F07_EN_detailed_words.json | 21511 | b94a7e3847b38e762188372eef9f17b37a8fd4a7fa304101a7b914c578cc0db0 |
| raw/DOE_F07_PT_concise_digits.json | 5321 | 4460edb323a57fd7253db305f2bb82b8815683940f80493f1aa307af03bfb434 |
| raw/DOE_F07_PT_concise_words.json | 5642 | 09745bdb247bde368d59d727c835b5c9efaa150bd39076aa72774b5b621bdf83 |
| raw/DOE_F07_PT_detailed_digits.json | 21895 | 537355a22aa57276aa7d50712620180cfefc6be6692041157897e97f5d18974f |
| raw/DOE_F07_PT_detailed_words.json | 21820 | 64c0857cce9b4d099f80ad651aa50ab8f74ef5c59c063a0723c176a4b1dc7d76 |
| raw/DOE_F08_EN_concise_digits.json | 10403 | 0cf12ffa5eefe132b5d03a11580ae7931034f5945ded90894130ff50a5654f98 |
| raw/DOE_F08_EN_concise_words.json | 8661 | 048a7d51a5d5deaf6416dd7c9ff0d2bbbf39f542e22a21b1541423c39adb0f83 |
| raw/DOE_F08_EN_detailed_digits.json | 9571 | 237dcd83cd2910b012d11109eb60aca0c5f5949053e0fe86f5ee8f05aa393f3e |
| raw/DOE_F08_EN_detailed_words.json | 23953 | 3295abc9962a78a285b6aca5c046f8436983ad5afddfb2ec50d84dc32bf66391 |
| raw/DOE_F08_PT_concise_digits.json | 10570 | 8456dd2246f792c906a49e25102ee073eb61868f6b80a4e1750ee330fd5cd957 |
| raw/DOE_F08_PT_concise_words.json | 13649 | 8d81c699c8557f50afb7ad79fd239ad2cb4af83c9e8f1174767cfdc42cd88bf8 |
| raw/DOE_F08_PT_detailed_digits.json | 24281 | a79432e43a4047d739944d87b7fdffc7d4a571675527ec6acb5e346838daf6f6 |
| raw/DOE_F08_PT_detailed_words.json | 24276 | bf82798b87dcaf51b4c115b6963066b7efa0c3aec6ce05cdddedeba0a647b70a |
| raw/F01_EN_concise.json | 22945 | 3bcbe9c8a4f0c8de235071b58ee37b4842af13cd6e79f1750bd36ef00f78bc9d |
| raw/F01_EN_detailed.json | 23555 | 19b4ca059f62a3ffa96a9a14183c60383810859a29c74fab0b8e958ae86c80e2 |
| raw/F01_PT_concise.json | 23134 | fe3ddf622ceb438e23d1cf59dfb0668dfc90d0ddcd5bab1a09205ccc647452a3 |
| raw/F01_PT_detailed.json | 23771 | 1d0fc05e07393f21d389e9b4a53c49bd8bbafa1762536804de05e7996201300e |
| raw/F01C_EN_concise.json | 23201 | 9e03e58831f5292840dfc97a38cc4d5507cfbcd52b5a2d5a5b61f12ad2f81503 |
| raw/F01C_EN_detailed.json | 8147 | cd5f8aa6d77fec563191b17d5adc58a18db135ab1fdb304c96ce2e803bfbd86b |
| raw/F01C_PT_concise.json | 23397 | c3acea6e5cd5eb15cf8e5a082f819dcb5d9ab8c28241bbdcefd06db6163152fb |
| raw/F01C_PT_detailed.json | 8514 | ef5606934793e7909440922ad53bc235a932e40a7f6c0a6c9dccbb775b869e28 |
| raw/F02_EN_concise.json | 7620 | 45e1b69dd2ae9d8cb537386c1f0a9e76119b64af85f7981bc27e063612a8097a |
| raw/F02_EN_detailed.json | 7881 | e97d87eb63e000ca345f5e272b20d085c2092d604ddbf11f47b9cc32f6cc93da |
| raw/F02_PT_concise.json | 7772 | ec1711bc40ff9f6f8d701e51ccdb09bee51a109870fb6e95c8df6150160f246c |
| raw/F02_PT_detailed.json | 8225 | 1e50e1423dfe2458a059f5294bc321da7775ba38aff86b91c4ec9d46409d5776 |
| raw/F03_EN_concise.json | 6386 | e8b796c73394d1911d1b7e26aba8a1c3170cef1b33c1e4c8ef0c47f2fd56c23a |
| raw/F03_EN_detailed.json | 6628 | e044b3aa6810206b57e5327414f3fb3f1f26582947b32407a6aefaf21aaa9bf3 |
| raw/F03_PT_concise.json | 6549 | b1677f808c03547fc994760a03be49329bf4925dbcb002c3100bddf795bcedfa |
| raw/F03_PT_detailed.json | 6922 | 7eb46303f0b595cb5f5ca40942e50a51478f5dec6ae69a19c3020b8fdfd2f3a1 |
| raw/F04_EN_concise.json | 14101 | 8627e39ac058404debb2a2c024d12c482cbcbc602f6f1816e1bad2c29ee7c252 |
| raw/F04_EN_detailed.json | 13712 | 1fd9c939544a21d7bdbc0e113d5f55370a19601b53ddab0de26b28d40e22e5b3 |
| raw/F04_PT_concise.json | 14262 | 89d85e6b07669f041ac1ddee8c19d2a8b870e9ac3c33519002e19c51f0a6c3d7 |
| raw/F04_PT_detailed.json | 14627 | 5df6a165caeda35849e15df275449f34ae8ad464c91371e8634a6b7da522cd71 |
| raw/F05_EN_concise.json | 7418 | f0d4bc53d9c78832b46a56989ee2b3436280f6897501be0182437859aa16d8f1 |
| raw/F05_EN_detailed.json | 23299 | a8d3f2863d816e28d689bf84c73bf189c6efba4a4dfa51c495b5d05b986d8cc8 |
| raw/F05_PT_concise.json | 7496 | 4b30aeab161a63044609629b3d0c87e40c9fc020c9bf7cce52f58b563bdcaa9f |
| raw/F05_PT_detailed.json | 7978 | 0fe79ab078b3cf1685f2da61861e3cfb11f46ebfbc2485dc0a2501e3ca28a667 |
| raw/F06_EN_concise.json | 12529 | edd64676a6e6ab9a578cd4df6ab4aa36cb6842a765799d73360c509d7fc62a1a |
| raw/F06_EN_detailed.json | 12790 | 208e33449e9dc782dbd86c1df6867d05de90fc7cd1ccf1d965899fb3af754274 |
| raw/F06_PT_concise.json | 12530 | e48b51d388f0cea086bce2b284c4d3f264ac326d6f426f73cc524a858fb726de |
| raw/F06_PT_detailed.json | 13081 | ea91321089d44b196462111ccd7e8e56489b083ac4aac1b72d4f559c6edc3c4f |
| raw/F07_EN_concise.json | 5187 | 5eddc811bac5a5b7b26a19d3f96c12760d9a2dfe6b10c1f923e04b63e2987c47 |
| raw/F07_EN_detailed.json | 21647 | 751008cb705c4a0d566423d79b3059782c431ef99e81f37f758ecaafad9c87e4 |
| raw/F07_PT_concise.json | 5303 | 8c2adaea1e43b6faab04df126fc34a99c099e6a21766fd4497c145a113c0cf95 |
| raw/F07_PT_detailed.json | 21837 | 93ea221936c16d64f1730ff596dc7a9e6d6cd0dd76723bfec89f2e5e422f9e2d |
| raw/F08_EN_concise.json | 8674 | 9caba55f3815133e5451f57c1ea15af4418c01d71822cbe239d6a1e1c08a3a85 |
| raw/F08_EN_detailed.json | 23939 | 1ad467250125982348d317406029ace6032cd0d3a8e47d5709a3e9eae05688f8 |
| raw/F08_PT_concise.json | 8867 | caa12b8823e2929903403cec5061d303ae57f3e546b215a7b0e300abc5456d2b |
| raw/F08_PT_detailed.json | 24198 | fa301b4b0bbc5ce5dcbb5e634bce1963cb3d2aae4352cc17a6f43c59f71a6d4f |
| raw/F09_EN_concise.json | 21351 | 76679e81f318b928e5d60a1cdecc2af6a143d4d92a58500a07a9ad25cd37ff35 |
| raw/F09_EN_detailed.json | 21659 | ff1f37848369db01c144269dee198bb890a8f08a1a37930c24c8c59da142ad11 |
| raw/F09_PT_concise.json | 21401 | cd5b3d940b2e88cba7368259e4c48dd9e00ade9dc7bc89c627ad104c2a49dc4d |
| raw/F09_PT_detailed.json | 22034 | 2a499437e1ffed8e0bfd598dd376509c0f4f7565c55c494e9d80e948f2a9dab0 |
| raw/F10_EN_concise.json | 15147 | ac6905a87c232c61d984b4fd5bea657de52442b42acb6386bb71240db25baf5a |
| raw/F10_EN_detailed.json | 5262 | c89470f889e57add36ac0e30d4d691e93799765d5bf0c092442c7b784e8e16bc |
| raw/F10_PT_concise.json | 5107 | 858b18e62d84358950ba9bd76353f0cdf186d71e585ea62a5d3f509f02be2d41 |
| raw/F10_PT_detailed.json | 5545 | 27935c2925258fd29473f0a34bc3fdb634167d3ea955645096cae16e960e785c |
| raw/F11_EN_concise.json | 8597 | a0f150b4aa8b09f94a4e61bb2508187cf6f5d6da2553e21bf434acdd165a7fbd |
| raw/F11_EN_detailed.json | 8817 | 36c13da41771242ea189d0346f20105cc94474d7ee7999c37ed82a9d367bcd0d |
| raw/F11_PT_concise.json | 8738 | 6b57ae0bafa50d06f798830c70f803bcb2360654668b3989d86d278b6df377b4 |
| raw/F11_PT_detailed.json | 9220 | 88e63989bfb61a91e39086baf12561ac026bae70985f63046cacb8b7f2332389 |
| raw/F12_EN_concise.json | 21297 | a664b5ee07f01d6aeb16e515a498280fda7d4eb9cc2f2a5b925820dad6bb1f83 |
| raw/F12_EN_detailed.json | 9159 | d86057c2e583e9ed5d180a7df7988b0bbd1a7c04849cdf970c5856ea5275d20e |
| raw/F12_PT_concise.json | 21383 | c9d823403cab2c7082b2f1e74aa08e1517e26e3e9cdef402109efcd851489b49 |
| raw/F12_PT_detailed.json | 9412 | 581f7f5897e11794deb27349253c5ecff3ecd47ce9982d17aa81a968aaa8e4b9 |
| simulation_raw.csv | 4650498 | aee06af7db59f4df3748db8c0e2e7795fa2995dab14f3c317ff5c2220bd034f4 |
| simulation_summary.csv | 96156 | 1d2c2115ec5f30b9e97e9d7af6f50c9d1d8366addf619d6276e546a70985418c |
| source_hashes.json | 2027 | aecbf4a6e3bd06144cfe54cfbcdfc97a4a72d800aa3976e979588bdc838edb59 |
| tokenization.csv | 65373 | 87e96cc586bb214b2a1454bc4c6e538a1bae4e8f9e84831cffe1058371e5c9f7 |
| tokenization.json | 166389 | b25afbc9d18030a1b932e9b4317a16bc3334c5b1762f9ed5bb73188d1a5a023a |
