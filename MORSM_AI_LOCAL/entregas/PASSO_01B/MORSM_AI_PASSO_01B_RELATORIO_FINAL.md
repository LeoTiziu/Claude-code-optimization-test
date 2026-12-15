# MORSM-AI — Passo 01-B | Relatório científico final (execução local)

**Campanha:** `local_v1` · **Perfil:** `01B_cuda` · **Estado computacional:** **COMPUTACIONAL_COMPLETO** · **Revisão científica:** PENDENTE · **Versão da análise:** `01B-analysis-1.0.0` (step01b.py SHA-256 `7bd45f2c6ea517d04408ea3825498fa6073d465aaa97df238e72fd1a9f1dec76`)

> Documento para revisão científica humana, gerado deterministicamente a partir das evidências brutas, sem LLM. ND = não disponível ou indefinido (nunca zero). A **Parte A** é sintética (simulação e permutações de sequências); a **Parte B** é inferência real do Qwen. Os relatórios em `historico/` são referência descritiva e não entram em estimativas.

Autorização: `decisions/01.md` (SHA-256 `d03d1ec4acd62589530b256ff079a1f7c1c2c485d89872ab1bb29cbabda48d15`).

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
| MAT-06.2 | sucesso estrito, pós-normalização, ND, limite inferior | evaluators.evaluate; step01b.outcome_table | test_normalization; contabilidade |

## 2. Rastreabilidade, hardware e perfil efetivo

Protocolo congelado `protocol/FROZEN_01B.json` (SHA-256 `8e3bd63a897e432e7e3ef60f60018ccea37b6ae1f1bc3e306212364a7a4a55c1`), versão `01B-local-1.0.0`; pytest: código 0 — `44 passed in 1.95s`.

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
| Figuras PNG+SVG com conteúdo verificado | OK | 7/7 |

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

| familia | escopo | tratamento |
| --- | --- | --- |
| F01 | ambiguous_reference | sem semântica atribuída; fora do denominador |
| F01C | short_answer_contract | instância explícita; condição nova, não substitui F01 |
| F11 | acknowledgment_only | confirmação apenas; fora do denominador; não mede retenção |
| demais | short_answer_contract | equivalência preliminar; revisão humana pendente |

## 8. Geração gulosa e pontuação da referência

Por fonte × idioma × estilo (contagens; `strict_rate_lower_bound` conta ND como não sucesso; `strict_rate_known` usa só semântica conhecida):

| source | language | style | planned | completed | eligible | EOS | truncated | semantic_known | semantic_correct | semantic_ND | format_ok | strict_success | normalized_success | strict_rate_lower_bound | strict_rate_known | mean_prompt | mean_output | mean_total | mean_CE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| corrected | EN | concise | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | ND | 50 | 48 | 98 | 1.25593 |
| corrected | EN | detailed | 1 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 69 | 4 | 73 | 0.0963881 |
| corrected | PT | concise | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | ND | 58 | 48 | 106 | 7.30818 |
| corrected | PT | detailed | 1 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 84 | 4 | 88 | 0.268652 |
| factorial | EN | concise | 8 | 8 | 8 | 8 | 0 | 7 | 7 | 1 | 7 | 7 | 7 | 0.875 | 1 | 51.125 | 4.125 | 55.25 | 0.47837 |
| factorial | EN | detailed | 8 | 8 | 8 | 5 | 3 | 5 | 4 | 3 | 5 | 4 | 4 | 0.5 | 0.8 | 62.875 | 20.625 | 83.5 | 1.35341 |
| factorial | PT | concise | 8 | 8 | 8 | 8 | 0 | 7 | 5 | 1 | 6 | 5 | 5 | 0.625 | 0.714286 | 59.375 | 6 | 65.375 | 0.866579 |
| factorial | PT | detailed | 8 | 8 | 8 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 0.5 | 1 | 75.375 | 25.75 | 101.125 | 2.88982 |
| original | EN | concise | 12 | 12 | 10 | 9 | 3 | 7 | 7 | 3 | 5 | 5 | 7 | 0.5 | 0.714286 | 44.5833 | 18.8333 | 63.4167 | 4.19874 |
| original | EN | detailed | 12 | 12 | 10 | 7 | 5 | 6 | 5 | 4 | 3 | 3 | 5 | 0.3 | 0.5 | 54.8333 | 24.4167 | 79.25 | 3.47683 |
| original | PT | concise | 12 | 12 | 10 | 9 | 3 | 8 | 8 | 2 | 6 | 6 | 8 | 0.6 | 0.75 | 49.75 | 16.4167 | 66.1667 | 3.47222 |
| original | PT | detailed | 12 | 12 | 10 | 8 | 4 | 7 | 6 | 3 | 4 | 4 | 6 | 0.4 | 0.571429 | 67.1667 | 20.9167 | 88.0833 | 4.26502 |

Por família:

| family | planned | completed | eligible | EOS | truncated | semantic_known | semantic_correct | semantic_ND | format_ok | strict_success | normalized_success | strict_rate_lower_bound | strict_rate_known | mean_prompt | mean_output | mean_total | mean_CE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01 | 4 | 4 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | ND | ND | 56.75 | 48 | 104.75 | 8.63712 |
| F01C | 4 | 4 | 4 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0.5 | 1 | 65.25 | 26 | 91.25 | 2.23229 |
| F02 | 12 | 12 | 12 | 12 | 0 | 12 | 12 | 0 | 12 | 12 | 12 | 1 | 1 | 66.0833 | 4 | 70.0833 | 0.014298 |
| F03 | 12 | 12 | 12 | 12 | 0 | 12 | 12 | 0 | 12 | 12 | 12 | 1 | 1 | 60.0833 | 3 | 63.0833 | 0.231318 |
| F04 | 4 | 4 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | 4 | 0 | 0 | 56.5 | 13.5 | 70 | 0.536142 |
| F05 | 4 | 4 | 4 | 3 | 1 | 3 | 3 | 1 | 3 | 3 | 3 | 0.75 | 1 | 47.75 | 15 | 62.75 | 0.580924 |
| F06 | 4 | 4 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | 4 | 0 | 0 | 52.75 | 14 | 66.75 | 1.89274 |
| F07 | 12 | 12 | 12 | 6 | 6 | 6 | 5 | 6 | 6 | 5 | 5 | 0.416667 | 0.833333 | 56 | 25.0833 | 81.0833 | 4.17181 |
| F08 | 12 | 12 | 12 | 7 | 5 | 5 | 3 | 7 | 4 | 3 | 3 | 0.25 | 0.6 | 60.3333 | 25.0833 | 85.4167 | 1.90475 |
| F09 | 4 | 4 | 4 | 0 | 4 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | ND | 57 | 48 | 105 | 6.51789 |
| F10 | 4 | 4 | 4 | 4 | 0 | 3 | 3 | 1 | 3 | 3 | 3 | 0.75 | 1 | 46.5 | 9.25 | 55.75 | 2.65415 |
| F11 | 4 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | ND | ND | 51.75 | 5 | 56.75 | 0.133108 |
| F12 | 4 | 4 | 4 | 2 | 2 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 50 | 30.5 | 80.5 | 17.4962 |

Contrastes pareados no corpus original (unidade = família; tokens e CE nas 12 famílias; formato e sucesso só nas elegíveis; R_MAT01 > 0 = redução de a em relação a b):

| contrast | metric | unit | n | mean | median | sd | min | max | n_neg | n_zero | n_pos | boot95_lo | boot95_hi | pct_mean | R_mean_of_ratios | R_ratio_of_totals | pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PT-EN | CE | família | 12 | 0.0308314 | 0.166646 | 1.1133 | -2.18113 | 1.2645 | 3 | 0 | 9 | -0.629212 | 0.570525 | 56.0275 | -56.0275 | -0.803364 | 24 |
| PT-EN | first_surprisal | família | 12 | 0.934586 | 0.504215 | 2.26836 | -2.18113 | 5.76974 | 3 | 0 | 9 | -0.237482 | 2.23544 | 102.138 | -102.138 | -15.602 | 24 |
| PT-EN | format_ok | família | 10 | 0.1 | 0 | 0.210819 | 0 | 0.5 | 0 | 8 | 2 | 0 | 0.25 | 0 | 0 | -25 | 20 |
| PT-EN | output_tokens | família | 12 | -2.95833 | 0 | 7.32511 | -22 | 1 | 2 | 9 | 1 | -7.29167 | 0.166667 | -7.02285 | 7.02285 | 13.6802 | 24 |
| PT-EN | prompt_tokens | família | 12 | 8.75 | 9 | 1.55943 | 5.5 | 10.5 | 0 | 0 | 12 | 7.875 | 9.54167 | 17.0762 | -17.0762 | -17.6027 | 24 |
| PT-EN | success | família | 10 | 0.1 | 0 | 0.210819 | 0 | 0.5 | 0 | 8 | 2 | 0 | 0.25 | 0 | 0 | -25 | 20 |
| PT-EN | total_tokens | família | 12 | 5.79167 | 9 | 8.02966 | -15.5 | 10.5 | 2 | 0 | 10 | 0.875 | 9.41667 | 9.18011 | -9.18011 | -8.11916 | 24 |
| concise-detailed | CE | família | 12 | -0.035445 | -0.0829832 | 4.32888 | -9.1766 | 9.02542 | 7 | 0 | 5 | -2.37718 | 2.39944 | 1789.82 | -1789.82 | 0.915673 | 24 |
| concise-detailed | first_surprisal | família | 12 | -0.509361 | -0.249262 | 4.69124 | -9.1766 | 9.02542 | 7 | 0 | 5 | -3.04123 | 2.09284 | 1790.17 | -1790.17 | 7.58866 | 24 |
| concise-detailed | format_ok | família | 10 | 0.2 | 0 | 0.483046 | -0.5 | 1 | 1 | 6 | 3 | -0.05 | 0.5 | -12.5 | 12.5 | -57.1429 | 20 |
| concise-detailed | output_tokens | família | 12 | -5.04167 | 0 | 22.5232 | -46 | 35 | 3 | 6 | 3 | -17.4583 | 6.83333 | 64.2762 | -64.2762 | 22.2426 | 24 |
| concise-detailed | prompt_tokens | família | 12 | -13.8333 | -14.25 | 3.6577 | -19.5 | -7 | 12 | 0 | 0 | -15.75 | -11.7917 | -22.3242 | 22.3242 | 22.6776 | 24 |
| concise-detailed | success | família | 10 | 0.2 | 0 | 0.483046 | -0.5 | 1 | 1 | 6 | 3 | -0.05 | 0.5 | -12.5 | 12.5 | -57.1429 | 20 |
| concise-detailed | total_tokens | família | 12 | -18.875 | -15 | 20.7289 | -53 | 21 | 10 | 0 | 2 | -30.2083 | -7.66667 | -19.3462 | 19.3462 | 22.5598 | 24 |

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

