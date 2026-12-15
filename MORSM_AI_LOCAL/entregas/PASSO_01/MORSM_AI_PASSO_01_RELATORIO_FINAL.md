# MORSM-AI — Passo 01 | Relatório científico final (execução local)

**Campanha:** `local_v1` · **Perfil:** `01_cuda` · **Estado computacional:** **COMPUTACIONAL_COMPLETO** · **Revisão científica:** PENDENTE · **Versão da análise:** `01-analysis-1.0.2` (step01.py SHA-256 `83d75e0d0a2853cffa694ed43f1ca1f07b854fdd44999caa28cd626f56516795`)

> Código de análise alterado após a campanha (ver CHANGELOG): o relatório foi regenerado por `run.py 01 --report-only` a partir das mesmas evidências brutas; o executor e as evidências não mudaram.

> Documento para revisão científica humana. Nenhum LLM foi usado para gerar este relatório: ele é produzido deterministicamente a partir das evidências brutas em `raw/`, `logits/` e `tokenization.json`. ND = não disponível ou indefinido. Controles sintéticos e observações reais do Qwen aparecem em seções separadas. Os relatórios em `historico/` (Colab) são referência descritiva e não entram em nenhuma estimativa.

## 1. Objetivo, hipóteses e protocolo

Investigar a representação em tokens, a entropia empírica marginal e condicional e a previsibilidade de continuações de referência fixas no Qwen2.5-Coder-1.5B-Instruct, e instrumentar (sem experimentar) o esquema de misturas. Não há geração livre neste passo.

| hipótese | H0 (nula, descritiva) | H1 |
| --- | --- | --- |
| H1 | representações equivalentes (idioma, estilo) têm o mesmo comprimento em tokens | diferem em comprimento |
| H2 | H0 empírica detecta ordem | H0 é invariante à ordem; só Hcond/MI detectam estrutura sequencial |
| H3 | entropia empírica do texto e entropia preditiva do modelo são intercambiáveis | são grandezas distintas |
| H4 | o estilo não altera a previsibilidade da continuação de referência | o estilo altera CE, sem implicar qualidade |

Todas as hipóteses são avaliadas descritivamente; não há teste de significância nem decisão automática.

**Fatores e níveis:** família (12; 6 no teacher forcing: F01, F02, F04, F05, F07, F10), idioma (PT, EN), estilo (concise, detailed). **Unidade de comparação:** família; tokens e posições da mesma sequência não são réplicas independentes. **Respostas:** N, bytes, caracteres (code points), palavras, tokens do chat, overhead, K, H0, K_eff, H0/log2 K, Hcond, MI, n-gramas repetidos; CE, PPL, S_seq, bits por byte, H_pred, p(EOS) após a referência.

**Regra de palavras:** palavras = len(texto.split()): sequências maximais sem espaço em branco Unicode. **Semente dos controles:** 20261215. **Bootstrap descritivo:** 10000 reamostragens das famílias, semente 20261215, percentis 2,5 % e 97,5 %.

**Equações (bits):** H0 = −Σ p log2 p; K_eff = 2^H0; H0_norm = H0 / log2 K (K > 1); com os N − 1 pares adjacentes (A, B): H(B|A) = H(A,B) − H(A), I(A;B) = H(A) + H(B) − H(A,B); H_pred = −Σ_v p(v) log2 p(v) sobre a cabeça completa; S = −log2 p(alvo); CE = S_seq / n; S_seq = Σ S; PPL = 2^CE; bits por byte = S_seq / bytes UTF-8 da referência. Alinhamento causal: a linha de logits na posição len(prefixo) − 1 + j prediz o token-alvo j. Rank = 1 + #{i : ℓ_i > ℓ_alvo} (empates contam a favor do alvo). p_max = p_(1) e margem M = p_(1) − p_(2) na cabeça completa. EOS não faz parte da referência (rejeitado se presente); p(EOS) após a referência é relatada à parte. Mistura suplementar: x_i = m_i / B, B = Σ m_i > 0; B = 0 implica composição indefinida.

**Rastreabilidade com `MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md`:**

| codigo | equacao | implementacao | teste | unidade |
| --- | --- | --- | --- | --- |
| MAT-01.1 | N, L_b, L_c, L_w; D_b = N/L_b, D_c = L_c/N, D_w = N/L_w; T_in, O = T_in − N | step01.tokenization | roundtrip, contiguidade no chat, IDs = Colab (48/48) | tokens, bytes, code points, palavras |
| MAT-01.2 | Δ_g = T_A − T_B; R_g = 100·(T_B − T_A)/T_B; média de razões ≠ razão de totais | step01.paired, family_level | test_paired_and_family_level | tokens; % |
| MAT-02.1 | H0, K_eff = 2^H0, H_norm = H0/log2 K_obs (ND se K_obs ≤ 1) | analysis_core.empirical | test_entropy, test_empirical_extras, controles | bits/token |
| MAT-02.2 | H(B\|A) = H(A,B) − H(A); I = H(B) − H(B\|A) nos N − 1 pares; r_a; N/K²; singleton | analysis_core.empirical | test_mi_identity; identidade Hcond + MI = H(B) nos 48 textos | bits |
| MAT-02.3 | log p = ℓ − LSE(ℓ); H_pred na cabeça completa; p_max; M_t; rank | engine.Backend.probe | torch × numpy ≤ 1e−3 bits; recomputação scipy | bits; adimensional |
| MAT-02.4 | s_t = −log2 P(v*_t \| s, v*_<t); S_seq = Σ s_t; CE = S_seq/L; PPL = 2^CE; BPB = S_seq/L_b,alvo | engine.Backend.probe | test_probe_alignment_ce_ppl; causalidade ≤ 1e−2 | bits/token; bits/byte |

## 2. Rastreabilidade, hardware e perfil efetivo

Protocolo congelado: `protocol/FROZEN_01.json` (SHA-256 `8017e5187db4d54a36a25252d86038c50b5cd8c762a2375835cf1d640336f905`), versão `01-local-1.0.0`, pytest: código de saída 0 — `39 passed in 1.96s`.

Hashes de código e dados desta campanha: `source_hashes.json`.

| arquivo | sha256 |
| --- | --- |
| analysis_core.py | ab14973ad8d7559cc6b6315fd8abc018ed81ec60c7ff68b2c09ff72af871c199 |
| data/code_tests_02B.json | 868a41e5749d062ef61fe3cc07a64d8b53b6c3d8f026b5639f1c85a603dfd179 |
| data/corpus_01.json | 56718027afa8d138f213c5943f180cb8d86c8bc0823ed68781f00b4269609341 |
| data/corpus_01B.json | e18fa3ab44dc18430d988ca2dc7fac90d74ca309f36a405b26caf1efdcfc2a6b |
| data/corpus_02.json | e4bd3ca5a8969197c3012c6709272d4e5a7d8be1924b2839d86c1f0982e613c0 |
| data/corpus_02B.json | e89772032a746f1f478b5e879088e4ea892e59ca4c8088a40865533cbc7520a1 |
| data/corpus_02C.json | ed82acca0aa654970a3b685a516829ff2c4e2fed9312d2ec19e56ef418053a0c |
| data/plan_02.json | 6fa12917888ba5e2159e605c0a10833128a4650da28d960f9804150cfaed006e |
| data/plan_02B.json | ca20ecc6387c1b2548b9ce2546c3ddcf56181a118193c9f54d64e902cd9c04bb |
| data/source_manifest.json | 9d577efad706e2265b1b3c5d0674d8d08a56d1503e6c7ed461e3d29a5fea3633 |
| data/synthetic_conditions.json | 36af529426f38d851c264fea5197a7929631251df247278840ae672db9a614a4 |
| engine.py | c7a0313748b47196bc58c914a79378264e039f07ee55a6a5bd37c84880e73d24 |
| evaluators.py | adadbb0a96ce3a1d94847ee71ad5d791db1b2ee373e6645879de680e1a9e8176 |
| fake_backend.py | 15e62cd21038f56563421d7f65aab1792220481dd743316e2245cf381a3360e4 |
| historical.py | eb0bd1743e9c2f563c501fa15c016f7847c813c64bf50c565be37320ff0bec14 |
| local_setup.py | d95236c35ce18a9bde9b8904d6afa7411c895652e847ca407042f692357b8287 |
| run.py | a1f8233fdafa806864a7998ed324561d6b0382b50fda6c05b2ae57dbac23071e |
| step01.py | 159fb0632a68c7450352b271a1e0fab8273678758e649f0ec0fc57857ade4934 |
| test_fixture_pipeline.py | 9acef0891ad1f55f66b4d4f61e425c4183b1ec7b746ea3eaa8ac9a108845d1a8 |
| tests_local.py | d9cf4b38f4950e99ec6ab3cfe8bf8d4cd6cb66819f62e3f985067282cdf640f9 |

Perfil de inferência (`profile.json`):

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
| unmapped | 271 IDs (lista completa em profile.json) |

Hardware e ambiente (`protocol/ENVIRONMENT.json`):

| campo | valor |
| --- | --- |
| utc | 2026-12-15T19:50:01Z |
| os | Windows-10-10.0.26300-SP0 |
| machine | AMD64 |
| cpu | Intel(R) Core(TM) Ultra 9 275HX |
| cpu_physical | 24 |
| cpu_logical | 24 |
| ram_total_bytes | 33752997888 |
| ram_available_bytes | 16437485568 |
| disk_free_bytes | 64273145856 |
| python | 3.11.9 (tags/v3.11.9:de54cf5, Apr  2 2024, 10:12:12) [MSC v.1938 64 bit (AMD64)] |
| executable | C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe |
| nvidia_smi | NVIDIA GeForce RTX 5070 Laptop GPU, 8151 MiB, 1138 MiB, 621.24, 12.0 |
| torch | 2.14.1+cu130 |
| torch_cuda | 13.0 |
| cuda_available | True |
| cpu_threads_torch | 24 |
| gpu | NVIDIA GeForce RTX 5070 Laptop GPU |
| capability | [12, 0] |
| vram_free_bytes | 7353663488 |
| vram_total_bytes | 8518369280 |
| cudnn | 92400 |
| arch_list | ["sm_75", "sm_80", "sm_86", "sm_90", "sm_100", "sm_120"] |

Arquivos do modelo no cache local versus hashes históricos do Colab:

| arquivo | bytes_historico | bytes_local | sha256_referencia | origem_referencia | sha256_local | confere |
| --- | --- | --- | --- | --- | --- | --- |
| config.json | 660 | 660 | 88f9a17863c05fb313515d2ff74b1098e0c35579f99068e32beda00618508ae0 | Colab histórico | 88f9a17863c05fb313515d2ff74b1098e0c35579f99068e32beda00618508ae0 | True |
| generation_config.json | 242 | 242 | 1a628a5775bc69cde01c6749a531150ca4d3189652c618a174f7077923acf3b1 | Colab histórico | 1a628a5775bc69cde01c6749a531150ca4d3189652c618a174f7077923acf3b1 | True |
| merges.txt | 1671839 | 1671839 | 599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3 | Colab histórico | 599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3 | True |
| model.safetensors | 3087467144 | 3087467144 | c1b9b30e907950516ba3c646bdf570d8084c25a6410a0cdca80cf04b11bc13a8 | Hub LFS (revisão fixa) | c1b9b30e907950516ba3c646bdf570d8084c25a6410a0cdca80cf04b11bc13a8 | True |
| tokenizer.json | 7031645 | 7031645 | c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539 | Colab histórico | c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539 | True |
| tokenizer_config.json | 7305 | 7305 | 959e7f1d9a1b7641a6d6ce05ca97b75c7894fcb66cbe5a040406458fb1128ee4 | Colab histórico | 959e7f1d9a1b7641a6d6ce05ca97b75c7894fcb66cbe5a040406458fb1128ee4 | True |
| vocab.json | 2776833 | 2776833 | ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910 | Colab histórico | ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910 | True |

Dispositivo: perfil `01_cuda`. Fallback para CPU só ocorre por indisponibilidade/OOM/erro genuíno de GPU, em diretório separado; perfis nunca são combinados.

## 3. Planejado, concluído, interrompido e rejeitado

| item | planejado | concluido_valido | tentativas_completed | tentativas_failed | intents_orfaos |
| --- | --- | --- | --- | --- | --- |
| probes de teacher forcing | 24 | 24 | 24 | 0 | 0 |
| textos tokenizados | 48 | 48 | ND | ND | ND |
| controles sintéticos | 12 | 12 | ND | ND | ND |

Bloqueio/traceback:

```text
Nenhum
```

## 4. Testes de integridade

| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (cabeça 151936, 271 IDs não mapeados, EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| 48 textos tokenizados | OK | 48 |
| Roundtrip exato 48/48 | OK | 48/48 |
| IDs crus contíguos dentro do prompt renderizado | OK | 48/48 |
| Nenhum ID não mapeado nos textos | OK | 0 |
| Identidade Hcond + MI = H(B) nos N−1 pares (48 textos) | OK | máx. desvio 8.88e-16 bits |
| 12 controles; periódico e permutado com histogramas idênticos | OK | assert em controls() |
| Probes válidos 24/24 | OK |  |
| 72 posições-alvo (benchmark histórico) | OK | 72 |
| Tokenização conjunta = prefixo + alvo separado (todos) | OK | 24/24 |
| log-softmax numpy float64 vs torch: máx. ≤ 0.001 bits | OK | máx. observado 3.25e-06 bits |
| Causalidade do prefixo: máx. \|Δp\| ≤ 0.01 | OK | máx. observado 0.00351 |
| Recomputação independente (scipy) de CE e H_pred a partir dos logits armazenados | OK | máx. \|ΔCE\| 2.46e-15; máx. \|ΔH\| 2.14e-15 |
| Sem intent órfão (toda tentativa iniciada terminou como completed ou failed) | OK |  |
| Manifesto de mistura: 48 blocos K obrigatórios, não elegíveis, B=0, proporções ND | OK |  |
| Nove figuras PNG+SVG | OK | 9/9 |
| IDs idênticos ao histórico Colab (48 textos) | OK | 48/48 |

## 5. E01-A — Tokenização real dos 48 textos (observação do tokenizer)

Estatísticas por idioma × estilo (descritivas; DP amostral, ND se n < 2; famílias não são amostra aleatória):

| language | style | metric | n | mean | median | sd | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EN | concise | N | 12 | 15.5833 | 16.5 | 4.67991 | 8 | 24 |
| EN | concise | chat_tokens | 12 | 44.5833 | 45.5 | 4.67991 | 37 | 53 |
| EN | concise | template_overhead | 12 | 29 | 29 | 0 | 29 | 29 |
| EN | concise | tokens_per_byte | 12 | 0.260251 | 0.255846 | 0.0427839 | 0.19403 | 0.333333 |
| EN | concise | characters_per_token | 12 | 3.90825 | 3.9227 | 0.701085 | 2.70588 | 5.15385 |
| EN | concise | K | 12 | 14.0833 | 15 | 3.91868 | 8 | 23 |
| EN | concise | H0 | 12 | 3.72536 | 3.81039 | 0.395961 | 3 | 4.50163 |
| EN | concise | Hcond | 12 | 0.0982974 | 0.0990338 | 0.112854 | 0 | 0.35552 |
| EN | concise | MI | 12 | 3.51039 | 3.51759 | 0.403534 | 2.80735 | 4.34965 |
| EN | detailed | N | 12 | 25.8333 | 26.5 | 4.01889 | 18 | 31 |
| EN | detailed | chat_tokens | 12 | 54.8333 | 55.5 | 4.01889 | 47 | 60 |
| EN | detailed | template_overhead | 12 | 29 | 29 | 0 | 29 | 29 |
| EN | detailed | tokens_per_byte | 12 | 0.188852 | 0.191422 | 0.0133038 | 0.165138 | 0.207143 |
| EN | detailed | characters_per_token | 12 | 5.31188 | 5.22408 | 0.393144 | 4.82759 | 6.05556 |
| EN | detailed | K | 12 | 22.3333 | 21.5 | 3.08466 | 18 | 27 |
| EN | detailed | H0 | 12 | 4.40142 | 4.33107 | 0.196919 | 4.16993 | 4.72005 |
| EN | detailed | Hcond | 12 | 0.22277 | 0.228596 | 0.15024 | 0 | 0.482492 |
| EN | detailed | MI | 12 | 4.10961 | 4.09703 | 0.272677 | 3.69951 | 4.52164 |
| PT | concise | N | 12 | 20.75 | 21 | 5.54527 | 12 | 31 |
| PT | concise | chat_tokens | 12 | 49.75 | 50 | 5.54527 | 41 | 60 |
| PT | concise | template_overhead | 12 | 29 | 29 | 0 | 29 | 29 |
| PT | concise | tokens_per_byte | 12 | 0.321725 | 0.322222 | 0.0477515 | 0.258065 | 0.388889 |
| PT | concise | characters_per_token | 12 | 3.10049 | 3.08631 | 0.527814 | 2.28571 | 3.875 |
| PT | concise | K | 12 | 19.5 | 19.5 | 4.98179 | 12 | 30 |
| PT | concise | H0 | 12 | 4.21325 | 4.24013 | 0.36125 | 3.58496 | 4.88968 |
| PT | concise | Hcond | 12 | 0.0710028 | 0.0733333 | 0.0753778 | 0 | 0.2 |
| PT | concise | MI | 12 | 4.06016 | 4.05269 | 0.371095 | 3.45943 | 4.77356 |
| PT | detailed | N | 12 | 38.1667 | 38 | 5.00606 | 30 | 45 |
| PT | detailed | chat_tokens | 12 | 67.1667 | 67 | 5.00606 | 59 | 74 |
| PT | detailed | template_overhead | 12 | 29 | 29 | 0 | 29 | 29 |
| PT | detailed | tokens_per_byte | 12 | 0.252521 | 0.251667 | 0.0131896 | 0.232558 | 0.277778 |
| PT | detailed | characters_per_token | 12 | 3.87124 | 3.89347 | 0.216611 | 3.44444 | 4.23333 |
| PT | detailed | K | 12 | 34.3333 | 34.5 | 4.18511 | 28 | 40 |
| PT | detailed | H0 | 12 | 5.0365 | 5.07883 | 0.178284 | 4.77356 | 5.29708 |
| PT | detailed | Hcond | 12 | 0.166811 | 0.177883 | 0.0729602 | 0.0540541 | 0.277778 |
| PT | detailed | MI | 12 | 4.82522 | 4.86592 | 0.207038 | 4.50326 | 5.16243 |

Contrastes pareados resumidos por família (unidade = família; diff = nível a − nível b; pct = 100·(a − b)/b com denominador no nível b: `detailed` para estilo, `EN` para idioma; `R_mean_of_ratios` e `R_ratio_of_totals` seguem o MAT-01.2, R = 100·(T_b − T_a)/T_b, R > 0 = redução de a em relação a b, e são estimandos diferentes; IC bootstrap descritivo):

| contrast | metric | unit | n | mean | median | sd | min | max | n_neg | n_zero | n_pos | boot95_lo | boot95_hi | pct_mean | R_mean_of_ratios | R_ratio_of_totals | pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PT-EN | H0 | família | 12 | 0.561485 | 0.552184 | 0.115115 | 0.296087 | 0.705494 | 0 | 0 | 12 | 0.494527 | 0.620699 | 13.9942 | -13.9942 | -13.8181 | 24 |
| PT-EN | Hcond | família | 12 | -0.0416269 | -0.0321627 | 0.0741571 | -0.2102 | 0.0689655 | 10 | 0 | 2 | -0.0843985 | -0.00415762 | -26.5414 | 26.5414 | 25.9303 | 24 |
| PT-EN | K | família | 12 | 8.70833 | 9.25 | 1.76401 | 5 | 10.5 | 0 | 0 | 12 | 7.66667 | 9.58333 | 47.4481 | -47.4481 | -47.8261 | 24 |
| PT-EN | MI | família | 12 | 0.632694 | 0.608015 | 0.149357 | 0.369701 | 0.934465 | 0 | 0 | 12 | 0.553251 | 0.715831 | 16.9406 | -16.9406 | -16.6061 | 24 |
| PT-EN | N | família | 12 | 8.75 | 9 | 1.55943 | 5.5 | 10.5 | 0 | 0 | 12 | 7.875 | 9.54167 | 42.2554 | -42.2554 | -42.2535 | 24 |
| PT-EN | bytes | família | 12 | 9.375 | 10 | 3.73634 | 3 | 15.5 | 0 | 0 | 12 | 7.25 | 11.375 | 10.0881 | -10.0881 | -9.56226 | 24 |
| PT-EN | characters_per_token | família | 12 | -1.1242 | -1.08954 | 0.359993 | -1.84075 | -0.454067 | 12 | 0 | 0 | -1.32442 | -0.929697 | -23.4468 | 23.4468 | 24.3857 | 24 |
| PT-EN | chat_tokens | família | 12 | 8.75 | 9 | 1.55943 | 5.5 | 10.5 | 0 | 0 | 12 | 7.875 | 9.54167 | 17.0762 | -17.0762 | -17.6027 | 24 |
| PT-EN | tokens_per_byte | família | 12 | 0.0625719 | 0.0627265 | 0.0191666 | 0.0179807 | 0.093416 | 0 | 0 | 12 | 0.0515574 | 0.072422 | 29.3838 | -29.3838 | -27.8653 | 24 |
| PT-EN | words | família | 12 | 0.583333 | 0.75 | 0.821123 | -0.5 | 2 | 3 | 1 | 8 | 0.125 | 1.04167 | 4.25327 | -4.25327 | -3.74332 | 24 |
| concise-detailed | H0 | família | 12 | -0.749649 | -0.763764 | 0.235655 | -1.13866 | -0.31291 | 12 | 0 | 0 | -0.874445 | -0.619915 | -15.9529 | 15.9529 | 15.8859 | 24 |
| concise-detailed | Hcond | família | 12 | -0.11014 | -0.102805 | 0.080348 | -0.235134 | 0.0276732 | 11 | 0 | 1 | -0.153861 | -0.0673062 | -62.7205 | 62.7205 | 56.5429 | 24 |
| concise-detailed | K | família | 12 | -11.5417 | -12.25 | 2.48137 | -14.5 | -7 | 12 | 0 | 0 | -12.7917 | -10.1667 | -40.5895 | 40.5895 | 40.7353 | 24 |
| concise-detailed | MI | família | 12 | -0.682143 | -0.639714 | 0.243956 | -1.08089 | -0.280432 | 12 | 0 | 0 | -0.815371 | -0.549887 | -15.245 | 15.245 | 15.2693 | 24 |
| concise-detailed | N | família | 12 | -13.8333 | -14.25 | 3.6577 | -19.5 | -7 | 12 | 0 | 0 | -15.75 | -11.7917 | -43.179 | 43.179 | 43.2292 | 24 |
| concise-detailed | bytes | família | 12 | -81.7083 | -79 | 8.97587 | -103 | -73 | 12 | 0 | 0 | -86.9583 | -77.25 | -57.1899 | 57.1899 | 56.9066 | 24 |
| concise-detailed | characters_per_token | família | 12 | -1.08719 | -1.14177 | 0.53464 | -1.94488 | -0.38193 | 12 | 0 | 0 | -1.37775 | -0.797291 | -23.1929 | 23.1929 | 23.678 | 24 |
| concise-detailed | chat_tokens | família | 12 | -13.8333 | -14.25 | 3.6577 | -19.5 | -7 | 12 | 0 | 0 | -15.75 | -11.7917 | -22.3242 | 22.3242 | 22.6776 | 24 |
| concise-detailed | tokens_per_byte | família | 12 | 0.0703019 | 0.0754835 | 0.0397346 | 0.0200372 | 0.133281 | 0 | 0 | 12 | 0.0488106 | 0.0920603 | 32.6711 | -32.6711 | -31.856 | 24 |
| concise-detailed | words | família | 12 | -12.25 | -12.5 | 2.85641 | -18 | -8 | 12 | 0 | 0 | -13.8333 | -10.75 | -55.7466 | 55.7466 | 55.6818 | 24 |

Relação H0 × N (H0 cresce com N por construção do estimador plug-in; não é efeito causal do idioma/estilo):

| rho_spearman | n | H0_at_max_log2N | support_limited |
| --- | --- | --- | --- |
| 0.960398 | 48 | 9 | 12 |

Textos individuais:

| id | bytes | characters | words | N | chat_tokens | template_overhead | roundtrip_exact | raw_ids_contiguous_in_chat | tokens_per_byte | tokens_per_char | tokens_per_word | characters_per_token | K | H0 | K_eff | H0_norm | Hcond | MI | n_transitions | unique_pairs | N_over_K2 | singleton_context_fraction | Hcond_support_limited | repeated_2gram | repeated_3gram |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01_PT_concise | 76 | 75 | 11 | 21 | 50 | 29 | True | True | 0.276316 | 0.28 | 1.90909 | 3.57143 | 21 | 4.39232 | 21 | 1 | 0 | 4.32193 | 20 | 20 | 0.047619 | 1 | True | 0 | 0 |
| F01_PT_detailed | 164 | 160 | 26 | 44 | 73 | 29 | True | True | 0.268293 | 0.275 | 1.69231 | 3.63636 | 39 | 5.215 | 37.1426 | 0.98668 | 0.203602 | 4.97255 | 43 | 43 | 0.0289283 | 0.923077 | False | 0 | 0 |
| F01_EN_concise | 65 | 65 | 10 | 15 | 44 | 29 | True | True | 0.230769 | 0.230769 | 1.5 | 4.33333 | 15 | 3.90689 | 15 | 1 | 0 | 3.80735 | 14 | 14 | 0.0666667 | 1 | True | 0 | 0 |
| F01_EN_detailed | 156 | 156 | 25 | 31 | 60 | 29 | True | True | 0.198718 | 0.198718 | 1.24 | 5.03226 | 26 | 4.63162 | 24.7888 | 0.985358 | 0.266667 | 4.30689 | 30 | 30 | 0.045858 | 0.846154 | False | 0 | 0 |
| F02_PT_concise | 72 | 71 | 12 | 26 | 55 | 29 | True | True | 0.361111 | 0.366197 | 2.16667 | 2.73077 | 24 | 4.54659 | 23.3701 | 0.991632 | 0.08 | 4.40386 | 25 | 25 | 0.0451389 | 0.958333 | False | 0 | 0 |
| F02_PT_detailed | 171 | 168 | 26 | 44 | 73 | 29 | True | True | 0.25731 | 0.261905 | 1.69231 | 3.81818 | 38 | 5.16955 | 35.9906 | 0.985065 | 0.232558 | 4.89708 | 43 | 43 | 0.0304709 | 0.868421 | False | 0 | 0 |
| F02_EN_concise | 79 | 79 | 11 | 19 | 48 | 29 | True | True | 0.240506 | 0.240506 | 1.72727 | 4.15789 | 17 | 4.0374 | 16.4202 | 0.987752 | 0.111111 | 3.83659 | 18 | 18 | 0.0657439 | 0.941176 | False | 0 | 0 |
| F02_EN_detailed | 157 | 157 | 25 | 30 | 59 | 29 | True | True | 0.191083 | 0.191083 | 1.2 | 5.23333 | 26 | 4.61506 | 24.506 | 0.981836 | 0.206897 | 4.34919 | 29 | 29 | 0.0443787 | 0.884615 | False | 0 | 0 |
| F03_PT_concise | 72 | 71 | 10 | 24 | 53 | 29 | True | True | 0.333333 | 0.338028 | 2.4 | 2.95833 | 22 | 4.4183 | 21.3816 | 0.990776 | 0.0869565 | 4.26269 | 23 | 22 | 0.0495868 | 0.904762 | False | 0.0434783 | 0 |
| F03_PT_detailed | 152 | 151 | 24 | 38 | 67 | 29 | True | True | 0.25 | 0.251656 | 1.58333 | 3.97368 | 33 | 4.9649 | 31.2309 | 0.984242 | 0.182565 | 4.73622 | 37 | 36 | 0.0348944 | 0.909091 | False | 0.027027 | 0 |
| F03_EN_concise | 65 | 65 | 11 | 18 | 47 | 29 | True | True | 0.276923 | 0.276923 | 1.63636 | 3.61111 | 15 | 3.83659 | 14.2866 | 0.982006 | 0.117647 | 3.61687 | 17 | 16 | 0.08 | 0.866667 | False | 0.0588235 | 0 |
| F03_EN_detailed | 135 | 135 | 22 | 27 | 56 | 29 | True | True | 0.2 | 0.2 | 1.22727 | 5 | 22 | 4.38452 | 20.8868 | 0.983201 | 0.230769 | 4.08506 | 26 | 25 | 0.0557851 | 0.818182 | False | 0.0384615 | 0 |
| F04_PT_concise | 65 | 64 | 11 | 24 | 53 | 29 | True | True | 0.369231 | 0.375 | 2.18182 | 2.66667 | 22 | 4.4183 | 21.3816 | 0.990776 | 0.0869565 | 4.26269 | 23 | 23 | 0.0495868 | 0.954545 | False | 0 | 0 |
| F04_PT_detailed | 152 | 150 | 23 | 40 | 69 | 29 | True | True | 0.263158 | 0.266667 | 1.73913 | 3.75 | 37 | 5.15306 | 35.5815 | 0.989174 | 0.173202 | 4.939 | 39 | 39 | 0.0292184 | 0.944444 | False | 0 | 0 |
| F04_EN_concise | 55 | 55 | 9 | 17 | 46 | 29 | True | True | 0.309091 | 0.309091 | 1.88889 | 3.23529 | 15 | 3.85217 | 14.4417 | 0.985993 | 0.125 | 3.625 | 16 | 16 | 0.0755556 | 0.933333 | False | 0 | 0 |
| F04_EN_detailed | 140 | 140 | 21 | 29 | 58 | 29 | True | True | 0.207143 | 0.207143 | 1.38095 | 4.82759 | 26 | 4.62505 | 24.6763 | 0.983962 | 0.241246 | 4.32486 | 28 | 28 | 0.0428994 | 0.92 | False | 0 | 0 |
| F05_PT_concise | 44 | 44 | 5 | 12 | 41 | 29 | True | True | 0.272727 | 0.272727 | 2.4 | 3.66667 | 12 | 3.58496 | 12 | 1 | 0 | 3.45943 | 11 | 11 | 0.0833333 | 1 | True | 0 | 0 |
| F05_PT_detailed | 131 | 127 | 20 | 32 | 61 | 29 | True | True | 0.244275 | 0.251969 | 1.6 | 3.96875 | 29 | 4.78891 | 27.6443 | 0.985782 | 0.2179 | 4.5184 | 31 | 31 | 0.0380499 | 0.928571 | False | 0 | 0 |
| F05_EN_concise | 40 | 40 | 5 | 9 | 38 | 29 | True | True | 0.225 | 0.225 | 1.8 | 4.44444 | 9 | 3.16993 | 9 | 1 | 0 | 3 | 8 | 8 | 0.111111 | 1 | True | 0 | 0 |
| F05_EN_detailed | 110 | 110 | 18 | 22 | 51 | 29 | True | True | 0.2 | 0.2 | 1.22222 | 5 | 20 | 4.2433 | 18.9392 | 0.981807 | 0.226423 | 3.93947 | 21 | 21 | 0.055 | 0.947368 | False | 0 | 0 |
| F06_PT_concise | 62 | 62 | 11 | 16 | 45 | 29 | True | True | 0.258065 | 0.258065 | 1.45455 | 3.875 | 15 | 3.875 | 14.6721 | 0.991837 | 0.133333 | 3.64022 | 15 | 15 | 0.0711111 | 0.928571 | False | 0 | 0 |
| F06_PT_detailed | 154 | 153 | 24 | 37 | 66 | 29 | True | True | 0.24026 | 0.24183 | 1.54167 | 4.13514 | 30 | 4.83107 | 28.4642 | 0.984549 | 0.277778 | 4.50326 | 36 | 35 | 0.0411111 | 0.8 | False | 0.0277778 | 0 |
| F06_EN_concise | 59 | 59 | 12 | 16 | 45 | 29 | True | True | 0.271186 | 0.271186 | 1.33333 | 3.6875 | 15 | 3.875 | 14.6721 | 0.991837 | 0.133333 | 3.64022 | 15 | 15 | 0.0711111 | 0.928571 | False | 0 | 0 |
| F06_EN_detailed | 136 | 136 | 24 | 26 | 55 | 29 | True | True | 0.191176 | 0.191176 | 1.08333 | 5.23077 | 20 | 4.2389 | 18.8815 | 0.980789 | 0.4 | 3.76386 | 25 | 25 | 0.065 | 0.75 | False | 0 | 0 |
| F07_PT_concise | 65 | 61 | 13 | 25 | 54 | 29 | True | True | 0.384615 | 0.409836 | 1.92308 | 2.44 | 22 | 4.37366 | 20.7302 | 0.980766 | 0.19812 | 4.10539 | 24 | 24 | 0.0516529 | 0.954545 | False | 0 | 0 |
| F07_PT_detailed | 145 | 139 | 21 | 35 | 64 | 29 | True | True | 0.241379 | 0.251799 | 1.66667 | 3.97143 | 33 | 5.015 | 32.3344 | 0.994172 | 0.117647 | 4.85217 | 34 | 34 | 0.0321396 | 0.9375 | False | 0 | 0 |
| F07_EN_concise | 67 | 67 | 13 | 20 | 49 | 29 | True | True | 0.298507 | 0.298507 | 1.53846 | 3.35 | 15 | 3.78418 | 13.7769 | 0.968592 | 0.35552 | 3.32636 | 19 | 18 | 0.0888889 | 0.8 | False | 0.0526316 | 0 |
| F07_EN_detailed | 137 | 137 | 21 | 24 | 53 | 29 | True | True | 0.175182 | 0.175182 | 1.14286 | 5.70833 | 20 | 4.22018 | 18.638 | 0.976457 | 0.380647 | 3.76227 | 23 | 23 | 0.06 | 0.842105 | False | 0 | 0 |
| F08_PT_concise | 90 | 86 | 14 | 31 | 60 | 29 | True | True | 0.344444 | 0.360465 | 2.21429 | 2.77419 | 30 | 4.88968 | 29.6442 | 0.996493 | 0.0666667 | 4.77356 | 30 | 30 | 0.0344444 | 0.965517 | False | 0 | 0 |
| F08_PT_detailed | 162 | 157 | 23 | 42 | 71 | 29 | True | True | 0.259259 | 0.267516 | 1.82609 | 3.7381 | 40 | 5.29708 | 39.3169 | 0.995331 | 0.097561 | 5.16243 | 41 | 41 | 0.02625 | 0.948718 | False | 0 | 0 |
| F08_EN_concise | 82 | 80 | 14 | 24 | 53 | 29 | True | True | 0.292683 | 0.3 | 1.71429 | 3.33333 | 23 | 4.50163 | 22.653 | 0.995151 | 0.0869565 | 4.34965 | 23 | 23 | 0.0453686 | 0.954545 | False | 0 | 0 |
| F08_EN_detailed | 158 | 156 | 24 | 29 | 58 | 29 | True | True | 0.183544 | 0.185897 | 1.20833 | 5.37931 | 27 | 4.72005 | 26.3558 | 0.992673 | 0.142857 | 4.52164 | 28 | 28 | 0.0397805 | 0.923077 | False | 0 | 0 |
| F09_PT_concise | 54 | 48 | 9 | 21 | 50 | 29 | True | True | 0.388889 | 0.4375 | 2.33333 | 2.28571 | 18 | 4.1066 | 17.227 | 0.984815 | 0.2 | 3.82193 | 20 | 20 | 0.0648148 | 0.888889 | False | 0 | 0 |
| F09_PT_detailed | 162 | 155 | 27 | 45 | 74 | 29 | True | True | 0.277778 | 0.290323 | 1.66667 | 3.44444 | 38 | 5.16397 | 35.8516 | 0.984001 | 0.244429 | 4.87966 | 44 | 43 | 0.0311634 | 0.868421 | False | 0.0227273 | 0 |
| F09_EN_concise | 51 | 46 | 8 | 17 | 46 | 29 | True | True | 0.333333 | 0.369565 | 2.125 | 2.70588 | 14 | 3.73452 | 13.3108 | 0.98087 | 0.25 | 3.375 | 16 | 16 | 0.0867347 | 0.857143 | False | 0 | 0 |
| F09_EN_detailed | 149 | 148 | 26 | 29 | 58 | 29 | True | True | 0.194631 | 0.195946 | 1.11538 | 5.10345 | 21 | 4.2542 | 19.0827 | 0.968554 | 0.482492 | 3.69951 | 28 | 27 | 0.0657596 | 0.761905 | False | 0.0357143 | 0 |
| F10_PT_concise | 45 | 45 | 7 | 14 | 43 | 29 | True | True | 0.311111 | 0.311111 | 2 | 3.21429 | 14 | 3.80735 | 14 | 1 | 0 | 3.70044 | 13 | 13 | 0.0714286 | 1 | True | 0 | 0 |
| F10_PT_detailed | 129 | 127 | 18 | 30 | 59 | 29 | True | True | 0.232558 | 0.23622 | 1.66667 | 4.23333 | 28 | 4.77356 | 27.3517 | 0.99297 | 0.137931 | 4.58212 | 29 | 29 | 0.0382653 | 0.925926 | False | 0 | 0 |
| F10_EN_concise | 34 | 34 | 6 | 8 | 37 | 29 | True | True | 0.235294 | 0.235294 | 1.33333 | 4.25 | 8 | 3 | 8 | 1 | 0 | 2.80735 | 7 | 7 | 0.125 | 1 | True | 0 | 0 |
| F10_EN_detailed | 109 | 109 | 16 | 18 | 47 | 29 | True | True | 0.165138 | 0.165138 | 1.125 | 6.05556 | 18 | 4.16993 | 18 | 1 | 0 | 4.08746 | 17 | 17 | 0.0555556 | 1 | True | 0 | 0 |
| F11_PT_concise | 66 | 65 | 8 | 18 | 47 | 29 | True | True | 0.272727 | 0.276923 | 2.25 | 3.61111 | 17 | 4.05881 | 16.6657 | 0.992991 | 0 | 3.96982 | 17 | 17 | 0.0622837 | 1 | True | 0 | 0 |
| F11_PT_detailed | 150 | 145 | 16 | 38 | 67 | 29 | True | True | 0.253333 | 0.262069 | 2.375 | 3.81579 | 36 | 5.14266 | 35.3261 | 0.994727 | 0.0540541 | 5.04729 | 37 | 37 | 0.029321 | 0.972222 | False | 0 | 0 |
| F11_EN_concise | 67 | 67 | 8 | 13 | 42 | 29 | True | True | 0.19403 | 0.19403 | 1.625 | 5.15385 | 12 | 3.54659 | 11.6851 | 0.989297 | 0 | 3.4183 | 12 | 12 | 0.0902778 | 1 | True | 0 | 0 |
| F11_EN_detailed | 131 | 131 | 17 | 22 | 51 | 29 | True | True | 0.167939 | 0.167939 | 1.29412 | 5.95455 | 20 | 4.27761 | 19.395 | 0.989747 | 0.0952381 | 4.1066 | 21 | 21 | 0.055 | 0.95 | False | 0 | 0 |
| F12_PT_concise | 59 | 58 | 8 | 17 | 46 | 29 | True | True | 0.288136 | 0.293103 | 2.125 | 3.41176 | 17 | 4.08746 | 17 | 1 | 0 | 4 | 16 | 16 | 0.0588235 | 1 | True | 0 | 0 |
| F12_PT_detailed | 136 | 131 | 21 | 33 | 62 | 29 | True | True | 0.242647 | 0.251908 | 1.57143 | 3.9697 | 31 | 4.92318 | 30.3407 | 0.99374 | 0.0625 | 4.8125 | 32 | 32 | 0.0343392 | 0.967742 | False | 0 | 0 |
| F12_EN_concise | 51 | 51 | 8 | 11 | 40 | 29 | True | True | 0.215686 | 0.215686 | 1.375 | 4.63636 | 11 | 3.45943 | 11 | 1 | 0 | 3.32193 | 10 | 10 | 0.0909091 | 1 | True | 0 | 0 |
| F12_EN_detailed | 120 | 120 | 20 | 23 | 52 | 29 | True | True | 0.191667 | 0.191667 | 1.15 | 5.21739 | 22 | 4.43661 | 21.6547 | 0.994881 | 0 | 4.36852 | 22 | 22 | 0.0475207 | 1 | True | 0 | 0 |

Hcond plug-in com suporte limitado: 12/48 textos têm todos os contextos singleton (Hcond = 0 estrutural); fração média de contextos singleton = 0.927. Hcond próximo de zero em textos curtos reflete suporte, não previsibilidade.

## 6. E01-B — Controles sintéticos (sequências de símbolos; não são inferências do Qwen)

| sample_id | K_design | structure | N | K | H0 | K_eff | H0_norm | Hcond | MI | n_transitions | unique_pairs | N_over_K2 | singleton_context_fraction | Hcond_support_limited | repeated_2gram | repeated_3gram |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C2_periodic | 2 | periodic | 120 | 2 | 1 | 2 | 1 | 0 | 0.999949 | 119 | 2 | 30 | 0 | False | 0.983193 | 0.983051 |
| C2_permuted | 2 | permuted | 120 | 2 | 1 | 2 | 1 | 0.999493 | 0.000455998 | 119 | 4 | 30 | 0 | False | 0.966387 | 0.932203 |
| C2_repeated | 2 | repeated | 120 | 1 | -0 | 1 | ND | 0 | 0 | 119 | 1 | 120 | 0 | False | 0.991597 | 0.991525 |
| C2_diverse | 2 | diverse | 120 | 120 | 6.90689 | 120 | 1 | 0 | 6.89482 | 119 | 119 | 0.00833333 | 1 | True | 0 | 0 |
| C4_periodic | 4 | periodic | 120 | 4 | 2 | 4 | 1 | 0 | 1.99985 | 119 | 4 | 7.5 | 0 | False | 0.966387 | 0.966102 |
| C4_permuted | 4 | permuted | 120 | 4 | 2 | 4 | 1 | 1.95377 | 0.0460794 | 119 | 16 | 7.5 | 0 | False | 0.865546 | 0.516949 |
| C4_repeated | 4 | repeated | 120 | 1 | -0 | 1 | ND | 0 | 0 | 119 | 1 | 120 | 0 | False | 0.991597 | 0.991525 |
| C4_diverse | 4 | diverse | 120 | 120 | 6.90689 | 120 | 1 | 0 | 6.89482 | 119 | 119 | 0.00833333 | 1 | True | 0 | 0 |
| C6_periodic | 6 | periodic | 120 | 6 | 2.58496 | 6 | 1 | 0 | 2.5847 | 119 | 6 | 3.33333 | 0 | False | 0.94958 | 0.949153 |
| C6_permuted | 6 | permuted | 120 | 6 | 2.58496 | 6 | 1 | 2.49783 | 0.0868778 | 119 | 36 | 3.33333 | 0 | False | 0.697479 | 0.169492 |
| C6_repeated | 6 | repeated | 120 | 1 | -0 | 1 | ND | 0 | 0 | 119 | 1 | 120 | 0 | False | 0.991597 | 0.991525 |
| C6_diverse | 6 | diverse | 120 | 120 | 6.90689 | 120 | 1 | 0 | 6.89482 | 119 | 119 | 0.00833333 | 1 | True | 0 | 0 |

## 7. E01-C — Teacher forcing de continuações fixas (pontuação, não sucesso funcional)

Pontuações por texto (CE em bits/token; PPL adimensional; tempo da passagem conjunta em segundos):

| run_id | family | language | style | prompt_tokens | target_tokens | target_bytes | CE | PPL | S_seq | bits_per_target_byte | H_pred_mean | p_EOS_after_reference | concat_matches_joint | logsoftmax_max_delta_bits | causal_prefix_max_delta_prob | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01_EN_concise | F01 | EN | concise | 44 | 3 | 9 | 7.65615 | 201.712 | 22.9685 | 2.55205 | 1.1104 | 0.968787 | True | 2.32484e-06 | 0 | 0.0294989 |
| F01_EN_detailed | F01 | EN | detailed | 60 | 3 | 9 | 8.50972 | 364.486 | 25.5292 | 2.83657 | 0.995083 | 0.98417 | True | 2.60546e-06 | 0 | 0.0305504 |
| F01_PT_concise | F01 | PT | concise | 50 | 3 | 9 | 9.32211 | 640.081 | 27.9663 | 3.10737 | 1.05586 | 0.803455 | True | 2.75474e-06 | 0 | 10.9169 |
| F01_PT_detailed | F01 | PT | detailed | 73 | 3 | 9 | 9.06049 | 533.924 | 27.1815 | 3.02016 | 1.23438 | 0.956501 | True | 3.25164e-06 | 0 | 0.031344 |
| F02_EN_concise | F02 | EN | concise | 48 | 3 | 8 | 0.00653411 | 1.00454 | 0.0196023 | 0.00245029 | 0.0596417 | 0.985365 | True | 2.91897e-06 | 0 | 0.0303548 |
| F02_EN_detailed | F02 | EN | detailed | 59 | 3 | 8 | 0.0181294 | 1.01265 | 0.0543882 | 0.00679852 | 0.126026 | 0.93767 | True | 2.20635e-06 | 0 | 0.0346996 |
| F02_PT_concise | F02 | PT | concise | 55 | 3 | 8 | 0.023423 | 1.01637 | 0.070269 | 0.00878363 | 0.165747 | 0.986083 | True | 2.55209e-06 | 0 | 0.0301671 |
| F02_PT_detailed | F02 | PT | detailed | 73 | 3 | 8 | 0.0343507 | 1.0241 | 0.103052 | 0.0128815 | 0.216872 | 0.958092 | True | 1.96109e-06 | 0 | 0.0296682 |
| F04_EN_concise | F04 | EN | concise | 46 | 7 | 7 | 0.400214 | 1.3197 | 2.8015 | 0.400214 | 0.313712 | 0.999279 | True | 3.0198e-06 | 0 | 0.0350021 |
| F04_EN_detailed | F04 | EN | detailed | 58 | 7 | 7 | 0.486949 | 1.40148 | 3.40864 | 0.486949 | 0.257978 | 0.999244 | True | 2.74109e-06 | 0.00148147 | 0.0363665 |
| F04_PT_concise | F04 | PT | concise | 53 | 7 | 7 | 0.754459 | 1.687 | 5.28121 | 0.754459 | 0.204423 | 0.999103 | True | 2.63936e-06 | 0 | 0.0371805 |
| F04_PT_detailed | F04 | PT | detailed | 69 | 7 | 7 | 0.502946 | 1.4171 | 3.52062 | 0.502946 | 0.366472 | 0.998911 | True | 2.63731e-06 | 0 | 0.0372429 |
| F05_EN_concise | F05 | EN | concise | 38 | 3 | 13 | 0.515891 | 1.42988 | 1.54767 | 0.119052 | 1.36425 | 0.919352 | True | 2.29176e-06 | 0 | 0.0316022 |
| F05_EN_detailed | F05 | EN | detailed | 51 | 3 | 13 | 0.709028 | 1.6347 | 2.12708 | 0.163622 | 1.1276 | 0.993008 | True | 2.77799e-06 | 0 | 0.0304961 |
| F05_PT_concise | F05 | PT | concise | 41 | 3 | 13 | 0.491253 | 1.40567 | 1.47376 | 0.113366 | 1.7444 | 0.974008 | True | 2.66637e-06 | 0 | 0.0333937 |
| F05_PT_detailed | F05 | PT | detailed | 61 | 3 | 13 | 0.607526 | 1.52364 | 1.82258 | 0.140198 | 1.57037 | 0.967104 | True | 2.89225e-06 | 0 | 0.0297492 |
| F07_EN_concise | F07 | EN | concise | 49 | 1 | 1 | 0.764721 | 1.69904 | 0.764721 | 0.764721 | 1.84928 | 0.929982 | True | 1.78355e-06 | 0 | 0.0278067 |
| F07_EN_detailed | F07 | EN | detailed | 53 | 1 | 1 | 9.43231 | 690.891 | 9.43231 | 9.43231 | 1.53048 | 0.916785 | True | 2.69755e-06 | 0 | 0.0291638 |
| F07_PT_concise | F07 | PT | concise | 54 | 1 | 1 | 1.0809 | 2.11536 | 1.0809 | 1.0809 | 2.58178 | 0.890262 | True | 3.12587e-06 | 0 | 0.0335835 |
| F07_PT_detailed | F07 | PT | detailed | 64 | 1 | 1 | 10.7665 | 1741.97 | 10.7665 | 10.7665 | 1.86593 | 0.575625 | True | 1.67086e-06 | 0.0035055 | 0.0299527 |
| F10_EN_concise | F10 | EN | concise | 37 | 1 | 4 | 7.43175 | 172.655 | 7.43175 | 1.85794 | 4.53149 | 0.969105 | True | 1.32664e-06 | 0 | 0.0310755 |
| F10_EN_detailed | F10 | EN | detailed | 47 | 1 | 4 | 0.026907 | 1.01883 | 0.026907 | 0.00672675 | 0.227779 | 0.996278 | True | 2.04096e-06 | 0 | 0.02734 |
| F10_PT_concise | F10 | PT | concise | 43 | 1 | 4 | 3.13771 | 8.80128 | 3.13771 | 0.784428 | 6.93277 | 0.967463 | True | 1.251e-06 | 0 | 0.0349485 |
| F10_PT_detailed | F10 | PT | detailed | 59 | 1 | 4 | 0.0202199 | 1.01411 | 0.0202199 | 0.00505497 | 0.180188 | 0.996081 | True | 1.58595e-06 | 0 | 0.0274878 |

Por idioma × estilo:

| language | style | metric | n | mean | median | sd | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EN | concise | CE | 6 | 2.79588 | 0.640306 | 3.68666 | 0.00653411 | 7.65615 |
| EN | concise | PPL | 6 | 63.3033 | 1.56446 | 96.3963 | 1.00454 | 201.712 |
| EN | concise | H_pred_mean | 6 | 1.53813 | 1.23733 | 1.60968 | 0.0596417 | 4.53149 |
| EN | concise | bits_per_target_byte | 6 | 0.949404 | 0.582467 | 1.0311 | 0.00245029 | 2.55205 |
| EN | detailed | CE | 6 | 3.19717 | 0.597988 | 4.48984 | 0.0181294 | 9.43231 |
| EN | detailed | PPL | 6 | 176.741 | 1.51809 | 290.779 | 1.01265 | 690.891 |
| EN | detailed | H_pred_mean | 6 | 0.710824 | 0.62653 | 0.584249 | 0.126026 | 1.53048 |
| EN | detailed | bits_per_target_byte | 6 | 2.1555 | 0.325285 | 3.72563 | 0.00672675 | 9.43231 |
| PT | concise | CE | 6 | 2.46831 | 0.91768 | 3.52622 | 0.023423 | 9.32211 |
| PT | concise | PPL | 6 | 109.184 | 1.90118 | 260.102 | 1.01637 | 640.081 |
| PT | concise | H_pred_mean | 6 | 2.11416 | 1.40013 | 2.53526 | 0.165747 | 6.93277 |
| PT | concise | bits_per_target_byte | 6 | 0.974885 | 0.769444 | 1.1242 | 0.00878363 | 3.10737 |
| PT | detailed | CE | 6 | 3.49867 | 0.555236 | 5.00379 | 0.0202199 | 10.7665 |
| PT | detailed | PPL | 6 | 380.146 | 1.47037 | 700.354 | 1.01411 | 1741.97 |
| PT | detailed | H_pred_mean | 6 | 0.905702 | 0.800424 | 0.743435 | 0.180188 | 1.86593 |
| PT | detailed | bits_per_target_byte | 6 | 2.40796 | 0.321572 | 4.25493 | 0.00505497 | 10.7665 |

Contrastes pareados de CE e afins resumidos por família (negativo em concise−detailed = alvo mais previsível com o texto conciso, não melhor desempenho):

| contrast | metric | unit | n | mean | median | sd | min | max | n_neg | n_zero | n_pos | boot95_lo | boot95_hi | pct_mean | R_mean_of_ratios | R_ratio_of_totals | pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PT-EN | CE | família | 6 | -0.0130339 | 0.100838 | 1.14638 | -2.15036 | 1.10836 | 2 | 0 | 4 | -0.945401 | 0.706224 | 35.1455 | -35.1455 | 0.434969 | 12 |
| PT-EN | H_pred_mean | família | 6 | 0.385456 | 0.254972 | 0.439583 | -0.00039712 | 1.17684 | 1 | 0 | 5 | 0.114632 | 0.745929 | 36.4252 | -36.4252 | -34.2787 | 12 |
| PT-EN | PPL | família | 6 | 124.643 | 0.10155 | 237.599 | -81.929 | 525.748 | 2 | 0 | 4 | -27.2852 | 313.545 | 30.6542 | -30.6542 | -103.85 | 12 |
| PT-EN | S_seq | família | 6 | 0.526037 | 0.437426 | 1.81209 | -2.15036 | 3.32509 | 2 | 0 | 4 | -0.803114 | 1.85526 | 35.1455 | -35.1455 | -8.2936 | 12 |
| PT-EN | bits_per_target_byte | família | 6 | 0.138971 | 0.0956646 | 0.452786 | -0.53759 | 0.825186 | 2 | 0 | 4 | -0.185526 | 0.472778 | 35.1455 | -35.1455 | -8.95171 | 12 |
| PT-EN | p_EOS_after_reference | família | 6 | -0.0438614 | -0.000587015 | 0.0828928 | -0.19044 | 0.0143761 | 4 | 0 | 2 | -0.109695 | 0.00800894 | -4.66782 | 4.66782 | 4.53777 | 12 |
| concise-detailed | CE | família | 6 | -0.71583 | -0.0829832 | 4.66763 | -9.1766 | 5.26117 | 4 | 0 | 2 | -4.62577 | 2.55359 | 3553.26 | -3553.26 | 21.3813 | 12 |
| concise-detailed | H_pred_mean | família | 6 | 1.01788 | 0.0868708 | 2.22085 | -0.0587549 | 5.52814 | 3 | 0 | 3 | -0.00834715 | 2.87472 | 468.872 | -468.872 | -125.935 | 12 |
| concise-detailed | PPL | família | 6 | -192.199 | -0.0846595 | 502.449 | -1214.52 | 89.7115 | 4 | 0 | 2 | -611.949 | 40.1095 | 1448.44 | -1448.44 | 69.0264 | 12 |
| concise-detailed | S_seq | família | 6 | -0.787421 | -0.24895 | 4.6799 | -9.1766 | 5.26117 | 4 | 0 | 2 | -4.64688 | 2.39961 | 3553.26 | -3553.26 | 11.2498 | 12 |
| concise-detailed | bits_per_target_byte | família | 6 | -1.31958 | -0.0199621 | 3.88613 | -9.1766 | 1.31529 | 4 | 0 | 2 | -4.59171 | 0.634549 | 3553.26 | -3553.26 | 57.8326 | 12 |
| concise-detailed | p_EOS_after_reference | família | 6 | 0.0093979 | -0.0138908 | 0.085738 | -0.084214 | 0.163917 | 3 | 0 | 3 | -0.0460119 | 0.0773648 | 2.85522 | -2.85522 | -0.999824 | 12 |

Pares individuais de CE:

| family | language | contrast | id_a | id_b | value_a | value_b | diff | pct | R_MAT01 | style |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01 | EN | concise-detailed | F01_EN_concise | F01_EN_detailed | 7.65615 | 8.50972 | -0.853565 | -10.0305 | 10.0305 | ND |
| F01 | PT | concise-detailed | F01_PT_concise | F01_PT_detailed | 9.32211 | 9.06049 | 0.26162 | 2.88749 | -2.88749 | ND |
| F02 | EN | concise-detailed | F02_EN_concise | F02_EN_detailed | 0.00653411 | 0.0181294 | -0.0115953 | -63.9585 | 63.9585 | ND |
| F02 | PT | concise-detailed | F02_PT_concise | F02_PT_detailed | 0.023423 | 0.0343507 | -0.0109277 | -31.8121 | 31.8121 | ND |
| F04 | EN | concise-detailed | F04_EN_concise | F04_EN_detailed | 0.400214 | 0.486949 | -0.0867345 | -17.8118 | 17.8118 | ND |
| F04 | PT | concise-detailed | F04_PT_concise | F04_PT_detailed | 0.754459 | 0.502946 | 0.251513 | 50.008 | -50.008 | ND |
| F05 | EN | concise-detailed | F05_EN_concise | F05_EN_detailed | 0.515891 | 0.709028 | -0.193137 | -27.2397 | 27.2397 | ND |
| F05 | PT | concise-detailed | F05_PT_concise | F05_PT_detailed | 0.491253 | 0.607526 | -0.116273 | -19.1388 | 19.1388 | ND |
| F07 | EN | concise-detailed | F07_EN_concise | F07_EN_detailed | 0.764721 | 9.43231 | -8.66759 | -91.8925 | 91.8925 | ND |
| F07 | PT | concise-detailed | F07_PT_concise | F07_PT_detailed | 1.0809 | 10.7665 | -9.6856 | -89.9605 | 89.9605 | ND |
| F10 | EN | concise-detailed | F10_EN_concise | F10_EN_detailed | 7.43175 | 0.026907 | 7.40484 | 27520.1 | -27520.1 | ND |
| F10 | PT | concise-detailed | F10_PT_concise | F10_PT_detailed | 3.13771 | 0.0202199 | 3.11749 | 15418 | -15418 | ND |
| F01 | ND | PT-EN | F01_PT_concise | F01_EN_concise | 9.32211 | 7.65615 | 1.66596 | 21.7597 | -21.7597 | concise |
| F01 | ND | PT-EN | F01_PT_detailed | F01_EN_detailed | 9.06049 | 8.50972 | 0.550771 | 6.47226 | -6.47226 | detailed |
| F02 | ND | PT-EN | F02_PT_concise | F02_EN_concise | 0.023423 | 0.00653411 | 0.0168889 | 258.473 | -258.473 | concise |
| F02 | ND | PT-EN | F02_PT_detailed | F02_EN_detailed | 0.0343507 | 0.0181294 | 0.0162213 | 89.475 | -89.475 | detailed |
| F04 | ND | PT-EN | F04_PT_concise | F04_EN_concise | 0.754459 | 0.400214 | 0.354245 | 88.5138 | -88.5138 | concise |
| F04 | ND | PT-EN | F04_PT_detailed | F04_EN_detailed | 0.502946 | 0.486949 | 0.0159974 | 3.28523 | -3.28523 | detailed |
| F05 | ND | PT-EN | F05_PT_concise | F05_EN_concise | 0.491253 | 0.515891 | -0.0246379 | -4.7758 | 4.7758 | concise |
| F05 | ND | PT-EN | F05_PT_detailed | F05_EN_detailed | 0.607526 | 0.709028 | -0.101502 | -14.3156 | 14.3156 | detailed |
| F07 | ND | PT-EN | F07_PT_concise | F07_EN_concise | 1.0809 | 0.764721 | 0.316181 | 41.346 | -41.346 | concise |
| F07 | ND | PT-EN | F07_PT_detailed | F07_EN_detailed | 10.7665 | 9.43231 | 1.33419 | 14.1449 | -14.1449 | detailed |
| F10 | ND | PT-EN | F10_PT_concise | F10_EN_concise | 3.13771 | 7.43175 | -4.29403 | -57.7796 | 57.7796 | concise |
| F10 | ND | PT-EN | F10_PT_detailed | F10_EN_detailed | 0.0202199 | 0.026907 | -0.00668714 | -24.8528 | 24.8528 | detailed |

Recomputação independente a partir dos logits armazenados:

| run_id | logits_file | rows | head | CE_recomputed | abs_diff_CE | abs_diff_Hpred_mean | p_EOS_recomputed | abs_diff_p_EOS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01_EN_concise | True | 4 | 151936 | 7.65615 | 8.88178e-16 | 2.22045e-16 | 0.968787 | 0 |
| F01_EN_detailed | True | 4 | 151936 | 8.50972 | 0 | 2.22045e-16 | 0.98417 | 0 |
| F01_PT_concise | True | 4 | 151936 | 9.32211 | 0 | 8.88178e-16 | 0.803455 | 0 |
| F01_PT_detailed | True | 4 | 151936 | 9.06049 | 1.77636e-15 | 6.66134e-16 | 0.956501 | 0 |
| F02_EN_concise | True | 4 | 151936 | 0.00653411 | 1.419e-15 | 1.34615e-15 | 0.985365 | 0 |
| F02_EN_detailed | True | 4 | 151936 | 0.0181294 | 3.64292e-16 | 3.88578e-16 | 0.93767 | 0 |
| F02_PT_concise | True | 4 | 151936 | 0.023423 | 8.18789e-16 | 6.10623e-16 | 0.986083 | 0 |
| F02_PT_detailed | True | 4 | 151936 | 0.0343507 | 8.11851e-16 | 8.60423e-16 | 0.958092 | 0 |
| F04_EN_concise | True | 8 | 151936 | 0.400214 | 5.55112e-17 | 1.11022e-16 | 0.999279 | 0 |
| F04_EN_detailed | True | 8 | 151936 | 0.486949 | 1.66533e-16 | 1.66533e-16 | 0.999244 | 0 |
| F04_PT_concise | True | 8 | 151936 | 0.754459 | 0 | 3.60822e-16 | 0.999103 | 0 |
| F04_PT_detailed | True | 8 | 151936 | 0.502946 | 9.99201e-16 | 6.66134e-16 | 0.998911 | 0 |
| F05_EN_concise | True | 4 | 151936 | 0.515891 | 0 | 2.22045e-16 | 0.919352 | 1.11022e-16 |
| F05_EN_detailed | True | 4 | 151936 | 0.709028 | 5.55112e-16 | 8.88178e-16 | 0.993008 | 0 |
| F05_PT_concise | True | 4 | 151936 | 0.491253 | 7.21645e-16 | 0 | 0.974008 | 0 |
| F05_PT_detailed | True | 4 | 151936 | 0.607526 | 7.77156e-16 | 8.88178e-16 | 0.967104 | 0 |
| F07_EN_concise | True | 2 | 151936 | 0.764721 | 1.77636e-15 | 4.44089e-16 | 0.929982 | 0 |
| F07_EN_detailed | True | 2 | 151936 | 9.43231 | 0 | 4.44089e-16 | 0.916785 | 0 |
| F07_PT_concise | True | 2 | 151936 | 1.0809 | 1.55431e-15 | 4.44089e-16 | 0.890262 | 0 |
| F07_PT_detailed | True | 2 | 151936 | 10.7665 | 1.77636e-15 | 2.22045e-16 | 0.575625 | 0 |
| F10_EN_concise | True | 2 | 151936 | 7.43175 | 0 | 0 | 0.969105 | 0 |
| F10_EN_detailed | True | 2 | 151936 | 0.026907 | 1.04083e-16 | 1.11022e-16 | 0.996278 | 0 |
| F10_PT_concise | True | 2 | 151936 | 3.13771 | 4.44089e-16 | 1.77636e-15 | 0.967463 | 0 |
| F10_PT_detailed | True | 2 | 151936 | 0.0202199 | 2.45637e-15 | 2.13718e-15 | 0.996081 | 0 |

## 8. Manifesto de componentes de mistura (instrumentação, sem DOE)

| campo | valor |
| --- | --- |
| B_supplementary_tokens | 0 |
| m_code | ND |
| m_doc | ND |
| m_feedback | ND |
| composition | ND: B=0 implica proporções indefinidas (x_i=m_i/B não existe) |
| reserved_categories | ["C1 código", "C2 documentação", "C3 histórico/feedback"] |
| checks | {"all_mandatory": true, "none_eligible": true, "supplementary_sum_zero": true, "nonnegative_counts": true} |
| note | Instrumentação apenas; nenhum DOE de misturas executado. Contagem stand-alone não é consumo renderizado. |

## 9. Figuras

Figura 1 - Anatomia dos tokens: conteúdo cru e overhead do chat template por texto

![Figura 1](figures/F01_token_anatomy.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

Figura 2 - Tokens crus por família, idioma e estilo

![Figura 2](figures/F02_tokens_by_family.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

Figura 3 - Razões e densidades: tokens por byte e caracteres por token

![Figura 3](figures/F03_ratios.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

Figura 4 - H0 empírica em função do comprimento N

![Figura 4](figures/F04_empirical_entropy.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

Figura 5 - Matrizes de transição dos controles periódico e permutado

![Figura 5](figures/F05_transition_matrices.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

Figura 6 - H0 e Hcond dos controles sintéticos

![Figura 6](figures/F06_conditional_entropy.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

Figura 7 - Distribuição do próximo token na primeira posição-alvo

![Figura 7](figures/F07_next_token_distribution.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

Figura 8 - Entropia preditiva e surpresa por posição-alvo

![Figura 8](figures/F08_predictive_surprisal.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

Figura 9 - CE pareada: conciso versus detalhado e PT versus EN

![Figura 9](figures/F09_paired_CE_PPL.png)

Fonte: elaborada a partir de `local_v1/01_cuda` (PNG e SVG em `figures/`).

As Figuras 1 a 4 descrevem a tokenização dos 48 textos; a Figura 5 mostra contagens de transição dos controles; a Figura 6 compara H0 e Hcond dos controles (H0 é idêntica entre periódico e permutado, Hcond não); a Figura 7 mostra a distribuição top-5 do primeiro token-alvo com a massa restante; a Figura 8 traz H_pred e surpresa por posição (cor = idioma, traço = estilo); a Figura 9 mostra a CE pareada; a PPL = 2^CE é transformação monotônica da mesma grandeza e não é plotada em eixo separado.

## 10. Comparação descritiva com o Colab histórico (lado a lado, sem concatenação)

**Corpus local versus tabela do relatório histórico.**

Textos idênticos: 48/48; alvos idênticos: 48/48.

**IDs por texto.**

IDs idênticos: 48/48.

**Tokenização.**

chat_tokens idênticos: 48/48; máx. |ΔH0| = 0; máx. |ΔHcond| = 0; palavras idênticas: 48/48.

**Probes.**

prompt_tokens idênticos: 24/24; target_tokens idênticos: 24/24; |ΔCE| mediana 0.000773, máx. 0.0239 bits/token.

| sample_id | hist_prompt_tokens | local_prompt_tokens | hist_target_tokens | local_target_tokens | hist_CE | local_CE | diff_CE | hist_H_pred_mean | local_H_pred_mean | hist_concat_matches_joint | local_concat_matches_joint |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01_EN_concise | 44 | 44 | 3 | 3 | 7.65538 | 7.65615 | 0.000777255 | 1.11171 | 1.1104 | True | True |
| F01_EN_detailed | 60 | 60 | 3 | 3 | 8.49612 | 8.50972 | 0.0135971 | 0.996944 | 0.995083 | True | True |
| F01_PT_concise | 50 | 50 | 3 | 3 | 9.32283 | 9.32211 | -0.000715453 | 1.05559 | 1.05586 | True | True |
| F01_PT_detailed | 73 | 73 | 3 | 3 | 9.05941 | 9.06049 | 0.00107806 | 1.23557 | 1.23438 | True | True |
| F02_EN_concise | 48 | 48 | 3 | 3 | 0.00653981 | 0.00653411 | -5.70101e-06 | 0.0596725 | 0.0596417 | True | True |
| F02_EN_detailed | 59 | 59 | 3 | 3 | 0.0179398 | 0.0181294 | 0.000189565 | 0.125245 | 0.126026 | True | True |
| F02_PT_concise | 55 | 55 | 3 | 3 | 0.0232768 | 0.023423 | 0.00014623 | 0.16501 | 0.165747 | True | True |
| F02_PT_detailed | 73 | 73 | 3 | 3 | 0.0338772 | 0.0343507 | 0.000473497 | 0.214559 | 0.216872 | True | True |
| F04_EN_concise | 46 | 46 | 7 | 7 | 0.400865 | 0.400214 | -0.000650336 | 0.311289 | 0.313712 | True | True |
| F04_EN_detailed | 58 | 58 | 7 | 7 | 0.487255 | 0.486949 | -0.000305791 | 0.258617 | 0.257978 | True | True |
| F04_PT_concise | 53 | 53 | 7 | 7 | 0.755228 | 0.754459 | -0.000768749 | 0.20515 | 0.204423 | True | True |
| F04_PT_detailed | 69 | 69 | 7 | 7 | 0.505514 | 0.502946 | -0.00256839 | 0.364754 | 0.366472 | True | True |
| F05_EN_concise | 38 | 38 | 3 | 3 | 0.517457 | 0.515891 | -0.00156604 | 1.36547 | 1.36425 | True | True |
| F05_EN_detailed | 51 | 51 | 3 | 3 | 0.712474 | 0.709028 | -0.00344625 | 1.12718 | 1.1276 | True | True |
| F05_PT_concise | 41 | 41 | 3 | 3 | 0.493527 | 0.491253 | -0.00227386 | 1.74705 | 1.7444 | True | True |
| F05_PT_detailed | 61 | 61 | 3 | 3 | 0.610763 | 0.607526 | -0.00323704 | 1.57414 | 1.57037 | True | True |
| F07_EN_concise | 49 | 49 | 1 | 1 | 0.764856 | 0.764721 | -0.000135043 | 1.84967 | 1.84928 | True | True |
| F07_EN_detailed | 53 | 53 | 1 | 1 | 9.4221 | 9.43231 | 0.0102093 | 1.53475 | 1.53048 | True | True |
| F07_PT_concise | 54 | 54 | 1 | 1 | 1.08132 | 1.0809 | -0.000415796 | 2.58197 | 2.58178 | True | True |
| F07_PT_detailed | 64 | 64 | 1 | 1 | 10.768 | 10.7665 | -0.00147702 | 1.86467 | 1.86593 | True | True |
| F10_EN_concise | 37 | 37 | 1 | 1 | 7.437 | 7.43175 | -0.00525648 | 4.53505 | 4.53149 | True | True |
| F10_EN_detailed | 47 | 47 | 1 | 1 | 0.0265942 | 0.026907 | 0.000312819 | 0.225335 | 0.227779 | True | True |
| F10_PT_concise | 43 | 43 | 1 | 1 | 3.16159 | 3.13771 | -0.023882 | 6.93412 | 6.93277 | True | True |
| F10_PT_detailed | 59 | 59 | 1 | 1 | 0.0202236 | 0.0202199 | -3.73661e-06 | 0.180202 | 0.180188 | True | True |

**Posições-alvo.**

Posições locais/históricas: 72/72; IDs-alvo idênticos: 72/72; |ΔS| mediana 1.19e-05, máx. 0.0408 bits.

Diferenças numéricas pequenas em CE/surpresa são esperadas entre GPUs (Tesla T4 no Colab; GPU local) e entre kernels FP16; os números históricos não foram forçados e não entram em nenhuma estimativa.

## 11. Interpretação preliminar das hipóteses (descritiva)

| hipotese | evidencia | parecer |
| --- | --- | --- |
| H1 | 47/48 pares (estilo e idioma) com N diferente | diferença descritiva de comprimento; equivalência semântica das traduções pendente de revisão humana |
| H2 | H0 igual nos 3 pares: True; Hcond difere: True | compatível nos controles; não generaliza para linguagem |
| H3 | 48 textos com entropia empírica; 24 alvos com entropia preditiva | definições, suportes e unidades distintos; não converter uma na outra nem em utilidade |
| H4 | 12 pares família×idioma; concise−detailed negativo em 8, positivo em 4 | exploratório; heterogêneo entre famílias; não avalia qualidade funcional |

## 12. Decisões metodológicas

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
| D10 | Hashes de todos os `*.py` (incluindo testes e `fake_backend.py`, este só para testes) e `data/*.json` congelados. | Qualquer mudança de código exige novo protocolo e novo ID. |

## 13. Limitações e possíveis falhas

# Limitações conhecidas (Passo 01)

- **Corpus reconstruído.** `data/corpus_01.json` foi extraído do relatório Markdown histórico, não do JSON bruto do notebook; a seção 10 do relatório compara textos, alvos e IDs com as tabelas históricas.
- **Equivalência semântica pendente.** As traduções PT/EN e as variantes concise/detailed não tiveram revisão humana (`human_review_pending`); diferenças de comprimento não implicam equivalência de conteúdo.
- **Amostra pequena e não aleatória.** 12 famílias (tokenização) e 6 famílias (teacher forcing) escolhidas por desenho; intervalos bootstrap são descritivos, não inferência populacional; nenhum teste de hipótese.
- **Alvos curtos.** As referências têm de 1 a 7 tokens; a CE é dominada pela primeira posição, onde o modelo prefere aberturas como "Sure"/"```". Teacher forcing mede previsibilidade de uma continuação fixa, não qualidade nem sucesso funcional.
- **Suporte do Hcond plug-in.** Em textos curtos, muitos contextos ocorrem uma única vez; Hcond ≈ 0 reflete suporte, não previsibilidade. H0 cresce com N por construção.
- **Hardware diferente do Colab.** GPU local (RTX 5070 Laptop, FP16) versus Tesla T4: kernels diferentes geram diferenças numéricas pequenas em logits; reprodutibilidade bit a bit entre hardware não é prometida.
- **Controles sintéticos.** Sequências de símbolos não são linguagem; servem só para validar estimadores (H0 invariante à ordem; Hcond sensível).
- **Manifesto de misturas.** Apenas instrumentação: B = 0, proporções indefinidas; contagens stand-alone não equivalem a tokens renderizados.
- **Determinismo de GPU.** Não foi forçado `torch.use_deterministic_algorithms`; uma passagem por probe; repetição local pode diferir no último dígito.

## 14. Pendências e recomendação ao avaliador

- Revisão humana da equivalência semântica das 48 variantes (traduções e restrições de saída); o campo `semantic_review_status` permanece `human_review_pending`.
- Confirmar se as diferenças de CE se repetem entre famílias sem tratar tokens como réplicas.
- Não inferir ganho funcional, eficiência de agente ou composição ótima neste passo.
- O Passo 01-B só começa após decisão registrada em `decisions/01.md` com o hash deste relatório.

**Recomendação proposta:** **PASS COM RESSALVAS** (0 verificação(ões) em FALHA; estado COMPUTACIONAL_COMPLETO). A decisão é do avaliador humano.

**Perguntas ao avaliador:** (1) Quais resultados são reais, sintéticos ou incompletos? (2) As identidades matemáticas, o alinhamento causal e as unidades estão corretos? (3) Quais hipóteses são sustentadas, refutadas ou inconclusivas? (4) Há teto, confundimento (por exemplo, comprimento × idioma), dependência ou problema de medição? (5) É preciso repetir, ampliar ou alterar o desenho? (6) Avançar ao 01-B, complementar, corrigir ou interromper? (7) O que pode entrar no artigo?

## 15. Registros individuais

Evidência por posição-alvo:

| run_id | position | target_id | token_piece | p_target | surprisal | H_pred | rank | pmax | margin | top_ids | top_pieces | top_probs | remaining_mass | unmapped_mass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01_EN_concise | 1 | 21547 | DU | 1.22445e-07 | 22.9614 | 3.27113 | 5569 | 0.26664 | 0.0700321 | [39814, 1249, 95456, 73594, 54275] | ["Sure", "To", "Certainly", "```", "Ġ```"] | [0.2666404470725038, 0.1966083366015477, 0.15921828314432795, 0.12207689226749059, 0.06901601717900653] | 0.18644 | 1.19215e-07 |
| F01_EN_concise | 2 | 36435 | PLIC | 0.997201 | 0.00404323 | 0.0317981 | 1 | 0.997201 | 0.995503 | [36435, 76828, 2916, 18835, 2045] | ["PLIC", "PLICATE", "PL", "PLICATION", "PO"] | [0.9972013705630084, 0.0016988519952925991, 0.0009236498088389297, 0.00010282417647020903, 1.2280596605418046e-05] | 6.10229e-05 | 1.51885e-10 |
| F01_EN_concise | 3 | 28814 | ADO | 0.997883 | 0.00305783 | 0.0282801 | 1 | 0.997883 | 0.996732 | [28814, 9005, 43701, 89942, 2123] | ["ADO", "ATED", "Ãģ", "ADOS", "ado"] | [0.9978827186271602, 0.0011502861678181393, 0.00024111307925708087, 0.00019223210689417274, 9.97287032759447e-05] | 0.000433921 | 2.08037e-10 |
| F01_EN_detailed | 1 | 21547 | DU | 2.06987e-08 | 25.5259 | 2.95599 | 14129 | 0.388135 | 0.252947 | [73594, 1249, 54275, 8420, 95456] | ["```", "To", "Ġ```", "Here", "Certainly"] | [0.3881352982118837, 0.1351880112608401, 0.10947858787020323, 0.10611028582733972, 0.07763194350327708] | 0.183456 | 8.19679e-08 |
| F01_EN_detailed | 2 | 36435 | PLIC | 0.998988 | 0.00146131 | 0.0127005 | 1 | 0.998988 | 0.998311 | [36435, 76828, 2916, 18835, 2045] | ["PLIC", "PLICATE", "PL", "PLICATION", "PO"] | [0.9989876093107549, 0.0006769670861088984, 0.0003004023234742504, 2.4276229324021594e-05, 4.35248808200616e-06] | 6.39256e-06 | 3.99128e-12 |
| F01_EN_detailed | 3 | 28814 | ADO | 0.998746 | 0.00181004 | 0.0165571 | 1 | 0.998746 | 0.997863 | [28814, 9005, 2123, 89942, 43701] | ["ADO", "ATED", "ado", "ADOS", "Ãģ"] | [0.9987461647540344, 0.0008827181343601029, 0.00010298346444874292, 6.101568339778429e-05, 5.178333793367569e-05] | 0.000155335 | 3.59974e-11 |
| F01_PT_concise | 1 | 21547 | DU | 4.08131e-09 | 27.8683 | 2.69111 | 40128 | 0.65106 | 0.562949 | [30205, 5066, 32, 73594, 22989] | ["Para", "Cl", "A", "```", "ĠPara"] | [0.6510601583429347, 0.08811141093341497, 0.049813675116519025, 0.027942939253696047, 0.016685491127945682] | 0.166386 | 4.39455e-08 |
| F01_PT_concise | 2 | 36435 | PLIC | 0.938567 | 0.0914686 | 0.426717 | 1 | 0.938567 | 0.903841 | [36435, 76828, 2916, 7483, 2045] | ["PLIC", "PLICATE", "PL", "VID", "PO"] | [0.9385668223004401, 0.03472566554656218, 0.022072975995743805, 0.0020854383118423295, 0.001065137666007594] | 0.00148396 | 3.27167e-09 |
| F01_PT_concise | 3 | 28814 | ADO | 0.995475 | 0.00654351 | 0.0497436 | 1 | 0.995475 | 0.992049 | [28814, 9005, 89942, 2123, 934] | ["ADO", "ATED", "ADOS", "ado", "AR"] | [0.9954746561982026, 0.003425833037663226, 0.0003445450819265617, 0.00023313086396007756, 7.931878166576014e-05] | 0.000442516 | 2.00692e-10 |
| F01_PT_detailed | 1 | 21547 | DU | 6.58979e-09 | 27.1771 | 3.66756 | 38503 | 0.337634 | 0.119641 | [30205, 73594, 5066, 32, 2250] | ["Para", "```", "Cl", "A", "Ent"] | [0.33763429579620285, 0.2179930855523374, 0.1582460095569051, 0.0390840065877709, 0.024458146353907525] | 0.222584 | 7.6499e-08 |
| F01_PT_detailed | 2 | 36435 | PLIC | 0.997765 | 0.00322802 | 0.0253358 | 1 | 0.997765 | 0.996399 | [36435, 76828, 2916, 18835, 2045] | ["PLIC", "PLICATE", "PL", "PLICATION", "PO"] | [0.9977650055047267, 0.0013658374857342139, 0.0008284223112826171, 3.5834032206303314e-05, 2.0374735045390988e-06] | 2.86319e-06 | 1.26618e-12 |
| F01_PT_detailed | 3 | 28814 | ADO | 0.999222 | 0.00112319 | 0.0102327 | 1 | 0.999222 | 0.998615 | [28814, 9005, 2123, 89942, 46] | ["ADO", "ATED", "ado", "ADOS", "O"] | [0.9992217678733792, 0.0006069716123654113, 8.214467507605638e-05, 3.760857274170782e-05, 1.1559926705365539e-05] | 3.99473e-05 | 2.83785e-12 |
| F02_EN_concise | 1 | 5790 | CON | 0.987423 | 0.0182592 | 0.165659 | 1 | 0.987423 | 0.982991 | [5790, 1109, 787, 30197, 3418] | ["CON", "Con", "RE", ".CON", "ĠCON"] | [0.9874234267149609, 0.004431991143794035, 0.00122114195691665, 0.0004972556251473921, 0.0004354115736880924] | 0.00599077 | 1.7532e-08 |
| F02_EN_concise | 2 | 6126 | FL | 0.999852 | 0.000212873 | 0.00226775 | 1 | 0.999852 | 0.999733 | [6126, 79530, 1489, 3882, 12772] | ["FL", "FLICT", "fl", "Fl", "ĠFL"] | [0.9998524586291219, 0.00011959523573220608, 9.514938199894949e-06, 9.367422756123225e-06, 3.7847809260689144e-06] | 5.27899e-06 | 4.25171e-14 |
| F02_EN_concise | 3 | 89159 | ITO | 0.999217 | 0.00113023 | 0.0109979 | 1 | 0.999217 | 0.998935 | [89159, 59560, 6357, 952, 5991] | ["ITO", "ETO", "ito", "IT", "ITE"] | [0.9992168910332184, 0.00028226663607316407, 0.0002651649651235478, 0.00015346570812113726, 2.4664183787530177e-05] | 5.75475e-05 | 4.96858e-12 |
| F02_EN_detailed | 1 | 5790 | CON | 0.964002 | 0.0528915 | 0.363152 | 1 | 0.964002 | 0.941508 | [5790, 1109, 4307, 30197, 334] | ["CON", "Con", "_CON", ".CON", "**"] | [0.9640022892981605, 0.02249473247092262, 0.0009140739245000229, 0.0008388013834782027, 0.0007941611881428858] | 0.0109559 | 3.55451e-08 |
| F02_EN_detailed | 2 | 6126 | FL | 0.999797 | 0.000293604 | 0.00305329 | 1 | 0.999797 | 0.999636 | [6126, 79530, 1489, 3882, 12772] | ["FL", "FLICT", "fl", "Fl", "ĠFL"] | [0.9997965100574528, 0.00016092397481062403, 1.749967041484763e-05, 1.184086929936096e-05, 4.424609594406353e-06] | 8.80082e-06 | 6.97252e-14 |
| F02_EN_detailed | 3 | 89159 | ITO | 0.999166 | 0.00120305 | 0.0118732 | 1 | 0.999166 | 0.99881 | [89159, 6357, 59560, 952, 5991] | ["ITO", "ito", "ETO", "IT", "ITE"] | [0.999166455620425, 0.00035680045145488704, 0.00019398904065400305, 0.00013542617609667385, 3.5328028804300285e-05] | 0.000112001 | 7.40264e-12 |
| F02_PT_concise | 1 | 5790 | CON | 0.953444 | 0.0687805 | 0.482844 | 1 | 0.953444 | 0.935143 | [5790, 787, 1109, 38064, 38634] | ["CON", "RE", "Con", "RET", "CONF"] | [0.9534436112597342, 0.018300992339921288, 0.009568895486089364, 0.0015620792472450286, 0.0014446871379642265] | 0.0156797 | 4.18772e-08 |
| F02_PT_concise | 2 | 6126 | FL | 0.999678 | 0.000464148 | 0.00439447 | 1 | 0.999678 | 0.999382 | [6126, 79530, 1489, 3882, 12772] | ["FL", "FLICT", "fl", "Fl", "ĠFL"] | [0.9996783285528898, 0.00029594950092012856, 8.010985880919956e-06, 7.644136128558878e-06, 5.253732806777245e-06] | 4.81309e-06 | 4.75771e-14 |
| F02_PT_concise | 3 | 89159 | ITO | 0.99929 | 0.00102438 | 0.0100028 | 1 | 0.99929 | 0.998939 | [89159, 952, 6357, 59560, 5991] | ["ITO", "IT", "ito", "ETO", "ITE"] | [0.999290204120139, 0.00035131227842648884, 0.00016594816989591205, 8.744854034885325e-05, 6.010244422768657e-05] | 4.49844e-05 | 3.08626e-12 |
| F02_PT_detailed | 1 | 5790 | CON | 0.931776 | 0.101945 | 0.63968 | 1 | 0.931776 | 0.890515 | [5790, 1109, 50799, 50, 787] | ["CON", "Con", "NÃ£o", "S", "RE"] | [0.9317758043558307, 0.041260463139441254, 0.0014008682633367578, 0.001188901453549285, 0.0011256292723556766] | 0.0232483 | 7.09897e-08 |
| F02_PT_detailed | 2 | 6126 | FL | 0.999813 | 0.000270163 | 0.00280076 | 1 | 0.999813 | 0.999657 | [6126, 79530, 3882, 1489, 12772] | ["FL", "FLICT", "Fl", "fl", "ĠFL"] | [0.999812754467973, 0.00015597539881341847, 9.22182811380533e-06, 8.799529858615117e-06, 6.143061877017223e-06] | 7.10571e-06 | 7.51686e-14 |
| F02_PT_detailed | 3 | 89159 | ITO | 0.99942 | 0.000836626 | 0.00813628 | 1 | 0.99942 | 0.99911 | [89159, 952, 6357, 5991, 59560] | ["ITO", "IT", "ito", "ITE", "ETO"] | [0.9994202633080597, 0.0003100723487022252, 0.0001766738987145056, 5.2224704705926615e-05, 1.1472245151260792e-05] | 2.92935e-05 | 1.16589e-12 |
| F04_EN_concise | 1 | 58 | [ | 0.197845 | 2.33756 | 1.30127 | 2 | 0.723687 | 0.525842 | [73594, 58, 13874, 63, 1183] | ["```", "[", "``", "`", "[\""] | [0.7236865889150265, 0.19784490396249876, 0.0236292041366853, 0.02202484006827643, 0.021683376572832102] | 0.0111311 | 2.07644e-08 |
| F04_EN_concise | 2 | 16 | 1 | 0.997609 | 0.00345296 | 0.027603 | 1 | 0.997609 | 0.995772 | [16, 18, 17, 15, 220] | ["1", "3", "2", "0", "Ġ"] | [0.9976094498895498, 0.0018376486870338282, 0.00033466068768032764, 0.00011565563891337222, 2.64182390820077e-05] | 7.61669e-05 | 1.72575e-09 |
| F04_EN_concise | 3 | 11 | , | 0.99989 | 0.000159213 | 0.00217777 | 1 | 0.99989 | 0.999849 | [11, 13, 1154, 220, 1335] | [",", ".", "Ġ,", "Ġ", ",\""] | [0.9998896481290481, 4.037507745794872e-05, 1.2313702910048672e-05, 1.212279664128604e-05, 7.016136426984918e-06] | 3.85242e-05 | 9.62984e-10 |
| F04_EN_concise | 4 | 17 | 2 | 0.727294 | 0.45939 | 0.854559 | 1 | 0.727294 | 0.455524 | [17, 220, 18, 16, 330] | ["2", "Ġ", "3", "1", "Ġ\""] | [0.7272939438179012, 0.27176989124810214, 0.000920770665401878, 3.6188217852429796e-06, 1.2027204097942147e-06] | 1.05727e-05 | 2.97664e-10 |
| F04_EN_concise | 5 | 11 | , | 0.999969 | 4.43942e-05 | 0.000665942 | 1 | 0.999969 | 0.99996 | [11, 1154, 13, 345, 18] | [",", "Ġ,", ".", ",Ċ", "3"] | [0.9999692287446247, 8.939501135546467e-06, 4.029348846027061e-06, 3.3666469752806313e-06, 2.5612099568711783e-06] | 1.18745e-05 | 3.44801e-10 |
| F04_EN_concise | 6 | 18 | 3 | 0.999986 | 2.08292e-05 | 0.000312341 | 1 | 0.999986 | 0.999981 | [18, 220, 19, 17, 20] | ["3", "Ġ", "4", "2", "5"] | [0.9999855623723459, 4.495136885212333e-06, 3.998057508262048e-06, 1.6153612570443189e-06, 8.646405740197737e-07] | 3.46443e-06 | 1.83432e-10 |
| F04_EN_concise | 7 | 60 | ] | 0.999394 | 0.000874725 | 0.00939217 | 1 | 0.999394 | 0.999124 | [60, 2533, 921, 19177, 36818] | ["]", "]ĊĊ", "]Ċ", "]\"", "]čĊčĊ"] | [0.9993938706550894, 0.00026938841089631525, 0.00011954038270225653, 4.6086923047492586e-05, 1.8047898381618763e-05] | 0.000153066 | 4.91367e-09 |
| F04_EN_detailed | 1 | 58 | [ | 0.105036 | 3.25105 | 1.23168 | 2 | 0.80075 | 0.695715 | [73594, 58, 13874, 63, 1183] | ["```", "[", "``", "`", "[\""] | [0.8007501061439226, 0.10503555596194074, 0.05000442097627604, 0.012842197404542325, 0.005437728513727675] | 0.02593 | 9.35714e-08 |
| F04_EN_detailed | 2 | 16 | 1 | 0.994289 | 0.00826343 | 0.059329 | 1 | 0.994289 | 0.990257 | [16, 18, 17, 15, 220] | ["1", "3", "2", "0", "Ġ"] | [0.9942885971162291, 0.0040318083752800184, 0.0011461431275767275, 0.00033879926137333474, 4.478934528384206e-05] | 0.000149863 | 4.46129e-09 |
| F04_EN_detailed | 3 | 11 | , | 0.999651 | 0.000503506 | 0.00649594 | 1 | 0.999651 | 0.999595 | [11, 220, 13, 1335, 1154] | [",", "Ġ", ".", ",\"", "Ġ,"] | [0.9996510570003754, 5.604186799009619e-05, 5.023560579533407e-05, 3.943037877351003e-05, 3.9123529131472576e-05] | 0.000164112 | 3.50222e-09 |
| F04_EN_detailed | 4 | 17 | 2 | 0.903991 | 0.14562 | 0.479038 | 1 | 0.903991 | 0.811642 | [17, 220, 18, 16, 15] | ["2", "Ġ", "3", "1", "0"] | [0.9039905599064795, 0.09234844955912291, 0.003637126394316303, 7.187811158030322e-06, 1.707254793758835e-06] | 1.49691e-05 | 5.3881e-10 |
| F04_EN_detailed | 5 | 11 | , | 0.999912 | 0.000127169 | 0.00180989 | 1 | 0.999912 | 0.999896 | [11, 1154, 18, 13, 3837] | [",", "Ġ,", "3", ".", "ï¼Į"] | [0.9999118572820234, 1.5935469507664835e-05, 1.4623208814008394e-05, 1.0952277345118493e-05, 7.645921828362945e-06] | 3.89858e-05 | 1.17726e-09 |
| F04_EN_detailed | 6 | 18 | 3 | 0.999965 | 5.04582e-05 | 0.000704295 | 1 | 0.999965 | 0.999954 | [18, 19, 220, 17, 20] | ["3", "4", "Ġ", "2", "5"] | [0.9999650256251126, 1.1212599293774537e-05, 9.51600942595531e-06, 4.06093435151575e-06, 2.621936279976551e-06] | 7.5629e-06 | 3.79987e-10 |
| F04_EN_detailed | 7 | 60 | ] | 0.997905 | 0.00302576 | 0.026789 | 1 | 0.997905 | 0.996539 | [60, 2533, 921, 151645, 936] | ["]", "]ĊĊ", "]Ċ", "<|im_end|>", "]."] | [0.997904897366243, 0.0013660289832785788, 0.0002818960137966094, 9.666252200015189e-05, 3.967021909827197e-05] | 0.000310845 | 2.3623e-08 |
| F04_PT_concise | 1 | 58 | [ | 0.0338983 | 4.88265 | 0.566037 | 2 | 0.930632 | 0.896733 | [73594, 58, 63, 13874, 4913] | ["```", "[", "`", "``", "{\""] | [0.9306315593924177, 0.03389825207293593, 0.010919508408717743, 0.007803820736576946, 0.003056020110020615] | 0.0136908 | 1.93653e-08 |
| F04_PT_concise | 2 | 16 | 1 | 0.996033 | 0.00573453 | 0.0430925 | 1 | 0.996033 | 0.993032 | [16, 18, 17, 15, 220] | ["1", "3", "2", "0", "Ġ"] | [0.9960330150010288, 0.003001442194418606, 0.0005864196641021935, 0.0002090943705129007, 4.3149062191513986e-05] | 0.00012688 | 3.40657e-09 |
| F04_PT_concise | 3 | 11 | , | 0.99986 | 0.000202139 | 0.00271496 | 1 | 0.99986 | 0.999819 | [11, 13, 1154, 1335, 220] | [",", ".", "Ġ,", ",\"", "Ġ"] | [0.9998598975770976, 4.069053237974485e-05, 2.8853908077146216e-05, 1.3313891258982778e-05, 8.663514275357529e-06] | 4.85806e-05 | 1.10643e-09 |
| F04_PT_concise | 4 | 17 | 2 | 0.762732 | 0.390751 | 0.799931 | 1 | 0.762732 | 0.526449 | [17, 220, 18, 16, 330] | ["2", "Ġ", "3", "1", "Ġ\""] | [0.762732380559903, 0.23628346885267465, 0.000965636531888324, 6.355686998535471e-06, 1.474637950572764e-06] | 1.06837e-05 | 3.24603e-10 |
| F04_PT_concise | 5 | 11 | , | 0.999939 | 8.78253e-05 | 0.00120497 | 1 | 0.999939 | 0.999911 | [11, 1154, 13, 345, 18] | [",", "Ġ,", ".", ",Ċ", "3"] | [0.9999391260153093, 2.7968382679072852e-05, 8.732154937083817e-06, 3.814795969299962e-06, 2.40596165967101e-06] | 1.79527e-05 | 5.79663e-10 |
| F04_PT_concise | 6 | 18 | 3 | 0.999941 | 8.49556e-05 | 0.00109058 | 1 | 0.999941 | 0.99991 | [18, 220, 19, 17, 20] | ["3", "Ġ", "4", "2", "5"] | [0.9999411150101176, 3.1445760451338335e-05, 1.2314336727874846e-05, 3.935898421221923e-06, 2.834921284655423e-06] | 8.35407e-06 | 4.34796e-10 |
| F04_PT_concise | 7 | 60 | ] | 0.998817 | 0.00170795 | 0.0168903 | 1 | 0.998817 | 0.998224 | [60, 2533, 19177, 921, 36818] | ["]", "]ĊĊ", "]\"", "]Ċ", "]čĊčĊ"] | [0.9988168428892655, 0.0005926708585919918, 0.00016848162617426793, 0.00012618690746243614, 3.190504667865333e-05] | 0.000263913 | 6.45745e-09 |
| F04_PT_detailed | 1 | 58 | [ | 0.111924 | 3.15941 | 1.49651 | 2 | 0.770857 | 0.658934 | [73594, 58, 13874, 4913, 63] | ["```", "[", "``", "{\"", "`"] | [0.7708574122057997, 0.11192353530975711, 0.03577291052355943, 0.016635948358710406, 0.01236278706970567] | 0.0524474 | 9.60754e-08 |
| F04_PT_detailed | 2 | 16 | 1 | 0.960225 | 0.0585555 | 0.290592 | 1 | 0.960225 | 0.933824 | [16, 18, 17, 15, 4913] | ["1", "3", "2", "0", "{\""] | [0.9602250557260348, 0.026401417186933052, 0.012182252628311263, 0.0004103910431835194, 0.00014072364027472217] | 0.00064016 | 1.68025e-08 |
| F04_PT_detailed | 3 | 11 | , | 0.999378 | 0.000897529 | 0.0109259 | 1 | 0.999378 | 0.999233 | [11, 1335, 1154, 220, 17259] | [",", ",\"", "Ġ,", "Ġ", ",["] | [0.9993780739819241, 0.00014532185009769757, 7.778518107831615e-05, 6.299235932431296e-05, 4.466827144318842e-05] | 0.000291158 | 4.2544e-09 |
| F04_PT_detailed | 4 | 17 | 2 | 0.814455 | 0.296093 | 0.71957 | 1 | 0.814455 | 0.632726 | [17, 220, 18, 16, 330] | ["2", "Ġ", "3", "1", "Ġ\""] | [0.8144551212031382, 0.18172950162776505, 0.0037716754784017014, 1.1454694038616221e-05, 3.359651020700392e-06] | 2.88873e-05 | 1.19527e-09 |
| F04_PT_detailed | 5 | 11 | , | 0.999915 | 0.000122566 | 0.00178483 | 1 | 0.999915 | 0.999892 | [11, 1154, 13, 18, 60] | [",", "Ġ,", ".", "3", "]"] | [0.9999150472897248, 2.264894113082491e-05, 9.515533815010464e-06, 8.731944665121226e-06, 5.954668904285327e-06] | 3.81016e-05 | 1.34974e-09 |
| F04_PT_detailed | 6 | 18 | 3 | 0.999948 | 7.50612e-05 | 0.00100711 | 1 | 0.999948 | 0.999932 | [18, 19, 220, 17, 20] | ["3", "4", "Ġ", "2", "5"] | [0.9999479728870936, 1.6313957495878236e-05, 1.5325544777811837e-05, 4.936756464888798e-06, 4.425279894694946e-06] | 1.10256e-05 | 4.94168e-10 |
| F04_PT_detailed | 7 | 60 | ] | 0.99622 | 0.00546435 | 0.0449118 | 1 | 0.99622 | 0.993807 | [60, 2533, 921, 19177, 936] | ["]", "]ĊĊ", "]Ċ", "]\"", "]."] | [0.9962195633573837, 0.002412178252332587, 0.0006243573978727369, 0.00011020562703185082, 9.353030088310362e-05] | 0.000540165 | 3.03293e-08 |
| F05_EN_concise | 1 | 73956 | ZERO | 0.342322 | 1.54657 | 4.08105 | 1 | 0.342322 | 0.148791 | [73956, 54593, 95456, 39814, 40] | ["ZERO", "ĠZERO", "Certainly", "Sure", "I"] | [0.3423222582791589, 0.19353145725878157, 0.10198391135908409, 0.052908556219744884, 0.028991496680317863] | 0.280262 | 6.54486e-07 |
| F05_EN_concise | 2 | 35303 | _DIV | 0.999378 | 0.000897037 | 0.00946224 | 1 | 0.999378 | 0.999129 | [35303, 75738, 46260, 16237, 38827] | ["_DIV", "\\_", "ĠDIV", "_div", "DIV"] | [0.999378414573857, 0.0002491396989931882, 0.00015111086599094533, 3.451697663118834e-05, 3.3981840509603844e-05] | 0.000152836 | 6.12725e-11 |
| F05_EN_concise | 3 | 24211 | ISION | 0.99986 | 0.000202712 | 0.00222959 | 1 | 0.99986 | 0.999769 | [24211, 51976, 1816, 7092, 12146] | ["ISION", "ISON", "ision", "ITION", "IDE"] | [0.9998595009276335, 9.027585597874097e-05, 3.0238624042044853e-05, 1.095170387325706e-05, 3.611488625642806e-06] | 5.4214e-06 | 2.22221e-13 |
| F05_EN_detailed | 1 | 73956 | ZERO | 0.228975 | 2.12674 | 3.37865 | 2 | 0.280546 | 0.051571 | [95456, 73956, 73594, 54275, 8420] | ["Certainly", "ZERO", "```", "Ġ```", "Here"] | [0.28054596775874285, 0.22897494554401815, 0.1649244663621245, 0.0578939326807634, 0.043360552077457065] | 0.2243 | 4.07569e-07 |
| F05_EN_detailed | 2 | 35303 | _DIV | 0.999832 | 0.000241707 | 0.00290011 | 1 | 0.999832 | 0.999773 | [35303, 75738, 46260, 38827, 16237] | ["_DIV", "\\_", "ĠDIV", "DIV", "_div"] | [0.999832475515013, 5.920275153522936e-05, 2.6271061743156543e-05, 1.56871674685823e-05, 1.4736730038528818e-05] | 5.16268e-05 | 1.26706e-11 |
| F05_EN_detailed | 3 | 24211 | ISION | 0.999928 | 0.000103216 | 0.00123248 | 1 | 0.999928 | 0.999896 | [24211, 51976, 1816, 7092, 1637] | ["ISION", "ISON", "ision", "ITION", "IS"] | [0.9999284587796297, 3.2191067723761295e-05, 2.4681747779724724e-05, 7.4108045835144375e-06, 2.3686354129177934e-06] | 4.88896e-06 | 6.74331e-14 |
| F05_PT_concise | 1 | 73956 | ZERO | 0.360226 | 1.47302 | 5.22474 | 1 | 0.360226 | 0.302333 | [73956, 17999, 30205, 515, 73594] | ["ZERO", "Zero", "Para", "{Ċ", "```"] | [0.36022624401627884, 0.057893625854813884, 0.05524248370778955, 0.051090945496264695, 0.04688368699382495] | 0.428663 | 6.68877e-07 |
| F05_PT_concise | 2 | 35303 | _DIV | 0.999557 | 0.00063969 | 0.0073537 | 1 | 0.999557 | 0.999437 | [35303, 75738, 46260, 14489, 16237] | ["_DIV", "\\_", "ĠDIV", "ĠDivision", "_div"] | [0.99955669889272, 0.00011955985905728787, 8.089824728048696e-05, 4.1969457802494967e-05, 2.7097518585158466e-05] | 0.000173776 | 1.35798e-10 |
| F05_PT_concise | 3 | 24211 | ISION | 0.999934 | 9.45108e-05 | 0.00111808 | 1 | 0.999934 | 0.999893 | [24211, 51976, 1816, 7092, 12146] | ["ISION", "ISON", "ision", "ITION", "IDE"] | [0.9999344922532075, 4.1985320616999264e-05, 1.3419314477318303e-05, 3.668636430015904e-06, 2.443838717849144e-06] | 3.99064e-06 | 8.72655e-14 |
| F05_PT_detailed | 1 | 73956 | ZERO | 0.282807 | 1.82211 | 4.70569 | 1 | 0.282807 | 0.157312 | [73956, 17999, 46, 73594, 30205] | ["ZERO", "Zero", "O", "```", "Para"] | [0.2828067343033053, 0.12549472761990635, 0.09850194032279351, 0.06116124557471992, 0.05355457603223518] | 0.378481 | 2.12569e-07 |
| F05_PT_detailed | 2 | 35303 | _DIV | 0.999761 | 0.000345482 | 0.0040093 | 1 | 0.999761 | 0.999655 | [35303, 75738, 46260, 14489, 8765] | ["_DIV", "\\_", "ĠDIV", "ĠDivision", "ĠDiv"] | [0.9997605590117404, 0.00010553272435780199, 3.5626280731675754e-05, 1.4507214658021185e-05, 1.3522210939936229e-05] | 7.02526e-05 | 2.6883e-11 |
| F05_PT_detailed | 3 | 24211 | ISION | 0.999916 | 0.000120939 | 0.00142776 | 1 | 0.999916 | 0.999873 | [24211, 51976, 1816, 7092, 51860] | ["ISION", "ISON", "ision", "ITION", "INATION"] | [0.9999161753174168, 4.331728425189542e-05, 1.8630531803822383e-05, 1.3006207321470515e-05, 2.9477781873856055e-06] | 5.92288e-06 | 8.82379e-14 |
| F07_EN_concise | 1 | 19 | 4 | 0.588567 | 0.764721 | 1.84928 | 1 | 0.588567 | 0.365172 | [19, 20, 21, 18, 22] | ["4", "5", "6", "3", "7"] | [0.5885673521120072, 0.22339496922399985, 0.07366784198287121, 0.0620345425150353, 0.0216067089767897] | 0.0307286 | 5.54801e-08 |
| F07_EN_detailed | 1 | 19 | 4 | 0.00144741 | 9.43231 | 1.53048 | 12 | 0.682678 | 0.450409 | [1249, 785, 39814, 73594, 10061] | ["To", "The", "Sure", "```", "Let"] | [0.6826780209007319, 0.23226949863279853, 0.015200614117934795, 0.014848492271149096, 0.011121006858268067] | 0.0438824 | 1.17421e-08 |
| F07_PT_concise | 1 | 19 | 4 | 0.472733 | 1.0809 | 2.58178 | 1 | 0.472733 | 0.269413 | [19, 20, 21, 22, 18] | ["4", "5", "6", "7", "3"] | [0.47273326636310226, 0.2033200443150413, 0.10714213425894792, 0.06810368413125048, 0.04130697246498816] | 0.107394 | 6.89348e-08 |
| F07_PT_detailed | 1 | 19 | 4 | 0.000574062 | 10.7665 | 1.86593 | 26 | 0.513812 | 0.119859 | [30205, 32, 46, 16, 50] | ["Para", "A", "O", "1", "S"] | [0.5138121363267518, 0.3939534303056866, 0.010831761578913966, 0.010175498320512899, 0.006367664138735344] | 0.0648595 | 1.14805e-08 |
| F10_EN_concise | 1 | 36973 | FAIL | 0.00579191 | 7.43175 | 4.53149 | 21 | 0.212305 | 0.0249465 | [95456, 39814, 2679, 1249, 9454] | ["Certainly", "Sure", "If", "To", "Yes"] | [0.21230513064166578, 0.18735862019408792, 0.10928531545777966, 0.10186511491649361, 0.05941739540064812] | 0.329768 | 2.91569e-07 |
| F10_EN_detailed | 1 | 36973 | FAIL | 0.981522 | 0.026907 | 0.227779 | 1 | 0.981522 | 0.977898 | [36973, 33107, 73594, 19524, 36917] | ["FAIL", "ĠFAIL", "```", "Fail", "FAILED"] | [0.9815223287160849, 0.0036238690848587403, 0.0024520324768745523, 0.002376591368602164, 0.0014641754672573817] | 0.008561 | 5.03323e-08 |
| F10_PT_concise | 1 | 36973 | FAIL | 0.11362 | 3.13771 | 6.93277 | 1 | 0.11362 | 0.0285225 | [36973, 2250, 3925, 14027, 5066] | ["FAIL", "Ent", "OK", "Sim", "Cl"] | [0.1136198978929151, 0.08509737154646752, 0.07054819889263786, 0.05494299254186358, 0.04245665395188457] | 0.633335 | 9.60331e-07 |
| F10_PT_detailed | 1 | 36973 | FAIL | 0.986082 | 0.0202199 | 0.180188 | 1 | 0.986082 | 0.982844 | [36973, 33107, 19524, 3627, 73594] | ["FAIL", "ĠFAIL", "Fail", "FA", "```"] | [0.986082414313237, 0.0032381103540549934, 0.001565847851757914, 0.0011819639691962858, 0.0010349622323886892] | 0.0068967 | 3.64605e-08 |

IDs e pieces por texto:

| id | raw_ids | pieces | roundtrip_exact |
| --- | --- | --- | --- |
| F01_PT_concise | [87824, 77986, 469, 11013, 384, 16737, 6654, 2388, 25541, 26, 511, 26330, 5249, 11, 2112, 16907, 46667, 47055, 36435, 28814, 13] | ["Normalize", "ĠSKU", "Ġcom", "Ġtrim", "Ġe", "Ġmai", "Ãº", "sc", "ulas", ";", "Ġse", "Ġrepet", "ido", ",", "Ġret", "orne", "Ġapenas", "ĠDU", "PLIC", "ADO", "."] | True |
| F01_PT_detailed | [98312, 18862, 22189, 4443, 77986, 11, 1299, 12660, 2643, 35611, 47919, 6616, 5876, 13596, 384, 5508, 64, 297, 14116, 3348, 16737, 6654, 2388, 25541, 13, 1345, 297, 77986, 4622, 25846, 32092, 3000, 404, 11, 96945, 6586, 1757, 6817, 297, 44059, 47055, 36435, 28814, 13] | ["Ao", "Ġcada", "strar", "Ġum", "ĠSKU", ",", "Ġrem", "ova", "Ġos", "Ġespa", "Ã§os", "Ġdas", "Ġextrem", "idades", "Ġe", "Ġconvert", "a", "Ġo", "Ġvalor", "Ġpara", "Ġmai", "Ãº", "sc", "ulas", ".", "ĠSe", "Ġo", "ĠSKU", "Ġnormal", "izado", "ĠjÃ¡", "Ġexist", "ir", ",", "Ġescre", "va", "Ġsom", "ente", "Ġo", "ĠcÃ³digo", "ĠDU", "PLIC", "ADO", "."] | True |
| F01_EN_concise | [25656, 323, 39482, 279, 77986, 26, 421, 54903, 11, 470, 1172, 47055, 36435, 28814, 13] | ["Trim", "Ġand", "Ġuppercase", "Ġthe", "ĠSKU", ";", "Ġif", "Ġduplicated", ",", "Ġreturn", "Ġonly", "ĠDU", "PLIC", "ADO", "."] | True |
| F01_EN_detailed | [4498, 38729, 264, 77986, 11, 4057, 6388, 323, 27748, 12621, 323, 5508, 432, 311, 39482, 13, 1416, 279, 29410, 77986, 2669, 6724, 11, 3270, 1172, 279, 2038, 47055, 36435, 28814, 13] | ["When", "Ġregistering", "Ġa", "ĠSKU", ",", "Ġremove", "Ġleading", "Ġand", "Ġtrailing", "Ġspaces", "Ġand", "Ġconvert", "Ġit", "Ġto", "Ġuppercase", ".", "ĠIf", "Ġthe", "Ġnormalized", "ĠSKU", "Ġalready", "Ġexists", ",", "Ġwrite", "Ġonly", "Ġthe", "Ġcode", "ĠDU", "PLIC", "ADO", "."] | True |
| F02_PT_concise | [17245, 2982, 220, 20, 11, 822, 91716, 220, 21, 25, 312, 3756, 632, 5234, 11596, 277, 297, 73851, 13, 10392, 16907, 46667, 3418, 6126, 89159, 13] | ["Sal", "do", "Ġ", "5", ",", "Ġsa", "ÃŃda", "Ġ", "6", ":", "Ġre", "je", "ite", "Ġsem", "Ġalter", "ar", "Ġo", "Ġsaldo", ".", "ĠRet", "orne", "Ġapenas", "ĠCON", "FL", "ITO", "."] | True |
| F02_PT_detailed | [15220, 307, 485, 4443, 37793, 591, 6871, 7305, 73851, 40875, 3958, 70327, 94431, 13, 85768, 29744, 6255, 5903, 409, 81679, 2584, 409, 86412, 94431, 36144, 1420, 312, 3756, 275, 2584, 5234, 56206, 297, 73851, 13, 9236, 837, 6586, 1757, 6817, 3418, 6126, 89159, 13] | ["Cons", "id", "ere", "Ġum", "Ġesto", "que", "Ġcu", "jo", "Ġsaldo", "Ġatual", "ĠÃ©", "Ġcinco", "Ġunidades", ".", "ĠUma", "Ġsolic", "ita", "Ã§Ã£o", "Ġde", "Ġretir", "ada", "Ġde", "Ġseis", "Ġunidades", "Ġdeve", "Ġser", "Ġre", "je", "it", "ada", "Ġsem", "Ġmodificar", "Ġo", "Ġsaldo", ".", "ĠEs", "cre", "va", "Ġsom", "ente", "ĠCON", "FL", "ITO", "."] | True |
| F02_EN_concise | [21190, 220, 20, 11, 29736, 220, 21, 25, 7850, 2041, 10018, 8172, 13, 3411, 1172, 3418, 6126, 89159, 13] | ["Balance", "Ġ", "5", ",", "Ġwithdrawal", "Ġ", "6", ":", "Ġreject", "Ġwithout", "Ġchanging", "Ġbalance", ".", "ĠReturn", "Ġonly", "ĠCON", "FL", "ITO", "."] | True |
| F02_EN_detailed | [37175, 15444, 448, 264, 1482, 8172, 315, 4236, 8153, 13, 362, 1681, 311, 14798, 4743, 8153, 1969, 387, 17551, 2041, 46041, 279, 8172, 13, 9645, 1172, 3418, 6126, 89159, 13] | ["Consider", "Ġinventory", "Ġwith", "Ġa", "Ġcurrent", "Ġbalance", "Ġof", "Ġfive", "Ġunits", ".", "ĠA", "Ġrequest", "Ġto", "Ġwithdraw", "Ġsix", "Ġunits", "Ġmust", "Ġbe", "Ġrejected", "Ġwithout", "Ġmodifying", "Ġthe", "Ġbalance", ".", "ĠWrite", "Ġonly", "ĠCON", "FL", "ITO", "."] | True |
| F03_PT_concise | [764, 1021, 28287, 8832, 70224, 7523, 220, 16, 23, 320, 98361, 568, 22989, 220, 16, 22, 11, 2112, 16907, 1757, 6817, 32269, 46, 13] | ["Id", "ade", "Ġinte", "ira", "ĠmÃŃn", "ima", "Ġ", "1", "8", "Ġ(", "inclusive", ").", "ĠPara", "Ġ", "1", "7", ",", "Ġret", "orne", "Ġsom", "ente", "ĠINVALID", "O", "."] | True |
| F03_PT_detailed | [32, 65965, 36144, 1420, 4443, 30211, 28287, 8698, 409, 27525, 31795, 409, 12738, 6357, 37001, 11, 18409, 84, 34999, 297, 69980, 13, 22989, 10608, 42563, 409, 70768, 433, 7714, 37001, 11, 96945, 6586, 18034, 56158, 32269, 46, 13] | ["A", "Ġidade", "Ġdeve", "Ġser", "Ġum", "ĠnÃºmero", "Ġinte", "iro", "Ġde", "Ġpelo", "Ġmenos", "Ġde", "zo", "ito", "Ġanos", ",", "Ġincl", "u", "indo", "Ġo", "Ġlimite", ".", "ĠPara", "Ġuma", "Ġentrada", "Ġde", "Ġdez", "ess", "ete", "Ġanos", ",", "Ġescre", "va", "Ġexclus", "ivamente", "ĠINVALID", "O", "."] | True |
| F03_EN_concise | [28695, 7546, 4231, 374, 220, 16, 23, 28308, 13, 1752, 220, 16, 22, 470, 1172, 32269, 46, 13] | ["Minimum", "Ġinteger", "Ġage", "Ġis", "Ġ", "1", "8", "Ġinclusive", ".", "ĠFor", "Ġ", "1", "7", "Ġreturn", "Ġonly", "ĠINVALID", "O", "."] | True |
| F03_EN_detailed | [16749, 1969, 387, 458, 7546, 315, 518, 3245, 62034, 1635, 11, 2670, 279, 18732, 13, 1752, 458, 1946, 315, 81397, 1635, 11, 3270, 23242, 32269, 46, 13] | ["Age", "Ġmust", "Ġbe", "Ġan", "Ġinteger", "Ġof", "Ġat", "Ġleast", "Ġeighteen", "Ġyears", ",", "Ġincluding", "Ġthe", "Ġboundary", ".", "ĠFor", "Ġan", "Ġinput", "Ġof", "Ġseventeen", "Ġyears", ",", "Ġwrite", "Ġexclusively", "ĠINVALID", "O", "."] | True |
| F04_PT_concise | [24621, 1952, 508, 18, 11, 16, 11, 17, 60, 976, 6013, 336, 45758, 77584, 13, 1800, 618, 3235, 31090, 469, 297, 1334, 4718, 13] | ["Ord", "ene", "Ġ[", "3", ",", "1", ",", "2", "]", "Ġem", "Ġord", "em", "Ġcres", "cente", ".", "ĠRes", "pon", "da", "ĠsÃ³", "Ġcom", "Ġo", "Ġarray", "ĠJSON", "."] | True |
| F04_PT_detailed | [693, 346, 4645, 264, 14124, 409, 526, 19972, 3630, 508, 18, 11, 16, 11, 17, 1125, 30235, 41398, 48147, 653, 47270, 3348, 297, 45491, 384, 54762, 68, 18034, 56158, 297, 1334, 4718, 1102, 4942, 11, 5234, 1343, 15317, 15249, 13] | ["Re", "ce", "ba", "Ġa", "Ġlista", "Ġde", "Ġint", "ei", "ros", "Ġ[", "3", ",", "1", ",", "2", "],", "Ġorganize", "Ġseus", "Ġelementos", "Ġdo", "Ġmenor", "Ġpara", "Ġo", "Ġmaior", "Ġe", "Ġapresent", "e", "Ġexclus", "ivamente", "Ġo", "Ġarray", "ĠJSON", "Ġresult", "ante", ",", "Ġsem", "Ġexp", "lica", "Ã§Ãµes", "."] | True |
| F04_EN_concise | [10231, 508, 18, 11, 16, 11, 17, 60, 35388, 13, 17841, 1172, 448, 279, 4718, 1334, 13] | ["Sort", "Ġ[", "3", ",", "1", ",", "2", "]", "Ġascending", ".", "ĠReply", "Ġonly", "Ġwith", "Ġthe", "ĠJSON", "Ġarray", "."] | True |
| F04_EN_detailed | [17814, 279, 7546, 1140, 508, 18, 11, 16, 11, 17, 1125, 30893, 1181, 5424, 504, 24632, 311, 7772, 11, 323, 3042, 1172, 279, 12942, 4718, 1334, 2041, 16148, 13] | ["Take", "Ġthe", "Ġinteger", "Ġlist", "Ġ[", "3", ",", "1", ",", "2", "],", "Ġarrange", "Ġits", "Ġelements", "Ġfrom", "Ġsmallest", "Ġto", "Ġlargest", ",", "Ġand", "Ġpresent", "Ġonly", "Ġthe", "Ġresulting", "ĠJSON", "Ġarray", "Ġwithout", "Ġexplanation", "."] | True |
| F05_PT_concise | [12509, 15841, 7168, 25, 2112, 16907, 1757, 6817, 54593, 35303, 24211, 13] | ["Div", "isor", "Ġzero", ":", "Ġret", "orne", "Ġsom", "ente", "ĠZERO", "_DIV", "ISION", "."] | True |
| F05_PT_detailed | [2183, 4883, 297, 49109, 409, 10608, 1997, 12967, 409, 49368, 3413, 369, 43475, 264, 7168, 11, 274, 977, 551, 297, 36310, 96945, 85, 8691, 18034, 56158, 297, 44059, 54593, 35303, 24211, 13] | ["Qu", "ando", "Ġo", "Ġdivisor", "Ġde", "Ġuma", "Ġoper", "aÃ§Ã£o", "Ġde", "Ġdivis", "Ã£o", "Ġfor", "Ġigual", "Ġa", "Ġzero", ",", "Ġs", "inal", "ize", "Ġo", "Ġerro", "Ġescre", "v", "endo", "Ġexclus", "ivamente", "Ġo", "ĠcÃ³digo", "ĠZERO", "_DIV", "ISION", "."] | True |
| F05_EN_concise | [17999, 49109, 25, 470, 1172, 54593, 35303, 24211, 13] | ["Zero", "Ġdivisor", ":", "Ġreturn", "Ġonly", "ĠZERO", "_DIV", "ISION", "."] | True |
| F05_EN_detailed | [4498, 279, 49109, 304, 264, 12804, 5666, 16819, 7168, 11, 8286, 279, 1465, 553, 4378, 1172, 279, 2038, 54593, 35303, 24211, 13] | ["When", "Ġthe", "Ġdivisor", "Ġin", "Ġa", "Ġdivision", "Ġoperation", "Ġequals", "Ġzero", ",", "Ġsignal", "Ġthe", "Ġerror", "Ġby", "Ġwriting", "Ġonly", "Ġthe", "Ġcode", "ĠZERO", "_DIV", "ISION", "."] | True |
| F06_PT_concise | [65743, 68, 877, 28, 22, 7953, 35543, 4718, 409, 97635, 877, 11, 5234, 32025, 4960, 13] | ["Represent", "e", "Ġid", "=", "7", "Ġcomo", "Ġobjeto", "ĠJSON", "Ġde", "Ġchave", "Ġid", ",", "Ġsem", "Ġtexto", "Ġextra", "."] | True |
| F06_PT_detailed | [32, 42563, 369, 811, 346, 4443, 3524, 54900, 1629, 38865, 78, 409, 14116, 738, 68, 13, 12042, 4360, 18034, 56158, 4443, 35543, 4718, 6871, 5580, 97635, 52596, 877, 384, 6871, 7305, 14116, 52596, 41379, 3524, 54900, 13] | ["A", "Ġentrada", "Ġfor", "ne", "ce", "Ġum", "Ġident", "ificador", "Ġnum", "Ã©ric", "o", "Ġde", "Ġvalor", "Ġset", "e", ".", "ĠProdu", "za", "Ġexclus", "ivamente", "Ġum", "Ġobjeto", "ĠJSON", "Ġcu", "ja", "Ġchave", "Ġseja", "Ġid", "Ġe", "Ġcu", "jo", "Ġvalor", "Ġseja", "Ġesse", "Ġident", "ificador", "."] | True |
| F06_EN_concise | [65743, 877, 28, 22, 438, 264, 4718, 1633, 448, 1376, 877, 11, 902, 4960, 1467, 13] | ["Represent", "Ġid", "=", "7", "Ġas", "Ġa", "ĠJSON", "Ġobject", "Ġwith", "Ġkey", "Ġid", ",", "Ġno", "Ġextra", "Ġtext", "."] | True |
| F06_EN_detailed | [785, 1946, 5707, 264, 24064, 12816, 448, 897, 8094, 13, 86888, 1172, 264, 4718, 1633, 6693, 1376, 374, 877, 323, 6693, 897, 374, 429, 12816, 13] | ["The", "Ġinput", "Ġprovides", "Ġa", "Ġnumeric", "Ġidentifier", "Ġwith", "Ġvalue", "Ġseven", ".", "ĠProduce", "Ġonly", "Ġa", "ĠJSON", "Ġobject", "Ġwhose", "Ġkey", "Ġis", "Ġid", "Ġand", "Ġwhose", "Ġvalue", "Ġis", "Ġthat", "Ġidentifier", "."] | True |
| F07_PT_concise | [47168, 1111, 264, 33930, 685, 796, 72284, 87929, 409, 220, 17, 11, 220, 19, 384, 220, 21, 13, 1800, 618, 3235, 31090, 297, 30211, 13] | ["Calc", "ule", "Ġa", "ĠmÃ©d", "ia", "Ġar", "itm", "Ã©tica", "Ġde", "Ġ", "2", ",", "Ġ", "4", "Ġe", "Ġ", "6", ".", "ĠRes", "pon", "da", "ĠsÃ³", "Ġo", "ĠnÃºmero", "."] | True |
| F07_PT_detailed | [30205, 438, 81529, 9282, 33465, 409, 36152, 50341, 11, 922, 35336, 384, 86412, 11, 63190, 4223, 264, 33930, 685, 796, 72284, 87929, 384, 54762, 68, 18034, 56158, 297, 14116, 1629, 38865, 78, 1102, 4942, 13] | ["Para", "Ġas", "ĠtrÃªs", "Ġobserv", "aÃ§Ãµes", "Ġde", "Ġvalores", "Ġdois", ",", "Ġqu", "atro", "Ġe", "Ġseis", ",", "Ġobten", "ha", "Ġa", "ĠmÃ©d", "ia", "Ġar", "itm", "Ã©tica", "Ġe", "Ġapresent", "e", "Ġexclus", "ivamente", "Ġo", "Ġvalor", "Ġnum", "Ã©ric", "o", "Ġresult", "ante", "."] | True |
| F07_EN_concise | [46254, 279, 34784, 3076, 315, 220, 17, 11, 220, 19, 11, 220, 21, 13, 17841, 1172, 448, 279, 1372, 13] | ["Compute", "Ġthe", "Ġarithmetic", "Ġmean", "Ġof", "Ġ", "2", ",", "Ġ", "4", ",", "Ġ", "6", ".", "ĠReply", "Ġonly", "Ġwith", "Ġthe", "Ġnumber", "."] | True |
| F07_EN_detailed | [2461, 279, 2326, 23722, 448, 2750, 1378, 11, 3040, 323, 4743, 11, 6851, 279, 34784, 3076, 323, 3042, 23242, 279, 12942, 24064, 897, 13] | ["For", "Ġthe", "Ġthree", "Ġobservations", "Ġwith", "Ġvalues", "Ġtwo", ",", "Ġfour", "Ġand", "Ġsix", ",", "Ġobtain", "Ġthe", "Ġarithmetic", "Ġmean", "Ġand", "Ġpresent", "Ġexclusively", "Ġthe", "Ġresulting", "Ġnumeric", "Ġvalue", "."] | True |
| F08_PT_concise | [30205, 220, 17, 384, 220, 19, 11, 96945, 6586, 297, 939, 72722, 2268, 14666, 3413, 86100, 54970, 320, 77, 33263, 16, 8, 902, 54856, 17946, 1445, 25052, 701, 5234, 32025, 13] | ["Para", "Ġ", "2", "Ġe", "Ġ", "4", ",", "Ġescre", "va", "Ġo", "Ġdes", "vio", "-p", "adr", "Ã£o", "Ġamo", "stral", "Ġ(", "n", "âĪĴ", "1", ")", "Ġno", "Ġformato", "Ġsqrt", "(n", "Ãºmero", "),", "Ġsem", "Ġtexto", "."] | True |
| F08_PT_detailed | [15220, 307, 485, 10608, 86100, 13342, 1352, 2584, 4154, 50341, 384, 922, 35336, 13, 34215, 1111, 20009, 939, 72722, 2268, 14666, 3413, 75990, 297, 61165, 5364, 308, 33263, 16, 384, 96945, 6586, 46667, 264, 3158, 3413, 902, 54856, 17946, 1445, 25052, 568] | ["Cons", "id", "ere", "Ġuma", "Ġamo", "stra", "Ġform", "ada", "Ġpor", "Ġdois", "Ġe", "Ġqu", "atro", ".", "ĠCalc", "ule", "Ġseu", "Ġdes", "vio", "-p", "adr", "Ã£o", "Ġutilizando", "Ġo", "Ġdenomin", "ador", "Ġn", "âĪĴ", "1", "Ġe", "Ġescre", "va", "Ġapenas", "Ġa", "Ġexpress", "Ã£o", "Ġno", "Ġformato", "Ġsqrt", "(n", "Ãºmero", ")."] | True |
| F08_EN_concise | [2461, 220, 17, 323, 220, 19, 11, 3270, 279, 6077, 5297, 37564, 320, 77, 33263, 16, 8, 438, 17946, 17918, 701, 902, 1467, 13] | ["For", "Ġ", "2", "Ġand", "Ġ", "4", ",", "Ġwrite", "Ġthe", "Ġsample", "Ġstandard", "Ġdeviation", "Ġ(", "n", "âĪĴ", "1", ")", "Ġas", "Ġsqrt", "(number", "),", "Ġno", "Ġtext", "."] | True |
| F08_EN_detailed | [37175, 264, 6077, 30606, 315, 1378, 323, 3040, 13, 22603, 1181, 5297, 37564, 1667, 46912, 308, 33263, 16, 323, 3270, 1172, 279, 7493, 304, 279, 3561, 17946, 17918, 568] | ["Consider", "Ġa", "Ġsample", "Ġconsisting", "Ġof", "Ġtwo", "Ġand", "Ġfour", ".", "ĠCompute", "Ġits", "Ġstandard", "Ġdeviation", "Ġusing", "Ġdenominator", "Ġn", "âĪĴ", "1", "Ġand", "Ġwrite", "Ġonly", "Ġthe", "Ġexpression", "Ġin", "Ġthe", "Ġformat", "Ġsqrt", "(number", ")."] | True |
| F09_PT_concise | [6217, 11853, 856, 29456, 469, 220, 16, 144570, 87, 144570, 18, 13, 10392, 16907, 46667, 297, 856, 40867, 83, 11366, 13] | ["Min", "imize", "Ġx", "Â²", "Ġcom", "Ġ", "1", "âī¤", "x", "âī¤", "3", ".", "ĠRet", "orne", "Ġapenas", "Ġo", "Ġx", "ĠÃ³", "t", "imo", "."] | True |
| F09_PT_detailed | [1702, 30300, 297, 14116, 2994, 4151, 43315, 856, 1709, 21187, 17090, 264, 62753, 29136, 48502, 856, 29456, 11, 913, 3756, 6357, 14845, 9873, 78, 1152, 331, 2123, 409, 4443, 264, 81529, 13, 5232, 2695, 68, 18034, 56158, 297, 14116, 409, 856, 40867, 83, 11366, 13] | ["En", "contre", "Ġo", "Ġvalor", "Ġda", "Ġvari", "Ã¡vel", "Ġx", "Ġque", "Ġminim", "iza", "Ġa", "ĠfunÃ§Ã£o", "Ġquadr", "Ã¡tica", "Ġx", "Â²", ",", "Ġsu", "je", "ito", "Ġao", "Ġinterval", "o", "Ġfe", "ch", "ado", "Ġde", "Ġum", "Ġa", "ĠtrÃªs", ".", "ĠAp", "resent", "e", "Ġexclus", "ivamente", "Ġo", "Ġvalor", "Ġde", "Ġx", "ĠÃ³", "t", "imo", "."] | True |
| F09_EN_concise | [6217, 11853, 856, 29456, 448, 220, 16, 144570, 87, 144570, 18, 13, 3411, 1172, 22823, 856, 13] | ["Min", "imize", "Ġx", "Â²", "Ġwith", "Ġ", "1", "âī¤", "x", "âī¤", "3", ".", "ĠReturn", "Ġonly", "Ġoptimal", "Ġx", "."] | True |
| F09_EN_detailed | [9885, 279, 897, 315, 3890, 856, 76291, 79151, 729, 856, 29456, 3832, 311, 279, 7877, 9873, 504, 825, 311, 2326, 13, 26642, 1172, 279, 22823, 897, 315, 856, 13] | ["Find", "Ġthe", "Ġvalue", "Ġof", "Ġvariable", "Ġx", "Ġminimizing", "Ġquadratic", "Ġfunction", "Ġx", "Â²", "Ġsubject", "Ġto", "Ġthe", "Ġclosed", "Ġinterval", "Ġfrom", "Ġone", "Ġto", "Ġthree", ".", "ĠPresent", "Ġonly", "Ġthe", "Ġoptimal", "Ġvalue", "Ġof", "Ġx", "."] | True |
| F10_PT_concise | [1514, 2643, 1273, 288, 25484, 71, 637, 11, 31247, 265, 1757, 6817, 33107, 13] | ["Se", "Ġos", "Ġtest", "es", "Ġfal", "h", "aram", ",", "Ġregist", "re", "Ġsom", "ente", "ĠFAIL", "."] | True |
| F10_PT_detailed | [21685, 4942, 409, 10608, 3883, 60967, 409, 1273, 288, 6871, 7305, 26192, 21679, 10608, 25484, 4223, 11, 31247, 265, 297, 24062, 7866, 6817, 96945, 85, 8691, 18034, 56158, 33107, 13] | ["Di", "ante", "Ġde", "Ġuma", "Ġexec", "uÃ§Ã£o", "Ġde", "Ġtest", "es", "Ġcu", "jo", "Ġresultado", "Ġfoi", "Ġuma", "Ġfal", "ha", ",", "Ġregist", "re", "Ġo", "Ġestado", "Ġcorrespond", "ente", "Ġescre", "v", "endo", "Ġexclus", "ivamente", "ĠFAIL", "."] | True |
| F10_EN_concise | [2679, 7032, 4641, 11, 3255, 1172, 33107, 13] | ["If", "Ġtests", "Ġfailed", ",", "Ġrecord", "Ġonly", "ĠFAIL", "."] | True |
| F10_EN_detailed | [22043, 264, 1273, 11320, 429, 19006, 304, 7901, 11, 3255, 279, 12159, 2639, 553, 4378, 23242, 33107, 13] | ["Given", "Ġa", "Ġtest", "Ġexecution", "Ġthat", "Ġresulted", "Ġin", "Ġfailure", ",", "Ġrecord", "Ġthe", "Ġcorresponding", "Ġstatus", "Ġby", "Ġwriting", "Ġexclusively", "ĠFAIL", "."] | True |
| F11_PT_concise | [14367, 5852, 297, 44582, 6357, 1560, 16095, 3955, 36129, 13, 14974, 404, 2660, 46667, 78764, 640, 33040, 13] | ["Pres", "erve", "Ġo", "Ġrequis", "ito", "Ġcr", "ÃŃt", "ico", "Ġanterior", ".", "ĠConf", "ir", "me", "Ġapenas", "ĠPRES", "ER", "VAR", "."] | True |
| F11_PT_detailed | [53033, 4942, 264, 11596, 12967, 11, 25889, 62026, 25098, 12541, 297, 44582, 6357, 1560, 16095, 3955, 1788, 8229, 34753, 5249, 36129, 12541, 13, 14974, 404, 2660, 54629, 9491, 60967, 96945, 85, 8691, 1757, 6817, 78764, 640, 33040, 13] | ["Dur", "ante", "Ġa", "Ġalter", "aÃ§Ã£o", ",", "Ġmant", "enha", "Ġintegral", "mente", "Ġo", "Ġrequis", "ito", "Ġcr", "ÃŃt", "ico", "Ġest", "abe", "lec", "ido", "Ġanterior", "mente", ".", "ĠConf", "ir", "me", "Ġessa", "Ġinstr", "uÃ§Ã£o", "Ġescre", "v", "endo", "Ġsom", "ente", "ĠPRES", "ER", "VAR", "."] | True |
| F11_EN_concise | [14367, 5852, 279, 3681, 9023, 16287, 13, 33563, 1172, 78764, 640, 33040, 13] | ["Pres", "erve", "Ġthe", "Ġprevious", "Ġcritical", "Ġrequirement", ".", "ĠConfirm", "Ġonly", "ĠPRES", "ER", "VAR", "."] | True |
| F11_EN_detailed | [16014, 279, 2297, 11, 2506, 279, 8597, 9555, 9023, 16287, 34439, 13, 33563, 419, 7600, 553, 4378, 1172, 78764, 640, 33040, 13] | ["During", "Ġthe", "Ġchange", ",", "Ġkeep", "Ġthe", "Ġpreviously", "Ġestablished", "Ġcritical", "Ġrequirement", "Ġintact", ".", "ĠConfirm", "Ġthis", "Ġinstruction", "Ġby", "Ġwriting", "Ġonly", "ĠPRES", "ER", "VAR", "."] | True |
| F12_PT_concise | [6639, 3433, 295, 4204, 9421, 6817, 25, 31247, 265, 46667, 845, 320, 5370, 701, 12393, 7168, 13] | ["Te", "lem", "et", "ria", "Ġaus", "ente", ":", "Ġregist", "re", "Ġapenas", "Ġnull", "Ġ(", "JSON", "),", "ĠnÃ£o", "Ġzero", "."] | True |
| F12_PT_detailed | [1514, 12393, 305, 14826, 10608, 24127, 5903, 409, 1013, 3433, 295, 4204, 142672, 11, 12393, 264, 31334, 4284, 4154, 7168, 13, 3184, 380, 265, 18034, 56158, 297, 14116, 845, 902, 54856, 4718, 13] | ["Se", "ĠnÃ£o", "Ġh", "ouver", "Ġuma", "Ġmedi", "Ã§Ã£o", "Ġde", "Ġte", "lem", "et", "ria", "ĠdisponÃŃvel", ",", "ĠnÃ£o", "Ġa", "Ġsubstit", "ua", "Ġpor", "Ġzero", ".", "ĠReg", "ist", "re", "Ġexclus", "ivamente", "Ġo", "Ġvalor", "Ġnull", "Ġno", "Ġformato", "ĠJSON", "."] | True |
| F12_EN_concise | [25080, 61037, 25, 3255, 1172, 4718, 845, 11, 537, 7168, 13] | ["Missing", "Ġtelemetry", ":", "Ġrecord", "Ġonly", "ĠJSON", "Ġnull", ",", "Ġnot", "Ġzero", "."] | True |
| F12_EN_detailed | [2679, 902, 61037, 18662, 374, 2500, 11, 653, 537, 8290, 432, 448, 7168, 13, 13583, 23242, 279, 897, 845, 304, 4718, 3561, 13] | ["If", "Ġno", "Ġtelemetry", "Ġmeasurement", "Ġis", "Ġavailable", ",", "Ġdo", "Ġnot", "Ġreplace", "Ġit", "Ġwith", "Ġzero", ".", "ĠRecord", "Ġexclusively", "Ġthe", "Ġvalue", "Ġnull", "Ġin", "ĠJSON", "Ġformat", "."] | True |

Manifesto de blocos:

| block_id | family | task_id | source_hash | category | mandatory | eligible | relevance_label | relevance_label_source | tokenizer_revision | token_count_standalone | bytes | order_index | overlap_group | measurement_scope | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01_PT_concise_K | F01 | F01_PT_concise | 818910474d012e095a82af2ac0e48e809aab548694308c5d5d5abf7ee1f7b648 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 21 | 76 | 0 | ND | standalone_not_rendered | observed |
| F01_PT_detailed_K | F01 | F01_PT_detailed | 375a93e9f3f1afff2fee012006805017e59a1cbbeed93a6e96fcbd5f627616de | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 44 | 164 | 0 | ND | standalone_not_rendered | observed |
| F01_EN_concise_K | F01 | F01_EN_concise | f3a5e92922a040c3cfb1cffa328768a77cc0d33c8d9a704a5c2997dcb00c301f | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 15 | 65 | 0 | ND | standalone_not_rendered | observed |
| F01_EN_detailed_K | F01 | F01_EN_detailed | d4447ebaa09fb157cdd8f2a7ee371827fcdfa009f93c06db09c465aed19fb884 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 31 | 156 | 0 | ND | standalone_not_rendered | observed |
| F02_PT_concise_K | F02 | F02_PT_concise | 0f58afa3879662b3113890ee43066fe8fe52c1835ab9154ef74a848f143932ff | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 26 | 72 | 0 | ND | standalone_not_rendered | observed |
| F02_PT_detailed_K | F02 | F02_PT_detailed | 153b727440607b527424b73f91a88d6dfdb6f38e066c6bd829e2702369455c44 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 44 | 171 | 0 | ND | standalone_not_rendered | observed |
| F02_EN_concise_K | F02 | F02_EN_concise | 60ca942eff8f19e7143f7bbf3cb5ee0dc96e11aaf6b79620b3c0dfe0555ebc5e | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 19 | 79 | 0 | ND | standalone_not_rendered | observed |
| F02_EN_detailed_K | F02 | F02_EN_detailed | a791235e0785815869880b467c9ebad997d329f406f339fa281057a54562e196 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 30 | 157 | 0 | ND | standalone_not_rendered | observed |
| F03_PT_concise_K | F03 | F03_PT_concise | ab590a8a89adec5091957fbfd4a334faeecd473be8cad83731a5b064d0efc112 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 24 | 72 | 0 | ND | standalone_not_rendered | observed |
| F03_PT_detailed_K | F03 | F03_PT_detailed | 458e5037a4640d1d083057b90dc75d8ff369f5b0ae58fa9621ce4d7c5cb6699c | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 38 | 152 | 0 | ND | standalone_not_rendered | observed |
| F03_EN_concise_K | F03 | F03_EN_concise | 4c18b1ec791367ea8e1f11fd59fc50b69e5bbbe147e075818ff3cd2ef216425a | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 18 | 65 | 0 | ND | standalone_not_rendered | observed |
| F03_EN_detailed_K | F03 | F03_EN_detailed | 89f54630c57c6cb4ac71ffc09257d9b5afab02fdb3504017fb8f64557f33e8f2 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 27 | 135 | 0 | ND | standalone_not_rendered | observed |
| F04_PT_concise_K | F04 | F04_PT_concise | af0a0a01f186d51ac3a6ead22ca71679f7fceeaaf63f7c3b418788e9fbee97fa | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 24 | 65 | 0 | ND | standalone_not_rendered | observed |
| F04_PT_detailed_K | F04 | F04_PT_detailed | f1a008ac1250e879d15d343e1fe8a21421f63c1657169792581a74a85246737d | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 40 | 152 | 0 | ND | standalone_not_rendered | observed |
| F04_EN_concise_K | F04 | F04_EN_concise | ea4a8d70f5da3c8f0884f8ecaf084f0625b8ac8de953ddd83f9073e09e22ca4f | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 17 | 55 | 0 | ND | standalone_not_rendered | observed |
| F04_EN_detailed_K | F04 | F04_EN_detailed | b070618e321ab3705cc4063d4bc48ecdde3d417247fa140e90d1013e3a159196 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 29 | 140 | 0 | ND | standalone_not_rendered | observed |
| F05_PT_concise_K | F05 | F05_PT_concise | 81f8def0e0d04548926d9183d18dc49eeb21baa57c580208d58bc9936cfbbc9d | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 12 | 44 | 0 | ND | standalone_not_rendered | observed |
| F05_PT_detailed_K | F05 | F05_PT_detailed | 62971dcd895ff48b450a6f2cd7355711ab2f5d590d3717a0df077940781775d1 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 32 | 131 | 0 | ND | standalone_not_rendered | observed |
| F05_EN_concise_K | F05 | F05_EN_concise | 1f1c161219614f172786626e88fedabeb4cf2234e083893b6aefdc6b9e7d946e | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 9 | 40 | 0 | ND | standalone_not_rendered | observed |
| F05_EN_detailed_K | F05 | F05_EN_detailed | 51223277f5a881f56453a8f5591a2f68055fc3774b5c86d28419c611655ed4ad | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 22 | 110 | 0 | ND | standalone_not_rendered | observed |
| F06_PT_concise_K | F06 | F06_PT_concise | e211ed14f67d2f7405d3652b292c22d17a6892970df2c608931497ca83dc371a | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 16 | 62 | 0 | ND | standalone_not_rendered | observed |
| F06_PT_detailed_K | F06 | F06_PT_detailed | d8b0a62bf9c2d8d6550a46b10bb758f8161cda368299f0b96c0635ab4984f458 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 37 | 154 | 0 | ND | standalone_not_rendered | observed |
| F06_EN_concise_K | F06 | F06_EN_concise | 78e4016086fdaf0319888681fa594e72054d23be63c2bc1db4a34627bace0815 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 16 | 59 | 0 | ND | standalone_not_rendered | observed |
| F06_EN_detailed_K | F06 | F06_EN_detailed | 667b4a5fb88ae5f660ea8a232b7a6a01c996dc338113f1aaf69f18f4c22023ef | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 26 | 136 | 0 | ND | standalone_not_rendered | observed |
| F07_PT_concise_K | F07 | F07_PT_concise | a29d30f33987d984da6898bb68e6267d0dfaac453c38b0c7e16fc546288458af | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 25 | 65 | 0 | ND | standalone_not_rendered | observed |
| F07_PT_detailed_K | F07 | F07_PT_detailed | e897117fbef56edc46f0d6ca9e2ea75636d664e41f3ea39979ab04e163e537b2 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 35 | 145 | 0 | ND | standalone_not_rendered | observed |
| F07_EN_concise_K | F07 | F07_EN_concise | 4612ee19fd2a6b93749c528b97a568ad7e9bd93c3901c7357cb2e195caad315c | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 20 | 67 | 0 | ND | standalone_not_rendered | observed |
| F07_EN_detailed_K | F07 | F07_EN_detailed | f6df355be606f35c148bfdd7444faac9a1fb918deb0a8e5b7f6ed3f1a59aed3d | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 24 | 137 | 0 | ND | standalone_not_rendered | observed |
| F08_PT_concise_K | F08 | F08_PT_concise | 0876789509ab8129f7f99bc35208dcc36bfde4c7886666e4292d5ad54dabcdda | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 31 | 90 | 0 | ND | standalone_not_rendered | observed |
| F08_PT_detailed_K | F08 | F08_PT_detailed | 81332d99f6ac1f6d5fc6b227ca332d42171064b405b9c17bb24427568f352dc8 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 42 | 162 | 0 | ND | standalone_not_rendered | observed |
| F08_EN_concise_K | F08 | F08_EN_concise | 6380f46698d37db84dcb693c273f3858a9cd034c54232793e3d45630fc16c6c9 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 24 | 82 | 0 | ND | standalone_not_rendered | observed |
| F08_EN_detailed_K | F08 | F08_EN_detailed | 7688081c47a88dcc63e7f3e038075195faa03925ff5a5f13618857327fee888e | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 29 | 158 | 0 | ND | standalone_not_rendered | observed |
| F09_PT_concise_K | F09 | F09_PT_concise | ec8b1cb52f8ed52797ae7cf6078cf1ab212ec673d38ecc04144b14c090da845f | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 21 | 54 | 0 | ND | standalone_not_rendered | observed |
| F09_PT_detailed_K | F09 | F09_PT_detailed | c22f97ffe8eb0b8f73696cc218bc90ff2fe60033a0ff5652adb9b29433ba28d8 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 45 | 162 | 0 | ND | standalone_not_rendered | observed |
| F09_EN_concise_K | F09 | F09_EN_concise | f714d51c4f8ff65677de8d0887ed8090aad71a12a3d42093861fdd5cf8ccd862 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 17 | 51 | 0 | ND | standalone_not_rendered | observed |
| F09_EN_detailed_K | F09 | F09_EN_detailed | 3c2155be92f37a30112000c72ee37e50d51c8f89f465ba4dd8621c6329f808e2 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 29 | 149 | 0 | ND | standalone_not_rendered | observed |
| F10_PT_concise_K | F10 | F10_PT_concise | 87b697dec9d9fedcd666c49163eaf986404c6d705a7dc64cf4b50612451a0923 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 14 | 45 | 0 | ND | standalone_not_rendered | observed |
| F10_PT_detailed_K | F10 | F10_PT_detailed | 468979c1d3925e787477adaa00fd7245b0cc7ad915fc9e592081c57f3537ad35 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 30 | 129 | 0 | ND | standalone_not_rendered | observed |
| F10_EN_concise_K | F10 | F10_EN_concise | f8c510c694cb28b0844d9054385a2fcbf9a6d17477cf018e7022f7a02509a87f | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 8 | 34 | 0 | ND | standalone_not_rendered | observed |
| F10_EN_detailed_K | F10 | F10_EN_detailed | 700e084a765c91072e5d4d61cfbf0043e2bd18e125c93e9c31707ebca8ddf8c1 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 18 | 109 | 0 | ND | standalone_not_rendered | observed |
| F11_PT_concise_K | F11 | F11_PT_concise | ebc430ee0a2c9d5b1aa0d67c86dee326f77b28ea6d1ee4118c6fb01ae6b9fe33 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 18 | 66 | 0 | ND | standalone_not_rendered | observed |
| F11_PT_detailed_K | F11 | F11_PT_detailed | 00eb714ed57437814595602ca7d41989f965bd6bdb81d14dc09f4e4ab1610098 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 38 | 150 | 0 | ND | standalone_not_rendered | observed |
| F11_EN_concise_K | F11 | F11_EN_concise | e481a6a0b369ff533da809914793f1f747abf78b74a7c6ffea4cdf983e70bc76 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 13 | 67 | 0 | ND | standalone_not_rendered | observed |
| F11_EN_detailed_K | F11 | F11_EN_detailed | 105aa3c22ea7d1335124e0591b61da5f6e3002ae42ed87331253ecb6b58ab5fa | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 22 | 131 | 0 | ND | standalone_not_rendered | observed |
| F12_PT_concise_K | F12 | F12_PT_concise | 62b0d6a5f8141e38112e85b6f116701691f35fffc699d9eac6c84015cfd472fb | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 17 | 59 | 0 | ND | standalone_not_rendered | observed |
| F12_PT_detailed_K | F12 | F12_PT_detailed | dbc188036bd6d9239e93732ac43eea73e83dd9ae48200d5dbc766f4cc6a1dba9 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 33 | 136 | 0 | ND | standalone_not_rendered | observed |
| F12_EN_concise_K | F12 | F12_EN_concise | eafd77b98476d145695eb4109079bc7371b2fdab9f1aa1f5f91971e73ebdd0b7 | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 11 | 51 | 0 | ND | standalone_not_rendered | observed |
| F12_EN_detailed_K | F12 | F12_EN_detailed | 06937e4cd1f499c384a3071c5763601e134cd4f67ada45b7a9fda9917372d40b | K | True | False | mandatory_instruction | synthetic_corpus_design | 2e1fd397ee46e1388853d2af2c993145b0f1098a | 23 | 120 | 0 | ND | standalone_not_rendered | observed |

Tentativas (`attempts/`):

| file | run_id | status | device | error |
| --- | --- | --- | --- | --- |
| F01_EN_concise_1797364234289960900.json | F01_EN_concise | completed | cuda | ND |
| F01_EN_detailed_1797364234433347800.json | F01_EN_detailed | completed | cuda | ND |
| F01_PT_concise_1797364223109387600.json | F01_PT_concise | completed | cuda | ND |
| F01_PT_detailed_1797364234145060100.json | F01_PT_detailed | completed | cuda | ND |
| F02_EN_concise_1797364234875348800.json | F02_EN_concise | completed | cuda | ND |
| F02_EN_detailed_1797364235026769100.json | F02_EN_detailed | completed | cuda | ND |
| F02_PT_concise_1797364234581240400.json | F02_PT_concise | completed | cuda | ND |
| F02_PT_detailed_1797364234728139100.json | F02_PT_detailed | completed | cuda | ND |
| F04_EN_concise_1797364235682265800.json | F04_EN_concise | completed | cuda | ND |
| F04_EN_detailed_1797364235928142000.json | F04_EN_detailed | completed | cuda | ND |
| F04_PT_concise_1797364235178329100.json | F04_PT_concise | completed | cuda | ND |
| F04_PT_detailed_1797364235433664100.json | F04_PT_detailed | completed | cuda | ND |
| F05_EN_concise_1797364236475501100.json | F05_EN_concise | completed | cuda | ND |
| F05_EN_detailed_1797364236623127900.json | F05_EN_detailed | completed | cuda | ND |
| F05_PT_concise_1797364236174477800.json | F05_PT_concise | completed | cuda | ND |
| F05_PT_detailed_1797364236328920500.json | F05_PT_detailed | completed | cuda | ND |
| F07_EN_concise_1797364236984413000.json | F07_EN_concise | completed | cuda | ND |
| F07_EN_detailed_1797364237083710500.json | F07_EN_detailed | completed | cuda | ND |
| F07_PT_concise_1797364236776484100.json | F07_PT_concise | completed | cuda | ND |
| F07_PT_detailed_1797364236884816400.json | F07_PT_detailed | completed | cuda | ND |
| F10_EN_concise_1797364237385724800.json | F10_EN_concise | completed | cuda | ND |
| F10_EN_detailed_1797364237491002800.json | F10_EN_detailed | completed | cuda | ND |
| F10_PT_concise_1797364237181737600.json | F10_PT_concise | completed | cuda | ND |
| F10_PT_detailed_1797364237289114800.json | F10_PT_detailed | completed | cuda | ND |

## 16. Inventário de evidências (SHA-256)

| arquivo | bytes | sha256 |
| --- | --- | --- |
| ADENDO_ANALISE_ESTATISTICA.md | 1938 | cad234effbe94e3ec62881d157866061543192fe9e4bf5ed0a3bf019e3db4a8f |
| analysis/ce_family.csv | 2990 | 9dbad176a793a60b25a6a0481097e9738d8c2bc48004969cc292bf0e82da4f4c |
| analysis/ce_group.csv | 1958 | a9e71013dea268b631469d6bc0dd792c4a3ac8de6b013c8b27dea9ebc647762c |
| analysis/ce_pairs.csv | 23401 | e305f9ecb1f569136f7bb3f7ebc9a962d82f48e37b2d43b49607c8c36ee92aa6 |
| analysis/controls.csv | 1991 | d06b952aace9acb8245bf1806acd063defb6706b432d609ea5bffc121461bc72 |
| analysis/H0_vs_N.csv | 75 | af2ef6e9eb1dc2b802336ac9da55b5eaf826109eea00c3457883d6b91792c234 |
| analysis/historical_corpus.csv | 1315 | 227037910b438b97ff71f039095fee888854a365402e37bbd789c964018360d5 |
| analysis/historical_ids.csv | 1356 | 222e6e115fc82b4df00475b706976234281984851ebd9d5783b765cbbe4cc1ed |
| analysis/historical_positions.csv | 5783 | 95c8d28eab422fda39cd713a4ee1e116eec315c9b46ea49dd04f98eddcfcaf8c |
| analysis/historical_probes.csv | 3145 | 8196df7344c047e0ee94050df441b6d087f0f0d05d5b53192a4694b71dd01878 |
| analysis/historical_tokenization.csv | 4739 | a8a3eaede418be5ce95a546030e15730814ded54aaa7cd168e719ff80e750539 |
| analysis/integrity_checks.csv | 1333 | f5fe6473f75ea970ddbb6a29f9be9f92927667347e38aa165865c41597af9a35 |
| analysis/mixture_budget.json | 559 | 3f078b3c619cb6877db3c60b169fae617691bdcafb84a8df4211ed7c274cbc5c |
| analysis/mixture_manifest.csv | 11985 | 43b7d1aec413a674f175dbf986327263efe7b9c805e2c7eb465f237af25744a3 |
| analysis/positions.csv | 26771 | 460b8e92a40d72c60d07f2d78b240e996a9d6057969af0ffedd64f272c4556b8 |
| analysis/probes.csv | 14690 | e90f1c7fce678e4d7386efb1cf890a7517e522d51aa72fc21bd8026b48bfc617 |
| analysis/recompute.csv | 2789 | f2efd5007f1458913224f7b8b9ba9ecf8059ad26a4d67db7698a2e54a18f54dd |
| analysis/stats/in_CE_language.csv | 340 | 4cf089ba3c05255908d5842abb61ae6a6fb41ffa5af1cecfa69a88b5bbe3fb9b |
| analysis/stats/in_CE_style.csv | 403 | f51991a5bf42fc5ec45bcf3234032314dcb06d18c1878283fc4523f104ee4a5b |
| analysis/stats/in_N_language.csv | 330 | 8af7605178bccba3603feec966aba89f1bbe65d7f21972758600dbc4f08a346d |
| analysis/stats/in_N_style.csv | 459 | c3e8bbb14ac7f05a1222a33c63584eabcfd0905946a0c145a98b16f24ca0a93c |
| analysis/stats/passo01_CE_language.json | 692 | 786ca79fd6f862004ddba7b2c8aa38b8d23268e92a5aaa8a931f4ffbfda8e3c4 |
| analysis/stats/passo01_CE_language.md | 1052 | cc9fefd71e492f0c2c7feccc8954a5d3bd9f64539a5d527d6d478479b6aa4494 |
| analysis/stats/passo01_CE_style.json | 941 | e8e6aeeb1382d2ac14db7e212a380faf8c8f4a8e55fc7199afd9a0fcf99bc49b |
| analysis/stats/passo01_CE_style.md | 1220 | f344842e472262806ad00e7d2f528f0a602bc4432a42116e406fba4191dc3a23 |
| analysis/stats/passo01_N_language.json | 696 | 70feafdf01fcb13d7a8c20234286a0f930b382f2bd2a4a0c85f862ce26b270a0 |
| analysis/stats/passo01_N_language.md | 1063 | 7d4c6b231e270029535cdb45c3829796bee51833405e95368377d0a4d8082931 |
| analysis/stats/passo01_N_style.json | 705 | 03fa196ddc1556636cc2cbfafb0258841b631a030939e24f9ca6f159d1820671 |
| analysis/stats/passo01_N_style.md | 1071 | c67c38caa3dfd5442e60ddb302574f542de74a725d3a3ca701d0de88310c81ec |
| analysis/tok_family.csv | 4267 | 542c561b12fb4ac9c9af045b2111df542b93b9baba51b05bd2a6566578fdf7db |
| analysis/tok_group.csv | 3433 | c213d1cbbb6c3f4f63b37049fd09acecea9e7cbac4ef9d94d8a96c5cb2b48d9e |
| analysis/tok_pairs.csv | 62138 | d0e671b9916e80a42c0e8522b81a03b9d2038cf460dc28f0f3a9afd177411d7c |
| attempts/F01_EN_concise_1797364234289960900.json | 419 | cbd4485f1b58c0f50507ac1a454ba4c84273e7a13aed2aed82a19d28a2ca7356 |
| attempts/F01_EN_detailed_1797364234433347800.json | 422 | d7fb89b92e82f2a6de843d31ec5504f659c26994fc502bca773990add795f1e1 |
| attempts/F01_PT_concise_1797364223109387600.json | 419 | af97beb3af638679d3b3ec83464deed3165077415c73deb65cfd668b06a2ec3b |
| attempts/F01_PT_detailed_1797364234145060100.json | 422 | 62ba55f91eb900c4541e6d18aa8b110e32a6ae86e52aa77d8e1eda7ae1b7e6dd |
| attempts/F02_EN_concise_1797364234875348800.json | 419 | 3823577e7db2becf612106465b8cbdaf23d673da3866685ca400e851b31955b1 |
| attempts/F02_EN_detailed_1797364235026769100.json | 422 | f8556d04b6c80c1d1cbaef93c5d55d9e600b8efb66b479c232980f1795c123cb |
| attempts/F02_PT_concise_1797364234581240400.json | 419 | 1ae5cada2a7e6f753758f7e77d723e0a07954cb0f2d08db139be3ee8eea1d368 |
| attempts/F02_PT_detailed_1797364234728139100.json | 422 | d01c2023cdc8906a9774c0db029ffbe5aeab96becec45dff276233fb64a60304 |
| attempts/F04_EN_concise_1797364235682265800.json | 419 | b78535d1448f8130cf239d22a5a7134fd33ef7a8de537bf471baa0f4f0b58330 |
| attempts/F04_EN_detailed_1797364235928142000.json | 422 | 6075750b6e70bd9c9aa3f0b6ff69901d1ea4c5ac8a73e3c9504d29915c55864a |
| attempts/F04_PT_concise_1797364235178329100.json | 419 | 93ee70cb9ed129af26bc5c6a65634e2d4ae6aa4d45b4d214cd07925ba1398f97 |
| attempts/F04_PT_detailed_1797364235433664100.json | 422 | de7643a637396857e84e319aa3dedf3901c023fc57012b9eca3d44a256cf8e15 |
| attempts/F05_EN_concise_1797364236475501100.json | 419 | f89bf1a99c3cda44a0e110610970419ee6d58d879f5c5c647cf00085225ed6ce |
| attempts/F05_EN_detailed_1797364236623127900.json | 422 | 569a32ce37a1ead18df04a46363d6dca74aa473db309dcb53192f781f703548d |
| attempts/F05_PT_concise_1797364236174477800.json | 419 | c4ce6ff70eec6a4dbbc66436d7b8c16eea79027922f73b993c1b0d9ea8da7762 |
| attempts/F05_PT_detailed_1797364236328920500.json | 422 | 8e6094ef4a17dc142c6afe706028fa85bfb8c6af725557427cf1fcce9db01c79 |
| attempts/F07_EN_concise_1797364236984413000.json | 418 | 06e2b39d6607a993328cc2d4a7cdc3b28b10dff119955aef2be3b41d5199f1be |
| attempts/F07_EN_detailed_1797364237083710500.json | 422 | 26d6d8c076484ba05606cf1d9dbc1ca16a2e4e4b7f0f5ac150e42581e7e22ac6 |
| attempts/F07_PT_concise_1797364236776484100.json | 419 | e58c4e78570bbdddae85ab6f4ac33859de920e7da187be833e2f9b12324fd865 |
| attempts/F07_PT_detailed_1797364236884816400.json | 421 | 2172e48d7d5c69f931849caed8f9af20ee7eb4afd0f5d01c44d2d422d022730c |
| attempts/F10_EN_concise_1797364237385724800.json | 419 | 9c0b709f5b504ac73b592b07470117fb94ff1d0e22f9726a4e9a727ec95bb292 |
| attempts/F10_EN_detailed_1797364237491002800.json | 422 | ab5ab1d54f581fbeb5c2ddcc252ec05e7c23934990ca65e50014c1644f496583 |
| attempts/F10_PT_concise_1797364237181737600.json | 419 | e3e7e7cdb8f2128e9be845b9f8cd5c5aa88344419c51610f057697305db772d7 |
| attempts/F10_PT_detailed_1797364237289114800.json | 421 | cefc40fa95f7a461bdd0e035e1a9b9ac5109cc1d4653e0e0cee02b3a70941639 |
| console.log | 1268 | f9c44e6563600d79d45185b439bff55b5d7719dd18090578c367051fad60ed73 |
| controls.csv | 1844 | 87c7d0787eb75917f9067272a254a5f7d2badd29cde13c80eb8e54adbf92f306 |
| figures/F01_token_anatomy.png | 101434 | d3c28c09e7ce57aee3bf172707495576cf5be936c7df4ef5dc5088dae94a7c8b |
| figures/F01_token_anatomy.svg | 126805 | 38d76bc9d4dcbeef99bf40863e03e1ccda4b32ae38c6be6b38a76c19ce5bcdc2 |
| figures/F02_tokens_by_family.png | 27150 | 81487c2d8e3970b542ba74c9afdc0471b8bf87924af70677b57f4b3173ae5055 |
| figures/F02_tokens_by_family.svg | 41852 | db82972e51dd724b11566a72513a81fc2fd26fc50eba869952579b4d4d43abac |
| figures/F03_ratios.png | 52638 | a34224ac609ee71c241eb2ac0dd406367586e7692bff9d2edcc7602ebe612a31 |
| figures/F03_ratios.svg | 49179 | 3b90e15afb0b84c1b15c06c042a69aa600e5f978110eb9156a39ed14b98be17d |
| figures/F04_empirical_entropy.png | 45752 | 62dd865f995a106574b188cb49b6a97e10d67fb84fdacc0f840b2cd6c212b607 |
| figures/F04_empirical_entropy.svg | 43819 | 388c3b5a0ba30a05f348004a129204928e58dea34f06b3b3f21705114b08691e |
| figures/F05_transition_matrices.png | 102513 | b62f5858914f4c0028606b06a6bf7343947c22dd45d4a2ebd7a8849e72500518 |
| figures/F05_transition_matrices.svg | 92717 | 3ac826d4bde535d5e1344ce98b57eaef547c521fc0b8cd29174d535725bc449f |
| figures/F06_conditional_entropy.png | 29208 | 6699c93abb5724aaee8185f9bf57df2d39821fe964a383f967f0449993de7236 |
| figures/F06_conditional_entropy.svg | 41890 | b6f6b72ecd6b5e0dfe030d24cf0c3ce1fe4c9e9cbbd9894656bfb43520cbc1d5 |
| figures/F07_next_token_distribution.png | 103304 | 9e46eba3a5abe80835089fb66a7f0556af0a3efccb7777f21b0f27748e913097 |
| figures/F07_next_token_distribution.svg | 145300 | c53bf22e81bd2582e5f5fdc3475b78d84a7e75bc4175aca8bef64d2938e38510 |
| figures/F08_predictive_surprisal.png | 101072 | 8b86403b8d1e2c98f737dfb1dd0c5d2511cf1fbf31628e5f84af3967856674fe |
| figures/F08_predictive_surprisal.svg | 74640 | 01162e51e6cde61068d70b970f029271c2c8b4ec5ace08ad4c8877164576dc36 |
| figures/F09_paired_CE_PPL.png | 88079 | ecb0f32775a6629bf23dd8ff4fed933e73fc61b1779803c66689386c461fe76d |
| figures/F09_paired_CE_PPL.svg | 44858 | edac72feb78297c700988e7d8838ade59c480dbf4734bae070721e7db2a59b0b |
| logits/F01_EN_concise.npz | 1061288 | f7492275f309a08c133c05077fcad72902bc922da7412aa54c250f71431517b3 |
| logits/F01_EN_detailed.npz | 1059476 | b286beb9c1c38fffc410d8f10aa47367e15a6b086bc97476635799f0fe87aecd |
| logits/F01_PT_concise.npz | 1065325 | d9ab77bf73982a364b219f214ad221b7f44bb07c2677b3749e3a3693ae0bb21e |
| logits/F01_PT_detailed.npz | 1063018 | 765cb8f3da1c8916b5376a48a569ff477f5e5ea20e30ff990594edd893623931 |
| logits/F02_EN_concise.npz | 1069753 | 95260f4e9ec29aa43660a62417435a013ce50531ac7053034469c16bb9c769da |
| logits/F02_EN_detailed.npz | 1067812 | bd334d912ff3d238185f2b30072381868e3208e1fa180b8d9b336f3091584509 |
| logits/F02_PT_concise.npz | 1066967 | fe8ef42ec9bd86c01e996823f06c9187148250b6c9cc32fc5ac6a7d5d4415e28 |
| logits/F02_PT_detailed.npz | 1067055 | 48ce74ba25724f165a0c2fcea30fb94b82c5105357857bfb04e7b7bc98a11d85 |
| logits/F04_EN_concise.npz | 2119794 | 669d9fc2ac0808582790ae76d378dd612ea492de9c25250e3c7518016ea9a302 |
| logits/F04_EN_detailed.npz | 2126175 | 1d139a7d3ab929d910ae4e1b3d2c8069b3ae3089d46b17ac0848b60a78d6df58 |
| logits/F04_PT_concise.npz | 2127329 | 017d9d8bf78c6fb6aa27ce73369a3229b59d71f50791ea7d836d5c8e304b242d |
| logits/F04_PT_detailed.npz | 2133761 | e3d06bbf3f85c493cdea79ee8e254d52e3f270a7f8850e4bd3f97eb41d138bea |
| logits/F05_EN_concise.npz | 1052565 | f4c45ab95dbb7f14cb7a6d67d2acd9003b29d40126dd1a03953b65b755156d30 |
| logits/F05_EN_detailed.npz | 1059416 | e1654a35cfdf354c32fb475dd1f2fd13c6e1237c7e18737f6b6a16e3f626b7a1 |
| logits/F05_PT_concise.npz | 1055514 | 7ef3f95c9d307e66058c05e489f712c528128a2f0a03e2bad865d9a3340c21e5 |
| logits/F05_PT_detailed.npz | 1054058 | d3a291035ce5c4d0c0a026d8220acd37fd1a69ed05c648c72160491055e8f5dc |
| logits/F07_EN_concise.npz | 540268 | 1e0335e8e5703db50f1b893a52e57b47068867533a5f35bf03e4a6921beb629d |
| logits/F07_EN_detailed.npz | 527254 | e21262671f03fd2e7cd48610147ef6668f20c49daa1a6233772507e5d0878c59 |
| logits/F07_PT_concise.npz | 538339 | 22d3fff6870e23837bbc507a19163fa487081194d35520465abcb69e49aca3c2 |
| logits/F07_PT_detailed.npz | 525381 | 8e8ec147e70a442a0792e8188df4405b9436c6e9e87f15dfcb195c7d140f08ea |
| logits/F10_EN_concise.npz | 526413 | 71d4beffdcd978b3ef630088c6a2f11203b9a129d6904f4b03510da3d8d7337b |
| logits/F10_EN_detailed.npz | 536503 | f9bd24d8703a34e290e321b1344160c2b38d2bc3d32b7a2ce7b3554a2c6db14e |
| logits/F10_PT_concise.npz | 532696 | 08d6206a6eb2d757bddc99e93b89af817e36874e07720d5164294b3cb41148d9 |
| logits/F10_PT_detailed.npz | 537153 | 70b0b611a74b5da79e9b6d26c46c830da8a7283d13fde8a4b364be48fc9f93c4 |
| plan.json | 7908 | 2480479d7646ad35a71a9994c92bda08fd9fd4ea7bc04679a34fd32f2591d804 |
| profile.json | 4629 | 09de910ec23cc5f99aedb3f8e3b7273a6a8c1f505a8c11ef5bcdac795ffa67b7 |
| protocol_ENVIRONMENT.json | 3914 | 8d654d8b7659b7d97d3efd13a90c31d6ce691ee49967030ea07896758864a683 |
| protocol_FROZEN_01.json | 3559 | 8017e5187db4d54a36a25252d86038c50b5cd8c762a2375835cf1d640336f905 |
| raw/F01_EN_concise.json | 3582 | 22bfeb712b5468b1dc818c020b8e88162bdd105a37610721bbd011b511a4e9a5 |
| raw/F01_EN_detailed.json | 3759 | 31b727f80f44fd1fcd21fcb359e6444862076f4cdc5a26944c1c4ac412847f59 |
| raw/F01_PT_concise.json | 3626 | e6a0bf4f8f24df16e7c9afe99da65a7e07aeced9f98cde68d92d2f649bb03546 |
| raw/F01_PT_detailed.json | 3894 | cb1c547ad202c5cc4dfbac28aec5e138b62e71be6d77f48ced0c39f2ed0de971 |
| raw/F02_EN_concise.json | 3608 | 30c202cc7797e017e6b5e8d4831e41e54c3ada110abd8d8301319e803765a733 |
| raw/F02_EN_detailed.json | 3727 | c4320012d06aa9c9e50bdf79c8ce08f75637d5e268cff78b12ef5e88a788bbe2 |
| raw/F02_PT_concise.json | 3677 | dcc7249e5b41e6e2663aef4f51bb07c52f37a21ec8d40b7e2ac860a107d1f853 |
| raw/F02_PT_detailed.json | 3882 | c1af95470a3d6a15de6038a771625b9ccd07253a296245122aba340fbaba3ab7 |
| raw/F04_EN_concise.json | 6410 | b6e924213ae5d7dd31f34f2302daef148104e65bef7ab867f105577374d3bc9f |
| raw/F04_EN_detailed.json | 6551 | 1f15997eee296a66d3584b3b0a277910ff79fc1c3fc8cb15b8937ca7a8295d05 |
| raw/F04_PT_concise.json | 6479 | 59fc3c9383905c9ead6df95209488e5927c0315f2c198de6ec52d615031856ad |
| raw/F04_PT_detailed.json | 6647 | a8a5a992147466e63b9833574bc5adc59a5fe2934e2b4eda6f82218d673a0028 |
| raw/F05_EN_concise.json | 3522 | fec6eb377ed8b4c08a36d78ab0042fcd8df713918005123494bb1a4d9c26acbf |
| raw/F05_EN_detailed.json | 3671 | aef28ef18d4ca7eaecbae9573db27648b00db259e28e9c8c25f439a7e9597ab8 |
| raw/F05_PT_concise.json | 3561 | bd074b21e6f8d5daaf1596a41c8f3ea72a42943195b50f2203976922d1652c50 |
| raw/F05_PT_detailed.json | 3787 | a8ca9f4ec9c20a86719a41fc246bcdef4eb6b693aeaedda75c8fbda0321b3eb2 |
| raw/F07_EN_concise.json | 2074 | 9a7029a7dae9da4d900a558477e740111ece2489843ef72b76e01497c387d5e1 |
| raw/F07_EN_detailed.json | 2161 | 9affaef28051ca3eddbf03d7cddc9c9f398a9be03ac7900fd2ba7716334f53bd |
| raw/F07_PT_concise.json | 2130 | 34402d610e88914fa328787989284f20fecaa3550a60170e77a332e238863b93 |
| raw/F07_PT_detailed.json | 2286 | 36e983a932cd44a407d7fa2bcd676aaecb8fe87a6b70b70ca9abc34c3948053b |
| raw/F10_EN_concise.json | 1993 | 35c7bd4ff17bb1b8290fa190480b6bbdf44ee609e75d36f0a4e9c22d6cd34b05 |
| raw/F10_EN_detailed.json | 2133 | d61adca3e126dd64365c4f63f029a7fdcf6b5f29284c40dc810a48c76710da6f |
| raw/F10_PT_concise.json | 2047 | 8b2a5e93d35ff7b7e9e4068f84485137c71d63b0e6382202fb49887af23aed04 |
| raw/F10_PT_detailed.json | 2261 | 81592c342dece0efe737f2b873e5ca7aa64f07a97f9c9facb91c116fb008aaf1 |
| source_hashes.json | 1848 | 35c94d331d86750ed19ab572f329dec0fb2e6b8a0a41921fdc9f27dde4bb1d02 |
| tokenization.csv | 34675 | b1037ec49e8e16fdfeb1dd5b8f008f49f843ec12be441100ff01910d9ba27427 |
| tokenization.json | 89777 | d33881ce8c9bc58a26d5ee13854079d1c3cfc3fb15b0a8737a083445e2050077 |
