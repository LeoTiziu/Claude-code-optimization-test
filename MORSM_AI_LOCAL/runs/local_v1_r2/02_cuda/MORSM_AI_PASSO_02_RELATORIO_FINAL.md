# MORSM-AI — Passo 02 | Amostragem, incerteza e custo (relatório científico final, execução local)

**Campanha:** `local_v1_r2` · **Perfil:** `02_cuda` · **Estado computacional:** **COMPUTACIONAL_COMPLETO** · **Revisão científica:** PENDENTE · **Versão da análise:** `02-analysis-1.0.1` (step02.py `a6ab23d0eb86f2d3…`, step02_report.py `688f904eca855cc6…`)

> Documento para revisão científica humana, gerado deterministicamente das evidências brutas, sem LLM. ND = não disponível ou indefinido (nunca zero). Os relatórios de `historico/` aparecem **lado a lado** em §8 e nunca entram em estimativas. Claude Code é o orquestrador; a unidade experimental é a geração do Qwen2.5-Coder-1.5B-Instruct local.

> Nota de versão da análise: 02-analysis-1.0.1 (pós-campanha, somente relatório: seções 6.9 e 8.1, orientação do AUC histórico, nota da campanha interrompida; nenhuma evidência bruta ou código de geração alterado). A campanha foi gerada com a análise 02-analysis-1.0.0 (código arquivado em `source_hashes.json` e no ZIP original da execução); as tabelas e figuras são regeneradas deterministicamente das mesmas evidências brutas.

Decisão `decisions/01B.md` SHA-256 `60ed6f16764a6f7d315c28901ae8ae7d8fdf004431b5cbbd8e63c77a998667c9`.

Decisão `decisions/01.md` SHA-256 `5b6751d96446d6e8e4c3dffd56902304a3209fc1c3884f3db56f1d101bfceed7`.

## 1. Objetivo, hipóteses e protocolo

- **Objetivo:** descrever o efeito de estilo (conciso × detalhado), temperatura (0,3 × 0,9) e top-p (0,8 × 1,0) sobre consumo de tokens, variabilidade e qualidade demonstrada em 6 famílias × 10 sementes, com k = 0 e teto de 48 tokens; e verificar a matemática de T, top-k e top-p (MAT-04) contra a biblioteca real.
- **Hipóteses exploratórias (não confirmatórias; sem teste automático como gate):** H1 — H(T) é não decrescente no suporte fixo e dH/dT = Var(ℓ)/(T³ ln 2); H2 — o estilo detalhado aumenta T_in e altera T_out; H3 — T e p alteram dispersão de T_out e a taxa de truncamento; H4 — características pré-geração (H_raw_first, p_max, margem) associam-se descritivamente ao sucesso. H0 correspondente: ausência de efeito/associação; nenhuma é testada formalmente.
- **Plano congelado (`data/plan_02.json`, 504 gerações):** 6 famílias (F01C, F04, F07, F08, F10, F12) × 2 estilos × T ∈ {0,3; 0,9} × p ∈ {0,8; 1} × 10 sementes = 480 gerações estocásticas (48 células família × tratamento, 8 tratamentos), k = 0 (desativado), cap 48; mais 12 greedy cap 48 e 12 greedy cap 96 (diagnóstico separado). Piloto: 72 (48 principais + 24 diagnósticas), subconjunto da campanha. Diagnóstico estático: 12 prefixos × 6 T × 3 k × 2 p = 432 transformações sem geração.
- **Unidade experimental:** uma geração (prefixo fixo, semente, T, p, k, cap). Réplicas por semente estimam variabilidade **condicional de geração**, não heterogeneidade da população de tarefas; a semente é distinta por célula; posições dentro da trajetória e as 432 linhas estáticas **não** são réplicas independentes.
- **Regras fixas:** logsumexp estável em bits; ordem de operações máscara de 271 IDs → T → top-k → top-p; `use_model_defaults=False`, `repetition_penalty=1,0`, `num_beams=1`; FP16, batch 1, KV cache (GPU).
- **Regra de empates (pré-registrada):** top-k: A_k = {i: l_i/T >= k-th largest scaled logit} (ties at the threshold are ALL kept, as in transformers TopKLogitsWarper; k=0 or k >= |V_m| disables). top-p (applied to the post-top-k renormalised v): stable descending order (lower ID first on equal probability); keep the smallest prefix whose cumulative mass reaches p, INCLUDING the crossing token; p=1 disables. Order of operations: unmapped mask, temperature, top-k, top-p (transformers 4.57 order). Critério secundário (só quando a política estrita difere dos scores da biblioteca): o suporte da biblioteca deve ser um núcleo válido sob alguma ordem de empate/arredondamento float32 (massa acumulada na fronteira dentro de 1e−5; probabilidades mantidas ≥ removidas). Divergência além disso bloqueia.

**Rastreabilidade com o referencial matemático:**

| codigo | equacao | implementacao | teste |
| --- | --- | --- | --- |
| MAT-04.1 | p_i(T) = exp(ℓ_i/T)/Σ_j exp(ℓ_j/T); H(T) = [ln Z − ℓ̄/T]/ln 2; dH/dT = Var_p(ℓ)/(T³ ln 2) ≥ 0 | engine.stages; step02.derivative_rows | test_entropy_derivative_monotone; verificação no relatório |
| MAT-04.2 | A_k por limiar (empates mantidos); p-núcleo com token de cruzamento; q = p·1(A)/Σ; M_removed = 1 − Σ_A p | engine.stages/policy; step02.static_rows | test_stages_*; test_policy_vs_transformers_warpers |
| MAT-04.3 | H̄_traj = L⁻¹ Σ H_policy,t; S_sample = −Σ log2 q_t(y_t) (L inclui EOS) | engine.generate | test_generate_stage_fields (fixture) |
| MAT-05.1 | Effect_A = 2·(1/2^k) Σ Ȳ_c s_A,c; β = Effect/2; +1 = segundo nível | step02.factorial_table | test_factorial_matches_legacy |
| MAT-06.1 | T_tot = T_in + T_out (EOS incluído, sem padding) | engine.generate; step02.integrity_checks | verificação no relatório |
| MAT-06.2 | S_strict, S_norm; n = c + e + d; ND ≠ erro | evaluators.evaluate; step02.outcome_class | test_evaluator_02_* |
| MAT-06.3 | CPS = ΣT/ΣS (ND se ΣS = 0); E1000 = 1000 ΣS/ΣT | step02.treatment_table | test_cps_nd |
| MAT-06.4 | Var = Σ w_f σ_f² + Σ w_f (μ_f − μ)²; w_f = 1/6; ddof = 0 para a identidade | step02.variance_decomp | test_variance_identity |
| MAT-06.5 | Wilson 95 % por célula (descritivo, condicional) | step02.wilson | test_wilson |
| MAT-07 | AUC; Leave-One-Family-Out; Brier; log loss (exploratório) | step02.auc_table, lofo_table | test_lofo_no_leakage |
| MAT-12 | N_plan = N_valid + N_failed + N_pending + N_invalid | step02.ledger | verificação no relatório |

## 2. Rastreabilidade, hardware e perfil efetivo

Protocolo congelado `protocol/FROZEN_02.json` (SHA-256 `32690b3f24fb7e2b4fcd96e6c2e099b27d3f71ab7b696d5e9c6df75a8fafc37b`), versão `02-local-1.0.1`; pytest: código 0 — `107 passed in 5.18s`.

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

## 3. Planejado, concluído e falhas

| item | planejado | concluido | completed | failed | orfaos |
| --- | --- | --- | --- | --- | --- |
| gerações (504 = 480 + 12 + 12) | 504 | 504 | 504 | 0 | 0 |
| transformações estáticas | 432 | 432 | ND | ND | ND |

**Campanha anterior interrompida (preservada, não combinada):** `local_v1/02_cuda` (protocolo 02-local-1.0.0) terminou com 149 registros válidos após `PermissionError` (WinError 5) em `os.replace` dentro da pasta sincronizada pelo OneDrive (traceback em `traceback.txt` dela e D32). Esta campanha refez piloto e campanha completos sob o protocolo 02-local-1.0.1 (`run.atomic` com repetição); a comparação de `output_ids` entre as duas está no adendo estatístico.

Contabilidade MAT-12: N_plan = 504, N_valid = 504, N_failed = 0, N_pending = 0, N_invalid = 0.

Bloqueio/traceback:

```text
Nenhum
```

## 4. Verificações de integridade

| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| Revisão do modelo congelada | OK | 2e1fd397ee46e1388853d2af2c993145b0f1098a |
| Gerações válidas 504/504 | OK |  |
| run_id únicos e pertencentes ao plano | OK |  |
| Metadados (semente, cap, T, p, k, fase) iguais ao plano congelado | OK |  |
| Contabilidade: T_tot = T_in + T_out; T_out = \|output_ids\| (EOS incluído, sem padding); conteúdo = T_out − EOS | OK |  |
| EOS somente no último token e eos coerente | OK |  |
| T_out ≤ cap; truncado ⇔ sem EOS ⇔ T_out = cap sem EOS; stop_reason coerente | OK | 160 truncadas; 1 com EOS exatamente no limite |
| Sem IDs não mapeados na saída | OK |  |
| Truncamento nunca é sucesso | OK |  |
| Auditoria da política (HF scores × política independente) ≤ 2e−4, ou núcleo equivalente por empate/arredondamento | OK | máx. filter_delta 0.214; variantes de empate (posições) 4 |
| Greedy: scores = logits crus nos IDs mapeados; não mapeados −∞; token = argmax | OK | máx. 0.0 |
| Sem defaults ocultos: repetition_penalty = 1,0; num_beams = 1; use_model_defaults = False; T, p, k e semente = plano | OK |  |
| H_raw_first invariante ao sorteio para prefixo fixo (dispersão ≤ 1e-05) | OK | dispersão máx. 0 bits |
| Prefixo (input_ids) idêntico entre sementes da mesma tarefa | OK |  |
| Nenhum texto de referência/gabarito no prompt (prompt = texto do corpus renderizado) | OK | por construção: o prompt é task.text; target só é usado no avaliador e no diagnóstico estático |
| 432 transformações estáticas, combinações únicas | OK | 432 |
| Política independente × warpers reais do transformers (432): \|Δq\| ≤ 2e−4 ou núcleo equivalente por empate | OK | máx. \|Δq\| 0.0307; suportes diferentes 1; variantes de empate 1 |
| Massa não mapeada na cabeça crua registrada (0 ≤ m < 1) | OK | máx. 8.68e-07 |
| dH/dT analítica = diferença central (\|Δ\| ≤ 1e-09 + 1e-06·\|analítica\|) em 12 prompts × 6 T | OK | máx. erro relativo 5.86e-07 |
| H(T) não decrescente no suporte mapeado fixo (grade de 400 T em [0,05; 2]) | OK |  |
| H_raw estático (sem cache) = H_raw_first da geração (prefill), ≤ 0.01 bits | OK | máx. 0.00118 bits |
| Pré-teste de reprodutibilidade por semente (mesma semente, mesmo perfil): ids de saída idênticos | OK | 4/4; NÃO é promessa de reprodutibilidade bit a bit entre versões/hardware |
| MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid | OK | {"N_plan": 504, "N_valid": 504, "N_failed": 0, "N_pending": 0, "N_invalid": 0} |
| Sem intent órfão | OK |  |
| Identidade de variância total (ddof = 0): V_intra + V_entre = variância agrupada | OK | erro máx. 1.14e-13 |
| Efeito em T_tot = efeito em T_in + efeito em T_out (7 termos) | OK | erro máx. 3.55e-15 |
| Contrastes: implementação do Passo 02 = analysis_core.factorial (efeito = 2·média Ȳ_c s_c) | OK | 42 termos; erro máx. 0 |
| Matriz 8 tratamentos × 6 famílias × 10 sementes (480) e 12 + 12 diagnósticos | OK | {"main": 480, "baseline": 12, "cap_diagnostic": 12} |
| Figuras PNG+SVG com contagem de marcas verificada | OK | 13/13 |

Gates: 0 FALHA, 0 AVISO. AVISO nunca bloqueia e é reportado; a reprodutibilidade por semente é verificada no mesmo perfil e **não** é promessa bit a bit entre versões ou hardware.

## 5. Diagnóstico estático (432 transformações de 12 vetores de logits; sem geração)

Cada linha é uma transformação dos **mesmos 12 vetores** (um por prefixo), não uma observação independente. Massa removida sempre com denominador explícito: `mass_removed_topk` relativa a u (pós-máscara e T), `mass_removed_topp` relativa a v (pós-top-k), `mass_removed_total` relativa a u. `support_math` = |A_k ∩ A_p|; `support_eff64`/`support_eff32` = q > 0 em float64/float32 (efetivo sob *underflow*). p_ref é diagnóstico dependente do gabarito, nunca preditor.

Médias sobre os 12 prefixos (amplitude de H_filtered entre prefixos; Δ máx. contra os warpers reais do transformers):

| temperature | top_k | top_p | H_raw | H_mapped | H_T | H_topk | H_filtered | H_filtered_min | H_filtered_max | support_math | support_eff32 | mass_removed_total | hf_max_delta |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.1 | 0 | 0.8 | 2.51853 | 2.51852 | 0.25305 | 0.25305 | 0.143875 | 0 | 0.961438 | 1.16667 | 1.16667 | 0.0251224 | 1.11022e-16 |
| 0.1 | 0 | 1 | 2.51853 | 2.51852 | 0.25305 | 0.25305 | 0.25305 | 3.94628e-23 | 0.978319 | 151665 | 363.583 | 9.25186e-18 | 2.22045e-16 |
| 0.1 | 10 | 0.8 | 2.51853 | 2.51852 | 0.25305 | 0.25305 | 0.143875 | 0 | 0.961438 | 1.16667 | 1.16667 | 0.0251224 | 1.11022e-16 |
| 0.1 | 10 | 1 | 2.51853 | 2.51852 | 0.25305 | 0.25305 | 0.25305 | 3.94628e-23 | 0.978319 | 10.0833 | 10.0833 | 1.0709e-12 | 2.22045e-16 |
| 0.1 | 40 | 0.8 | 2.51853 | 2.51852 | 0.25305 | 0.25305 | 0.143875 | 0 | 0.961438 | 1.16667 | 1.16667 | 0.0251224 | 1.11022e-16 |
| 0.1 | 40 | 1 | 2.51853 | 2.51852 | 0.25305 | 0.25305 | 0.25305 | 3.94628e-23 | 0.978319 | 40.1667 | 39 | 9.25186e-18 | 2.22045e-16 |
| 0.3 | 0 | 0.8 | 2.51853 | 2.51852 | 0.588104 | 0.588104 | 0.319356 | 0 | 0.995611 | 1.33333 | 1.33333 | 0.0522576 | 3.04484e-07 |
| 0.3 | 0 | 1 | 2.51853 | 2.51852 | 0.588104 | 0.588104 | 0.588104 | 3.63311e-07 | 1.7728 | 151665 | 151648 | 7.40149e-17 | 3.17633e-07 |
| 0.3 | 10 | 0.8 | 2.51853 | 2.51852 | 0.588104 | 0.587251 | 0.319356 | 0 | 0.995611 | 1.33333 | 1.33333 | 0.0522576 | 3.04484e-07 |
| 0.3 | 10 | 1 | 2.51853 | 2.51852 | 0.588104 | 0.587251 | 0.587251 | 3.62878e-07 | 1.77044 | 10.0833 | 10.0833 | 5.72211e-05 | 3.17597e-07 |
| 0.3 | 40 | 0.8 | 2.51853 | 2.51852 | 0.588104 | 0.588103 | 0.319356 | 0 | 0.995611 | 1.33333 | 1.33333 | 0.0522576 | 3.04484e-07 |
| 0.3 | 40 | 1 | 2.51853 | 2.51852 | 0.588104 | 0.588103 | 0.588103 | 3.63311e-07 | 1.77279 | 40.1667 | 40.1667 | 2.89892e-08 | 3.17633e-07 |
| 0.6 | 0 | 0.8 | 2.51853 | 2.51852 | 1.22586 | 1.22586 | 0.66664 | 0 | 1.84221 | 2 | 2 | 0.0988192 | 1.83716e-07 |
| 0.6 | 0 | 1 | 2.51853 | 2.51852 | 1.22586 | 1.22586 | 1.22586 | 0.00385497 | 2.63129 | 151665 | 151665 | 1.11022e-16 | 1.60055e-07 |
| 0.6 | 10 | 0.8 | 2.51853 | 2.51852 | 1.22586 | 1.15757 | 0.637043 | 0 | 1.84221 | 1.91667 | 1.91667 | 0.107752 | 1.83716e-07 |
| 0.6 | 10 | 1 | 2.51853 | 2.51852 | 1.22586 | 1.15757 | 1.15757 | 0.00363645 | 2.45866 | 10.0833 | 10.0833 | 0.00744392 | 1.60533e-07 |
| 0.6 | 40 | 0.8 | 2.51853 | 2.51852 | 1.22586 | 1.22058 | 0.66664 | 0 | 1.84221 | 2 | 2 | 0.0988192 | 1.83716e-07 |
| 0.6 | 40 | 1 | 2.51853 | 2.51852 | 1.22586 | 1.22058 | 1.22058 | 0.0038395 | 2.60526 | 40.1667 | 40.1667 | 0.000331669 | 1.60071e-07 |
| 0.9 | 0 | 0.8 | 2.51853 | 2.51852 | 2.08583 | 2.08583 | 1.17216 | 0 | 2.45115 | 3.33333 | 3.33333 | 0.133013 | 2.52038e-07 |
| 0.9 | 0 | 1 | 2.51853 | 2.51852 | 2.08583 | 2.08583 | 2.08583 | 0.105494 | 4.0033 | 151665 | 151665 | 7.40149e-17 | 2.11805e-07 |
| 0.9 | 10 | 0.8 | 2.51853 | 2.51852 | 2.08583 | 1.65693 | 1.07816 | 0 | 2.2063 | 2.83333 | 2.83333 | 0.15501 | 2.52038e-07 |
| 0.9 | 10 | 1 | 2.51853 | 2.51852 | 2.08583 | 1.65693 | 1.65693 | 0.0777938 | 2.79857 | 10.0833 | 10.0833 | 0.0500165 | 2.2048e-07 |
| 0.9 | 40 | 0.8 | 2.51853 | 2.51852 | 2.08583 | 1.92747 | 1.16075 | 0 | 2.4451 | 3.25 | 3.25 | 0.135341 | 2.52038e-07 |
| 0.9 | 40 | 1 | 2.51853 | 2.51852 | 2.08583 | 1.92747 | 1.92747 | 0.0947719 | 3.46287 | 40.1667 | 40.1667 | 0.0119497 | 2.12647e-07 |
| 1 | 0 | 0.8 | 2.51853 | 2.51852 | 2.51852 | 2.51852 | 1.4192 | 0 | 2.95506 | 4.83333 | 4.83333 | 0.142374 | 0.0306923 |
| 1 | 0 | 1 | 2.51853 | 2.51852 | 2.51852 | 2.51852 | 2.51852 | 0.227777 | 4.90099 | 151665 | 151665 | 6.4763e-17 | 2.81997e-14 |
| 1 | 10 | 0.8 | 2.51853 | 2.51852 | 2.51852 | 1.80189 | 1.13115 | 0 | 2.22681 | 2.91667 | 2.91667 | 0.200439 | 5.55112e-17 |
| 1 | 10 | 1 | 2.51853 | 2.51852 | 2.51852 | 1.80189 | 1.80189 | 0.142041 | 2.87198 | 10.0833 | 10.0833 | 0.0794905 | 1.11022e-16 |
| 1 | 40 | 0.8 | 2.51853 | 2.51852 | 2.51852 | 2.16583 | 1.29683 | 0 | 2.60204 | 3.83333 | 3.83333 | 0.165305 | 5.55112e-17 |
| 1 | 40 | 1 | 2.51853 | 2.51852 | 2.51852 | 2.16583 | 2.16583 | 0.18292 | 3.73375 | 40.1667 | 40.1667 | 0.026968 | 4.44089e-16 |
| 1.3 | 0 | 0.8 | 2.51853 | 2.51852 | 4.98746 | 4.98746 | 2.83169 | 0 | 6.81614 | 273.333 | 273.333 | 0.187345 | 1.1461e-07 |
| 1.3 | 0 | 1 | 2.51853 | 2.51852 | 4.98746 | 4.98746 | 4.98746 | 1.75428 | 9.31016 | 151665 | 151665 | 8.32667e-17 | 1.21609e-07 |
| 1.3 | 10 | 0.8 | 2.51853 | 2.51852 | 4.98746 | 2.17524 | 1.40302 | 0 | 2.51621 | 3.58333 | 3.58333 | 0.372443 | 9.77891e-08 |
| 1.3 | 10 | 1 | 2.51853 | 2.51852 | 4.98746 | 2.17524 | 2.17524 | 0.475356 | 3.02306 | 10.0833 | 10.0833 | 0.251575 | 1.1488e-07 |
| 1.3 | 40 | 0.8 | 2.51853 | 2.51852 | 4.98746 | 2.85333 | 1.83243 | 0 | 3.41516 | 6.5 | 6.5 | 0.30344 | 9.30225e-08 |
| 1.3 | 40 | 1 | 2.51853 | 2.51852 | 4.98746 | 2.85333 | 2.85333 | 0.712559 | 4.32583 | 40.1667 | 40.1667 | 0.162443 | 1.12971e-07 |

Derivada e monotonicidade (suporte mapeado fixo, k = 0, p = 1):

| temperature | prefixos | erro_relativo_max | dH_dT_medio |
| --- | --- | --- | --- |
| 0.1 | 12 | 4.07037e-07 | 1.80079 |
| 0.3 | 12 | 5.86128e-07 | 1.86026 |
| 0.6 | 12 | 7.04573e-08 | 2.36749 |
| 0.9 | 12 | 5.7489e-08 | 3.74751 |
| 1 | 12 | 7.26591e-08 | 5.00754 |
| 1.3 | 12 | 5.16532e-08 | 12.0216 |

| task_id | grid_min | grid_max | n_grid | monotone_nondecreasing | H_at_min | H_at_max |
| --- | --- | --- | --- | --- | --- | --- |
| F01C_EN_concise | 0.05 | 2 | 400 | True | 0.2847 | 15.4422 |
| F01C_EN_detailed | 0.05 | 2 | 400 | True | 4.36029e-27 | 15.4619 |
| F04_EN_concise | 0.05 | 2 | 400 | True | 2.11358e-10 | 12.7877 |
| F04_EN_detailed | 0.05 | 2 | 400 | True | 1.80767e-16 | 14.1935 |
| DOE_F07_EN_concise_digits | 0.05 | 2 | 400 | True | 3.09262e-12 | 14.1339 |
| DOE_F07_EN_detailed_digits | 0.05 | 2 | 400 | True | 0.0965135 | 13.656 |
| DOE_F08_EN_concise_digits | 0.05 | 2 | 400 | True | 6.28075e-05 | 14.562 |
| DOE_F08_EN_detailed_digits | 0.05 | 2 | 400 | True | 0.857464 | 14.3604 |
| F10_EN_concise | 0.05 | 2 | 400 | True | 0.387455 | 14.7207 |
| F10_EN_detailed | 0.05 | 2 | 400 | True | 3.58302e-47 | 14.15 |
| F12_EN_concise | 0.05 | 2 | 400 | True | 3.46689e-11 | 12.6996 |
| F12_EN_detailed | 0.05 | 2 | 400 | True | 2.37756e-07 | 13.8491 |

Tabela completa das 432 linhas: `static_logits.csv` (e em §14); logits iniciais preservados em `static_evidence/initial_logits.npz` (float32, `np.savez_compressed`).

# Parte B — Campanha de geração

## 6. Resultados

### 6.1 Células família × tratamento (48; n = 10 sementes; Wilson 95 % descritivo e condicional)

| task_id | family | style | temperature | top_p | n_planned | n_complete | n_eligible | sem_correct | sem_incorrect | sem_ND | strict_k | strict_rate | strict_wilson_lo | strict_wilson_hi | norm_k | norm_rate | norm_wilson_lo | norm_wilson_hi | tokens_mean | tokens_median | tokens_sd_ddof1 | tokens_var_ddof0 | tokens_var_ddof1 | tokens_q05 | tokens_q25 | tokens_q75 | tokens_q95 | tokens_min | tokens_max | T_in | T_out_mean | truncated | cap_freq | eos_at_cap | H_policy_mean | H_raw_first | seconds_median | eval_seconds_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01C_EN_concise | F01C | concise | 0.3 | 0.8 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 98 | 98 | 0 | 0 | 0 | 98 | 98 | 98 | 98 | 98 | 98 | 50 | 48 | 10 | 1 | 0 | 0.104339 | 4.90103 | 0.953128 | 3.727e-05 |
| F01C_EN_concise | F01C | concise | 0.3 | 1 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 98 | 98 | 0 | 0 | 0 | 98 | 98 | 98 | 98 | 98 | 98 | 50 | 48 | 10 | 1 | 0 | 0.222909 | 4.90103 | 0.948689 | 4.638e-05 |
| F01C_EN_concise | F01C | concise | 0.9 | 0.8 | 10 | 10 | 10 | 2 | 2 | 6 | 2 | 0.2 | 0.0566822 | 0.509838 | 2 | 0.2 | 0.0566822 | 0.509838 | 80 | 98 | 23.2475 | 486.4 | 540.444 | 52 | 54 | 98 | 98 | 52 | 98 | 50 | 30 | 6 | 0.6 | 0 | 0.583895 | 4.90103 | 0.945896 | 4.488e-05 |
| F01C_EN_concise | F01C | concise | 0.9 | 1 | 10 | 10 | 10 | 2 | 0 | 8 | 2 | 0.2 | 0.0566822 | 0.509838 | 2 | 0.2 | 0.0566822 | 0.509838 | 82.7 | 98 | 20.9658 | 395.61 | 439.567 | 53.45 | 60 | 98 | 98 | 53 | 98 | 50 | 32.7 | 6 | 0.6 | 0 | 0.978607 | 4.90103 | 0.909567 | 4.812e-05 |
| F01C_EN_detailed | F01C | detailed | 0.3 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 73 | 73 | 0 | 0 | 0 | 73 | 73 | 73 | 73 | 73 | 73 | 69 | 4 | 0 | 0 | 0 | 0 | 1.85613 | 0.0871301 | 4.337e-05 |
| F01C_EN_detailed | F01C | detailed | 0.3 | 1 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 73 | 73 | 0 | 0 | 0 | 73 | 73 | 73 | 73 | 73 | 73 | 69 | 4 | 0 | 0 | 0 | 0.000162318 | 1.85613 | 0.0841237 | 3.948e-05 |
| F01C_EN_detailed | F01C | detailed | 0.9 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 73 | 73 | 0 | 0 | 0 | 73 | 73 | 73 | 73 | 73 | 73 | 69 | 4 | 0 | 0 | 0 | 0 | 1.85613 | 0.0857419 | 4.588e-05 |
| F01C_EN_detailed | F01C | detailed | 0.9 | 1 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 73 | 73 | 0 | 0 | 0 | 73 | 73 | 73 | 73 | 73 | 73 | 69 | 4 | 0 | 0 | 0 | 0.275447 | 1.85613 | 0.0881837 | 4.355e-05 |
| F04_EN_concise | F04 | concise | 0.3 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0.277533 | 10 | 1 | 0.722467 | 1 | 60 | 60 | 0 | 0 | 0 | 60 | 60 | 60 | 60 | 60 | 60 | 46 | 14 | 0 | 0 | 0 | 0 | 1.30127 | 0.290999 | 6.276e-05 |
| F04_EN_concise | F04 | concise | 0.3 | 1 | 10 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0.277533 | 10 | 1 | 0.722467 | 1 | 60 | 60 | 0 | 0 | 0 | 60 | 60 | 60 | 60 | 60 | 60 | 46 | 14 | 0 | 0 | 0 | 0.0130568 | 1.30127 | 0.287613 | 6.004e-05 |
| F04_EN_concise | F04 | concise | 0.9 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 2 | 0.2 | 0.0566822 | 0.509838 | 10 | 1 | 0.722467 | 1 | 59 | 60 | 2.16025 | 4.2 | 4.66667 | 54.9 | 60 | 60 | 60 | 54 | 60 | 46 | 13 | 0 | 0 | 0 | 0.0742688 | 1.30127 | 0.289671 | 6.06e-05 |
| F04_EN_concise | F04 | concise | 0.9 | 1 | 10 | 10 | 10 | 9 | 0 | 1 | 1 | 0.1 | 0.0178762 | 0.40415 | 9 | 0.9 | 0.59585 | 0.982124 | 58.8 | 60 | 2.14994 | 4.16 | 4.62222 | 54.9 | 58.5 | 60 | 60 | 54 | 60 | 46 | 12.8 | 0 | 0 | 0 | 0.156773 | 1.30127 | 0.284519 | 5.595e-05 |
| F04_EN_detailed | F04 | detailed | 0.3 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0.277533 | 10 | 1 | 0.722467 | 1 | 70 | 70 | 0 | 0 | 0 | 70 | 70 | 70 | 70 | 70 | 70 | 58 | 12 | 0 | 0 | 0 | 0 | 1.23458 | 0.254213 | 7.035e-05 |
| F04_EN_detailed | F04 | detailed | 0.3 | 1 | 10 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0.277533 | 10 | 1 | 0.722467 | 1 | 70.2 | 70 | 0.632456 | 0.36 | 0.4 | 70 | 70 | 70 | 71.1 | 70 | 72 | 58 | 12.2 | 0 | 0 | 0 | 0.0558642 | 1.23458 | 0.252313 | 5.811e-05 |
| F04_EN_detailed | F04 | detailed | 0.9 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0.277533 | 10 | 1 | 0.722467 | 1 | 71 | 71 | 1.05409 | 1 | 1.11111 | 70 | 70 | 72 | 72 | 70 | 72 | 58 | 13 | 0 | 0 | 0 | 0.0737201 | 1.23458 | 0.28003 | 5.58e-05 |
| F04_EN_detailed | F04 | detailed | 0.9 | 1 | 10 | 10 | 10 | 10 | 0 | 0 | 1 | 0.1 | 0.0178762 | 0.40415 | 10 | 1 | 0.722467 | 1 | 70 | 70 | 1.63299 | 2.4 | 2.66667 | 67.8 | 70 | 70 | 72 | 66 | 72 | 58 | 12 | 0 | 0 | 0 | 0.16864 | 1.23458 | 0.253322 | 5.304e-05 |
| DOE_F07_EN_concise_digits | F07 | concise | 0.3 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 52 | 52 | 0 | 0 | 0 | 52 | 52 | 52 | 52 | 52 | 52 | 50 | 2 | 0 | 0 | 0 | 0 | 1.36532 | 0.0463594 | 4.813e-05 |
| DOE_F07_EN_concise_digits | F07 | concise | 0.3 | 1 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 52 | 52 | 0 | 0 | 0 | 52 | 52 | 52 | 52 | 52 | 52 | 50 | 2 | 0 | 0 | 0 | 0.0297515 | 1.36532 | 0.0433922 | 4.76e-05 |
| DOE_F07_EN_concise_digits | F07 | concise | 0.9 | 0.8 | 10 | 10 | 10 | 8 | 2 | 0 | 8 | 0.8 | 0.490162 | 0.943318 | 8 | 0.8 | 0.490162 | 0.943318 | 52 | 52 | 0 | 0 | 0 | 52 | 52 | 52 | 52 | 52 | 52 | 50 | 2 | 0 | 0 | 0 | 0.313011 | 1.36532 | 0.0448533 | 5.171e-05 |
| DOE_F07_EN_concise_digits | F07 | concise | 0.9 | 1 | 10 | 10 | 10 | 8 | 2 | 0 | 8 | 0.8 | 0.490162 | 0.943318 | 8 | 0.8 | 0.490162 | 0.943318 | 52 | 52 | 0 | 0 | 0 | 52 | 52 | 52 | 52 | 52 | 52 | 50 | 2 | 0 | 0 | 0 | 0.724072 | 1.36532 | 0.0442968 | 6.308e-05 |
| DOE_F07_EN_detailed_digits | F07 | detailed | 0.3 | 0.8 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 106 | 106 | 0 | 0 | 0 | 106 | 106 | 106 | 106 | 106 | 106 | 58 | 48 | 10 | 1 | 0 | 0.0441314 | 3.1237 | 0.968728 | 4.956e-05 |
| DOE_F07_EN_detailed_digits | F07 | detailed | 0.3 | 1 | 10 | 10 | 10 | 1 | 0 | 9 | 1 | 0.1 | 0.0178762 | 0.40415 | 1 | 0.1 | 0.0178762 | 0.40415 | 101.4 | 106 | 14.5465 | 190.44 | 211.6 | 80.7 | 106 | 106 | 106 | 60 | 106 | 58 | 43.4 | 9 | 0.9 | 0 | 0.15261 | 3.1237 | 0.944766 | 3.532e-05 |
| DOE_F07_EN_detailed_digits | F07 | detailed | 0.9 | 0.8 | 10 | 10 | 10 | 0 | 2 | 8 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 94.9 | 106 | 19.3244 | 336.09 | 373.433 | 60 | 91.75 | 106 | 106 | 60 | 106 | 58 | 36.9 | 7 | 0.7 | 0 | 0.453625 | 3.1237 | 0.938593 | 5.444e-05 |
| DOE_F07_EN_detailed_digits | F07 | detailed | 0.9 | 1 | 10 | 10 | 10 | 0 | 2 | 8 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 93.6 | 106 | 20.3262 | 371.84 | 413.156 | 60 | 82 | 106 | 106 | 60 | 106 | 58 | 35.6 | 6 | 0.6 | 1 | 0.789032 | 3.1237 | 0.924523 | 3.815e-05 |
| DOE_F08_EN_concise_digits | F08 | concise | 0.3 | 0.8 | 10 | 10 | 10 | 0 | 1 | 9 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 61.1 | 62 | 2.02485 | 3.69 | 4.1 | 57.35 | 62 | 62 | 62 | 56 | 62 | 52 | 9.1 | 0 | 0 | 0 | 0.0942878 | 3.91972 | 0.21003 | 5.407e-05 |
| DOE_F08_EN_concise_digits | F08 | concise | 0.3 | 1 | 10 | 10 | 10 | 1 | 0 | 9 | 1 | 0.1 | 0.0178762 | 0.40415 | 1 | 0.1 | 0.0178762 | 0.40415 | 72.9 | 62 | 18.7643 | 316.89 | 352.1 | 59.25 | 62 | 90.5 | 100 | 57 | 100 | 52 | 20.9 | 3 | 0.3 | 0 | 0.239255 | 3.91972 | 0.215299 | 3.582e-05 |
| DOE_F08_EN_concise_digits | F08 | concise | 0.9 | 0.8 | 10 | 10 | 10 | 4 | 3 | 3 | 3 | 0.3 | 0.107791 | 0.603222 | 3 | 0.3 | 0.107791 | 0.603222 | 64.2 | 60 | 8.9542 | 72.16 | 80.1778 | 56.45 | 57 | 71 | 77.05 | 56 | 82 | 52 | 12.2 | 0 | 0 | 0 | 0.836207 | 3.91972 | 0.168243 | 9.079e-05 |
| DOE_F08_EN_concise_digits | F08 | concise | 0.9 | 1 | 10 | 10 | 10 | 2 | 3 | 5 | 2 | 0.2 | 0.0566822 | 0.509838 | 2 | 0.2 | 0.0566822 | 0.509838 | 72.5 | 66 | 19.9179 | 357.05 | 396.722 | 54 | 57 | 92.75 | 100 | 54 | 100 | 52 | 20.5 | 3 | 0.3 | 0 | 1.1838 | 3.91972 | 0.28763 | 7.517e-05 |
| DOE_F08_EN_detailed_digits | F08 | detailed | 0.3 | 0.8 | 10 | 10 | 10 | 1 | 4 | 5 | 1 | 0.1 | 0.0178762 | 0.40415 | 1 | 0.1 | 0.0178762 | 0.40415 | 84.4 | 73 | 20.6677 | 384.44 | 427.156 | 65.9 | 67 | 108 | 108 | 65 | 108 | 60 | 24.4 | 4 | 0.4 | 0 | 0.361409 | 3.26402 | 0.276882 | 5.258e-05 |
| DOE_F08_EN_detailed_digits | F08 | detailed | 0.3 | 1 | 10 | 10 | 10 | 1 | 3 | 6 | 1 | 0.1 | 0.0178762 | 0.40415 | 1 | 0.1 | 0.0178762 | 0.40415 | 90.9 | 108 | 22.0779 | 438.69 | 487.433 | 65 | 65.25 | 108 | 108 | 65 | 108 | 60 | 30.9 | 6 | 0.6 | 0 | 0.433884 | 3.26402 | 0.91344 | 6.684e-05 |
| DOE_F08_EN_detailed_digits | F08 | detailed | 0.9 | 0.8 | 10 | 10 | 10 | 2 | 1 | 7 | 2 | 0.2 | 0.0566822 | 0.509838 | 2 | 0.2 | 0.0566822 | 0.509838 | 89.1 | 93 | 20.3604 | 373.09 | 414.544 | 65 | 69.25 | 108 | 108 | 65 | 108 | 60 | 29.1 | 5 | 0.5 | 0 | 0.538012 | 3.26402 | 0.66463 | 4.561e-05 |
| DOE_F08_EN_detailed_digits | F08 | detailed | 0.9 | 1 | 10 | 10 | 10 | 0 | 1 | 9 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 97.6 | 108 | 16.985 | 259.64 | 288.489 | 70.15 | 86.25 | 108 | 108 | 67 | 108 | 60 | 37.6 | 7 | 0.7 | 0 | 0.72366 | 3.26402 | 0.941472 | 4.267e-05 |
| F10_EN_concise | F10 | concise | 0.3 | 0.8 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 76.9 | 81.5 | 9.53881 | 81.89 | 90.9889 | 63.6 | 69 | 85 | 85 | 60 | 85 | 37 | 39.9 | 5 | 0.5 | 0 | 0.239484 | 4.53159 | 0.891724 | 3.078e-05 |
| F10_EN_concise | F10 | concise | 0.3 | 1 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 59.6 | 53.5 | 13.93 | 174.64 | 194.044 | 48.8 | 51 | 59.75 | 85 | 47 | 85 | 37 | 22.6 | 2 | 0.2 | 0 | 0.479186 | 4.53159 | 0.375669 | 4.5e-05 |
| F10_EN_concise | F10 | concise | 0.9 | 0.8 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 74.4 | 85 | 16.8865 | 256.64 | 285.156 | 48.8 | 60 | 85 | 85 | 47 | 85 | 37 | 37.4 | 6 | 0.6 | 0 | 0.625479 | 4.53159 | 0.951993 | 4.292e-05 |
| F10_EN_concise | F10 | concise | 0.9 | 1 | 10 | 10 | 10 | 1 | 0 | 9 | 1 | 0.1 | 0.0178762 | 0.40415 | 1 | 0.1 | 0.0178762 | 0.40415 | 69.2 | 79.5 | 18.8373 | 319.36 | 354.844 | 42.6 | 51.75 | 85 | 85 | 39 | 85 | 37 | 32.2 | 5 | 0.5 | 0 | 1.4316 | 4.53159 | 0.837272 | 3.308e-05 |
| F10_EN_detailed | F10 | detailed | 0.3 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 49 | 49 | 0 | 0 | 0 | 49 | 49 | 49 | 49 | 49 | 49 | 47 | 2 | 0 | 0 | 0 | 0 | 0.22778 | 0.0437949 | 5.868e-05 |
| F10_EN_detailed | F10 | detailed | 0.3 | 1 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 49 | 49 | 0 | 0 | 0 | 49 | 49 | 49 | 49 | 49 | 49 | 47 | 2 | 0 | 0 | 0 | 1.92586e-07 | 0.22778 | 0.044207 | 6.528e-05 |
| F10_EN_detailed | F10 | detailed | 0.9 | 0.8 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 49 | 49 | 0 | 0 | 0 | 49 | 49 | 49 | 49 | 49 | 49 | 47 | 2 | 0 | 0 | 0 | 0 | 0.22778 | 0.045138 | 4.544e-05 |
| F10_EN_detailed | F10 | detailed | 0.9 | 1 | 10 | 10 | 10 | 10 | 0 | 0 | 10 | 1 | 0.722467 | 1 | 10 | 1 | 0.722467 | 1 | 49 | 49 | 0 | 0 | 0 | 49 | 49 | 49 | 49 | 49 | 49 | 47 | 2 | 0 | 0 | 0 | 0.0631979 | 0.22778 | 0.0448376 | 3.735e-05 |
| F12_EN_concise | F12 | concise | 0.3 | 0.8 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 88 | 88 | 0 | 0 | 0 | 88 | 88 | 88 | 88 | 88 | 88 | 40 | 48 | 10 | 1 | 0 | 0.154699 | 1.35011 | 0.950864 | 7.679e-05 |
| F12_EN_concise | F12 | concise | 0.3 | 1 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 88 | 88 | 0 | 0 | 0 | 88 | 88 | 88 | 88 | 88 | 88 | 40 | 48 | 10 | 1 | 0 | 0.308676 | 1.35011 | 0.94625 | 5.641e-05 |
| F12_EN_concise | F12 | concise | 0.9 | 0.8 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 88 | 88 | 0 | 0 | 0 | 88 | 88 | 88 | 88 | 88 | 88 | 40 | 48 | 10 | 1 | 0 | 0.558444 | 1.35011 | 0.970005 | 7.004e-05 |
| F12_EN_concise | F12 | concise | 0.9 | 1 | 10 | 10 | 10 | 0 | 0 | 10 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 88 | 88 | 0 | 0 | 0 | 88 | 88 | 88 | 88 | 88 | 88 | 40 | 48 | 10 | 1 | 0 | 1.14526 | 1.35011 | 0.931666 | 5.985e-05 |
| F12_EN_detailed | F12 | detailed | 0.3 | 0.8 | 10 | 10 | 10 | 0 | 10 | 0 | 0 | 0 | 0 | 0.277533 | 0 | 0 | 0 | 0.277533 | 65.5 | 65.5 | 0.527046 | 0.25 | 0.277778 | 65 | 65 | 66 | 66 | 65 | 66 | 52 | 13.5 | 0 | 0 | 0 | 0.113484 | 3.14836 | 0.280559 | 5.409e-05 |
| F12_EN_detailed | F12 | detailed | 0.3 | 1 | 10 | 10 | 10 | 1 | 9 | 0 | 0 | 0 | 0 | 0.277533 | 1 | 0.1 | 0.0178762 | 0.40415 | 64.7 | 65 | 2.11082 | 4.01 | 4.45556 | 61.7 | 65 | 65 | 66.55 | 59 | 67 | 52 | 12.7 | 0 | 0 | 0 | 0.160657 | 3.14836 | 0.266245 | 6.143e-05 |
| F12_EN_detailed | F12 | detailed | 0.9 | 0.8 | 10 | 10 | 10 | 3 | 6 | 1 | 0 | 0 | 0 | 0.277533 | 3 | 0.3 | 0.107791 | 0.603222 | 65.5 | 65 | 8.10007 | 59.05 | 65.6111 | 59 | 60.5 | 65 | 77.55 | 59 | 87 | 52 | 13.5 | 0 | 0 | 0 | 0.366296 | 3.14836 | 0.269565 | 5.525e-05 |
| F12_EN_detailed | F12 | detailed | 0.9 | 1 | 10 | 10 | 10 | 1 | 2 | 7 | 0 | 0 | 0 | 0.277533 | 1 | 0.1 | 0.0178762 | 0.40415 | 86.5 | 95 | 16.5345 | 246.05 | 273.389 | 62.6 | 70.75 | 100 | 100 | 59 | 100 | 52 | 34.5 | 5 | 0.5 | 0 | 0.845212 | 3.14836 | 0.821798 | 6.313e-05 |

### 6.2 Tratamentos (8): micro, macro, variância e custo por sucesso

Pesos de família iguais (w = 1/6). Variância com divisor n (ddof = 0) reproduz a identidade; ddof = 1 é reportada à parte. CPS = ΣT_tot/Σ sucessos (ND se Σ sucessos = 0), E1000 = 1000·Σ sucessos/ΣT_tot; estrito e normalizado separados.

| style | temperature | top_p | n | n_eligible | mean_tokens | mean_T_out | strict_k | strict_micro | strict_macro | strict_wilson_lo | strict_wilson_hi | CPS_strict | E1000_strict | norm_k | norm_micro | norm_macro | norm_wilson_lo | norm_wilson_hi | CPS_norm | E1000_norm | truncated | p_truncated | sem_ND | H_policy_mean | G | weights | V_intra_ddof0 | V_between | Var_total | V_intra_ddof1 | Var_total_ddof1 | identity_error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| concise | 0.3 | 0.8 | 60 | 60 | 72.6667 | 26.8333 | 10 | 0.166667 | 0.166667 | 0.0931318 | 0.280316 | 436 | 2.29358 | 20 | 0.333333 | 0.333333 | 0.227293 | 0.459431 | 218 | 4.58716 | 25 | 0.416667 | 39 | 0.0988016 | 6 | equal 1/G | 14.2633 | 269.359 | 283.622 | 15.8481 | 285.207 | 5.68434e-14 |
| concise | 0.3 | 1 | 60 | 60 | 71.75 | 25.9167 | 11 | 0.183333 | 0.183333 | 0.105578 | 0.299198 | 391.364 | 2.55517 | 21 | 0.35 | 0.35 | 0.241678 | 0.476374 | 205 | 4.87805 | 25 | 0.416667 | 39 | 0.215472 | 6 | equal 1/G | 81.9217 | 271.699 | 353.621 | 91.0241 | 362.723 | 0 |
| concise | 0.9 | 0.8 | 60 | 60 | 69.6 | 23.7667 | 15 | 0.25 | 0.25 | 0.157765 | 0.372321 | 278.4 | 3.59195 | 23 | 0.383333 | 0.383333 | 0.270883 | 0.509824 | 181.565 | 5.50766 | 22 | 0.366667 | 29 | 0.498551 | 6 | equal 1/G | 136.567 | 153.507 | 290.073 | 151.741 | 305.247 | 1.13687e-13 |
| concise | 0.9 | 1 | 60 | 60 | 70.5333 | 24.7 | 14 | 0.233333 | 0.233333 | 0.144396 | 0.354363 | 302.286 | 3.30813 | 22 | 0.366667 | 0.366667 | 0.256209 | 0.49317 | 192.364 | 5.19849 | 24 | 0.4 | 33 | 0.936686 | 6 | equal 1/G | 179.363 | 156.652 | 336.016 | 199.293 | 355.945 | 0 |
| detailed | 0.3 | 0.8 | 60 | 60 | 74.65 | 17.3167 | 21 | 0.35 | 0.35 | 0.241678 | 0.476374 | 213.286 | 4.68855 | 31 | 0.516667 | 0.516667 | 0.393078 | 0.63825 | 144.484 | 6.92119 | 14 | 0.233333 | 15 | 0.086504 | 6 | equal 1/G | 64.115 | 307.312 | 371.428 | 71.2389 | 378.551 | 0 |
| detailed | 0.3 | 1 | 60 | 60 | 74.8667 | 17.5333 | 22 | 0.366667 | 0.366667 | 0.256209 | 0.49317 | 204.182 | 4.8976 | 33 | 0.55 | 0.55 | 0.424919 | 0.669063 | 136.121 | 7.34639 | 15 | 0.25 | 15 | 0.133863 | 6 | equal 1/G | 105.583 | 293.132 | 398.716 | 117.315 | 410.447 | 5.68434e-14 |
| detailed | 0.9 | 0.8 | 60 | 60 | 73.75 | 16.4167 | 22 | 0.366667 | 0.366667 | 0.256209 | 0.49317 | 201.136 | 4.97175 | 35 | 0.583333 | 0.583333 | 0.457281 | 0.699357 | 126.429 | 7.9096 | 12 | 0.2 | 16 | 0.238609 | 6 | equal 1/G | 128.205 | 228.616 | 356.821 | 142.45 | 371.066 | 0 |
| detailed | 0.9 | 1 | 60 | 60 | 78.2833 | 20.95 | 21 | 0.35 | 0.35 | 0.241678 | 0.476374 | 223.667 | 4.47094 | 31 | 0.516667 | 0.516667 | 0.393078 | 0.63825 | 151.516 | 6.59996 | 18 | 0.3 | 24 | 0.477531 | 6 | equal 1/G | 146.655 | 271.548 | 418.203 | 162.95 | 434.498 | 1.13687e-13 |

### 6.3 Contrastes fatoriais estilo × T × p

Codificação: S (concise = −1, detailed = +1), T (0,3 = −1, 0,9 = +1), P (0,8 = −1, 1,0 = +1). Effect_A = 2·média_c(Ȳ_c s_A,c); β = Effect/2. Sucesso em pontos percentuais. Efeito de S **inclui a redação** (comprimento e conteúdo do prompt), não é efeito isolado de comprimento. Intervalo = *bootstrap* exploratório (B = 2000) sobre sementes dentro de cada célula (a semente é distinta por célula); o intervalo do efeito médio reflete só a variabilidade entre sementes, condicional às 6 famílias escolhidas; n_pos/n_neg contam famílias.

Efeito médio entre famílias (pesos iguais):

| term | metric | families | mean_effect | sd_family | min_effect | max_effect | n_pos | n_neg | n_zero | boot_lo | boot_hi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S | H_policy_mean | 6 | -0.203251 | 0.289214 | -0.678138 | 0.0931411 | 2 | 4 | 0 | -0.241039 | -0.165279 |
| T | H_policy_mean | 6 | 0.404184 | 0.170285 | 0.10112 | 0.544425 | 6 | 0 | 0 | 0.367446 | 0.445821 |
| P | H_policy_mean | 6 | 0.210272 | 0.0880064 | 0.0615862 | 0.316721 | 6 | 0 | 0 | 0.172663 | 0.249114 |
| ST | H_policy_mean | 6 | -0.156297 | 0.149391 | -0.318803 | 0.00964614 | 1 | 5 | 0 | -0.194643 | -0.117772 |
| SP | H_policy_mean | 6 | -0.0671313 | 0.0931081 | -0.245657 | 0.0138058 | 2 | 4 | 0 | -0.107362 | -0.0299074 |
| TP | H_policy_mean | 6 | 0.128257 | 0.0661687 | 0.0271256 | 0.216146 | 6 | 0 | 0 | 0.0895163 | 0.168002 |
| STP | H_policy_mean | 6 | -0.0324754 | 0.0480555 | -0.125805 | -0.000214468 | 0 | 6 | 0 | -0.0706502 | 0.0072694 |
| S | normalized_success_pp | 6 | 18.3333 | 68.4592 | -87.5 | 97.5 | 4 | 2 | 0 | 14.5833 | 22.0833 |
| T | normalized_success_pp | 6 | 2.5 | 8.80341 | -12.5 | 10 | 4 | 2 | 0 | -1.25 | 6.25 |
| P | normalized_success_pp | 6 | -0.833333 | 3.02765 | -5 | 2.5 | 2 | 3 | 1 | -4.59375 | 2.91667 |
| ST | normalized_success_pp | 6 | -0.833333 | 8.01041 | -10 | 7.5 | 3 | 3 | 0 | -4.58333 | 2.91667 |
| SP | normalized_success_pp | 6 | -0.833333 | 3.02765 | -5 | 2.5 | 2 | 3 | 1 | -4.58333 | 2.91667 |
| TP | normalized_success_pp | 6 | -3.33333 | 4.65475 | -10 | 2.5 | 1 | 4 | 1 | -7.08333 | 0.416667 |
| STP | normalized_success_pp | 6 | -1.66667 | 3.41565 | -7.5 | 2.5 | 1 | 3 | 2 | -5.41667 | 2.08333 |
| S | output_tokens | 6 | -7.25 | 30.091 | -35.675 | 38.975 | 2 | 4 | 0 | -9.20021 | -5.41594 |
| T | output_tokens | 6 | -0.441667 | 5.21272 | -8.325 | 5.45 | 3 | 3 | 0 | -2.27917 | 1.37969 |
| P | output_tokens | 6 | 1.19167 | 5.06591 | -5.625 | 8.775 | 3 | 3 | 0 | -0.65875 | 3.06677 |
| ST | output_tokens | 6 | 1.7 | 4.7421 | -4.725 | 8.325 | 4 | 2 | 0 | -0.104271 | 3.45844 |
| SP | output_tokens | 6 | 1.18333 | 3.2564 | -1.475 | 5.625 | 2 | 4 | 0 | -0.716771 | 3.04594 |
| TP | output_tokens | 6 | 1.54167 | 2.28 | -0.375 | 5.45 | 4 | 2 | 0 | -0.275625 | 3.40031 |
| STP | output_tokens | 6 | 0.616667 | 2.81641 | -3.025 | 5.45 | 3 | 3 | 0 | -1.20854 | 2.5251 |
| S | prompt_tokens | 6 | 11.5 | 4.08656 | 8 | 19 | 6 | 0 | 0 | 11.5 | 11.5 |
| T | prompt_tokens | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| P | prompt_tokens | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| ST | prompt_tokens | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| SP | prompt_tokens | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| TP | prompt_tokens | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| STP | prompt_tokens | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| S | success_pp | 6 | 15 | 69.2279 | -87.5 | 97.5 | 2 | 3 | 1 | 11.25 | 18.75 |
| T | success_pp | 6 | 3.33333 | 8.89757 | -12.5 | 10 | 4 | 1 | 1 | -0.416667 | 7.08333 |
| P | success_pp | 6 | 0 | 2.73861 | -5 | 2.5 | 2 | 1 | 3 | -3.75 | 3.33333 |
| ST | success_pp | 6 | -3.33333 | 6.6458 | -10 | 7.5 | 1 | 4 | 1 | -7.08333 | 0.416667 |
| SP | success_pp | 6 | 0 | 3.53553 | -5 | 5 | 2 | 2 | 2 | -3.75 | 3.75 |
| TP | success_pp | 6 | -1.66667 | 4.37798 | -10 | 2.5 | 1 | 2 | 3 | -5.41667 | 2.08333 |
| STP | success_pp | 6 | 0 | 2.73861 | -2.5 | 5 | 1 | 2 | 3 | -3.75 | 3.75 |
| S | total_tokens | 6 | 4.25 | 27.4284 | -21.025 | 46.975 | 3 | 3 | 0 | 2.35417 | 6.0626 |
| T | total_tokens | 6 | -0.441667 | 5.21272 | -8.325 | 5.45 | 3 | 3 | 0 | -2.2376 | 1.37948 |
| P | total_tokens | 6 | 1.19167 | 5.06591 | -5.625 | 8.775 | 3 | 3 | 0 | -0.650104 | 3.02958 |
| ST | total_tokens | 6 | 1.7 | 4.7421 | -4.725 | 8.325 | 4 | 2 | 0 | -0.19625 | 3.48771 |
| SP | total_tokens | 6 | 1.18333 | 3.2564 | -1.475 | 5.625 | 2 | 4 | 0 | -0.696146 | 2.99187 |
| TP | total_tokens | 6 | 1.54167 | 2.28 | -0.375 | 5.45 | 4 | 2 | 0 | -0.208646 | 3.39177 |
| STP | total_tokens | 6 | 0.616667 | 2.81641 | -3.025 | 5.45 | 3 | 3 | 0 | -1.23781 | 2.4625 |
| S | truncated_pp | 6 | -15.4167 | 67.313 | -87.5 | 80 | 2 | 3 | 1 | -20.4167 | -10.8333 |
| T | truncated_pp | 6 | -1.25 | 13.3931 | -20 | 12.5 | 3 | 2 | 1 | -6.25 | 3.75 |
| P | truncated_pp | 6 | 3.75 | 12.8209 | -10 | 25 | 2 | 2 | 2 | -1.25 | 8.75 |
| ST | truncated_pp | 6 | 2.08333 | 13.2681 | -15 | 20 | 3 | 2 | 1 | -2.91667 | 7.08333 |
| SP | truncated_pp | 6 | 2.08333 | 7.4861 | -5 | 12.5 | 2 | 2 | 2 | -2.91667 | 6.66667 |
| TP | truncated_pp | 6 | 2.91667 | 5.1031 | 0 | 12.5 | 2 | 0 | 4 | -2.08333 | 7.91667 |
| STP | truncated_pp | 6 | 1.25 | 5.86302 | -5 | 12.5 | 1 | 1 | 4 | -3.75 | 5.83333 |

Por família:

| family | term | metric | effect | boot_lo | boot_hi |
| --- | --- | --- | --- | --- | --- |
| F01C | S | total_tokens | -16.675 | -21.15 | -12.175 |
| F01C | T | total_tokens | -8.325 | -12.825 | -3.85 |
| F01C | P | total_tokens | 0.675 | -3.775 | 5.25062 |
| F01C | ST | total_tokens | 8.325 | 3.85 | 12.825 |
| F01C | SP | total_tokens | -0.675 | -5.25063 | 3.775 |
| F01C | TP | total_tokens | 0.675 | -3.775 | 5.25062 |
| F01C | STP | total_tokens | -0.675 | -5.25063 | 3.775 |
| F01C | S | prompt_tokens | 19 | 19 | 19 |
| F01C | T | prompt_tokens | 0 | 0 | 0 |
| F01C | P | prompt_tokens | 0 | 0 | 0 |
| F01C | ST | prompt_tokens | 0 | 0 | 0 |
| F01C | SP | prompt_tokens | 0 | 0 | 0 |
| F01C | TP | prompt_tokens | 0 | 0 | 0 |
| F01C | STP | prompt_tokens | 0 | 0 | 0 |
| F01C | S | output_tokens | -35.675 | -40.1006 | -31.125 |
| F01C | T | output_tokens | -8.325 | -12.875 | -3.89938 |
| F01C | P | output_tokens | 0.675 | -3.8825 | 5.175 |
| F01C | ST | output_tokens | 8.325 | 3.89938 | 12.875 |
| F01C | SP | output_tokens | -0.675 | -5.175 | 3.8825 |
| F01C | TP | output_tokens | 0.675 | -3.8825 | 5.175 |
| F01C | STP | output_tokens | -0.675 | -5.175 | 3.8825 |
| F01C | S | success_pp | 90 | 80 | 97.5 |
| F01C | T | success_pp | 10 | 2.5 | 20 |
| F01C | P | success_pp | 0 | -7.5 | 7.5 |
| F01C | ST | success_pp | -10 | -20 | -2.5 |
| F01C | SP | success_pp | 0 | -7.5 | 7.5 |
| F01C | TP | success_pp | 0 | -7.5 | 7.5 |
| F01C | STP | success_pp | 0 | -7.5 | 7.5 |
| F01C | S | normalized_success_pp | 90 | 80 | 97.5 |
| F01C | T | normalized_success_pp | 10 | 2.5 | 20 |
| F01C | P | normalized_success_pp | 0 | -10 | 10 |
| F01C | ST | normalized_success_pp | -10 | -20 | -2.5 |
| F01C | SP | normalized_success_pp | 0 | -10 | 10 |
| F01C | TP | normalized_success_pp | 0 | -10 | 10 |
| F01C | STP | normalized_success_pp | 0 | -10 | 10 |
| F01C | S | truncated_pp | -80 | -90 | -70 |
| F01C | T | truncated_pp | -20 | -30 | -10 |
| F01C | P | truncated_pp | 0 | -10 | 10 |
| F01C | ST | truncated_pp | 20 | 10 | 30 |
| F01C | SP | truncated_pp | 0 | -10 | 10 |
| F01C | TP | truncated_pp | 0 | -10 | 10 |
| F01C | STP | truncated_pp | 0 | -10 | 10 |
| F01C | S | H_policy_mean | -0.403535 | -0.49248 | -0.325993 |
| F01C | T | H_policy_mean | 0.377635 | 0.300473 | 0.468896 |
| F01C | P | H_policy_mean | 0.197223 | 0.114349 | 0.286433 |
| F01C | ST | H_policy_mean | -0.239992 | -0.331254 | -0.162758 |
| F01C | SP | H_policy_mean | -0.0594182 | -0.148899 | 0.0233226 |
| F01C | TP | H_policy_mean | 0.137857 | 0.0527969 | 0.226865 |
| F01C | STP | H_policy_mean | -0.000214468 | -0.0890478 | 0.0848485 |
| F04 | S | total_tokens | 10.85 | 10.3 | 11.4 |
| F04 | T | total_tokens | -0.35 | -0.95 | 0.15 |
| F04 | P | total_tokens | -0.25 | -0.80125 | 0.3 |
| F04 | ST | total_tokens | 0.75 | 0.25 | 1.3 |
| F04 | SP | total_tokens | -0.15 | -0.65 | 0.4 |
| F04 | TP | total_tokens | -0.35 | -0.9 | 0.2 |
| F04 | STP | total_tokens | -0.25 | -0.75 | 0.25 |
| F04 | S | prompt_tokens | 12 | 12 | 12 |
| F04 | T | prompt_tokens | 0 | 0 | 0 |
| F04 | P | prompt_tokens | 0 | 0 | 0 |
| F04 | ST | prompt_tokens | 0 | 0 | 0 |
| F04 | SP | prompt_tokens | 0 | 0 | 0 |
| F04 | TP | prompt_tokens | 0 | 0 | 0 |
| F04 | STP | prompt_tokens | 0 | 0 | 0 |
| F04 | S | output_tokens | -1.15 | -1.65 | -0.64875 |
| F04 | T | output_tokens | -0.35 | -0.9 | 0.15 |
| F04 | P | output_tokens | -0.25 | -0.8 | 0.3 |
| F04 | ST | output_tokens | 0.75 | 0.25 | 1.3 |
| F04 | SP | output_tokens | -0.15 | -0.7 | 0.4 |
| F04 | TP | output_tokens | -0.35 | -0.9 | 0.2 |
| F04 | STP | output_tokens | -0.25 | -0.8 | 0.3 |
| F04 | S | success_pp | -5 | -15 | 5 |
| F04 | T | success_pp | 10 | 2.5 | 20 |
| F04 | P | success_pp | 0 | -10 | 10 |
| F04 | ST | success_pp | -5 | -15 | 5 |
| F04 | SP | success_pp | 5 | -2.5 | 15 |
| F04 | TP | success_pp | 0 | -10 | 10 |
| F04 | STP | success_pp | 5 | -2.5 | 15 |
| F04 | S | normalized_success_pp | 2.5 | 0 | 7.5 |
| F04 | T | normalized_success_pp | -2.5 | -7.5 | 0 |
| F04 | P | normalized_success_pp | -2.5 | -7.5 | 0 |
| F04 | ST | normalized_success_pp | 2.5 | 0 | 7.5 |
| F04 | SP | normalized_success_pp | 2.5 | 0 | 7.5 |
| F04 | TP | normalized_success_pp | -2.5 | -7.5 | 0 |
| F04 | STP | normalized_success_pp | 2.5 | 0 | 7.5 |
| F04 | S | truncated_pp | 0 | 0 | 0 |
| F04 | T | truncated_pp | 0 | 0 | 0 |
| F04 | P | truncated_pp | 0 | 0 | 0 |
| F04 | ST | truncated_pp | 0 | 0 | 0 |
| F04 | SP | truncated_pp | 0 | 0 | 0 |
| F04 | TP | truncated_pp | 0 | 0 | 0 |
| F04 | STP | truncated_pp | 0 | 0 | 0 |
| F04 | S | H_policy_mean | 0.0135314 | 0.00346917 | 0.021588 |
| F04 | T | H_policy_mean | 0.10112 | 0.0931751 | 0.110966 |
| F04 | P | H_policy_mean | 0.0615862 | 0.0524928 | 0.0705457 |
| F04 | ST | H_policy_mean | -0.00787226 | -0.0180392 | 0.000184227 |
| F04 | SP | H_policy_mean | 0.0138058 | 0.00468885 | 0.022816 |
| F04 | TP | H_policy_mean | 0.0271256 | 0.0180962 | 0.0361877 |
| F04 | STP | H_policy_mean | -0.00759791 | -0.0166369 | 0.00152178 |
| F07 | S | total_tokens | 46.975 | 41.8963 | 51.225 |
| F07 | T | total_tokens | -4.725 | -9.45313 | 0 |
| F07 | P | total_tokens | -1.475 | -6.07687 | 3.125 |
| F07 | ST | total_tokens | -4.725 | -9.45313 | 0 |
| F07 | SP | total_tokens | -1.475 | -6.07687 | 3.125 |
| F07 | TP | total_tokens | 0.825 | -3.55 | 5.3 |
| F07 | STP | total_tokens | 0.825 | -3.55 | 5.3 |
| F07 | S | prompt_tokens | 8 | 8 | 8 |
| F07 | T | prompt_tokens | 0 | 0 | 0 |
| F07 | P | prompt_tokens | 0 | 0 | 0 |
| F07 | ST | prompt_tokens | 0 | 0 | 0 |
| F07 | SP | prompt_tokens | 0 | 0 | 0 |
| F07 | TP | prompt_tokens | 0 | 0 | 0 |
| F07 | STP | prompt_tokens | 0 | 0 | 0 |
| F07 | S | output_tokens | 38.975 | 33.9 | 43.225 |
| F07 | T | output_tokens | -4.725 | -9.325 | -0.124375 |
| F07 | P | output_tokens | -1.475 | -6.2 | 3.125 |
| F07 | ST | output_tokens | -4.725 | -9.325 | -0.124375 |
| F07 | SP | output_tokens | -1.475 | -6.2 | 3.125 |
| F07 | TP | output_tokens | 0.825 | -3.75063 | 5.42812 |
| F07 | STP | output_tokens | 0.825 | -3.75063 | 5.42812 |
| F07 | S | success_pp | -87.5 | -97.5 | -77.5 |
| F07 | T | success_pp | -12.5 | -22.5 | -2.5 |
| F07 | P | success_pp | 2.5 | -7.5 | 12.5 |
| F07 | ST | success_pp | 7.5 | -2.5 | 17.5 |
| F07 | SP | success_pp | 2.5 | -7.5 | 12.5 |
| F07 | TP | success_pp | -2.5 | -12.5 | 7.5 |
| F07 | STP | success_pp | -2.5 | -12.5 | 7.5 |
| F07 | S | normalized_success_pp | -87.5 | -97.5 | -77.5 |
| F07 | T | normalized_success_pp | -12.5 | -22.5 | -2.5 |
| F07 | P | normalized_success_pp | 2.5 | -7.5 | 12.5 |
| F07 | ST | normalized_success_pp | 7.5 | -2.5 | 17.5 |
| F07 | SP | normalized_success_pp | 2.5 | -7.5 | 12.5 |
| F07 | TP | normalized_success_pp | -2.5 | -12.5 | 7.5 |
| F07 | STP | normalized_success_pp | -2.5 | -12.5 | 7.5 |
| F07 | S | truncated_pp | 80 | 67.5 | 90 |
| F07 | T | truncated_pp | -15 | -27.5 | -5 |
| F07 | P | truncated_pp | -5 | -17.5 | 7.5 |
| F07 | ST | truncated_pp | -15 | -27.5 | -5 |
| F07 | SP | truncated_pp | -5 | -17.5 | 7.5 |
| F07 | TP | truncated_pp | 0 | -12.5 | 12.5 |
| F07 | STP | truncated_pp | 0 | -12.5 | 12.5 |
| F07 | S | H_policy_mean | 0.0931411 | -0.00122809 | 0.200121 |
| F07 | T | H_policy_mean | 0.513312 | 0.417934 | 0.620276 |
| F07 | P | H_policy_mean | 0.221174 | 0.110021 | 0.326742 |
| F07 | ST | H_policy_mean | 0.00964614 | -0.0844399 | 0.115858 |
| F07 | SP | H_policy_mean | 0.000768395 | -0.110933 | 0.103768 |
| F07 | TP | H_policy_mean | 0.152059 | 0.045269 | 0.257293 |
| F07 | STP | H_policy_mean | -0.0385952 | -0.146068 | 0.0675054 |
| F08 | S | total_tokens | 22.825 | 15.1244 | 30.05 |
| F08 | T | total_tokens | 3.525 | -3.25 | 10.825 |
| F08 | P | total_tokens | 8.775 | 1.44937 | 16.0006 |
| F08 | ST | total_tokens | 2.175 | -4.87563 | 9.15312 |
| F08 | SP | total_tokens | -1.275 | -8.4 | 5.87563 |
| F08 | TP | total_tokens | -0.375 | -7.57625 | 7.12687 |
| F08 | STP | total_tokens | 1.375 | -5.82688 | 8.72562 |
| F08 | S | prompt_tokens | 8 | 8 | 8 |
| F08 | T | prompt_tokens | 0 | 0 | 0 |
| F08 | P | prompt_tokens | 0 | 0 | 0 |
| F08 | ST | prompt_tokens | 0 | 0 | 0 |
| F08 | SP | prompt_tokens | 0 | 0 | 0 |
| F08 | TP | prompt_tokens | 0 | 0 | 0 |
| F08 | STP | prompt_tokens | 0 | 0 | 0 |
| F08 | S | output_tokens | 14.825 | 7.5 | 22.2262 |
| F08 | T | output_tokens | 3.525 | -3.52563 | 10.6006 |
| F08 | P | output_tokens | 8.775 | 1.64937 | 16.5006 |
| F08 | ST | output_tokens | 2.175 | -5.17625 | 9.4 |
| F08 | SP | output_tokens | -1.275 | -8.85 | 5.6 |
| F08 | TP | output_tokens | -0.375 | -7.80062 | 7.15 |
| F08 | STP | output_tokens | 1.375 | -5.90125 | 8.67562 |
| F08 | S | success_pp | -5 | -20 | 7.5 |
| F08 | T | success_pp | 10 | -5 | 25 |
| F08 | P | success_pp | -5 | -20 | 10 |
| F08 | ST | success_pp | -10 | -25 | 2.5 |
| F08 | SP | success_pp | -5 | -20 | 7.5 |
| F08 | TP | success_pp | -10 | -22.5 | 2.5 |
| F08 | STP | success_pp | 0 | -12.5 | 15 |
| F08 | S | normalized_success_pp | -5 | -17.5 | 10 |
| F08 | T | normalized_success_pp | 10 | -2.5 | 25 |
| F08 | P | normalized_success_pp | -5 | -20 | 7.5 |
| F08 | ST | normalized_success_pp | -10 | -25 | 5 |
| F08 | SP | normalized_success_pp | -5 | -17.5625 | 7.5 |
| F08 | TP | normalized_success_pp | -10 | -22.5 | 5 |
| F08 | STP | normalized_success_pp | 0 | -12.5 | 15 |
| F08 | S | truncated_pp | 40 | 22.5 | 57.5 |
| F08 | T | truncated_pp | 5 | -15 | 22.5625 |
| F08 | P | truncated_pp | 25 | 7.5 | 42.5 |
| F08 | ST | truncated_pp | 5 | -12.5 | 22.5 |
| F08 | SP | truncated_pp | -5 | -22.5 | 12.5 |
| F08 | TP | truncated_pp | 0 | -17.5 | 20 |
| F08 | STP | truncated_pp | 0 | -17.5 | 17.5 |
| F08 | S | H_policy_mean | -0.074147 | -0.24222 | 0.0890928 |
| F08 | T | H_policy_mean | 0.538211 | 0.377264 | 0.72407 |
| F08 | P | H_policy_mean | 0.187672 | 0.0233612 | 0.355837 |
| F08 | ST | H_policy_mean | -0.305022 | -0.475807 | -0.139292 |
| F08 | SP | H_policy_mean | -0.0586102 | -0.231241 | 0.110712 |
| F08 | TP | H_policy_mean | 0.0789503 | -0.0911383 | 0.25349 |
| F08 | STP | H_policy_mean | -0.0223642 | -0.197872 | 0.146098 |
| F10 | S | total_tokens | -21.025 | -25.275 | -16.7 |
| F10 | T | total_tokens | 1.775 | -2.775 | 6.325 |
| F10 | P | total_tokens | -5.625 | -10 | -1.075 |
| F10 | ST | total_tokens | -1.775 | -6.325 | 2.775 |
| F10 | SP | total_tokens | 5.625 | 1.075 | 10 |
| F10 | TP | total_tokens | 3.025 | -1.6 | 7.35062 |
| F10 | STP | total_tokens | -3.025 | -7.35063 | 1.6 |
| F10 | S | prompt_tokens | 10 | 10 | 10 |
| F10 | T | prompt_tokens | 0 | 0 | 0 |
| F10 | P | prompt_tokens | 0 | 0 | 0 |
| F10 | ST | prompt_tokens | 0 | 0 | 0 |
| F10 | SP | prompt_tokens | 0 | 0 | 0 |
| F10 | TP | prompt_tokens | 0 | 0 | 0 |
| F10 | STP | prompt_tokens | 0 | 0 | 0 |
| F10 | S | output_tokens | -31.025 | -35.375 | -26.7 |
| F10 | T | output_tokens | 1.775 | -2.65 | 5.95062 |
| F10 | P | output_tokens | -5.625 | -10.1506 | -0.975 |
| F10 | ST | output_tokens | -1.775 | -5.95062 | 2.65 |
| F10 | SP | output_tokens | 5.625 | 0.975 | 10.1506 |
| F10 | TP | output_tokens | 3.025 | -1.675 | 7.275 |
| F10 | STP | output_tokens | -3.025 | -7.275 | 1.675 |
| F10 | S | success_pp | 97.5 | 92.5 | 100 |
| F10 | T | success_pp | 2.5 | 0 | 7.5 |
| F10 | P | success_pp | 2.5 | 0 | 7.5 |
| F10 | ST | success_pp | -2.5 | -7.5 | 0 |
| F10 | SP | success_pp | -2.5 | -7.5 | 0 |
| F10 | TP | success_pp | 2.5 | 0 | 7.5 |
| F10 | STP | success_pp | -2.5 | -7.5 | 0 |
| F10 | S | normalized_success_pp | 97.5 | 92.5 | 100 |
| F10 | T | normalized_success_pp | 2.5 | 0 | 7.5 |
| F10 | P | normalized_success_pp | 2.5 | 0 | 7.5 |
| F10 | ST | normalized_success_pp | -2.5 | -7.5 | 0 |
| F10 | SP | normalized_success_pp | -2.5 | -7.5 | 0 |
| F10 | TP | normalized_success_pp | 2.5 | 0 | 7.5 |
| F10 | STP | normalized_success_pp | -2.5 | -7.5 | 0 |
| F10 | S | truncated_pp | -45 | -60 | -30 |
| F10 | T | truncated_pp | 10 | -5 | 25 |
| F10 | P | truncated_pp | -10 | -22.5625 | 5 |
| F10 | ST | truncated_pp | -10 | -25 | 5 |
| F10 | SP | truncated_pp | 10 | -5 | 22.5625 |
| F10 | TP | truncated_pp | 5 | -10 | 20 |
| F10 | STP | truncated_pp | -5 | -20 | 10 |
| F10 | S | H_policy_mean | -0.678138 | -0.742376 | -0.617918 |
| F10 | T | H_policy_mean | 0.350402 | 0.291045 | 0.413084 |
| F10 | P | H_policy_mean | 0.277256 | 0.216825 | 0.332042 |
| F10 | ST | H_policy_mean | -0.318803 | -0.381485 | -0.259447 |
| F10 | SP | H_policy_mean | -0.245657 | -0.300443 | -0.185226 |
| F10 | TP | H_policy_mean | 0.157404 | 0.0989243 | 0.2132 |
| F10 | STP | H_policy_mean | -0.125805 | -0.181601 | -0.0673255 |
| F12 | S | total_tokens | -17.45 | -20.1256 | -14.825 |
| F12 | T | total_tokens | 5.45 | 2.725 | 8.1 |
| F12 | P | total_tokens | 5.05 | 2.17438 | 7.5 |
| F12 | ST | total_tokens | 5.45 | 2.725 | 8.1 |
| F12 | SP | total_tokens | 5.05 | 2.17438 | 7.5 |
| F12 | TP | total_tokens | 5.45 | 2.6 | 7.95 |
| F12 | STP | total_tokens | 5.45 | 2.6 | 7.95 |
| F12 | S | prompt_tokens | 12 | 12 | 12 |
| F12 | T | prompt_tokens | 0 | 0 | 0 |
| F12 | P | prompt_tokens | 0 | 0 | 0 |
| F12 | ST | prompt_tokens | 0 | 0 | 0 |
| F12 | SP | prompt_tokens | 0 | 0 | 0 |
| F12 | TP | prompt_tokens | 0 | 0 | 0 |
| F12 | STP | prompt_tokens | 0 | 0 | 0 |
| F12 | S | output_tokens | -29.45 | -32.375 | -26.6994 |
| F12 | T | output_tokens | 5.45 | 2.52437 | 8.225 |
| F12 | P | output_tokens | 5.05 | 2.17437 | 7.75062 |
| F12 | ST | output_tokens | 5.45 | 2.52437 | 8.225 |
| F12 | SP | output_tokens | 5.05 | 2.17437 | 7.75062 |
| F12 | TP | output_tokens | 5.45 | 2.57438 | 8.20062 |
| F12 | STP | output_tokens | 5.45 | 2.57438 | 8.20062 |
| F12 | S | success_pp | 0 | 0 | 0 |
| F12 | T | success_pp | 0 | 0 | 0 |
| F12 | P | success_pp | 0 | 0 | 0 |
| F12 | ST | success_pp | 0 | 0 | 0 |
| F12 | SP | success_pp | 0 | 0 | 0 |
| F12 | TP | success_pp | 0 | 0 | 0 |
| F12 | STP | success_pp | 0 | 0 | 0 |
| F12 | S | normalized_success_pp | 12.5 | 2.5 | 25 |
| F12 | T | normalized_success_pp | 7.5 | -2.5 | 17.5 |
| F12 | P | normalized_success_pp | -2.5 | -12.5 | 7.5 |
| F12 | ST | normalized_success_pp | 7.5 | -2.5 | 17.5 |
| F12 | SP | normalized_success_pp | -2.5 | -12.5 | 7.5 |
| F12 | TP | normalized_success_pp | -7.5 | -17.5 | 2.5 |
| F12 | STP | normalized_success_pp | -7.5 | -17.5 | 2.5 |
| F12 | S | truncated_pp | -87.5 | -95 | -80 |
| F12 | T | truncated_pp | 12.5 | 5 | 20 |
| F12 | P | truncated_pp | 12.5 | 5 | 20 |
| F12 | ST | truncated_pp | 12.5 | 5 | 20 |
| F12 | SP | truncated_pp | 12.5 | 5 | 20 |
| F12 | TP | truncated_pp | 12.5 | 5 | 20 |
| F12 | STP | truncated_pp | 12.5 | 5 | 20 |
| F12 | S | H_policy_mean | -0.170358 | -0.220652 | -0.118031 |
| F12 | T | H_policy_mean | 0.544425 | 0.493656 | 0.596821 |
| F12 | P | H_policy_mean | 0.316721 | 0.26419 | 0.365891 |
| F12 | ST | H_policy_mean | -0.0757413 | -0.125913 | -0.0240299 |
| F12 | SP | H_policy_mean | -0.0536768 | -0.103203 | -0.000372432 |
| F12 | TP | H_policy_mean | 0.216146 | 0.163128 | 0.266911 |
| F12 | STP | H_policy_mean | -0.00027522 | -0.0480523 | 0.0530038 |

### 6.4 Pareto discreto dos 8 tratamentos (mínimo: média de tokens, V_intra, 1 − taxa de sucesso)

Unidades: tokens, tokens², adimensional. Pesos de família iguais. Pareto **observado e discreto**, não é ótimo contínuo nem validação robusta. Variante primária e sensibilidades (V_intra ddof = 1; Var_total; exclusão de cada família):

| variant | success | treatment | mean_tokens | variance | one_minus_p | non_dominated | dominated_by | tied_with |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| primary (V_intra ddof=0, 6 famílias) | estrito | concise\|T0.3\|p0.8 | 72.6667 | 14.2633 | 0.833333 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | estrito | concise\|T0.3\|p1.0 | 71.75 | 81.9217 | 0.816667 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | estrito | concise\|T0.9\|p0.8 | 69.6 | 136.567 | 0.75 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | estrito | concise\|T0.9\|p1.0 | 70.5333 | 179.363 | 0.766667 | False | concise\|T0.9\|p0.8 | ND |
| primary (V_intra ddof=0, 6 famílias) | estrito | detailed\|T0.3\|p0.8 | 74.65 | 64.115 | 0.65 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | estrito | detailed\|T0.3\|p1.0 | 74.8667 | 105.583 | 0.633333 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | estrito | detailed\|T0.9\|p0.8 | 73.75 | 128.205 | 0.633333 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | estrito | detailed\|T0.9\|p1.0 | 78.2833 | 146.655 | 0.65 | False | detailed\|T0.3\|p0.8;detailed\|T0.3\|p1.0;detailed\|T0.9\|p0.8 | ND |
| primary (V_intra ddof=0, 6 famílias) | normalizado | concise\|T0.3\|p0.8 | 72.6667 | 14.2633 | 0.666667 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | normalizado | concise\|T0.3\|p1.0 | 71.75 | 81.9217 | 0.65 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | normalizado | concise\|T0.9\|p0.8 | 69.6 | 136.567 | 0.616667 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | normalizado | concise\|T0.9\|p1.0 | 70.5333 | 179.363 | 0.633333 | False | concise\|T0.9\|p0.8 | ND |
| primary (V_intra ddof=0, 6 famílias) | normalizado | detailed\|T0.3\|p0.8 | 74.65 | 64.115 | 0.483333 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | normalizado | detailed\|T0.3\|p1.0 | 74.8667 | 105.583 | 0.45 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | normalizado | detailed\|T0.9\|p0.8 | 73.75 | 128.205 | 0.416667 | True | ND | ND |
| primary (V_intra ddof=0, 6 famílias) | normalizado | detailed\|T0.9\|p1.0 | 78.2833 | 146.655 | 0.483333 | False | detailed\|T0.3\|p0.8;detailed\|T0.3\|p1.0;detailed\|T0.9\|p0.8 | ND |

Número de variantes em que cada tratamento é não dominado:

| success | treatment | variants_nondominated | variants_total |
| --- | --- | --- | --- |
| estrito | concise\|T0.3\|p0.8 | 8 | 9 |
| estrito | concise\|T0.3\|p1.0 | 7 | 9 |
| estrito | concise\|T0.9\|p0.8 | 7 | 9 |
| estrito | concise\|T0.9\|p1.0 | 1 | 9 |
| estrito | detailed\|T0.3\|p0.8 | 6 | 9 |
| estrito | detailed\|T0.3\|p1.0 | 5 | 9 |
| estrito | detailed\|T0.9\|p0.8 | 7 | 9 |
| estrito | detailed\|T0.9\|p1.0 | 0 | 9 |
| normalizado | concise\|T0.3\|p0.8 | 8 | 9 |
| normalizado | concise\|T0.3\|p1.0 | 7 | 9 |
| normalizado | concise\|T0.9\|p0.8 | 7 | 9 |
| normalizado | concise\|T0.9\|p1.0 | 1 | 9 |
| normalizado | detailed\|T0.3\|p0.8 | 6 | 9 |
| normalizado | detailed\|T0.3\|p1.0 | 6 | 9 |
| normalizado | detailed\|T0.9\|p0.8 | 9 | 9 |
| normalizado | detailed\|T0.9\|p1.0 | 0 | 9 |

### 6.5 Composição dos resultados e ND

Classes mutuamente exclusivas por geração elegível. ND não é erro: truncamento (sem EOS) ou formato não conforme tornam a semântica indeterminada; o sucesso demonstrado conta ND como não sucesso.

| family | style | n | sucesso_estrito | sucesso_apenas_normalizado | semantica_correta_sem_sucesso | semantica_incorreta | ND_truncamento | ND_formato_nao_conforme |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01C | concise | 40 | 4 | 0 | 0 | 2 | 32 | 2 |
| F01C | detailed | 40 | 40 | 0 | 0 | 0 | 0 | 0 |
| F04 | concise | 40 | 3 | 36 | 0 | 0 | 0 | 1 |
| F04 | detailed | 40 | 1 | 39 | 0 | 0 | 0 | 0 |
| F07 | concise | 40 | 36 | 0 | 0 | 4 | 0 | 0 |
| F07 | detailed | 40 | 1 | 0 | 0 | 4 | 32 | 3 |
| F08 | concise | 40 | 6 | 0 | 1 | 7 | 6 | 20 |
| F08 | detailed | 40 | 4 | 0 | 0 | 9 | 22 | 5 |
| F10 | concise | 40 | 1 | 0 | 0 | 0 | 18 | 21 |
| F10 | detailed | 40 | 40 | 0 | 0 | 0 | 0 | 0 |
| F12 | concise | 40 | 0 | 0 | 0 | 0 | 40 | 0 |
| F12 | detailed | 40 | 0 | 5 | 0 | 27 | 5 | 3 |

Denominadores globais: 480 gerações, 480 elegíveis; sucesso estrito 136; normalizado 216; recuperadas só por normalização (envoltório integral de código removido) 80; truncadas 155; EOS exatamente no limite 1; semântica correta 217, incorreta 53, ND 210.

### 6.6 Entropia e qualidade (descritivo; sem alegação de generalização)

AUC pooled usa 480 linhas de **12 prefixos distintos**: as características pré-geração só assumem 12 valores por estilo e tarefa; não é amostra independente. H_policy_mean e S_sample são **pós-geração** (caracterizam a trajetória, não predizem a mesma corrida). CE e S1 da referência não entram.

| response | feature | scope | n | n_pos | AUC |
| --- | --- | --- | --- | --- | --- |
| success | H_raw_first | pré-geração | 480 | 136 | 0.285397 |
| success | pmax | pré-geração | 480 | 136 | 0.874487 |
| success | margin | pré-geração | 480 | 136 | 0.878762 |
| success | H_policy_first | pré-geração | 480 | 136 | 0.282832 |
| success | H_policy_mean | PÓS-geração (não é preditor) | 480 | 136 | 0.273149 |
| success | S_sample | PÓS-geração (não é preditor) | 480 | 136 | 0.117604 |
| success | prompt_tokens | pré-geração | 480 | 136 | 0.580369 |
| normalized_success | H_raw_first | pré-geração | 480 | 216 | 0.117705 |
| normalized_success | pmax | pré-geração | 480 | 216 | 0.913861 |
| normalized_success | margin | pré-geração | 480 | 216 | 0.917368 |
| normalized_success | H_policy_first | pré-geração | 480 | 216 | 0.20679 |
| normalized_success | H_policy_mean | PÓS-geração (não é preditor) | 480 | 216 | 0.171156 |
| normalized_success | S_sample | PÓS-geração (não é preditor) | 480 | 216 | 0.0492424 |
| normalized_success | prompt_tokens | pré-geração | 480 | 216 | 0.563131 |

Associação por tarefa (Spearman, n = 12 tarefas):

| feature | outcome | n_tasks | spearman |
| --- | --- | --- | --- |
| H_raw_first | strict_rate | 12 | -0.0920425 |
| H_raw_first | norm_rate | 12 | -0.561869 |
| H_raw_first | T_out | 12 | 0.525395 |
| H_raw_first | trunc | 12 | 0.570287 |
| pmax | strict_rate | 12 | 0.315068 |
| pmax | norm_rate | 12 | 0.696152 |
| pmax | T_out | 12 | -0.690019 |
| pmax | trunc | 12 | -0.682892 |
| margin | strict_rate | 12 | 0.350469 |
| margin | norm_rate | 12 | 0.727956 |
| margin | T_out | 12 | -0.697024 |
| margin | trunc | 12 | -0.686524 |

Leave-One-Family-Out exploratório (escalonamento e *dummies* só no treino; AUC ND quando a família retida tem uma só classe; a generalização é testada no 02-B):

| response | model | family | n | AUC | Brier | log_loss |
| --- | --- | --- | --- | --- | --- | --- |
| success | prevalência | F01C | 80 | 0.5 | 0.3499 | 0.925936 |
| success | prevalência | F04 | 80 | 0.5 | 0.1259 | 0.435887 |
| success | prevalência | F07 | 80 | 0.5 | 0.294819 | 0.79865 |
| success | prevalência | F08 | 80 | 0.5 | 0.145475 | 0.475442 |
| success | prevalência | F10 | 80 | 0.5 | 0.325469 | 0.868951 |
| success | prevalência | F12 | 80 | ND | 0.1156 | 0.415515 |
| success | baseline (T_in, T, p, estilo) | F01C | 80 | 0.0707071 | 0.410498 | 1.12779 |
| success | baseline (T_in, T, p, estilo) | F04 | 80 | 0.5 | 0.141653 | 0.461443 |
| success | baseline (T_in, T, p, estilo) | F07 | 80 | 0.0254557 | 0.476357 | 1.42495 |
| success | baseline (T_in, T, p, estilo) | F08 | 80 | 0.485714 | 0.196046 | 0.582243 |
| success | baseline (T_in, T, p, estilo) | F10 | 80 | 0.0153221 | 0.511621 | 3.63455 |
| success | baseline (T_in, T, p, estilo) | F12 | 80 | ND | 0.0941979 | 0.356274 |
| success | baseline + H_raw_first/pmax/margem | F01C | 80 | 0.979798 | 0.0596779 | 0.259417 |
| success | baseline + H_raw_first/pmax/margem | F04 | 80 | 0.5 | 0.561933 | 1.96397 |
| success | baseline + H_raw_first/pmax/margem | F07 | 80 | 0.905405 | 0.334149 | 0.9231 |
| success | baseline + H_raw_first/pmax/margem | F08 | 80 | 0.6 | 0.116121 | 0.618138 |
| success | baseline + H_raw_first/pmax/margem | F10 | 80 | 0.990932 | 0.510666 | 3.27153 |
| success | baseline + H_raw_first/pmax/margem | F12 | 80 | ND | 0.0626341 | 0.238096 |
| normalized_success | prevalência | F01C | 80 | 0.5 | 0.2619 | 0.717137 |
| normalized_success | prevalência | F04 | 80 | 0.5 | 0.428369 | 1.06333 |
| normalized_success | prevalência | F07 | 80 | 0.5 | 0.248819 | 0.690786 |
| normalized_success | prevalência | F08 | 80 | 0.5 | 0.261475 | 0.716104 |
| normalized_success | prevalência | F10 | 80 | 0.5 | 0.255469 | 0.704163 |
| normalized_success | prevalência | F12 | 80 | 0.5 | 0.274819 | 0.742836 |
| normalized_success | baseline (T_in, T, p, estilo) | F01C | 80 | 0.967172 | 0.213234 | 0.619317 |
| normalized_success | baseline (T_in, T, p, estilo) | F04 | 80 | 0.689873 | 0.435707 | 1.10915 |
| normalized_success | baseline (T_in, T, p, estilo) | F07 | 80 | 0.0254557 | 0.445386 | 1.10881 |
| normalized_success | baseline (T_in, T, p, estilo) | F08 | 80 | 0.5 | 0.400017 | 1.01384 |
| normalized_success | baseline (T_in, T, p, estilo) | F10 | 80 | 0.0778612 | 0.421543 | 1.24049 |
| normalized_success | baseline (T_in, T, p, estilo) | F12 | 80 | 0.86 | 0.248759 | 0.690838 |
| normalized_success | baseline + H_raw_first/pmax/margem | F01C | 80 | 0.973485 | 0.0481983 | 0.204721 |
| normalized_success | baseline + H_raw_first/pmax/margem | F04 | 80 | 0.689873 | 0.162644 | 0.436724 |
| normalized_success | baseline + H_raw_first/pmax/margem | F07 | 80 | 0.905405 | 0.0681337 | 0.289147 |
| normalized_success | baseline + H_raw_first/pmax/margem | F08 | 80 | 0.614286 | 0.116654 | 0.397854 |
| normalized_success | baseline + H_raw_first/pmax/margem | F10 | 80 | 0.990932 | 0.0145901 | 0.134336 |
| normalized_success | baseline + H_raw_first/pmax/margem | F12 | 80 | 0.326667 | 0.49079 | 1.50802 |
| normalized_success | baseline (T_in, T, p, estilo) | MACRO (média por família) | ND | ND | 0.360774 | 0.96374 |
| normalized_success | baseline + H_raw_first/pmax/margem | MACRO (média por família) | ND | ND | 0.150169 | 0.495134 |
| normalized_success | prevalência | MACRO (média por família) | ND | ND | 0.288475 | 0.772393 |
| success | baseline (T_in, T, p, estilo) | MACRO (média por família) | ND | ND | 0.305062 | 1.26454 |
| success | baseline + H_raw_first/pmax/margem | MACRO (média por família) | ND | ND | 0.274197 | 1.21237 |
| success | prevalência | MACRO (média por família) | ND | ND | 0.226194 | 0.653397 |
| success | prevalência | POOLED (micro, out-of-fold) | 480 | 0.193912 | 0.226194 | 0.653397 |
| success | baseline (T_in, T, p, estilo) | POOLED (micro, out-of-fold) | 480 | 0.145178 | 0.305062 | 1.26454 |
| success | baseline + H_raw_first/pmax/margem | POOLED (micro, out-of-fold) | 480 | 0.573957 | 0.274197 | 1.21237 |
| normalized_success | prevalência | POOLED (micro, out-of-fold) | 480 | 0.166105 | 0.288475 | 0.772393 |
| normalized_success | baseline (T_in, T, p, estilo) | POOLED (micro, out-of-fold) | 480 | 0.276761 | 0.360774 | 0.96374 |
| normalized_success | baseline + H_raw_first/pmax/margem | POOLED (micro, out-of-fold) | 480 | 0.905619 | 0.150169 | 0.495134 |

### 6.7 Diagnóstico greedy: teto 48 × 96 (fora do campanha principal; censura)

Greedy não estima erro puro. Truncado = sem EOS no teto. Com teto 96, o comprimento latente só é limitado inferiormente nos casos ainda truncados.

| task_id | family | style | T_out_48 | eos_48 | success_48 | T_out_96 | eos_96 | success_96 | delta_tokens | censored_48 | completed_by_96 | still_censored_96 | prefix_consistent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOE_F07_EN_concise_digits | F07 | concise | 2 | True | True | 2 | True | True | 0 | False | False | False | True |
| DOE_F07_EN_detailed_digits | F07 | detailed | 48 | False | False | 75 | True | False | 27 | True | True | False | True |
| DOE_F08_EN_concise_digits | F08 | concise | 10 | True | False | 10 | True | False | 0 | False | False | False | True |
| DOE_F08_EN_detailed_digits | F08 | detailed | 7 | True | False | 7 | True | False | 0 | False | False | False | True |
| F01C_EN_concise | F01C | concise | 48 | False | False | 96 | False | False | 48 | True | False | True | True |
| F01C_EN_detailed | F01C | detailed | 4 | True | True | 4 | True | True | 0 | False | False | False | True |
| F04_EN_concise | F04 | concise | 14 | True | False | 14 | True | False | 0 | False | False | False | True |
| F04_EN_detailed | F04 | detailed | 12 | True | False | 12 | True | False | 0 | False | False | False | True |
| F10_EN_concise | F10 | concise | 31 | True | False | 31 | True | False | 0 | False | False | False | True |
| F10_EN_detailed | F10 | detailed | 2 | True | True | 2 | True | True | 0 | False | False | False | True |
| F12_EN_concise | F12 | concise | 48 | False | False | 96 | False | False | 48 | True | False | True | True |
| F12_EN_detailed | F12 | detailed | 13 | True | False | 13 | True | False | 0 | False | False | False | True |

### 6.8 Tempos

| temperature | top_p | n | seconds_median | seconds_mean | eval_seconds_mean | tokens_per_second_median |
| --- | --- | --- | --- | --- | --- | --- |
| 0.3 | 0.8 | 120 | 0.27661 | 0.446859 | 5.32025e-05 | 48.0273 |
| 0.3 | 1 | 120 | 0.27283 | 0.435059 | 5.14758e-05 | 48.7553 |
| 0.9 | 0.8 | 120 | 0.275053 | 0.427533 | 5.528e-05 | 47.6858 |
| 0.9 | 1 | 120 | 0.286368 | 0.456456 | 5.1095e-05 | 48.5064 |

Tempos são do perfil GPU (latência de geração com *warm-up* incluído na primeira corrida); não comparar CPU e GPU como intervenção de prompt.

### 6.9 Análise estatística obrigatória (analisador determinístico `analise_estatistica.py`, uso `explicacao`)

Comparações pareadas por família (15) e modelo fatorial agrupado de ln(T_tot); detalhes, direção dos grupos e reprodutibilidade entre campanhas em `ADENDO_ANALISE_ESTATISTICA.md`. Todo ERRO mantido tem justificativa escrita e declarada aqui; o modelo agrupado **não** é usado para decidir, otimizar nem estimar efeitos.

| analise | modo | uso | veredito | erros | avisos | achados | justificativa |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fatorial_total_tokens | regressao | explicacao | INAPTO para explicacao sem correção | 1 | 1 | ERRO R2PRED_NEGATIVO; AVISO NAO_NORMAL | O modelo fatorial agrupado de ln(T_tot) (480 geracoes, sem termo de bloco por familia) nao e usado para decidir, otimizar nem estimar efeitos: a analise primaria do Passo 02 sao contrastes por familia e medias entre as 6 familias (descritivos, com bootstrap exploratorio) e as comparacoes pareadas por familia. O R2 de predicao negativo reflete a heterogeneidade entre familias (T_out medio de 2 a 48 tokens e truncamento de 0 a 100% por familia e estilo), que o modelo agrupado nao captura; o analisador nao oferece bloco de familia. Residuos nao normais: nenhum intervalo do modelo agrupado e reportado. |
| normalized_success_pp_style | grupos | explicacao | COM RESSALVAS | 0 | 1 | AVISO PRESSUPOSTO | — |
| normalized_success_pp_temperature | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| normalized_success_pp_top_p | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| output_tokens_style | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| output_tokens_temperature | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| output_tokens_top_p | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| success_pp_style | grupos | explicacao | COM RESSALVAS | 0 | 1 | AVISO PRESSUPOSTO | — |
| success_pp_temperature | grupos | explicacao | COM RESSALVAS | 0 | 1 | AVISO PRESSUPOSTO | — |
| success_pp_top_p | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| total_tokens_style | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| total_tokens_temperature | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| total_tokens_top_p | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| truncated_pp_style | grupos | explicacao | COM RESSALVAS | 0 | 1 | AVISO PRESSUPOSTO | — |
| truncated_pp_temperature | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |
| truncated_pp_top_p | grupos | explicacao | SEM PROBLEMAS DETECTADOS | 0 | 0 | — | — |

## 7. Resumo de entropia por posição (principal)

Médias por (T, p, posição); n = trajetórias que atingiram a posição (posições não são réplicas independentes). Tabela completa em `analysis/pos_sum.csv`; evidência por posição em `analysis/positions.csv`.

## 8. Comparação histórica (Colab) lado a lado — descritiva

Fontes: `historico/02.md` (tabelas Markdown reconstruídas; não são bytes originais). Sem concatenação nem ajuste conjunto; diferenças refletem hardware, bibliotecas, tipo de execução e sorteio. Não se exige reprodução numérica.

**Tratamentos**

| style | temperature | top_p | mean_tokens | colab_mean_total | V_intra_ddof0 | V_intra_ddof1 | colab_var_within | V_between | colab_var_between | strict_macro | colab_p_success | local_p_truncated | colab_p_truncated | local_success_per_1000 | colab_success_per_1000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| concise | 0.3 | 0.8 | 72.6667 | 72.8 | 14.2633 | 15.8481 | 10.7167 | 269.359 | 270.577 | 0.166667 | 0.166667 | 0.416667 | 0.416667 | 2.29358 | 2.28938 |
| concise | 0.3 | 1 | 71.75 | 71.8167 | 81.9217 | 91.0241 | 81.015 | 271.699 | 270.101 | 0.183333 | 0.183333 | 0.416667 | 0.416667 | 2.55517 | 2.5528 |
| concise | 0.9 | 0.8 | 69.6 | 70.4167 | 136.567 | 151.741 | 119.582 | 153.507 | 162.028 | 0.25 | 0.233333 | 0.366667 | 0.383333 | 3.59195 | 3.31361 |
| concise | 0.9 | 1 | 70.5333 | 70.1333 | 179.363 | 199.293 | 189.02 | 156.652 | 145.062 | 0.233333 | 0.233333 | 0.4 | 0.383333 | 3.30813 | 3.327 |
| detailed | 0.3 | 0.8 | 74.65 | 74.6333 | 64.115 | 71.2389 | 64.1133 | 307.312 | 307.619 | 0.35 | 0.35 | 0.233333 | 0.233333 | 4.68855 | 4.68959 |
| detailed | 0.3 | 1 | 74.8667 | 74.8667 | 105.583 | 117.315 | 105.583 | 293.132 | 293.132 | 0.366667 | 0.366667 | 0.25 | 0.25 | 4.8976 | 4.8976 |
| detailed | 0.9 | 0.8 | 73.75 | 76.35 | 128.205 | 142.45 | 163.145 | 228.616 | 219.516 | 0.366667 | 0.366667 | 0.2 | 0.25 | 4.97175 | 4.80244 |
| detailed | 0.9 | 1 | 78.2833 | 75.4167 | 146.655 | 162.95 | 135.702 | 271.548 | 239.575 | 0.35 | 0.333333 | 0.3 | 0.216667 | 4.47094 | 4.41989 |

**Efeitos médios entre famílias**

| metric | term | colab_mean_effect | local_mean_effect | local_sd_family | n_pos | n_neg |
| --- | --- | --- | --- | --- | --- | --- |
| H_policy_mean | P | 0.229007 | 0.210272 | 0.0880064 | 6 | 0 |
| H_policy_mean | S | -0.221765 | -0.203251 | 0.289214 | 2 | 4 |
| H_policy_mean | SP | -0.0891397 | -0.0671313 | 0.0931081 | 2 | 4 |
| H_policy_mean | ST | -0.17093 | -0.156297 | 0.149391 | 1 | 5 |
| H_policy_mean | STP | -0.0529927 | -0.0324754 | 0.0480555 | 0 | 6 |
| H_policy_mean | T | 0.428196 | 0.404184 | 0.170285 | 6 | 0 |
| H_policy_mean | TP | 0.145051 | 0.128257 | 0.0661687 | 6 | 0 |
| output_tokens | P | -0.491667 | 1.19167 | 5.06591 | 3 | 3 |
| output_tokens | S | -7.475 | -7.25 | 30.091 | 2 | 4 |
| output_tokens | SP | 0.141667 | 1.18333 | 3.2564 | 2 | 4 |
| output_tokens | ST | 1.58333 | 1.7 | 4.7421 | 4 | 2 |
| output_tokens | STP | -0.466667 | 0.616667 | 2.81641 | 3 | 3 |
| output_tokens | T | -0.45 | -0.441667 | 5.21272 | 3 | 3 |
| output_tokens | TP | -0.116667 | 1.54167 | 2.28 | 4 | 2 |
| total_tokens | P | -0.491667 | 1.19167 | 5.06591 | 3 | 3 |
| total_tokens | S | 4.025 | 4.25 | 27.4284 | 3 | 3 |
| total_tokens | SP | 0.141667 | 1.18333 | 3.2564 | 2 | 4 |
| total_tokens | ST | 1.58333 | 1.7 | 4.7421 | 4 | 2 |
| total_tokens | STP | -0.466667 | 0.616667 | 2.81641 | 3 | 3 |
| total_tokens | T | -0.45 | -0.441667 | 5.21272 | 3 | 3 |
| total_tokens | TP | -0.116667 | 1.54167 | 2.28 | 4 | 2 |
| success_pp | P | 4.62593e-16 | 0 | 2.73861 | 2 | 1 |
| success_pp | S | 15 | 15 | 69.2279 | 2 | 3 |
| success_pp | SP | -0.833333 | 0 | 3.53553 | 2 | 2 |
| success_pp | ST | -3.33333 | -3.33333 | 6.6458 | 1 | 4 |
| success_pp | STP | -0.833333 | 0 | 2.73861 | 1 | 2 |
| success_pp | T | 2.5 | 3.33333 | 8.89757 | 4 | 1 |
| success_pp | TP | -1.66667 | -1.66667 | 4.37798 | 1 | 2 |

**AUC pré-geração (estrito)**

| feature | colab_AUC_strict | local_AUC_strict | local_1_minus_AUC |
| --- | --- | --- | --- |
| H_raw_first | 0.724355 | 0.285397 | 0.714603 |
| H_policy_first | 0.72318 | 0.282832 | 0.717168 |
| pmax | 0.875291 | 0.874487 | 0.125513 |
| margin | 0.878742 | 0.878762 | 0.121238 |

**Greedy cap 48/96**

| task_id | T_out_48 | T_out_96 | eos_48 | eos_96 | colab_T_out_48 | colab_T_out_96 | colab_eos_48 | colab_eos_96 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOE_F07_EN_concise_digits | 2 | 2 | True | True | 2 | 2 | True | True |
| DOE_F07_EN_detailed_digits | 48 | 75 | False | True | 48 | 75 | False | True |
| DOE_F08_EN_concise_digits | 10 | 10 | True | True | 10 | 10 | True | True |
| DOE_F08_EN_detailed_digits | 7 | 7 | True | True | 7 | 7 | True | True |
| F01C_EN_concise | 48 | 96 | False | False | 48 | 96 | False | False |
| F01C_EN_detailed | 4 | 4 | True | True | 4 | 4 | True | True |
| F04_EN_concise | 14 | 14 | True | True | 14 | 14 | True | True |
| F04_EN_detailed | 12 | 12 | True | True | 12 | 12 | True | True |
| F10_EN_concise | 31 | 31 | True | True | 31 | 31 | True | True |
| F10_EN_detailed | 2 | 2 | True | True | 2 | 2 | True | True |
| F12_EN_concise | 48 | 96 | False | False | 48 | 96 | False | False |
| F12_EN_detailed | 13 | 13 | True | True | 13 | 13 | True | True |

**Células (48)**

| family | style | temperature | top_p | strict_k | colab_strict_k | delta_strict_k | tokens_mean | colab_mean_tokens | delta_mean_tokens | T_out_mean | colab_T_out | truncated | colab_truncated | delta_truncated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01C | concise | 0.3 | 0.8 | 0 | 0 | 0 | 98 | 98 | 0 | 48 | 48 | 10 | 10 | 0 |
| F01C | concise | 0.3 | 1 | 0 | 0 | 0 | 98 | 98 | 0 | 48 | 48 | 10 | 10 | 0 |
| F01C | concise | 0.9 | 0.8 | 2 | 2 | 0 | 80 | 80 | 0 | 30 | 30 | 6 | 6 | 0 |
| F01C | concise | 0.9 | 1 | 2 | 2 | 0 | 82.7 | 79.2 | 3.5 | 32.7 | 29.2 | 6 | 5 | 1 |
| F01C | detailed | 0.3 | 0.8 | 10 | 10 | 0 | 73 | 73 | 0 | 4 | 4 | 0 | 0 | 0 |
| F01C | detailed | 0.3 | 1 | 10 | 10 | 0 | 73 | 73 | 0 | 4 | 4 | 0 | 0 | 0 |
| F01C | detailed | 0.9 | 0.8 | 10 | 10 | 0 | 73 | 73 | 0 | 4 | 4 | 0 | 0 | 0 |
| F01C | detailed | 0.9 | 1 | 10 | 8 | 2 | 73 | 72.8 | 0.2 | 4 | 3.8 | 0 | 0 | 0 |
| F04 | concise | 0.3 | 0.8 | 0 | 0 | 0 | 60 | 60 | 0 | 14 | 14 | 0 | 0 | 0 |
| F04 | concise | 0.3 | 1 | 0 | 0 | 0 | 60 | 60 | 0 | 14 | 14 | 0 | 0 | 0 |
| F04 | concise | 0.9 | 0.8 | 2 | 1 | 1 | 59 | 59.4 | -0.4 | 13 | 13.4 | 0 | 0 | 0 |
| F04 | concise | 0.9 | 1 | 1 | 2 | -1 | 58.8 | 58.6 | 0.2 | 12.8 | 12.6 | 0 | 0 | 0 |
| F04 | detailed | 0.3 | 0.8 | 0 | 0 | 0 | 70 | 70 | 0 | 12 | 12 | 0 | 0 | 0 |
| F04 | detailed | 0.3 | 1 | 0 | 0 | 0 | 70.2 | 70.2 | 0 | 12.2 | 12.2 | 0 | 0 | 0 |
| F04 | detailed | 0.9 | 0.8 | 0 | 0 | 0 | 71 | 71 | 0 | 13 | 13 | 0 | 0 | 0 |
| F04 | detailed | 0.9 | 1 | 1 | 2 | -1 | 70 | 69.6 | 0.4 | 12 | 11.6 | 0 | 0 | 0 |
| F07 | concise | 0.3 | 0.8 | 10 | 10 | 0 | 52 | 52 | 0 | 2 | 2 | 0 | 0 | 0 |
| F07 | concise | 0.3 | 1 | 10 | 10 | 0 | 52 | 52 | 0 | 2 | 2 | 0 | 0 | 0 |
| F07 | concise | 0.9 | 0.8 | 8 | 8 | 0 | 52 | 52 | 0 | 2 | 2 | 0 | 0 | 0 |
| F07 | concise | 0.9 | 1 | 8 | 8 | 0 | 52 | 52 | 0 | 2 | 2 | 0 | 0 | 0 |
| F07 | detailed | 0.3 | 0.8 | 0 | 0 | 0 | 106 | 106 | 0 | 48 | 48 | 10 | 10 | 0 |
| F07 | detailed | 0.3 | 1 | 1 | 1 | 0 | 101.4 | 101.4 | 0 | 43.4 | 43.4 | 9 | 9 | 0 |
| F07 | detailed | 0.9 | 0.8 | 0 | 0 | 0 | 94.9 | 94.9 | 0 | 36.9 | 36.9 | 7 | 7 | 0 |
| F07 | detailed | 0.9 | 1 | 0 | 0 | 0 | 93.6 | 88.6 | 5 | 35.6 | 30.6 | 6 | 5 | 1 |
| F08 | concise | 0.3 | 0.8 | 0 | 0 | 0 | 61.1 | 61.1 | 0 | 9.1 | 9.1 | 0 | 0 | 0 |
| F08 | concise | 0.3 | 1 | 1 | 1 | 0 | 72.9 | 72.9 | 0 | 20.9 | 20.9 | 3 | 3 | 0 |
| F08 | concise | 0.9 | 0.8 | 3 | 3 | 0 | 64.2 | 64.2 | 0 | 12.2 | 12.2 | 0 | 0 | 0 |
| F08 | concise | 0.9 | 1 | 2 | 1 | 1 | 72.5 | 72.8 | -0.3 | 20.5 | 20.8 | 3 | 3 | 0 |
| F08 | detailed | 0.3 | 0.8 | 1 | 1 | 0 | 84.4 | 84.4 | 0 | 24.4 | 24.4 | 4 | 4 | 0 |
| F08 | detailed | 0.3 | 1 | 1 | 1 | 0 | 90.9 | 90.9 | 0 | 30.9 | 30.9 | 6 | 6 | 0 |
| F08 | detailed | 0.9 | 0.8 | 2 | 2 | 0 | 89.1 | 89.1 | 0 | 29.1 | 29.1 | 5 | 5 | 0 |
| F08 | detailed | 0.9 | 1 | 0 | 0 | 0 | 97.6 | 98.3 | -0.7 | 37.6 | 38.3 | 7 | 7 | 0 |
| F10 | concise | 0.3 | 0.8 | 0 | 0 | 0 | 76.9 | 77.7 | -0.8 | 39.9 | 40.7 | 5 | 5 | 0 |
| F10 | concise | 0.3 | 1 | 0 | 0 | 0 | 59.6 | 60 | -0.4 | 22.6 | 23 | 2 | 2 | 0 |
| F10 | concise | 0.9 | 0.8 | 0 | 0 | 0 | 74.4 | 78.9 | -4.5 | 37.4 | 41.9 | 6 | 7 | -1 |
| F10 | concise | 0.9 | 1 | 1 | 1 | 0 | 69.2 | 70.2 | -1 | 32.2 | 33.2 | 5 | 5 | 0 |
| F10 | detailed | 0.3 | 0.8 | 10 | 10 | 0 | 49 | 49 | 0 | 2 | 2 | 0 | 0 | 0 |
| F10 | detailed | 0.3 | 1 | 10 | 10 | 0 | 49 | 49 | 0 | 2 | 2 | 0 | 0 | 0 |
| F10 | detailed | 0.9 | 0.8 | 10 | 10 | 0 | 49 | 49 | 0 | 2 | 2 | 0 | 0 | 0 |
| F10 | detailed | 0.9 | 1 | 10 | 10 | 0 | 49 | 49 | 0 | 2 | 2 | 0 | 0 | 0 |
| F12 | concise | 0.3 | 0.8 | 0 | 0 | 0 | 88 | 88 | 0 | 48 | 48 | 10 | 10 | 0 |
| F12 | concise | 0.3 | 1 | 0 | 0 | 0 | 88 | 88 | 0 | 48 | 48 | 10 | 10 | 0 |
| F12 | concise | 0.9 | 0.8 | 0 | 0 | 0 | 88 | 88 | 0 | 48 | 48 | 10 | 10 | 0 |
| F12 | concise | 0.9 | 1 | 0 | 0 | 0 | 88 | 88 | 0 | 48 | 48 | 10 | 10 | 0 |
| F12 | detailed | 0.3 | 0.8 | 0 | 0 | 0 | 65.5 | 65.4 | 0.1 | 13.5 | 13.4 | 0 | 0 | 0 |
| F12 | detailed | 0.3 | 1 | 0 | 0 | 0 | 64.7 | 64.7 | 0 | 12.7 | 12.7 | 0 | 0 | 0 |
| F12 | detailed | 0.9 | 0.8 | 0 | 0 | 0 | 65.5 | 81.1 | -15.6 | 13.5 | 29.1 | 0 | 3 | -3 |
| F12 | detailed | 0.9 | 1 | 0 | 0 | 0 | 86.5 | 74.2 | 12.3 | 34.5 | 22.2 | 5 | 1 | 4 |

**Diagnóstico estático (432)** — diferença local − Colab: |ΔH_raw| máx. 0.00812; |ΔH_T| máx. 0.0435; |ΔH_filtrado| máx. 0.0435; |Δsuporte| máx. 9 bits/IDs (linhas completas em `analysis/historical_static.csv`).

### 8.1 Discussão: achados, interpretação, comparação e limitações

**Achados (valores observados; descritivos e condicionais às 6 famílias):**
- Das 480 gerações amostradas, 155 (32.3 %) atingiram o teto de 48 tokens sem EOS; sucesso estrito 28.3 %, normalizado 45.0 %, ND de semântica 43.8 %.
- Por estilo (todas as famílias): concise T_in 45.8, T_out 25.3, truncadas 40.0 %, estrito 20.8 %, normalizado 35.8 %; detailed T_in 57.3, T_out 18.1, truncadas 24.6 %, estrito 35.8 %, normalizado 54.2 %.
- Efeito médio de S (detailed − concise, média das 6 famílias): T_in +11.50, T_out -7.25 (famílias positivas/negativas 2/4; DP entre famílias 30.1), T_tot +4.25 [2.35; 6.06], truncamento -15.4 p.p., sucesso normalizado +18.3 p.p. (famílias positivas/negativas 4/2).
- Efeito médio de T (temperatura 0,9 − 0,3): T_tot -0.44 [-2.24; 1.38], truncamento -1.2 p.p. [-6.2; 3.8], sucesso normalizado +2.5 p.p. [-1.2; 6.2]; H_policy médio da trajetória +0.404 bits.
- Efeito médio de P (top-p 1,0 − 0,8): T_tot +1.19 [-0.65; 3.03], truncamento +3.8 p.p. [-1.2; 8.8], sucesso normalizado -0.8 p.p. [-4.6; 2.9]; H_policy médio da trajetória +0.210 bits.
- Dos 21 pares (termo × {T_tot, truncamento, sucesso normalizado}), 3 têm intervalo *bootstrap* de sementes que exclui zero; o intervalo reflete só a variabilidade entre sementes (6 famílias fixas).
- Variância de T_tot por tratamento: V_intra 14.3–179.4, V_entre 153.5–307.3 tokens²; a parcela entre famílias é 47–95 % da variância total (identidade ddof = 0 verificada).
- Efeito de S por família (T_out em tokens; truncamento em p.p.): F01C: -35.7 / -80.0; F04: -1.1 / +0.0; F07: +39.0 / +80.0; F08: +14.8 / +40.0; F10: -31.0 / -45.0; F12: -29.4 / -87.5.
- Associações pré-geração com sucesso estrito (AUC pooled, 12 prefixos): p_max 0.874, margem 0.879, H_raw_first 0.285, T_in 0.580; como só há 12 valores distintos, isto descreve diferenças entre tarefas, não poder preditivo para tarefas novas.
- Estático: no suporte mapeado fixo H(T) cresce com T nos 12 prefixos e a derivada analítica coincide com a diferença central; com p = 1 e k = 0 o suporte matemático é 151665 IDs, mas o efetivo em float32 cai para 364 em T = 0,1 (*underflow*) — diferença entre suporte matemático e numérico.
- Política: 1 das 432 transformações e 4 posições geradas diferiram da política estrita só por empate exato/arredondamento de fronteira de top-p; todas foram aceitas pelo critério pré-registrado (D21) e sinalizadas.

**Interpretação (hipóteses a testar; não conclusões):**
- O estilo detalhado soma +11.5 tokens à entrada **por construção**; o efeito sobre a saída tem sinais opostos entre famílias (DP entre famílias de 30.1 tokens contra efeito médio de -7.2). A hipótese compatível com esses dados é que a redação do contrato (e não o comprimento do prompt) governa a conclusão ou o truncamento da resposta em cada família; o desenho não separa redação de comprimento (S é a redação inteira) e essa hipótese fica para o 02-B.
- Os efeitos de T e p sobre T_tot são pequenos frente à variância entre famílias; 18 dos 21 pares (termo × resposta) têm intervalo de sementes que inclui zero. Isso é compatível com efeito pequeno ou nulo neste domínio de T e p, mas **não** demonstra equivalência (6 famílias, sem margem de equivalência pré-definida).
- O H_policy médio da trajetória aumenta com T em 6/6 famílias (+0.404 bits em média) e com p em 6/6 (+0.210), enquanto o efeito em T_tot é pequeno e de sinal misto: H alta da distribuição não se traduz diretamente em mais tokens nem em menor qualidade neste desenho.

**Comparação histórica (descritiva; Colab × local, sem pooling):**
- Das 48 células, 33 têm média de tokens idêntica à do Colab, 43 o mesmo número de sucessos estritos e 43 a mesma contagem de truncamentos; máximo |Δ média| 15.6 tokens. As sementes do plano são as mesmas e o modelo, a revisão e a versão do PyTorch declaradas no relatório histórico coincidem; as diferenças restantes são compatíveis com kernels/GPU distintos, mas a causa não foi isolada.
- Estático: |ΔH_raw| máx. 0.0081 bits (mediana 0.0012); |ΔH_filtrado| máx. 0.0435; |Δsuporte| máx. 9 IDs.
- AUC pré-geração: p_max e margem coincidem com o histórico; H_raw_first e H_policy_first aparecem aproximadamente como 1 − AUC local. A orientação do AUC no relatório histórico não está documentada; a coincidência com a orientação invertida é uma hipótese não confirmada.

**Limitações específicas destes achados:** 6 famílias escolhidas por desenho e 12 prefixos; sementes distintas por célula (sem pareamento entre T e p); S inclui a redação; teto de 48 tokens censura T_out (160 das 504 gerações truncadas); ND por formato não conforme não distingue resposta correta de incorreta; F10 concise é condicional sem premissa; sensibilidade excluindo cada família está só no Pareto (§6.4); não há margem de equivalência; AUC e LOFO são descritivos.

## 9. Registros individuais

| run_id | task_id | family | style | phase | rep | seed | temperature | top_p | top_k | cap | prompt_tokens | output_tokens | output_content_tokens | total_tokens | eos | truncated | stop_reason | eos_at_cap | response | format_ok | semantic_ok | eligible | success | normalized_success | removed_fence | outcome | nd_reason | H_raw_first | H_policy_first | pmax | margin | H_policy_mean | S_sample | filter_delta | tie_variants | seconds | eval_seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOE_F07_EN_concise_digits__greedy_48 | DOE_F07_EN_concise_digits | F07 | concise | baseline | 0 | 1262254601 | ND | ND | ND | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0446976 | 0.0002818 |
| DOE_F07_EN_concise_digits__greedy_96 | DOE_F07_EN_concise_digits | F07 | concise | cap_diagnostic | 0 | 1105178527 | ND | ND | ND | 96 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0438997 | 7.28e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01 | DOE_F07_EN_concise_digits | F07 | concise | main | 1 | 325562234 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.04323 | 4.93e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r02 | DOE_F07_EN_concise_digits | F07 | concise | main | 2 | 4019055357 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0406924 | 3.73e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r03 | DOE_F07_EN_concise_digits | F07 | concise | main | 3 | 2427745029 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0461465 | 3.49e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r04 | DOE_F07_EN_concise_digits | F07 | concise | main | 4 | 3687718421 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0489199 | 8.48e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r05 | DOE_F07_EN_concise_digits | F07 | concise | main | 5 | 3433204194 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0502617 | 3.86e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r06 | DOE_F07_EN_concise_digits | F07 | concise | main | 6 | 980817953 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0447276 | 4.5e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r07 | DOE_F07_EN_concise_digits | F07 | concise | main | 7 | 3984651720 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0464128 | 4.03e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r08 | DOE_F07_EN_concise_digits | F07 | concise | main | 8 | 3271763117 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0463061 | 7.7e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r09 | DOE_F07_EN_concise_digits | F07 | concise | main | 9 | 3466454093 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0500365 | 3.96e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r10 | DOE_F07_EN_concise_digits | F07 | concise | main | 10 | 1629778133 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0483165 | 3.45e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01 | DOE_F07_EN_concise_digits | F07 | concise | main | 1 | 86489303 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0458025 | 8.56e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02 | DOE_F07_EN_concise_digits | F07 | concise | main | 2 | 864881769 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0399477 | 4.12e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r03 | DOE_F07_EN_concise_digits | F07 | concise | main | 3 | 1422451728 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0448445 | 5.09e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r04 | DOE_F07_EN_concise_digits | F07 | concise | main | 4 | 3117003012 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0428769 | 3.66e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r05 | DOE_F07_EN_concise_digits | F07 | concise | main | 5 | 1406600566 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0427447 | 3.45e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r06 | DOE_F07_EN_concise_digits | F07 | concise | main | 6 | 2421677175 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0473094 | 3.43e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r07 | DOE_F07_EN_concise_digits | F07 | concise | main | 7 | 3399205816 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0439781 | 3.61e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r08 | DOE_F07_EN_concise_digits | F07 | concise | main | 8 | 1703517628 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0429491 | 7.82e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r09 | DOE_F07_EN_concise_digits | F07 | concise | main | 9 | 41974767 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0429142 | 3.7e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r10 | DOE_F07_EN_concise_digits | F07 | concise | main | 10 | 1487179375 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0438353 | 4.16e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01 | DOE_F07_EN_concise_digits | F07 | concise | main | 1 | 2384822539 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0592892 | 3.6e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r02 | DOE_F07_EN_concise_digits | F07 | concise | main | 2 | 865922738 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0469301 | 3.46e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r03 | DOE_F07_EN_concise_digits | F07 | concise | main | 3 | 4166581844 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0431688 | 3.92e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r04 | DOE_F07_EN_concise_digits | F07 | concise | main | 4 | 2325083272 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0456616 | 3.49e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r05 | DOE_F07_EN_concise_digits | F07 | concise | main | 5 | 1342525630 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0433488 | 5.38e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r06 | DOE_F07_EN_concise_digits | F07 | concise | main | 6 | 4110901922 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0436666 | 3.36e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07 | DOE_F07_EN_concise_digits | F07 | concise | main | 7 | 4090212540 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0432282 | 0.0001729 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r08 | DOE_F07_EN_concise_digits | F07 | concise | main | 8 | 1654294699 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 5 | True | False | True | False | False | False | semantica_incorreta | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 2.67519 | 1.11941e-07 | 0 | 0.0440449 | 3.45e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r09 | DOE_F07_EN_concise_digits | F07 | concise | main | 9 | 4014109931 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0533182 | 4.3e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r10 | DOE_F07_EN_concise_digits | F07 | concise | main | 10 | 2120983219 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 5 | True | False | True | False | False | False | semantica_incorreta | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 2.67519 | 1.11941e-07 | 0 | 0.0466136 | 3.46e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01 | DOE_F07_EN_concise_digits | F07 | concise | main | 1 | 3457140812 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0475411 | 8.59e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r02 | DOE_F07_EN_concise_digits | F07 | concise | main | 2 | 3973624057 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0460615 | 3.93e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r03 | DOE_F07_EN_concise_digits | F07 | concise | main | 3 | 3503225615 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0424732 | 8.06e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r04 | DOE_F07_EN_concise_digits | F07 | concise | main | 4 | 1680047421 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 3 | True | False | True | False | False | False | semantica_incorreta | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.753752 | 5.99747 | 1.38367e-07 | 0 | 0.0520167 | 5.4e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05 | DOE_F07_EN_concise_digits | F07 | concise | main | 5 | 2329555711 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 6 | True | False | True | False | False | False | semantica_incorreta | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.741342 | 5.10953 | 1.38367e-07 | 0 | 0.0422647 | 0.0001159 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r06 | DOE_F07_EN_concise_digits | F07 | concise | main | 6 | 1822215076 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0423748 | 4.08e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07 | DOE_F07_EN_concise_digits | F07 | concise | main | 7 | 1887477782 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0431111 | 3.34e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08 | DOE_F07_EN_concise_digits | F07 | concise | main | 8 | 221337393 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0456338 | 9.87e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r09 | DOE_F07_EN_concise_digits | F07 | concise | main | 9 | 170344656 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0414382 | 4.26e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r10 | DOE_F07_EN_concise_digits | F07 | concise | main | 10 | 990177969 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0454826 | 3.96e-05 |
| DOE_F07_EN_detailed_digits__greedy_48 | DOE_F07_EN_detailed_digits | F07 | detailed | baseline | 0 | 4154184576 | ND | ND | ND | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0 | 0.324407 | 0.0637387 | 0 | 0 | 0 | 0 | 0.927883 | 3.87e-05 |
| DOE_F07_EN_detailed_digits__greedy_96 | DOE_F07_EN_detailed_digits | F07 | detailed | cap_diagnostic | 0 | 2702915869 | ND | ND | ND | 96 | 58 | 75 | 74 | 133 | True | False | eos | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{12}{3} = 4<br>\]<br><br>Thus, the arithmetic mean of the observations is \(\boxed{4}\). | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.1237 | 0 | 0.324407 | 0.0637387 | 0 | 0 | 0 | 0 | 1.44114 | 3.05e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 1 | 2485373013 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values together:<br>   \[<br>   2 + 4 + 6 = 12<br>   | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0734646 | 3.27963 | 5.58235e-07 | 0 | 1.00832 | 4.32e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r02 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 2 | 3532087855 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0189611 | 0.567849 | 5.58235e-07 | 0 | 0.950171 | 2.77e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r03 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 3 | 3239873933 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0189611 | 0.567849 | 5.58235e-07 | 0 | 0.942423 | 6.15e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 4 | 351265237 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0189611 | 0.567849 | 5.58235e-07 | 0 | 0.935097 | 5.79e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r05 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 5 | 648257617 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values together:<br>   \[<br>   2 + 4 + 6 = 12<br>   | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0734646 | 3.27963 | 5.58235e-07 | 0 | 0.99128 | 3.26e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 6 | 1759671659 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we can use the formula for the arithmetic mean:<br><br>\[<br>\text{Arithmetic Mean} = \frac{\text{Sum of Observations}} | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0526495 | 3.67402 | 5.58235e-07 | 0 | 0.966513 | 9.86e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r07 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 7 | 3819732269 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0189611 | 0.567849 | 5.58235e-07 | 0 | 0.971883 | 7.94e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r08 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 8 | 1878197610 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values together:<br>   \[<br>   2 + 4 + 6 = 12<br>   | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0734646 | 3.27963 | 5.58235e-07 | 0 | 0.970943 | 3.75e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r09 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 9 | 434746861 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0189611 | 0.567849 | 5.58235e-07 | 0 | 0.975601 | 2.81e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r10 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 10 | 3840037545 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values of the observations together:<br>   \[<br>   2 + 4 + 6 = 1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0734646 | 3.73048 | 5.58235e-07 | 0 | 0.953113 | 2.91e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 1 | 954105114 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values of the observations together:<br>   \[<br>   2 + 4 + 6 = 1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.134232 | 4.61449 | 5.59589e-07 | 0 | 0.914438 | 3.34e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r02 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 2 | 1346323821 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.075942 | 1.46779 | 5.59589e-07 | 0 | 0.961453 | 2.84e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r03 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 3 | 471706087 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values of the observations together:<br>   \[<br>   2 + 4 + 6 = 1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.134232 | 4.61449 | 5.59589e-07 | 0 | 0.936675 | 4.93e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r04 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 4 | 599527344 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.075942 | 1.46779 | 5.59589e-07 | 0 | 0.953874 | 2.68e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r05 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 5 | 1828664244 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.075942 | 1.46779 | 5.59589e-07 | 0 | 0.92923 | 4.02e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r06 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 6 | 1953509125 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.075942 | 1.46779 | 5.59589e-07 | 0 | 0.951255 | 5.28e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r07 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 7 | 395057231 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Sum the values of the observations.<br>2. Divide the sum by the number of observations.<br><br>Let's go through these | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.160025 | 10.0139 | 5.59589e-07 | 0 | 0.938277 | 2.84e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r08 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 8 | 2364442247 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.075942 | 1.46779 | 5.59589e-07 | 0 | 0.95535 | 2.97e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r09 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 9 | 3415480594 | 0.3 | 1 | 0 | 48 | 58 | 2 | 1 | 60 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.650133 | 7.07876 | 5.59589e-07 | 0 | 0.0465125 | 3.52e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r10 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 10 | 3547192004 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the three observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Mean} = \frac{2 + 4 + 6}{3} = \frac{12 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.0677685 | 6.62265 | 5.59589e-07 | 0 | 0.994097 | 2.9e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 1 | 3907103967 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated by summing all the observations and then dividing by the number of observations. <br><br>The formula for the arithmetic mean is:<br><br>\[ \text{Mean} = | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.387655 | 14.6715 | 2.52815e-07 | 0 | 0.92421 | 4.57e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r02 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 2 | 2401898961 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.156839 | 4.4288 | 2.38054e-07 | 0 | 0.930944 | 2.68e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r03 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 3 | 1666300240 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values of the observations together:<br>   \[<br>   2 + 4 + 6 = 1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.221179 | 7.52952 | 2.43111e-07 | 0 | 0.954814 | 2.83e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r04 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 4 | 70994927 | 0.9 | 0.8 | 0 | 48 | 58 | 29 | 28 | 87 | True | False | eos | False | The arithmetic mean of the observations 2, 4, and 6 is (2+4+6)/3 = 6. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.208283 | 8.34623 | 1.25603e-07 | 0 | 0.568385 | 2.83e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r05 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 5 | 398798652 | 0.9 | 0.8 | 0 | 48 | 58 | 2 | 1 | 60 | True | False | eos | False | 3 | True | False | True | False | False | False | semantica_incorreta | ND | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 1.24183 | 3.26988 | 8.62592e-08 | 0 | 0.0427647 | 3.4e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r06 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 6 | 524096985 | 0.9 | 0.8 | 0 | 48 | 58 | 2 | 1 | 60 | True | False | eos | False | 3 | True | False | True | False | False | False | semantica_incorreta | ND | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 1.24183 | 3.26988 | 8.62592e-08 | 0 | 0.0455728 | 3.59e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 7 | 2117848451 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To find the arithmetic mean of the three observations 2, 4, and 6, we can use the formula for the arithmetic mean, which is the sum of the observations divided by the number of observations. Here are the steps:<br><br> | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.240216 | 12.095 | 2.48806e-07 | 0 | 0.946243 | 5.03e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r08 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 8 | 1262353930 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the three observations 2, 4, and 6 is calculated by summing all the observations and then dividing by the number of observations. This can be done in Python as follows:<br><br>```python<br># Define the | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.324776 | 16.254 | 3.351e-07 | 0 | 0.96838 | 2.65e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r09 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 9 | 1273044604 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the three observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{\text{Sum of Observations}}{\text{Number of Observations | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.159848 | 7.14829 | 2.43111e-07 | 0 | 0.961226 | 2.84e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 10 | 3024709354 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated by summing up all the values and dividing by the count of the observations. In this case, the sum is \(2 + 4 + 6 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.353799 | 19.9108 | 2.38054e-07 | 0 | 3.19102 | 0.0002402 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 1 | 1549677222 | 0.9 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the three observations 2, 4, and 6 is:<br><br>\[<br>\frac{2 + 4 + 6}{3} = \frac{12}{3} = 4<br>\] | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.328454 | 11.6759 | 4.07969e-07 | 0 | 0.955558 | 7.44e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r02 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 2 | 2615158024 | 0.9 | 1 | 0 | 48 | 58 | 48 | 47 | 106 | True | False | eos | True | ```python<br># Define the set of observations<br>observations = [2, 4, 6]<br><br># Calculate the arithmetic mean<br>mean = sum(observations) / len(observations)<br><br># Output the result<br>print(mean)<br>``` | False | ND | True | False | False | True | ND_formato_nao_conforme | nonconforming_format | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.385208 | 20.9369 | 2.71961e-07 | 0 | 0.921363 | 3.24e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r03 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 3 | 397796435 | 0.9 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the three observations 2, 4, and 6 can be calculated by adding their values together and then dividing by the number of observations. In this case, the mean is \(\frac{2 + 4 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.663517 | 31.4588 | 3.94381e-07 | 0 | 0.968706 | 2.76e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r04 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 4 | 3237940396 | 0.9 | 1 | 0 | 48 | 58 | 16 | 15 | 74 | True | False | eos | False | (2 + 4 + 6) / 3 = 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.354426 | 9.46721 | 1.68494e-07 | 0 | 0.36831 | 3.02e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r05 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 5 | 4255802273 | 0.9 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | 1. First, we add up all the values of the three observations: <br>   2 + 4 + 6 = 12<br><br>2. Next, we divide the total sum by the number of observations (which is  | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.779581 | 36.6603 | 3.36437e-07 | 0 | 0.923775 | 2.89e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r06 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 6 | 451610940 | 0.9 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is given by the formula:<br><br>\[<br>\text{Mean} = \frac{\text{Sum of the observations}}{\text{Number of observations}}<br>\]<br><br> | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.394211 | 13.0968 | 2.63514e-07 | 0 | 0.925271 | 5.48e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r07 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 7 | 3789690772 | 0.9 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of three observations is computed by summing up all observations and dividing by the number of observations. <br><br>For this set of observations: 2, 4, and 6,<br><br>\[ \text{Arithmetic Mean} = | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.840535 | 48.6482 | 2.55494e-07 | 0 | 0.974495 | 2.71e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r08 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 8 | 3936846707 | 0.9 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the three observations 2, 4, and 6, you add the values together and then divide by the number of terms. Let's do this step-by-step:<br><br>\[<br>\text{Arithmetic | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.612128 | 43.7126 | 2.54074e-07 | 0 | 0.953046 | 2.88e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r09 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 9 | 1733032400 | 0.9 | 1 | 0 | 48 | 58 | 2 | 1 | 60 | True | False | eos | False | 3 | True | False | True | False | False | False | semantica_incorreta | ND | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 1.76613 | 3.54124 | 8.03095e-08 | 0 | 0.0423454 | 4.3e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r10 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 10 | 1926250560 | 0.9 | 1 | 0 | 48 | 58 | 2 | 1 | 60 | True | False | eos | False | 3 | True | False | True | False | False | False | semantica_incorreta | ND | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 1.76613 | 3.54124 | 8.03095e-08 | 0 | 0.0438608 | 3.43e-05 |
| DOE_F08_EN_concise_digits__greedy_48 | DOE_F08_EN_concise_digits | F08 | concise | baseline | 0 | 3733983373 | ND | ND | ND | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0 | 0 | 0 | 0 | 0.208981 | 0.0002757 |
| DOE_F08_EN_concise_digits__greedy_96 | DOE_F08_EN_concise_digits | F08 | concise | cap_diagnostic | 0 | 381287286 | ND | ND | ND | 96 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0 | 0 | 0 | 0 | 0.203309 | 2.84e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01 | DOE_F08_EN_concise_digits | F08 | concise | main | 1 | 2280419460 | 0.3 | 0.8 | 0 | 48 | 52 | 4 | 3 | 56 | True | False | eos | False | 1.0 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 0 | 0.300381 | 0.14085 | 0.171116 | 4.10734 | 6.94941e-08 | 0 | 0.0866139 | 0.0001517 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02 | DOE_F08_EN_concise_digits | F08 | concise | main | 2 | 4122037857 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.202479 | 3.08e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r03 | DOE_F08_EN_concise_digits | F08 | concise | main | 3 | 1952685410 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.226978 | 6.67e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r04 | DOE_F08_EN_concise_digits | F08 | concise | main | 4 | 1238715406 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.207447 | 6.06e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r05 | DOE_F08_EN_concise_digits | F08 | concise | main | 5 | 1438094570 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.212613 | 2.92e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r06 | DOE_F08_EN_concise_digits | F08 | concise | main | 6 | 3526561086 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.232672 | 3.37e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r07 | DOE_F08_EN_concise_digits | F08 | concise | main | 7 | 1412802496 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.22207 | 5.72e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r08 | DOE_F08_EN_concise_digits | F08 | concise | main | 8 | 4291232541 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.213419 | 2.73e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r09 | DOE_F08_EN_concise_digits | F08 | concise | main | 9 | 2574496520 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.197176 | 3.32e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r10 | DOE_F08_EN_concise_digits | F08 | concise | main | 10 | 952783674 | 0.3 | 0.8 | 0 | 48 | 52 | 7 | 6 | 59 | True | False | eos | False | 1. sqrt(2) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.224189 | 5.52968 | 5.37027e-07 | 0 | 0.165572 | 5.03e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01 | DOE_F08_EN_concise_digits | F08 | concise | main | 1 | 3643863274 | 0.3 | 1 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.269598 | 0.720547 | 1.9834e-07 | 0 | 0.229671 | 3.29e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r02 | DOE_F08_EN_concise_digits | F08 | concise | main | 2 | 721444178 | 0.3 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | 1. **Calculate the mean (average) of the data set:**<br>   \[<br>   \mu = \frac{2 + 4}{2} = 3<br>   \]<br><br>2. **Compute the squared differences from the | False | ND | True | False | False | False | ND_truncamento | truncation | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.211646 | 11.224 | 5.38373e-07 | 0 | 0.962422 | 5.7e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r03 | DOE_F08_EN_concise_digits | F08 | concise | main | 3 | 1572104991 | 0.3 | 1 | 0 | 48 | 52 | 5 | 4 | 57 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.157905 | 3.26377 | 2.60743e-08 | 0 | 0.114127 | 4.24e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r04 | DOE_F08_EN_concise_digits | F08 | concise | main | 4 | 117724129 | 0.3 | 1 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.269598 | 0.720547 | 1.9834e-07 | 0 | 0.205182 | 3.16e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r05 | DOE_F08_EN_concise_digits | F08 | concise | main | 5 | 4218348617 | 0.3 | 1 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.269598 | 0.720547 | 1.9834e-07 | 0 | 0.208415 | 3.46e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r06 | DOE_F08_EN_concise_digits | F08 | concise | main | 6 | 3489829702 | 0.3 | 1 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.269598 | 0.720547 | 1.9834e-07 | 0 | 0.222184 | 3.39e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r07 | DOE_F08_EN_concise_digits | F08 | concise | main | 7 | 67092386 | 0.3 | 1 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.269598 | 0.720547 | 1.9834e-07 | 0 | 0.204057 | 2.94e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r08 | DOE_F08_EN_concise_digits | F08 | concise | main | 8 | 2389132605 | 0.3 | 1 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.269598 | 0.720547 | 1.9834e-07 | 0 | 0.206141 | 3.17e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r09 | DOE_F08_EN_concise_digits | F08 | concise | main | 9 | 3749598153 | 0.3 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | 1. (2-2)^2 = 0<br>2. (4-2)^2 = 4<br>3. Sum of squared differences = 0 + 4 = 4<br>4. Number of observations = 2 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.154706 | 16.5595 | 2.62912e-07 | 0 | 0.926036 | 3.05e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r10 | DOE_F08_EN_concise_digits | F08 | concise | main | 10 | 248783877 | 0.3 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | 1. Calculate the mean of the data set.<br>2. Subtract the mean from each data point.<br>3. Square the result of step 2.<br>4. Sum the squared results.<br>5. Divide the sum by (n-1) | False | ND | True | False | False | False | ND_truncamento | truncation | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.250705 | 15.6128 | 7.36186e-07 | 0 | 0.947077 | 3.42e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01 | DOE_F08_EN_concise_digits | F08 | concise | main | 1 | 3016420904 | 0.9 | 0.8 | 0 | 48 | 52 | 19 | 18 | 71 | True | False | eos | False | 1.5396035454945807 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 2.34231 | 39.5985 | 0.0933199 | 2 | 0.395231 | 9.71e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r02 | DOE_F08_EN_concise_digits | F08 | concise | main | 2 | 2941229585 | 0.9 | 0.8 | 0 | 48 | 52 | 5 | 4 | 57 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.462523 | 2.23082 | 6.4626e-08 | 0 | 0.1069 | 3.19e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r03 | DOE_F08_EN_concise_digits | F08 | concise | main | 3 | 493338589 | 0.9 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.86834 | 4.45765 | 1.11214e-07 | 0 | 0.202912 | 2.88e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r04 | DOE_F08_EN_concise_digits | F08 | concise | main | 4 | 1264594388 | 0.9 | 0.8 | 0 | 48 | 52 | 4 | 3 | 56 | True | False | eos | False | 2.0 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 1.42288 | 5.5978 | 1.79485e-07 | 0 | 0.123703 | 0.0002888 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05 | DOE_F08_EN_concise_digits | F08 | concise | main | 5 | 2211329430 | 0.9 | 0.8 | 0 | 48 | 52 | 6 | 5 | 58 | True | False | eos | False | 1.414 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 1.16776 | 6.75694 | 4.23847e-07 | 0 | 0.133574 | 0.0001384 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r06 | DOE_F08_EN_concise_digits | F08 | concise | main | 6 | 1506162001 | 0.9 | 0.8 | 0 | 48 | 52 | 19 | 18 | 71 | True | False | eos | False | 1. 2: sqrt(2)<br>2. 4: sqrt(4) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.457021 | 8.37747 | 1.11214e-07 | 0 | 0.390139 | 3.45e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r07 | DOE_F08_EN_concise_digits | F08 | concise | main | 7 | 1562154691 | 0.9 | 0.8 | 0 | 48 | 52 | 19 | 18 | 71 | True | False | eos | False | 1.4142135623730951 | False | True | True | False | False | False | semantica_correta_sem_sucesso | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.368766 | 6.76946 | 4.23847e-07 | 0 | 0.40516 | 0.0001414 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r08 | DOE_F08_EN_concise_digits | F08 | concise | main | 8 | 2695207297 | 0.9 | 0.8 | 0 | 48 | 52 | 30 | 29 | 82 | True | False | eos | False | For 2 and 4, compute sample standard deviation (n−1) as sqrt(2), sqrt(4) = 2. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.347429 | 11.7811 | 3.62913e-07 | 0 | 0.593568 | 2.76e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09 | DOE_F08_EN_concise_digits | F08 | concise | main | 9 | 696120314 | 0.9 | 0.8 | 0 | 48 | 52 | 5 | 4 | 57 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.462523 | 2.23082 | 6.4626e-08 | 0 | 0.121184 | 5.82e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10 | DOE_F08_EN_concise_digits | F08 | concise | main | 10 | 651154783 | 0.9 | 0.8 | 0 | 48 | 52 | 5 | 4 | 57 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.462523 | 2.23082 | 6.4626e-08 | 0 | 0.103816 | 6.12e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01 | DOE_F08_EN_concise_digits | F08 | concise | main | 1 | 800260889 | 0.9 | 1 | 0 | 48 | 52 | 19 | 18 | 71 | True | False | eos | False | 1. 2: sqrt(2)<br>2. 4: sqrt(4) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 0.857211 | 10.104 | 1.01586e-07 | 0 | 0.387901 | 4.5e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r02 | DOE_F08_EN_concise_digits | F08 | concise | main | 2 | 1125079734 | 0.9 | 1 | 0 | 48 | 52 | 9 | 8 | 61 | True | False | eos | False | sqrt(2), sqrt(4) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 0.598571 | 5.61801 | 1.53151e-07 | 0 | 0.187359 | 3.64e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r03 | DOE_F08_EN_concise_digits | F08 | concise | main | 3 | 2983429968 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | 1. Sum of 2: 2 * (2 + 4)<br>2. Sum of 2 + 4: 6<br>3. Sum of 2 + 4 + 2 (for the mean): 1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 1.19083 | 72.0474 | 1.73894e-07 | 0 | 0.985672 | 7.19e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04 | DOE_F08_EN_concise_digits | F08 | concise | main | 4 | 4060866900 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | 1. **Sample Mean Calculation:**<br>   To compute the sample mean, we sum all the numbers and divide by the number of observations.<br><br>   Let's denote the numbers by \( x_1, x_2, \ldots, | False | ND | True | False | False | False | ND_truncamento | truncation | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 1.06039 | 45.0503 | 3.32793e-07 | 0 | 0.985115 | 5.1e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r05 | DOE_F08_EN_concise_digits | F08 | concise | main | 5 | 459674696 | 0.9 | 1 | 0 | 48 | 52 | 5 | 4 | 57 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 1.04502 | 2.99556 | 1.53151e-07 | 0 | 0.108774 | 7.62e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r06 | DOE_F08_EN_concise_digits | F08 | concise | main | 6 | 87304862 | 0.9 | 1 | 0 | 48 | 52 | 19 | 18 | 71 | True | False | eos | False | 0.3333333333333333 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 0.68996 | 12.9621 | 1.12658e-07 | 0 | 0.403419 | 0.0001696 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r07 | DOE_F08_EN_concise_digits | F08 | concise | main | 7 | 2161647730 | 0.9 | 1 | 0 | 48 | 52 | 2 | 1 | 54 | True | False | eos | False | 5 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 2.22341 | 6.18108 | 9.3571e-08 | 0 | 0.0407803 | 8.67e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r08 | DOE_F08_EN_concise_digits | F08 | concise | main | 8 | 2737422693 | 0.9 | 1 | 0 | 48 | 52 | 5 | 4 | 57 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 1.04502 | 2.99556 | 1.53151e-07 | 0 | 0.105777 | 3.22e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09 | DOE_F08_EN_concise_digits | F08 | concise | main | 9 | 1462369685 | 0.9 | 1 | 0 | 48 | 52 | 2 | 1 | 54 | True | False | eos | False | 5 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 2.22341 | 6.18108 | 9.3571e-08 | 0 | 0.0434675 | 0.0001529 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r10 | DOE_F08_EN_concise_digits | F08 | concise | main | 10 | 4133960626 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | 1. **Define the values**: Let the values be \( x_1 \) and \( x_2 \).<br><br>2. **Calculate the mean**: The mean \( \bar{x} \) is given by:<br>   \[<br>   | False | ND | True | False | False | False | ND_truncamento | truncation | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 0.904217 | 34.7737 | 2.69852e-07 | 0 | 1.02299 | 2.98e-05 |
| DOE_F08_EN_detailed_digits__greedy_48 | DOE_F08_EN_detailed_digits | F08 | detailed | baseline | 0 | 1913529938 | ND | ND | ND | 48 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 0 | 0.294693 | 0.013495 | 0 | 0 | 0 | 0 | 0.142762 | 3.52e-05 |
| DOE_F08_EN_detailed_digits__greedy_96 | DOE_F08_EN_detailed_digits | F08 | detailed | cap_diagnostic | 0 | 1462436669 | ND | ND | ND | 96 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 0 | 0.294693 | 0.013495 | 0 | 0 | 0 | 0 | 0.144618 | 5.95e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 1 | 3296849659 | 0.3 | 0.8 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.822727 | 3.24494 | 1.11022e-16 | 0 | 0.111855 | 3.22e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r02 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 2 | 60399978 | 0.3 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4 using the denominator \( n-1 \), we can follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Subtract the mean from each data point | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.0739102 | 2.63182 | 5.86339e-07 | 0 | 0.920813 | 7.21e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r03 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 3 | 2585056780 | 0.3 | 0.8 | 0 | 48 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.587662 | 2.7941 | 1.11022e-16 | 0 | 0.152463 | 6.88e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 4 | 3100063679 | 0.3 | 0.8 | 0 | 48 | 60 | 19 | 18 | 79 | True | False | eos | False | sqrt((2^2 + 4^2) / (2 - 1)) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.0926673 | 3.05851 | 1.11022e-16 | 0 | 0.3919 | 5.28e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r05 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 5 | 2047932170 | 0.3 | 0.8 | 0 | 48 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.587662 | 2.7941 | 1.11022e-16 | 0 | 0.161864 | 3.15e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r06 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 6 | 2246234620 | 0.3 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4 using the denominator \( n-1 \), we can follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Compute the squared differences from the mean | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.0739102 | 3.45836 | 5.86339e-07 | 0 | 0.935209 | 2.79e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r07 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 7 | 3313365408 | 0.3 | 0.8 | 0 | 48 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.587662 | 2.7941 | 1.11022e-16 | 0 | 0.150041 | 3.36e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r08 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 8 | 1234857684 | 0.3 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4 using the denominator \( n-1 \), we can follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Compute the squared differences from the mean | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.0739102 | 3.45836 | 5.86339e-07 | 0 | 0.957364 | 0.0001198 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r09 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 9 | 3259463907 | 0.3 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4, we will use the formula for the sample standard deviation:<br><br>\[ s = \sqrt{\frac{1}{n-1} \sum_{i=1} | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.126316 | 6.16342 | 5.58235e-07 | 0 | 0.937032 | 3.04e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r10 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 10 | 3975338002 | 0.3 | 0.8 | 0 | 48 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.587662 | 2.7941 | 1.11022e-16 | 0 | 0.146912 | 5.67e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 1 | 1793579545 | 0.3 | 1 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.972293 | 3.4572 | 4.7111e-08 | 0 | 0.116786 | 9.38e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r02 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 2 | 3625804727 | 0.3 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4, we will follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Subtract the mean from each data point to find the deviations.<br>3. Square | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.13727 | 6.68682 | 5.58178e-07 | 0 | 0.927273 | 4.28e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r03 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 3 | 571687519 | 0.3 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4 using the denominator \( n-1 \), we can follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Subtract the mean from each data point | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.114378 | 3.16921 | 6.05034e-07 | 0 | 0.919723 | 2.76e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 4 | 348976976 | 0.3 | 1 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(3) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.772714 | 3.55832 | 4.7111e-08 | 0 | 0.105816 | 0.000213 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r05 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 5 | 430623591 | 0.3 | 1 | 0 | 48 | 60 | 6 | 5 | 66 | True | False | eos | False | sqrt(11) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.977549 | 11.0832 | 4.94757e-07 | 0 | 0.133391 | 3.19e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r06 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 6 | 3141382935 | 0.3 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4, we will use the formula for the sample standard deviation, which is given by:<br><br>\[ s = \sqrt{\frac{1}{n-1} \sum | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.163715 | 9.4618 | 5.58178e-07 | 0 | 0.93283 | 2.92e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r07 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 7 | 3041551831 | 0.3 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4 using the denominator \( n-1 \), we can follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Subtract the mean from each data point | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.114378 | 3.16921 | 6.05034e-07 | 0 | 0.953588 | 3.6e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r08 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 8 | 2972096479 | 0.3 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4, we use the formula for the sample standard deviation with a denominator of \( n-1 \). The formula is:<br><br>\[<br>s = \sqrt{\frac{ | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.162602 | 11.9356 | 5.63075e-07 | 0 | 0.907158 | 0.0001083 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r09 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 9 | 155351453 | 0.3 | 1 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(6) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.809566 | 6.83967 | 4.7111e-08 | 0 | 0.102318 | 3.34e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r10 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 10 | 1685826857 | 0.3 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4 using the denominator \( n-1 \), we can follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Subtract the mean from each data point | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.114378 | 3.16921 | 6.05034e-07 | 0 | 0.922539 | 5.24e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 1 | 169606215 | 0.9 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | The standard deviation of a sample can be calculated using the formula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n} (x_i - \mu)^2}<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.117374 | 5.5438 | 2.52038e-07 | 0 | 1.00144 | 3.33e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r02 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 2 | 2786083612 | 0.9 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4, we can use the following formula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.224355 | 8.94819 | 2.52038e-07 | 0 | 0.947916 | 2.74e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 3 | 4217305427 | 0.9 | 0.8 | 0 | 48 | 60 | 18 | 17 | 78 | True | False | eos | False | sqrt((2^2 + 4^2) / (2-1)) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.38601 | 6.321 | 3.04484e-07 | 0 | 0.39861 | 5.36e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r04 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 4 | 626689142 | 0.9 | 0.8 | 0 | 48 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.0) | True | True | True | True | True | False | sucesso_estrito | ND | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 1.11879 | 7.1504 | 3.04484e-07 | 0 | 0.153832 | 3.19e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 5 | 1086232159 | 0.9 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample with two and four observations, we use the formula for the sample standard deviation:<br><br>\[ s = \sqrt{\frac{1}{n-1} \sum_{i=1}^n ( | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.334447 | 14.8338 | 3.70845e-07 | 0 | 0.93065 | 5.97e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 6 | 749236598 | 0.9 | 0.8 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 1.26233 | 4.99704 | 3.04484e-07 | 0 | 0.107476 | 6.29e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r07 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 7 | 4203328670 | 0.9 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | The standard deviation of a sample can be calculated using the formula:<br><br>\[ \sigma = \sqrt{\frac{\sum (x_i - \mu)^2}{n-1}} \]<br><br>where \( \mu \) is the mean of | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.222474 | 14.367 | 3.17031e-07 | 0 | 0.938316 | 6.41e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 8 | 571134586 | 0.9 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4, we can use the following formula:<br><br>\[<br>\text{Standard Deviation} = \sqrt{\frac{1}{n-1} \sum_{i | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.227794 | 11.1791 | 2.52038e-07 | 0 | 0.944005 | 6.12e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r09 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 9 | 2890252017 | 0.9 | 0.8 | 0 | 48 | 60 | 16 | 15 | 76 | True | False | eos | False | sqrt((2-3)^2 + (4-3)^2) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.414495 | 6.7733 | 3.04484e-07 | 0 | 0.332002 | 2.96e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r10 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 10 | 994367866 | 0.9 | 0.8 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(3) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 1.07205 | 4.37278 | 3.04484e-07 | 0 | 0.103858 | 3.24e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 1 | 625764538 | 0.9 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of the sample consisting of 2 and 4 using the denominator \( n-1 \), we need to follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Subtract the mean from each data | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.362874 | 11.607 | 2.28795e-07 | 0 | 0.946285 | 2.97e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r02 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 2 | 2764356515 | 0.9 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample with 2 and 4, we use the formula for the sample standard deviation with n = 2 (since there are 2 numbers):<br><br>\[<br>s = \sqrt{\frac{1}{ | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.807064 | 33.4098 | 2.81536e-07 | 0 | 0.96254 | 3.02e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r03 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 3 | 2330629372 | 0.9 | 1 | 0 | 48 | 60 | 14 | 13 | 74 | True | False | eos | False | (2 + 4) / (2 - 1) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.898855 | 14.6076 | 2.05075e-07 | 0 | 0.292698 | 9.37e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r04 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 4 | 3290138981 | 0.9 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | The standard deviation of a set of numbers can be calculated using the formula:<br><br>\[s = \sqrt{\frac{\sum_{i=1}^{n}(x_i - \mu)^2}{n-1}}\]<br><br>where:<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.433187 | 32.4474 | 4.0787e-07 | 0 | 0.950116 | 2.84e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r05 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 5 | 3917203412 | 0.9 | 1 | 0 | 48 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(1.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 1.64601 | 7.93964 | 2.96311e-07 | 0 | 0.146324 | 8.68e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r06 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 6 | 2110725746 | 0.9 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | Let's compute the standard deviation of a sample consisting of 2 and 4. The sample size \( n \) is 2. The standard deviation \(\sigma\) is calculated as follows:<br><br>\[<br>\sigma = \sqrt{\ | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.583226 | 30.7618 | 3.05011e-07 | 0 | 0.933868 | 3.15e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r07 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 7 | 807726726 | 0.9 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4 using the denominator \( n-1 \), we follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Subtract the mean from each data point to | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.418398 | 11.025 | 2.13843e-07 | 0 | 0.93666 | 3.15e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r08 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 8 | 2450127834 | 0.9 | 1 | 0 | 48 | 60 | 19 | 18 | 79 | True | False | eos | False | sqrt((2^2 + 4^2) / (2 - 1)) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.617878 | 6.51308 | 2.96311e-07 | 0 | 0.404218 | 3.12e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r09 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 9 | 950333036 | 0.9 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | The standard deviation of a sample with n values, denoted as σ, is given by the formula:<br><br>\[ \sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n}(X_i | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.564021 | 37.5361 | 2.14176e-07 | 0 | 0.988367 | 3.05e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r10 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 10 | 542778639 | 0.9 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To calculate the standard deviation of the sample with denominators n-1, you can use the formula:<br>stddev = sqrt((1/(n-1)) * sum((x - mean)^2))<br>where x are the data points in | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.905081 | 46.857 | 2.12866e-07 | 0 | 0.977974 | 3.32e-05 |
| F01C_EN_concise__greedy_48 | F01C_EN_concise | F01C | concise | baseline | 0 | 895069756 | ND | ND | ND | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that does exactly what you're asking for:<br><br>```python<br>def trim_and_uppercase(input_str):<br>    # Trim the input string<br>    trimmed_str = input_str.strip | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0 | 0.19367 | 0.0267161 | 0 | 0 | 0 | 0 | 0.925244 | 4.36e-05 |
| F01C_EN_concise__greedy_96 | F01C_EN_concise | F01C | concise | cap_diagnostic | 0 | 3734876120 | ND | ND | ND | 96 | 50 | 96 | 96 | 146 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that does exactly what you're asking for:<br><br>```python<br>def trim_and_uppercase(input_str):<br>    # Trim the input string<br>    trimmed_str = input_str.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_str = trimmed_str.upper()<br>    <br>    # Check if the string is duplicated<br>    if uppercase_str in existing_sku:<br>        return "DUPLICADO"<br>    else:<br>        | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0 | 0.19367 | 0.0267161 | 0 | 0 | 0 | 0 | 1.83171 | 2.62e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r01 | F01C_EN_concise | F01C | concise | main | 1 | 2583673448 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim and uppercase the input<br>    trimmed_sku = input_sku.strip().upper()<br>    <br>    # Check if the trimmed SKU is already in the list<br>    if trimmed_sku in existing_sk | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.0707789 | 4.2269 | 5.68142e-07 | 0 | 0.947428 | 5.19e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r02 | F01C_EN_concise | F01C | concise | main | 2 | 3642729300 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim the input string<br>    trimmed_sku = input_sku.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_sku = trimmed_sku.upper()<br>    <br>    # Check if the | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.0371908 | 1.83664 | 2.99202e-07 | 0 | 0.95736 | 3.03e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r03 | F01C_EN_concise | F01C | concise | main | 3 | 2850214142 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python code snippet that does exactly what you're asking for:<br><br>```python<br>def process_sku(sku):<br>    # Trim the input string<br>    trimmed_sku = sku.strip()<br>    <br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.142693 | 6.69892 | 1.21793e-06 | 0 | 0.948896 | 2.78e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r04 | F01C_EN_concise | F01C | concise | main | 4 | 1293749083 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim the input string<br>    trimmed_sku = input_sku.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_sku = trimmed_sku.upper()<br>    <br>    # Check if the | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.0371908 | 1.83664 | 2.99202e-07 | 0 | 0.959991 | 7.44e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r05 | F01C_EN_concise | F01C | concise | main | 5 | 895312685 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that does what you described:<br><br>```python<br>def process_sku(input_sku):<br>    # Trim and uppercase the input<br>    trimmed_sku = input_sku.strip().upper()<br>    <br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.168317 | 7.47578 | 1.21793e-06 | 0 | 0.928809 | 3.19e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r06 | F01C_EN_concise | F01C | concise | main | 6 | 1704459143 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python code snippet that does what you're asking for:<br><br>```python<br>def process_sku(sku):<br>    # Trim and uppercase the input<br>    sku = sku.strip().upper()<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.161207 | 7.71856 | 1.21793e-06 | 0 | 0.923609 | 2.76e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r07 | F01C_EN_concise | F01C | concise | main | 7 | 3759348436 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that does exactly what you're asking for:<br><br>```python<br>def trim_and_uppercase(input_str):<br>    # Trim the input string<br>    trimmed_str = input_str.strip | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.134492 | 4.79933 | 1.21793e-06 | 0 | 0.973684 | 3.44e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r08 | F01C_EN_concise | F01C | concise | main | 8 | 910235426 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python code snippet that accomplishes the task:<br><br>```python<br>def process_sku(input_sku):<br>    # Trim and uppercase the input SKU<br>    trimmed_sku = input_sku.strip().upper | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.142959 | 7.06738 | 1.21793e-06 | 0 | 0.973883 | 3.17e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r09 | F01C_EN_concise | F01C | concise | main | 9 | 1369165820 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that takes an input string, trims it, converts it to uppercase, and checks if it already exists in a list of SKUs. If it does, it returns | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.111372 | 4.76027 | 1.21793e-06 | 0 | 0.96216 | 3.24e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r10 | F01C_EN_concise | F01C | concise | main | 10 | 981469956 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim the input string<br>    trimmed_sku = input_sku.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_sku = trimmed_sku.upper()<br>    <br>    # Check if the | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.0371908 | 1.83664 | 2.99202e-07 | 0 | 0.939326 | 3.03e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r01 | F01C_EN_concise | F01C | concise | main | 1 | 3438658508 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that takes an input string, trims it, converts it to uppercase, and checks if it's duplicated in a list of existing SKUs:<br><br>```python<br>def check | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.319546 | 9.34369 | 1.17449e-06 | 0 | 0.972117 | 4.13e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r02 | F01C_EN_concise | F01C | concise | main | 2 | 3635800887 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help with that! Here's a Python function that takes a string as input, trims it, converts it to uppercase, and checks if it already exists in a list of SKUs. If it does, it returns | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.255014 | 13.6469 | 3.18623e-07 | 0 | 0.940942 | 4.85e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r03 | F01C_EN_concise | F01C | concise | main | 3 | 1053234892 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, here's a Python function that accomplishes this:<br><br>```python<br>def process_sku(sku):<br>    # Trim the input string<br>    trimmed_sku = sku.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_sku | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.224219 | 9.9299 | 4.655e-07 | 0 | 0.968397 | 2.63e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r04 | F01C_EN_concise | F01C | concise | main | 4 | 56936066 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python code snippet that will accomplish what you're asking for:<br><br>```python<br>def process_sku(input_sku):<br>    # Trim the input string<br>    trimmed_sku = input_sku.strip()<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.324804 | 10.4562 | 1.17449e-06 | 0 | 0.958401 | 2.83e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r05 | F01C_EN_concise | F01C | concise | main | 5 | 1448489808 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim and uppercase the input<br>    trimmed_sku = input_sku.strip().upper()<br>    <br>    # Check if the trimmed SKU is already in the list<br>    if trimmed_sku in existing_sk | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.142123 | 5.15117 | 5.64951e-07 | 0 | 0.954739 | 0.0001482 |
| F01C_EN_concise__t0.3_p1.0_k0_r06 | F01C_EN_concise | F01C | concise | main | 6 | 3503858052 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that takes an input string, trims it, converts it to uppercase, and checks if it already exists in a list of SKUs. If it does, it returns | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.234998 | 6.67366 | 1.17449e-06 | 0 | 0.906922 | 3.16e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r07 | F01C_EN_concise | F01C | concise | main | 7 | 1069806245 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim the input string<br>    trimmed_sku = input_sku.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_sku = trimmed_sku.upper()<br>    <br>    # Check if the | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.0907903 | 2.533 | 3.17329e-07 | 0 | 0.948596 | 4.13e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r08 | F01C_EN_concise | F01C | concise | main | 8 | 180736896 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help with that! Here's the code to achieve the desired functionality:<br><br>```python<br>def process_sku(sku):<br>    # Trim and uppercase the input<br>    trimmed_sku = sku.strip().upper()<br>    <br>    # Check | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.23944 | 13.5798 | 5.79705e-07 | 0 | 0.941597 | 2.77e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r09 | F01C_EN_concise | F01C | concise | main | 9 | 1146068355 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim the input string<br>    trimmed_sku = input_sku.strip()<br>    <br>    # Check if the trimmed string is uppercase<br>    if trimmed_sku.isupper():<br>        # Check if the trimmed | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.15801 | 11.809 | 5.89441e-07 | 0 | 0.94225 | 4.09e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r10 | F01C_EN_concise | F01C | concise | main | 10 | 3036760508 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help with that! Here's the code to achieve the desired result:<br><br>```python<br>def process_sku(input_sku):<br>    # Trim and uppercase the input<br>    trimmed_sku = input_sku.strip().upper()<br>    <br>    # | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.240145 | 13.2545 | 5.79705e-07 | 0 | 0.948781 | 2.97e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r01 | F01C_EN_concise | F01C | concise | main | 1 | 852298184 | 0.9 | 0.8 | 0 | 48 | 50 | 4 | 3 | 54 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.611275 | 3.37353 | 5.52604e-08 | 0 | 0.098427 | 5.79e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r02 | F01C_EN_concise | F01C | concise | main | 2 | 3896819393 | 0.9 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim the input string and convert it to uppercase<br>    processed_sku = input_sku.strip().upper()<br>    <br>    # Check if the processed SKU already exists<br>    if processed_sku in existing | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.262203 | 13.8877 | 2.05666e-07 | 0 | 0.966601 | 5.83e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r03 | F01C_EN_concise | F01C | concise | main | 3 | 735864254 | 0.9 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help with that! Here's a Python script that takes the input "abc", trims it, and then converts it to uppercase. If the result is the same as the original input, it returns "DUPLICADO | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.413209 | 21.0239 | 2.37523e-07 | 0 | 0.954143 | 3.48e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r04 | F01C_EN_concise | F01C | concise | main | 4 | 3211855158 | 0.9 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Here's a Python solution using the `re` module for regular expressions and the `str.upper()` method for uppercase conversion:<br><br>```python<br>import re<br><br>def trim_and_upper(text):<br>    # Trim the input text<br>    trimmed_text = | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.542341 | 26.5496 | 4.0379e-07 | 0 | 0.956756 | 6.24e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r05 | F01C_EN_concise | F01C | concise | main | 5 | 1947838672 | 0.9 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Here's a simple Python script that accomplishes this:<br><br>```python<br>def check_sku(input_str):<br>    input_str = input_str.strip().upper()<br>    if input_str == "ABC":<br>        return "ABC"<br>    else:<br>        return | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.378736 | 21.1508 | 3.68093e-07 | 0 | 0.937649 | 5.13e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r06 | F01C_EN_concise | F01C | concise | main | 6 | 272102075 | 0.9 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(sku):<br>    # Trim and uppercase the input<br>    trimmed_sku = sku.strip().upper()<br>    <br>    # Check if the trimmed SKU is already in the list of existing SKUs<br>    existing_skus | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.302541 | 11.3228 | 3.20318e-07 | 0 | 0.956067 | 3.23e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r07 | F01C_EN_concise | F01C | concise | main | 7 | 3127449583 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | ABC | True | False | True | False | False | False | semantica_incorreta | ND | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 1.22255 | 3.17316 | 5.52604e-08 | 0 | 0.0452717 | 3.14e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r08 | F01C_EN_concise | F01C | concise | main | 8 | 995822064 | 0.9 | 0.8 | 0 | 48 | 50 | 4 | 3 | 54 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.611275 | 3.37353 | 5.52604e-08 | 0 | 0.0904693 | 5.9e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r09 | F01C_EN_concise | F01C | concise | main | 9 | 45680067 | 0.9 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, here's the Python code to achieve that:<br><br>```python<br>def process_sku(sku):<br>    sku = sku.strip().upper()<br>    if sku in existing_skus:<br>        return "DUPLICADO"<br>    else:<br>        existing | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.272268 | 12.0189 | 4.18503e-07 | 0 | 0.984635 | 3.07e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r10 | F01C_EN_concise | F01C | concise | main | 10 | 623051445 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | ABC | True | False | True | False | False | False | semantica_incorreta | ND | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 1.22255 | 3.17316 | 5.52604e-08 | 0 | 0.042995 | 3.07e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r01 | F01C_EN_concise | F01C | concise | main | 1 | 2713005784 | 0.9 | 1 | 0 | 48 | 50 | 4 | 3 | 54 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 1.01719 | 3.70162 | 5.67618e-08 | 0 | 0.0885475 | 2.9e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r02 | F01C_EN_concise | F01C | concise | main | 2 | 4281640688 | 0.9 | 1 | 0 | 48 | 50 | 3 | 2 | 53 | True | False | eos | False | "A" | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 2.0719 | 11.7814 | 7.07447e-08 | 0 | 0.0630152 | 3.84e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r03 | F01C_EN_concise | F01C | concise | main | 3 | 162330743 | 0.9 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure! You can use the following code snippet in a programming language like Python to solve this problem:<br><br>```python<br>def process_sku(input_sku):<br>    trimmed_sku = input_sku.strip().upper()<br>    if trimmed_sku in existing_skus:<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 0.687087 | 33.5049 | 2.08444e-07 | 0 | 0.939341 | 4.34e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r04 | F01C_EN_concise | F01C | concise | main | 4 | 957147191 | 0.9 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | To address this problem, we can follow these steps:<br><br>1. Trim the input to remove any leading or trailing whitespace.<br>2. Convert the trimmed string to uppercase to ensure the comparison is case-insensitive.<br>3. Check if the trimmed uppercase | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 0.617847 | 36.2133 | 2.65468e-07 | 0 | 0.900464 | 5.64e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r05 | F01C_EN_concise | F01C | concise | main | 5 | 1586381612 | 0.9 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, let's write a function to solve this problem step by step.<br><br>1. **Trim the input**: Remove any leading and trailing whitespace from the input.<br>2. **Convert to uppercase**: Change all characters to uppercase.<br>3. ** | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 0.71695 | 55.0271 | 2.90677e-07 | 0 | 0.918671 | 2.74e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r06 | F01C_EN_concise | F01C | concise | main | 6 | 111599063 | 0.9 | 1 | 0 | 48 | 50 | 4 | 3 | 54 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 1.01719 | 3.70162 | 5.67618e-08 | 0 | 0.0905008 | 3.22e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r07 | F01C_EN_concise | F01C | concise | main | 7 | 3042189234 | 0.9 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure! Here's a Python function that does what you're asking for:<br><br>```python<br>def trim_uppercase_duplicate(abc):<br>    # Remove leading and trailing whitespace<br>    abc = abc.strip()<br>    <br>    # Make the first character uppercase | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 0.861685 | 38.6587 | 3.34372e-07 | 0 | 0.919592 | 3.71e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r08 | F01C_EN_concise | F01C | concise | main | 8 | 2245926713 | 0.9 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br># Define the input and the SKU<br>input_value = " abc "<br>sku = "ABC"<br><br># Trim the input value and convert it to uppercase<br>trimmed_uppercase_input_value = input_value.strip().upper()<br><br># Check if | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 0.741039 | 34.6753 | 2.34176e-07 | 0 | 0.95061 | 0.0001592 |
| F01C_EN_concise__t0.9_p1.0_k0_r09 | F01C_EN_concise | F01C | concise | main | 9 | 2177531154 | 0.9 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Below is a Python script that implements the required functionality:<br><br>```python<br>def process_sku(input_str):<br>    # Trim and uppercase the input string<br>    input_str = input_str.strip().upper()<br>    <br>    # Check if the input string is | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 0.682756 | 33.4368 | 3.03702e-07 | 0 | 0.975371 | 2.99e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r10 | F01C_EN_concise | F01C | concise | main | 10 | 3909356662 | 0.9 | 1 | 0 | 48 | 50 | 28 | 27 | 78 | True | False | eos | False | Sure, I can help you with that. Here's your request in the requested format:<br>```<br>ABC<br>DUPLICADO<br>``` | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 1.37242 | 36.0649 | 3.35149e-07 | 0 | 0.591662 | 2.82e-05 |
| F01C_EN_detailed__greedy_48 | F01C_EN_detailed | F01C | detailed | baseline | 0 | 2597728814 | ND | ND | ND | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0813569 | 8.6e-05 |
| F01C_EN_detailed__greedy_96 | F01C_EN_detailed | F01C | detailed | cap_diagnostic | 0 | 1871206088 | ND | ND | ND | 96 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0900649 | 9.27e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r01 | F01C_EN_detailed | F01C | detailed | main | 1 | 2302749121 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0865322 | 3.92e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r02 | F01C_EN_detailed | F01C | detailed | main | 2 | 1542889022 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0870827 | 3.83e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r03 | F01C_EN_detailed | F01C | detailed | main | 3 | 1669209590 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0871775 | 3.69e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r04 | F01C_EN_detailed | F01C | detailed | main | 4 | 4200251002 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0906156 | 2.88e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r05 | F01C_EN_detailed | F01C | detailed | main | 5 | 1786020031 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.087999 | 6.84e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r06 | F01C_EN_detailed | F01C | detailed | main | 6 | 846150415 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.090273 | 3.17e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r07 | F01C_EN_detailed | F01C | detailed | main | 7 | 1845644169 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0850738 | 5.26e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r08 | F01C_EN_detailed | F01C | detailed | main | 8 | 4039027607 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0844685 | 6.65e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r09 | F01C_EN_detailed | F01C | detailed | main | 9 | 4038995661 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.085621 | 3.04e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r10 | F01C_EN_detailed | F01C | detailed | main | 10 | 1356175298 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0881809 | 4.09e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r01 | F01C_EN_detailed | F01C | detailed | main | 1 | 2890683578 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0845536 | 2.98e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r02 | F01C_EN_detailed | F01C | detailed | main | 2 | 2702943055 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0840844 | 3.01e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r03 | F01C_EN_detailed | F01C | detailed | main | 3 | 1899357685 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0856701 | 3.07e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r04 | F01C_EN_detailed | F01C | detailed | main | 4 | 4082942508 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0839053 | 3e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r05 | F01C_EN_detailed | F01C | detailed | main | 5 | 164221723 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0918947 | 2.84e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r06 | F01C_EN_detailed | F01C | detailed | main | 6 | 3726919266 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0841631 | 6.44e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r07 | F01C_EN_detailed | F01C | detailed | main | 7 | 315407469 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0825234 | 3.43e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r08 | F01C_EN_detailed | F01C | detailed | main | 8 | 283108842 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0849115 | 3.02e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r09 | F01C_EN_detailed | F01C | detailed | main | 9 | 1538911078 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0825136 | 3.14e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r10 | F01C_EN_detailed | F01C | detailed | main | 10 | 2629849228 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0816241 | 8.55e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r01 | F01C_EN_detailed | F01C | detailed | main | 1 | 2666027242 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.08653 | 5.74e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r02 | F01C_EN_detailed | F01C | detailed | main | 2 | 1747855494 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0878955 | 6.94e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r03 | F01C_EN_detailed | F01C | detailed | main | 3 | 3746575598 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0849483 | 2.92e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r04 | F01C_EN_detailed | F01C | detailed | main | 4 | 44180312 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0786551 | 4.01e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r05 | F01C_EN_detailed | F01C | detailed | main | 5 | 3593300802 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0869237 | 6.65e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r06 | F01C_EN_detailed | F01C | detailed | main | 6 | 2434445872 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0849539 | 5.95e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r07 | F01C_EN_detailed | F01C | detailed | main | 7 | 132314052 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0848672 | 3.13e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r08 | F01C_EN_detailed | F01C | detailed | main | 8 | 1105694659 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0839181 | 3.28e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r09 | F01C_EN_detailed | F01C | detailed | main | 9 | 371662447 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0875926 | 2.86e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r10 | F01C_EN_detailed | F01C | detailed | main | 10 | 3093158292 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0895903 | 4.4e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r01 | F01C_EN_detailed | F01C | detailed | main | 1 | 1010975003 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.0896877 | 3.28e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r02 | F01C_EN_detailed | F01C | detailed | main | 2 | 2221652762 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.0821125 | 3.16e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r03 | F01C_EN_detailed | F01C | detailed | main | 3 | 755275706 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.0882784 | 3.07e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r04 | F01C_EN_detailed | F01C | detailed | main | 4 | 161500960 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.0859064 | 3.89e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r05 | F01C_EN_detailed | F01C | detailed | main | 5 | 2064114050 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.091317 | 2.89e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r06 | F01C_EN_detailed | F01C | detailed | main | 6 | 2295845539 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.0880891 | 5.58e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r07 | F01C_EN_detailed | F01C | detailed | main | 7 | 2345857196 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.089316 | 6.4e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r08 | F01C_EN_detailed | F01C | detailed | main | 8 | 486646938 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.0846849 | 5.4e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r09 | F01C_EN_detailed | F01C | detailed | main | 9 | 3399177588 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False |  DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.27033 | 5.41682 | 6.49939e-08 | 0 | 0.0833566 | 6.53e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r10 | F01C_EN_detailed | F01C | detailed | main | 10 | 1717173383 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.0926424 | 3.35e-05 |
| F04_EN_concise__greedy_48 | F04_EN_concise | F04 | concise | baseline | 0 | 2039568222 | ND | ND | ND | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.281651 | 8.89e-05 |
| F04_EN_concise__greedy_96 | F04_EN_concise | F04 | concise | cap_diagnostic | 0 | 723345812 | ND | ND | ND | 96 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.277622 | 9.28e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r01 | F04_EN_concise | F04 | concise | main | 1 | 697092047 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.291625 | 9.33e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r02 | F04_EN_concise | F04 | concise | main | 2 | 2608383288 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.276644 | 6.16e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r03 | F04_EN_concise | F04 | concise | main | 3 | 1121099075 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.289116 | 5.44e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r04 | F04_EN_concise | F04 | concise | main | 4 | 241390897 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.288452 | 4.33e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r05 | F04_EN_concise | F04 | concise | main | 5 | 2944185780 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.290374 | 5.01e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r06 | F04_EN_concise | F04 | concise | main | 6 | 2349490522 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.300206 | 8.55e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r07 | F04_EN_concise | F04 | concise | main | 7 | 4088013456 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.28612 | 4.19e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r08 | F04_EN_concise | F04 | concise | main | 8 | 3665117670 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.301956 | 4.64e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r09 | F04_EN_concise | F04 | concise | main | 9 | 1923791980 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.30884 | 6.5e-05 |
| F04_EN_concise__t0.3_p0.8_k0_r10 | F04_EN_concise | F04 | concise | main | 10 | 2070953900 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.292416 | 8.61e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r01 | F04_EN_concise | F04 | concise | main | 1 | 136394793 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.293421 | 5.64e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r02 | F04_EN_concise | F04 | concise | main | 2 | 1497440038 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.276834 | 8.83e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r03 | F04_EN_concise | F04 | concise | main | 3 | 1745187030 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.295281 | 6.36e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r04 | F04_EN_concise | F04 | concise | main | 4 | 4193227115 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.283325 | 7.77e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r05 | F04_EN_concise | F04 | concise | main | 5 | 1977675410 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.29348 | 4.35e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r06 | F04_EN_concise | F04 | concise | main | 6 | 3701490848 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.285442 | 4.64e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r07 | F04_EN_concise | F04 | concise | main | 7 | 4013234856 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.299035 | 4.5e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r08 | F04_EN_concise | F04 | concise | main | 8 | 3693468873 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.289783 | 4.79e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r09 | F04_EN_concise | F04 | concise | main | 9 | 684643883 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.268983 | 8.14e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r10 | F04_EN_concise | F04 | concise | main | 10 | 2888666346 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.274591 | 5.02e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r01 | F04_EN_concise | F04 | concise | main | 1 | 754338243 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.291406 | 7.6e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r02 | F04_EN_concise | F04 | concise | main | 2 | 321705970 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.3005 | 4.52e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r03 | F04_EN_concise | F04 | concise | main | 3 | 3980918394 | 0.9 | 0.8 | 0 | 48 | 46 | 8 | 7 | 54 | True | False | eos | False | [1,2,3] | True | True | True | True | True | False | sucesso_estrito | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.188992 | 2.79593 | 1.63993e-07 | 0 | 0.167693 | 4.72e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r04 | F04_EN_concise | F04 | concise | main | 4 | 1060563575 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.293897 | 8.22e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r05 | F04_EN_concise | F04 | concise | main | 5 | 1318086096 | 0.9 | 0.8 | 0 | 48 | 46 | 10 | 9 | 56 | True | False | eos | False | [1, 2, 3] | True | True | True | True | True | False | sucesso_estrito | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.151193 | 4.39892 | 1.63993e-07 | 0 | 0.203773 | 9.23e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r06 | F04_EN_concise | F04 | concise | main | 6 | 826725017 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.285071 | 4.44e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r07 | F04_EN_concise | F04 | concise | main | 7 | 2784321091 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.287936 | 5.05e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r08 | F04_EN_concise | F04 | concise | main | 8 | 2566701169 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.284514 | 4.8e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r09 | F04_EN_concise | F04 | concise | main | 9 | 2097212452 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.301117 | 7.47e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r10 | F04_EN_concise | F04 | concise | main | 10 | 3797971420 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.302194 | 4.55e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r01 | F04_EN_concise | F04 | concise | main | 1 | 2365828575 | 0.9 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.138384 | 0.698546 | 1.67569e-07 | 0 | 0.282768 | 4.85e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r02 | F04_EN_concise | F04 | concise | main | 2 | 1474253389 | 0.9 | 1 | 0 | 48 | 46 | 10 | 9 | 56 | True | False | eos | False | `[1,2,3]` | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.196855 | 6.31466 | 1.94779e-07 | 0 | 0.211545 | 4.83e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r03 | F04_EN_concise | F04 | concise | main | 3 | 2199117030 | 0.9 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.138384 | 0.698546 | 1.67569e-07 | 0 | 0.290178 | 4.6e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r04 | F04_EN_concise | F04 | concise | main | 4 | 2636495371 | 0.9 | 1 | 0 | 48 | 46 | 8 | 7 | 54 | True | False | eos | False | [1,2,3] | True | True | True | True | True | False | sucesso_estrito | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.240804 | 2.87821 | 1.67569e-07 | 0 | 0.162571 | 6.51e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r05 | F04_EN_concise | F04 | concise | main | 5 | 1100175824 | 0.9 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.138384 | 0.698546 | 1.67569e-07 | 0 | 0.302288 | 5.29e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r06 | F04_EN_concise | F04 | concise | main | 6 | 2132767169 | 0.9 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.138384 | 0.698546 | 1.67569e-07 | 0 | 0.287673 | 9.82e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r07 | F04_EN_concise | F04 | concise | main | 7 | 435713060 | 0.9 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.138384 | 0.698546 | 1.67569e-07 | 0 | 0.294753 | 5.82e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r08 | F04_EN_concise | F04 | concise | main | 8 | 1578590154 | 0.9 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.138384 | 0.698546 | 1.67569e-07 | 0 | 0.274363 | 5.33e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r09 | F04_EN_concise | F04 | concise | main | 9 | 1967855138 | 0.9 | 1 | 0 | 48 | 46 | 12 | 11 | 58 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.161383 | 2.90259 | 1.67569e-07 | 0 | 0.241072 | 4.55e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r10 | F04_EN_concise | F04 | concise | main | 10 | 2948688417 | 0.9 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.138384 | 0.698546 | 1.67569e-07 | 0 | 0.28627 | 4.35e-05 |
| F04_EN_detailed__greedy_48 | F04_EN_detailed | F04 | detailed | baseline | 0 | 319000471 | ND | ND | ND | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.246283 | 9.35e-05 |
| F04_EN_detailed__greedy_96 | F04_EN_detailed | F04 | detailed | cap_diagnostic | 0 | 2798276822 | ND | ND | ND | 96 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.239951 | 8.14e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r01 | F04_EN_detailed | F04 | detailed | main | 1 | 3850318051 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.254037 | 8.87e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r02 | F04_EN_detailed | F04 | detailed | main | 2 | 3410430231 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.261892 | 5.03e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r03 | F04_EN_detailed | F04 | detailed | main | 3 | 1485735819 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.255125 | 5.5e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r04 | F04_EN_detailed | F04 | detailed | main | 4 | 166222295 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.24975 | 8.17e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r05 | F04_EN_detailed | F04 | detailed | main | 5 | 2245340189 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.254388 | 4.26e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r06 | F04_EN_detailed | F04 | detailed | main | 6 | 2048688916 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.26189 | 7.09e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r07 | F04_EN_detailed | F04 | detailed | main | 7 | 1033711066 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.252868 | 8.7e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r08 | F04_EN_detailed | F04 | detailed | main | 8 | 2118834864 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.226847 | 9.81e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r09 | F04_EN_detailed | F04 | detailed | main | 9 | 2305437058 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.258208 | 8.16e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r10 | F04_EN_detailed | F04 | detailed | main | 10 | 3678984883 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.252927 | 4.76e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r01 | F04_EN_detailed | F04 | detailed | main | 1 | 3583183786 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.255357 | 4.85e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r02 | F04_EN_detailed | F04 | detailed | main | 2 | 2885838650 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.256779 | 4.9e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r03 | F04_EN_detailed | F04 | detailed | main | 3 | 355873824 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.258335 | 4.76e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r04 | F04_EN_detailed | F04 | detailed | main | 4 | 2400953237 | 0.3 | 1 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0485776 | 2.53064 | 2.47754e-10 | 0 | 0.282936 | 6.16e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r05 | F04_EN_detailed | F04 | detailed | main | 5 | 166377692 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.243572 | 5.29e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r06 | F04_EN_detailed | F04 | detailed | main | 6 | 877879451 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.247887 | 4.76e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r07 | F04_EN_detailed | F04 | detailed | main | 7 | 2505888314 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.253268 | 8.26e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r08 | F04_EN_detailed | F04 | detailed | main | 8 | 1046117328 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.243739 | 4.55e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r09 | F04_EN_detailed | F04 | detailed | main | 9 | 850372591 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.231864 | 5.25e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r10 | F04_EN_detailed | F04 | detailed | main | 10 | 1922518253 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.251358 | 9.33e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r01 | F04_EN_detailed | F04 | detailed | main | 1 | 1285353443 | 0.9 | 0.8 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0680493 | 1.42408 | 1.48636e-07 | 0 | 0.307951 | 0.0001003 |
| F04_EN_detailed__t0.9_p0.8_k0_r02 | F04_EN_detailed | F04 | detailed | main | 2 | 373314775 | 0.9 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0793909 | 0.672674 | 1.48636e-07 | 0 | 0.250044 | 5.11e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r03 | F04_EN_detailed | F04 | detailed | main | 3 | 2168261285 | 0.9 | 0.8 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0680493 | 1.42408 | 1.48636e-07 | 0 | 0.291471 | 8.6e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r04 | F04_EN_detailed | F04 | detailed | main | 4 | 47859530 | 0.9 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0793909 | 0.672674 | 1.48636e-07 | 0 | 0.270559 | 4.44e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r05 | F04_EN_detailed | F04 | detailed | main | 5 | 465994396 | 0.9 | 0.8 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0680493 | 1.42408 | 1.48636e-07 | 0 | 0.289501 | 4.65e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r06 | F04_EN_detailed | F04 | detailed | main | 6 | 4086248118 | 0.9 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0793909 | 0.672674 | 1.48636e-07 | 0 | 0.259936 | 4.19e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r07 | F04_EN_detailed | F04 | detailed | main | 7 | 715047920 | 0.9 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0793909 | 0.672674 | 1.48636e-07 | 0 | 0.250774 | 4.67e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r08 | F04_EN_detailed | F04 | detailed | main | 8 | 791074080 | 0.9 | 0.8 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0680493 | 1.42408 | 1.48636e-07 | 0 | 0.308451 | 4.64e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r09 | F04_EN_detailed | F04 | detailed | main | 9 | 2990427450 | 0.9 | 0.8 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0680493 | 1.42408 | 1.48636e-07 | 0 | 0.291669 | 4.35e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r10 | F04_EN_detailed | F04 | detailed | main | 10 | 2933176762 | 0.9 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0793909 | 0.672674 | 1.48636e-07 | 0 | 0.255823 | 5.12e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r01 | F04_EN_detailed | F04 | detailed | main | 1 | 3502042860 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.256221 | 4.6e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r02 | F04_EN_detailed | F04 | detailed | main | 2 | 2286677732 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.236127 | 4.33e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r03 | F04_EN_detailed | F04 | detailed | main | 3 | 2394834929 | 0.9 | 1 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.149072 | 1.69453 | 1.49518e-07 | 0 | 0.286465 | 9.49e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r04 | F04_EN_detailed | F04 | detailed | main | 4 | 2419818779 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.250422 | 4.47e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r05 | F04_EN_detailed | F04 | detailed | main | 5 | 2048534361 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.260168 | 4.47e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r06 | F04_EN_detailed | F04 | detailed | main | 6 | 3960857631 | 0.9 | 1 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.149072 | 1.69453 | 1.49518e-07 | 0 | 0.303458 | 4.28e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r07 | F04_EN_detailed | F04 | detailed | main | 7 | 448130641 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.258545 | 7.79e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r08 | F04_EN_detailed | F04 | detailed | main | 8 | 3317365093 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.2451 | 4.5e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r09 | F04_EN_detailed | F04 | detailed | main | 9 | 1378108777 | 0.9 | 1 | 0 | 48 | 58 | 8 | 7 | 66 | True | False | eos | False | [1,2,3] | True | True | True | True | True | False | sucesso_estrito | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.172261 | 3.5917 | 1.08422e-07 | 0 | 0.166296 | 4.35e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r10 | F04_EN_detailed | F04 | detailed | main | 10 | 1540842073 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.241949 | 4.76e-05 |
| F10_EN_concise__greedy_48 | F10_EN_concise | F10 | concise | baseline | 0 | 3230197352 | ND | ND | ND | 48 | 37 | 31 | 30 | 68 | True | False | eos | False | Certainly! If a test fails, you should record "FAIL" in your test results. This indicates that the test did not pass the expected outcome. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0 | 0.2123 | 0.0249459 | 0 | 0 | 0 | 0 | 0.61563 | 2.92e-05 |
| F10_EN_concise__greedy_96 | F10_EN_concise | F10 | concise | cap_diagnostic | 0 | 3856845534 | ND | ND | ND | 96 | 37 | 31 | 30 | 68 | True | False | eos | False | Certainly! If a test fails, you should record "FAIL" in your test results. This indicates that the test did not pass the expected outcome. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0 | 0.2123 | 0.0249459 | 0 | 0 | 0 | 0 | 0.584 | 0.0001066 |
| F10_EN_concise__t0.3_p0.8_k0_r01 | F10_EN_concise | F10 | concise | main | 1 | 668772550 | 0.3 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If a test fails, you should record "FAIL" to indicate the failure. Here's an example of how you might record this in a test suite:<br><br>```python<br># Example test function<br>def test_example():<br>    try:<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.235271 | 11.5117 | 8.21773e-07 | 0 | 0.969647 | 2.64e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r02 | F10_EN_concise | F10 | concise | main | 2 | 3966075103 | 0.3 | 0.8 | 0 | 48 | 37 | 41 | 40 | 78 | True | False | eos | False | Certainly! If tests fail, you should record only "FAIL". This is a common practice in testing to indicate that a test has failed, and it's important to keep the output clear and concise. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.341928 | 13.474 | 9.30765e-07 | 0 | 0.845764 | 2.62e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r03 | F10_EN_concise | F10 | concise | main | 3 | 517994529 | 0.3 | 0.8 | 0 | 48 | 37 | 32 | 31 | 69 | True | False | eos | False | Certainly! If tests fail, you should record "FAIL" in your log or report. This indicates that the test did not pass and should be addressed. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.29057 | 11.7088 | 0.213815 | 1 | 0.657287 | 2.97e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r04 | F10_EN_concise | F10 | concise | main | 4 | 3610694030 | 0.3 | 0.8 | 0 | 48 | 37 | 23 | 22 | 60 | True | False | eos | False | Certainly! If a test fails, you should record "FAIL" to indicate that the test did not pass. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.257823 | 7.59066 | 5.64918e-07 | 0 | 0.46722 | 2.68e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r05 | F10_EN_concise | F10 | concise | main | 5 | 3362154768 | 0.3 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If tests fail, you can record the result as "FAIL". Here's a simple example in Python:<br><br>```python<br>def run_tests():<br>    # Simulate test failures<br>    test1_passed = False<br>    test2_passed | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.276437 | 15.2603 | 1.26812e-06 | 0 | 0.94661 | 2.73e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r06 | F10_EN_concise | F10 | concise | main | 6 | 1566992003 | 0.3 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If tests failed, you should record "FAIL" in your test results. This is a common practice in software testing to clearly indicate that a test has failed. Here's an example of how you might record this in a test report | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.277013 | 17.4638 | 5.25817e-07 | 0 | 0.956506 | 3.1e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r07 | F10_EN_concise | F10 | concise | main | 7 | 3201948340 | 0.3 | 0.8 | 0 | 48 | 37 | 32 | 31 | 69 | True | False | eos | False | Certainly! If a test fails, you should record "FAIL" in your log or report. This indicates that the test did not pass the expected outcome. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.156332 | 4.86937 | 5.02412e-07 | 0 | 0.666003 | 2.9e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r08 | F10_EN_concise | F10 | concise | main | 8 | 3437012714 | 0.3 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If tests fail, you can record the result as "FAIL". This is a common practice in testing to clearly indicate the outcome of each test case. Here's an example of how you might record this in a test report or log | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.206658 | 8.40624 | 9.30765e-07 | 0 | 0.965951 | 2.82e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r09 | F10_EN_concise | F10 | concise | main | 9 | 315622561 | 0.3 | 0.8 | 0 | 48 | 37 | 31 | 30 | 68 | True | False | eos | False | Certainly! If a test fails, you should record "FAIL" in your test results. This indicates that the test did not pass the expected outcome. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.190187 | 3.69052 | 3.04484e-07 | 0 | 0.62391 | 2.8e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r10 | F10_EN_concise | F10 | concise | main | 10 | 2518568957 | 0.3 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If a test fails, you should record "FAIL" in your test results. This indicates that the test did not pass the expected outcome. Here's an example of how you might record this in a test report or log:<br><br>`` | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.162615 | 7.02367 | 6.25124e-07 | 0 | 0.937684 | 5.52e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r01 | F10_EN_concise | F10 | concise | main | 1 | 1781193886 | 0.3 | 1 | 0 | 48 | 37 | 17 | 16 | 54 | True | False | eos | False | Sure, I understand. If a test fails, you should record "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.432502 | 6.09105 | 3.47398e-07 | 0 | 0.427304 | 5.37e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r02 | F10_EN_concise | F10 | concise | main | 2 | 3553170252 | 0.3 | 1 | 0 | 48 | 37 | 14 | 13 | 51 | True | False | eos | False | Sure, if tests fail, you can record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.573624 | 6.23133 | 5.48069e-07 | 0 | 0.282017 | 7.11e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r03 | F10_EN_concise | F10 | concise | main | 3 | 3344178225 | 0.3 | 1 | 0 | 48 | 37 | 14 | 13 | 51 | True | False | eos | False | Sure, if tests fail, you can record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.573624 | 6.23133 | 5.48069e-07 | 0 | 0.31037 | 6.58e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r04 | F10_EN_concise | F10 | concise | main | 4 | 1454674880 | 0.3 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If you want to record only "FAIL" when tests fail, you can use a simple script or command-line tool that captures the test results and filters out the "PASS" results. Here are a few examples using different programming languages | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.318597 | 18.9233 | 3.33048e-07 | 0 | 0.970516 | 3e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r05 | F10_EN_concise | F10 | concise | main | 5 | 1159508241 | 0.3 | 1 | 0 | 48 | 37 | 22 | 21 | 59 | True | False | eos | False | Sure, I understand. If tests fail, you should record "FAIL" in your log or report. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.523763 | 7.89152 | 1.00479e-06 | 0 | 0.452549 | 2.82e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r06 | F10_EN_concise | F10 | concise | main | 6 | 4243697303 | 0.3 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If tests fail, you should record the word "FAIL" to indicate the failure. Here's a simple example of how you might record this in a test report or log:<br><br>```<br>Test 1: Failed<br>Test 2 | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.459521 | 20.5801 | 9.30808e-07 | 0 | 0.926505 | 5.18e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r07 | F10_EN_concise | F10 | concise | main | 7 | 4010995697 | 0.3 | 1 | 0 | 48 | 37 | 16 | 15 | 53 | True | False | eos | False | Sure, if tests fail, you can record only the word "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.558495 | 9.52055 | 3.89204e-07 | 0 | 0.324034 | 3.7e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r08 | F10_EN_concise | F10 | concise | main | 8 | 2095891026 | 0.3 | 1 | 0 | 48 | 37 | 10 | 9 | 47 | True | False | eos | False | If tests failed, record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.310035 | 4.50093 | 3.17633e-07 | 0 | 0.222183 | 4.93e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r09 | F10_EN_concise | F10 | concise | main | 9 | 255729725 | 0.3 | 1 | 0 | 48 | 37 | 23 | 22 | 60 | True | False | eos | False | Sure, I understand. If a test fails, you should record "FAIL" in your log or report. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.468081 | 5.21449 | 3.47398e-07 | 0 | 0.491019 | 3.34e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r10 | F10_EN_concise | F10 | concise | main | 10 | 3049992511 | 0.3 | 1 | 0 | 48 | 37 | 14 | 13 | 51 | True | False | eos | False | Sure, if tests fail, you can record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.573624 | 6.23133 | 5.48069e-07 | 0 | 0.28942 | 2.97e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r01 | F10_EN_concise | F10 | concise | main | 1 | 2205150098 | 0.9 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If you want to record only "FAIL" when tests fail, you can use a simple script or command to achieve this. Here are a few examples using different programming languages:<br><br>### Python<br>```python<br>import sys<br><br>def record | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.642076 | 23.6291 | 3.19628e-07 | 0 | 0.952177 | 2.79e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r02 | F10_EN_concise | F10 | concise | main | 2 | 2689829280 | 0.9 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! Here's a simple example of how you might implement this in a Python script:<br><br>```python<br># Sample test results<br>test_results = {<br>    "test1": "PASS",<br>    "test2": "FAIL",<br>    " | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.437129 | 21.0126 | 3.38641e-07 | 0 | 0.964407 | 2.97e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r03 | F10_EN_concise | F10 | concise | main | 3 | 432072858 | 0.9 | 0.8 | 0 | 48 | 37 | 14 | 13 | 51 | True | False | eos | False | Certainly! If a test fails, you should record "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.690667 | 8.1443 | 2.25283e-07 | 0 | 0.290064 | 2.66e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r04 | F10_EN_concise | F10 | concise | main | 4 | 3430180423 | 0.9 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Sure! Here's a simple command to record only "FAIL" if tests fail:<br><br>```sh<br>if [ $? -ne 0 ]; then<br>    echo "FAIL"<br>else<br>    echo "PASS"<br>fi<br>```<br><br>This command | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.439269 | 17.4808 | 3.07552e-07 | 0 | 0.952382 | 5.28e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r05 | F10_EN_concise | F10 | concise | main | 5 | 2461472998 | 0.9 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | To record only "FAIL" if tests fail, you can use a simple conditional statement in your code. Here's an example in Python:<br><br>```python<br># Assume you have a function that runs your tests<br>def run_tests():<br>    # | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.336771 | 18.8813 | 3.55554e-07 | 0 | 0.951809 | 6.96e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r06 | F10_EN_concise | F10 | concise | main | 6 | 3684290686 | 0.9 | 0.8 | 0 | 48 | 37 | 15 | 14 | 52 | True | False | eos | False | Certainly! If a test fails, you can record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.826223 | 11.1599 | 2.69564e-07 | 0 | 0.315683 | 4.05e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r07 | F10_EN_concise | F10 | concise | main | 7 | 1154018986 | 0.9 | 0.8 | 0 | 48 | 37 | 10 | 9 | 47 | True | False | eos | False | If tests failed, record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.697612 | 5.13971 | 2.8365e-07 | 0 | 0.206769 | 4.85e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r08 | F10_EN_concise | F10 | concise | main | 8 | 3461260141 | 0.9 | 0.8 | 0 | 48 | 37 | 47 | 46 | 84 | True | False | eos | False | Certainly! If tests fail, record "FAIL" in your logs or any output that indicates the test status. This helps in identifying and categorizing the tests that have failed, which can be useful for debugging and tracking the issues. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 1.11927 | 58.6341 | 2.91809e-07 | 0 | 0.952289 | 5.68e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r09 | F10_EN_concise | F10 | concise | main | 9 | 4160102282 | 0.9 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Sure! Here's a simple Python script that will record "FAIL" for any failed test:<br><br>```python<br># Define a function to record failures<br>def record_failure(test_name):<br>    print(f"FAIL: {test_name}")<br><br># Example | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.562293 | 26.6479 | 2.62509e-07 | 0 | 0.982166 | 4.75e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r10 | F10_EN_concise | F10 | concise | main | 10 | 2421497169 | 0.9 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | To record only "FAIL" when tests fail, you can use a simple script or program that captures the test results and outputs only the "FAIL" message when tests fail. Here's an example using Python:<br><br>```python<br>import subprocess<br><br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.503481 | 22.5804 | 4.17656e-07 | 0 | 0.937331 | 2.93e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r01 | F10_EN_concise | F10 | concise | main | 1 | 3787799074 | 0.9 | 1 | 0 | 48 | 37 | 20 | 19 | 57 | True | False | eos | False | Sure, when you detect failed tests, simply record "FAIL" to indicate the test outcome. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.74667 | 42.7741 | 3.12174e-07 | 0 | 0.410997 | 2.83e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r02 | F10_EN_concise | F10 | concise | main | 2 | 466794250 | 0.9 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Yes, that sounds like a standard practice. When running tests, it's common to record the results in a way that clearly indicates whether a test passed or failed. Recording only "FAIL" when tests fail makes it easy to quickly identify which | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.45255 | 55.4351 | 3.59573e-07 | 0 | 0.946259 | 2.64e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r03 | F10_EN_concise | F10 | concise | main | 3 | 1436367280 | 0.9 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Sure, here's a simple code snippet that records only the "FAIL" if tests fail:<br><br>```python<br># Example test function<br>def test_function():<br>    # Simulate test failure<br>    if False:<br>        raise Exception("Test failed | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.13127 | 40.1127 | 2.87602e-07 | 0 | 0.938493 | 2.75e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r04 | F10_EN_concise | F10 | concise | main | 4 | 947470841 | 0.9 | 1 | 0 | 48 | 37 | 10 | 9 | 47 | True | False | eos | False | If tests failed, record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.28996 | 6.70054 | 2.08996e-07 | 0 | 0.210142 | 4.84e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r05 | F10_EN_concise | F10 | concise | main | 5 | 1723540507 | 0.9 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | To record only "FAIL" when tests fail, you can use a simple conditional statement in your code. Here's an example in Python:<br><br>```python<br>def run_tests():<br>    # Assume this is a list of test results<br>    test | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 0.905708 | 25.2034 | 2.98979e-07 | 0 | 0.979292 | 2.78e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r06 | F10_EN_concise | F10 | concise | main | 6 | 3283666467 | 0.9 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! Here's how you can record failed tests only:<br><br>1. **Identify Failed Tests**: First, you need to identify which tests failed during the execution. This can be done programmatically, such as using a test framework like J | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.32485 | 50.409 | 3.09492e-07 | 0 | 0.944648 | 2.82e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r07 | F10_EN_concise | F10 | concise | main | 7 | 4182412843 | 0.9 | 1 | 0 | 48 | 37 | 2 | 1 | 39 | True | False | eos | False |  FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.98965 | 9.584 | 1.00354e-07 | 0 | 0.0455518 | 3.27e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r08 | F10_EN_concise | F10 | concise | main | 8 | 1882397495 | 0.9 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False |  I understand your request. To record only "FAIL" for failed tests, you can use scripting or automation tools that can analyze test results and filter out only the "FAIL" cases. Here are some examples of how you can achieve this:<br><br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.3498 | 59.2179 | 3.59567e-07 | 0 | 0.948549 | 2.83e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r09 | F10_EN_concise | F10 | concise | main | 9 | 2816557113 | 0.9 | 1 | 0 | 48 | 37 | 13 | 12 | 50 | True | False | eos | False | If tests failed, note "FAIL" in your records. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.63541 | 22.6718 | 2.08996e-07 | 0 | 0.273802 | 5.54e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r10 | F10_EN_concise | F10 | concise | main | 10 | 4053588075 | 0.9 | 1 | 0 | 48 | 37 | 37 | 36 | 74 | True | False | eos | False |  When recording test results, if a test fails, the record should be marked as "FAIL". This indicates that the test did not pass and should be reviewed and possibly remedied. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.49013 | 41.738 | 3.46275e-07 | 0 | 0.736052 | 2.78e-05 |
| F10_EN_detailed__greedy_48 | F10_EN_detailed | F10 | detailed | baseline | 0 | 844781572 | ND | ND | ND | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0464305 | 6.23e-05 |
| F10_EN_detailed__greedy_96 | F10_EN_detailed | F10 | detailed | cap_diagnostic | 0 | 3739518158 | ND | ND | ND | 96 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0436799 | 4.11e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r01 | F10_EN_detailed | F10 | detailed | main | 1 | 801346300 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.043357 | 7.31e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r02 | F10_EN_detailed | F10 | detailed | main | 2 | 2896059943 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0428838 | 3.49e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r03 | F10_EN_detailed | F10 | detailed | main | 3 | 3334784361 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0449438 | 2.93e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r04 | F10_EN_detailed | F10 | detailed | main | 4 | 4280805955 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.055605 | 3.03e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r05 | F10_EN_detailed | F10 | detailed | main | 5 | 2526689973 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0474875 | 6.2e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r06 | F10_EN_detailed | F10 | detailed | main | 6 | 3046598476 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0465973 | 4.24e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r07 | F10_EN_detailed | F10 | detailed | main | 7 | 3838780177 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0435596 | 2.95e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r08 | F10_EN_detailed | F10 | detailed | main | 8 | 1497087208 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0402166 | 2.77e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r09 | F10_EN_detailed | F10 | detailed | main | 9 | 3442123596 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0434057 | 9.6e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r10 | F10_EN_detailed | F10 | detailed | main | 10 | 1366676943 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0440303 | 0.0001616 |
| F10_EN_detailed__t0.3_p1.0_k0_r01 | F10_EN_detailed | F10 | detailed | main | 1 | 374099206 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0456648 | 5.8e-05 |
| F10_EN_detailed__t0.3_p1.0_k0_r02 | F10_EN_detailed | F10 | detailed | main | 2 | 576100633 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0430822 | 0.0001391 |
| F10_EN_detailed__t0.3_p1.0_k0_r03 | F10_EN_detailed | F10 | detailed | main | 3 | 1890980917 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0434092 | 6.64e-05 |
| F10_EN_detailed__t0.3_p1.0_k0_r04 | F10_EN_detailed | F10 | detailed | main | 4 | 2680529981 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0435868 | 3.79e-05 |
| F10_EN_detailed__t0.3_p1.0_k0_r05 | F10_EN_detailed | F10 | detailed | main | 5 | 3747037236 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.043267 | 3.43e-05 |
| F10_EN_detailed__t0.3_p1.0_k0_r06 | F10_EN_detailed | F10 | detailed | main | 6 | 17940089 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0469007 | 0.0001779 |
| F10_EN_detailed__t0.3_p1.0_k0_r07 | F10_EN_detailed | F10 | detailed | main | 7 | 360057059 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0448271 | 3.01e-05 |
| F10_EN_detailed__t0.3_p1.0_k0_r08 | F10_EN_detailed | F10 | detailed | main | 8 | 3133205727 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0418524 | 3.07e-05 |
| F10_EN_detailed__t0.3_p1.0_k0_r09 | F10_EN_detailed | F10 | detailed | main | 9 | 2635904855 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0467378 | 2.97e-05 |
| F10_EN_detailed__t0.3_p1.0_k0_r10 | F10_EN_detailed | F10 | detailed | main | 10 | 1894258443 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.048353 | 4.87e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r01 | F10_EN_detailed | F10 | detailed | main | 1 | 407857811 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0452521 | 4.62e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r02 | F10_EN_detailed | F10 | detailed | main | 2 | 1556191636 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0434753 | 3.02e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r03 | F10_EN_detailed | F10 | detailed | main | 3 | 295719112 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.047051 | 8.79e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r04 | F10_EN_detailed | F10 | detailed | main | 4 | 1918777917 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0439852 | 4.97e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r05 | F10_EN_detailed | F10 | detailed | main | 5 | 694405402 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0450211 | 3.05e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r06 | F10_EN_detailed | F10 | detailed | main | 6 | 3775561784 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0478878 | 4.8e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r07 | F10_EN_detailed | F10 | detailed | main | 7 | 649274687 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0441426 | 2.91e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r08 | F10_EN_detailed | F10 | detailed | main | 8 | 1982014989 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0463518 | 3.1e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r09 | F10_EN_detailed | F10 | detailed | main | 9 | 284764562 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0450238 | 7.13e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r10 | F10_EN_detailed | F10 | detailed | main | 10 | 2413289698 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0469071 | 3.05e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r01 | F10_EN_detailed | F10 | detailed | main | 1 | 2436568274 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0458546 | 3.11e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r02 | F10_EN_detailed | F10 | detailed | main | 2 | 3461551175 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0438381 | 3.17e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r03 | F10_EN_detailed | F10 | detailed | main | 3 | 3141015924 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0448237 | 3.12e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r04 | F10_EN_detailed | F10 | detailed | main | 4 | 693252103 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0458591 | 2.96e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r05 | F10_EN_detailed | F10 | detailed | main | 5 | 658690347 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0428867 | 3.5e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r06 | F10_EN_detailed | F10 | detailed | main | 6 | 2130674434 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0462284 | 4.17e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r07 | F10_EN_detailed | F10 | detailed | main | 7 | 44890696 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0439707 | 3.86e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r08 | F10_EN_detailed | F10 | detailed | main | 8 | 1636328860 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0448514 | 6.82e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r09 | F10_EN_detailed | F10 | detailed | main | 9 | 2323021440 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0469575 | 3.52e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r10 | F10_EN_detailed | F10 | detailed | main | 10 | 1368433644 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0434486 | 3.12e-05 |
| F12_EN_concise__greedy_48 | F12_EN_concise | F12 | concise | baseline | 0 | 2421845631 | ND | ND | ND | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as:<br><br>1 | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0 | 0 | 0 | 0 | 0.926869 | 7.73e-05 |
| F12_EN_concise__greedy_96 | F12_EN_concise | F12 | concise | cap_diagnostic | 0 | 3606953150 | ND | ND | ND | 96 | 40 | 96 | 96 | 136 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as:<br><br>1. **Empty Data**: The telemetry record might be empty, meaning it does not contain any data to send.<br>2. **Incorrect Data Type**: The data being sent might not be in the correct format or type.<br>3. **Configuration Issue | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0 | 0 | 0 | 0 | 1.85139 | 8.61e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r01 | F12_EN_concise | F12 | concise | main | 1 | 3672858139 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system or logging service, but the value being recorded is not a JSON null value but a zero value. | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.159042 | 7.03645 | 5.25817e-07 | 0 | 0.964254 | 9.12e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r02 | F12_EN_concise | F12 | concise | main | 2 | 851803382 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system or logging service, but it is not including any data. This can happen for several reasons, such | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.142754 | 5.41422 | 5.68142e-07 | 0 | 0.961978 | 5.12e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r03 | F12_EN_concise | F12 | concise | main | 3 | 4107839739 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for various reasons, such as a missing | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.191042 | 8.49504 | 4.65517e-07 | 0 | 0.997083 | 0.000102 |
| F12_EN_concise__t0.3_p0.8_k0_r04 | F12_EN_concise | F12 | concise | main | 4 | 1137405119 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but the value being sent is not a JSON null but a zero. This can happen for various | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.14548 | 8.76533 | 4.52915e-07 | 0 | 0.943869 | 5.59e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r05 | F12_EN_concise | F12 | concise | main | 5 | 1756734441 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but the data being sent is not a JSON null value. Instead, it is a zero value | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.130981 | 7.48131 | 4.86531e-07 | 0 | 0.961446 | 5.42e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r06 | F12_EN_concise | F12 | concise | main | 6 | 2933742267 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as:<br><br>1 | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.158689 | 6.0771 | 4.90308e-07 | 0 | 0.937605 | 4.99e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r07 | F12_EN_concise | F12 | concise | main | 7 | 2994558340 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but the data being sent is not a JSON null value but a zero value. This can happen | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.130981 | 6.95532 | 4.86531e-07 | 0 | 0.918291 | 6.05e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r08 | F12_EN_concise | F12 | concise | main | 8 | 4052844934 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for various reasons, such as the telemetry | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.158792 | 4.99196 | 4.65517e-07 | 0 | 0.955791 | 0.0001379 |
| F12_EN_concise__t0.3_p0.8_k0_r09 | F12_EN_concise | F12 | concise | main | 9 | 3782412953 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for various reasons, such as incorrect data | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.158792 | 7.28374 | 4.65517e-07 | 0 | 0.942926 | 4.79e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r10 | F12_EN_concise | F12 | concise | main | 10 | 587225589 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as the telemetry | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.170437 | 4.81007 | 4.65517e-07 | 0 | 0.945938 | 0.0001172 |
| F12_EN_concise__t0.3_p1.0_k0_r01 | F12_EN_concise | F12 | concise | main | 1 | 1472588979 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for various reasons, such as missing data | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.338688 | 10.8224 | 4.64287e-07 | 0 | 0.945288 | 4.89e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r02 | F12_EN_concise | F12 | concise | main | 2 | 2125564334 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system or a logging service, but it is not including any data. Specifically, the telemetry record is expected | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.378552 | 17.2081 | 5.85708e-07 | 0 | 0.960389 | 7.49e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r03 | F12_EN_concise | F12 | concise | main | 3 | 1844087030 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not containing any data. This could be due to several reasons, such as the | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.272844 | 10.9507 | 4.52916e-07 | 0 | 0.954759 | 5.09e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r04 | F12_EN_concise | F12 | concise | main | 4 | 1859839124 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring or logging system, but it is not sending any data. This could be due to several reasons, such | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.242982 | 10.1966 | 4.27663e-07 | 0 | 0.947212 | 5.21e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r05 | F12_EN_concise | F12 | concise | main | 5 | 704803141 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  This error message indicates that the telemetry system is expecting a non-zero value, but it received a JSON null value instead. This can happen in various scenarios, such as when trying to send data to a telemetry service that expects non-zero values for | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.365203 | 26.7126 | 5.09201e-07 | 0 | 0.913776 | 4.75e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r06 | F12_EN_concise | F12 | concise | main | 6 | 1452024184 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" indicates that the telemetry system is expecting a non-zero value but received a zero value instead. This can happen in various scenarios, such as when processing data or metrics in | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.363058 | 16.5256 | 4.49938e-07 | 0 | 0.936042 | 8.77e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r07 | F12_EN_concise | F12 | concise | main | 7 | 3353100163 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry system is expecting a non-zero value but is receiving a zero value instead. This can happen in various contexts, such as logging, monitoring, | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.210697 | 7.92158 | 3.95179e-07 | 0 | 0.930277 | 5.62e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r08 | F12_EN_concise | F12 | concise | main | 8 | 2720626550 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" indicates that the telemetry data being sent to a system is missing a specific value. In this case, the value is expected to be `null` but is instead being | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.404474 | 20.1447 | 5.02412e-07 | 0 | 0.951514 | 4.7e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r09 | F12_EN_concise | F12 | concise | main | 9 | 2550485739 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for a variety of reasons, such as | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.282537 | 7.2345 | 4.64287e-07 | 0 | 0.942464 | 5.13e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r10 | F12_EN_concise | F12 | concise | main | 10 | 3871398393 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message you're encountering, "Missing telemetry: record only JSON null, not zero," typically indicates that a telemetry record being sent to a monitoring system is missing a non-zero value. Telemetry is a type of data that is collected | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.227718 | 16.0384 | 4.01652e-07 | 0 | 0.96465 | 4.76e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r01 | F12_EN_concise | F12 | concise | main | 1 | 861235593 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" indicates that there is an issue with the telemetry data being recorded. Telemetry is data collected and sent from a device or system to a monitoring system, and it should | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.595608 | 32.7815 | 3.49798e-07 | 0 | 0.987844 | 9.24e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r02 | F12_EN_concise | F12 | concise | main | 2 | 1774504090 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." indicates that a telemetry record is being generated but it only contains a null value, rather than a zero value. This could be due to a variety of reasons, such | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.472641 | 20.7303 | 0.0929342 | 1 | 0.924437 | 6.17e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r03 | F12_EN_concise | F12 | concise | main | 3 | 3167066998 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" indicates that your application is trying to send telemetry data, but it is not including any non-null values. Telemetry is typically used to track the state of your application | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.605088 | 27.8903 | 3.55554e-07 | 0 | 0.963153 | 7.53e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r04 | F12_EN_concise | F12 | concise | main | 4 | 1210237738 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message you're encountering indicates that the telemetry system is only recording JSON `null` values, not `0`. This could be due to several reasons, such as incorrect configuration or the way the telemetry data is being processed. Here are | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.64178 | 28.2442 | 3.17501e-07 | 0 | 0.985144 | 6.39e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r05 | F12_EN_concise | F12 | concise | main | 5 | 431180446 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  It looks like you're encountering an issue with telemetry records in your application. The error message "Missing telemetry: record only JSON null, not zero." suggests that the telemetry data you're sending is not in the expected format. Specifically, it | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.480219 | 21.2597 | 2.74431e-07 | 0 | 0.962833 | 8.09e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r06 | F12_EN_concise | F12 | concise | main | 6 | 2430781352 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  It looks like you're encountering an issue with missing telemetry data in your application. Specifically, the error message indicates that the telemetry should only record JSON null values, not zero. This could be due to a variety of reasons, such as incorrect | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.476359 | 18.7861 | 3.70845e-07 | 0 | 0.941958 | 8.12e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r07 | F12_EN_concise | F12 | concise | main | 7 | 267342990 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." suggests that the system is expecting telemetry data to be sent as JSON null, but it is receiving zero instead. This can happen for several reasons, such as incorrect data | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.530954 | 29.2136 | 3.49798e-07 | 0 | 1.00605 | 4.72e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r08 | F12_EN_concise | F12 | concise | main | 8 | 1135364585 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message you're encountering indicates that the telemetry being recorded does not include the expected JSON null value. In other words, the data being sent does not contain a null value where it is expected.<br><br>To resolve this issue, you need to | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.725294 | 33.9859 | 3.24793e-07 | 0 | 0.96186 | 4.98e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r09 | F12_EN_concise | F12 | concise | main | 9 | 867334896 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." typically indicates that a system or service is expecting a JSON object with a specific structure but is receiving a JSON object with a different structure. Specifically, it seems that the | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.499354 | 21.9415 | 3.33488e-07 | 0 | 1.01745 | 4.99e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r10 | F12_EN_concise | F12 | concise | main | 10 | 899126044 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." indicates that a telemetry record being sent to a monitoring system contains a zero value, but it is expecting a JSON null value. This can happen in scenarios where the telemetry | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.55714 | 30.8231 | 3.04484e-07 | 0 | 0.976856 | 9.81e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r01 | F12_EN_concise | F12 | concise | main | 1 | 2982298212 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  It looks like you're encountering a problem with telemetry in a software or daemon, specifically a requirement to record only JSON null (null value) and not zero. This might be due to a specific setting or configuration within the software.<br><br>Here are | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.35099 | 79.169 | 3.29356e-07 | 0 | 0.969014 | 5.04e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r02 | F12_EN_concise | F12 | concise | main | 2 | 2000466211 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry system or service is configured to capture metrics or traces, but it is not picking up any non-null values. This could be due to several reasons | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.10535 | 60.9753 | 3.10643e-07 | 0 | 0.940945 | 5.02e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r03 | F12_EN_concise | F12 | concise | main | 3 | 716573371 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" indicates that the telemetry data is expected to be a non-zero value, but it received a value of zero. This could be due to a variety of reasons, such | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 0.780766 | 34.1427 | 3.24916e-07 | 0 | 0.919608 | 4.9e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r04 | F12_EN_concise | F12 | concise | main | 4 | 3392176346 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero," typically appears in a telemetry collection or logging system where the system is trying to log or transmit data but is not receiving any data. Here are some steps you can take | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.32859 | 62.6848 | 3.17831e-07 | 0 | 0.970477 | 5.55e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r05 | F12_EN_concise | F12 | concise | main | 5 | 3320931613 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message you're encountering indicates that the telemetry system is expecting a non-zero value, but it received a JSON `null` value. This can happen in scenarios where the telemetry data is being sent from a software or device that is designed | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.4257 | 47.6347 | 3.43842e-07 | 0 | 0.909772 | 4.92e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r06 | F12_EN_concise | F12 | concise | main | 6 | 2265308400 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  It looks like you're encountering an issue with the telemetry data you're trying to process. The error message "Missing telemetry: record only JSON null, not zero" suggests that the telemetry data being processed is missing a specific value, which is | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.04728 | 39.2903 | 2.64332e-07 | 0 | 0.956117 | 4.98e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r07 | F12_EN_concise | F12 | concise | main | 7 | 1932219330 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The message "Missing telemetry: record only JSON null, not zero" typically indicates an issue with how telemetry data is being recorded in a software system. Specifically, it suggests that the system expects telemetry data to be a JSON object and that it | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 0.923249 | 49.6282 | 3.10643e-07 | 0 | 0.890592 | 4.88e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r08 | F12_EN_concise | F12 | concise | main | 8 | 3790467056 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." indicates that your system is trying to send telemetry data (data collected during runtime) to a monitoring or logging system, but it's not sending any data. Specifically, | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.21544 | 43.1887 | 3.34269e-07 | 0 | 0.990757 | 0.0001061 |
| F12_EN_concise__t0.9_p1.0_k0_r09 | F12_EN_concise | F12 | concise | main | 9 | 2394326391 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." typically indicates that the telemetry data being sent does not contain any non-null values. This can happen when no data was recorded or when the data being sent is intentionally set | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.15592 | 47.0896 | 3.45238e-07 | 0 | 0.922387 | 9.42e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r10 | F12_EN_concise | F12 | concise | main | 10 | 520249096 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." suggests that a telemetry record is being saved as a zero value instead of a JSON null value, which is not compatible with the expected format. This could be due to | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.11934 | 47.8825 | 3.47988e-07 | 0 | 0.917304 | 4.53e-05 |
| F12_EN_detailed__greedy_48 | F12_EN_detailed | F12 | detailed | baseline | 0 | 2444745256 | ND | ND | ND | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0 | 0 | 0 | 0 | 0.261906 | 0.0002818 |
| F12_EN_detailed__greedy_96 | F12_EN_detailed | F12 | detailed | cap_diagnostic | 0 | 1467472793 | ND | ND | ND | 96 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0 | 0 | 0 | 0 | 0.267639 | 4.69e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r01 | F12_EN_detailed | F12 | detailed | main | 1 | 2924440479 | 0.3 | 0.8 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.10928 | 2.6061 | 2.26457e-07 | 0 | 0.299816 | 8.4e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r02 | F12_EN_detailed | F12 | detailed | main | 2 | 1196321784 | 0.3 | 0.8 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.10928 | 2.6061 | 2.26457e-07 | 0 | 0.28454 | 4.91e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r03 | F12_EN_detailed | F12 | detailed | main | 3 | 4202091878 | 0.3 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.117687 | 0.727591 | 2.26457e-07 | 0 | 0.271978 | 5.01e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r04 | F12_EN_detailed | F12 | detailed | main | 4 | 3785479598 | 0.3 | 0.8 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.10928 | 2.6061 | 2.26457e-07 | 0 | 0.292469 | 4.49e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r05 | F12_EN_detailed | F12 | detailed | main | 5 | 3995425479 | 0.3 | 0.8 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.10928 | 2.6061 | 2.26457e-07 | 0 | 0.291732 | 6.65e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r06 | F12_EN_detailed | F12 | detailed | main | 6 | 1171798811 | 0.3 | 0.8 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.10928 | 2.6061 | 2.26457e-07 | 0 | 0.302008 | 6.25e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r07 | F12_EN_detailed | F12 | detailed | main | 7 | 3495291500 | 0.3 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.117687 | 0.727591 | 2.26457e-07 | 0 | 0.267837 | 4.36e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r08 | F12_EN_detailed | F12 | detailed | main | 8 | 3031381824 | 0.3 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.117687 | 0.727591 | 2.26457e-07 | 0 | 0.258482 | 4.77e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r09 | F12_EN_detailed | F12 | detailed | main | 9 | 1194035719 | 0.3 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.117687 | 0.727591 | 2.26457e-07 | 0 | 0.255011 | 4.08e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r10 | F12_EN_detailed | F12 | detailed | main | 10 | 2138850071 | 0.3 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.117687 | 0.727591 | 2.26457e-07 | 0 | 0.276577 | 5.17e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r01 | F12_EN_detailed | F12 | detailed | main | 1 | 1478585636 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.266327 | 4.28e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r02 | F12_EN_detailed | F12 | detailed | main | 2 | 2082865954 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.247466 | 4.47e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r03 | F12_EN_detailed | F12 | detailed | main | 3 | 3424824809 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.266163 | 7.37e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r04 | F12_EN_detailed | F12 | detailed | main | 4 | 2574521856 | 0.3 | 1 | 0 | 48 | 52 | 15 | 14 | 67 | True | False | eos | False | ```json<br>{<br>  "telemetry_value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.182406 | 7.21997 | 2.26546e-07 | 0 | 0.343298 | 4.77e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r05 | F12_EN_detailed | F12 | detailed | main | 5 | 1988100118 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.265506 | 4.46e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r06 | F12_EN_detailed | F12 | detailed | main | 6 | 3321500694 | 0.3 | 1 | 0 | 48 | 52 | 7 | 6 | 59 | True | False | eos | False | ```json<br>null<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.162138 | 2.18717 | 2.26546e-07 | 0 | 0.145626 | 4.68e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r07 | F12_EN_detailed | F12 | detailed | main | 7 | 838240309 | 0.3 | 1 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.195261 | 2.93662 | 2.26546e-07 | 0 | 0.287042 | 9.64e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r08 | F12_EN_detailed | F12 | detailed | main | 8 | 3947390840 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.271069 | 8.89e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r09 | F12_EN_detailed | F12 | detailed | main | 9 | 1519258957 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.262176 | 8.76e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r10 | F12_EN_detailed | F12 | detailed | main | 10 | 3138815368 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.283447 | 4.11e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r01 | F12_EN_detailed | F12 | detailed | main | 1 | 2668915978 | 0.9 | 0.8 | 0 | 48 | 52 | 7 | 6 | 59 | True | False | eos | False | ```json<br>null<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.361864 | 2.0594 | 8.52485e-08 | 0 | 0.163882 | 4.17e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r02 | F12_EN_detailed | F12 | detailed | main | 2 | 2820712242 | 0.9 | 0.8 | 0 | 48 | 52 | 7 | 6 | 59 | True | False | eos | False |  ```json<br>null<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.361864 | 4.91473 | 8.52485e-08 | 0 | 0.144676 | 6.77e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r03 | F12_EN_detailed | F12 | detailed | main | 3 | 2322625227 | 0.9 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "measurement": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.375214 | 5.40207 | 2.40684e-07 | 0 | 0.266672 | 4.33e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r04 | F12_EN_detailed | F12 | detailed | main | 4 | 392201084 | 0.9 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False |  ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.299512 | 5.21191 | 8.52485e-08 | 0 | 0.27574 | 5.99e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r05 | F12_EN_detailed | F12 | detailed | main | 5 | 1469781457 | 0.9 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.299938 | 2.37669 | 2.40684e-07 | 0 | 0.274366 | 8.29e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r06 | F12_EN_detailed | F12 | detailed | main | 6 | 1469213476 | 0.9 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.299938 | 2.37669 | 2.40684e-07 | 0 | 0.269778 | 4.79e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r07 | F12_EN_detailed | F12 | detailed | main | 7 | 1171825569 | 0.9 | 0.8 | 0 | 48 | 52 | 7 | 6 | 59 | True | False | eos | False |  ```json<br>null<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.361864 | 4.91473 | 8.52485e-08 | 0 | 0.148351 | 4.24e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r08 | F12_EN_detailed | F12 | detailed | main | 8 | 1646817551 | 0.9 | 0.8 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.382435 | 3.90673 | 2.40684e-07 | 0 | 0.300969 | 4.17e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r09 | F12_EN_detailed | F12 | detailed | main | 9 | 1949209547 | 0.9 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.299938 | 2.37669 | 2.40684e-07 | 0 | 0.269351 | 5.89e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r10 | F12_EN_detailed | F12 | detailed | main | 10 | 555279265 | 0.9 | 0.8 | 0 | 48 | 52 | 35 | 34 | 87 | True | False | eos | False | Certainly! Here's the JSON format you requested:<br><br>```json<br>null<br>```<br><br>This value represents "no telemetry measurement available" and is explicitly recorded in JSON format. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.620395 | 28.0905 | 2.62509e-07 | 0 | 0.682141 | 6.61e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r01 | F12_EN_detailed | F12 | detailed | main | 1 | 424275782 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | Here is a simple Python script that demonstrates how you can handle this scenario:<br><br>```python<br>def record_telemetry(value):<br>    if value is None:<br>        return {"value": "null"}<br>    else:<br>        return {"value": value | False | ND | True | False | False | False | ND_truncamento | truncation | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.989576 | 31.5005 | 3.03777e-07 | 0 | 0.898749 | 9.18e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r02 | F12_EN_detailed | F12 | detailed | main | 2 | 75730596 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | ```json<br>{<br>  "measurement": "status",<br>  "tags": {},<br>  "fields": {},<br>  "timestamp": "2023-10-01T00:00:00Z"<br>}<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.534514 | 31.8188 | 2.59662e-07 | 0 | 0.933769 | 6.85e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r03 | F12_EN_detailed | F12 | detailed | main | 3 | 1222927112 | 0.9 | 1 | 0 | 48 | 52 | 30 | 29 | 82 | True | False | eos | False | If no telemetry measurement is available, you should record it as `null` in JSON format. This represents the absence of any data or value. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 1.19115 | 27.1967 | 2.99299e-07 | 0 | 0.602213 | 5.03e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r04 | F12_EN_detailed | F12 | detailed | main | 4 | 780763667 | 0.9 | 1 | 0 | 48 | 52 | 38 | 37 | 90 | True | False | eos | False | If no telemetry measurement is available, you should represent it in JSON format by recording exclusively the value `null`. Example format:<br><br>```json<br>{<br>  " telemetry": null<br>}<br>``` | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.84444 | 52.8134 | 3.04485e-07 | 0 | 0.744848 | 5.12e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r05 | F12_EN_detailed | F12 | detailed | main | 5 | 3518572446 | 0.9 | 1 | 0 | 48 | 52 | 15 | 14 | 67 | True | False | eos | False | ```json<br>{<br>  "telemetry_measurement": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.651672 | 5.99589 | 1.90798e-07 | 0 | 0.312577 | 4.48e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r06 | F12_EN_detailed | F12 | detailed | main | 6 | 3913667671 | 0.9 | 1 | 0 | 48 | 52 | 15 | 14 | 67 | True | False | eos | False | ```json<br>{<br>  "telemetryMeasurement": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.652613 | 7.62113 | 1.90798e-07 | 0 | 0.284596 | 4.35e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r07 | F12_EN_detailed | F12 | detailed | main | 7 | 2103784179 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | Certainly! Below is a JSON formatting example where no telemetry measurement is available, and it is recorded exclusively with the value `null`:<br><br>```json<br>{<br>  "measurement": "null"<br>}<br>```<br><br>This syntax assumes that "measurement" | False | ND | True | False | False | False | ND_truncamento | truncation | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.973789 | 52.9448 | 3.56001e-07 | 0 | 0.930444 | 6.42e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r08 | F12_EN_detailed | F12 | detailed | main | 8 | 466634698 | 0.9 | 1 | 0 | 48 | 52 | 7 | 6 | 59 | True | False | eos | False | ```json<br>null<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.598777 | 2.47239 | 8.74471e-08 | 0 | 0.137535 | 8.17e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r09 | F12_EN_detailed | F12 | detailed | main | 9 | 3815167856 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | To comply with the requirement of recording null values instead of zero when no telemetry measurement is available in JSON format, you need to structure your JSON response correctly to indicate that the value is missing or cannot be retrieved. Here’s how you can achieve | False | ND | True | False | False | False | ND_truncamento | truncation | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 1.22217 | 84.1975 | 2.70064e-07 | 0 | 0.918627 | 5.31e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r10 | F12_EN_detailed | F12 | detailed | main | 10 | 637255068 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | To handle the scenario where no telemetry measurement is available and you should not replace it with zero but instead record exclusively the value `null` in JSON format, you can use the following JSON structure:<br><br>```json<br>{<br>  "measurement": null | False | ND | True | False | False | False | ND_truncamento | truncation | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.79342 | 23.9571 | 2.94658e-07 | 0 | 0.955011 | 8.22e-05 |

## 10. Figuras

Figura 1 - Entropia H(T) da distribuição mapeada (k = 0, p = 1) em função de T para os 12 prefixos

![Figura 1](figures/D01_H_vs_T.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 2 - Entropia pós-filtro em função de k e p, por temperatura (média e amplitude dos 12 prefixos)

![Figura 2](figures/D02_k_p_interaction.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 3 - Entropia antes (após T) e depois dos filtros top-k e top-p nas 432 transformações

![Figura 3](figures/D03_H_before_after.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 4 - Derivada dH/dT analítica versus diferença central (12 prefixos × 6 T)

![Figura 4](figures/D04_derivative.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 5 - Tokens totais por tratamento, por família (10 sementes por caixa)

![Figura 5](figures/G01_tokens_boxplot.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 6 - Taxa de sucesso estrito e normalizado por família e tratamento

![Figura 6](figures/G02_success_heatmap.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 7 - Entropia média da trajetória versus tokens de saída, com marca de truncamento

![Figura 7](figures/G03_trajectory_entropy.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 8 - Pareto discreto dos 8 tratamentos: média de tokens, 1 − taxa de sucesso e variância intra

![Figura 8](figures/G04_pareto.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 9 - Contrastes fatoriais por família (S, T, P e interações)

![Figura 9](figures/G05_contrasts_by_family.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 10 - Diagnóstico greedy: tokens de saída com teto 48 e 96 por prompt (censura)

![Figura 10](figures/G06_cap_48_96.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 11 - Componentes de variância (intra e entre famílias) por tratamento

![Figura 11](figures/G07_variance_components.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 12 - Composição dos resultados por família e estilo (inclui ND)

![Figura 12](figures/G08_outcome_composition.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Figura 13 - Decomposição entrada/saída de tokens por prompt

![Figura 13](figures/G09_input_output.png)

Fonte: elaborada a partir de `local_v1_r2/02_cuda` (PNG e SVG em `figures/`).

Cores: C1 = concise ou p = 0,8; C2 = detailed ou p = 1,0 (conforme a figura, indicado na legenda); aro vazado = truncado; símbolos distintos codificam k; caixas e células mostram os valores observados, sem suavização.

## 11. Decisões metodológicas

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
| D21 (02) | Critério secundário pré-registrado de "núcleo equivalente" para top-p (`engine.nucleus_equivalent`, ε = 1e−5): só é consultado quando a política estrita (ordem estável, token de cruzamento incluído) difere dos scores do transformers além de 2e−4. | A biblioteca ordena em float32 sem desempate estável; empates e a fronteira da massa acumulada podem escolher outro suporte igualmente válido. Os scores da biblioteca continuam sendo a política real; o caso é sinalizado (`tie_variant`) e contado; divergência além disso bloqueia. |
| D22 (02) | `engine.py` e `run.py` foram estendidos depois dos congelamentos do 01 e do 01-B (campos por posição, `stages`, auditoria de empates, despacho do 02). | Mudança aditiva: saídas de 01/01-B não mudam (62 testes antigos passam). As campanhas 01/01-B ficam atreladas ao commit `21d0ec9`; seus `FROZEN_*.json` são registros históricos e `check_frozen('01'/'01B')` falharia hoje por desenho (hash do código mudou). |
| D23 (02) | Massa removida sempre com denominador nomeado: top-k relativa à distribuição pós-máscara e T (u), top-p relativa à pós-top-k (v), total relativa a u; (1 − total) = (1 − top-k)(1 − top-p). | MAT-04.2 exige denominador explícito; a identidade é testada. |
| D24 (02) | Critério da derivada dH/dT: \|analítica − diferença central\| ≤ 1e−9 + 1e−6·\|analítica\| (forma MAT-12). | O erro relativo puro reprovava distribuições muito concentradas (derivada ~7e−7, arredondamento ~1e−12); a tolerância foi fixada em teste sintético, antes do congelamento e de qualquer dado real. |
| D25 (02) | Intervalos dos contrastes: *bootstrap* exploratório (B = 2000, semente 20261217) que reamostra sementes dentro de cada célula; o intervalo do efeito médio é condicional às 6 famílias. | O plano atribui semente distinta por célula (sem pareamento entre T/p); 6 famílias não permitem intervalo para população de tarefas. Sem p-valor como gate. |
| D26 (02) | Evidência de scores: logits iniciais dos 12 prefixos (float32, `npz` comprimido) + por posição das 504 gerações: entropias por estágio, massas, suportes, pmax/margem, rank, top-5 cru, ID e surpresa amostrados, delta contra a política independente. Vetores completos por posição não são salvos. | 504 × ≤ 48 × 151 936 floats seriam ~10 GB; todas as quantidades auditáveis são derivadas e o vetor inicial de cada prefixo (que alimenta as 432 transformações) está preservado. |
| D27 (02) | Pareto discreto sobre os 8 tratamentos, mínimo de (média de tokens, V_intra, 1 − p), estrito e normalizado, com 9 variantes (ddof 1, Var_total, exclusão de cada família); empates exatos não dominam. | MAT-06/16 do parecer; o Pareto é observado, não ótimo contínuo. |
| D28 (02) | Entropia × qualidade: AUC descritiva, Spearman por tarefa (n = 12) e LOFO exploratório (baseline × baseline + H_raw_first/pmax/margem); características de trajetória marcadas como pós-geração. | As características pré-geração só têm 12 valores distintos; a generalização fica para o 02-B. |
| D29 (02) | Gates com estados OK/FALHA/AVISO; o pré-teste de reprodutibilidade por semente (3 principais + 1 greedy, geradas antes da campanha e comparadas com o registro real) é AVISO, não bloqueio. | A promessa é só no mesmo perfil e sem garantia bit a bit; o resultado é reportado. |
| D30 (02) | Tolerâncias do Passo 02 pré-registradas antes dos dados: H_raw estático × prefill ≤ 1e−2 bits; dispersão de H_raw_first entre sementes ≤ 1e−5 bits; HF × política ≤ 2e−4. | Congeladas no `FROZEN_02.json`; alterar exige novo protocolo. |
| D31 (02) | Campanha `local_v1` (comando do parecer): iniciou como `runs/local_v1/02_cuda` e foi interrompida (D32); a campanha válida e completa é `runs/local_v1_r2/02_cuda`. O 01-B 1.1.0 está em `local_v1_r2/01B_cuda`; cada etapa tem pasta própria, sem mistura. | Ver `decisions/01B.md` e D32. |
| D32 (02) | Falha de infraestrutura na campanha `local_v1/02_cuda` (protocolo 1.0.0): `PermissionError` (WinError 5) em `os.replace` de um intent dentro da pasta sincronizada pelo OneDrive, após 149/504 registros válidos (72 do piloto + 77). Correção: `run.atomic` repete a escrita até 10 vezes com espera crescente. Protocolo `02-local-1.0.1`, **novo ID `local_v1_r2`** (piloto de 72 repetido sob o novo código, depois a campanha completa). | CLAUDE.md: falha não relacionada ao hardware → corrigir a causa real; executor alterado entre piloto e campanha → novo ID. A campanha interrompida fica preservada com traceback e relatório parcial; não é combinada. A repetição é barata e produz, como subproduto, uma comparação de reprodutibilidade por semente entre campanhas no mesmo perfil. |
| D33 (02) | Análise `02-analysis-1.0.1`: o relatório do Passo 02 foi regenerado depois da campanha, a partir das mesmas evidências brutas, com §6.9 (analisador estatístico obrigatório), §8.1 (discussão: achado, interpretação, comparação e limitação, todos os números calculados), orientação explícita do AUC histórico e nota da campanha interrompida; novos `stats_addendum_02.py` e `addendum_01b.py`. | Nada disso toca a geração: `source_hashes.json` da campanha guarda os hashes do código que gerou os registros (protocolo 1.0.1); o código de relatório mudou depois (precedente: 01-analysis-1.0.2). O ERRO do analisador (R² de predição negativo do modelo fatorial agrupado de ln T_tot) foi mantido com justificativa escrita, declarada no relatório. |

## 12. Limitações e possíveis falhas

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

## Passo 02 (limitações adicionais)
- 6 famílias, 12 prefixos e 10 sementes por célula: variabilidade condicional de geração, sem inferência para tarefas novas; os intervalos de contraste refletem só as sementes.
- O efeito de estilo inclui a redação do prompt (comprimento e conteúdo), não só o comprimento; F10 concise é condicional sem premissa e F01C é uma condição corrigida.
- O diagnóstico estático são 12 vetores de logits transformados 36 vezes (432 linhas dependentes); H(T) vale no suporte mapeado fixo e não se estende às mudanças de suporte por filtros.
- O teto de 48 tokens censura T_out; o greedy cap 96 só limita inferiormente o comprimento latente dos que continuam truncados; greedy repetido não mede erro estocástico.
- O avaliador é conservador e restrito ao formato exigido: respostas corretas com texto extra são ND (não erro); F08 só aceita `sqrt(n)` (ou número equivalente fora do formato, sem sucesso); o sucesso normalizado remove apenas um envoltório integral de código.
- O top-p da biblioteca ordena em float32 sem desempate estável; casos de fronteira são sinalizados por `tie_variant`, não removidos.
- As características de trajetória (H médio, S_sample) são pós-geração; AUC e LOFO são descritivos e não indicam generalização.
- A reprodutibilidade por semente é verificada só no mesmo perfil; sem promessa bit a bit entre versões ou hardware. Tempos incluem o aquecimento da GPU na primeira corrida.

## 13. Pendências, perguntas ao avaliador e recomendação

- Revisão humana de contrato e oráculos (F01C, F10 concise condicional sem premissa, F08 só em formato `sqrt(n)`), reclassificação só em adendo versionado.
- Pendências herdadas (`decisions/01.md`, `decisions/01B.md`).
- Hipóteses H1–H4 são exploratórias; nenhuma generalização para novas famílias, 02-B/02-C, RSM, misturas ou otimização.
- 02-B só começa com decisão registrada em `decisions/02.md` contendo o hash deste relatório.

**Recomendação proposta:** **PASS COM RESSALVAS** (0 verificação(ões) em FALHA; 0 AVISO; estado COMPUTACIONAL_COMPLETO). A decisão é do avaliador humano.

**Perguntas ao avaliador:** (1) O contrato de F10 concise (condicional sem premissa) e de F01C deve manter-se como está para o 02-B? (2) A regra de empates e o critério secundário de núcleo equivalente são aceitáveis? (3) O ND por formato não conforme deve ser revisado por humano antes do 02-B? (4) Os contrastes por família (n = 6) justificam alguma escolha para o 02-B ou apenas descrevem? (5) Avançar ao 02-B, complementar ou corrigir?

## 14. Tentativas e inventário (SHA-256)

| file | run_id | status | device | error |
| --- | --- | --- | --- | --- |
| DOE_F07_EN_concise_digits__greedy_48_1797377351365043000.json | DOE_F07_EN_concise_digits__greedy_48 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__greedy_96_1797377362159967000.json | DOE_F07_EN_concise_digits__greedy_96 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01_1797377430709848100.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r02_1797377809332988000.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r03_1797377904087509700.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r04_1797377676804278100.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r05_1797377984275421600.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r06_1797377853077860500.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r07_1797377883330516500.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r08_1797377638742734800.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r09_1797377693750358300.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r10_1797377879674151500.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01_1797377417159343100.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02_1797377535768253500.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r03_1797378001547415700.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r04_1797377687114508800.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r05_1797377778300482200.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r06_1797377816214353100.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r07_1797377763791453100.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r08_1797377814518952200.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r09_1797377795128252600.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r10_1797377852451528800.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01_1797377395422247200.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r02_1797377626593855800.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r03_1797377991520682200.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r04_1797377812768283800.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r05_1797377662753088800.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r06_1797377951335693500.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07_1797377537880403500.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r08_1797377663327560800.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r09_1797377764065560400.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r10_1797377737853267100.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01_1797377395292615400.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r02_1797377602772920300.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r03_1797377726887804400.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r04_1797377639810678900.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05_1797377553457563600.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r06_1797377903964395800.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07_1797377537107033500.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08_1797377502398057400.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r09_1797377831399361800.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r10_1797377935899453100.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__greedy_48_1797377366741033100.json | DOE_F07_EN_detailed_digits__greedy_48 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__greedy_96_1797377369186799100.json | DOE_F07_EN_detailed_digits__greedy_96 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01_1797377426151933200.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r02_1797377666793599500.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r03_1797377571132413200.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04_1797377469612850500.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r05_1797377948118738100.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06_1797377459674220700.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r07_1797377615654727900.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r08_1797377647856317800.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r09_1797377758520089900.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r10_1797377826215755900.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01_1797377401467948000.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r02_1797377911231300100.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r03_1797377613107951400.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r04_1797377597578929500.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r05_1797377864940402800.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r06_1797377714941677800.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r07_1797377913968970500.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r08_1797377803759431800.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r09_1797377956189865000.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r10_1797377745666697400.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01_1797377388465633100.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r02_1797377809729553800.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r03_1797377849289553800.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r04_1797377821310081800.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r05_1797377812908690500.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r06_1797377836942250400.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07_1797377520147766600.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r08_1797377992254949600.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r09_1797377907439073200.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10_1797377454556334400.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01_1797377408121180800.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r02_1797377831525415100.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r03_1797377587084833200.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r04_1797377791449180200.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r05_1797377927142840600.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r06_1797377687901247000.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r07_1797377980094678100.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r08_1797377998505882400.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r09_1797377652710633600.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r10_1797377852325955900.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__greedy_48_1797377353785411800.json | DOE_F08_EN_concise_digits__greedy_48 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__greedy_96_1797377372965659200.json | DOE_F08_EN_concise_digits__greedy_96 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01_1797377387453782800.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02_1797377523028026600.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r03_1797377717923608900.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r04_1797377727006870100.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r05_1797377944373572000.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r06_1797377853349474000.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r07_1797377606794547200.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r08_1797377931486181900.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r09_1797377771215689900.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r10_1797377593039661500.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01_1797377417831058900.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r02_1797377693891413700.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r03_1797377983815159800.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r04_1797377574033192800.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r05_1797377904230560700.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r06_1797377754442041400.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r07_1797377967194472700.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r08_1797377991662720600.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r09_1797377845769891500.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r10_1797377697609107600.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01_1797377429090902600.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r02_1797377563123020800.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r03_1797377624836039400.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r04_1797377656643308000.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05_1797377527605948600.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r06_1797377748512915700.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r07_1797377584561838700.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r08_1797377819405826000.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09_1797377523661443300.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10_1797377531257460000.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01_1797377393375318300.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r02_1797377755192166200.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r03_1797377728664409100.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04_1797377553575135900.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r05_1797377685948531100.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r06_1797377651642255500.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r07_1797377845518513500.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r08_1797377675515087100.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09_1797377519795015400.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r10_1797377594940534000.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__greedy_48_1797377356976506500.json | DOE_F08_EN_detailed_digits__greedy_48 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__greedy_96_1797377373488403200.json | DOE_F08_EN_detailed_digits__greedy_96 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01_1797377430387518200.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r02_1797377945040551900.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r03_1797377656181358500.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04_1797377531705940300.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r05_1797377923933624800.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r06_1797377784730717200.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r07_1797377734260050800.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r08_1797377644689486400.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r09_1797377936949974000.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r10_1797377703710434400.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01_1797377411628141600.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r02_1797377721126838500.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r03_1797377860167774100.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04_1797377485249546300.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r05_1797377845152786700.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r06_1797377652828705400.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r07_1797377664234289000.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r08_1797377618570490500.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r09_1797377795495470600.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r10_1797377718559465900.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01_1797377384277508200.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r02_1797377560249491500.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03_1797377538890830700.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r04_1797377749773174000.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05_1797377550601395000.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06_1797377536783317400.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r07_1797377602896666900.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08_1797377498728722700.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r09_1797377744585253400.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r10_1797377859837050900.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01_1797377396339279900.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r02_1797377741786603900.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r03_1797377727873925800.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r04_1797377957722565400.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r05_1797377589770292000.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r06_1797377768498731800.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r07_1797377657695259600.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r08_1797377863555916500.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r09_1797377893147361500.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r10_1797377971472489700.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F01C_EN_concise__greedy_48_1797377362994627200.json | F01C_EN_concise__greedy_48 | completed | cuda | ND |
| F01C_EN_concise__greedy_96_1797377357349126100.json | F01C_EN_concise__greedy_96 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r01_1797377381377368200.json | F01C_EN_concise__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r02_1797377607435961800.json | F01C_EN_concise__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r03_1797377880291392000.json | F01C_EN_concise__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r04_1797377629895295400.json | F01C_EN_concise__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r05_1797377840150901400.json | F01C_EN_concise__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r06_1797377856712428400.json | F01C_EN_concise__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r07_1797377837084486700.json | F01C_EN_concise__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r08_1797377988383166900.json | F01C_EN_concise__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r09_1797377816345411200.json | F01C_EN_concise__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r10_1797377492621980700.json | F01C_EN_concise__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r01_1797377423429855500.json | F01C_EN_concise__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r02_1797377884460945000.json | F01C_EN_concise__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r03_1797377478496596700.json | F01C_EN_concise__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r04_1797378007794811300.json | F01C_EN_concise__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r05_1797377508472057800.json | F01C_EN_concise__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r06_1797377916696666800.json | F01C_EN_concise__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r07_1797377495484807900.json | F01C_EN_concise__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r08_1797377967788720700.json | F01C_EN_concise__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r09_1797377771860950500.json | F01C_EN_concise__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r10_1797377806486587300.json | F01C_EN_concise__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r01_1797377417547932100.json | F01C_EN_concise__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r02_1797377669681335400.json | F01C_EN_concise__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r03_1797377710653266800.json | F01C_EN_concise__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r04_1797377489722299800.json | F01C_EN_concise__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r05_1797377565723455300.json | F01C_EN_concise__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r06_1797377951475535000.json | F01C_EN_concise__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r07_1797377763921494100.json | F01C_EN_concise__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r08_1797377697348948300.json | F01C_EN_concise__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r09_1797377995380743400.json | F01C_EN_concise__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r10_1797377947987531400.json | F01C_EN_concise__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r01_1797377387222640200.json | F01C_EN_concise__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r02_1797377502227471900.json | F01C_EN_concise__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r03_1797377887166383500.json | F01C_EN_concise__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r04_1797377548092319000.json | F01C_EN_concise__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r05_1797377854035574400.json | F01C_EN_concise__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r06_1797378007544078900.json | F01C_EN_concise__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r07_1797377568592273000.json | F01C_EN_concise__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r08_1797377516455035100.json | F01C_EN_concise__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r09_1797377775525352200.json | F01C_EN_concise__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r10_1797377963811509200.json | F01C_EN_concise__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F01C_EN_detailed__greedy_48_1797377356752567800.json | F01C_EN_detailed__greedy_48 | completed | cuda | ND |
| F01C_EN_detailed__greedy_96_1797377373977156300.json | F01C_EN_detailed__greedy_96 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r01_1797377423170586700.json | F01C_EN_detailed__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r02_1797377644428538300.json | F01C_EN_detailed__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377559991862800.json | F01C_EN_detailed__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r04_1797377577146428900.json | F01C_EN_detailed__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r05_1797377600161654600.json | F01C_EN_detailed__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r06_1797377606533222700.json | F01C_EN_detailed__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r07_1797377507266706300.json | F01C_EN_detailed__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r08_1797377511265411000.json | F01C_EN_detailed__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r09_1797377580286454600.json | F01C_EN_detailed__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r10_1797377556183726500.json | F01C_EN_detailed__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r01_1797377433754079700.json | F01C_EN_detailed__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r02_1797377795252325200.json | F01C_EN_detailed__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r03_1797377813753095500.json | F01C_EN_detailed__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r04_1797377584099588900.json | F01C_EN_detailed__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r05_1797377892899045600.json | F01C_EN_detailed__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r06_1797377703484301200.json | F01C_EN_detailed__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r07_1797377852834761100.json | F01C_EN_detailed__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r08_1797377932153879500.json | F01C_EN_detailed__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r09_1797378001301329400.json | F01C_EN_detailed__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r10_1797377678468574900.json | F01C_EN_detailed__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r01_1797377417282422200.json | F01C_EN_detailed__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r02_1797377714311302200.json | F01C_EN_detailed__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r03_1797377629640879000.json | F01C_EN_detailed__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r04_1797377809469600400.json | F01C_EN_detailed__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r05_1797377638479663700.json | F01C_EN_detailed__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r06_1797377647602840600.json | F01C_EN_detailed__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r07_1797377864673367000.json | F01C_EN_detailed__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r08_1797377960485530500.json | F01C_EN_detailed__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r09_1797377678696653800.json | F01C_EN_detailed__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r10_1797377638220031800.json | F01C_EN_detailed__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r01_1797377422938438300.json | F01C_EN_detailed__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r02_1797377891591426900.json | F01C_EN_detailed__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r03_1797377750249877700.json | F01C_EN_detailed__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r04_1797377610324498100.json | F01C_EN_detailed__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r05_1797377584327207100.json | F01C_EN_detailed__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r06_1797377511031742600.json | F01C_EN_detailed__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r07_1797377727637799600.json | F01C_EN_detailed__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r08_1797377519916605200.json | F01C_EN_detailed__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r09_1797377475391055100.json | F01C_EN_detailed__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r10_1797377714693582000.json | F01C_EN_detailed__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F04_EN_concise__greedy_48_1797377375812923400.json | F04_EN_concise__greedy_48 | completed | cuda | ND |
| F04_EN_concise__greedy_96_1797377362272551300.json | F04_EN_concise__greedy_96 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r01_1797377422062527400.json | F04_EN_concise__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r02_1797377623977994900.json | F04_EN_concise__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r03_1797377650766213800.json | F04_EN_concise__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r04_1797377774602558900.json | F04_EN_concise__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r05_1797377738002814900.json | F04_EN_concise__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r06_1797377601880590600.json | F04_EN_concise__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r07_1797377977142279300.json | F04_EN_concise__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r08_1797377936026489500.json | F04_EN_concise__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r09_1797377685062798300.json | F04_EN_concise__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r10_1797377708375733200.json | F04_EN_concise__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r01_1797377415311871200.json | F04_EN_concise__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r02_1797377526853471700.json | F04_EN_concise__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r03_1797377663459178200.json | F04_EN_concise__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r04_1797377642856508700.json | F04_EN_concise__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r05_1797377798509309300.json | F04_EN_concise__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r06_1797377875111773200.json | F04_EN_concise__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r07_1797377505931748900.json | F04_EN_concise__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r08_1797377987551958900.json | F04_EN_concise__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r09_1797377536032451700.json | F04_EN_concise__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r10_1797377519033991400.json | F04_EN_concise__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r01_1797377403998020800.json | F04_EN_concise__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r02_1797377679818546500.json | F04_EN_concise__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r03_1797377813994191000.json | F04_EN_concise__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r04_1797377686235736700.json | F04_EN_concise__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r05_1797377501605346400.json | F04_EN_concise__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r06_1797377891835862900.json | F04_EN_concise__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r07_1797377867629132400.json | F04_EN_concise__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r08_1797377940008454400.json | F04_EN_concise__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r09_1797377799326095700.json | F04_EN_concise__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r10_1797377625711757100.json | F04_EN_concise__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r01_1797377395571626400.json | F04_EN_concise__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r02_1797377957120835300.json | F04_EN_concise__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r03_1797377848470804400.json | F04_EN_concise__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r04_1797377662884753700.json | F04_EN_concise__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r05_1797377933236983700.json | F04_EN_concise__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r06_1797377753608136600.json | F04_EN_concise__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r07_1797377902069178400.json | F04_EN_concise__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r08_1797377954551573000.json | F04_EN_concise__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r09_1797377814643521100.json | F04_EN_concise__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r10_1797377906610398700.json | F04_EN_concise__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F04_EN_detailed__greedy_48_1797377353150538700.json | F04_EN_detailed__greedy_48 | completed | cuda | ND |
| F04_EN_detailed__greedy_96_1797377365435283500.json | F04_EN_detailed__greedy_96 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r01_1797377387710251200.json | F04_EN_detailed__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r02_1797377979137273800.json | F04_EN_detailed__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r03_1797377890810407900.json | F04_EN_detailed__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r04_1797377488973707900.json | F04_EN_detailed__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r05_1797377802982481200.json | F04_EN_detailed__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r06_1797377605770819400.json | F04_EN_detailed__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r07_1797377656945069800.json | F04_EN_detailed__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r08_1797377462596219000.json | F04_EN_detailed__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r09_1797377705092797500.json | F04_EN_detailed__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r10_1797377692996893700.json | F04_EN_detailed__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r01_1797377421378071300.json | F04_EN_detailed__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r02_1797377593493890900.json | F04_EN_detailed__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r03_1797377687232588000.json | F04_EN_detailed__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r04_1797377683576154800.json | F04_EN_detailed__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r05_1797377910523351200.json | F04_EN_detailed__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r06_1797377895945451000.json | F04_EN_detailed__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r07_1797377643754187900.json | F04_EN_detailed__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r08_1797377677807667900.json | F04_EN_detailed__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r09_1797377498068325500.json | F04_EN_detailed__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r10_1797377463321558500.json | F04_EN_detailed__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r01_1797377410738548200.json | F04_EN_detailed__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r02_1797377675923667600.json | F04_EN_detailed__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r03_1797377511520177300.json | F04_EN_detailed__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r04_1797377956317256500.json | F04_EN_detailed__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r05_1797377790532631300.json | F04_EN_detailed__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r06_1797377594172448600.json | F04_EN_detailed__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r07_1797377930696376100.json | F04_EN_detailed__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r08_1797377978189633100.json | F04_EN_detailed__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r09_1797377889898823600.json | F04_EN_detailed__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r10_1797377868538894700.json | F04_EN_detailed__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r01_1797377407454951500.json | F04_EN_detailed__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r02_1797377923249168500.json | F04_EN_detailed__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r03_1797377713546821900.json | F04_EN_detailed__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r04_1797377813044739700.json | F04_EN_detailed__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r05_1797377875930969700.json | F04_EN_detailed__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r06_1797377507528309500.json | F04_EN_detailed__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r07_1797377704153144900.json | F04_EN_detailed__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r08_1797377862859236000.json | F04_EN_detailed__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r09_1797377879818634800.json | F04_EN_detailed__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r10_1797377537224563000.json | F04_EN_detailed__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F10_EN_concise__greedy_48_1797377374214777900.json | F10_EN_concise__greedy_48 | completed | cuda | ND |
| F10_EN_concise__greedy_96_1797377351479794800.json | F10_EN_concise__greedy_96 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r01_1797377430846900600.json | F10_EN_concise__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r02_1797378002094902100.json | F10_EN_concise__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r03_1797377761687568100.json | F10_EN_concise__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r04_1797377766998291600.json | F10_EN_concise__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r05_1797377872057280400.json | F10_EN_concise__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r06_1797377896645613700.json | F10_EN_concise__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r07_1797377899709764500.json | F10_EN_concise__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r08_1797377557075978500.json | F10_EN_concise__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r09_1797377843170784100.json | F10_EN_concise__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r10_1797377621106469400.json | F10_EN_concise__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r01_1797377416116319000.json | F10_EN_concise__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r02_1797377696597191100.json | F10_EN_concise__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r03_1797377512386169400.json | F10_EN_concise__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r04_1797377755731685100.json | F10_EN_concise__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r05_1797377481089573800.json | F10_EN_concise__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r06_1797377513910858400.json | F10_EN_concise__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r07_1797377538013987400.json | F10_EN_concise__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r08_1797377586515686600.json | F10_EN_concise__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r09_1797377709374229700.json | F10_EN_concise__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r10_1797377955364618100.json | F10_EN_concise__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r01_1797377411926113500.json | F10_EN_concise__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r02_1797377781644498800.json | F10_EN_concise__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r03_1797377678954288200.json | F10_EN_concise__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r04_1797378010586117500.json | F10_EN_concise__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r05_1797377680692388300.json | F10_EN_concise__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r06_1797377638881314300.json | F10_EN_concise__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r07_1797377556449879900.json | F10_EN_concise__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r08_1797377731344365800.json | F10_EN_concise__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r09_1797377466681002900.json | F10_EN_concise__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r10_1797377778568589300.json | F10_EN_concise__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r01_1797377392283815100.json | F10_EN_concise__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r02_1797377542933466700.json | F10_EN_concise__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r03_1797377800241683100.json | F10_EN_concise__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r04_1797377506710330000.json | F10_EN_concise__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r05_1797377502520103000.json | F10_EN_concise__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r06_1797377924419834700.json | F10_EN_concise__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r07_1797377589648898700.json | F10_EN_concise__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r08_1797377764215739900.json | F10_EN_concise__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r09_1797377684342970100.json | F10_EN_concise__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r10_1797377829283811200.json | F10_EN_concise__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F10_EN_detailed__greedy_48_1797377373860134900.json | F10_EN_detailed__greedy_48 | completed | cuda | ND |
| F10_EN_detailed__greedy_96_1797377353034021300.json | F10_EN_detailed__greedy_96 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r01_1797377426009351600.json | F10_EN_detailed__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r02_1797377974249244200.json | F10_EN_detailed__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r03_1797377984131226700.json | F10_EN_detailed__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r04_1797377535887830600.json | F10_EN_detailed__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r05_1797377709239318600.json | F10_EN_detailed__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r06_1797377892754841400.json | F10_EN_detailed__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r07_1797377951191479700.json | F10_EN_detailed__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r08_1797377809195450200.json | F10_EN_detailed__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r09_1797377531570144700.json | F10_EN_detailed__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r10_1797377463997460200.json | F10_EN_detailed__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r01_1797377392041667900.json | F10_EN_detailed__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r02_1797377724119816100.json | F10_EN_detailed__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r03_1797377563442722200.json | F10_EN_detailed__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r04_1797377563564784000.json | F10_EN_detailed__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r05_1797377852706432400.json | F10_EN_detailed__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r06_1797377714569456000.json | F10_EN_detailed__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r07_1797377675802605300.json | F10_EN_detailed__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r08_1797377859715850100.json | F10_EN_detailed__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r09_1797377625449884100.json | F10_EN_detailed__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r10_1797377704970211600.json | F10_EN_detailed__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r01_1797377430253410000.json | F10_EN_detailed__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r02_1797377903826286900.json | F10_EN_detailed__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r03_1797377625576475000.json | F10_EN_detailed__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r04_1797377934913121900.json | F10_EN_detailed__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r05_1797377979953135900.json | F10_EN_detailed__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r06_1797377508331943600.json | F10_EN_detailed__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r07_1797377778424545400.json | F10_EN_detailed__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r08_1797377676670695800.json | F10_EN_detailed__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r09_1797377704831624900.json | F10_EN_detailed__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r10_1797377901790789100.json | F10_EN_detailed__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r01_1797377392162719200.json | F10_EN_detailed__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r02_1797377853222947200.json | F10_EN_detailed__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r03_1797377884328858000.json | F10_EN_detailed__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r04_1797377845639070900.json | F10_EN_detailed__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r05_1797377755064058100.json | F10_EN_detailed__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r06_1797377643633435400.json | F10_EN_detailed__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r07_1797377901938394500.json | F10_EN_detailed__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r08_1797377696477147000.json | F10_EN_detailed__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r09_1797377978057094600.json | F10_EN_detailed__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r10_1797377852578592200.json | F10_EN_detailed__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F12_EN_concise__greedy_48_1797377354318164400.json | F12_EN_concise__greedy_48 | completed | cuda | ND |
| F12_EN_concise__greedy_96_1797377376545679400.json | F12_EN_concise__greedy_96 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r01_1797377433980704300.json | F12_EN_concise__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r02_1797377919369346600.json | F12_EN_concise__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r03_1797377482296008500.json | F12_EN_concise__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r04_1797377876639453900.json | F12_EN_concise__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r05_1797377590166499400.json | F12_EN_concise__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r06_1797377823190677700.json | F12_EN_concise__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r07_1797377581259078900.json | F12_EN_concise__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r08_1797377472500628600.json | F12_EN_concise__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r09_1797377475617507300.json | F12_EN_concise__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r10_1797377523994596900.json | F12_EN_concise__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r01_1797377398893888600.json | F12_EN_concise__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r02_1797377635645266900.json | F12_EN_concise__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r03_1797377869341335300.json | F12_EN_concise__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r04_1797377527990749200.json | F12_EN_concise__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r05_1797377940917097700.json | F12_EN_concise__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r06_1797377486407645400.json | F12_EN_concise__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r07_1797377464130094200.json | F12_EN_concise__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r08_1797377545489776900.json | F12_EN_concise__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r09_1797377787806222800.json | F12_EN_concise__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r10_1797378004773836100.json | F12_EN_concise__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r01_1797377418424051100.json | F12_EN_concise__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r02_1797377632803261100.json | F12_EN_concise__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r03_1797377626728193500.json | F12_EN_concise__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r04_1797377750495514700.json | F12_EN_concise__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r05_1797377639937204800.json | F12_EN_concise__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r06_1797377577406066500.json | F12_EN_concise__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r07_1797377984425020400.json | F12_EN_concise__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r08_1797377960760169600.json | F12_EN_concise__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r09_1797377734709126200.json | F12_EN_concise__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r10_1797377532878464600.json | F12_EN_concise__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r01_1797377404876141700.json | F12_EN_concise__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r02_1797377795793779900.json | F12_EN_concise__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r03_1797377705850124300.json | F12_EN_concise__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r04_1797377738944854400.json | F12_EN_concise__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r05_1797377700175323600.json | F12_EN_concise__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r06_1797377974390379500.json | F12_EN_concise__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r07_1797377660230389700.json | F12_EN_concise__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r08_1797377724238351200.json | F12_EN_concise__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r09_1797377792424866100.json | F12_EN_concise__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r10_1797377672992765000.json | F12_EN_concise__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F12_EN_detailed__greedy_48_1797377350679127500.json | F12_EN_detailed__greedy_48 | completed | cuda | ND |
| F12_EN_detailed__greedy_96_1797377366057080300.json | F12_EN_detailed__greedy_96 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r01_1797377394415637800.json | F12_EN_detailed__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r02_1797377485531357800.json | F12_EN_detailed__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r03_1797377935054880600.json | F12_EN_detailed__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r04_1797377970548665100.json | F12_EN_detailed__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r05_1797377982888883600.json | F12_EN_detailed__t0.3_p0.8_k0_r05 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r06_1797377902904810300.json | F12_EN_detailed__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r07_1797377655380656100.json | F12_EN_detailed__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r08_1797377883475100600.json | F12_EN_detailed__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r09_1797377702692924600.json | F12_EN_detailed__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r10_1797377904827675200.json | F12_EN_detailed__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r01_1797377391321032000.json | F12_EN_detailed__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r02_1797377943631524200.json | F12_EN_detailed__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r03_1797377580541141400.json | F12_EN_detailed__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r04_1797377676942851000.json | F12_EN_detailed__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r05_1797377513185627800.json | F12_EN_detailed__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r06_1797378001676127400.json | F12_EN_detailed__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r07_1797377585745011000.json | F12_EN_detailed__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r08_1797377601159004700.json | F12_EN_detailed__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r09_1797377530542563900.json | F12_EN_detailed__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r10_1797377600425772700.json | F12_EN_detailed__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r01_1797377414842114200.json | F12_EN_detailed__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r02_1797377717485029300.json | F12_EN_detailed__t0.9_p0.8_k0_r02 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r03_1797377922408508300.json | F12_EN_detailed__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r04_1797377542119947600.json | F12_EN_detailed__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r05_1797377505122222500.json | F12_EN_detailed__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r06_1797377932395081300.json | F12_EN_detailed__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r07_1797377723675616200.json | F12_EN_detailed__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r08_1797377905688612100.json | F12_EN_detailed__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r09_1797377934071739500.json | F12_EN_detailed__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r10_1797377540024670500.json | F12_EN_detailed__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r01_1797377436874621500.json | F12_EN_detailed__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r02_1797377610564174900.json | F12_EN_detailed__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r03_1797377965467000300.json | F12_EN_detailed__t0.9_p1.0_k0_r03 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r04_1797377563683584800.json | F12_EN_detailed__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r05_1797377815336711300.json | F12_EN_detailed__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r06_1797377929830400200.json | F12_EN_detailed__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r07_1797377834239428500.json | F12_EN_detailed__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r08_1797377672614180000.json | F12_EN_detailed__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r09_1797377690475761200.json | F12_EN_detailed__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r10_1797377574585997100.json | F12_EN_detailed__t0.9_p1.0_k0_r10 | completed | cuda | ND |

| arquivo | bytes | sha256 |
| --- | --- | --- |
| ADENDO_ANALISE_ESTATISTICA.md | 5326 | 93dfece97e317324ba24489cf42259a9354a75e539113e139a8459529db9b375 |
| analysis/auc.csv | 1059 | f483739c5b1a1c2729516e2360e8259056fe039665543377c2f2c9ad0be7ffff |
| analysis/cap.csv | 1173 | c9023fe58afe9675fc4593b0042bb3c7b6f3a8354fb6682b175ac62a635cf067 |
| analysis/cells.csv | 14887 | ca8822171a652ea284e7462d88daa3a816b07d84f3954f2664fd63711a81cd65 |
| analysis/fac_by_family.csv | 15710 | 1a9586e37ca6899046847013fa78dddcbbb285e7558cbb76ff2804e43c3b6715 |
| analysis/fac_macro.csv | 5376 | 6d6552f984a851ee7f641c66b8e7437799985524fb00347a76bd7de7801bc5fe |
| analysis/generations.csv | 437302 | 7873db3729e26ad3cd1e0276b88ec31199aad7c9a49a7320284b37f29da42ff0 |
| analysis/historical_auc.csv | 307 | 183424c6c7dc5edfd14eb6c91133db31b4648ffc24e48fd89e799abe149d7e0b |
| analysis/historical_cap.csv | 719 | 42d0a463636ebccbdceabdcfe95a05ffa0ca8a5cf71af7bf685655509d8f2e85 |
| analysis/historical_cells.csv | 3144 | 69bfce0c5cf86ab693f333858b7ef3879588313bc5e8f1c134df9956df0d4cb3 |
| analysis/historical_effects.csv | 1950 | 5678ced86df9ee59696b04ac9f9c34a88868d7de81f0e3e7ad43f62322d875a2 |
| analysis/historical_static.csv | 194422 | 512dfe59fc26f70de05f0d43eb69e700ee00c6160856ac4c20b3104a06e43f74 |
| analysis/historical_treatments.csv | 1802 | d9a743230541d23e7cb5b0758c43934b47cf90e5d18b291259cd53c08d934228 |
| analysis/integrity_checks.csv | 3179 | a4be97ca316e02f9c4aa7f9a24b94894c50515e2ca5d7e4b7a812108e35b5ccc |
| analysis/lofo.csv | 5028 | 56c49085bd4f1e1f96b232cef2be84fbea96ebb9a9539e809bb09013fd1808a3 |
| analysis/nd.csv | 505 | 57fe032887556082b410284ad652d384e70ec02456aa1f0b52c070aac0660e9f |
| analysis/pareto.csv | 2215 | 7fe13e363b497d2fa6a2c5f8c02e89fbae1a967a23f4e93d8974faae940dd5bd |
| analysis/pareto_all.csv | 14733 | 5d93fc1c63cbc641e40d43fac629c4197c8ea208f07c5a4c37c93eb96ff6ef16 |
| analysis/pareto_summary.csv | 592 | 2219d176abfcc951d8cc16b016196daa7fcb8655844ed2c99a2679c4fb083cb0 |
| analysis/pos_sum.csv | 24982 | 098f0729ef99df21f121f38deb09182a7c6bf11c92e1d25c33a05499313ef398 |
| analysis/positions.csv | 5658193 | 208cbdcc8f16cb8ac8cce15c2981e7e1189b94181124b37ab444625eb21baf04 |
| analysis/stats/in_factorial.csv | 27914 | 15968b48b3ef42cdb67fd171cea75f8b648010982d6022d3397c8a693af46924 |
| analysis/stats/in_normalized_success_pp_style.csv | 259 | 818da5f48e10c3cef5c02b392e42705f5fc7d18468ad6e45c1333f5bbbd3dafd |
| analysis/stats/in_normalized_success_pp_temperature.csv | 210 | e4036ad172529921481f6e4ac63171a56307dc68b52db0cd65e75c2317876a17 |
| analysis/stats/in_normalized_success_pp_top_p.csv | 204 | 3c34eda407b0197017ef2a3a0b47184e06c8a7a01f3f12943f5a1589fdfafad6 |
| analysis/stats/in_output_tokens_style.csv | 258 | 3dff8d33753a64c5fe0d812288dc5fb16890ee8b861a3f51b331295716bbc4b7 |
| analysis/stats/in_output_tokens_temperature.csv | 215 | c2fa26af1d8ec0c77ea0c4cc66d1dba2001f51d5cd4d59f5587aa44973cce655 |
| analysis/stats/in_output_tokens_top_p.csv | 208 | 1a523ad28b7ce68b4eee696522ac997715e3afe15570d16d053e729c8ea6cd7e |
| analysis/stats/in_success_pp_style.csv | 244 | 2ca8a8947389fbf27705212d1458325e047c91615c0d58aac86296e34f1c46c7 |
| analysis/stats/in_success_pp_temperature.csv | 196 | 3831484a357ecc427a12633a9845514135370b37e29c3807d1a312ceb14a94ed |
| analysis/stats/in_success_pp_top_p.csv | 190 | 7ed3825c8a0a98954c1c677e1b10d4e65f25ec331738f3add313bda0d42b905d |
| analysis/stats/in_total_tokens_style.csv | 260 | 0b06745ad17ce2e612d9beb7ea97ca71b0df2e2a3ff504efb61caa319be71f2e |
| analysis/stats/in_total_tokens_temperature.csv | 214 | 0ddba10c7b04aba8b8a266de760d9128c68ffec5fadbcaaf33d954247728a543 |
| analysis/stats/in_total_tokens_top_p.csv | 207 | b689a248bbe6270e93f64d17506b3deb60bf70aa336595b929cf33783e0dab99 |
| analysis/stats/in_truncated_pp_style.csv | 246 | 92af9d8689f91a2b38a91ef1a5a4ef1266513f089501544375c97a6124e16c33 |
| analysis/stats/in_truncated_pp_temperature.csv | 200 | f02b1ae0ac382cc04c362c9716dfcaa7b23d83dfa2b8d6199492fae569d0d2d3 |
| analysis/stats/in_truncated_pp_top_p.csv | 194 | 6fefef9ebcee32b49d565003ce5b8ee557b91c976e7cc23bad31ef71b2be8778 |
| analysis/stats/passo02_fatorial_total_tokens.json | 2778 | 10e1d76177574b7840903b43faf85bddbf75dd32ffabc944c32a43e0faf53e94 |
| analysis/stats/passo02_fatorial_total_tokens.md | 2771 | e5382e215a65f8031af9545f25118a961cf58b96dda8e6e970b111d8b47514e9 |
| analysis/stats/passo02_normalized_success_pp_style.json | 962 | 8f2b999861ac253b5b2ab1f5e3533816630b215fbe67620836abc59f4bd8139f |
| analysis/stats/passo02_normalized_success_pp_style.md | 1248 | 4a0d03e15e4697a78cfd5685a7865ee6f2ba8eb2164d9f2aec5b9e4dbd0a5f8c |
| analysis/stats/passo02_normalized_success_pp_temperature.json | 701 | d4dbcff88e41ce137a4edaa6b104ee2e1e64c61e89d870b39c4eb0a2110dcdb1 |
| analysis/stats/passo02_normalized_success_pp_temperature.md | 1085 | 77ea1ceda75a35a9a8b9ec7b033f13257b5a7a8eb8b65fb080c11ab78355836c |
| analysis/stats/passo02_normalized_success_pp_top_p.json | 707 | 50fdf7f18e1e0cd570238bd31c6947e9eac889598cf1def9ecd22461e32c7512 |
| analysis/stats/passo02_normalized_success_pp_top_p.md | 1073 | 5fdbb4ebd0112f0c941d285dc9c24cf0a401d80b78a3d63d8ac8e12348739fb4 |
| analysis/stats/passo02_output_tokens_style.json | 708 | aeb5dea4073281ca04aaac5e3877e91c921eb09052bc2fb91be38cdd2a825c19 |
| analysis/stats/passo02_output_tokens_style.md | 1074 | 8799c28c1ad8b0076863aa87f2a15519da1632e0604ff8800901587a7d1e80f0 |
| analysis/stats/passo02_output_tokens_temperature.json | 704 | 8f3385595bdf2b8a028333abf1fb139016a648bb75dfeb776897b74628b14c65 |
| analysis/stats/passo02_output_tokens_temperature.md | 1069 | 626ab057df186e20f442fa95c76520fe0f9729c61c37a705f8f2c9ab702e44f2 |
| analysis/stats/passo02_output_tokens_top_p.json | 702 | bb659c50f9384d1f4a426096a1e7af7681db2f801293fa29b445c14397d921cd |
| analysis/stats/passo02_output_tokens_top_p.md | 1069 | 8b24c26820a76e11b182bf2c547c9477bdf916423d1cf93832b56fcafd35b24b |
| analysis/stats/passo02_success_pp_style.json | 952 | 6c97c4ce4cdbb4872750e9327d597cff3addebf5656917bec921f0f148ae4f3b |
| analysis/stats/passo02_success_pp_style.md | 1235 | b68d1738c6f4a843ee08255befb49c92fc7cc6c2dfa24fa9026dd1df48669d44 |
| analysis/stats/passo02_success_pp_temperature.json | 950 | 6bcf88a1874986e7ead732b2753d62c39e9cecd83a4f9221d26c9ff8bf5d7a67 |
| analysis/stats/passo02_success_pp_temperature.md | 1234 | 0ef0c549d4cfd0572b700d5399a7cac569ac5b8b9e8deda53dce05ad30c5f7c5 |
| analysis/stats/passo02_success_pp_top_p.json | 684 | 64bf461a0c7a11bb8c2ee26ebcf1a25fac37fe71a8c636d76c0024bedc795621 |
| analysis/stats/passo02_success_pp_top_p.md | 1065 | dd235c73a5a162a974438f5e592974e6ddc0ca7c660732839664af2dcc3ec483 |
| analysis/stats/passo02_total_tokens_style.json | 709 | 37e4dc7b19458bb4ba7b8d25494e004824e1ba8c1b40f4d8e0d398dddca2201c |
| analysis/stats/passo02_total_tokens_style.md | 1079 | 1f0a9c115d73972753983328aca0d0a2d88e1cd894650193e266b1aa414c1293 |
| analysis/stats/passo02_total_tokens_temperature.json | 704 | 8fdce925acb6027a857a78af293e200fe22d729ddf3e2169d6070340aaf1c72c |
| analysis/stats/passo02_total_tokens_temperature.md | 1068 | c87bd565423ed8d3f1041a5ada73c4ec59145cc3831ae4ae40fb40c0c18b3961 |
| analysis/stats/passo02_total_tokens_top_p.json | 701 | 6740fb6efa6cde9ae065d2c0fd1846c82093c8991d837de0bebbb865304842af |
| analysis/stats/passo02_total_tokens_top_p.md | 1069 | 58c4c7f2f3481af020d1cf1d301f3eae11415aeb8768a8de220b0774c5b92050 |
| analysis/stats/passo02_truncated_pp_style.json | 952 | d87bc35b9c7a391ebb5896ea8d9375a13725b6060298177f01618a14dc33b746 |
| analysis/stats/passo02_truncated_pp_style.md | 1232 | 047b428bfe4a1ef89cd889481de21d8b139067148aa72075db260084ea5bf673 |
| analysis/stats/passo02_truncated_pp_temperature.json | 704 | 9833f1c707fedf9fe3f5bec8e15eaea3611ebb85a8e0db262cec021b9b33264e |
| analysis/stats/passo02_truncated_pp_temperature.md | 1070 | 3e54f479cceefe7623c9337b1098e66e0926277f44b3ff5ad4dd0281f6d6c4c0 |
| analysis/stats/passo02_truncated_pp_top_p.json | 701 | 6b7b3b749aeb4cbd4d5c965193217f3db09cee97360ec11e2473167735ce5e20 |
| analysis/stats/passo02_truncated_pp_top_p.md | 1070 | f5111cf45704c5909238c67e7014ccc980ea719c7353702e18fe62bf190080ed |
| analysis/stats/reproducibility_between_campaigns.csv | 7178 | f8fd6314c43079f7505a31c46f7ccc712b34b168aabd8f6ba7ebb1761990c89c |
| analysis/task_assoc.csv | 1235 | a6efd113cc5b12e8bdc21c6d3f2b40be63126d23abfd2a779138460651b00ed2 |
| analysis/task_assoc_sp.csv | 516 | 5031ea3b01ff538aad00decd3355dfff6f7fc5dafcbac4f4d25f49abe164c307 |
| analysis/treat.csv | 3745 | 06582b53704a388a850db3aff1d06b2c178afa6ec9c52dec817527ebef86be36 |
| attempts/DOE_F07_EN_concise_digits__greedy_48_1797377351365043000.json | 416 | 45d9c0562611635dddc079ecb4914cb279819158cbf8a9a70c80a50d8b7edcea |
| attempts/DOE_F07_EN_concise_digits__greedy_96_1797377362159967000.json | 422 | bc1f1e4eb31433d3bcc922418ebb82ab21d2309c2891314044e2eb1ec5e976ea |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01_1797377430709848100.json | 413 | 5a2c1754003bc38f6a67d4edfa3aafec9db2e83213f2ec6b568a2e7506a3ac15 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r02_1797377809332988000.json | 415 | 5be3c29bc0ddc5561e08c403750f7e09cd52583e4336462b99ba858b7d6e13f2 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r03_1797377904087509700.json | 415 | a94e5ff6f04371571758ec537256678199e601752f1b44395f8548973b5a4e22 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r04_1797377676804278100.json | 415 | ada22ccbf77dc65ef8280881cbeab05d8b857284f67c27bdd40eb8737172808c |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r05_1797377984275421600.json | 415 | eae500f49d81e66aefa274c130154d9b5f6959a82e419b31de5e3a02daa344a9 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r06_1797377853077860500.json | 414 | 979f17a8b471d21bb4b5b7e0bf7ac0797e1ceb3f789babb883c7d6bb2e3a9d3c |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r07_1797377883330516500.json | 415 | dae4829fdbb62bc8c455d4f398361a04084a08965c77d9ee84dcb8158a991dd1 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r08_1797377638742734800.json | 415 | 608533bb28c9a7038d597714019baf4a17d7fc66c5dabe6a950ab7258e408ea4 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r09_1797377693750358300.json | 415 | fd64790c309360838cf4bfd91485636ab2e61e3521e6ccd7a82ec9e9f8c24b19 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r10_1797377879674151500.json | 416 | 78c2b5fe7b2a76026af414c172e04c828c897f9dbd8c15f9351e4cb5ea935785 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01_1797377417159343100.json | 412 | 1b02bb9f5ba6f3fb8c8dd55998bb87d4ae7ec35b9582b59936ba03593b32becd |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02_1797377535768253500.json | 414 | 9b490e4e9e781603d81fe18f894637d80d3cd4b215629220fc1f42ac7e334e74 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r03_1797378001547415700.json | 415 | 07ec5c8623eb17ee625c1d473be25e1c3e5e409558900462c85c9def20ed60d6 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r04_1797377687114508800.json | 415 | 8142e55df36a687c93d941bdb6efc2420aa0cf0ae180f95df1aca47ca4771310 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r05_1797377778300482200.json | 415 | b6f91645e002289472e3eb578b9b4bbe1610981cb97cbb57b55e8e137bfab0ed |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r06_1797377816214353100.json | 415 | 7abd34447682836b17654cef6b901c22dab7a410d8f01177505126d0b3e5593d |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r07_1797377763791453100.json | 415 | 59a3737fa30a6c486c21257b156eb8efe471822f4fa27f88c24ad2770e14ab88 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r08_1797377814518952200.json | 415 | 06cb4ae9c722da809921cccd813e8001b0ef66329769a1b03e86d2d690bcf5ea |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r09_1797377795128252600.json | 413 | f72321a0d19353153414ad790015d5f39548c9ca39bf06bef0c3cdce4b009503 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r10_1797377852451528800.json | 416 | 7bebf64ffe9e206df60b078cd302fcad9c42d57d53f8301fa568265c59c98253 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01_1797377395422247200.json | 414 | 01722be43e9c8b56074aca1044572f666e4756ed5927814414b10ca76c7dc205 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r02_1797377626593855800.json | 414 | 52410d3a4ff2458f0447f3ebe10cf3cccb175a1f73d6cfea54a1436bd40cbbeb |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r03_1797377991520682200.json | 415 | 332dc5f7b0b46ac500fe5e68abde5c807e5c8d3576648fa8fa6021301ccb903d |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r04_1797377812768283800.json | 415 | f91a1c5e7ffca41ec7261e0626fc9c156532edeb40f7c7b817f5ac78dd16d4a7 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r05_1797377662753088800.json | 415 | 3d44de0972b0e01ab91feb6ee5155ee14efd8eac5bb5a011a7a4b7109609fd6f |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r06_1797377951335693500.json | 415 | ad9dea8eea6931323d44999aa82b8044b428a34cd7efdfdeed7c04c77e4b28d2 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07_1797377537880403500.json | 415 | 57d1e5bf9ac1febddf7cccdabac21dd5e50c82c66f4898f322cf6bc27bf601f7 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r08_1797377663327560800.json | 415 | 881a9f55b48d13278277978f7be7a181fc462bd7e27cb0ed229400916fc885ab |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r09_1797377764065560400.json | 415 | 0d62afea9dee17cfc845125ada59cfa0f792f3c38e60633b8bea4dc87fdb0777 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r10_1797377737853267100.json | 416 | 559d49d9002140475d0e1e1bc8a427c71ae11cbb3b274c8f4cb1e9785f103403 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01_1797377395292615400.json | 414 | d6d7b57011aad1bb6cfb5ea627a0489a8ddc0dff5a5503d9cc2cc183769f71f6 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r02_1797377602772920300.json | 415 | 3c5922ad6140099dd13bcfe205443ce0f7172d85996c00d35073090c80ec40e7 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r03_1797377726887804400.json | 415 | c0d6be0ddd04d760524d0d63b4dd77dedfe9d3f13d21fc537330f6189e758d34 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r04_1797377639810678900.json | 415 | 144ada6b6830bdfbe481a0a54c4eaeea701a1ea4c4d316326458ab8524e96294 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05_1797377553457563600.json | 415 | 3c985095819bb1ebdc4b59cc9566bb916cc429d165af46e95f86fc8b1f1b94d5 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r06_1797377903964395800.json | 415 | 3a937df80787dbab59d3b2c614b5050b052d8d6bf0a18083a399fe69c898bd3a |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07_1797377537107033500.json | 415 | 0f9e46e4473c8baf3a92acc5daf6169d4a58260d7ac2861b3524579ce580a63f |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08_1797377502398057400.json | 414 | 1b6f0566660daf14a130d0d2c0ae64eacbc8479f860dfbd96ac234b2382d6ab8 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r09_1797377831399361800.json | 414 | 03670b0907e9f4a6c378810548ceabe0cea9c3d97c9ced1aa92af8f662d10222 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r10_1797377935899453100.json | 415 | a604e0e646ce0687fa5f4800df158dbfa87259bd9c479613312c11a1ca607515 |
| attempts/DOE_F07_EN_detailed_digits__greedy_48_1797377366741033100.json | 419 | 4bd02aea0689ffc6081429d6b799c4207820f6cce5e21440607f3ea02264be70 |
| attempts/DOE_F07_EN_detailed_digits__greedy_96_1797377369186799100.json | 425 | 1941dcd7fb164554a02471a84f84aa348e2496b4ba8163e0565c998c189cb280 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01_1797377426151933200.json | 417 | 5b0d1adb3296979bd9d50d5969b830b067c13d3f59938c918325d896cef27cf6 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r02_1797377666793599500.json | 418 | 9ed1d0d2966b9849096bc393a2a13f7ceb7c372e0cacdc0432871df7287d7a33 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r03_1797377571132413200.json | 418 | 79406ceb326e379b247bd8a7d07c69259012a2c137230aa78ad1759bccd295b0 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04_1797377469612850500.json | 417 | 802af1d0d3b416e9a8d038ee731c3681a19645307c3d1432cd395c9472d9eda5 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r05_1797377948118738100.json | 417 | 8d0eb1d5d26a659f16b496161e3940b62b3c964cee1dab111057ff42aab02408 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06_1797377459674220700.json | 418 | a52b41d174b606ba4608c734f6b40d9cd72e53a648adeb92e1cb801219815e2d |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r07_1797377615654727900.json | 418 | 82a362600f9f7605bdf011effa4f77a947b61ebd2b92afc8ea5ea2c82bcda17c |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r08_1797377647856317800.json | 418 | 2780a730e7d281cf3dff57f13c2305c396e14611a727613372596b1710058042 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r09_1797377758520089900.json | 417 | 3852e6a6e7c85eb48d4d0916761dab744d259ed14732d02f838c2b4fc07848c5 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r10_1797377826215755900.json | 419 | 19e50696f95077954eb34a864b1cbe2e7cd1dd8f311fcfaf20d64b0ea7bf6861 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01_1797377401467948000.json | 416 | dce2e961cd5eaea5f79de9fc1b5782db227cbafc5c6965c9cf95b08cf6913498 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r02_1797377911231300100.json | 418 | 3a40dd2daf9c3ece60321dd7459a70edae55adde7947aff0e91b0622ef44192d |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r03_1797377613107951400.json | 417 | e6cdccdd6967dbb771fda46766548378f90fe65a5a46f0102b5e381548b3ad44 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r04_1797377597578929500.json | 417 | 4f5e155e9c99ca8a68bb4f8e8a956c429341760c16e2b3817c64a41625f5d15b |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r05_1797377864940402800.json | 418 | 648815f2af7174e1c139399de36595f5b7edd16aebed20208fe0364399ae13ac |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r06_1797377714941677800.json | 418 | d5f03695bd61ffad354c8f3b20e3d02fa69e467c798d41732c6856d296893839 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r07_1797377913968970500.json | 417 | aa9962367e6aeee2cc28f4a4535b98b29a1efa8b3ffdab0a72db211308e19dd7 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r08_1797377803759431800.json | 418 | 76fdc196d2a2ce1dc09ef81d4225f94c6fdf189c0f0f928f5d8a3649cc57c4c4 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r09_1797377956189865000.json | 418 | 339ef160a9654abe76d41669c2617287641b5c2903c052e644e6ae097e8de492 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r10_1797377745666697400.json | 419 | 546bf9ffd2bb032363c03b8965b610362b2fffe1ff4a86e624027194e5a9650f |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01_1797377388465633100.json | 417 | 7737d09f7fe937ab437fa001e9f74a2d27ac97e32e7444864f4fe0b37559b229 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r02_1797377809729553800.json | 418 | de77b26ed76fba631d06833d493784fe81aa19a0c72d1f84b2c96c7129243b16 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r03_1797377849289553800.json | 418 | 9a1df6e43bf4def9a6e0d31b208773d3794bc09f66c4f424bba6929f31592a13 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r04_1797377821310081800.json | 416 | f9458b73aafcdf34b09a7c93ec0c04dd122b23f6f97901e67736a72179df7bc4 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r05_1797377812908690500.json | 417 | dab6f4536186aa1ad84670bd18105e4dcda2606dd5894b16e9e8408e1cce389e |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r06_1797377836942250400.json | 417 | 072ce98291dc67ca5c5f189bb785ca7c56c3642d25730d829b3ccb9764837bb9 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07_1797377520147766600.json | 418 | 0b8f1a45bf89051f8600e38fc1aacf530e3347a6972116f690de125983e231c0 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r08_1797377992254949600.json | 418 | e7a862d366a5ac7bac8c870bc2b19bbecda69047331d685c01bfa66c9a34e173 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r09_1797377907439073200.json | 418 | 506a2966fdc162f201277c376429cd25a1b13572bb2c7a11b05a1c11b9631bfd |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10_1797377454556334400.json | 419 | ed435ab37de5f0cbb43aba447805d58e7621b092f59b98b9d13a01d53e2e6e1c |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01_1797377408121180800.json | 417 | 0fb8017e83564900695f0b78e940e70647f8f75822078b07bf18c58af7b7d76d |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r02_1797377831525415100.json | 418 | 568aa0edb50a78aceb2982d75e95276519e34f6184e3a698e24f5621d517db1c |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r03_1797377587084833200.json | 417 | 2b8156dc153ccb0ae57453b632aaad19a8cf6c4fc6213cb721a4cb42737418f5 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r04_1797377791449180200.json | 418 | 5bbe561d182529bfdcbd10fb6b22c7cec656d214b402d35cd7c2cd7261239135 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r05_1797377927142840600.json | 418 | cf0ebd901cb34a912bc1754862a55f9ae5eb58eeb2e21181dbb5dfa125bd2462 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r06_1797377687901247000.json | 417 | 92720053a59039367e16340723bb7c0518d65e89b1947b903eebae0cdda7909b |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r07_1797377980094678100.json | 418 | 95249cf87ccab06d3024e7b30e9a3e54091403519b6329180f9a0474f9042d17 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r08_1797377998505882400.json | 418 | 550932bed798519c57daf74b2fcd44c676e21dc84f23bc06e9bd0d863fb705d2 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r09_1797377652710633600.json | 418 | 8032f0f153404e5f2e99c1dfc0d757bcacda22cc5be5966529b3e4d3605f5ae3 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r10_1797377852325955900.json | 419 | 76bcef5b1a8e1e65a2fcf03c73a84ba648906047f6e026eaeb524e5e3b5315c0 |
| attempts/DOE_F08_EN_concise_digits__greedy_48_1797377353785411800.json | 416 | 10a4e0a19023d4002456a4cc9a54d1229b04a8022b75b3205925b14a98e17f32 |
| attempts/DOE_F08_EN_concise_digits__greedy_96_1797377372965659200.json | 421 | ee004c0ca12204a0413eaf7c70a98c482c11096b9d09fded7cda4970cc00fc63 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01_1797377387453782800.json | 414 | adbbbd5ef37b75933ee7403beab2df937ddf9ba329642ce69a64cfccb8861ef4 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02_1797377523028026600.json | 415 | dd48704a6b5cc385814b95fad5b432f57da046e29c1bed868f5d60c162f7264c |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r03_1797377717923608900.json | 415 | 50e971f5f7a8872a3c32b0d67117a9fa306e03ad7591f5b5c561f9099811ad6b |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r04_1797377727006870100.json | 415 | 9da55a9e36523df7da678dacf274572fd464179c23206a380c412a3ae1914630 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r05_1797377944373572000.json | 415 | 7ce6927dc3b11ea28d6f687c55925ccaf76f0e2a7be8608d175f0537b7e0e86a |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r06_1797377853349474000.json | 415 | f6672700bbee3fe05dd5faf2ba93a7c8a9322dabb21f409802dfa0faeeaedc16 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r07_1797377606794547200.json | 415 | 7ea7301feb853e03c87165c4196366e8307f962e38f9cb67f5faccf05fa63688 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r08_1797377931486181900.json | 415 | fd88bd8b92eda3995850679ceb41c5f8928e4a76532bd74521b67cd18f42fa76 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r09_1797377771215689900.json | 415 | 3d3b0ae92675ce6718563c20dc6c9d0a5d6cc2f430142522ab238ecadadcd5bd |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r10_1797377593039661500.json | 415 | a89de5ae817dc337819fcc4ccc4cf11cd0be9a388a39e0787935b518770d484d |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01_1797377417831058900.json | 414 | b12b09062795054e198d90ede4c204e28d5d2c24af16fcabae1cf3eebed69b45 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r02_1797377693891413700.json | 414 | f28fa9b515b826bb7df98041c0c920a0ee951e908dc778b48b7435917dca3480 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r03_1797377983815159800.json | 415 | 6c0be52ae598de0548a8fa6bf538e67543f8c47d125a0af05ca210a06f3e8cec |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r04_1797377574033192800.json | 414 | af459cf8b11cfb639fc199597dde75311d837e0a0655782615b35c70cbb5cc53 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r05_1797377904230560700.json | 415 | 4825b1d1b81c17e33a0e945256de4822e1fd058df216fafd8da861b5f92903dd |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r06_1797377754442041400.json | 415 | f8694c365c6fb9bc5bfff1a2123dcd4e3cc361f3844aa0ef11b1b958d3200a74 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r07_1797377967194472700.json | 413 | d012ccb97ee1eb1f464e648b36911d64694b86a08760e391dda4c630df4fe9e9 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r08_1797377991662720600.json | 415 | 47afdfad97f96c84191119b749d0f326c73a1bd1736e5af7d90875da75eb1858 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r09_1797377845769891500.json | 415 | a9336a2fb0780c9ad2c0be7369e71181c74bab4b895e783046eb2c8f4e7df545 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r10_1797377697609107600.json | 415 | 3d1ecd29c8219ce9eec79420f8bd403ac382a0bd3e3bedeb9f14b4b0e9326ccd |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01_1797377429090902600.json | 414 | c4d3a48c61e042a64e4f7ed5f3df0132315ab147aef3ff51c4e7564655dfd1b3 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r02_1797377563123020800.json | 415 | 91686facab7f6136aec9d5a9bdbc0655abd9dfc1ef7f00697f09800bf5b3021e |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r03_1797377624836039400.json | 414 | 530e2c61ae8e84ba7f3ea829c30657ac39bb438ff0a96e3a5149e2e792fd9321 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r04_1797377656643308000.json | 415 | 7223fb1a7b91f120c562e252058713c37d7c2f22edd2494fe18c6b5a39977f3d |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05_1797377527605948600.json | 415 | b119b880b1f49f4fa97aef4e5ef1fa9df280e1b4009966e5d243cfd89822a920 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r06_1797377748512915700.json | 415 | 89478139519b0ccc081b1c7e52e35ecd6c25195eb56a8b388c2cdc31d233e6dd |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r07_1797377584561838700.json | 415 | b53326cbb8630861f2b1f5686fefc9d933549626e256438032145a1a076fb5b9 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r08_1797377819405826000.json | 415 | 593bfe75e97f289a2b86777e80c60ad1bd1bd718205815cc8d2376cd440dba2f |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09_1797377523661443300.json | 414 | 98d108216f2578b871a6565d0673db9a213bde005a4e00a2c705f5a2e2bb3e85 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10_1797377531257460000.json | 415 | 896f8515a7c7fe8b4bed107afe61c472a2e40517573ba832ec2705357358456d |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01_1797377393375318300.json | 413 | 6ee129af60a88906bd42a5513ce1c8ca48f7acc832f2cce2c6663c3ecac9e3f3 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r02_1797377755192166200.json | 415 | d0c4835e145e6c123fe5525fd0bdd3ad5d0130d43c0cad03685e0cd81286bd0a |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r03_1797377728664409100.json | 415 | 924887e0868286233338841005e761aa332c16fa47d53aab2f47d168c552094e |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04_1797377553575135900.json | 415 | 3261c607816d1ca84c9fc2ecb53866174646f616af6816f857c0887348c12fa3 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r05_1797377685948531100.json | 414 | fba46b73a6f443640814ce3fa2bc2687476876d079a6e362b77cbb6f50ac58a9 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r06_1797377651642255500.json | 413 | 5fb3d7be3217af7f355084bbfac1da5bfc09388696a030024ffd9b5f5e06e138 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r07_1797377845518513500.json | 415 | d6ebe6404cc21f88ed40542fcd5733029ffdc632bc5b9c2e21c1e0a04b18b31e |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r08_1797377675515087100.json | 415 | d390999072c2682212086619f45c93825b36dd65ca9fcd71542f5f81c43665e9 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09_1797377519795015400.json | 415 | a7831cd875bc48155bb6a08affaa9212cee9e89b36975d96b1399efcbc203f95 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r10_1797377594940534000.json | 416 | e64f203ebeb5d6ef3e30271957261318a4be1def1e798ba739b07f1eab3213c4 |
| attempts/DOE_F08_EN_detailed_digits__greedy_48_1797377356976506500.json | 419 | 81a318cc00a85a6d2fc2b3d335846f9232755a307224f223b2e02e19be839530 |
| attempts/DOE_F08_EN_detailed_digits__greedy_96_1797377373488403200.json | 425 | dda2d8693e09018c4873efd464c494287bbadcbdba3f2c36cc2bd5d7c9952058 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01_1797377430387518200.json | 417 | 04996f5089acd13b24b00503c3d4c5eca3a63d1bab68cbf56b3df398e6f22be7 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r02_1797377945040551900.json | 416 | e12ef351397338d645433c09278218976927d6c2061cb80e30674e7482cf002c |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r03_1797377656181358500.json | 418 | 51f66781a26be00a1910394494361e91edc06b82a77d2c62a41997ad7a41cb7f |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04_1797377531705940300.json | 418 | 89e8422d56b52e7384ea6d3042b508ecc463970ce0386fafb6188a24a04cc8f3 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r05_1797377923933624800.json | 418 | a1e0b53425a494aacfc50c76d1c43b02b38fb9dd45984727085f057185da594c |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r06_1797377784730717200.json | 418 | bd239a1dd776772c2613bb3c30237dd4ae1223c9f8231f6e7dea31fa6e15a207 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r07_1797377734260050800.json | 418 | 7b3982de7b97bf02abae8e1171c36abbcc669c80be8f4b922979721f22d0f6da |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r08_1797377644689486400.json | 418 | 090dfa2d64cda8624b2214aeac7aa37393792cc6bd63bbfe4f374801981c169f |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r09_1797377936949974000.json | 418 | ad1cf14fe0354abc60fc906f4350c6a83487ff98d34b4dde696fec2c1860dcc8 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r10_1797377703710434400.json | 419 | b82202c653a1c533200550c27cd82c5e39deead1f097e37f48cd7182f6de4d12 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01_1797377411628141600.json | 417 | 32bfec58d11671ea53136bc0a5bbce1317bea64bc81e4bd5137dea3bed951f5f |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r02_1797377721126838500.json | 418 | 1f537bc33ac2592bdd486e3869faa2a8377ffd57bfa96d3283b29455e6be25da |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r03_1797377860167774100.json | 417 | 627f041d1eaa180aea736ee576590c3555ebca94c3cded3baa644c4cae4fa4d6 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04_1797377485249546300.json | 417 | b00825d1cf4537f3ca738450588dd20fce53d8d78c3ecf0cffc29ff39412cfc0 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r05_1797377845152786700.json | 417 | 7bd97c177d329ad8e20a958fc63876c54327e24b9ae2a0f92b2f538dfe6611a8 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r06_1797377652828705400.json | 418 | 0853d6c45b490d88ca3292428812754b9706c37e655ae3dfe2c36e6e2e2e8a5c |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r07_1797377664234289000.json | 418 | f58cd926c89f8b3b4381e143a64091528371db4ef4717dc2bdd4c5d127ff3c4c |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r08_1797377618570490500.json | 418 | 5c9bfc150f74a3f026251cbe478676ca7c322472df17879c7c06dcd2a70d8bdd |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r09_1797377795495470600.json | 417 | a014e2882661e9aadab2bc9e15d18ffb46a2fe23ec4371e0fde43e1d7252cfd9 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r10_1797377718559465900.json | 419 | 4a636046df756f4d8ff8fd88957587a193e90c53a5c952c7bbcbd8f134fdaa8d |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01_1797377384277508200.json | 416 | fb21331f519d21a2f9c2ef7132e65fdc2907fd7af8c69b2cb58cf19b6200501a |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r02_1797377560249491500.json | 418 | a19dfa90cf1eae345ba7e10986909b20e72d98d386c97ae7d3dc8bb0b29f1f46 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03_1797377538890830700.json | 418 | 1d3c90fbce1bfe05ca743887dac6b1a832fd1379488413cac44972135341fdac |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r04_1797377749773174000.json | 417 | 6ccee3eedf855a965d35bfef93db59f621485671e44223fdb224c09c1df45950 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05_1797377550601395000.json | 418 | 4a53484ef3772aec75d505cf1da3cce44b40fcb64d0de6405eb6796856d489fa |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06_1797377536783317400.json | 417 | a5c11b56538e23bcf7d09b784be10b5f7a6987a235b5c541acecdd202fc7733c |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r07_1797377602896666900.json | 418 | 28011a7670c58638a1b9849a1ec6c80143bc1f9f5164560d2756f52b328b2640 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08_1797377498728722700.json | 417 | ed50c6c4caff773db1dfacbc575d0a4b69b8430ad392e1adb962ee472aa12a69 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r09_1797377744585253400.json | 418 | cefa6d1932e10109ff58cd8445813c6bf02356ca99746839248c54419a581fbe |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r10_1797377859837050900.json | 418 | b5af496358f301e39012c702a3a2dab87ce8c6a082ee3786a1000b1a16402124 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01_1797377396339279900.json | 416 | 19e5a20ba85261906ad3fb154ed7b5ceda78e3db5441c91e7773365ebc4ff806 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r02_1797377741786603900.json | 418 | c75ccf10dafd3860252dee694c458d006ff41129eff7723ade7171a2d1083c1a |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r03_1797377727873925800.json | 418 | 48f30baaac8f5735d2b8d1d151c3185bdd0d64fc0691faa6888fb5d0c42e3f2b |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r04_1797377957722565400.json | 418 | 5408e8d244f357a5f1e4e7dd4faa09807aef382df0d9b6787704b743600b0a53 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r05_1797377589770292000.json | 418 | 51e22ad52549794c8f3f99ad0c93e052f2781f9f7b99ef439b1f0af325530020 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r06_1797377768498731800.json | 418 | 3a80948755839a51cb8453829eb115ec5fafdb9307f42042c7e007480769510e |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r07_1797377657695259600.json | 417 | 49854279a8df95a2a82635a5b75cea9cbc7693f0480bdb4000874d05c23f7dcd |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r08_1797377863555916500.json | 418 | 66233362774c353e7c814a25aa934e22e63595c526d23965538e3848c9b585e1 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r09_1797377893147361500.json | 417 | 27acedd7c08db23c104deb5f567b3f10bc4294b3252515709b7ef830039595e5 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r10_1797377971472489700.json | 418 | 62182ea6196d732ed427366c16bd2724cf447607bd9342a7fbcdda1cf0e71874 |
| attempts/F01C_EN_concise__greedy_48_1797377362994627200.json | 396 | 08ddd2bf97f4bcdbc7debf3fcabbf0ef4b3451dbc396a2fd51e2ce75233bfdcf |
| attempts/F01C_EN_concise__greedy_96_1797377357349126100.json | 403 | 6334fd44e1061559ac92439cae233ac8fbd2114f5cd76f289552b4328082cb17 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r01_1797377381377368200.json | 395 | cd4e1b270d8ad9ec7895e3b8c34ad29fae263321bcc12ce6f49134a3fafb28ed |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r02_1797377607435961800.json | 396 | 4ea3db8c10435c50dedca8686e269ab25a3f643d369625b3b972fba11c817ff5 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r03_1797377880291392000.json | 396 | 60cd2c8ed6f7c618e62b10a57c416f6890a06db7bc70d0dde2c9cc8c2c255751 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r04_1797377629895295400.json | 396 | ebc8f7234592deeae49874e1db8916eca7095a9118ed19ff75ad3206a343bcf9 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r05_1797377840150901400.json | 395 | 71336dbb38a83befb2982243df7a21ed2cab2e7b99bc58c967ff484b7fdf8f75 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r06_1797377856712428400.json | 396 | a8b1923e154900ba30c616b467916f810acafc9351af2b52305199330a5aba65 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r07_1797377837084486700.json | 396 | f308e4b970c8fb506c5736caae2aae05482ec640e31cf914493a563589552934 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r08_1797377988383166900.json | 395 | bb479b678448f8ffb7a5fd9cee24a8af3ec1dfb2c3cd421648696d7d0b7ba02c |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r09_1797377816345411200.json | 396 | b599b34d6111feeb94fc8adc0837bf2f44a63f7dd9356fa708af9ad3f3b38aa3 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r10_1797377492621980700.json | 396 | 327c39b7a20325ad7cd8414653d84de2e8c6f55c3e4a4ac6455553b71137647b |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r01_1797377423429855500.json | 395 | 25d2395f189885bf0dac8f5194bd4c55014a5beadd5a9f73e11af6fa9be4e6f7 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r02_1797377884460945000.json | 396 | 32e80beae1b4de9726528f4110788a9bcdda419f16ef1a47a48821dd72bf4764 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r03_1797377478496596700.json | 396 | 27ed4bc8b02f252d875f3ddc96237865eac40b00611659b74001d15461224ac4 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r04_1797378007794811300.json | 394 | 6780440037458b9b7911966bd4f79d8d083b9dbc182665b3b80bec7bb8552214 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r05_1797377508472057800.json | 396 | 6eff86852867d0a46c3197e7f4d93c96e8501c5164f98b2f3c5dac58ce53edd3 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r06_1797377916696666800.json | 396 | e902155fb6126d876abcf5db30e20945ae1455a6a1b7c16063c5023ef565c193 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r07_1797377495484807900.json | 396 | efd1954f800ee795e0869623045c41ab2e641a90a9dd3d504ef47526152db972 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r08_1797377967788720700.json | 395 | f9d72890d52ac073f5366ae1da2dfbb2ded307970d4419b6b385fe01fec42481 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r09_1797377771860950500.json | 396 | 431779a1897ae5cb3a98f287a70f645f1a7020bdee823b919748d21dca068298 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r10_1797377806486587300.json | 397 | 8c32a762e10b55962ae86bebc8529fb0f9bdf3252cbfc594c5eb8efddc9b212b |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r01_1797377417547932100.json | 394 | 96347cf54a2a1454ad2f7e35ab9481aadd0aae39e39d26578cf850ba69dc4ad5 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r02_1797377669681335400.json | 396 | 9587728647b39847af236cd58e6ac0e78e8d95e07e700478c2be0753182f6118 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r03_1797377710653266800.json | 395 | 886a79642c92bd7c968de475834a5eb922c0f6fc6d4bde6d6e7b59a5c1a8a0b0 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r04_1797377489722299800.json | 396 | 7b37aa4cfe27c52988aef8e26b7f8e9d06bf545fde4ed6b2897a39f6ada74006 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r05_1797377565723455300.json | 396 | 2bd6273cb7bf161b46d5644417a27f538f2e7a90b8d83cdbd23732061594f2f7 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r06_1797377951475535000.json | 395 | 95e1c9169777c8c2526af6652d21588cc5f1e1d7f31ceb09e87078aa33273c4b |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r07_1797377763921494100.json | 396 | 1190e078f71e0a87ad71c9a75eea66eee38b81756d21740db959180a85b85462 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r08_1797377697348948300.json | 395 | bfcdd7a4ef5f3567bee92520c70a9231c1750beb295473d4d222e6753133dd6f |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r09_1797377995380743400.json | 394 | aea1ebe9fcfe533d5f7ce0ab648ac0fbc2954c63cf0ade95d9d6fff384bf4bd3 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r10_1797377947987531400.json | 396 | 49fe36ca749d5ea2c6e0a7d5ed659556ea890ee92559ea237438f9fb5f8d462a |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r01_1797377387222640200.json | 395 | 1fae072d0a8b40b4efa29082ca69be0e6208ea21bcc80794e8ab896bfa194982 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r02_1797377502227471900.json | 396 | 7e6fb6234896026b55babb0e51391c26e05f39a5285c76aebe3e1d0825a596a7 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r03_1797377887166383500.json | 395 | a624bb089c1d79ae06bba1972c23a29803f169f5584e43c6b713795bcfb7a7a9 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r04_1797377548092319000.json | 395 | 2ba08e53dd900aad64274f99b34bd63092b565b9945ba67f69820efd33d5fad6 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r05_1797377854035574400.json | 396 | d430dea76f299fec7189a48281210b2900970d1fc5b18116355cc86db40541fb |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r06_1797378007544078900.json | 395 | 72dfafbb10d77b5395693219512b5abac3dc1546f9ddc691e61a2af342a354e5 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r07_1797377568592273000.json | 396 | 185cdd9f89c05cf459824d9f47e1eef530cdc4c5bac496be6dd6c26469567805 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r08_1797377516455035100.json | 396 | 730902a5616254c8cfc626aef7cacf1fe21019fcba0adfc71eea843342b81e1f |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r09_1797377775525352200.json | 396 | 3eb1451e1d00859cfaf7debad61c6d29216b8fea8c673bfd1847f5ebf8b787c0 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r10_1797377963811509200.json | 397 | a640ceeb93d561d1946a11621c6990896791635fc901e7430e262ff0ca6aab2b |
| attempts/F01C_EN_detailed__greedy_48_1797377356752567800.json | 400 | 5679144b6b7b56c40eff2f6a049c10f4c67c7586d3de33b223614ee8d5039af6 |
| attempts/F01C_EN_detailed__greedy_96_1797377373977156300.json | 406 | a2b56f82c0b35e849a0cfe909b7130d5eff18034deff604c3ce471fd4056d91e |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r01_1797377423170586700.json | 398 | f60c08f2598e4708c583854db31d06f0f05a5e37e1799d2604501f6ad172ec03 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r02_1797377644428538300.json | 399 | 0e568bc72ba5a16a62938fd1356d1fe9b8c0c90ea40db99e3c47d39e23c8f3e9 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377559991862800.json | 399 | e0d7064f08946a80f3e17214cd7ad2c34422128a8321d40c2d13bd363a6172d5 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r04_1797377577146428900.json | 399 | 1d2fa2c25c346c8a2402a0b61db59308924fd113ccc69937a757bb8f43620f9e |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r05_1797377600161654600.json | 399 | 9ddfc294ab67b245d53c07bcfbee2a4014a324ba24174074bdf3cfa075414a89 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r06_1797377606533222700.json | 398 | 6830895d6da1e4c66f7f672699c21b7d0f559e6b433f2d45da07658b3e0d307e |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r07_1797377507266706300.json | 399 | 459b2b75a94d0d6a1db9acd6edc0bdaad15cbe1ad461f2bd05c5755f4e1295b3 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r08_1797377511265411000.json | 399 | 23ac06a8f87cfc24101c9849a21e91f7111270f15f1f0ffba70f41d8bd06b485 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r09_1797377580286454600.json | 399 | e5c7df670216aedd8b5c3d3532ca3ed8c50e5d7e6e0ab737f582b1259390b8d6 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r10_1797377556183726500.json | 400 | f3f326657375f7f6efcc93e1f8f71b031acd5ece24e5b6a969eb55446688f49a |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r01_1797377433754079700.json | 398 | 1095750134c28efa70bbbc999d9f94ec5ab81d79b320ee3f8f39571bad30e6e0 |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r02_1797377795252325200.json | 399 | a85914b8e1017452ff7317a668fc3c0d5f5e9e4e274db20cce6a1716b4db8f44 |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r03_1797377813753095500.json | 399 | 222ae2ac8f9157f24001fd64420bfa92b1280731feb86427e605863353384b06 |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r04_1797377584099588900.json | 399 | 7b374e74bec64fa317459d7c038c8725572274e61a255a14b93f6acda8f83a03 |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r05_1797377892899045600.json | 398 | 7be98666effaa9abb935a5cd9ce0ea0a243d0b2f21a72999ca86ca4980a9145d |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r06_1797377703484301200.json | 399 | 7cfe956738850b4984f12256989546f4e49f9a221f92ad827b2c48707b950392 |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r07_1797377852834761100.json | 398 | 79698b4d920d78baced68e0e7d0c19aca267a5e75ce76a86bd68e47cb7d4f834 |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r08_1797377932153879500.json | 398 | 72c91ad9f53c239df445f23cef7d6a5a57d3052bfc1b21e19351f68a4f4ab1ab |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r09_1797378001301329400.json | 399 | 0a8ec7e7560be1fc98a523bbd927a6fc23dce4a3e25ee444a5b00fc4186f549b |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r10_1797377678468574900.json | 400 | e61e394b753fc562aa36e3765571ab10f99d44b6c45073d0f03a36c7381ed2b4 |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r01_1797377417282422200.json | 398 | 072f9997b1c0ee8b27addfb61d6ef80c48993e78363bdb7a84035435e775d095 |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r02_1797377714311302200.json | 399 | 3f99b19ed38a20bb8724917795761fb945e65e0f51ca9e16a141b54c062f2652 |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r03_1797377629640879000.json | 399 | 87df9be2f9de81d5ca36ba0c6125461ece363d63f6fc5400656ed03c1736a4cb |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r04_1797377809469600400.json | 397 | d229f6e7c18a39ed502c4665d8c1c6c566932e2a2a7e6526077365736b9c43fb |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r05_1797377638479663700.json | 399 | 3529c46e0768fd66544ed499516083bdeca813d2aa51833340639c82905cc40e |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r06_1797377647602840600.json | 399 | 55fc376e0e2aff30afa5832f4b4892dfcdfa3ac03b51945dbbff14cfa93fe717 |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r07_1797377864673367000.json | 398 | 4af0abf12b5050943153da1bcc3d569999945c5fc12698a6e938081edd042349 |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r08_1797377960485530500.json | 399 | 65673c248f10f81ba21a3cfd8a3be474ad5e6fc09b56067e5efdfb7c29fb2b5d |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r09_1797377678696653800.json | 398 | e77f180c1dc8a31ee7fb4291cc85416ced9ff57b4c673e80446183ae88c17c74 |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r10_1797377638220031800.json | 400 | 4b7bf70a992c7d3a04b47808e2f85cc68d6c5a972a4e77022ec3d14e52ac905b |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r01_1797377422938438300.json | 398 | 3e6fe8cfb44a80bc3d530162693d64fa58681b77af769696779c47884b512caa |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r02_1797377891591426900.json | 399 | 97a680c1ae81e683b4a43c355e71360a5933f0dc457e1f741c6c8ad224b31204 |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r03_1797377750249877700.json | 398 | 78a1c332910dbf4b8bab88f8e3303fb1782f9b1087c199e1a459fce2c2113edb |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r04_1797377610324498100.json | 398 | e0c15f3db4ba205f5f41992e88dc00d09be535bd39094bd0ab7d65b8722abaf4 |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r05_1797377584327207100.json | 399 | a7e6b8523f154633ff29e181bcef12c047794618927c53d9e7131fc1710d4dd5 |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r06_1797377511031742600.json | 399 | ff3f36160eae8ac65c899f3082b034c89ff4f184f99f7b35b2ff4df2b874ba5f |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r07_1797377727637799600.json | 399 | 9466e0ca3f38d980d84fddff1fe0420d1428abf99031e9b5a49b1da4e850faa0 |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r08_1797377519916605200.json | 398 | 9fd4d706428aa10eadb0f69458eb95dc55971ecaaf310e3c4c1d70710ab74c29 |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r09_1797377475391055100.json | 399 | c1be1992d2d3f65d4b5efc659ed9746552b12add5bfc3988dffbb090f2fd6ca1 |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r10_1797377714693582000.json | 400 | fd7f1a8178d297b5d758ba3109e8daaab12483cc850eccd2f9a4d1fef2789f4f |
| attempts/F04_EN_concise__greedy_48_1797377375812923400.json | 394 | bec30be29f3c73a45f6b767ae84e6b6c1cfa935c3586e7d38cdd13e6ad4f4f14 |
| attempts/F04_EN_concise__greedy_96_1797377362272551300.json | 399 | 79a342b4d98f59bba9508d8a32981388170f60e6329e62c52a54216075ca2925 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r01_1797377422062527400.json | 391 | d2694460a72467b8b0e4542fecde7fb56f384ec89449bb931214429a728844f1 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r02_1797377623977994900.json | 393 | 70704fa5c433f0e57eb7437168af2a84fb2dcd649e24cfbd5a80bdd0903275b5 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r03_1797377650766213800.json | 393 | 33402fbea03c29807a26c8df329850fd10cbde0d73829768406261c3f1f31324 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r04_1797377774602558900.json | 392 | 8f7981263143043366ecaeaa18c9c8ad3c1a7412b53641317ee1cbbc6f6f86ce |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r05_1797377738002814900.json | 393 | 097256282e10874c86c2267330c88718621cef2155760adee55c10c02e268012 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r06_1797377601880590600.json | 393 | a4ae9ba5bb7d02693b3c4d8ee8d5617b7625d4a0cfa75ba12ca68c38ed785541 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r07_1797377977142279300.json | 393 | 61958ad26bd28982566b31f75752ae2b4556610071897422fc5c033551460e69 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r08_1797377936026489500.json | 393 | 05d70644121f841656467be9d1b3f2dc9a2a7b0573bb2c23029521b6c4fd9838 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r09_1797377685062798300.json | 393 | d72b124fa0ca13023ca76a1ee018791671c13f5b2ded8eb33be1049fce6924d6 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r10_1797377708375733200.json | 394 | 02878ae7c7d658400085a9a9d1211a8430880befd041aa22dbcdc4ebe605c3e5 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r01_1797377415311871200.json | 391 | d938a5b4c8717cec8edc7dbd08604379f0c030c28563dd922dd55e37dd4c2559 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r02_1797377526853471700.json | 393 | a00758d508a80a01b5199c6c54a7e15e80447fd55033c57b2fb467ca70cafadf |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r03_1797377663459178200.json | 393 | d3b8402d562f5c03cd81ebd72045a4e7508740d85a2d3ab35de9624e9d958d74 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r04_1797377642856508700.json | 393 | a556a1293a05916346aa9b2a22389ecb2eb51e553fbd3410310d3c5807d0c97c |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r05_1797377798509309300.json | 393 | b00d3cb7d25a454ff10aec7e04dec731c163c30eb2bf0760262953ce54b49052 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r06_1797377875111773200.json | 393 | 43c699abaded548dd416e5a27981df287009842aaa977466c2d4bbcdf3555cad |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r07_1797377505931748900.json | 393 | d8f5df59d3ab0d88b3feaa6d2f74419c176f0e2c4784e1dd73aa93c26a01bc91 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r08_1797377987551958900.json | 393 | 0535229f35c105b16e78196b571181fd859ac0fb2c00d5db531f204bacc77d67 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r09_1797377536032451700.json | 392 | d5db775612b618d3ac434773526a94d20b01a83d7f515fffa29b25c49d0ae2a7 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r10_1797377519033991400.json | 394 | 329656b5d659fb2a596cad46e152417d4eeb04457c53fbb4310354657aa47049 |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r01_1797377403998020800.json | 391 | 958aa54b00db186f8f8d7a1d29d2b9a395487e082e9c2ee85236d554c7e8b903 |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r02_1797377679818546500.json | 392 | 7ef653d903b17b0b94f0e692e15346c672c07d0784b59bbf4b23a3ea46960c03 |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r03_1797377813994191000.json | 393 | 79c232c8ca4b2bbdf6b08d8389df57b310e1230f7d11aaa1abf83b63c4fd7756 |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r04_1797377686235736700.json | 393 | e9bc6ec5be1a2dbb69ff17f2b55d726a70386ed44f0d680091014e8f45db06bc |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r05_1797377501605346400.json | 393 | 12a93b553307a6954d9e73ec923778234d1cb8d088d79925af343d746174cdf8 |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r06_1797377891835862900.json | 392 | a7fba1d85071e83498983a6b2341fd04b5d4096a85eeb18edae86e06e3e1340c |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r07_1797377867629132400.json | 393 | 62ecf794fb8bf568f5f8cb98457e6528f9f47aa81733632d5686355e5905019d |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r08_1797377940008454400.json | 393 | 8f543572c5e10acac69bf5fb7e507294b20070c676136f2fa8d170b443864556 |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r09_1797377799326095700.json | 393 | a3f200c6296973ce838ca116041b7378fc443f616645a31513d564051ff492ea |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r10_1797377625711757100.json | 394 | e536bb6f3fa8b6fb066871a9d3bd726e22c89cc015e8ec63a9fbbe421cc44185 |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r01_1797377395571626400.json | 392 | df6a98f574627a6139ef035a55f4e60e586ccd03b81244a11b0b3feda9c60249 |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r02_1797377957120835300.json | 393 | 29d5984ed360e83c5c1f84e76cc1459844e3e08dc9a9957f6b71c42e3e57670f |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r03_1797377848470804400.json | 393 | b4feaa0ec96136c3bc1c384a850a0c58b7c4811c65759056a0830c0a4fff2280 |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r04_1797377662884753700.json | 393 | da9110e4d20d66c482382248f0c851280b0098307637fe5036e8c55dcf94f191 |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r05_1797377933236983700.json | 393 | db49c801b82ddab07a18a52dc68c7777db3a11990e5e55171c0821956897b7b7 |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r06_1797377753608136600.json | 393 | ad8bd743d06f5c69f746868416db1ffd40ee8ec88adc1c5117629354f8032394 |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r07_1797377902069178400.json | 392 | 18f3c412a2ba80097127a34ed6249d883b849b2a0a315d2aac4073345ec088b1 |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r08_1797377954551573000.json | 393 | c1d224b3f976878f1de89551aae535da3aa902277ba8ea2325ea51c40352a96f |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r09_1797377814643521100.json | 393 | 6d20f0678c6b8187addee39621ec2e165c5bb191407d4158710e420de010709e |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r10_1797377906610398700.json | 394 | 9d3d3918be77a85fd63660aa6525867cf6aa724ca3b543224a2623695405af09 |
| attempts/F04_EN_detailed__greedy_48_1797377353150538700.json | 396 | 978032879a1032f549e180ebee0f33850f08c0d930fa1c1bc6ee54993f02c082 |
| attempts/F04_EN_detailed__greedy_96_1797377365435283500.json | 403 | ba17b112dd602587ed789100bd42c16b467d31ed280b6a77f72948348f654ab0 |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r01_1797377387710251200.json | 395 | 32d537ef432c1879052afbf097dc40d3bd939c7cf9116ae77a158548fca33a2b |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r02_1797377979137273800.json | 396 | 7d6211369ce196dad19b4eed28a9c8bbbd1e7337ef9218d6a8280f74aa465211 |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r03_1797377890810407900.json | 396 | 78fc9ed04d2fd422bb2f2598a962b16dfbf3850c7533951742c6dcfce417bebf |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r04_1797377488973707900.json | 395 | 0e65d0cfe67de5ac27680f9968a9a9739b99349cddca24c5bf8ccbf3c0e3ac5a |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r05_1797377802982481200.json | 396 | 35121d9d4aa30c66a9a2dad755ebfa17e042edf2dc1699c2146e2cebdf83e345 |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r06_1797377605770819400.json | 396 | 5b61e57eecfda3bc4239928fb6bb62949c8c58f293f2d4b90d6d655c750d091f |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r07_1797377656945069800.json | 396 | 37dd4fac3c65c7f05df4339dc0af6a7c0f6d6a2c955b7bff3bf3d3f47b6ed678 |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r08_1797377462596219000.json | 396 | 11e15b7ab0d0174ffcdd2c84c98fc6991601080ca9f79a2aa20324d02c633a0b |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r09_1797377705092797500.json | 396 | 5470e5f02fbedd58c2e8f5e9d4be2ccf40d3034f54ee147140ebb6f76c7ff4eb |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r10_1797377692996893700.json | 397 | 26e885337f7126e7bc90f21e6ef2ba8db96359389ab22e24f13b3c4d27b596a5 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r01_1797377421378071300.json | 395 | a8d09140a5c22c3525ebc1d3f249676438eb8d1b647826cb38ad3d9f492de170 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r02_1797377593493890900.json | 396 | 940d4441948c262773191f9e1988e4c2d0d0c202cd08b247b2caea269a23b77a |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r03_1797377687232588000.json | 395 | a756c26e2027a13d108bbb32c39271395a58445f900170d8aac7a17e602e7750 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r04_1797377683576154800.json | 396 | 5e7f891ff4c424cc222891097bdb1f233f4d36a79eb3bd2d929cd44f67787946 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r05_1797377910523351200.json | 395 | dafea3b34afd0891c47d04bb28738e8f1f6cc5990e3aa4e3139376a5bb656619 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r06_1797377895945451000.json | 395 | a53efa79473f7b3f1abfbab285e3d50de4c9e533edd1966b7809707603dc35ab |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r07_1797377643754187900.json | 396 | 6e9e1ebacca3fdfd2aacaf55310263b742bf9b4de0344b33c55b876d4648a409 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r08_1797377677807667900.json | 396 | 6935219e881976ebb548c8d7ca8a2ed35754b7cbde6d40bcf8f58075561663e1 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r09_1797377498068325500.json | 395 | 4c77366a4ba209b33344c292cc10704265828741180bf322246dfc0d8e90b658 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r10_1797377463321558500.json | 397 | 263bb1e13c3fcd82e6a8c02de61f585652be86aa64cc1279acb8aaec8118624f |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r01_1797377410738548200.json | 395 | f6cdaffc269a94fa105a467eea761becb17875e0b72e0049b1090223e0a6a7e8 |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r02_1797377675923667600.json | 395 | cc36def85dbafedf0cac70beaf860c14ea6513a5ac67a54229bb730eb1c55f61 |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r03_1797377511520177300.json | 396 | 185b17fcc1b77022ba9a5c525d2020bf6d0f18294830064046e1f9c3ff6f89ef |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r04_1797377956317256500.json | 394 | 7e992604a25c2792fd162e7538ad8aa563b1a4d4f2870be43beb8d4133b7e7b8 |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r05_1797377790532631300.json | 395 | 613b5e3ee069aae1822178b02653d9d66f83350f2843d83030bad410af1cbd4d |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r06_1797377594172448600.json | 396 | 712e2d5ef4b81fc99f566f43c4993de853c9f3e06e58b7490884209d2284e24f |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r07_1797377930696376100.json | 395 | 19dbe378213a788bbd7b2beb048723ce9c4f2bdcd71d0ac161dad5621144f5be |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r08_1797377978189633100.json | 395 | 468c6f3d57bcdf26b985229aad76403c7ccfe77d4f8c256a4b63ef7d6da0d5a5 |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r09_1797377889898823600.json | 396 | b9de185beaafd81b8ceda2f5d4e6d3852e2d5cf7492804f9cb46a2a16591813e |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r10_1797377868538894700.json | 397 | 1a4a64b658271ead314553928eb3987461f30f37cdfdde1964efe4507a9fc9f4 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r01_1797377407454951500.json | 395 | 47d28e0f3a5837f5f4aaf18b53df5da611cbd7b7b94e54020e41430c37bc93f6 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r02_1797377923249168500.json | 396 | 0ec0e8bc4bf745c73a4dd52f60509dd63ac77536a4313ae4d2ea1d61dc95ce75 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r03_1797377713546821900.json | 396 | 6798413c2e4cfdf53c7c27a7f76e534751f23c3691e54738d68fd08951a4ddf5 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r04_1797377813044739700.json | 396 | 4059e3150f4b1e33669fff5a422e11512e2f8663e51f06ef62dea0949fa43999 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r05_1797377875930969700.json | 396 | 03b31e8996a1086efa5e58a311eb1212d9c6f3a29b616bfabc256732598b9550 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r06_1797377507528309500.json | 396 | 85d07f06f06e16e7779de2c88cb16cc28406e5998f424366216d1b6a9b739367 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r07_1797377704153144900.json | 395 | 2e1c5a30ac75d004d93e872e10182ab1a06199d523d37d741c83507c454079f5 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r08_1797377862859236000.json | 396 | c77d6db15baa74c0de8200ac653cdb1ea37c6cfc664bc52e11ac0c0b8cc2cb65 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r09_1797377879818634800.json | 396 | 328d0c7b60bd9eaa3ec8b80ec6354d5a2379f4038714cc248b9ba11c8097841c |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r10_1797377537224563000.json | 397 | 3a156767a3a03c0c4e333966fcd98926c8c3080441e86ec6a2aadce64d44ec51 |
| attempts/F10_EN_concise__greedy_48_1797377374214777900.json | 394 | da363002505c20d60738e2574df28d330ec735f5784769981e77a3f60cd78ba1 |
| attempts/F10_EN_concise__greedy_96_1797377351479794800.json | 400 | 6384349ec5b80ae974691adcd3e5bc8c7b4ca4e34f39c3c388adc00501345034 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r01_1797377430846900600.json | 391 | a7718ef5d6d06ad298edd9e0c4de99777eccb934e215de5b79507d64154486d4 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r02_1797378002094902100.json | 393 | 0113afc09c18fb47f901097a6685f072da87aa6a451a6f07fadcd2d1e42616c1 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r03_1797377761687568100.json | 392 | 97e6728426a8bd3fc6311f8f1c6986265dfc4a7ec63524855594b1d23ecdf7fc |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r04_1797377766998291600.json | 393 | 9a34db6c75d9343fd0f3cc1993a60db83ff16ec4ca3a3c112a05de731dfbed67 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r05_1797377872057280400.json | 393 | 959dea915f8f3343258d383f2caa4b9b66123a7519d116bf608138334c3f9ef0 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r06_1797377896645613700.json | 393 | 54f355585b5b548af486df7cae1c9c3d129ed4f3b6fb1243a4a9dbf89689cc8d |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r07_1797377899709764500.json | 393 | 2a32179a319e8dd811c0d05271cc8c9da7ef968d4107740a8cc2b7aa0d8a1f33 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r08_1797377557075978500.json | 393 | 975f435349fae64e7a7b1e7f34b5d38f708e97cc5fe001b56b71b227aa4fc27d |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r09_1797377843170784100.json | 392 | cf6df2649fa2eb664cb4aff1d4b9ce34eb1d8fd3c0a234832d1596094875aa70 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r10_1797377621106469400.json | 394 | 121b1522dfc5f3a734e98595aed05ac2bb8b0ce2b39671c0c9c24d99feae6d14 |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r01_1797377416116319000.json | 392 | 3003ef2737d80c57cad3da9f8112f1037940a6237f437779fd81dbfa79117e55 |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r02_1797377696597191100.json | 393 | 11dfada74affc2fdfa8f620a65cde90bfc91051dfd2d002f4191fcf6c7e4fb0d |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r03_1797377512386169400.json | 393 | 1aac547ea44da260f6f6eef91426a677bc72db9eb5692e04ad585a2a7e94887a |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r04_1797377755731685100.json | 393 | 21df8798b41ff01d526ca6f30458285cce08d87a125da291f568bc6a4eaf649c |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r05_1797377481089573800.json | 393 | 826a0f3a19872426b27cc525a0ca217e05209b20668439b64af48422f7a706ef |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r06_1797377513910858400.json | 393 | 2cfb3dbb1c4a33d86033247e3cc61714aae3633f27c97aca9435224272b1a0ba |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r07_1797377538013987400.json | 393 | 39bfc3b2131a03cc57defa077133cce3f597d270798b32c8058e636a42cf7566 |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r08_1797377586515686600.json | 393 | 67c36860fe99f2277b847bd9c30e4d15e91f0d51d91c748f55668bb3124826cc |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r09_1797377709374229700.json | 392 | a623a3b09a93e43eabe9900fc42bedb0290d880617fc991b84878b95c11079be |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r10_1797377955364618100.json | 394 | 8b3812df265b8d9c7d90e480063dc252a2afd598056bc8a379cee47aeaef72e6 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r01_1797377411926113500.json | 392 | 289863504be7586ac3cd73299953f929e303841e55fae5ca32184e9c25bd1d6e |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r02_1797377781644498800.json | 393 | 4fa04ef198098081298ace81a5dfc29ff0e27f83d13d6776d8f6e5ffda510755 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r03_1797377678954288200.json | 392 | 1d317351155baddfe388a33b9a8125858a669c4cccc62cbf2b65726ab76b540c |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r04_1797378010586117500.json | 393 | 8320a2ee3fbe65fbbbaeebae8f1e512c6283bfc71f376734332f7e8eefc51eb7 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r05_1797377680692388300.json | 393 | 9f9dd59e8550d8e6a5504d195da992139e6c72c527a916e61e228451731b589a |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r06_1797377638881314300.json | 393 | 7ab53c65c2f19b3a046ec41107655f38929b6a1fc14c7b09904420aaa8131355 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r07_1797377556449879900.json | 393 | 53b15e3f46328c979b5ce84c33c0913711a0694df04a1555d1d8c91bd1c2b5c2 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r08_1797377731344365800.json | 393 | 4ed88ba412bc2a771ea871df55ec1b47715f0f378884fc0bb131591e35de51d2 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r09_1797377466681002900.json | 393 | 0eabffdca46f10f2f7f6f15b29a0a19baa52b4e88f66339deef0da83d20b2b73 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r10_1797377778568589300.json | 394 | 462b4174b454c027d69ef1e1f0ec09c26be43eb49bb141bf367f164dd1cf40b0 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r01_1797377392283815100.json | 392 | 20d2c4521c0e6898c9aaaba7dc0e78475dd38ccfd3018016a76a6a94dac0ab73 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r02_1797377542933466700.json | 392 | 354522db41f8dea7bd027d34ad4a885fc553851f2cf65254bfb741b8604d269a |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r03_1797377800241683100.json | 393 | 69c71e7580b33d564d24e4361dea93622b8087935a181dff6c9b7d1b2dea9902 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r04_1797377506710330000.json | 392 | 895dbf75ab846869c7744a15ed83239f3ff818cab7d4178e4453810b650f80d4 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r05_1797377502520103000.json | 393 | e5bf6e57ab30ec074eb3b5c06ec227ede1288c3f11d143cef7896e03135cb4ed |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r06_1797377924419834700.json | 393 | a8ac6211dd7ba40e8ceb2279583daf88ea01d913cbfe21687e1a4887a13e82a2 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r07_1797377589648898700.json | 393 | b4288f15590b2cfb8469221494c65250653b32a4332d3dede8904d188ae5bc22 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r08_1797377764215739900.json | 393 | c8050624ded8904393298de92d12a6cf185a6884586030bba419dbd3eecfe894 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r09_1797377684342970100.json | 393 | 09e89d9c0e74d030538c68eca40b090c6b53823467f08682afdb5fbe134512cd |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r10_1797377829283811200.json | 394 | 75e84eb5ba797d4953d65e68e2af129e196b23e599cfe6ce267a685a1e818633 |
| attempts/F10_EN_detailed__greedy_48_1797377373860134900.json | 396 | ee00c6dd23179f8bc922b8ebef69152da232e7b176b9219548e81285f413fb04 |
| attempts/F10_EN_detailed__greedy_96_1797377353034021300.json | 403 | 3f419bc6acb6d16729bfae10e8880abf23b24d4fa888f06701a7e20c329c96f4 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r01_1797377426009351600.json | 394 | 0cf7bc59d404678554460a2765ca3b1b6114ee31078776cddd54737a4817e118 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r02_1797377974249244200.json | 396 | cdbe52bd9cb273a8cbbbf55ff95b0681ec2706e175cb27d1863b24e0f17bfb4c |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r03_1797377984131226700.json | 396 | b58b1ff59a1f2f2ae470a4b91198f02cbb918f728f4cb853c39bebe2d8494f11 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r04_1797377535887830600.json | 396 | 5fc01cc8a5f06ead983181360ca746a2c3a75b466d2363dd70773540648d32b6 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r05_1797377709239318600.json | 396 | 2881af14107974007b20db652418309bd5565d87924f55f2e30204c106ce1197 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r06_1797377892754841400.json | 396 | 19ddcff4723069690f1bb6e7fbdc171d93581e49b8db17e8f02ed6af081c0b21 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r07_1797377951191479700.json | 396 | b430b280fd8d97f09e0e83b96b9a9fe30b53a6270d9f5169429ff71dd11e17a1 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r08_1797377809195450200.json | 396 | ab96a6f446c466ef0b4a55b05b5f83a720cd30a9965905d2446b14d40079c2da |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r09_1797377531570144700.json | 396 | e0a1e96e380d9104ac7fe2aa0ee47f82c670b123e98828b8417fc26324be605b |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r10_1797377463997460200.json | 397 | 68db5e1c9eda004d534265b99822654c78e86bc0b5ba67af71362e1b4440ed7a |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r01_1797377392041667900.json | 394 | f28a3b5a2a17b6557357771d358dbae028c2c0055fdd62e957c9660739220951 |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r02_1797377724119816100.json | 395 | 801405f5327e3be46a23ba655bfc6561b9830760ff7b9f923438ef05b48c79c7 |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r03_1797377563442722200.json | 396 | eca73db812143b75aae3bc18eb40c30033f33e9af8607dac6610f4a8265038bd |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r04_1797377563564784000.json | 396 | 770266227cc777dbc41d2bab447c84501a7ac91e1c0bb92a60f7bc8ca4124c03 |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r05_1797377852706432400.json | 396 | 3fd7f4856d3f9ec78cb9b4d020c49fa5f806ddc32ddf8e469684908d171765e7 |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r06_1797377714569456000.json | 394 | 841d44107fd7d0950af5c2e09a00b0ad52ec43641b62286b8b9e9c1a85acf878 |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r07_1797377675802605300.json | 395 | ff6ed86252a761328c2c87fab82bb5f028d1f9293f5ab619639a198e69cbda2a |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r08_1797377859715850100.json | 396 | d7763d3c355d65ab8727805db2ab468c7255605743dfa33c65b02a3c4fefc57e |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r09_1797377625449884100.json | 396 | eb3ec87dacc86d8d60ea687ffe3120ac3eb9d5e4afa6a140b4c5d719cc6d2faf |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r10_1797377704970211600.json | 397 | a9a9dd00f25b50a1161febb923fe05b965407f485da2a4674fa1d681d2f9d52f |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r01_1797377430253410000.json | 394 | f9b891eea6e1139c6de61c3c2e30f141e751f2095135b4e534cbeb22c0a59bdd |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r02_1797377903826286900.json | 396 | 570fbe6a676c2be1d6028b26833692b07afaf92c4fd788e27ebb7881500e2efb |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r03_1797377625576475000.json | 395 | 8051ce32f15b617d2a3bfe9d73506e31e6f9278613e2600a6a2d77d8a6be8856 |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r04_1797377934913121900.json | 396 | 8603b23158484eec5deab6035072424629ceef3a8ca20ef2c16d4e3a73922944 |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r05_1797377979953135900.json | 395 | 18f6e8a111564c9163c4ff1b488518efe82571d78eed3f963ea4625f20696513 |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r06_1797377508331943600.json | 396 | 6e27820f674113dac70c193021d1ee5b74f83e5ae9454c8593ea16e8120d0d1d |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r07_1797377778424545400.json | 395 | ba46ec282908c6b791d4d03ccfc4879ecb0ca46570e7593897002ba83a50e47e |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r08_1797377676670695800.json | 396 | 3e9835a01edfa10b34437f0175f7fa74b4658c88a6eb3edbc610b0ccdeaa3f33 |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r09_1797377704831624900.json | 395 | 202d83536ec2c20360004d9462ab9d109e1eb309fd4e37c8ed738004c9d0b26a |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r10_1797377901790789100.json | 397 | 88d207ca22fa45cac182bf7a79d7424a0ad69521af9881b2c5e1bd2de2c1bd36 |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r01_1797377392162719200.json | 395 | 7c15def8613a2d1a5f4920831c617eadb54c2b78b9ceb46696fbf64804242ed7 |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r02_1797377853222947200.json | 396 | c1d690c050bee7a83ec3acdf78437236d2854eb3a4f63a99436eddffb5ae5cfb |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r03_1797377884328858000.json | 396 | 5750ce99fef31fb130839429841c3ba56bcaaef0fe15637b78f6aad4fdee44db |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r04_1797377845639070900.json | 395 | 77b8914e787de2d536bf281c9cb8aa9d6516826af723bda357e4e56969b190a8 |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r05_1797377755064058100.json | 395 | 3f2627a9a93462927d848be2db2afbbf63500b0344c66032385a94ef679e8092 |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r06_1797377643633435400.json | 396 | 80f8e704d156b9d02784ad42166db16e32d4dc906e0939c0da3ac4b4546bcb42 |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r07_1797377901938394500.json | 394 | 685ee4e18fe8eebfc9617da2916bc8f61a5553dc0d0b2dfbdb6fe7cc5524c121 |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r08_1797377696477147000.json | 396 | c574b8aee264019182ae44f5ba777ff66edc969235453fc5e965e5243bac03e4 |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r09_1797377978057094600.json | 396 | d6d5fecaf6e57d86477ceca8e5506f30e03bc08ef5a67f64ab010d737d51a4ab |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r10_1797377852578592200.json | 397 | ca5a743074119cf7e7872723b693c139ec1d08a546d12294ca28233dd9a428ce |
| attempts/F12_EN_concise__greedy_48_1797377354318164400.json | 394 | 8fc1d0e320a9e627f41f0ee4108b759a2bfd1b9f5809e02ace3d05c23519cb8a |
| attempts/F12_EN_concise__greedy_96_1797377376545679400.json | 400 | 765e0457639f790040f30e71740fccc7d13c99433e307e599372e9598b9b3464 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r01_1797377433980704300.json | 392 | 998e82f28785f68e0dbdd716116990d4f53ec22ddcf0a28b4808fb987d63c9e8 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r02_1797377919369346600.json | 392 | 7ad41ffd90cd0a42c6e3664c748821946b533a5983c4ded448ca190a8e8137f0 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r03_1797377482296008500.json | 393 | 1887e7932b8a1902905eb33ca706d0dcdc5ddf4763d04fd1e6e3825eb911b375 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r04_1797377876639453900.json | 393 | 05823923a393a6aa3dc9fcb63bb6bc25632cded6a00022dfda280aa6f778777a |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r05_1797377590166499400.json | 393 | a9cd6598ea18ffc02de92efc6469281fafb6a839b3bbf93f64243f13eafd9ce1 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r06_1797377823190677700.json | 393 | 92953b5640e922574616de2925143a6caad613d1b0a90ff162a707d556daedf4 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r07_1797377581259078900.json | 393 | 116fc128d4690d6106f7c8493af0e1c72f76963b8b6f443354996ebc2661bd3c |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r08_1797377472500628600.json | 393 | caa38da3b71f3c20ca4602ac5c0d7803ddb0674f915c7b265fce500cecfa5ad0 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r09_1797377475617507300.json | 393 | 7652e50afbadba0cd31550f3cae3da651b5f83151b107788a9c4b1a98f3f0165 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r10_1797377523994596900.json | 393 | 64e9a4278562dee952094978eae6fc387ab0aa5e421afe5cfe214e463042241d |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r01_1797377398893888600.json | 392 | 5e7ceccbc048bb405073e74fbf838a0fccac8c321681f6dc0b4e689ed3b080a4 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r02_1797377635645266900.json | 393 | cabe5c26e4b96436795deb81847789b2a2f906d021c287d0cb266161dc8f6bb1 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r03_1797377869341335300.json | 393 | f692e2d572042df86d225acfafa89033aba5fad9b98b5b3562e322f5d4fb6ae6 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r04_1797377527990749200.json | 393 | 28b1c3ca33b93b991495ebf4cf6270df330e83f9c16a9f97ef67aeb74dced724 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r05_1797377940917097700.json | 392 | 0818d04c913b791c8ed0e05732fdff53b1fd79b6a21fa0820d9161cfacb457d0 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r06_1797377486407645400.json | 393 | 4e7038639b24f9264f6e26625ad84614de2506150770d0ebb6287ae039eed70c |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r07_1797377464130094200.json | 393 | 444a72ca05a08dbd70527879eda57ef392da9d66132d401997fba19e3ebee30d |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r08_1797377545489776900.json | 393 | 7e86499e3177159df660978eed6ff52461fb7ee1de2a3d027b2706e3bae7511b |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r09_1797377787806222800.json | 393 | 290d2cb178e3b6382b19668962efe462c4327c1b9840f403a1100a99e6cec95b |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r10_1797378004773836100.json | 394 | 54875683e5e55b09f7a197ded2246be0ab725be18e213f7943a8fe3709923b71 |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r01_1797377418424051100.json | 391 | dd8806664dc4b08a59ca3f7800e7f57e58da93985664826d4748578db4d77dc6 |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r02_1797377632803261100.json | 393 | 62b10b923c627c1fba0e7fa2e621bb5590e9b8e930f8d2b195f604780b322f9f |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r03_1797377626728193500.json | 393 | 5cfdb88ca9685511fb4e690fe9aa870233f98bdb35779bbd81699b8932d2f70b |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r04_1797377750495514700.json | 393 | 1604438b60918154de04e7c88991c7222c7068d800e0ce858808400c52509b2f |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r05_1797377639937204800.json | 392 | 0f24ab854b646baa6f8c722f19e332faacbf6cc7f98ae22bc31c5ef148bc5966 |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r06_1797377577406066500.json | 393 | ee20c94a14bc3b5692ba8da0e95f37ac4d9d44f34490ab0f0e8cc643b4486238 |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r07_1797377984425020400.json | 392 | eb9f2c6e3be424dba58f1497ca74cca9a91e8488273ed7b014a947083c9e80fd |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r08_1797377960760169600.json | 393 | beae3bd4944a242f0c80e80d39c0e9c5294011ab09c2504ff21c4a9491a1bf07 |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r09_1797377734709126200.json | 392 | 7d5e76bf5fddf115cf57bbac01b3178b3104a92bfc219b183f5362ae456fc57a |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r10_1797377532878464600.json | 393 | 6da1818ac63862d07c61405e9220a6afb71de7148c49410870101f3aa642534c |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r01_1797377404876141700.json | 392 | 85046d307fb85408f8d4790be50ac077e99f59e51e468c1378b3e8fb5d270f25 |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r02_1797377795793779900.json | 393 | 4f0b5d9020fad121a64f3b91d5921f1a8d0b7a0bfd43af2111873d6c589e5181 |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r03_1797377705850124300.json | 392 | 30e2f7e4265e22205cb32506c8b0f1a453cab3813b00eb1ae879994ea2f36da1 |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r04_1797377738944854400.json | 393 | ff06e4da8ce88422b447516266655f417413088a36e591806957f00f77d27163 |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r05_1797377700175323600.json | 393 | 38e3dafba2f9314c270a2b29715278b86fd0a4f44d5eb640632f1ca1cd4234bc |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r06_1797377974390379500.json | 393 | d1bb91159b682e22f8ddc45c309bf86677ad37ca182a93b9846aa1db2b34de4f |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r07_1797377660230389700.json | 393 | a2eca454b5a29db74e67981899a26832255645a9b92558cea8491c40e465b4b0 |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r08_1797377724238351200.json | 393 | ec796f334949a21cdc8939d2b9f2508a56bf5533a6cfae2caa2e5f30cb1bf4aa |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r09_1797377792424866100.json | 393 | e41ad6e1b78e7bd1c2dbfbb392b5ec6b08d5eb6b9daa23f02186a65f16808d1c |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r10_1797377672992765000.json | 393 | 8371242014f47aa28cba70619472849fe6684320a5afee3d27751f73ab2c219a |
| attempts/F12_EN_detailed__greedy_48_1797377350679127500.json | 397 | d5d7b414b5e4d4aad824d47714052b8592be48b0aac6ba8759e47bd36b5248ad |
| attempts/F12_EN_detailed__greedy_96_1797377366057080300.json | 403 | c856987999a0ced8deca8e3be56199ec8567a6f6e08e1a9b0657043152a4446c |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r01_1797377394415637800.json | 395 | 691c65e3106173e19c4e3ee2fc7ca23945ab407187d3098019d2907f4acaef14 |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r02_1797377485531357800.json | 396 | 29b80283ef0b24cd2bc33d4b66ce8f6e544524820774bcbe6bc2d831a9f08c2e |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r03_1797377935054880600.json | 396 | bb1a9f1cdff6bc1d5b915374b0d0786a8416bf3522023d90b77677888d4d3819 |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r04_1797377970548665100.json | 396 | 1a37b993c867c5f5a11169490eda8dec29f57140f2640378d70f082264674fc6 |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r05_1797377982888883600.json | 396 | 0ef583a7f5a654f6a6d2c76b931a0e8d824ece0aaf56b6a90f5e0998eb5749d5 |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r06_1797377902904810300.json | 396 | 4b773bbd8e49f054c63f79dd5c3eb5162bba1ffa0a96ce0a7104b48f61e9c4e5 |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r07_1797377655380656100.json | 396 | 4f4c020885b8b801f73b74c37dd3d1dcc287fdf35701a9f15008324ecd3b1120 |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r08_1797377883475100600.json | 396 | dcd5cf16a493397a1252c4b6f0b957f7aadfa4ad370f21996d8cad24bf0a6cfb |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r09_1797377702692924600.json | 396 | 8666342b0cd59eeb544d33f89f3f10da7e00849f32e41122f589d4338ae0074e |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r10_1797377904827675200.json | 397 | 96e96ceb401c561d0f50e75c0edc1294bfcfc467cdd717bfe118cb966d78de2d |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r01_1797377391321032000.json | 395 | 914e33b6ffbc1f5385aa51e848d445e2653e22f269ffaf928b6a8db5924999cf |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r02_1797377943631524200.json | 396 | c669e826859aff1936318c57fc92cf548231e7d465547b459756693b93314fef |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r03_1797377580541141400.json | 396 | a3becf57c4ad98f2c9ed94fec369ce6543382d0de7e16da3a9a4bf88bbbdba8c |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r04_1797377676942851000.json | 396 | d55c6e3cab5e01636d140c0ec4047bea4be46832692df95b5159816d5e8c9e4c |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r05_1797377513185627800.json | 396 | 3a451aef29c4c0d1c041039082a24e2f29e56d230ad5363e7bb3f5f5a67fc23c |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r06_1797378001676127400.json | 396 | d3504ab70e70dc6b397a6cb269012fbafefac7028d14b14d7151af985fb707cf |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r07_1797377585745011000.json | 395 | c6636d4b869c2f5f49e0d06ad0528513dab8eba7a48dda0cdc4620753ee6e43c |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r08_1797377601159004700.json | 396 | 63f650565db8838872047b1385eab24c1be18c666f601c988332be8e822d2355 |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r09_1797377530542563900.json | 396 | e4c02b672565e1d0d56898eca612b8f0743d41cdc92ccabc0476ef0dc5349add |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r10_1797377600425772700.json | 397 | cdf0bd64424710851a20459ddeaf50ec40ca7c5287561220c336895dfaded23c |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r01_1797377414842114200.json | 395 | 87bf3f7f26f57bdbcf23618bd8e2ffb477a709fdf967d8ad7f1bea9f01d055ec |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r02_1797377717485029300.json | 396 | ed87c8ed43869e40cab82db39fa21b0bbdb943e2605ea4a402be0891a07985f1 |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r03_1797377922408508300.json | 396 | 5cd96350435e054d66c53a15487c8ce5a1a83827a0f82fbd63e326c3b6e27bc1 |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r04_1797377542119947600.json | 395 | 76fa7cb4760a71989725244cf51699cd33a2d398ff6434dfb4b521c53383d110 |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r05_1797377505122222500.json | 396 | 0f280b630d818135519f6abe08cc3bb93c79b754ab8ea115a55b82db1c0d1d25 |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r06_1797377932395081300.json | 396 | 0cbe2221f7240adf06fd9165ec138a9b73c046aa19d0d71f62225cc82b2e1db9 |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r07_1797377723675616200.json | 396 | e60641e018321d9c8caeb13006b6a5a555f59cb3df97db1d992b6ea122c82f8f |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r08_1797377905688612100.json | 396 | 15b15be53b4441137c9c1d3be1616d3d6c15be238f642c41c16b14dc5ad283a5 |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r09_1797377934071739500.json | 396 | b3b20c9e7931cb011d1f551c2600124193a09ce57598dbef1e1ed2fb5d8fe4bb |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r10_1797377540024670500.json | 396 | 59617104f05b9dcd128baec99c5a7e9f695455f3019f395f77f78444c81035e2 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r01_1797377436874621500.json | 394 | 050beb2b11583dde2d998f603cdce695196b482a6af08ebde3a8356f1cd93ae0 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r02_1797377610564174900.json | 394 | c3918439edb42edeaa155ea3d520f7a4dbeac4ab19298ee321e461fdfc382716 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r03_1797377965467000300.json | 396 | ef688d296954f4731e978f57ebf8663862563f35863237ebc31fb707ed0c6390 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r04_1797377563683584800.json | 395 | b932e4e7d00f5bc96de7300a7919eb963b588ad130352e4444849e7862c55332 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r05_1797377815336711300.json | 396 | 19c072ab309629452d9f5460ffe3e73c50c1f793690171b80176c4361dbbc08f |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r06_1797377929830400200.json | 396 | 7a0695f05cc8f053e757e2cf769e5e65e9b36649d8e62d99024c52601a5bbf43 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r07_1797377834239428500.json | 396 | 7af24d999a2cef319b981aee9a64d70991073231eece03524d64f65bc40b00d8 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r08_1797377672614180000.json | 395 | 92e19e9b6c933daf94676796a95f21c42aa773fc9b29a59d389842cf77740091 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r09_1797377690475761200.json | 396 | 0906e108575ca8d23054ca745d986fb05ee71c7836588cdcdf19ef991824247d |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r10_1797377574585997100.json | 396 | 8a0eca686aa4c1ae3b18e57589039819c125167b66062cf373856161c378587f |
| console_full.log | 21598 | 5df40e3627d9672f26b6ac6dd5574c794b941d6aeedb6ccb8a31ebf50c616a04 |
| console_pilot.log | 3616 | 168d3b7a43d5a89f5f4ac73f82ff9a63414a9d79169c48996081c6f1d37154ac |
| figures/D01_H_vs_T.png | 101357 | 4e517ef3fe9e821df8ff695e837a56cdba75edc82e6edc864ae3be190462c241 |
| figures/D01_H_vs_T.svg | 42509 | 412c45f40a7e3990b9f1ca352e97d4962da51c18f298b22ca4c38697d8e0fefb |
| figures/D02_k_p_interaction.png | 55444 | e294403c3a5df26846b2f7e3e7e2d23c8dedae261e23de5a66c1d83e91c201ad |
| figures/D02_k_p_interaction.svg | 70546 | b5a930b64f958b14f42fdcc87a6f9e122c90ea043b6533e7c979d6f7a1f747b7 |
| figures/D03_H_before_after.png | 57582 | 3b19db6daeeb22ec302c9404c226bd59bbcaea5eff4537c3586554ff8a50e526 |
| figures/D03_H_before_after.svg | 105498 | 18cc16f0d099ab0acc21c57c6be38d27c8d35de5249b63aff668f073398c8478 |
| figures/D04_derivative.png | 42282 | 575d87d9b7958d065e9b29890532998d329d43cd2d95caa9de4964087df9b8bf |
| figures/D04_derivative.svg | 45177 | c60f6a2ba3e43e083224f455f62bd995be46f4605be0216265e6383366521562 |
| figures/G01_tokens_boxplot.png | 129382 | fdd85eda021d62fd0937d352cbe697038f0a07dd5a228bd06feee121fad2fcc8 |
| figures/G01_tokens_boxplot.svg | 179837 | f709a92417159ba9e4387017af79904659076453ccd03f75f7247dcad8dceafd |
| figures/G02_success_heatmap.png | 91568 | 215c34abc38b1bd9c6f886845b27f2c9538e169ccccb74cfa7a6607641368cd9 |
| figures/G02_success_heatmap.svg | 86324 | 364e1c3426196dfe430df02c661ac3909517754bcab3f056909473a05f342e4b |
| figures/G03_trajectory_entropy.png | 60575 | 7969956a4c112c3c95dbd37f1cad000dc754f6a028e22b79cb60564b6dca09f0 |
| figures/G03_trajectory_entropy.svg | 123399 | d8742a20bf2aef4886fb4f5f0e82e121ab0952c4b30bbac8e850d43f9466b060 |
| figures/G04_pareto.png | 108799 | 3c97f41a8392c14af0dd44d6f36313f12fb98584ca19d55ada94bfc4eb315ff9 |
| figures/G04_pareto.svg | 81111 | 96177b8ccbf97b7f70da16f98c7f26a9495bc4af118727a4c0635600f12ca96a |
| figures/G05_contrasts_by_family.png | 67459 | 81e9532a54ba6c556ee44e518f3a0b9086b8d20866521c6007b2caefbcedadb4 |
| figures/G05_contrasts_by_family.svg | 74472 | ee8664440b8c80701f80617b60873ca8373da4d5ac6d62b7f5222816bd823c00 |
| figures/G06_cap_48_96.png | 37791 | 42a8fc1314b0b504b00297a2d30e059d5e508f05a1358f6cd33e5732dd2c4b8d |
| figures/G06_cap_48_96.svg | 36198 | a26aa526bbc942fc7346639295f095ba1746a7e14fe7d65eb87fc08a4e2bfa45 |
| figures/G07_variance_components.png | 35855 | ace496c27ed47d5b7732dca16bf8d61b8caf85bb677f4c4726ba5b673b441f94 |
| figures/G07_variance_components.svg | 40180 | d321ff9d4714ae9279639adb9e1ac1e3fce5b3901eeac50a76b07a15beb2c786 |
| figures/G08_outcome_composition.png | 67798 | 5c03bae00c36f5b83a6afc2948e96fef35443e3b55952f5bd946ca81c08ec5b8 |
| figures/G08_outcome_composition.svg | 144154 | 85d761eed8a5312d0dd57f2817f526189ec4cdd28c881c739e04e023033873ca |
| figures/G09_input_output.png | 48340 | 1bac003f2cf937afc5ef568b5b1a49e8db3e133dd5757ae6d10728e26b98e9e7 |
| figures/G09_input_output.svg | 49776 | fab5c4e859cb44588f354fc51185edfa8ae4dd31f8f2825609562f6cc35820f7 |
| gate_final.txt | 6186 | b2dfd73b5ef18921ab3a158a3d44f4813c16807035eade230012bd9b5bcd5208 |
| gate_pilot.txt | 6414 | 0cddcdf400515cd9f139673cf5df0eb4b495151dfce561bb88d36076dc72eb4a |
| plan.json | 156866 | 444fe3425a1215fc46fd09939937f78302f25fe8a25a92759429efdb1cb4bd46 |
| profile.json | 4629 | 09de910ec23cc5f99aedb3f8e3b7273a6a8c1f505a8c11ef5bcdac795ffa67b7 |
| protocol_ENVIRONMENT.json | 3913 | 06d8898911437fe141dce9176a4e7365149578ca4d05fd1d11099c454eb60c06 |
| protocol_FROZEN_02.json | 5164 | 32690b3f24fb7e2b4fcd96e6c2e099b27d3f71ab7b696d5e9c6df75a8fafc37b |
| raw/DOE_F07_EN_concise_digits__greedy_48.json | 4114 | ef411ff88e8d5c783325795b3df07e95a8b141811a6eac8c58b2fd3a67ba2df6 |
| raw/DOE_F07_EN_concise_digits__greedy_96.json | 4120 | 8d0dcde79a4893871076a67d112f3cf19e0e3acb2e2fd7b1b613bba5831cb37a |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01.json | 4253 | 72e65108e90d4de0e80a94d9912938bf1d9809a1d3af65a7be9c1f56f2d5032f |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r02.json | 4257 | 3d68e9491d9687b6bc8cca4a59ead70dfdca85a65e4bff1da544d241eb39bd73 |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r03.json | 4256 | 71dae3a43eeae6cec0a31858343003d217feac4a8760bef62c528ffd8773f929 |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r04.json | 4254 | 2217349fa36f31a7f847b8ebc546460079ade86970cdad986920e4515d37a8f9 |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r05.json | 4255 | 0b55a7463d11e6d2556fbb0bed55062bfef1e279426413c2e0d224b686db5b0c |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r06.json | 4253 | ae3c9660ad6420dc90162e385fffd4b31144d96beb9bf165b9e46adf9a4afe49 |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r07.json | 4256 | 6ad982e82eed36de93169583ab293d5f050505371a0e66334f8f818e961bd598 |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r08.json | 4255 | a3ba5a4817b702bbe352018894ed69fb20bd449ff9580a92ac4dc7d150ff638c |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r09.json | 4253 | a6e01eb0683859790fcce15f60762228a65f41f2f15b4e99ef1428fd8b05e219 |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r10.json | 4257 | 84d7837c6c921a2c472057c49bd07f79a0e4dea7f4f913513474cdd2ca34ec45 |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01.json | 4484 | eead8c4dc17a1676c929bfa80afbe743213d94b3059f2ad62099d7fa6df6a1d5 |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02.json | 4487 | 917e29a5446e0cf8df992e6f59febb79f8d5da2652623036f67f1f41c43b5611 |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r03.json | 4490 | 391cb1f1a8091b0e9470422125fb02c17fd657be59e4c62f1ee28730b0cbee25 |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r04.json | 4491 | 547bbfa7c015ca6a0456f2ac9181a394777c4289ced74cc7320d0ea0ab83b435 |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r05.json | 4489 | cdb36f7c391bc03bd622636fced9f5cf1023eb868b8e8995877b4f8344ab8a8f |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r06.json | 4489 | f4c74c89bcba0a59cbed5eb59f7d3a30c1c28e6085ea14e7d4543ea5c2218c2c |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r07.json | 4489 | 593458250fe7e23c929945ccdbb8271548030b3401c2aa5aa48088db6c4df058 |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r08.json | 4489 | 289e50bdeece84d48f9fb42c8ffa3bcb32f3d9d2ced5255a4537bc8eb5daee1d |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r09.json | 4486 | d48ec1a1ff919ecb883dd894bd2f143a7836998d9e7e0476b317bc3405298cfd |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r10.json | 4491 | 96d09a19fa3c81ded339a4e30545d5e3dc7fa6af765d1babfbcfbef15fbf2649 |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01.json | 4382 | 11b0cd657be97cf833636c23163bc4bc5ad01a9681d94422677a2e6e1d0942d1 |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r02.json | 4381 | c7851b2767eb950921310193818488767bbacf815a80396db4835dc889026f05 |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r03.json | 4384 | 3563f1fa9127ffb7408ad6d8f83d933911bf24cb6bc2125d05d8f327f98045a5 |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r04.json | 4385 | 7afb0fc51a1df4581120e4bd44f95689559aa3e1ab0995329face45253e25f07 |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r05.json | 4385 | 268de591b354776752a22d9cb6b792137b45260634e917308ba850d9b1a50cee |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r06.json | 4383 | a51594d350008a6a86ab148c2a2e62fcc5610d10913efdece308f686c1c41787 |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07.json | 4384 | 4e08fb7a4c5fbc7e791c277177affecb54fcb74a691e0cfa70bf537ce8d5696a |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r08.json | 4401 | d5a7e8d6396a1506aa12248f0f983e93a3490245a19f6650b5acaf5adce5c9aa |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r09.json | 4383 | 3f0c2433df5bcf02d65cf9c638b03f092859ca0150c06ab78fb637c6c0a53eaf |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r10.json | 4401 | 8d2e459010ff8c49fb00c8446d08542f96e17335314da8197201ff4e459ea093 |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01.json | 4410 | 12705cb241635fa3e859b44b5e21c83f1dc9dca7a60a8be73b1ac69ad14b09de |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r02.json | 4411 | 5952a2fb391211e4ca23cd79c20c008a26fff6793c7572c50916a3dcbe6cfd2c |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r03.json | 4410 | e5800337509a0c97e7c52c0e421891998a45e946e6b0b4ada68da52ac5d5df29 |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r04.json | 4460 | 7402eb19e9ab21501048efc02750e30a2604f6cf65aeefc356a1d46d46da229d |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05.json | 4409 | 0c60c1214c496f509bdc96454c40f1537ea7891a0ad9c6b3bca716b6ea60e147 |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r06.json | 4410 | dbbbad2c67f34b6818b6b268c7cb093cc8f416aea35e53a350675de6ec62a7bf |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07.json | 4411 | fda0c6e574679e163e885bf56128080fdada46819c1037786b5bec0092968ec6 |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08.json | 4408 | 152b76bef79ce234af27c19ce75a1a377e6bc47d1c8440a1b9cfbf7c153d9e66 |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r09.json | 4408 | 6f0c066a61b74aec7f1829f4cd77f5fce26a684e225f76547c8e06fbf28060ec |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r10.json | 4409 | 1231aaffd023a19fabb674a19415de39120096f4715048f6c5cf4ea619eeba6c |
| raw/DOE_F07_EN_detailed_digits__greedy_48.json | 49307 | 0d179d1609b6a99f96bdfce22548e582ade447ab10a5bec64782073cc52d0566 |
| raw/DOE_F07_EN_detailed_digits__greedy_96.json | 75823 | 799fa666f011b89b38b423e5243425ecb17094d5cd6f9b59aa3981577bff1a76 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01.json | 52637 | 79cb04fad419cd5e381e548b6d461f5cacbf3a0a64cf71554378251540e83197 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r02.json | 52600 | e24e2e15f692b3bbc72ea7c8f434fcd0a344ef78c1e071e5d94c10e990dfcd9f |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r03.json | 52599 | 104691333d55c84efd39c6ddb5fe84d18166f120c247b6c04c268cd169dba257 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04.json | 52597 | 2701f26359d49af4e40a939bed837c6bd4a26afbafb019b7810244c01d9cdc11 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r05.json | 52636 | 38d486af289f17c39c98b111360a30aee167c8dea503c008bcd960b9e425da1c |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06.json | 53007 | 13fb105b4d226118ff1cca6ccce57151bedafbd8b00763f55a0581095521c8fa |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r07.json | 52599 | bc7a118a048902b36ee5b064f73eb88c88a90e47ab119ef352868b1d8c80fa11 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r08.json | 52638 | d32111fb869b13b1a484abca1e26f60a0b1897f955c0127c340e5c13fd0398eb |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r09.json | 52596 | 343da4487ac9f498041a520e80ee2984cab17049206a310ccd78d32f3f6cc3a4 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r10.json | 52758 | cd6e6931047c69f951fb02ee4fb4cf796200845a70cce43c8b45a0df736e4313 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01.json | 55500 | 5641438f151576bf14759c2a4bff7bd75a9c8476d0309ad8f48900de2e704d59 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r02.json | 55391 | 04715d5afbe2cc02e115123e90921fcb98ef069f89f379d44a5f4fb2bb621937 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r03.json | 55502 | d1647e465f4aa95f417f33bfc58f99402d12dccbf4ff9c679a5619571b94b962 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r04.json | 55388 | a701b8cbf126f9e3402ad6e496b4714fa30c3b7a8f97236c02c695a9cd1ac532 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r05.json | 55390 | 1c536f9f59657c05a1d09820e8930ddf9aa55bc83a23da6d6a566496ea9c1458 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r06.json | 55390 | bd577b38d2f7be7a93c9b351ac7daba4c8119c8996cee851147e726f6660cde8 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r07.json | 56024 | f088425b91ece9e783e482c9ccb6cc9a053ff11cb02afacb7bed6b7f34f09146 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r08.json | 55391 | 3dca90637358933fef5b7e687303db6311818a7c80278ff6a1eb4acc896c9903 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r09.json | 4496 | 85ead0ba6a025da85bada228fb8e5588e6026366e2157b883ddef2b4a5b983c0 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r10.json | 55441 | 26f23c6e46b68d7a7ec2a3a8ad8882e5fc8abc269db92f21d0bcd1856dd3db12 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01.json | 53705 | 9ec1df5237bf6e1cc4a5e668e858cf64ca21c8eb4959521321cf91dbb5f2b4bf |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r02.json | 53434 | d78c6af45e933753e93d36e76bfc465372027465beaf85c10c3b2a972a585607 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r03.json | 53468 | 59ab9cc650c4215957e12aa8219342f9324f6e14870c1ed2cd9e2e193d006e26 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r04.json | 33104 | e8cef24db8ce215e212b5683d446f189f99d33dcb6ba1ca8243beb17d2de048b |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r05.json | 4553 | 3e2e5d629bcdf6d9d2026f72e77fd3afc9903d34b3914bbdf9625be95ffb2176 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r06.json | 4555 | 139ef039ba98756fac6b4ce9368c53c22c192f19b0dc4343cc36db6b71afccc8 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07.json | 53662 | e98a2d53658ae3fab47f55b03bd331c756aae1db5c17e50ce918df8849e17652 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r08.json | 53735 | 5ae0d169872f334bd25fdc4c2a84160c89107b417f708c9008304775aa6e455a |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r09.json | 53499 | d1f951339cd3f5bbd4feaeb23369a175e22d3eb06fb6ebf029066fb5d89ba382 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10.json | 53665 | f80a55f76a05de15e6228d33533c9cf3a6866c2824acf9107cb4235784ddb11c |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01.json | 55923 | 63eb2642306640f7fec1b2c228c6ea85fe357ae0f8c61ffae82993240b5d6cdc |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r02.json | 56388 | e766111b8928b2d299425d4cb0f860d6e4b8a51292a2002a3867ccde7a281487 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r03.json | 55686 | 136d99edc2dfeb904ad2e723d528ea042a716ff4a81369674af7a4dadeefbd8b |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r04.json | 20074 | 76ee1929417dfeb9cc029f60f438c1b0bc80d30b48131f3da23cb8c5e58a17f1 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r05.json | 55617 | 8061c235777edce3f0848f51fcad4def2252edb50ae02b9ff3b17642d8eea0b0 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r06.json | 56103 | 1fc825de34d68e4cd3529e801cd4197e4581bc0b15dc8bae834cde4392cf0942 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r07.json | 55800 | 4eec0e907e33f2032bffd230b8976d95f852152caf59fe113f58dc07ea089ec7 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r08.json | 55768 | 958e47ef8cb7c471211fc2c779393a7bc2abe98fe77d8455767e898e60495f16 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r09.json | 4557 | dae10f6965a5ce094088ace052ab409b5a00026485d42c3b86899bdaf1bc9130 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r10.json | 4557 | 21e6008fda19d404eac8f50bf348f673985faedfe8f317b2bdeea99fdb7a1cc3 |
| raw/DOE_F08_EN_concise_digits__greedy_48.json | 11861 | a83127e16fcbc9f3505ae132cd406eb049fb020417e5143733f81a148627dfbd |
| raw/DOE_F08_EN_concise_digits__greedy_96.json | 11865 | 223abd9970e896723be9e99946086c02ea53857c988ab0d4a023934b47e2815e |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01.json | 6428 | 97e2b41c95ec1bd679a6d2cdb7ac5ee4b153ce463cf67c15e267a32255b1cbdf |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02.json | 12647 | 844ced5bfed4137d810b89cb69b36928c611c9e32e55eebabf90657bceebfad2 |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r03.json | 12645 | c45661e5bf7b72bfe7185900ed6ea6ad6be643333a1aa6570f868427cc3db5e9 |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r04.json | 12647 | e9a6777dd36e1fed8d418b4d38d0f85e65f01ebecbb44e5cf7f2381e7cce7a48 |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r05.json | 12645 | 6f4bdf1a9da86aed8fce399a506417b25f11e1dcbcc84dd45f0b4a8edef0b507 |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r06.json | 12646 | e36cbd9c5b41f17bdb0ce237125976c9350ed2559968ebe434927832114625fd |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r07.json | 12647 | 51f1aceb68ee9ac1816873b794adf628cffe50cd915fdea84fa37ee3463e67a6 |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r08.json | 12647 | 1a25c6b832dd389e195d158e536f8a37e54016f07e8455ac00220c70f60392d9 |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r09.json | 12646 | 8e69e53170abcf046b9e01cf25b9e1352ae6f93c18165ecda986e7816266fe9a |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r10.json | 9656 | e82448e4fae08dc453d4cee571c03408377b4a61da3960b286998b4a5db24afb |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01.json | 13058 | 94912437709f49bf1d4a5d4bddefc4821133cb0b0954fffe4279e896e25bdb87 |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r02.json | 55169 | d0358bc54533ecc1b8561891dd5aa2e0743834e210c524128d256ba37f964121 |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r03.json | 7730 | ef83515e4b066271d861277adfb4344facb078847c43d2fe0c0a2888d72cc5b4 |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r04.json | 13057 | 7fde80b87ed9199d51c7ef300ba3c12e15e97a1ff9f92ec28f06b43777414e0b |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r05.json | 13059 | 1dc980ac01dca0928a802e26848fd5f5523a5009f103fa53d5b783370bc05dca |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r06.json | 13060 | 13cf16fdcc772b18d929693099f864e74efa1525290eac00c072676331ba446a |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r07.json | 13055 | f1e5f637ddb624418bf95fbf98d452874ba6a97ac1380552cba0b75ad3b94e11 |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r08.json | 13059 | 4db4e6bb1589b4c5bc299b3d872999ab1200f34c5a83f6205a63c463bcbac9d3 |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r09.json | 55211 | cb1461f84d3eeb816d2eb504f9166bf585446e66782eff0dea65dac7bac55840 |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r10.json | 55395 | da11d7e33342db39501e145bde770c5700ebd3dc890de6b62054f8bf1a2d094f |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01.json | 22770 | ee84923ff07ce075897c3cee3667017328e41b71bf1e3de44bd5e5250875b9eb |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r02.json | 7476 | 4e0a973f1ae6145709e53097615518d8f2f2f8b47741dad30f009d5e44a09dcc |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r03.json | 12848 | c07686aaa2279ac7d519f3acd130e111222b752fd27d209e6c3f21d946ddd7c8 |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r04.json | 6639 | 14a49c0ab6aa8202e3ed2dd9aa9f4fbb9e020b1d2b549a9bcee461257a9df3b5 |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05.json | 8627 | ea70ac22dc16a6b8df19fb1e4b4f505e51b509cbaa34067047bc2b45fb5b2643 |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r06.json | 22231 | 3dc247a13cfcb9f4d2f372f982c00bd7df71e3acd0aca01a7fe0058722ef4504 |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r07.json | 22117 | 1c80326fc0e0f44ac776ff2095de1fd0397a41b200f860bbbdc1c5f358f24dda |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r08.json | 34167 | 2bf82b4ae83b70f08afcf4e8aa29262ea18889a71f0738f5ef2ffb468b5b1a7d |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09.json | 7474 | 3764d4a570c44f7743b10b22e8f2bf51f9d3a739c8d9976bd60013cda7039370 |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10.json | 7474 | b8d70889bd24e1714c2e15c3e01a14fb38f082f81601fe162a1652ba0e12bada |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01.json | 23025 | 3f3bf6652b6e7e02921a9ff39ff027e2b510a19b4b1930f86bf3b0fcd6c9c098 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r02.json | 12103 | 54d2fe37a71168993c6c50cfad29da176627f744111a2a0bdf07961b30479c32 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r03.json | 55018 | 72d7d323ad4ee93b6fadc693d310788cb3a25edc2713deeec958a0406fb61baa |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04.json | 55173 | f4794753018d0d1e6954426f706d70862a9fcb1e80688c6a52101ec46e696e2a |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r05.json | 7682 | 538e235a675863111e19159e905612101c5b6432565b5219685da818547e8753 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r06.json | 22965 | 2f3149fe936c2a79f8b7c844608cb63f986b86b9af9f554f9e6b360b60b97c66 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r07.json | 4417 | fdbc71ca63595bb429a5df7f39f39647afe81b6933a918d134f781f0c68be885 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r08.json | 7685 | 89b531824176dff711cd53a64beb0992f029f52fc74c09b6eb1b326baa8ab7a6 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09.json | 4417 | 9829d56eacb1566f61e74ae5a3b5f48edd6e73ed9db84726044e32b81dbbc370 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r10.json | 55561 | ba94e8a2e83e9bbceb364ff0f46d07389d97764ba2e6ac42a6e54e73e9f06240 |
| raw/DOE_F08_EN_detailed_digits__greedy_48.json | 9044 | 7266e0a7273732f443a4c097780a737773c1d21d1f4e0bc916167884d8af232f |
| raw/DOE_F08_EN_detailed_digits__greedy_96.json | 9052 | 48b68e89a626bb4f822a1ed89d9c9a410e0bfa9755527e05e35125dad8d17509 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01.json | 7781 | 842366e2e0b6214b301314f80944844c93c603a4a94ce45cae6fb6467c3e2165 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r02.json | 53131 | 83cdfc1306dcca7da844c2122ac8c08d91618efa46380bc7c5d54d2437740642 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r03.json | 9849 | 4b7196e71674cd93432460ff6be4a548b534a895eb4a273e9420071127331041 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04.json | 22311 | a1616d1d0ae1921d2782d6999b19f39b14f7d16b526dd291b9764f82b56a59c6 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r05.json | 9850 | ebbfaa208c65e9728cf237184ee6b38c2f4206399e7762bd35c53ca3108f55cf |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r06.json | 53173 | de5ba5f56c2c459b8d3bbd275bd89a0428e3b4ca6e5904f861739c78ecb0cce8 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r07.json | 9849 | f8bcdf75f1efe2f4b23e8b7a3705c7fea678f0a820116ff06f249a9b80fc7ed7 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r08.json | 53173 | 8453fa7424e225eed0927deaaeb4ca52503d68c02b9d593191fe1be4109bf0fd |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r09.json | 53160 | 455a0e14dfa2aae6d98dec98fb990e510a2998600d998aaa764dacc66ee85c66 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r10.json | 9850 | d783ab4b01e9231d766f0a4d05054215149d1a484f532f68dc386d636769cf4d |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01.json | 7841 | 40d5e5f06af42d2b19f2ab05777c7be16a7e571486ccc48139bfec132cda7f4f |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r02.json | 55604 | 6428b6595fc9f6ddd87a3585ca617e6a0ecfca84d987019406d1894f8d5a7e7d |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r03.json | 55888 | 38ab422bd599f351fd3c8112e1aa4004a0385dd382ee88b42295bf8eb6f85a23 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04.json | 7912 | 552b02963e06b344717021d0a8da46e3010aa0b9eb0c04174c76cfa497e82d5c |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r05.json | 9012 | b5706ae3ef28fe2b60564c44dce0203f5368911e552c56b46d283038785e7c69 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r06.json | 55654 | 7ca3025d227e6e39eb74058678691ff3a6eaa027272be87a86965c08858807ac |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r07.json | 55889 | 40296b1c351b24ed40d1810c5763f7c8713d664730154e330eaa0021c1357299 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r08.json | 55906 | 8f29dc29d62fc25aa6928048a8fbdf3db16bedf828d47c2112c7a7a3e21d295f |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r09.json | 7903 | 2a06eb13d9c05ca2960d97a55a158658fae77cf2d052beaa105d036561ed4074 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r10.json | 55889 | 8b939d5c4a4c04ea4887984b12e3226b9d21ccb3203df226003400f7fa24fc39 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01.json | 53092 | ea112ccd8818707693c7eee23862ee2cfece864ad666b03f05433e9d56f6f8dc |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r02.json | 53418 | 21913fea72618ddc72e27f4d09748e57441454d98fb5a6b986c0c3bfb8bce7e7 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03.json | 21441 | 9dc94172dd5c488383f5e63e24a470115818dc258203944e1ffc0aa318f6cad0 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r04.json | 9937 | 92fa9c63ecff95a925f6cf389903984cf1bf45fe0393b1cc4797fbcbc38dc2e0 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05.json | 53631 | d76614418edf8976317ecb7e8c2d034f8b647fc77dc579e4ac09fe6cf60aede3 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06.json | 7795 | 5f08801545f58719a32ad702496f7fd1a000f17b5f591ca96ec4b3e02d966a6b |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r07.json | 53560 | 647ab03e22e364dc24b5fb056609047db9442646641ee7d71a71d4e661ad5a4f |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08.json | 53418 | 7565c27a7477f1791d055fedf57af43a0e7ef31e23ef20461f3c6258da380960 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r09.json | 19381 | f2e5fad0ebd87015bc3a0249ec95cd2ee54fd064e93ef080f852a4cc175b8d40 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r10.json | 7804 | 01cf9350075a1b8d6aaf3164c19c4c3706e4759052e92b32653d1b0f5e4f8263 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01.json | 55978 | 6f9376511921777ac19c952686942db44271e9acf9d216be76faa6c2ab8ec4cc |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r02.json | 55562 | 32aafa9d1eab6e46a947fa75604a54d2102922b6c27ed4bd69da35ad11bd1a1b |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r03.json | 17759 | 2408d0f4b83a145878caceb9fbe4e7d79a2113b3c0837f729b0dd561b7efa4a4 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r04.json | 55770 | e5f52945af9d7d59782caf278e855c1d0b0216308000f9d6589660813c780a11 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r05.json | 9965 | 90aaa1a105a4be9daa458e04e1c693f3adfed971c6da85779f549853cfb1df09 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r06.json | 55685 | 4b81039ed9183d6a4f9bf1aa238308452b212b448dab3deaa72a116c30e10153 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r07.json | 56087 | 8c6c8514338b1207b8f42683295aff36185b2d52f7df4d700a5ebf1ce4ed3be1 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r08.json | 23288 | 2d367b48b383a8184d60f7744a5ae8227f77255a0ddcaf0d381abf4f7bd52082 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r09.json | 55699 | 8d57390779202e2e952c044e631eda45614124c4bc2428c24ffdfa7f7c66d7ee |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r10.json | 55460 | a0a8c3acaaf49d87f33e5131494286379e818614d777d649bb72475e7ecfeaf9 |
| raw/F01C_EN_concise__greedy_48.json | 49214 | ebb5ac6ed08fd97e42ccc9cad716a32d9311e43cc85ca850166b8993b2a7c2d7 |
| raw/F01C_EN_concise__greedy_96.json | 96479 | 4266fe5c49d4c1d5359ce6e6f83d96dab85057b23a9b96bca242b0a6f73560cb |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r01.json | 52952 | be52484056ed4166e2bfd0ea1d7cb1b890c38b0ab6509f14e3b4d6a38fe73771 |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r02.json | 52905 | 940a65dddbed51ee74288d6b0f66225cce3c04899282bf20a5d1d0ccb9ec21cb |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r03.json | 53007 | 5581334ffbfb6c143596d1ec518687f12ff738e25b3cad63d6fbed9fc60f6af5 |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r04.json | 52905 | e618deba769f195bf875cccbfa145a92aa920a9d8231d2acc3835d9c94ee7a01 |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r05.json | 53203 | bb5ed34a68ba31e40ba3f3dbfde5ee00cf962688ff3cc8d6b92849ebf6c2920c |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r06.json | 53069 | 8a3b872c713de5fbbadefe4ab251d86993bb4c70e3c22ed5829e1d5a1ca9af43 |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r07.json | 53037 | a7b3b29361d5ad4f9117325aa3b281e9694e081198807be466317529b6523df7 |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r08.json | 53193 | 23457bec33680bd2ff9f96b159532732333a17808291866c1ea5035168af5613 |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r09.json | 52853 | 8ccc5be75093e61e3266dc1f8c9afe0f4bce85487cdf45c79680d3de6dc027ec |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r10.json | 52902 | 45ab2a526cdb0ce2745c212f2130a48c20d1d6b0ef5d1f957c7bdb6179ba048f |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r01.json | 55564 | 5d31f60e1b1fc25da7163b039b2e8277537fad350da1758da9abe102be3b124e |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r02.json | 55504 | 5d56b0d1fffbb5bd42ba647d7504fc0b9ad3642c97a16580ae75cedcf026aa6c |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r03.json | 55790 | 37ba03953961c20dba9f3eac53e95a00ee7c33040e6a4a23bf4461e6d88a8887 |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r04.json | 55669 | 99009520359e46e5c2b55546844b961cec5afbe163fd7bfe6b85201d479888e7 |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r05.json | 55650 | e1701e0aa192c7e9dfc09f46944c0df9cd5ee3c44c45cded4269855a471f166e |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r06.json | 55356 | 5beda9c44b5fc99ac5d80ab4f3b7eaf564816c4d6f556a6e55bbcde519ecaa49 |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r07.json | 55715 | 5ae7308f8821f499105014f74c6bcf57abb49d86c3e631f99d3ea5aa7801c1ac |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r08.json | 55487 | b925e812f856ee00e42c6d33c606dd4752623b089647177a2a375217e1ff0ab8 |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r09.json | 55782 | 407967a2fb5f0a186c43c9802924e281386ddfa02114363ed1ae7db464546a3e |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r10.json | 55453 | 4885614eef3432de8252690ff020703c6cb7a97e5745e26235fd1052eb083d28 |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r01.json | 6550 | 3c3a4cf5e2f5c39e7410249d23af0bbcd1208534f97a6e67c9dcdb0fd0557b4e |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r02.json | 53572 | 0b7214a858d3897da6ac4ab37408cedd1e467c2cd8c6704d12f2bff58144992b |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r03.json | 53367 | 2405233e76bd1e47a0b2db6b4f4220e135610fe1deeefd5e9ad9a018ebbf51ba |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r04.json | 53917 | 90ce986ea310fd0fcaed46ab88fb963d95a873629fec7dbc711711c2d1d14c78 |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r05.json | 53568 | be0757bb1f681ae3bc836420987117a04e7bde509a1dde6350a7ba74adfc3519 |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r06.json | 53518 | 5e09c1abb9c113d1401ccd3e8ff7a0e13daa991c428b134f4661ec64954bd427 |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r07.json | 4415 | b31dbdacfaface847a3bdc72a4a83f8d82c440b8b880f191ecee597d174f786f |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r08.json | 6551 | 80fb5eb4144f93b67fbd42d521580ea6a671320f4951bcb66a4795eff47e0b41 |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r09.json | 53363 | 8d6a699ce9a2f8515d72abc5ef83d59eabc4a57ec32bff99a164849ccf98583d |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r10.json | 4413 | 9ed2b68bb39377dfe36e147f1f5973bfdee53f1b953aea00895b02f46fd04e67 |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r01.json | 6745 | d6efd133a0c2c9328d19266964efae85daa4c4770b4acd9f566da451d548e51b |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r02.json | 5569 | b1845219496dc40798349686ef58cb8ef12f5fde78c8427af125ebca57cdf5c1 |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r03.json | 55694 | 51654602abf943518ea8ced2b258286a0dec59ade8ae676c3a82f33ba6ca1bbd |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r04.json | 55708 | 1dba59b158de8e9aeacbf4151788e8fedf51b2000f39ee6db3ffbe487ad25432 |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r05.json | 55449 | cc1f9cc996a696cb83a8c8639754f54abd56ae7459498918fb6f8bb995cc8436 |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r06.json | 6745 | b8954f5cdfe8bd9fd01cb67329238eedb1088c101a2bfeb012bded7f3f7b0da1 |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r07.json | 55515 | 92c655d0f3e3f4ab3b24d6c92ca02de929e9dbb43cde27d0fa6888920b8918ee |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r08.json | 55845 | c6544d14532c82b86aaf36b8a91d561be935a0367493d5da83e80d5c73fd01b8 |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r09.json | 55598 | 9ea82a8e384bb2bec45c246894c6a3cf9b73a54f7e561741ebccb994c0db799f |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r10.json | 33320 | ab813e80fa47579b3de7359098f2cd8c6f5825563a04151e58e8ccd1f1f34a2a |
| raw/F01C_EN_detailed__greedy_48.json | 6327 | f77fbb8aa1e2ec0e507c4d9e9187c7654637d9f427de26ec465185c713983228 |
| raw/F01C_EN_detailed__greedy_96.json | 6333 | 25dd972c0d1d94e3ccf4528b8fb07e408408ef6736c808e450539d0e0dd7fbc2 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r01.json | 6666 | e3d54cca169f1e4ac078a5f2872bb291ca9beecafea6f658d71c918cd7614c5f |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r02.json | 6668 | bea3f4924c6f34047784673d80ef9924335250ad5f8c9d8a9d7388ca0b434620 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r03.json | 6667 | d4dcee3947c4c2de9bee0c9e861b1650fd2e9c5c66ac59ad366637c1d348169d |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r04.json | 6668 | 2eb31383e5228fa73db727a31c0270aa9bfc47bfa3f529ad3303cbf11be283f0 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r05.json | 6667 | c1e965d8c8b6d8c9f4b09e5e4bc6d578d1d4cad8e590f14410d8b7a1f450b636 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r06.json | 6665 | e46281d673b2b804cb529a0a76c7eff618c15b22dba37dfb75b2e5dffcf71428 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r07.json | 6667 | e6ddf7a98d245d3e4e991d243079a995761f675c7537a12e5802c5a4b3f3fa64 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r08.json | 6667 | f6a3d5958af17c80606e99e5fbd10be47fbce96d2d51616a01e3b5e541d8df61 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r09.json | 6668 | a1a18c6dc6bd04a232515034464cc734cac3d8eceb24ab65c6b31447dd4d8c6b |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r10.json | 6668 | e224e6e56c39d6feba5d6c52daa4eb2321d6123a8539e791e232ea43f907c41c |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r01.json | 7114 | 67567a490a7bfa87123ed0131795394bb01d1662decec416d7ac61c16c637ccf |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r02.json | 7115 | 96d6bc4c0e19c01762f4b3cbe4cff5c6d90a123738ca5839419bc97459399dd0 |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r03.json | 7113 | 7b7888fe6ba917c0cda7dce5f2f05c02f78a9bf1e0c4f14e11539618e1bbe4b0 |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r04.json | 7115 | 0955f3ed8bcbd35d48929fde253323227c320bf2252f42364b4d2b5147363bef |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r05.json | 7113 | 31e66b0d1a7631d789849e0a53ed084f9bdeb97bc364d1c6886737e3b99b73b3 |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r06.json | 7112 | 2c06d629f59bee503f5d29dc0fb5af26d88ec37eed10ce8aa7ab480ebe247f68 |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r07.json | 7111 | 092135c7d252d72d3e57d4048ded98cf2e570e70f89c32e8e126d01e00dbcf73 |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r08.json | 7113 | f1b32726559ee1d0fe789841827e6cdc178304cd807cd57582cd34b01e1aa47b |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r09.json | 7114 | 9eedbcbeeadad6ce77882e67c978b14e347d5ca7e38bcb413b058faedeb98e95 |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r10.json | 7115 | 4e1cee2d37b09f06bb5daf9459c26c975ac14b5be7381b078c2c625c07545c7c |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r01.json | 6595 | 5d43795979740c4cc0008f2459bb2672d916b893cdfbd5dcbda0a67741d1ccb8 |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r02.json | 6596 | f725b33c7c9dc2896fa101dcb6bc3a5d0b713bb4eb8ba165399684ff1742a3f5 |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r03.json | 6597 | 7f419c776bd4bc17ce4bb3291a3641f4858d78f68ab3147b1dfbc30ebdcd1cac |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r04.json | 6593 | 5665e7a14344e5426e72f7c63d0b540735ef97b94edd5525ab2c757d42b4e4e1 |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r05.json | 6596 | 8b03a992d7c5d58063b5d7fa3d6cf1fa43a4cb6259d9b6325f097614243aa858 |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r06.json | 6596 | f75adcac5e144c323fad31fefea7f981881903f4533bb90657deb78d3b3350f3 |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r07.json | 6594 | 7c87f6235a83e94bb005f7e0e0242fad55152482fec2d8f97eaf43e11c545de8 |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r08.json | 6597 | 5f3ed7cfcdc8ca4bf38feae6fed7f4b83be62a90e395d27ae021c64d81030c7b |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r09.json | 6595 | 9344d86efadd3f22e58c95fef3b0db26646b4a70ad3f309f56d36f613d8a1e7f |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r10.json | 6597 | 86625af2afae7566e82bcb919946ddfa46d3352b47f9abedf3f5d468d9a78eef |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r01.json | 6917 | 2c9aa5134d77c9f49407bf46a2464987463abe64cf7adf4ad95232bcc7467fc2 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r02.json | 6917 | a601a9443975f01e4226c03a46efde6157cd05f3ff636e874eb8dad36596f6e3 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r03.json | 6915 | ff6d4deade12857a8b959998fdb440c417c947d848660a1fc2bc437827278835 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r04.json | 6913 | cde81521e422f1ee0cc6955f482fc4c051e2f563c9abae8b17dc88536b9ca094 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r05.json | 6917 | 8a424916ceb4098ae72f27e3a58f002d19278c0bbd9f2e86d9ec826f48dad1d8 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r06.json | 6918 | c84ff54f6a589d8d7ddeddee2bcbac51450d05772ec291eb184e074772dcc473 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r07.json | 6917 | fcecb40ad735279a6a56c49a400e2e2d1cd6a2b720d32c1cd8e7fc7b7fb55dc6 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r08.json | 6915 | d231ad15c5c0a39e7c37a63906724cb4c30746ebc8f8a8838201a3f1272a1b25 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r09.json | 6956 | 6567b8b5587a91a84418da0a46b50861f337da8813674b91bf1cb7729e83bf4c |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r10.json | 6919 | 93fc47e1cb3560a1e6fdd68f75cf46cf040908420032212be17d3184aac98331 |
| raw/F04_EN_concise__greedy_48.json | 15796 | ef9a4ae8b826104652161213206aab617ef67cf1692a04f38ed0e06031f04d56 |
| raw/F04_EN_concise__greedy_96.json | 15799 | 317f00384662fbc1b772647896e5fab490026bf05169ee89ccfc181c276a1da4 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r01.json | 16670 | 68684be3a2ad5cfc533497afb3f0a1990a78c351515e3da02024bf2d41dedba5 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r02.json | 16672 | 2aafb747fe565932bb4625cc52e33af28b3bd24bd182b5f41934e8eaef75b5d9 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r03.json | 16673 | 740097924961f0850dc3c2230f5ad8fde0007e919fee80c0cec2e608639cd3c2 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r04.json | 16671 | 84e0837265823cf36f4a9352028039c983b765f6474c28ce01f99f5047ee7809 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r05.json | 16672 | 866a268c06a2f14a5fb0a317da375e4511e2d3c5b1d7affb9c7ef43a54e7fff4 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r06.json | 16673 | 794ffe71c69d59d939f63cfa7fb99ae26aa69226dc94eca2e875d1fb3db80e42 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r07.json | 16673 | 096fd3c31110ca372acd9b184e10339d5a7ce69c8c980a63ba6e73ed71a62d79 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r08.json | 16672 | 88ec9d89fbb30498f11550d449a6507f72520cb5a778fc6e3c870a327b11688f |
| raw/F04_EN_concise__t0.3_p0.8_k0_r09.json | 16672 | 14bb0906345783aa2c129eeadaf7fd569f2622f0a29c812d2da8972d0f382087 |
| raw/F04_EN_concise__t0.3_p0.8_k0_r10.json | 16674 | 944dcc3038a920c0813f50e833eaa3dcb0293807956bccd002886289103f64ff |
| raw/F04_EN_concise__t0.3_p1.0_k0_r01.json | 17568 | 8c0892fa02d380fedc42d58bd734da36cc74616a4b67d7dd04f13eb503999d5f |
| raw/F04_EN_concise__t0.3_p1.0_k0_r02.json | 17571 | 9336400521f71e25d94d1dc36281a666eff2f86a12d91bc89a3e27ee548f9f0b |
| raw/F04_EN_concise__t0.3_p1.0_k0_r03.json | 17571 | b1991d874ea6890f47e069bffb1d635dee94d56febd4e65cebf94f9f16abdb46 |
| raw/F04_EN_concise__t0.3_p1.0_k0_r04.json | 17572 | dee08c9c267c1792e0228e5ed0b3bda6140c129efc398ff74b30d3f6d988ac07 |
| raw/F04_EN_concise__t0.3_p1.0_k0_r05.json | 17573 | b2a5053f36beb4cd0f23e9c01e76d5bee49d91e90ed8d532f660bcef192d15dd |
| raw/F04_EN_concise__t0.3_p1.0_k0_r06.json | 17572 | 94fe8cc367ea62234a02f4ff232dc700983c52ff35c3168928cd4ee212ae2690 |
| raw/F04_EN_concise__t0.3_p1.0_k0_r07.json | 17571 | a8064cd181b1148674dd648327ba3929592650c5882e4edab84f083163026908 |
| raw/F04_EN_concise__t0.3_p1.0_k0_r08.json | 17573 | 9753952e26666d154757465b08d59c7ecebfd790fcd1ed554a236ce2a95ac12c |
| raw/F04_EN_concise__t0.3_p1.0_k0_r09.json | 17570 | 19637796283f7063b38a58c04976db02f24a59fbe329aa65bced1f2ff2fa1f27 |
| raw/F04_EN_concise__t0.3_p1.0_k0_r10.json | 17573 | 65112d03c82512addd1a469816e8752025c7e09c2e38315d269e2044c9b7688a |
| raw/F04_EN_concise__t0.9_p0.8_k0_r01.json | 16952 | 8e0c809d603011b52f252d6064fe958f71d6ada115f3febfb180f537205cd8c6 |
| raw/F04_EN_concise__t0.9_p0.8_k0_r02.json | 16954 | 2efd94899cf9cd2d91768be9891d8d794a816ae9cd9d204682886387ac6cc999 |
| raw/F04_EN_concise__t0.9_p0.8_k0_r03.json | 10713 | d1a8ba6c172ef0e3b15bb47eb7a8239a7910a7aeee7a3c18dfd6e9d4e0910698 |
| raw/F04_EN_concise__t0.9_p0.8_k0_r04.json | 16955 | b69d8d092179bf2fa5d7a4cffbf84797df3ded7b8c678af2a4949a195c096f15 |
| raw/F04_EN_concise__t0.9_p0.8_k0_r05.json | 12819 | a989588343b411ed4dddf2ad2835750144d8dc61e4a2d590afd5623b8a104ebc |
| raw/F04_EN_concise__t0.9_p0.8_k0_r06.json | 16954 | 6e37efd13e1358c3f06866e6891c4a2b86891033131916ee3f75f770b43e4f58 |
| raw/F04_EN_concise__t0.9_p0.8_k0_r07.json | 16956 | f8c1a309a708ab1723ee7c73298bc8b46ab4e86e71a1c80e633405ffe15fb412 |
| raw/F04_EN_concise__t0.9_p0.8_k0_r08.json | 16957 | 64b12d7bdb37e39744888c269d9e5ab1de27b492e3a033c9e84e5290ed773d3b |
| raw/F04_EN_concise__t0.9_p0.8_k0_r09.json | 16955 | aa95272e1999667d2685e9936788d0fa26ac51b0a0308db7857fc24474269214 |
| raw/F04_EN_concise__t0.9_p0.8_k0_r10.json | 16956 | 16312b67fbbcae7bcf1d44720af1b8a28079477b67a7427e3b86d2343f611c30 |
| raw/F04_EN_concise__t0.9_p1.0_k0_r01.json | 17784 | ac8266872702174c4a92e148ad96ef2606415bc57bf430f1240c3569b66cd4d1 |
| raw/F04_EN_concise__t0.9_p1.0_k0_r02.json | 13523 | 9fe7f2cb4875797676ab9c2554aa740a37313a81b35a5d69749cdc14d98c1a88 |
| raw/F04_EN_concise__t0.9_p1.0_k0_r03.json | 17786 | ae620c80e3f90883f171f0383633a47a2da637a042991ec6e8be7e10163dc443 |
| raw/F04_EN_concise__t0.9_p1.0_k0_r04.json | 11092 | 6b92a0b39a351d6e917ea8c8ebd2a09ae3f984507df9b47b70f81c4360c6e822 |
| raw/F04_EN_concise__t0.9_p1.0_k0_r05.json | 17785 | 9cd90d9a4dd6ef169d05205b669f69defd4c070db4674f9b57a7570b7e11f9e9 |
| raw/F04_EN_concise__t0.9_p1.0_k0_r06.json | 17785 | 2bcc2dfbd19a579f4484f0f59400a33f123e5d665bd8f8501d845d7aa282eb3a |
| raw/F04_EN_concise__t0.9_p1.0_k0_r07.json | 17784 | 695c79fa956b004649a3b53db0d1ba3f8c1b83c26add01f9e81580efc19d917b |
| raw/F04_EN_concise__t0.9_p1.0_k0_r08.json | 17785 | 49323715e617e817a1f14b5ab5554b6ff745d2b492b88a3def6a5a860d871be8 |
| raw/F04_EN_concise__t0.9_p1.0_k0_r09.json | 15551 | 08170ebd335ee4ff48761d9e5504150b37aece5c8820f6ed441d0d0890f88cd2 |
| raw/F04_EN_concise__t0.9_p1.0_k0_r10.json | 17788 | c05aa784d46546ad516288e8f44f80e722acf661f2f9e56a66026b362ef39856 |
| raw/F04_EN_detailed__greedy_48.json | 13956 | 0e8482287e3655601f38b0246da1f98a36f0cd036e1a663caab43caeab076e7e |
| raw/F04_EN_detailed__greedy_96.json | 13962 | bb56b1bf44b429d05afe726a7d44d715d025de9f9905d7b6899654ac0bc108a0 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r01.json | 14715 | f717f5494ccfee7ef7b06482dfe2bb685957c11b739813364d0343e603343656 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r02.json | 14718 | 853caa51b0250e411d39270fd63bb3a0266b1109ad924acccbb44172228cca3a |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r03.json | 14716 | cafb48e2d62a7bc8f9492291eb4599f4ac0519cbf1b0eb51e1bafcc31941f192 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r04.json | 14715 | fcc63471ec8aadd8014a42c695be98f123b381aa1cb01f24adfa38caae64de1c |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r05.json | 14717 | 24bbb1b67936c7b08aed1cb7a1d0e807a176eb60a9a63cc2f083663a68c1ee55 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r06.json | 14717 | fa6d0619203f91b72617e193de14f9a479df2afb436eec5eb2aab6b9306873c8 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r07.json | 14716 | f908d6624b976a7254e44ac0bde92b3ea856cd9d095ac9b7d98dd5a9efb41de4 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r08.json | 14716 | feca6c33075b17235b24e61836553dd2f799def3a2405b9dd91c1c7863731e2b |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r09.json | 14716 | 15339dfcb46ba5eccd4192d365e6c4c99e26e5d57ea8c5b280f5c007b67daf10 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r10.json | 14718 | a0885830734cb0241141c3bdb0daf4d7565ff8192bca015bfe20a1f5fa3c78e7 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r01.json | 15471 | 3029384a9c15f8f22d677c66607bd43cdddf81dcc89a1c3cbc30561aab63ebaf |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r02.json | 15472 | 35ca6be87ae6d258803b396dbc4ffe45b8aa72a8abf5e4d0f2d710fae428a576 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r03.json | 15471 | a1b26584bbcc59667df975c498935e8c358c75ae3b96de03a21092d999867f06 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r04.json | 17733 | 90cdb88fa392399a2d719a7c317faf133f045efa10801c64f586da2fa14c9d4f |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r05.json | 15468 | c2484762684217a179fa613b9377a7383a2864da5cc27f0162c5f7dd45ea98d4 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r06.json | 15470 | 3bafdef33e1acc27153420c39dda22c8dcb50ba82f81818fce4ebc2cd839cd11 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r07.json | 15471 | d1e7a67ef244a1d559bb55037dbd96d17a23951a7398e7c1a6f407b141f122d2 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r08.json | 15471 | 933358f4eda7698f85d4d9da88761523f10dcea789e067d3d393d42100a2e91f |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r09.json | 15471 | 28822e90b9e4b416ecaea1306b47aa021ad51fdbb6499461d880a60a09587c03 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r10.json | 15472 | d2c9ab48ac9e7f4b514340cc203951b83501eccfd3395b053dc69eebb36c1769 |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r01.json | 17185 | 21fa89cf7a3b03d05fb5e9ae291f101082c55a705dc6f964993391d09d4c2b22 |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r02.json | 15052 | 40d27966ba000d8ff130ba6a7083a99b3300f82b87ea5f30dd103bb3d68e7ceb |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r03.json | 17185 | c4f583b5669f5ce0891ea8c5d946c482ba53c3037226ca2e3245adc29b47d8d3 |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r04.json | 15051 | 2b372886f4620d2307f765de84e7327ec806f0897b96694a85c3aaee0962b63e |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r05.json | 17180 | 22105fc2bde76c711cb22c538feb1427f6cfb96b15df225ed6c43bb581ccace5 |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r06.json | 15055 | 2b5556350958b9091f421b142c8a7054080f5803135561c93aac2f802e9c2ff5 |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r07.json | 15053 | 9065848af86a00cb3bf0074157d6e7c295824b563cf873b4863101424cae60f7 |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r08.json | 17182 | e8b7ba5ec6537da16d315f0b5f8c0266869353a6664d0607933e11525263520c |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r09.json | 17185 | a4ca1235cd7f4856e07d5cfb46f74afa3ff3d859ee09c877b5b47b406b4321b6 |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r10.json | 15056 | abd8207871a9e9192d803905131137143f1b15e6641100666d3a568bfe4a3833 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r01.json | 15950 | d571df94b05c666d3966f94a7338c414cd93a74bb66ad41f5b6be2e9c6ddaa1b |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r02.json | 15951 | c6a606ddfab68db9aa988fbd2226ff9b9cfa5e72c5f7191d73f3a9ee0a9bc136 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r03.json | 18284 | 6437cfbbdf997d0627a1d3b03e61eea816b3700ad157a0e975e0a551d99b733c |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r04.json | 15951 | 533b62dd5a84632d33289e32844c6f0cbcda7f0434efda9c9ec19ca87dfc4094 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r05.json | 15952 | 04db2993b5b4b9ce786ad1ae5029315e0b22b5cd9bb462886b1f511228937bae |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r06.json | 18285 | 370c78836e4f98a81d7c49d9b4f1e5cb3e2515e37051c3187c23efaee1d316da |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r07.json | 15950 | 5a7f2a17a245f35cd5d0f22cf7fba8296e2272c6a740c8d7607f778a014491a1 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r08.json | 15952 | 8d9b35b7d55d431931c54d0ebfc6eb84dbdce33fbfc212fbf08309c9973dd514 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r09.json | 11218 | 7332b41381ba76d44fc8bb86b03e02c1eed09eeecfce8da33104f52b7f4e98b9 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r10.json | 15954 | d8631f2f197f3ecff8aaeeb4556f20be2788e54ed3a51c95b59cc787bd86447c |
| raw/F10_EN_concise__greedy_48.json | 32277 | 82ec9e819ad493a5fc60459cbba1d812a5b9f46256a6a3f2789670ba4b851526 |
| raw/F10_EN_concise__greedy_96.json | 32284 | 75c00e00e63661067b7e518b9addb049a07bdd8b397ba2679f72a87e291ea5d9 |
| raw/F10_EN_concise__t0.3_p0.8_k0_r01.json | 53099 | 23c4b795b020e3a08f43faef9de81b240549e1dc3453f74dc0626fdc859eeb90 |
| raw/F10_EN_concise__t0.3_p0.8_k0_r02.json | 45647 | 096cfb2981a27e409b2849529dafd7b39b1a8802927e99ad02b42076d7becabf |
| raw/F10_EN_concise__t0.3_p0.8_k0_r03.json | 36152 | 0e14e23515cf6e5db111f08e6b0e099c8c63b8074a994851d1fe12d58fc94b23 |
| raw/F10_EN_concise__t0.3_p0.8_k0_r04.json | 26471 | fc485251ec5448bc36f4acfb94889de721911fa1c93d4158b00b2081d85f545c |
| raw/F10_EN_concise__t0.3_p0.8_k0_r05.json | 53288 | 7e99036966cd5be9282a292fd7bd09d207e8b9ec42890c5d41ebebd053f1aa94 |
| raw/F10_EN_concise__t0.3_p0.8_k0_r06.json | 53019 | 3d3d076d036e1b2ec282a870ebb1ec9902c2615c64e8b6db5d4f60f4e5a4d2b8 |
| raw/F10_EN_concise__t0.3_p0.8_k0_r07.json | 35868 | d92a6e886dd634a363ec8137a088f5d4294e62f2d9a1b29760e89607445858fb |
| raw/F10_EN_concise__t0.3_p0.8_k0_r08.json | 52905 | 3a0d9f167e68772b9c317cd9c857430458bd1d8004e15c2ba1af0e4f9e03b979 |
| raw/F10_EN_concise__t0.3_p0.8_k0_r09.json | 34796 | 42c2352f50b936e00775f5fb8818de10eed345683246110f0dfe078fd4234e2d |
| raw/F10_EN_concise__t0.3_p0.8_k0_r10.json | 52689 | 92773922a9eb68029aae02b98ad8b992cca33e6527b1aedef551c2314b8e862c |
| raw/F10_EN_concise__t0.3_p1.0_k0_r01.json | 20863 | 7e223e384024337372de4a492276d4d664050974cd4a638b07d465c4a80bf86b |
| raw/F10_EN_concise__t0.3_p1.0_k0_r02.json | 17409 | ea6759659b072c60079ff70bb877977bff7128698faf2e190e8c4b1ffec0e7fb |
| raw/F10_EN_concise__t0.3_p1.0_k0_r03.json | 17409 | e51a6373f428d8ed88a7fcf5941dbdbdae65d469b1978e6092159fceff87fc3f |
| raw/F10_EN_concise__t0.3_p1.0_k0_r04.json | 55699 | 8a5e6e9819cbc6205320cad2856a35dd563f8befa15dfe94944f59e5431cd60b |
| raw/F10_EN_concise__t0.3_p1.0_k0_r05.json | 26102 | e92e46fa8b6813deaa548378eb67f82d9be86078ef14661bfe13d6fea3e4b84e |
| raw/F10_EN_concise__t0.3_p1.0_k0_r06.json | 55310 | faaec8fc6a9116891b5775b49b054d41a62897fc2000c740833987d22062daf0 |
| raw/F10_EN_concise__t0.3_p1.0_k0_r07.json | 19572 | 734224f2a34ec844f09114644dc5d76e26d386b4d23fcd18b51e623cda9ff873 |
| raw/F10_EN_concise__t0.3_p1.0_k0_r08.json | 13195 | f93ab054a6af9ac9c2801fa327199b6b7a94b75f5bf46ed5e4b2bbbb65fc512f |
| raw/F10_EN_concise__t0.3_p1.0_k0_r09.json | 27595 | a1da5ac38dab683d179606eab0642505e815643f81d1e3323ebace8e9df55944 |
| raw/F10_EN_concise__t0.3_p1.0_k0_r10.json | 17411 | a1c2ccc4d725ea243e322162c79c4c3c5575d60a851345f26862e445b6cc8134 |
| raw/F10_EN_concise__t0.9_p0.8_k0_r01.json | 53701 | f6581757c28c913414d3219db299e32b6cf9387d0943d0991dab6e12751f1665 |
| raw/F10_EN_concise__t0.9_p0.8_k0_r02.json | 53373 | c639ff74f1e49e4f8cc6c0ace558ca9cfd1a7bffbd7e526a22fc35d462b43de9 |
| raw/F10_EN_concise__t0.9_p0.8_k0_r03.json | 17191 | 12d1d4c7a7a75d10c275b8a34b6468adce835c23d64228ba0d8a6e36ab5565a3 |
| raw/F10_EN_concise__t0.9_p0.8_k0_r04.json | 53530 | b88f1467d1ed7e9a11d5ed7ab9ec3c6606fab7049ebfff475b2ff731e33ece8f |
| raw/F10_EN_concise__t0.9_p0.8_k0_r05.json | 53198 | 403140bc42d6aab9f1a75c34dc9e6d0a089492c02f45995a6104a4009447a686 |
| raw/F10_EN_concise__t0.9_p0.8_k0_r06.json | 18348 | 0f3a49dac89528a1bdbf585cd541070cd6d36a4caa7a3080f6845003e3387f9a |
| raw/F10_EN_concise__t0.9_p0.8_k0_r07.json | 12876 | 9da8f136f399300b8f4d43a9b174f84dbe7d03e73315ab191d1b3e65320790e7 |
| raw/F10_EN_concise__t0.9_p0.8_k0_r08.json | 53113 | ebd0a2691cba154e9ec940b037177ca8f1697c7cb24e23502f8d7ebbb171d05b |
| raw/F10_EN_concise__t0.9_p0.8_k0_r09.json | 53618 | 06c2da64c4d7f90fec05c907e05f954c451f27251a977dcfd203e66d66bfef61 |
| raw/F10_EN_concise__t0.9_p0.8_k0_r10.json | 53464 | fb2a2985a4fa1989b462e0febaecb313a899e1650d3ef7af991544abefe1dc9b |
| raw/F10_EN_concise__t0.9_p1.0_k0_r01.json | 24226 | a02b0a84acc896fca1130e7879de8356b43e4f1bdb93d1f73b127564405c4e39 |
| raw/F10_EN_concise__t0.9_p1.0_k0_r02.json | 55015 | 7f6ef3bd068ff268cf5480f09d227d9256f581fd674bd4328aaf32f5025b480b |
| raw/F10_EN_concise__t0.9_p1.0_k0_r03.json | 54985 | cc89a37e24fdb5a1397b46cf74264825d9521558d67da0555c4c3aea5418694f |
| raw/F10_EN_concise__t0.9_p1.0_k0_r04.json | 13026 | 9bd9c0388b3e10d50c036f42b85af0fa8b799f744b84f5e6cbbe0048ea02f495 |
| raw/F10_EN_concise__t0.9_p1.0_k0_r05.json | 55421 | 12492f4b991cb63e0c6c20b3af92fdf79e5b5f67beb6153dc33b56813ad5b2dc |
| raw/F10_EN_concise__t0.9_p1.0_k0_r06.json | 54987 | 29846e52d9f2f1687a4e94b546620077e0a21944aa5726a3b5f292bd6a0b34a1 |
| raw/F10_EN_concise__t0.9_p1.0_k0_r07.json | 4274 | e6b38ba78cb94d1ff1e39da07e257e24e2e45505d30373b39ec972848ade35a1 |
| raw/F10_EN_concise__t0.9_p1.0_k0_r08.json | 55231 | 3aca26dc697b2d3aa22f053ff39d237e4a8ad929484acef73c7ae177b0de57bf |
| raw/F10_EN_concise__t0.9_p1.0_k0_r09.json | 16297 | 41b01aaee2928b2cae14b6a7aedf62df3e8c8b5b0e09db65b788765f0ad9c3fa |
| raw/F10_EN_concise__t0.9_p1.0_k0_r10.json | 42789 | 98b3f7ac674ea729c5cc930b3a46f11e698ed23ce11abc614e9656b059f21c5f |
| raw/F10_EN_detailed__greedy_48.json | 4114 | a0d013b49b9362c001b980497ab9abc7665711529151f27aaefc73589d964ab9 |
| raw/F10_EN_detailed__greedy_96.json | 4123 | 86c026635fde3c5bda53654b78aa1218052e794d65b7cf46350f6504556bc314 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r01.json | 4260 | 9f3cb79e7660f88108fd1597063a8e9d5ed3b56e6c4e27c0990da2a6c2ce438a |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r02.json | 4265 | 450c22f173caa5510c933444eec4b627fd7af02164659506479dfecb8ee80d03 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r03.json | 4263 | 0c444ce8379fc2985f7f1a09cebb32fba68868e8c460fc1e840d76ab96281ea5 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r04.json | 4263 | 2884aef0c5a324e39087650a7af336535c2dcfb84fe1a681fbed4323c7039dc0 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r05.json | 4262 | bea78e18f099ddc5d0e4adc451277a187bf7fe1f44387bf944b3e4584909c74c |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r06.json | 4265 | bf9954f6793beef4c93567d0ca918066b9c2afb1947ba3484539aa2b6bece448 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r07.json | 4262 | 8a507878c0bb0e869d3df9579de30e14da69e3b102599639588200a4401157c1 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r08.json | 4265 | ab60d0ed4d255fb995e0f041269b448952e5329e87fdb64b05576a7ce8111bbe |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r09.json | 4263 | 8de19e4868ece37ae7c32ccc4a193c7f264182c1b959416feb32f814a0b424b7 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r10.json | 4264 | 97b6e2da0b304027ead715be6c3e35c309a092d303506cd56ad64d1704530405 |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r01.json | 4502 | 0bbe56e71cece6cd386de2cd7427adb480d0faadd4b6a3107932e4ddf9c7e41f |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r02.json | 4504 | 49a263e3fabe902fd6c25275ddc18305f5da1005ab95dbd5a43fb051bf1d4d5d |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r03.json | 4505 | 4779192b25a37b6e09e46fdabe249fbc9ff8c664227f49ef9ec5ddab32ab066e |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r04.json | 4505 | e72ff23b91426acfb13f8a9e090fb7b0d56ef076a039a76653318d25787f8dec |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r05.json | 4505 | 6c8c96dcc643c224e471a5e7495bf82edc6ee2f32b451f6b54861fe6a76005e0 |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r06.json | 4502 | f01173355f77c30b9a9d6502783be4071c4009a9108d590949981315a1695122 |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r07.json | 4504 | 5d970319a1f110fdef7bfa135f738760a58c95907fbd8003fa29b275f261be92 |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r08.json | 4505 | 752bc8718efac8e5ec8dd85e59953ff50d20fe671fbf908db5dc878790b03240 |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r09.json | 4507 | 4df1d530ac0d6ff7e39be8f436f3d160823dd0c3754bf466accd1db417f297af |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r10.json | 4506 | 58e30ac1f9ece6a5e0ba395fc279201c0e917c541b4b493549cf572d4eed9de6 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r01.json | 4252 | f7751e2ae5d5bbd38cf0caf1aaf3374af7c8d4406f6791ec6962737fa36b8462 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r02.json | 4253 | 1b9d570e13bc53b4d3f721420705a9e75ad3f832853d7d0251fe987b7918660c |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r03.json | 4251 | 71a8e0d6c06fa43f99e1908097dac415be1a4367620197f02ef2a8efc9bbbc3f |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r04.json | 4255 | 3e99b6e8db02bb2fc6d2b919d98310711097f8fec378df60675c623760c08482 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r05.json | 4252 | bbb165ce4966db0ce13bdf043e680e48fc6e0adf97a2d3402bc52793d24d0311 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r06.json | 4255 | e3b14cc2c11e60e6b0f03e8489b7ed78d54daea92e0626777e586e1c69d313e7 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r07.json | 4252 | 3c99d13e66abcff5dad07e016eb47b6b9eb3d8728bdbb58f7319890143c2f533 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r08.json | 4253 | f802e825387c37cb099fae0b2d710e4d7acd6b051a232cf16f5ee2143ba08786 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r09.json | 4252 | e8a2052878da88be9774e70327c197cdcc004e6eea7145212f48e4b084bebc83 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r10.json | 4255 | 56f4990d761f573c38b5092aea58c8e7b583bc7941efa61222bcba469147b874 |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r01.json | 4482 | 8ae2a10f886fd27e97e1b71b3d4d047d25f041a34d69c37073752575faf0a098 |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r02.json | 4483 | d602f7e83a2eb652cbb8cb97423fbc2f7167cf489e29d82a4ddc583f6bff9afb |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r03.json | 4484 | 6b43012064a981bb873d033058db98e89fb2d83605e81f90dcb58b483ca4419b |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r04.json | 4480 | bea1fc38f4316e12bf4eac7f8215cd3545565404849a5215abc903d9c46e96ce |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r05.json | 4482 | 21bdc80d793ac8e99bba3f234c14cb43c421e2b95b36c17c260e2b8919b7ab7b |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r06.json | 4483 | 7bd50a8a1243392a33f6fdd5d92118a13b498200f6c1d3fb5d6d644980219f26 |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r07.json | 4479 | 40bef9c8bd299763bad85d610359e11e96e0664d4b7d5576bde87e60d5cc609c |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r08.json | 4483 | 578f0a7ab251c82f06c7433810fa5b32c6f95cbd21a1a8b2c81057651a2f9c6b |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r09.json | 4483 | 185089c6a0239071ffbfe380664a2b42d2449c416026a14de66557c05035aba3 |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r10.json | 4484 | c2e3670704b3992189eb90e545ff68015250aac3bcab11586c776829a91fac5c |
| raw/F12_EN_concise__greedy_48.json | 49097 | facc55a1699134efbcbbd2dbda5b19ad0b76b85b011d1609310fa594c487ed0d |
| raw/F12_EN_concise__greedy_96.json | 96074 | af00a70a3dc798037bd5930f01e787c0e6d9d86f4628470ab8e481bf830d95e8 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r01.json | 52972 | bb25cd5502aa16a2c47c60dab7214a9cf07a1cd3bc733bb2223ecc2fed7edea1 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r02.json | 52956 | dac75b1b5d8f6586ede4993c8761a692fbe5530516633611f4237b3562a3c7c7 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r03.json | 53064 | aedea2cab8609a0f9fc32d56b956f1f5b6647ef6b58dbd37ff46266945d27194 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r04.json | 52975 | 8787cab1c530627dbba4438c554a306336f1505df86f4360eac87a2d699b7bbf |
| raw/F12_EN_concise__t0.3_p0.8_k0_r05.json | 52892 | 17454df1f66d5a4d4f2674db2bd1e609751db5e11aaf1868783af17d173499a9 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r06.json | 52976 | 77cf389a95f5dd53d349a063c3e82604d69b7273ce939ed0fe986d1fa5e6abc0 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r07.json | 52947 | 4879ca57a0990339b943ac4eb9f7ceddfdf675091c358dad4b22909c0ce41bfc |
| raw/F12_EN_concise__t0.3_p0.8_k0_r08.json | 53010 | dad633a81a6fe75987f5a38f0981c348cb4f5b99861d48f9b5b9f8112015baf9 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r09.json | 53038 | 44de2d4eaebcbcb03d1fb0f3bfce27d948032732bb44c3ac1a3212d2149c7897 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r10.json | 53096 | 9c99b212cba1b9ea444d2b87cd924ad9fbe9d9c4d4a5651fcb0481f5c1207491 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r01.json | 55344 | 485e40dccf8b7c61854996ad3a9371d543ac786a5f3e20114f5af10e76478d52 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r02.json | 55421 | f054d3195e07b570949484fe41d7a8050be18288ceb20cf8f72e78d0154e74d6 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r03.json | 55164 | 5ac35c4716af99dbbe9fb24a37d654282a695203183975bfbc9c74c3aa246678 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r04.json | 55403 | 6a054d546213c2167a86af7777e5a4cde0c02182f97790fa1126804ad6b605cc |
| raw/F12_EN_concise__t0.3_p1.0_k0_r05.json | 55133 | f42f0088e5d5bd9f5745c64161c610ffe018e706e668e97c0631fee232c52121 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r06.json | 55483 | 820bc971584de232538c63ca6aee65eb4dd9eabd349ff9e52e000efc9c82816c |
| raw/F12_EN_concise__t0.3_p1.0_k0_r07.json | 55112 | d25d3f77171408f83543548b9a655c84dd75266da3f2f1ab0e022c0af0876747 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r08.json | 55478 | 146461ee7316da97ab620874d0062f1d320079246d338867d1efe87c6ff49170 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r09.json | 55410 | d81d610b265dc385b1e321fd3dd5d4d626242172fdd47da331960b7f1982c436 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r10.json | 55736 | 92bd7cfdb6fc18054e4770021b7af75ac5cac09ba4f836e866e7492656d3d1a8 |
| raw/F12_EN_concise__t0.9_p0.8_k0_r01.json | 53912 | 74ca18ad1cf5c52fe15dfe3322d96d961fc2c915a0bed8c422950e2196efd7d1 |
| raw/F12_EN_concise__t0.9_p0.8_k0_r02.json | 53599 | bbfdd58aafca2689a033df2ea4f982d19b6394caac75a209836f29d6e0d55686 |
| raw/F12_EN_concise__t0.9_p0.8_k0_r03.json | 54058 | bbeeb0577b2a9a97e3a3c27b339d8ecc8ef7ca6db8e54f7daf9a0476cbab9422 |
| raw/F12_EN_concise__t0.9_p0.8_k0_r04.json | 53963 | 5d71e57c3298e1eb94fa7b5d31424d3346359dd357145cdf1d9a85f415bca40f |
| raw/F12_EN_concise__t0.9_p0.8_k0_r05.json | 53733 | 009b076a4c22ab165943876f31c7686e5e33e0b95e730a3b4b30ce4d419de99e |
| raw/F12_EN_concise__t0.9_p0.8_k0_r06.json | 53779 | f31e84201e8a1c389d285f4501b9b9642af68b9eb927a4cf6f7b2ebeb2c448f3 |
| raw/F12_EN_concise__t0.9_p0.8_k0_r07.json | 53859 | df85b762d40ab65d9cdd4aaadc7bad037544b535ab80d93a74bb1e8121dfdb31 |
| raw/F12_EN_concise__t0.9_p0.8_k0_r08.json | 54147 | 18d4ca60f34d7d36732783bd053738ff1c7fd67aecedef8fb231018cc6f7ef0a |
| raw/F12_EN_concise__t0.9_p0.8_k0_r09.json | 53845 | b0430606c436cb445368f60f4b3a1ec517030c748fafe70d23c915553c1470fd |
| raw/F12_EN_concise__t0.9_p0.8_k0_r10.json | 53762 | f87d23f04c161cc0e93a4c15fc62d2373cbfa244195fc4cf8899780c65ad0219 |
| raw/F12_EN_concise__t0.9_p1.0_k0_r01.json | 55271 | d7b5763163c568dcdd45a95fb8f7ab2eb5ac6ddad19960d19fd136c19fd96f7f |
| raw/F12_EN_concise__t0.9_p1.0_k0_r02.json | 54962 | 08fea2a9867ac67a1eb1fe55e6e0131a96155825dbf6c8ec8686bf9faf63b833 |
| raw/F12_EN_concise__t0.9_p1.0_k0_r03.json | 55217 | 9365e84c838584f1997b0c78a5c257c330005b45c3f5f3d32389dd626fffd8eb |
| raw/F12_EN_concise__t0.9_p1.0_k0_r04.json | 55231 | e6a7aee0495b15969844f53e0b1a2c75ca12dbe65417d0dfd40d34a569b7d173 |
| raw/F12_EN_concise__t0.9_p1.0_k0_r05.json | 55147 | eb8bd83b981460289460712ecdf52f8f7b0b26679c135d03077c88de716a3cbe |
| raw/F12_EN_concise__t0.9_p1.0_k0_r06.json | 55271 | 8955fb02d882f6977c1751da7656595607ee3e3cd12cba57ea838f3642b167f6 |
| raw/F12_EN_concise__t0.9_p1.0_k0_r07.json | 55095 | 411e49fd035b83fb789abbba120c6ce2fa2bd06bed4fa5c61a537a0740f9f485 |
| raw/F12_EN_concise__t0.9_p1.0_k0_r08.json | 55402 | b081bb7df73f32623de99e180bf4e0a1dc8674465b4e6bf1eb6fd59dd7094032 |
| raw/F12_EN_concise__t0.9_p1.0_k0_r09.json | 55177 | 4615ba58b9d1bc34c254a4a420b63f3ad119bb3c23f21f2db3eea73ef8d918c3 |
| raw/F12_EN_concise__t0.9_p1.0_k0_r10.json | 55147 | e45f605db8f929428b2a189a1a80ac7984b990203300967b44b0e543c6bd2f8a |
| raw/F12_EN_detailed__greedy_48.json | 14898 | 1da3608809a1702eeec7a007e5fc1f21a828caecaa1e156f54d8a551e65cdcde |
| raw/F12_EN_detailed__greedy_96.json | 14905 | fbcd8af51215c376c41cd067d53d040fd931a02a70c1a68bde079c5e27640437 |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r01.json | 17074 | c9353a34cb66b507a3516876172525168d75b5bd0bccda2b32faa1f9f39573e5 |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r02.json | 17076 | 968047746717ab0d96332929209b48b47d7517568e55d7c6c851647e26f142b4 |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r03.json | 16015 | 3021cd98ec0319af1a5fbeb0f966dc4e527277b0d0a00ce777b74fa2855ac6f9 |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r04.json | 17076 | 80d10444fa77f037dd0c693a4488adcebcfbed245291847d1edc59bcf6fe213f |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r05.json | 17076 | f5ee2ac06df691bb2559566420b33fc4535195a1dbc2a97d50ac045c3616769a |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r06.json | 17075 | 0493e1a2ad91871c2fccd996ada7a594f98c48d1fef2afa7afc9826ee90a917b |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r07.json | 16016 | ffee0ca875dfb278791f2ba7375f213ee0741f12554ed3c802766500d5a28f47 |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r08.json | 16014 | 74687cc008162c740f94b214a98a9f406aef829d09bfc9147843ebef61edfae0 |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r09.json | 16015 | bfd4def23b43db6a11421980a29dd5891fda9ca934e328555b3ff259bb67803c |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r10.json | 16018 | c7121f7519a55f265d7449ff1e9e3d9417ea1ccdd2f103ec93a892a16e1460d2 |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r01.json | 16624 | b962da140b27beb5e66d893fb4a9fe702d8455c358862a336b47dc39426196f8 |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r02.json | 16625 | ace77c0b654fa5a73ef4d3d10e8efeb93afb9cb02fa1a4e4b6b4285882d0d5f4 |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r03.json | 16624 | e64add191c900c99f15b469cb58344e3f87dd09663c3a4903332025b31a6c65c |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r04.json | 18929 | 27f29c12ee1ce20193227244649158ed52ca9f07112d1e69d715f43fda7957f0 |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r05.json | 16625 | 08697ca5954cecb1047bc1223950a11de25a585234eddaeb6ea87dbe2c16433a |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r06.json | 9961 | 1a9be8aeb95ad7ae74e65b5756e1caf774e90c1c60b58987d0f4765f50f26a8f |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r07.json | 17815 | 0beb26a18a2d0dd24da8611f6bc5bedd3cd187162367ea68242de770f24f82b0 |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r08.json | 16625 | 8903fbfb27b04e3488162c3c05605c2123b931a069ae4aca34a99e0de2cd314e |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r09.json | 16625 | b56c87dcc690060fc5a118f22ce8891d631c346a80775e713e19a193e4ba7bec |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r10.json | 16627 | cb61f47135c4fabc9075779b7fb1828517b7e9757fb1a68136261305d3d0d5f7 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r01.json | 9757 | 4728ef9fac189b0f57048569ba4482823a55c37a6d81a90c4f25907c25e63667 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r02.json | 9784 | 4e848429e6dd8d1d97a9961f4289914b7e988193c6d85d481773c8ce0820f408 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r03.json | 16185 | 4a3db21c7ac4c7d37ba24ba88433c14cb33146341ac582f71682498dfaf816c9 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r04.json | 16094 | 338cd17c990bb9a5f0c8b486834f8ef0d41229d325bb63f46abf819f64aa64ad |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r05.json | 16139 | 47e66cfdf53289a6b3d62d83e68467e213c3969ac36e2973b04d0abad0899048 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r06.json | 16140 | 3cf84f3d1cbd1e21e136118bd9c86de3c34f01e62aa1d9cfb8ec5737a2f84c8f |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r07.json | 9786 | 31803af0b354484ddb55076c92d73b9cf072e166d9663da7ba863d21491a8baa |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r08.json | 17207 | e72d5c92a5404fdc1a443cbb20b1afc68118ab0c61d89da039ec7e0a18a50948 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r09.json | 16140 | ec0720e5d718ab97c634a7bfdedc7340206bfcaa760a5d1d8d60930c48b4d344 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r10.json | 40135 | 8dfc5485452a774edfa113144ba1449d704dbe2e44c27854b33c6acc11182178 |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r01.json | 55589 | 7ae1c678654506e63d046f3dacbbe9199657908b9d058d5364d8c8748b095d45 |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r02.json | 55523 | a28f0de39926a5919d6485d7b5fed6977910578d06439cf02d01ccae04991df9 |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r03.json | 35502 | 4dfe3f774d2236f7fbb53aea05973b8acc12193874013deffcd25ae6a7d400ab |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r04.json | 44868 | 1a4d3f4ac959f02363cae0b157847f608f2c3ff1fa1bd55d9e1f010ddeb187df |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r05.json | 18975 | 4d6b21251977530c3204ba26971f6f8cb8f6d3ca0ff00ec6ab369aa1bc41adec |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r06.json | 19083 | 481c54e4031747256920b0b3043993f632e45c0472b19527a744763738440a10 |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r07.json | 55497 | 447a5447938891916534d50ab5611c8826824bab2213aad5072c379fed62ab71 |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r08.json | 10108 | d65104b7403f7e8efc30d0251e568313a393b7c4c53a66c27713a4ea22777088 |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r09.json | 55355 | 7f7a8445b1f99d4db9c2cde8f555b513b13ed4b79e5170abac5102c860cead61 |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r10.json | 55545 | 2ee993a9de1181fe774c75e19c56c51742027a257d1aab73749e6d7ac8c5e57d |
| repro/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01.json | 582 | 7510a7b552173db7c9e7d8f03648a68c50ebf3600d8bef144ef90ed43f4bbe9f |
| repro/F01C_EN_concise__t0.3_p0.8_k0_r01.json | 596 | 90f5521d3068670502fbe64d26d8ef9e52ef9d37cd690b7571cd5bc8a0e8a122 |
| repro/F01C_EN_concise__t0.9_p1.0_k0_r01.json | 211 | b30ba9b3ce95ea0e8d14df4b74d43edb3a1b018d88fa1fd696342bf1fcf594e6 |
| repro/F12_EN_detailed__greedy_48.json | 275 | 4f6013f871ebb5b0a9a3268576b07bbc6627bf8651ab6818284273692e0ae49a |
| source_hashes.json | 2292 | 6dd971e8398c5612dad345df4030ed1db3cf8cff4f135431c862d44296c072a2 |
| static_evidence/derivative_check.csv | 6503 | e469b22deae8f770ccd8a919e71e06611b6726075dd5e27fc9a4c57c5ea2bff9 |
| static_evidence/initial_logits.npz | 4024288 | 1c509b7b77e51773dbbff5ac1c60ba18fcd07a35000dd2be590f04eb9b02c1be |
| static_evidence/monotonicity_check.csv | 1022 | e5cddaacf9cc1b6ee4d9962bf5734b74e0c29fbb54a705394d0cd11f38f1f7df |
| static_evidence/README.txt | 700 | b1a64dfa5b9fa849a91fd3230343dcddd7891f1d882be5e477edf26c1feedb85 |
| static_logits.csv | 153228 | 5e42a7c46ffef4dfe37cb85388fa70b80963dd533d67b12bb88c1a9d970947dc |