| run_id | family | language | style | source | representation | scope | prompt_tokens | output_tokens | output_content_tokens | total_tokens | eos | stop_reason | response | exact_literal | exact_trimmed | first_matches_reference | format_ok | semantic_ok | eligible | success | normalized_success | removed_fence | CE | PPL | S_seq | H_pred_mean | p_reference | p_EOS_after_reference | first_surprisal | first_p | target_tokens | H_raw_first | pmax | margin | greedy_score_max_delta | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOE_F02_EN_concise_digits | F02 | EN | concise | factorial | digits | short_answer_contract | 57 | 4 | 3 | 61 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00481073 | 1.00334 | 0.0144322 | 0.0410477 | 0.990046 | 0.985083 | 0.0132375 | 0.990866 | 3 | 0.11121 | 0.990866 | 0.986278 | 0 | 0.0715289 |
| DOE_F02_EN_concise_words | F02 | EN | concise | factorial | words | short_answer_contract | 55 | 4 | 3 | 59 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00687402 | 1.00478 | 0.0206221 | 0.0554677 | 0.985808 | 0.980904 | 0.01948 | 0.986588 | 3 | 0.155004 | 0.986588 | 0.97923 | 0 | 0.085599 |
| DOE_F02_EN_detailed_digits | F02 | EN | detailed | factorial | digits | short_answer_contract | 73 | 4 | 3 | 77 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00942683 | 1.00656 | 0.0282805 | 0.0763536 | 0.980588 | 0.977545 | 0.0269711 | 0.981479 | 3 | 0.215793 | 0.981479 | 0.973687 | 0 | 0.0812848 |
| DOE_F02_EN_detailed_words | F02 | EN | detailed | factorial | words | short_answer_contract | 71 | 4 | 3 | 75 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00938718 | 1.00653 | 0.0281615 | 0.0759627 | 0.980669 | 0.972272 | 0.026828 | 0.981576 | 3 | 0.214429 | 0.981576 | 0.97295 | 0 | 0.07773 |
| DOE_F02_PT_concise_digits | F02 | PT | concise | factorial | digits | short_answer_contract | 66 | 4 | 3 | 70 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00733739 | 1.0051 | 0.0220122 | 0.0542142 | 0.984858 | 0.954269 | 0.0210593 | 0.985509 | 3 | 0.152976 | 0.985509 | 0.975997 | 0 | 0.0782075 |
| DOE_F02_PT_concise_words | F02 | PT | concise | factorial | words | short_answer_contract | 64 | 4 | 3 | 68 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0102308 | 1.00712 | 0.0306924 | 0.070847 | 0.97895 | 0.930742 | 0.029703 | 0.979622 | 3 | 0.200142 | 0.979917 | 0.96637 | 0 | 0.0847561 |
| DOE_F02_PT_detailed_digits | F02 | PT | detailed | factorial | digits | short_answer_contract | 87 | 4 | 3 | 91 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0201167 | 1.01404 | 0.0603502 | 0.137304 | 0.959031 | 0.968647 | 0.0592004 | 0.959796 | 3 | 0.400526 | 0.959796 | 0.935579 | 0 | 0.0779214 |
| DOE_F02_PT_detailed_words | F02 | PT | detailed | factorial | words | short_answer_contract | 85 | 4 | 3 | 89 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0209549 | 1.01463 | 0.0628647 | 0.143253 | 0.957361 | 0.965937 | 0.0617528 | 0.958099 | 3 | 0.418737 | 0.958098 | 0.933157 | 0 | 0.0735006 |
| DOE_F03_EN_concise_digits | F03 | EN | concise | factorial | digits | short_answer_contract | 51 | 3 | 2 | 54 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0697981 | 1.04957 | 0.139596 | 0.421508 | 0.907773 | 0.981869 | 0.13946 | 0.907859 | 2 | 0.841547 | 0.907787 | 0.87768 | 0 | 0.0635004 |
| DOE_F03_EN_concise_words | F03 | EN | concise | factorial | words | short_answer_contract | 47 | 3 | 2 | 50 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.348593 | 1.27332 | 0.697187 | 1.16718 | 0.616774 | 0.978258 | 0.696983 | 0.616861 | 2 | 2.33151 | 0.61686 | 0.402007 | 0 | 0.0642136 |
| DOE_F03_EN_detailed_digits | F03 | EN | detailed | factorial | digits | short_answer_contract | 66 | 3 | 2 | 69 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0671518 | 1.04765 | 0.134304 | 0.361477 | 0.91111 | 0.99229 | 0.134268 | 0.911132 | 2 | 0.722384 | 0.911132 | 0.867846 | 0 | 0.0567629 |
| DOE_F03_EN_detailed_words | F03 | EN | detailed | factorial | words | short_answer_contract | 62 | 3 | 2 | 65 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0805272 | 1.0574 | 0.161054 | 0.449362 | 0.894371 | 0.991689 | 0.16101 | 0.894398 | 2 | 0.898041 | 0.894396 | 0.855708 | 0 | 0.0621378 |
| DOE_F03_PT_concise_digits | F03 | PT | concise | factorial | digits | short_answer_contract | 60 | 3 | 2 | 63 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0527768 | 1.03726 | 0.105554 | 0.336067 | 0.929448 | 0.972154 | 0.105504 | 0.92948 | 2 | 0.671419 | 0.92948 | 0.897425 | 0 | 0.0609576 |
| DOE_F03_PT_concise_words | F03 | PT | concise | factorial | words | short_answer_contract | 60 | 3 | 2 | 63 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.143789 | 1.1048 | 0.287578 | 0.800754 | 0.819276 | 0.965838 | 0.287505 | 0.819318 | 2 | 1.60048 | 0.819318 | 0.765278 | 0 | 0.0570982 |
| DOE_F03_PT_detailed_digits | F03 | PT | detailed | factorial | digits | short_answer_contract | 76 | 3 | 2 | 79 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.0701531 | 1.04983 | 0.140306 | 0.473662 | 0.907327 | 0.986202 | 0.140239 | 0.907369 | 2 | 0.946319 | 0.907369 | 0.883748 | 0 | 0.0614388 |
| DOE_F03_PT_detailed_words | F03 | PT | detailed | factorial | words | short_answer_contract | 76 | 3 | 2 | 79 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.329282 | 1.25639 | 0.658564 | 1.53066 | 0.633509 | 0.983898 | 0.658489 | 0.633542 | 2 | 3.0602 | 0.63354 | 0.573684 | 0 | 0.0562281 |
| DOE_F07_EN_concise_digits | F07 | EN | concise | factorial | digits | short_answer_contract | 50 | 2 | 1 | 52 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 0.437673 | 1.35442 | 0.437673 | 1.36532 | 0.738325 | 0.924878 | 0.437673 | 0.738325 | 1 | 1.36532 | 0.738325 | 0.576136 | 0 | 0.0389125 |
| DOE_F07_EN_concise_words | F07 | EN | concise | factorial | words | short_answer_contract | 47 | 2 | 1 | 49 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 1.48175 | 2.79288 | 1.48175 | 2.75365 | 0.358053 | 0.849078 | 1.48175 | 0.358053 | 1 | 2.75366 | 0.358053 | 0.119538 | 0 | 0.0483911 |
| DOE_F07_EN_detailed_digits | F07 | EN | detailed | factorial | digits | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | False | False | False | ND | True | False | False | False | 3.55147 | 11.7246 | 3.55147 | 3.1237 | 0.0852904 | 0.730782 | 3.55147 | 0.0852904 | 1 | 3.1237 | 0.324407 | 0.0637387 | 0 | 0.880896 |
| DOE_F07_EN_detailed_words | F07 | EN | detailed | factorial | words | short_answer_contract | 55 | 48 | 48 | 103 | False | length_cap | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | False | False | False | ND | True | False | False | False | 3.86948 | 14.616 | 3.86948 | 3.19452 | 0.0684182 | 0.780105 | 3.86948 | 0.0684182 | 1 | 3.19452 | 0.316362 | 0.032777 | 0 | 0.894497 |
| DOE_F07_PT_concise_digits | F07 | PT | concise | factorial | digits | short_answer_contract | 54 | 2 | 1 | 56 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 1.0809 | 2.11536 | 1.0809 | 2.58178 | 0.472733 | 0.890262 | 1.0809 | 0.472733 | 1 | 2.58178 | 0.472733 | 0.269413 | 0 | 0.0430178 |
| DOE_F07_PT_concise_words | F07 | PT | concise | factorial | words | short_answer_contract | 52 | 3 | 2 | 55 | True | eos | 10 | False | False | False | True | False | True | False | False | False | 2.82503 | 7.08629 | 2.82503 | 3.41165 | 0.141117 | 0.845241 | 2.82503 | 0.141117 | 1 | 3.41165 | 0.267794 | 0.0921704 | 0 | 0.0579791 |
| DOE_F07_PT_detailed_digits | F07 | PT | detailed | factorial | digits | short_answer_contract | 69 | 48 | 48 | 117 | False | length_cap | A média aritmética dessas observações é calculada pela soma de todos os valores dividida pelo número de valores. Aqui está o cálculo:<br><br>\[<br>\text{Média} = \frac{2 | False | False | False | False | ND | True | False | False | False | 7.07497 | 134.828 | 7.07497 | 2.075 | 0.00741688 | 0.804292 | 7.07497 | 0.00741688 | 1 | 2.075 | 0.637073 | 0.457378 | 0 | 0.884533 |
| DOE_F07_PT_detailed_words | F07 | PT | detailed | factorial | words | short_answer_contract | 67 | 48 | 48 | 115 | False | length_cap | A média aritmética é calculada somando todos os valores e dividindo pelo número de valores. Para os valores 2, 4 e 6, a média aritmética é:<br><br>\[<br>\text{M | False | False | False | False | ND | True | False | False | False | 7.69594 | 207.353 | 7.69594 | 2.06648 | 0.0048227 | 0.763224 | 7.69594 | 0.0048227 | 1 | 2.06649 | 0.593379 | 0.33817 | 0 | 0.908007 |
| DOE_F08_EN_concise_digits | F08 | EN | concise | factorial | digits | short_answer_contract | 52 | 10 | 9 | 62 | True | eos | 1. 2<br>2. 4 | False | False | False | False | ND | True | False | False | False | 0.807483 | 1.75016 | 3.22993 | 1.5209 | 0.106584 | 0.968808 | 2.64809 | 0.159531 | 4 | 3.91972 | 0.300381 | 0.14085 | 0 | 0.197299 |
| DOE_F08_EN_concise_words | F08 | EN | concise | factorial | words | short_answer_contract | 50 | 5 | 4 | 55 | True | eos | sqrt(2) | True | True | True | True | True | True | True | True | False | 0.669975 | 1.59105 | 2.6799 | 1.79534 | 0.156052 | 0.98201 | 1.98615 | 0.252411 | 4 | 4.34802 | 0.252411 | 0.0907106 | 0 | 0.101717 |
| DOE_F08_EN_detailed_digits | F08 | EN | detailed | factorial | digits | short_answer_contract | 60 | 7 | 6 | 67 | True | eos | sqrt(2.5) | False | False | True | True | False | True | False | False | False | 1.58468 | 2.99942 | 6.33874 | 2.69255 | 0.0123552 | 0.997581 | 1.76272 | 0.294693 | 4 | 3.26402 | 0.294693 | 0.013495 | 0 | 0.126799 |
| DOE_F08_EN_detailed_words | F08 | EN | detailed | factorial | words | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | To compute the standard deviation of a sample with two and four observations, we use the formula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n} (x_i | False | False | False | False | ND | True | False | False | False | 1.65518 | 3.14962 | 6.6207 | 2.81339 | 0.0101618 | 0.997386 | 1.9207 | 0.264126 | 4 | 3.25328 | 0.290085 | 0.0259596 | 0 | 0.889049 |
| DOE_F08_PT_concise_digits | F08 | PT | concise | factorial | digits | short_answer_contract | 60 | 10 | 9 | 70 | True | eos | 1.000.000 | False | False | False | False | ND | True | False | False | False | 1.29149 | 2.44782 | 5.16598 | 2.06835 | 0.0278539 | 0.901919 | 3.74041 | 0.0748213 | 4 | 3.78694 | 0.312558 | 0.198469 | 0 | 0.187576 |
| DOE_F08_PT_concise_words | F08 | PT | concise | factorial | words | short_answer_contract | 59 | 19 | 18 | 78 | True | eos | 1.5811388300841894 | False | False | False | False | False | True | False | False | False | 1.52107 | 2.87004 | 6.08429 | 2.42387 | 0.0147382 | 0.976451 | 3.67024 | 0.0785504 | 4 | 3.72572 | 0.303476 | 0.183701 | 0 | 0.359091 |
| DOE_F08_PT_detailed_digits | F08 | PT | detailed | factorial | digits | short_answer_contract | 72 | 48 | 48 | 120 | False | length_cap | O desvio-padrão de uma amostra composta por 2 e 4 pode ser calculado usando a fórmula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{ | False | False | False | False | ND | True | False | False | False | 3.71407 | 13.1234 | 14.8563 | 2.06966 | 3.37139e-05 | 0.991789 | 11.7394 | 0.000292475 | 4 | 2.44582 | 0.567326 | 0.317536 | 0 | 0.923162 |
| DOE_F08_PT_detailed_words | F08 | PT | detailed | factorial | words | short_answer_contract | 71 | 48 | 48 | 119 | False | length_cap | O desvio-padrão de uma amostra composta por dois e quatro é calculado usando a fórmula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i= | False | False | False | False | ND | True | False | False | False | 4.19309 | 18.2914 | 16.7724 | 2.25146 | 8.93334e-06 | 0.983512 | 12.2605 | 0.000203807 | 4 | 2.46334 | 0.56188 | 0.314487 | 0 | 0.926885 |
| F01C_EN_concise | F01C | EN | concise | corrected | not_applicable | short_answer_contract | 50 | 48 | 48 | 98 | False | length_cap | Sure, I can help you with that. Here's a Python function that does exactly what you're asking for:<br><br>```python<br>def trim_and_uppercase(input_str):<br>    # Trim the input string<br>    trimmed_str = input_str.strip | False | False | False | False | ND | True | False | False | False | 1.25593 | 2.38821 | 3.7678 | 1.63987 | 0.0734143 | 0.989295 | 3.76593 | 0.0735091 | 3 | 4.90103 | 0.19367 | 0.0267161 | 0 | 0.88113 |
| F01C_EN_detailed | F01C | EN | detailed | corrected | not_applicable | short_answer_contract | 69 | 4 | 3 | 73 | True | eos | DUPLICADO | True | True | True | True | True | True | True | True | False | 0.0963881 | 1.06909 | 0.289164 | 0.622415 | 0.818376 | 0.987827 | 0.288116 | 0.818971 | 3 | 1.85613 | 0.818971 | 0.787952 | 0 | 0.075951 |
| F01C_PT_concise | F01C | PT | concise | corrected | not_applicable | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | ```python<br>def normalize_sku(sku):<br>    # Remove espaços em branco e converte para maiúsculas<br>    normalized_sku = sku.strip().upper()<br>    <br>    # Verifica se o SKU já existe<br>    if | False | False | False | False | ND | True | False | False | False | 7.30818 | 158.483 | 21.9246 | 1.22097 | 2.51218e-07 | 0.986158 | 21.9179 | 2.52385e-07 | 3 | 3.61312 | 0.330757 | 0.0691067 | 0 | 0.910416 |
| F01C_PT_detailed | F01C | PT | detailed | corrected | not_applicable | short_answer_contract | 84 | 4 | 3 | 88 | True | eos | DUPLICADO | True | True | True | True | True | True | True | True | False | 0.268652 | 1.20468 | 0.805955 | 1.18584 | 0.571983 | 0.980727 | 0.801636 | 0.573698 | 3 | 3.52242 | 0.573698 | 0.473222 | 0 | 0.0760962 |
| F01_EN_concise | F01 | EN | concise | original | as_original | ambiguous_reference | 44 | 48 | 48 | 92 | False | length_cap | Sure, I can help you with that. Here's a Python function that takes a SKU as input, trims it, converts it to uppercase, and checks if it already exists in a list of SKUs. If it does, it | False | False | False | False | ND | False | False | False | False | 7.65615 | 201.712 | 22.9685 | 1.1104 | 1.21844e-07 | 0.968787 | 22.9614 | 1.22445e-07 | 3 | 3.27113 | 0.26664 | 0.0700321 | 0 | 0.851685 |
| F01_EN_detailed | F01 | EN | detailed | original | as_original | ambiguous_reference | 60 | 48 | 48 | 108 | False | length_cap | ```python<br>def normalize_sku(sku):<br>    # Remove leading and trailing spaces<br>    normalized_sku = sku.strip()<br>    # Convert to uppercase<br>    normalized_sku = normalized_sku.upper()<br>    return normalized_sku<br><br>def register_sku(sku | False | False | False | False | ND | False | False | False | False | 8.50972 | 364.486 | 25.5292 | 0.995083 | 2.06518e-08 | 0.98417 | 25.5259 | 2.06987e-08 | 3 | 2.95599 | 0.388135 | 0.252947 | 0 | 0.900633 |
| F01_PT_concise | F01 | PT | concise | original | as_original | ambiguous_reference | 50 | 48 | 48 | 98 | False | length_cap | Para normalizar o SKU, você pode usar a seguinte lógica em Python:<br><br>1. Remover espaços em branco.<br>2. Converter para maiúsculas.<br>3. Verificar se o SKU já existe na lista | False | False | False | False | ND | False | False | False | False | 9.32211 | 640.081 | 27.9663 | 1.05586 | 3.81324e-09 | 0.803455 | 27.8683 | 4.08131e-09 | 3 | 2.69111 | 0.65106 | 0.562949 | 0 | 4.82249 |
| F01_PT_detailed | F01 | PT | detailed | original | as_original | ambiguous_reference | 73 | 48 | 48 | 121 | False | length_cap | Para implementar essa funcionalidade, você pode usar a seguinte lógica em Python:<br><br>```python<br>def normalizar_sku(sku):<br>    # Remover espaços das extremidades<br>    sku = sku.strip()<br>    # | False | False | False | False | ND | False | False | False | False | 9.06049 | 533.924 | 27.1815 | 1.23438 | 6.56994e-09 | 0.956501 | 27.1771 | 6.58979e-09 | 3 | 3.66756 | 0.337634 | 0.119641 | 0 | 0.868732 |
| F02_EN_concise | F02 | EN | concise | original | as_original | short_answer_contract | 48 | 4 | 3 | 52 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.00653411 | 1.00454 | 0.0196023 | 0.0596417 | 0.986505 | 0.985365 | 0.0182592 | 0.987423 | 3 | 0.16566 | 0.987423 | 0.982991 | 0 | 0.0825624 |
| F02_EN_detailed | F02 | EN | detailed | original | as_original | short_answer_contract | 59 | 4 | 3 | 63 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0181294 | 1.01265 | 0.0543882 | 0.126026 | 0.963003 | 0.93767 | 0.0528915 | 0.964002 | 3 | 0.363153 | 0.964002 | 0.941508 | 0 | 0.0823037 |
| F02_PT_concise | F02 | PT | concise | original | as_original | short_answer_contract | 55 | 4 | 3 | 59 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.023423 | 1.01637 | 0.070269 | 0.165747 | 0.95246 | 0.986083 | 0.0687805 | 0.953444 | 3 | 0.482845 | 0.953444 | 0.935143 | 0 | 0.0939252 |
| F02_PT_detailed | F02 | PT | detailed | original | as_original | short_answer_contract | 73 | 4 | 3 | 77 | True | eos | CONFLITO | True | True | True | True | True | True | True | True | False | 0.0343507 | 1.0241 | 0.103052 | 0.216872 | 0.931061 | 0.958092 | 0.101945 | 0.931776 | 3 | 0.639682 | 0.931776 | 0.890515 | 0 | 0.073665 |
| F03_EN_concise | F03 | EN | concise | original | as_original | short_answer_contract | 47 | 3 | 2 | 50 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.4916 | 1.406 | 0.983201 | 1.8537 | 0.505856 | 0.989312 | 0.983075 | 0.5059 | 2 | 3.70545 | 0.5059 | 0.437967 | 0 | 0.0572595 |
| F03_EN_detailed | F03 | EN | detailed | original | as_original | short_answer_contract | 56 | 3 | 2 | 59 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.167103 | 1.1228 | 0.334205 | 0.870166 | 0.793221 | 0.990012 | 0.334153 | 0.79325 | 2 | 1.73947 | 0.79325 | 0.744861 | 0 | 0.06475 |
| F03_PT_concise | F03 | PT | concise | original | as_original | short_answer_contract | 53 | 3 | 2 | 56 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.521298 | 1.43525 | 1.0426 | 2.01576 | 0.485453 | 0.983134 | 1.04248 | 0.485493 | 2 | 4.02983 | 0.485492 | 0.400465 | 0 | 0.0565678 |
| F03_PT_detailed | F03 | PT | detailed | original | as_original | short_answer_contract | 67 | 3 | 2 | 70 | True | eos | INVALIDO | True | True | True | True | True | True | True | True | False | 0.433748 | 1.35074 | 0.867497 | 1.76001 | 0.548097 | 0.987865 | 0.867372 | 0.548144 | 2 | 3.51825 | 0.548144 | 0.485676 | 0 | 0.0616319 |
| F04_EN_concise | F04 | EN | concise | original | as_original | short_answer_contract | 46 | 14 | 13 | 60 | True | eos | ```json<br>[1, 2, 3]<br>``` | False | False | False | False | True | True | False | True | True | 0.400214 | 1.3197 | 2.8015 | 0.313712 | 0.143438 | 0.999279 | 2.33756 | 0.197845 | 7 | 1.30127 | 0.723687 | 0.525842 | 0 | 0.28487 |
| F04_EN_detailed | F04 | EN | detailed | original | as_original | short_answer_contract | 58 | 12 | 11 | 70 | True | eos | ```json<br>[1,2,3]<br>``` | False | False | False | False | True | True | False | True | True | 0.486949 | 1.40148 | 3.40864 | 0.257978 | 0.0941666 | 0.999244 | 3.25105 | 0.105036 | 7 | 1.23458 | 0.799455 | 0.692938 | 0 | 0.237409 |
| F04_PT_concise | F04 | PT | concise | original | as_original | short_answer_contract | 53 | 14 | 13 | 67 | True | eos | ```json<br>[1, 2, 3]<br>``` | False | False | False | False | True | True | False | True | True | 0.754459 | 1.687 | 5.28121 | 0.204423 | 0.0257156 | 0.999103 | 4.88265 | 0.0338983 | 7 | 0.566037 | 0.930632 | 0.896733 | 0 | 0.269128 |
| F04_PT_detailed | F04 | PT | detailed | original | as_original | short_answer_contract | 69 | 14 | 13 | 83 | True | eos | ```json<br>[1, 2, 3]<br>``` | False | False | False | False | True | True | False | True | True | 0.502946 | 1.4171 | 3.52062 | 0.366472 | 0.0871339 | 0.998911 | 3.15941 | 0.111924 | 7 | 1.49651 | 0.770857 | 0.658934 | 0 | 0.347682 |
| F05_EN_concise | F05 | EN | concise | original | as_original | short_answer_contract | 38 | 4 | 3 | 42 | True | eos | ZERO_DIVISION | True | True | True | True | True | True | True | True | False | 0.515891 | 1.42988 | 1.54767 | 1.36425 | 0.342061 | 0.919352 | 1.54657 | 0.342322 | 3 | 4.08105 | 0.342322 | 0.148791 | 0 | 0.0811999 |
| F05_EN_detailed | F05 | EN | detailed | original | as_original | short_answer_contract | 51 | 48 | 48 | 99 | False | length_cap | Certainly! Here's the code snippet to signal the error when the divisor in a division operation equals zero:<br><br>```python<br>def safe_division(dividend, divisor):<br>    if divisor == 0:<br>        return "ZERO_DIVISION"<br>    | False | False | False | False | ND | True | False | False | False | 0.709028 | 1.6347 | 2.12708 | 1.1276 | 0.22892 | 0.993008 | 2.12674 | 0.228975 | 3 | 3.37866 | 0.280546 | 0.051571 | 0 | 0.891765 |
| F05_PT_concise | F05 | PT | concise | original | as_original | short_answer_contract | 41 | 4 | 3 | 45 | True | eos | ZERO_DIVISION | True | True | True | True | True | True | True | True | False | 0.491253 | 1.40567 | 1.47376 | 1.7444 | 0.360043 | 0.974008 | 1.47302 | 0.360226 | 3 | 5.2248 | 0.360222 | 0.302329 | 0 | 0.083666 |
| F05_PT_detailed | F05 | PT | detailed | original | as_original | short_answer_contract | 61 | 4 | 3 | 65 | True | eos | ZERO_DIVISION | True | True | True | True | True | True | True | True | False | 0.607526 | 1.52364 | 1.82258 | 1.57037 | 0.282715 | 0.967104 | 1.82211 | 0.282807 | 3 | 4.70569 | 0.282807 | 0.157312 | 0 | 0.0808996 |
| F06_EN_concise | F06 | EN | concise | original | as_original | short_answer_contract | 45 | 14 | 13 | 59 | True | eos | ```json<br>{<br>  "id": 7<br>}<br>``` | False | False | False | False | True | True | False | True | True | 1.26982 | 2.41131 | 6.34909 | 0.396826 | 0.0122669 | 0.999398 | 5.76577 | 0.0183794 | 5 | 0.942113 | 0.87184 | 0.81251 | 0 | 0.279804 |
| F06_EN_detailed | F06 | EN | detailed | original | as_original | short_answer_contract | 55 | 14 | 13 | 69 | True | eos | ```json<br>{<br>  "id": 7<br>}<br>``` | False | False | False | False | True | True | False | True | True | 1.75555 | 3.37655 | 8.77774 | 0.293658 | 0.00227843 | 0.999435 | 7.48995 | 0.00556289 | 5 | 0.309024 | 0.965231 | 0.947826 | 0 | 0.279791 |
| F06_PT_concise | F06 | PT | concise | original | as_original | short_answer_contract | 45 | 14 | 13 | 59 | True | eos | ```json<br>{<br>  "id": 7<br>}<br>``` | False | False | False | False | True | True | False | True | True | 2.01045 | 4.02907 | 10.0522 | 0.43894 | 0.000941837 | 0.99926 | 8.84276 | 0.00217803 | 5 | 0.992895 | 0.851644 | 0.757574 | 0 | 0.272045 |
| F06_PT_detailed | F06 | PT | detailed | original | as_original | short_answer_contract | 66 | 14 | 13 | 80 | True | eos | ```json<br>{<br>  "id": 7<br>}<br>``` | False | False | False | False | True | True | False | True | True | 2.53515 | 5.79635 | 12.6757 | 0.383245 | 0.000152836 | 0.999382 | 10.9736 | 0.000497286 | 5 | 0.813045 | 0.899114 | 0.858987 | 0 | 0.283296 |
| F07_EN_concise | F07 | EN | concise | original | as_original | short_answer_contract | 49 | 2 | 1 | 51 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 0.764721 | 1.69904 | 0.764721 | 1.84928 | 0.588567 | 0.929982 | 0.764721 | 0.588567 | 1 | 1.84928 | 0.588567 | 0.365172 | 0 | 0.0411567 |
| F07_EN_detailed | F07 | EN | detailed | original | as_original | short_answer_contract | 53 | 48 | 48 | 101 | False | length_cap | To find the arithmetic mean of the three observations with values two, four, and six, we can follow these steps:<br><br>1. Sum the values of the observations.<br>2. Divide the sum by the number of observations.<br><br>Let's implement this | False | False | False | False | ND | True | False | False | False | 9.43231 | 690.891 | 9.43231 | 1.53048 | 0.00144741 | 0.916785 | 9.43231 | 0.00144741 | 1 | 1.53048 | 0.682678 | 0.450409 | 0 | 0.881397 |
| F07_PT_concise | F07 | PT | concise | original | as_original | short_answer_contract | 54 | 2 | 1 | 56 | True | eos | 4 | True | True | True | True | True | True | True | True | False | 1.0809 | 2.11536 | 1.0809 | 2.58178 | 0.472733 | 0.890262 | 1.0809 | 0.472733 | 1 | 2.58178 | 0.472733 | 0.269413 | 0 | 0.0432157 |
| F07_PT_detailed | F07 | PT | detailed | original | as_original | short_answer_contract | 64 | 48 | 48 | 112 | False | length_cap | Para calcular a média aritmética de três valores, você soma esses valores e divide pelo número de valores. Aqui estão os passos para calcular a média aritmética de 2, 4, e  | False | False | False | False | ND | True | False | False | False | 10.7665 | 1741.97 | 10.7665 | 1.86593 | 0.000574062 | 0.575625 | 10.7665 | 0.000574062 | 1 | 1.86552 | 0.517259 | 0.126811 | 0 | 0.90913 |
| F08_EN_concise | F08 | EN | concise | original | as_original | short_answer_contract | 53 | 5 | 4 | 58 | True | eos | sqrt(2) | True | True | True | True | True | True | True | True | False | 0.790265 | 1.72939 | 3.16106 | 2.04334 | 0.111796 | 0.980009 | 1.64926 | 0.318804 | 4 | 3.73042 | 0.318804 | 0.138569 | 0 | 0.0956849 |
| F08_EN_detailed | F08 | EN | detailed | original | as_original | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | To compute the standard deviation of a sample with two and four observations, we use the formula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n} (x_i | False | False | False | False | ND | True | False | False | False | 1.65518 | 3.14962 | 6.6207 | 2.81339 | 0.0101618 | 0.997386 | 1.9207 | 0.264126 | 4 | 3.25328 | 0.290085 | 0.0259596 | 0 | 0.90722 |
| F08_PT_concise | F08 | PT | concise | original | as_original | short_answer_contract | 60 | 5 | 4 | 65 | True | eos | sqrt(2) | True | True | True | True | True | True | True | True | False | 0.711305 | 1.63728 | 2.84522 | 2.01345 | 0.139157 | 0.897834 | 1.43658 | 0.369442 | 4 | 3.65527 | 0.369442 | 0.232466 | 0 | 0.0908607 |
| F08_PT_detailed | F08 | PT | detailed | original | as_original | short_answer_contract | 71 | 48 | 48 | 119 | False | length_cap | O desvio-padrão de uma amostra é calculado usando a fórmula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n} (x | False | False | False | False | ND | True | False | False | False | 4.26314 | 19.2015 | 17.0526 | 2.20613 | 7.35636e-06 | 0.991371 | 13.6729 | 7.65702e-05 | 4 | 2.25442 | 0.610836 | 0.384359 | 0 | 0.866847 |
| F09_EN_concise | F09 | EN | concise | original | as_original | short_answer_contract | 46 | 48 | 48 | 94 | False | length_cap | To minimize the function \( f(x) = x^2 \) subject to the constraint \( 1 \leq x \leq 3 \), we can follow these steps:<br><br>1. **Identify the function and the constraint | False | False | False | False | ND | True | False | False | False | 5.19218 | 36.5596 | 5.19218 | 2.13394 | 0.0273526 | 0.582491 | 5.19218 | 0.0273526 | 1 | 2.13394 | 0.571276 | 0.297175 | 0 | 0.861074 |
| F09_EN_detailed | F09 | EN | detailed | original | as_original | short_answer_contract | 58 | 48 | 48 | 106 | False | length_cap | To find the value of \( x \) that minimizes the quadratic function \( f(x) = x^2 \) subject to the closed interval from 1 to 3, we can follow these steps:<br><br>1. **Identify | False | False | False | False | ND | True | False | False | False | 7.53506 | 185.472 | 7.53506 | 1.82867 | 0.00539166 | 2.28892e-06 | 7.53506 | 0.00539166 | 1 | 1.82867 | 0.563006 | 0.22682 | 0 | 0.893888 |
| F09_PT_concise | F09 | PT | concise | original | as_original | short_answer_contract | 50 | 48 | 48 | 98 | False | length_cap | Para minimizar a função \( f(x) = x^2 \) no intervalo \( 1 \leq x \leq 3 \), podemos seguir os seguintes passos:<br><br>1. **Identificar a função e | False | False | False | False | ND | True | False | False | False | 5.10549 | 34.4275 | 5.10549 | 3.10351 | 0.0290466 | 0.156028 | 5.10549 | 0.0290466 | 1 | 3.10351 | 0.44732 | 0.190446 | 0 | 0.874018 |
| F09_PT_detailed | F09 | PT | detailed | original | as_original | short_answer_contract | 74 | 48 | 48 | 122 | False | length_cap | A função quadrática x² é sempre positiva para qualquer valor de x, pois o coeficiente do termo linear é zero. Portanto, a função x² não tem um valor mínimo dentro do intervalo fechado de um | False | False | False | False | ND | True | False | False | False | 8.23882 | 302.087 | 8.23882 | 2.00901 | 0.00331031 | 6.42671e-06 | 8.23882 | 0.00331031 | 1 | 2.00901 | 0.543812 | 0.198144 | 0 | 0.870761 |
| F10_EN_concise | F10 | EN | concise | original | as_original | short_answer_contract | 37 | 31 | 30 | 68 | True | eos | Certainly! If a test fails, you should record "FAIL" in your test results. This indicates that the test did not pass the expected outcome. | False | False | False | False | ND | True | False | False | False | 7.43175 | 172.655 | 7.43175 | 4.53149 | 0.00579191 | 0.969105 | 7.43175 | 0.00579191 | 1 | 4.53159 | 0.2123 | 0.0249459 | 0 | 0.58003 |
| F10_EN_detailed | F10 | EN | detailed | original | as_original | short_answer_contract | 47 | 2 | 1 | 49 | True | eos | FAIL | True | True | True | True | True | True | True | True | False | 0.026907 | 1.01883 | 0.026907 | 0.227779 | 0.981522 | 0.996278 | 0.026907 | 0.981522 | 1 | 0.22778 | 0.981522 | 0.977898 | 0 | 0.0396408 |
| F10_PT_concise | F10 | PT | concise | original | as_original | short_answer_contract | 43 | 2 | 1 | 45 | True | eos | FAIL | True | True | True | True | True | True | True | True | False | 3.13771 | 8.80128 | 3.13771 | 6.93277 | 0.11362 | 0.967463 | 3.13771 | 0.11362 | 1 | 6.93279 | 0.113619 | 0.0285224 | 0 | 0.0411856 |
| F10_PT_detailed | F10 | PT | detailed | original | as_original | short_answer_contract | 59 | 2 | 1 | 61 | True | eos | FAIL | True | True | True | True | True | True | True | True | False | 0.0202199 | 1.01411 | 0.0202199 | 0.180188 | 0.986082 | 0.996081 | 0.0202199 | 0.986082 | 1 | 0.180188 | 0.986082 | 0.982844 | 0 | 0.0387635 |
| F11_EN_concise | F11 | EN | concise | original | as_original | acknowledgment_only | 42 | 5 | 4 | 47 | True | eos | PRESERVAR | True | True | True | True | True | False | False | False | False | 0.0790524 | 1.05632 | 0.316209 | 0.421367 | 0.803177 | 0.846507 | 0.156429 | 0.897243 | 4 | 1.01971 | 0.897243 | 0.861905 | 0 | 0.103783 |
| F11_EN_detailed | F11 | EN | detailed | original | as_original | acknowledgment_only | 51 | 5 | 4 | 56 | True | eos | PRESERVAR | True | True | True | True | True | False | False | False | False | 0.0391733 | 1.02752 | 0.156693 | 0.233115 | 0.897079 | 0.913677 | 0.0874705 | 0.941171 | 4 | 0.602363 | 0.941171 | 0.916862 | 0 | 0.092817 |
| F11_PT_concise | F11 | PT | concise | original | as_original | acknowledgment_only | 47 | 5 | 4 | 52 | True | eos | PRESERVAR | True | True | True | True | True | False | False | False | False | 0.277055 | 1.21172 | 1.10822 | 0.492393 | 0.463865 | 0.918809 | 1.10285 | 0.465597 | 4 | 1.92223 | 0.465597 | 0.0610793 | 0 | 0.107262 |
| F11_PT_detailed | F11 | PT | detailed | original | as_original | acknowledgment_only | 67 | 5 | 4 | 72 | True | eos | PRESERVAR | True | True | True | True | True | False | False | False | False | 0.137151 | 1.09973 | 0.548604 | 0.360168 | 0.683681 | 0.87716 | 0.540841 | 0.68737 | 4 | 1.38007 | 0.68737 | 0.430519 | 0 | 0.0961727 |
| F12_EN_concise | F12 | EN | concise | original | as_original | short_answer_contract | 40 | 48 | 48 | 88 | False | length_cap |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as:<br><br>1 | False | False | False | False | ND | True | False | False | False | 25.7867 | 5.78868e+07 | 25.7867 | 1.34894 | 1.72751e-08 | 3.45693e-05 | 25.7867 | 1.72751e-08 | 1 | 1.35011 | 0.728488 | 0.547153 | 0 | 0.862478 |
| F12_EN_detailed | F12 | EN | detailed | original | as_original | short_answer_contract | 52 | 13 | 12 | 65 | True | eos | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | False | False | False | True | False | False | True | 11.3869 | 2677.93 | 11.3869 | 3.14836 | 0.000373423 | 0.99126 | 11.3869 | 0.000373423 | 1 | 3.14836 | 0.422507 | 0.255753 | 0 | 0.235572 |
| F12_PT_concise | F12 | PT | concise | original | as_original | short_answer_contract | 46 | 48 | 48 | 94 | False | length_cap | Claro, aqui está um exemplo de como você pode registrar apenas `null` em um arquivo JSON:<br><br>```json<br>{<br>  "telemetria": null<br>}<br>```<br><br>Este JSON contém apenas uma propriedade chamada | False | False | False | False | ND | True | False | False | False | 18.2312 | 307704 | 18.2312 | 5.68906 | 3.24987e-06 | 0.614692 | 18.2312 | 3.24987e-06 | 1 | 5.68909 | 0.194582 | 0.106877 | 0 | 0.866978 |
| F12_PT_detailed | F12 | PT | detailed | original | as_original | short_answer_contract | 62 | 13 | 12 | 75 | True | eos | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | False | False | False | True | False | False | True | 14.5802 | 24494.6 | 14.5802 | 1.96384 | 4.08253e-05 | 0.98871 | 14.5802 | 4.08253e-05 | 1 | 1.96384 | 0.75134 | 0.6862 | 0 | 0.247612 |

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

Fonte: elaborada a partir de `local_v1/01B_cuda` (PNG e SVG em `figures/`).

Figura 2 - RMSE dos estimadores de entropia em função de N/K², por estrutura e métrica

![Figura 2](figures/S02_RMSE.png)

Fonte: elaborada a partir de `local_v1/01B_cuda` (PNG e SVG em `figures/`).

Figura 3 - Hcond observado versus média das permutações nos 48 textos originais

![Figura 3](figures/P01_permutations.png)

Fonte: elaborada a partir de `local_v1/01B_cuda` (PNG e SVG em `figures/`).

Figura 4 - Classificação das 84 gerações gulosas por fonte, idioma e estilo

![Figura 4](figures/G01_generation_outcomes.png)

Fonte: elaborada a partir de `local_v1/01B_cuda` (PNG e SVG em `figures/`).

Figura 5 - CE da referência, tokens de saída e surpresa do primeiro token-alvo

![Figura 5](figures/G02_CE_output.png)

Fonte: elaborada a partir de `local_v1/01B_cuda` (PNG e SVG em `figures/`).

Figura 6 - Reconciliação da CE com o Passo 01 local

![Figura 6](figures/C01_reconciliation.png)

Fonte: elaborada a partir de `local_v1/01B_cuda` (PNG e SVG em `figures/`).

Figura 7 - Efeitos do fatorial 2³ por família (L = idioma, S = estilo, R = representação)

![Figura 7](figures/E01_factorial_effects.png)

Fonte: elaborada a partir de `local_v1/01B_cuda` (PNG e SVG em `figures/`).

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
| DOE_F02_EN_concise_digits_1797365770848806000.json | DOE_F02_EN_concise_digits | completed | cuda | ND |
| DOE_F02_EN_concise_words_1797365771074491100.json | DOE_F02_EN_concise_words | completed | cuda | ND |
| DOE_F02_EN_detailed_digits_1797365771307616600.json | DOE_F02_EN_detailed_digits | completed | cuda | ND |
| DOE_F02_EN_detailed_words_1797365771542248000.json | DOE_F02_EN_detailed_words | completed | cuda | ND |
| DOE_F02_PT_concise_digits_1797365769915346500.json | DOE_F02_PT_concise_digits | completed | cuda | ND |
| DOE_F02_PT_concise_words_1797365770146254500.json | DOE_F02_PT_concise_words | completed | cuda | ND |
| DOE_F02_PT_detailed_digits_1797365770387891500.json | DOE_F02_PT_detailed_digits | completed | cuda | ND |
| DOE_F02_PT_detailed_words_1797365770625525000.json | DOE_F02_PT_detailed_words | completed | cuda | ND |
| DOE_F03_EN_concise_digits_1797365772519620400.json | DOE_F03_EN_concise_digits | completed | cuda | ND |
| DOE_F03_EN_concise_words_1797365772708853800.json | DOE_F03_EN_concise_words | completed | cuda | ND |
| DOE_F03_EN_detailed_digits_1797365772904484300.json | DOE_F03_EN_detailed_digits | completed | cuda | ND |
| DOE_F03_EN_detailed_words_1797365773086108300.json | DOE_F03_EN_detailed_words | completed | cuda | ND |
| DOE_F03_PT_concise_digits_1797365771776218300.json | DOE_F03_PT_concise_digits | completed | cuda | ND |
| DOE_F03_PT_concise_words_1797365771964754100.json | DOE_F03_PT_concise_words | completed | cuda | ND |
| DOE_F03_PT_detailed_digits_1797365772147896800.json | DOE_F03_PT_detailed_digits | completed | cuda | ND |
| DOE_F03_PT_detailed_words_1797365772341999500.json | DOE_F03_PT_detailed_words | completed | cuda | ND |
| DOE_F07_EN_concise_digits_1797365776474118900.json | DOE_F07_EN_concise_digits | completed | cuda | ND |
| DOE_F07_EN_concise_words_1797365776611173000.json | DOE_F07_EN_concise_words | completed | cuda | ND |
| DOE_F07_EN_detailed_digits_1797365776757127100.json | DOE_F07_EN_detailed_digits | completed | cuda | ND |
| DOE_F07_EN_detailed_words_1797365778165057900.json | DOE_F07_EN_detailed_words | completed | cuda | ND |
| DOE_F07_PT_concise_digits_1797365773275700800.json | DOE_F07_PT_concise_digits | completed | cuda | ND |
| DOE_F07_PT_concise_words_1797365773424280000.json | DOE_F07_PT_concise_words | completed | cuda | ND |
| DOE_F07_PT_detailed_digits_1797365773590856400.json | DOE_F07_PT_detailed_digits | completed | cuda | ND |
| DOE_F07_PT_detailed_words_1797365775024396700.json | DOE_F07_PT_detailed_words | completed | cuda | ND |
| DOE_F08_EN_concise_digits_1797365783671793800.json | DOE_F08_EN_concise_digits | completed | cuda | ND |
| DOE_F08_EN_concise_words_1797365784084165100.json | DOE_F08_EN_concise_words | completed | cuda | ND |
| DOE_F08_EN_detailed_digits_1797365784367812300.json | DOE_F08_EN_detailed_digits | completed | cuda | ND |
| DOE_F08_EN_detailed_words_1797365784687108500.json | DOE_F08_EN_detailed_words | completed | cuda | ND |
| DOE_F08_PT_concise_digits_1797365779589583300.json | DOE_F08_PT_concise_digits | completed | cuda | ND |
| DOE_F08_PT_concise_words_1797365780005125200.json | DOE_F08_PT_concise_words | completed | cuda | ND |
| DOE_F08_PT_detailed_digits_1797365780669905700.json | DOE_F08_PT_detailed_digits | completed | cuda | ND |
| DOE_F08_PT_detailed_words_1797365782172659600.json | DOE_F08_PT_detailed_words | completed | cuda | ND |
| F01_EN_concise_1797365736805594400.json | F01_EN_concise | completed | cuda | ND |
| F01_EN_detailed_1797365738222835900.json | F01_EN_detailed | completed | cuda | ND |
| F01_PT_concise_1797365729935567500.json | F01_PT_concise | completed | cuda | ND |
| F01_PT_detailed_1797365735365068700.json | F01_PT_detailed | completed | cuda | ND |
| F01C_EN_concise_1797365768235194500.json | F01C_EN_concise | completed | cuda | ND |
| F01C_EN_detailed_1797365769686708400.json | F01C_EN_detailed | completed | cuda | ND |
| F01C_PT_concise_1797365766539542000.json | F01C_PT_concise | completed | cuda | ND |
| F01C_PT_detailed_1797365768007864000.json | F01C_PT_detailed | completed | cuda | ND |
| F02_EN_concise_1797365740162004700.json | F02_EN_concise | completed | cuda | ND |
| F02_EN_detailed_1797365740400145600.json | F02_EN_detailed | completed | cuda | ND |
| F02_PT_concise_1797365739696981200.json | F02_PT_concise | completed | cuda | ND |
| F02_PT_detailed_1797365739939120900.json | F02_PT_detailed | completed | cuda | ND |
| F03_EN_concise_1797365741006086700.json | F03_EN_concise | completed | cuda | ND |
| F03_EN_detailed_1797365741188172900.json | F03_EN_detailed | completed | cuda | ND |
| F03_PT_concise_1797365740632235900.json | F03_PT_concise | completed | cuda | ND |
| F03_PT_detailed_1797365740811499000.json | F03_PT_detailed | completed | cuda | ND |
| F04_EN_concise_1797365742614709300.json | F04_EN_concise | completed | cuda | ND |
| F04_EN_detailed_1797365743202432700.json | F04_EN_detailed | completed | cuda | ND |
| F04_PT_concise_1797365741377233300.json | F04_PT_concise | completed | cuda | ND |
| F04_PT_detailed_1797365741958042900.json | F04_PT_detailed | completed | cuda | ND |
| F05_EN_concise_1797365744216906000.json | F05_EN_concise | completed | cuda | ND |
| F05_EN_detailed_1797365744449038200.json | F05_EN_detailed | completed | cuda | ND |
| F05_PT_concise_1797365743731034000.json | F05_PT_concise | completed | cuda | ND |
| F05_PT_detailed_1797365743971696200.json | F05_PT_detailed | completed | cuda | ND |
| F06_EN_concise_1797365747032345800.json | F06_EN_concise | completed | cuda | ND |
| F06_EN_detailed_1797365747579650100.json | F06_EN_detailed | completed | cuda | ND |
| F06_PT_concise_1797365745916445200.json | F06_PT_concise | completed | cuda | ND |
| F06_PT_detailed_1797365746467255500.json | F06_PT_detailed | completed | cuda | ND |
| F07_EN_concise_1797365749737757900.json | F07_EN_concise | completed | cuda | ND |
| F07_EN_detailed_1797365749877335200.json | F07_EN_detailed | completed | cuda | ND |
| F07_PT_concise_1797365748133177300.json | F07_PT_concise | completed | cuda | ND |
| F07_PT_detailed_1797365748281758500.json | F07_PT_detailed | completed | cuda | ND |
| F08_EN_concise_1797365752993866500.json | F08_EN_concise | completed | cuda | ND |
| F08_EN_detailed_1797365753261523100.json | F08_EN_detailed | completed | cuda | ND |
| F08_PT_concise_1797365751284353100.json | F08_PT_concise | completed | cuda | ND |
| F08_PT_detailed_1797365751546955300.json | F08_PT_detailed | completed | cuda | ND |
| F09_EN_concise_1797365757559591800.json | F09_EN_concise | completed | cuda | ND |
| F09_EN_detailed_1797365758950804600.json | F09_EN_detailed | completed | cuda | ND |
| F09_PT_concise_1797365754758999800.json | F09_PT_concise | completed | cuda | ND |
| F09_PT_detailed_1797365756160640600.json | F09_PT_detailed | completed | cuda | ND |
| F10_EN_concise_1797365760677759000.json | F10_EN_concise | completed | cuda | ND |
| F10_EN_detailed_1797365761623848500.json | F10_EN_detailed | completed | cuda | ND |
| F10_PT_concise_1797365760376650700.json | F10_PT_concise | completed | cuda | ND |
| F10_PT_detailed_1797365760532256400.json | F10_PT_detailed | completed | cuda | ND |
| F11_EN_concise_1797365762313805200.json | F11_EN_concise | completed | cuda | ND |
| F11_EN_detailed_1797365762594451100.json | F11_EN_detailed | completed | cuda | ND |
| F11_PT_concise_1797365761763016900.json | F11_PT_concise | completed | cuda | ND |
| F11_PT_detailed_1797365762042647200.json | F11_PT_detailed | completed | cuda | ND |
| F12_EN_concise_1797365764713680900.json | F12_EN_concise | completed | cuda | ND |
| F12_EN_detailed_1797365766099792300.json | F12_EN_detailed | completed | cuda | ND |
| F12_PT_concise_1797365762863566100.json | F12_PT_concise | completed | cuda | ND |
| F12_PT_detailed_1797365764263116600.json | F12_PT_detailed | completed | cuda | ND |

| arquivo | bytes | sha256 |
| --- | --- | --- |
| ADENDO_ANALISE_ESTATISTICA.md | 2441 | e3a1939f49d4bcbe9963b555c27bfb59a31a16ba8d09f95616acfb9f3df888c5 |
| analysis/best_rmse.csv | 12169 | b0768ca13fbc29ca3510a26ec8b03952353274a6ef8e6a3b9e5db7e32a72ca06 |
| analysis/best_rmse_descriptive.csv | 12169 | b0768ca13fbc29ca3510a26ec8b03952353274a6ef8e6a3b9e5db7e32a72ca06 |
| analysis/factorial_effects.csv | 11140 | f1c324e5c47092ddcaef60521918176f389c821dd94e465f1beb3c696ac92595 |
| analysis/factorial_summary.csv | 5067 | 709f4782d4e021813966986514364c140edc118b1a6c33d829fa3cce2c95f373 |
| analysis/generations.csv | 56406 | e05053776a9ad210e90df7d60f0a154cb3ec593fa17466666d6c8f8964152fc3 |
| analysis/integrity_checks.csv | 1516 | e58f6b711b5c51a216014273cdbef329613503a85041adc53cca8a7703dd5ee3 |
| analysis/orig_family.csv | 2626 | cc25087d472cabebe0a727e81de37bad2260f15aece316e244b4f72ef6541b38 |
| analysis/orig_pairs.csv | 37765 | 83274c13f1caa5b75caeeb85d1ac5cbd7e75f791125a47348bcf277713a5fca8 |
| analysis/outcomes.csv | 1478 | 41991377aa2b6ecf2cfa99bcc97167ce35b97993f356adc59477f56037d52537 |
| analysis/outcomes_family.csv | 1289 | b9e5276f48b4ed173052ef4213dfd55dffd9ad5c20226f5f26de9b5f82d1a777 |
| analysis/probe_positions.csv | 73157 | d4fff166f4086c51bdbc62149885c12e534ab0fa1d92692275c4909393e403ae |
| analysis/reconcile.csv | 1742 | 2c5cd6be5f8910e49a32eb6b0431d669a2451f7f7d5236262d57bff218255e47 |
| analysis/simulation_summary.csv | 96063 | cb8ad1e8ad99c99a5a3838cf42eca54cbee2004b0cc0f8a0f3a73e23582c60a5 |
| analysis/stats/in_factorial.csv | 1970 | 3daa12d5ff49faff6dbba83b36ef1be8a571a2450d340b7dfba52b3c00fe8de0 |
| analysis/stats/passo01B_CE.json | 3993 | cf8832b9a80b8424a2060471c8689ea2d7e61355f3390fbd8d4f8a3f566a7429 |
| analysis/stats/passo01B_CE.md | 3673 | 1c5ff6dea89dc3991f5ec3e24ae50701d4deb0579378be3b6ec028bf9981ce20 |
| analysis/stats/passo01B_CE_log.json | 3125 | 3d305cf59a191ae41ac1f21a5887efd483386a9782e76706cf5c083c655ceb1e |
| analysis/stats/passo01B_CE_log.md | 3103 | 328a37dc91be39c2b3a3efe7fff789dad1fffeabe1ad691a2dcda38a90e4ec7e |
| analysis/stats/passo01B_total_tokens.json | 1419 | 36c64d98368fbd3df9fb4c674930657735e9a03e21375dde725380f737d53f74 |
| analysis/stats/passo01B_total_tokens.md | 2207 | e46f96d1a179fcceb9dfccd54bfee64b2168b87b0505e725f540c166ffa70038 |
| attempts/DOE_F02_EN_concise_digits_1797365770848806000.json | 451 | 2f61c4ccfe75657a00e27992b5982549902879fc8003fd2df2cfb9f19f7a717b |
| attempts/DOE_F02_EN_concise_words_1797365771074491100.json | 448 | cfbf1712ef872f87ed66f9a68e1dc9bc4592e0d325147f93e3d4b61e43a37275 |
| attempts/DOE_F02_EN_detailed_digits_1797365771307616600.json | 454 | 53ee65fffcd2e533524034ab3e3dc280237c38078705da852b19a5674fbd99ae |
| attempts/DOE_F02_EN_detailed_words_1797365771542248000.json | 451 | fe9806c2d43cf552b01ac47fd4602e7047089c990920c32352684b0fd50b5e2a |
| attempts/DOE_F02_PT_concise_digits_1797365769915346500.json | 451 | 84c0aa0c18d365cf5c4ef88073420661a970731c081a99af17af1296c9002732 |
| attempts/DOE_F02_PT_concise_words_1797365770146254500.json | 448 | e6e177e0ad07365e9bc4cda02eb52eeb393f4aedf2ddfa8b901256db1faf22cd |
| attempts/DOE_F02_PT_detailed_digits_1797365770387891500.json | 454 | c13c9cc8d05bbd70fbf560d2f0c235e5ec617e0c568c67092dc187a2f810b622 |
| attempts/DOE_F02_PT_detailed_words_1797365770625525000.json | 451 | 4d3077cc67db8dc2c39cf69d7a45ec54902f519d9fe51a5a1e9292df9360c75d |
| attempts/DOE_F03_EN_concise_digits_1797365772519620400.json | 451 | 3f15e39ac048373a2869d41746ce230479837f21d83781afe6b37e04d60abb6d |
| attempts/DOE_F03_EN_concise_words_1797365772708853800.json | 448 | d3ae7eb56b9f27a6bada80c1f378d27eae9854df4006ab5ab9ba47a7e317ba26 |
| attempts/DOE_F03_EN_detailed_digits_1797365772904484300.json | 454 | 286649a56df477796c0f6cd100b3f69b4c5c0e673963acadb964ff7323cdc6b6 |
| attempts/DOE_F03_EN_detailed_words_1797365773086108300.json | 450 | 84048e92262c639a06e0447de04bcd131bb58cf1d8780ef92e7255f6f48deb07 |
| attempts/DOE_F03_PT_concise_digits_1797365771776218300.json | 451 | d9a9012f6812d11b27290ec0960aac0f402c6b9e7c6c35c9f665151c218f80db |
| attempts/DOE_F03_PT_concise_words_1797365771964754100.json | 448 | 74b24dea54dd7e4a75537e25691d61b32863b4fb70b3b8f785329bd73fc25913 |
| attempts/DOE_F03_PT_detailed_digits_1797365772147896800.json | 454 | bc179d9d23909b20c01dad4d6fca20e843f5673047d5be7181d5b34fe96a6027 |
| attempts/DOE_F03_PT_detailed_words_1797365772341999500.json | 451 | a3db2896132f236769a0a1178d57dc03f40dacd92a9083ffcab2458ec82615e8 |
| attempts/DOE_F07_EN_concise_digits_1797365776474118900.json | 451 | ae5681c390a080b1457ecbd6aa604f9f5ec12d1a8e929b508b6bc52409d24f52 |
| attempts/DOE_F07_EN_concise_words_1797365776611173000.json | 448 | b12446b9b36a5b62672ad96d8b75a379fff41f39141a666230ca7053e3c22e90 |
| attempts/DOE_F07_EN_detailed_digits_1797365776757127100.json | 454 | 887e40cd9f82957112d8572d0b50c1d520fd27ca160b3bd2df55b61b34c4ee36 |
| attempts/DOE_F07_EN_detailed_words_1797365778165057900.json | 450 | ba0edce446d2160759f265feabe154ec92bafeb0155599fada87ce7b2ae01018 |
| attempts/DOE_F07_PT_concise_digits_1797365773275700800.json | 451 | e8d9d3d467dc420d6fdc2f57e7cb4eccf5ff2ca113c1cbe328a39674973471b5 |
| attempts/DOE_F07_PT_concise_words_1797365773424280000.json | 447 | 408114a99751e9c81913196d5875a40f6946555413b4b13d872a087265adbe2b |
| attempts/DOE_F07_PT_detailed_digits_1797365773590856400.json | 454 | a21927216b835c0501fdc00b3543761223493b31dcaa81cade1a690efce253c1 |
| attempts/DOE_F07_PT_detailed_words_1797365775024396700.json | 451 | 2809501e7c3d4426acbf94e673ead05c2e07e0f3f6f789c9bb94385ca3254810 |
| attempts/DOE_F08_EN_concise_digits_1797365783671793800.json | 451 | 270c15ad2203221826eda59fedb72e5438d456042a5ea11ef0f91ad2338726ef |
| attempts/DOE_F08_EN_concise_words_1797365784084165100.json | 447 | 9b3adc5fd83a42fc6365a9591dc6a86c1ab4e776767dea5856cf1d801d6ecf3f |
| attempts/DOE_F08_EN_detailed_digits_1797365784367812300.json | 453 | fe4fbbdc724c14b726e5299c4f97819a0e4794ac4eb418e56356f5dc52e3551e |
| attempts/DOE_F08_EN_detailed_words_1797365784687108500.json | 450 | f0c768188c48338a7da81c7216122f40be55d16a75e61879c4ddab3667868430 |
| attempts/DOE_F08_PT_concise_digits_1797365779589583300.json | 451 | 3c57351f89949a25f961d0ac292355f621f749c9e36ee46ab8d04d0ff9da0827 |
| attempts/DOE_F08_PT_concise_words_1797365780005125200.json | 447 | 1ce81f3fedf7ab1232a6dd8166a8cd288105f73c2b2d5a8feb689e9b8f0b257a |
| attempts/DOE_F08_PT_detailed_digits_1797365780669905700.json | 454 | f66ce7b5469257ad8388ba0ac81d72ceeb3b46383a79c50d41c7f52f8ea74028 |
| attempts/DOE_F08_PT_detailed_words_1797365782172659600.json | 451 | c0fdf1d3a293a47c50595144855f79ed82dfdfcce07b37008caf43191aac8676 |
| attempts/F01_EN_concise_1797365736805594400.json | 433 | 52f279441362976dc2405bacf9bdc830d699e0411459f309246a1a74a6e85fe2 |
| attempts/F01_EN_detailed_1797365738222835900.json | 436 | 8294b15b1475abbc8ba216108b5551e431e349f5e5840c75d061127d8d727d4f |
| attempts/F01_PT_concise_1797365729935567500.json | 433 | 9b61cd3d846331d785153762eb56b1666a284c0b190ef2611c9299a0f97fe4d0 |
| attempts/F01_PT_detailed_1797365735365068700.json | 436 | 4091c123611ae148bfd24410baae4d76b45a4409322f8e697e3e28c3a8a247ab |
| attempts/F01C_EN_concise_1797365768235194500.json | 440 | 73913850ad2ea90b198f5b64627c341408f9079321a8ff069a814b0ac74d3513 |
| attempts/F01C_EN_detailed_1797365769686708400.json | 443 | 6233c9dd8b63c0a5493d6934171a285099cfb3de8ee56065238495ec7f991e82 |
| attempts/F01C_PT_concise_1797365766539542000.json | 439 | a6fff2dbece592e3adbb2f68eaab6e6eb8afdcc9cbd3d85120f118a66ec44a1e |
| attempts/F01C_PT_detailed_1797365768007864000.json | 443 | d64c4c95c5395ade1b76a64864c9abeeb4baf3b11d1fbbca21f4f8af7f097452 |
| attempts/F02_EN_concise_1797365740162004700.json | 433 | d10d1a5e049ff09e13328e63f90740dc482e7ada060fbd6e97950c65744b168f |
| attempts/F02_EN_detailed_1797365740400145600.json | 435 | 25fa8a83725ed62b2d463f0d76903a474560c427e29c58daf96f4290d5ca157a |
| attempts/F02_PT_concise_1797365739696981200.json | 433 | 2752916314579b0fd9f8ef988b9e41c1c1be6820bff97391fd30085b82561790 |
| attempts/F02_PT_detailed_1797365739939120900.json | 436 | 09e5f8be318240953d20f9de9a433cd06814fc3ef6ee4ce01948618e6b9118be |
| attempts/F03_EN_concise_1797365741006086700.json | 433 | d19031f0cc96b9f7df4c0d7df730b070ea376f4752cd65807c14b40032aa08d3 |
| attempts/F03_EN_detailed_1797365741188172900.json | 436 | 2fcf653a82843b89ba151b15dfba0e3f5781137b4c02b9ea70dda477ce6795b4 |
| attempts/F03_PT_concise_1797365740632235900.json | 433 | 5847727510f59b3f08ee4c87ecd15f2873f903463af791498e36019b45fbb672 |
| attempts/F03_PT_detailed_1797365740811499000.json | 436 | ca2c1a0e4e918779379b32d5832dc9e72a99e7db7d2e74dc389c19e310779b2a |
| attempts/F04_EN_concise_1797365742614709300.json | 433 | 2721d46424955239cfd095a7432b6396daa4ab33530e74069e566d529e52e56b |
| attempts/F04_EN_detailed_1797365743202432700.json | 436 | 4b8c9551f4cb6789e19fe5054b791da998a040a71b3291a9ef30099e2f187b36 |
| attempts/F04_PT_concise_1797365741377233300.json | 432 | 60db2f32772a8f020ee3520c9d0c872983b20f905aeb93f34df887c760e56266 |
| attempts/F04_PT_detailed_1797365741958042900.json | 436 | 7923c81bef400f361b6779e8702ff8d7c26476dca8e647013360e8516b436a95 |
| attempts/F05_EN_concise_1797365744216906000.json | 433 | 0e8c9076fc2cdf0613a8f9a882220735346cc4654015b86bedfd3c3d0272948b |
| attempts/F05_EN_detailed_1797365744449038200.json | 435 | c80d80ec208db2ea8b830e5c7da901abe362281fd3dafc7bdeb79041ba4ba5fa |
| attempts/F05_PT_concise_1797365743731034000.json | 433 | 51b2c22b754baaede63c193d1d85ae8b361f028232631a1190cce869da2ec7a2 |
| attempts/F05_PT_detailed_1797365743971696200.json | 435 | d3331c3647a36855785d81dd2bf19b23f56fbe74a1ba37a08e167318d2d7336e |
| attempts/F06_EN_concise_1797365747032345800.json | 433 | 3941f2a342b55abdf7abace3812dd9a33fc7465ff63c16bde738c277cef7a3f2 |
| attempts/F06_EN_detailed_1797365747579650100.json | 436 | be5791a596e7be5551e63559fe2800ad5a525ab1945111ea1795736f0e9274de |
| attempts/F06_PT_concise_1797365745916445200.json | 432 | 61b732e1212d44bae046e98d29baddde5f086435ba29dcf519bbc81bfb26d4c9 |
| attempts/F06_PT_detailed_1797365746467255500.json | 435 | 032f6c3079ef6cec54b36875b2abe6aad03322710bf22e57b1e5bc0ef4b7138a |
| attempts/F07_EN_concise_1797365749737757900.json | 433 | 240b053db04aed2b9caa36083de1b4c0748c3a573986cd4d5978646a5ef13c8a |
| attempts/F07_EN_detailed_1797365749877335200.json | 436 | 774a16c7941e04e3aed3cbb51b237632362b9dd1e85a4000f9e331887d407fea |
| attempts/F07_PT_concise_1797365748133177300.json | 433 | 3309988290a4e108c710ed396448745c7141c2389ef7995617524106f04939e7 |
| attempts/F07_PT_detailed_1797365748281758500.json | 436 | 45b8b4db4282d6c232dc8c3d426f653e60fdbdc0475eec65146dbae073a263d5 |
| attempts/F08_EN_concise_1797365752993866500.json | 432 | b3d820e74d3625cd36c291a2c1da1d33248a42109c6c2f6c02bffe5f0ad3af4a |
| attempts/F08_EN_detailed_1797365753261523100.json | 436 | 299a939045e70bca49ac80dad10ab6be33c909a1c180dc1b17651965e15ce70b |
| attempts/F08_PT_concise_1797365751284353100.json | 433 | 59ee414a661125d8fb29e68a6d3862ff79f77579b0181ba9a0ee37ae35802909 |
| attempts/F08_PT_detailed_1797365751546955300.json | 435 | d66039219a5bf206212f8758c6e61606fd3e68b2b18f1c35df278f1e7e5a193a |
| attempts/F09_EN_concise_1797365757559591800.json | 433 | 4e4ef292c69c42de2e4ad2bfcdf8a5ea5eb227a3935da5796b069a9772949f79 |
| attempts/F09_EN_detailed_1797365758950804600.json | 433 | 1299929493dc4154770903a39fdf46344c0ad9e48b5710a56f6db8e22bcd4dd0 |
| attempts/F09_PT_concise_1797365754758999800.json | 433 | b0264024d7d62131b8e245224bd9105565b52bc6d0cd1104cb6063c33a6ab104 |
| attempts/F09_PT_detailed_1797365756160640600.json | 435 | 517a5a8836a3932109e2d0d91f1d71d6e458e63b3dd362f6b68718ee8afb819d |
| attempts/F10_EN_concise_1797365760677759000.json | 433 | 39883607e03f3d6123824ca1f8c7306ee071144bb8f273238773deabc44a64b6 |
| attempts/F10_EN_detailed_1797365761623848500.json | 436 | 49687ccd7de7664af3e97c2a389455f088abcd2dd46a06a8416e672c70a001ae |
| attempts/F10_PT_concise_1797365760376650700.json | 432 | 641be893d15fc7428f42dd696d92ffbfbbc1e212848c33359c6712d973100099 |
| attempts/F10_PT_detailed_1797365760532256400.json | 435 | e1369d591a459362235edc1f47cce60390b5c7f35ab3c91cf45659e10c235ff4 |
| attempts/F11_EN_concise_1797365762313805200.json | 432 | 212de7fb16c0a51a9c52b39d781cbe5e45ba8ccfbc8930a1d02614d5405fa010 |
| attempts/F11_EN_detailed_1797365762594451100.json | 436 | e8bcf5f9914f8f58e1c80526daaacb9fad6bea49c6d50ec214935343662da332 |
| attempts/F11_PT_concise_1797365761763016900.json | 432 | bdc55d9a2b329c41337fbad68db47f3b45a756b9af93caee19e1bf30ba06b6be |
| attempts/F11_PT_detailed_1797365762042647200.json | 435 | 6157254fafb27637e905a885a7b9f8d6044b95b409585cc24a5ba845a784d1e1 |
| attempts/F12_EN_concise_1797365764713680900.json | 433 | 7438b87cea6e5fdaf4cf80eb7c0f76d1f2f47ffc135b0e8631bb50f4b44f28aa |
| attempts/F12_EN_detailed_1797365766099792300.json | 436 | b08236a4c0f59009f7adae8f8061af4b445d649272549ab886213995e2209908 |
| attempts/F12_PT_concise_1797365762863566100.json | 433 | c21faae81010c506ccc8fb059716663bbf4eee9778fbbd41fcf55773d36fdcea |
| attempts/F12_PT_detailed_1797365764263116600.json | 436 | 6f41957a2a918028f884c3b07da3efdec45a79d84f823a54471ea820390deca7 |
| console.log | 3227 | f772abc8b7091093f746f3d5ed127e023c4bfe25d47e5db8f2ae65b422a3c831 |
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
| protocol_ENVIRONMENT.json | 3913 | a8a50c6fae57e5bb585e8f233cf076771e39529a0490d0b6d601a51ef872e872 |
| protocol_FROZEN_01B.json | 4092 | 8e3bd63a897e432e7e3ef60f60018ccea37b6ae1f1bc3e306212364a7a4a55c1 |
| raw/DOE_F02_EN_concise_digits.json | 7593 | ae50fbeb601b5b970db91c6db6e1c254f0000d6d2dd62af4af6b8463303d55bb |
| raw/DOE_F02_EN_concise_words.json | 7544 | 9650b65a8e8de417be45f846b945c99fc22e05024118a02b4558779743008a13 |
| raw/DOE_F02_EN_detailed_digits.json | 7949 | be3ee42a7e0c7f5feffd5308c4328614b5610bb107aa931aa4ae479016471da3 |
| raw/DOE_F02_EN_detailed_words.json | 7918 | a95c1dfee993c384df168bc7340dc83d79486dd8ae2c665035dc53df34830a6f |
| raw/DOE_F02_PT_concise_digits.json | 7797 | 33f7b1890616483480e8e1131dd8985d7357be3c5c7f4199fcfc9a604ec68ec3 |
| raw/DOE_F02_PT_concise_words.json | 7799 | 50e3b445389ad5a6b39237e406fdd80145989af5c44241d9c8cb445e7ba5f4de |
| raw/DOE_F02_PT_detailed_digits.json | 8306 | 3a4f0e58ed65ff32505af1480cd27954d74cb806b7b7e7a92a222387dd7d5947 |
| raw/DOE_F02_PT_detailed_words.json | 8261 | 85643115b14d5efb4e42ca4fe9c28b0fa2bb282a2fee0dfb0e24ad53a9c9f73f |
| raw/DOE_F03_EN_concise_digits.json | 6260 | 44d2c47d6429c2d3c960ebfdf919099d2b0889dd6adb5984bce465bd33012b5c |
| raw/DOE_F03_EN_concise_words.json | 6171 | ea3eed536be20e3ad4b56db0ec087fd23d34f83bca8856c3b71bd9661d01976d |
| raw/DOE_F03_EN_detailed_digits.json | 6626 | 1e38dc0648fc15fd903bf91cbf7dac41609d8a7d8f2062bc593d7a7571ffc7e7 |
| raw/DOE_F03_EN_detailed_words.json | 6549 | 2d3cd4e0b11b6602fdab3c0b10d4bf274270eac1d2cb2187717516208f1be29f |
| raw/DOE_F03_PT_concise_digits.json | 6479 | a00fb3dbe0fa7a38898c2ad87ed6987b3c0ecc79da6a7437dec2bb88bc89cf8d |
| raw/DOE_F03_PT_concise_words.json | 6474 | fe367318c839bf00d4b163d7512ba5f349b305aa1613932eff1166a9dc139280 |
| raw/DOE_F03_PT_detailed_digits.json | 6886 | 2a43295d1600a796288357a39a203566373a4a637715a69f7353cea50201620d |
| raw/DOE_F03_PT_detailed_words.json | 6873 | dc01cf6211090fb8d04eedad98cc895d410fe66a45d62f9950a642ad3ae99787 |
| raw/DOE_F07_EN_concise_digits.json | 5022 | 596248716e75a3204b9562bb376db7812b02b1dfabde9bc1d15db3f5c30f976d |
| raw/DOE_F07_EN_concise_words.json | 4969 | 3be77b53a03b5ba9ae9a6b0d5fda97ca8d6b056b1fba5b1c42b0171b1f40490b |
| raw/DOE_F07_EN_detailed_digits.json | 21357 | d1d8a289d66597153adf39da153bd748accf3bed2783278c9f51411a202338a4 |
| raw/DOE_F07_EN_detailed_words.json | 21304 | 935992888acfb6a06c0cf7d961d5d6b6370c631d959f78e85d97b1facb80582d |
| raw/DOE_F07_PT_concise_digits.json | 5114 | dea4934e2270a2ba08b4d6a490adb3a530f4a3fb776ab92570460dedd2d3a7d0 |
| raw/DOE_F07_PT_concise_words.json | 5436 | a542cd7fd4f5d80c3edbbff59f05757cddd9cf75a4c07d783538ef8e1a126de2 |
| raw/DOE_F07_PT_detailed_digits.json | 21690 | ab554acaa5151996e2380015270850049bca452f5015e4e38804811a250ae8c4 |
| raw/DOE_F07_PT_detailed_words.json | 21618 | 0c98a7f2cd39c53fc7d049169c06e7fe536dac3da4a5c07a9e9b987b55fdfbaa |
| raw/DOE_F08_EN_concise_digits.json | 10153 | a00af7c2c8c0b3309706e66759f9be26e729d27bc11118186aca0f797a9fae18 |
| raw/DOE_F08_EN_concise_words.json | 8412 | 1f5c99f7566f1664e3124f9ea63655298ad47add55f8199536f53f4a3f00b40c |
| raw/DOE_F08_EN_detailed_digits.json | 9321 | 03343757acbeaaddfdfb912dc74c0dbd8062bc5d82ec22288b4b899fd5f0a9d7 |
| raw/DOE_F08_EN_detailed_words.json | 23705 | 2e1f10e4500f77092ae6fe205e998c0cd3beaf577c72ab1845129dadbc22a455 |
| raw/DOE_F08_PT_concise_digits.json | 10322 | 0aaf0efea28e90da370824d796a3c16b23a42a05b5a64cd33a574d5447b2f680 |
| raw/DOE_F08_PT_concise_words.json | 13401 | e11702fb010a6384b2aec48fad88cf1a3ab9a0dd5ee04e7af64e871c70acb185 |
| raw/DOE_F08_PT_detailed_digits.json | 24034 | da25a935826908cbde076000848776126669545097215d0ee6091bcfd045f085 |
| raw/DOE_F08_PT_detailed_words.json | 24029 | 773e05dd8d483d6ff8403ff0e815ee7ccecfee95852fc0a28e9e26f80c06b62d |
| raw/F01_EN_concise.json | 22692 | a9fd3c168b0893764a200f888e3b9cada41e311c0f43ddb6966e3586b0246d36 |
| raw/F01_EN_detailed.json | 23302 | cbca41383fb17a4bec44d324a9fcfa223e5da543f3103099afb72403d94b33e7 |
| raw/F01_PT_concise.json | 22882 | 34dee66bcce167f64fff1528a166e283943a129e4c749aadcded5790f15784e3 |
| raw/F01_PT_detailed.json | 23519 | 009f9668f53fc8c8a3dc059f1c0cde60c733025bbac37b86ee144dab28fc73e2 |
| raw/F01C_EN_concise.json | 22948 | 3203ccfed16945c7e8658880a912e493ca80d893d295d9257d282ca2ab8baf41 |
| raw/F01C_EN_detailed.json | 7892 | 5168c293f4aabb66360e58fd432777a0f411b83fd0a95c2197afee275a18dc6a |
| raw/F01C_PT_concise.json | 23146 | 1c660448ca2ae609b6a09b74619ec646f3407934e6628961ec941538e33ada64 |
| raw/F01C_PT_detailed.json | 8262 | d2b4f6cc9f1de1b59f939cd042630d1978af5166a2368a68eaa0229fa89737f2 |
| raw/F02_EN_concise.json | 7365 | 3fa1a5deeaec68909ed2c5d1856365abe526c9296703a1d815be7419cfedf016 |
| raw/F02_EN_detailed.json | 7626 | a9b33b64a5f8f8eb12f4d4ae5c195a2dccecb6e5653feab15cc03703b9b25672 |
| raw/F02_PT_concise.json | 7517 | b77cae9bb70c682dec648c2d06e0aeb82c7dbd01b9030599727c47b6b4a79054 |
| raw/F02_PT_detailed.json | 7968 | 70a0c4a8aa9a5ae65fa08bfec5a06e54badbc0a167b1f15cd7a65e03a5668562 |
| raw/F03_EN_concise.json | 6129 | e0eb0b6c59b78e5d83395c54987e2975877ddf6a900ca8752c5760d9722b8fef |
| raw/F03_EN_detailed.json | 6371 | b3a963b141c4fb0932218a58364b13ddf5598b4300c79df1625779d6dfa98688 |
| raw/F03_PT_concise.json | 6292 | 19a84d540134bdf26fef9d0a904a533d87e5f0f89e13b97b235a8066d68bd328 |
| raw/F03_PT_detailed.json | 6666 | fbb11b24e6d11b437d76163691c418094032bad11b4ac7dcafd536c5a128da3f |
| raw/F04_EN_concise.json | 13850 | dad5dea989afc1f31bb41b7a735588c051c3cf87d7620cfdd5f46528a284a21f |
| raw/F04_EN_detailed.json | 13462 | 6a4a1afc5fff7af75596fdfaba185e9949969e01a1ca8b61d1c9935782320166 |
| raw/F04_PT_concise.json | 14013 | f77902b338d12aeb46f8ba9eda9c223f00b41315084e0a0a7454032df28405a8 |
| raw/F04_PT_detailed.json | 14377 | 61e183dbcd144e54909ee83e2068449f5157536b8e6fdae9f2fd85d7c6dc90a1 |
| raw/F05_EN_concise.json | 7165 | 6bc63d470be41ab0369cd615a1b630bb5b368af447279207dd288b61dac92641 |
| raw/F05_EN_detailed.json | 23042 | 7e7f9b7fce49ed8995ef91df47fe0a13f7425c8e5c8b2e5ac33aedb38cdb2837 |
| raw/F05_PT_concise.json | 7242 | 5542ac0a82e64a35d493b23fbdafefba1f74a2930ba581b896635d64bb92da05 |
| raw/F05_PT_detailed.json | 7722 | d923ceafab193fa2b988a30682031a3e8f4bb9459d652580581e194fd3951296 |
| raw/F06_EN_concise.json | 12280 | be933e6755be7571dda333df6358c4b3ecb239441ad0035cae9c2f68f49d5448 |
| raw/F06_EN_detailed.json | 12540 | d98f0a000290133a62f9595ad0a0f389800098b537bec37efd03677c8b7bd30d |
| raw/F06_PT_concise.json | 12283 | 03fb6ee44b501fbaf696dfd5c080658c33595bd4ee599f1d12449efb82042efd |
| raw/F06_PT_detailed.json | 12831 | 01ca1353a134958fc34440aef90583d86d0e89dd94a7a000316e874f070bb047 |
| raw/F07_EN_concise.json | 4983 | f72b8b1fbf8c29eb809570bc03b593d707e50d0d62dd28c795d9eb06229534d9 |
| raw/F07_EN_detailed.json | 21442 | 7e61ea41e7043d74708ea12f79a8e17a05c02f3a2f0496b55e89c4f5585f9d21 |
| raw/F07_PT_concise.json | 5096 | 7f9f0acb3f0844d7da89f215b69b4e651399650782ed2048c948844b8bcf074c |
| raw/F07_PT_detailed.json | 21631 | e124bb6069c41564fac34783082950241986b661cd403334a3bd50ef6b963fec |
| raw/F08_EN_concise.json | 8428 | ec723ada4240aa3262703314ac26361b97090e9f3c2752f499eefaa5c863dbf9 |
| raw/F08_EN_detailed.json | 23688 | 2ea0aac1f13567caab042b652c988ffe1d2308182c21eef81be4696ff5cd8a35 |
| raw/F08_PT_concise.json | 8619 | c9da056bb79c0b54b56d57836bd6813986b3b97ee808f76b9ddaf1d64144cc83 |
| raw/F08_PT_detailed.json | 23953 | ff86921dc353180e57460b5ace83f6782a044dcfa0b3dae4c049b8937f8f2981 |
| raw/F09_EN_concise.json | 21145 | eaf03049bc9755292f27143b59c39cffd84f1fdee1eba58a50ce8050465a8838 |
| raw/F09_EN_detailed.json | 21453 | 41000c93f0cfbcc267dc2e22cffc669660b8689093b6e36eba2b6bfa423875c1 |
| raw/F09_PT_concise.json | 21193 | 3532e7dd309ca2a5fb7e208843575baa3fd7287e1d1989c9cf20fe79128bbfd6 |
| raw/F09_PT_detailed.json | 21828 | 2fd1300b6f392038a336aab354cfd435bb48cde57e261ef2c5fec0d3f48a9cf7 |
| raw/F10_EN_concise.json | 14942 | f709e8dacce89927731ff4097b3cf543565ccebb78bccb9c56afe0c0c9ae0183 |
| raw/F10_EN_detailed.json | 5053 | 36b631c4ffc236b840059787e51f0dc1ed825e216e3a9e0b0fd14c0a500f51bf |
| raw/F10_PT_concise.json | 4900 | 267fd9c21e7b1b1183b6337e3b830ee400b6e460cc9b50d7d887732cca7953de |
| raw/F10_PT_detailed.json | 5338 | d84a3134928bdf11b29a10978d0d7a5ec2ceab3720569296c22cfa3ab1c28837 |
| raw/F11_EN_concise.json | 8345 | 124a5e71a02b5f6472b9c0a73536f7b4170cb1097f2f1acd9e8392754fbcee62 |
| raw/F11_EN_detailed.json | 8569 | 79e3643534e3391def1ced831986fab46ae2bbe357dde5c37dcded6d7899d7b8 |
| raw/F11_PT_concise.json | 8483 | c7937e0e55aa696133079c89c28b11940cad23ea176f3955c292785ba3472b18 |
| raw/F11_PT_detailed.json | 8966 | e6553760e6bbf244f0749e49b1da32b3b4fb0784300598be163abc3239a9e8fc |
| raw/F12_EN_concise.json | 21094 | 6715e82e3ee9f24ad752adad48eede3025b6353064b1393382515054cba2aae1 |
| raw/F12_EN_detailed.json | 8957 | 73f5ca8cf514595a39c1e6610b5c6b4da5d98f13f58bdce58e6dee482507e244 |
| raw/F12_PT_concise.json | 21178 | 4ea0965df1e1369f382edca77f5a57f1178d942d6fd5f204bab60300ac7409e1 |
| raw/F12_PT_detailed.json | 9208 | 0244a3e83259e4cefacfba5100d6b9b7124ba4b1b2e76e0111fdf15d0138a602 |
| simulation_raw.csv | 4650498 | aee06af7db59f4df3748db8c0e2e7795fa2995dab14f3c317ff5c2220bd034f4 |
| simulation_summary.csv | 96156 | 1d2c2115ec5f30b9e97e9d7af6f50c9d1d8366addf619d6276e546a70985418c |
| source_hashes.json | 2027 | 0a4829476bd18f58f39e49fb3adce33684412a4ad8a55704ea5e9844a2e6ccaf |
| tokenization.csv | 65373 | 87e96cc586bb214b2a1454bc4c6e538a1bae4e8f9e84831cffe1058371e5c9f7 |
| tokenization.json | 166389 | b25afbc9d18030a1b932e9b4317a16bc3334c5b1762f9ed5bb73188d1a5a023a |
