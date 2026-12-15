# MORSM-AI — Passo 02 | Amostragem, incerteza e custo (relatório científico final, execução local)

**Campanha:** `local_v1` · **Perfil:** `02_cuda` · **Estado computacional:** **PARCIAL** · **Revisão científica:** PENDENTE · **Versão da análise:** `02-analysis-1.0.0` (step02.py `72c729f3c209faa8…`, step02_report.py `37b36c82d0b4faf3…`)

> Documento para revisão científica humana, gerado deterministicamente das evidências brutas, sem LLM. ND = não disponível ou indefinido (nunca zero). Os relatórios de `historico/` aparecem **lado a lado** em §8 e nunca entram em estimativas. Claude Code é o orquestrador; a unidade experimental é a geração do Qwen2.5-Coder-1.5B-Instruct local.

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

Protocolo congelado `protocol/FROZEN_02.json` (SHA-256 `d34f28fc1235e6a00da405da53a38612b221263858fd4c537fd0eaf5a157a7c4`), versão `02-local-1.0.0`; pytest: código 0 — `106 passed in 5.15s`.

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
| gerações (504 = 480 + 12 + 12) | 504 | 149 | 148 | 1 | 0 |
| transformações estáticas | 432 | 432 | ND | ND | ND |

Contabilidade MAT-12: N_plan = 504, N_valid = 149, N_failed = 0, N_pending = 355, N_invalid = 0.

Bloqueio/traceback:

```text
Traceback (most recent call last):
  File "C:\Users\leona\OneDrive\Desktop\MORSM-AI\MORSM_AI_LOCAL\run.py", line 222, in _execute
    atomic(p,v);atomic(intent,dict(status='completed',run=r,device=device,utc=utc()));records.append(v)
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\leona\OneDrive\Desktop\MORSM-AI\MORSM_AI_LOCAL\run.py", line 12, in atomic
    p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8');os.replace(tmp,p)
                                                                                                                                                                             ^^^^^^^^^^^^^^^^^
PermissionError: [WinError 5] Acesso negado: 'C:\\Users\\leona\\OneDrive\\Desktop\\MORSM-AI\\MORSM_AI_LOCAL\\runs\\local_v1\\02_cuda\\attempts\\F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377240516810600.json.tmp' -> 'C:\\Users\\leona\\OneDrive\\Desktop\\MORSM-AI\\MORSM_AI_LOCAL\\runs\\local_v1\\02_cuda\\attempts\\F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377240516810600.json'

```

## 4. Verificações de integridade

| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| Revisão do modelo congelada | OK | 2e1fd397ee46e1388853d2af2c993145b0f1098a |
| Gerações válidas 149/504 | FALHA |  |
| run_id únicos e pertencentes ao plano | OK |  |
| Metadados (semente, cap, T, p, k, fase) iguais ao plano congelado | OK |  |
| Contabilidade: T_tot = T_in + T_out; T_out = \|output_ids\| (EOS incluído, sem padding); conteúdo = T_out − EOS | OK |  |
| EOS somente no último token e eos coerente | OK |  |
| T_out ≤ cap; truncado ⇔ sem EOS ⇔ T_out = cap sem EOS; stop_reason coerente | OK | 48 truncadas; 0 com EOS exatamente no limite |
| Sem IDs não mapeados na saída | OK |  |
| Truncamento nunca é sucesso | OK |  |
| Auditoria da política (HF scores × política independente) ≤ 2e−4, ou núcleo equivalente por empate/arredondamento | OK | máx. filter_delta 0.0933; variantes de empate (posições) 2 |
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
| MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid | OK | {"N_plan": 504, "N_valid": 149, "N_failed": 0, "N_pending": 355, "N_invalid": 0} |
| Sem intent órfão | OK |  |

Gates: 1 FALHA, 0 AVISO. AVISO nunca bloqueia e é reportado; a reprodutibilidade por semente é verificada no mesmo perfil e **não** é promessa bit a bit entre versões ou hardware.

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

# Parte B — Campanha de geração (PARCIAL)

As análises de contraste, Pareto e variância só são calculadas com a campanha completa; abaixo estão os registros disponíveis.

## 9. Registros individuais

| run_id | task_id | family | style | phase | rep | seed | temperature | top_p | top_k | cap | prompt_tokens | output_tokens | output_content_tokens | total_tokens | eos | truncated | stop_reason | eos_at_cap | response | format_ok | semantic_ok | eligible | success | normalized_success | removed_fence | outcome | nd_reason | H_raw_first | H_policy_first | pmax | margin | H_policy_mean | S_sample | filter_delta | tie_variants | seconds | eval_seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOE_F07_EN_concise_digits__greedy_48 | DOE_F07_EN_concise_digits | F07 | concise | baseline | 0 | 1262254601 | ND | ND | ND | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0426436 | 0.0003703 |
| DOE_F07_EN_concise_digits__greedy_96 | DOE_F07_EN_concise_digits | F07 | concise | cap_diagnostic | 0 | 1105178527 | ND | ND | ND | 96 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0448251 | 3.48e-05 |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01 | DOE_F07_EN_concise_digits | F07 | concise | main | 1 | 325562234 | 0.3 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0 | 0.738325 | 0.576136 | 0 | 0 | 0 | 0 | 0.0440748 | 0.0002533 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01 | DOE_F07_EN_concise_digits | F07 | concise | main | 1 | 86489303 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0469607 | 6.19e-05 |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02 | DOE_F07_EN_concise_digits | F07 | concise | main | 2 | 864881769 | 0.3 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.0566887 | 0.738325 | 0.576136 | 0.0297515 | 0.00960092 | 3.23811e-08 | 0 | 0.0413018 | 0.000112 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01 | DOE_F07_EN_concise_digits | F07 | concise | main | 1 | 2384822539 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0496647 | 7.78e-05 |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07 | DOE_F07_EN_concise_digits | F07 | concise | main | 7 | 4090212540 | 0.9 | 0.8 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 0.626023 | 0.738325 | 0.576136 | 0.313011 | 0.245647 | 1.11941e-07 | 0 | 0.0503304 | 7.19e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01 | DOE_F07_EN_concise_digits | F07 | concise | main | 1 | 3457140812 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0511239 | 3.91e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05 | DOE_F07_EN_concise_digits | F07 | concise | main | 5 | 2329555711 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 6 | True | False | True | False | False | False | semantica_incorreta | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.741342 | 5.10953 | 1.38367e-07 | 0 | 0.0461029 | 3.46e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07 | DOE_F07_EN_concise_digits | F07 | concise | main | 7 | 1887477782 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0473191 | 3.37e-05 |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08 | DOE_F07_EN_concise_digits | F07 | concise | main | 8 | 221337393 | 0.9 | 1 | 0 | 48 | 50 | 2 | 1 | 52 | True | False | eos | False | 4 | True | True | True | True | True | False | sucesso_estrito | ND | 1.36532 | 1.11219 | 0.738325 | 0.576136 | 0.718203 | 0.433014 | 1.38367e-07 | 0 | 0.0449421 | 0.0002309 |
| DOE_F07_EN_detailed_digits__greedy_48 | DOE_F07_EN_detailed_digits | F07 | detailed | baseline | 0 | 4154184576 | ND | ND | ND | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0 | 0.324407 | 0.0637387 | 0 | 0 | 0 | 0 | 0.918487 | 4.74e-05 |
| DOE_F07_EN_detailed_digits__greedy_96 | DOE_F07_EN_detailed_digits | F07 | detailed | cap_diagnostic | 0 | 2702915869 | ND | ND | ND | 96 | 58 | 75 | 74 | 133 | True | False | eos | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{12}{3} = 4<br>\]<br><br>Thus, the arithmetic mean of the observations is \(\boxed{4}\). | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.1237 | 0 | 0.324407 | 0.0637387 | 0 | 0 | 0 | 0 | 1.45689 | 3.19e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 1 | 2485373013 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values together:<br>   \[<br>   2 + 4 + 6 = 12<br>   | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0734646 | 3.27963 | 5.58235e-07 | 0 | 0.983902 | 8.9e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 4 | 351265237 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated as follows:<br><br>\[<br>\text{Arithmetic Mean} = \frac{2 + 4 + 6}{3} = \frac{1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0189611 | 0.567849 | 5.58235e-07 | 0 | 0.989008 | 6.07e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 6 | 1759671659 | 0.3 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we can use the formula for the arithmetic mean:<br><br>\[<br>\text{Arithmetic Mean} = \frac{\text{Sum of Observations}} | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 0.910134 | 0.324407 | 0.0637387 | 0.0526495 | 3.67402 | 5.58235e-07 | 0 | 0.954566 | 5.8e-05 |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 1 | 954105114 | 0.3 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To compute the arithmetic mean of the observations 2, 4, and 6, we follow these steps:<br><br>1. Add the values of the observations together:<br>   \[<br>   2 + 4 + 6 = 1 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.09224 | 0.324407 | 0.0637387 | 0.134232 | 4.61449 | 5.59589e-07 | 0 | 0.916186 | 5.33e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 1 | 3907103967 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated by summing all the observations and then dividing by the number of observations. <br><br>The formula for the arithmetic mean is:<br><br>\[ \text{Mean} = | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.387655 | 14.6715 | 2.52815e-07 | 0 | 0.98723 | 3.29e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 7 | 2117848451 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | To find the arithmetic mean of the three observations 2, 4, and 6, we can use the formula for the arithmetic mean, which is the sum of the observations divided by the number of observations. Here are the steps:<br><br> | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.240216 | 12.095 | 2.48806e-07 | 0 | 0.985989 | 5.86e-05 |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 10 | 3024709354 | 0.9 | 0.8 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the observations 2, 4, and 6 is calculated by summing up all the values and dividing by the count of the observations. In this case, the sum is \(2 + 4 + 6 | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 1.76256 | 0.324407 | 0.0637387 | 0.353799 | 19.9108 | 2.38054e-07 | 0 | 3.22437 | 0.0002499 |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01 | DOE_F07_EN_detailed_digits | F07 | detailed | main | 1 | 1549677222 | 0.9 | 1 | 0 | 48 | 58 | 48 | 48 | 106 | False | True | length_cap | False | The arithmetic mean of the three observations 2, 4, and 6 is:<br><br>\[<br>\frac{2 + 4 + 6}{3} = \frac{12}{3} = 4<br>\] | False | ND | True | False | False | False | ND_truncamento | truncation | 3.1237 | 2.78361 | 0.324407 | 0.0637387 | 0.328454 | 11.6759 | 4.07969e-07 | 0 | 0.976036 | 2.83e-05 |
| DOE_F08_EN_concise_digits__greedy_48 | DOE_F08_EN_concise_digits | F08 | concise | baseline | 0 | 3733983373 | ND | ND | ND | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0 | 0 | 0 | 0 | 0.218595 | 0.0001846 |
| DOE_F08_EN_concise_digits__greedy_96 | DOE_F08_EN_concise_digits | F08 | concise | cap_diagnostic | 0 | 381287286 | ND | ND | ND | 96 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0 | 0 | 0 | 0 | 0.198977 | 7.14e-05 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01 | DOE_F08_EN_concise_digits | F08 | concise | main | 1 | 2280419460 | 0.3 | 0.8 | 0 | 48 | 52 | 4 | 3 | 56 | True | False | eos | False | 1.0 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 0 | 0.300381 | 0.14085 | 0.171116 | 4.10734 | 6.94941e-08 | 0 | 0.0868527 | 0.0001886 |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02 | DOE_F08_EN_concise_digits | F08 | concise | main | 2 | 4122037857 | 0.3 | 0.8 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0 | 0.300381 | 0.14085 | 0.0684466 | 0.200043 | 6.94941e-08 | 0 | 0.212126 | 8.78e-05 |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01 | DOE_F08_EN_concise_digits | F08 | concise | main | 1 | 3643863274 | 0.3 | 1 | 0 | 48 | 52 | 10 | 9 | 62 | True | False | eos | False | 1. 2<br>2. 4 | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 0.742289 | 0.300381 | 0.14085 | 0.269598 | 0.720547 | 1.9834e-07 | 0 | 0.223556 | 3.03e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01 | DOE_F08_EN_concise_digits | F08 | concise | main | 1 | 3016420904 | 0.9 | 0.8 | 0 | 48 | 52 | 19 | 18 | 71 | True | False | eos | False | 1.5396035454945807 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 2.34231 | 39.5985 | 0.0933199 | 2 | 0.388977 | 0.0001015 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05 | DOE_F08_EN_concise_digits | F08 | concise | main | 5 | 2211329430 | 0.9 | 0.8 | 0 | 48 | 52 | 6 | 5 | 58 | True | False | eos | False | 1.414 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 1.16776 | 6.75694 | 4.23847e-07 | 0 | 0.133317 | 0.00012 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09 | DOE_F08_EN_concise_digits | F08 | concise | main | 9 | 696120314 | 0.9 | 0.8 | 0 | 48 | 52 | 5 | 4 | 57 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.462523 | 2.23082 | 6.4626e-08 | 0 | 0.106639 | 8.89e-05 |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10 | DOE_F08_EN_concise_digits | F08 | concise | main | 10 | 651154783 | 0.9 | 0.8 | 0 | 48 | 52 | 5 | 4 | 57 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.91972 | 2.31261 | 0.300381 | 0.14085 | 0.462523 | 2.23082 | 6.4626e-08 | 0 | 0.118172 | 6.11e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01 | DOE_F08_EN_concise_digits | F08 | concise | main | 1 | 800260889 | 0.9 | 1 | 0 | 48 | 52 | 19 | 18 | 71 | True | False | eos | False | 1. 2: sqrt(2)<br>2. 4: sqrt(4) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 0.857211 | 10.104 | 1.01586e-07 | 0 | 0.385 | 7.62e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04 | DOE_F08_EN_concise_digits | F08 | concise | main | 4 | 4060866900 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | 1. **Sample Mean Calculation:**<br>   To compute the sample mean, we sum all the numbers and divide by the number of observations.<br><br>   Let's denote the numbers by \( x_1, x_2, \ldots, | False | ND | True | False | False | False | ND_truncamento | truncation | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 1.06039 | 45.0503 | 3.32793e-07 | 0 | 0.962214 | 4.75e-05 |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09 | DOE_F08_EN_concise_digits | F08 | concise | main | 9 | 1462369685 | 0.9 | 1 | 0 | 48 | 52 | 2 | 1 | 54 | True | False | eos | False | 5 | False | False | True | False | False | False | semantica_incorreta | ND | 3.91972 | 3.45538 | 0.300381 | 0.14085 | 2.22341 | 6.18108 | 9.3571e-08 | 0 | 0.0456298 | 0.0001065 |
| DOE_F08_EN_detailed_digits__greedy_48 | DOE_F08_EN_detailed_digits | F08 | detailed | baseline | 0 | 1913529938 | ND | ND | ND | 48 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 0 | 0.294693 | 0.013495 | 0 | 0 | 0 | 0 | 0.144512 | 7.12e-05 |
| DOE_F08_EN_detailed_digits__greedy_96 | DOE_F08_EN_detailed_digits | F08 | detailed | cap_diagnostic | 0 | 1462436669 | ND | ND | ND | 96 | 60 | 7 | 6 | 67 | True | False | eos | False | sqrt(2.5) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 0 | 0.294693 | 0.013495 | 0 | 0 | 0 | 0 | 0.151273 | 3.26e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 1 | 3296849659 | 0.3 | 0.8 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.822727 | 3.24494 | 1.11022e-16 | 0 | 0.108977 | 4.88e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 4 | 3100063679 | 0.3 | 0.8 | 0 | 48 | 60 | 19 | 18 | 79 | True | False | eos | False | sqrt((2^2 + 4^2) / (2 - 1)) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.26402 | 0.995611 | 0.294693 | 0.013495 | 0.0926673 | 3.05851 | 1.11022e-16 | 0 | 0.404982 | 3.1e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 1 | 1793579545 | 0.3 | 1 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.972293 | 3.4572 | 4.7111e-08 | 0 | 0.108945 | 3.11e-05 |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 4 | 348976976 | 0.3 | 1 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(3) | True | False | True | False | False | False | semantica_incorreta | ND | 3.26402 | 1.3094 | 0.294693 | 0.013495 | 0.772714 | 3.55832 | 4.7111e-08 | 0 | 0.0980029 | 0.0002168 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 1 | 169606215 | 0.9 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | The standard deviation of a sample can be calculated using the formula:<br><br>\[<br>\sigma = \sqrt{\frac{1}{n-1} \sum_{i=1}^{n} (x_i - \mu)^2}<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.117374 | 5.5438 | 2.52038e-07 | 0 | 0.940275 | 3.09e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 3 | 4217305427 | 0.9 | 0.8 | 0 | 48 | 60 | 18 | 17 | 78 | True | False | eos | False | sqrt((2^2 + 4^2) / (2-1)) | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.38601 | 6.321 | 3.04484e-07 | 0 | 0.384223 | 2.89e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 5 | 1086232159 | 0.9 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample with two and four observations, we use the formula for the sample standard deviation:<br><br>\[ s = \sqrt{\frac{1}{n-1} \sum_{i=1}^n ( | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.334447 | 14.8338 | 3.70845e-07 | 0 | 0.946641 | 4.82e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 6 | 749236598 | 0.9 | 0.8 | 0 | 48 | 60 | 5 | 4 | 65 | True | False | eos | False | sqrt(2) | True | True | True | True | True | False | sucesso_estrito | ND | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 1.26233 | 4.99704 | 3.04484e-07 | 0 | 0.108534 | 5.09e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 8 | 571134586 | 0.9 | 0.8 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of a sample consisting of 2 and 4, we can use the following formula:<br><br>\[<br>\text{Standard Deviation} = \sqrt{\frac{1}{n-1} \sum_{i | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 1.53207 | 0.294693 | 0.013495 | 0.227794 | 11.1791 | 2.52038e-07 | 0 | 0.945109 | 3.01e-05 |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01 | DOE_F08_EN_detailed_digits | F08 | detailed | main | 1 | 625764538 | 0.9 | 1 | 0 | 48 | 60 | 48 | 48 | 108 | False | True | length_cap | False | To compute the standard deviation of the sample consisting of 2 and 4 using the denominator \( n-1 \), we need to follow these steps:<br><br>1. Calculate the mean of the sample.<br>2. Subtract the mean from each data | False | ND | True | False | False | False | ND_truncamento | truncation | 3.26402 | 2.81932 | 0.294693 | 0.013495 | 0.362874 | 11.607 | 2.28795e-07 | 0 | 0.950671 | 6.31e-05 |
| F01C_EN_concise__greedy_48 | F01C_EN_concise | F01C | concise | baseline | 0 | 895069756 | ND | ND | ND | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that does exactly what you're asking for:<br><br>```python<br>def trim_and_uppercase(input_str):<br>    # Trim the input string<br>    trimmed_str = input_str.strip | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0 | 0.19367 | 0.0267161 | 0 | 0 | 0 | 0 | 0.968599 | 5.16e-05 |
| F01C_EN_concise__greedy_96 | F01C_EN_concise | F01C | concise | cap_diagnostic | 0 | 3734876120 | ND | ND | ND | 96 | 50 | 96 | 96 | 146 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that does exactly what you're asking for:<br><br>```python<br>def trim_and_uppercase(input_str):<br>    # Trim the input string<br>    trimmed_str = input_str.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_str = trimmed_str.upper()<br>    <br>    # Check if the string is duplicated<br>    if uppercase_str in existing_sku:<br>        return "DUPLICADO"<br>    else:<br>        | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0 | 0.19367 | 0.0267161 | 0 | 0 | 0 | 0 | 1.82257 | 3.09e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r01 | F01C_EN_concise | F01C | concise | main | 1 | 2583673448 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim and uppercase the input<br>    trimmed_sku = input_sku.strip().upper()<br>    <br>    # Check if the trimmed SKU is already in the list<br>    if trimmed_sku in existing_sk | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.0707789 | 4.2269 | 5.68142e-07 | 0 | 0.955587 | 8.38e-05 |
| F01C_EN_concise__t0.3_p0.8_k0_r10 | F01C_EN_concise | F01C | concise | main | 10 | 981469956 | 0.3 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim the input string<br>    trimmed_sku = input_sku.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_sku = trimmed_sku.upper()<br>    <br>    # Check if the | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 0.957165 | 0.19367 | 0.0267161 | 0.0371908 | 1.83664 | 2.99202e-07 | 0 | 0.957387 | 2.87e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r01 | F01C_EN_concise | F01C | concise | main | 1 | 3438658508 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, I can help you with that. Here's a Python function that takes an input string, trims it, converts it to uppercase, and checks if it's duplicated in a list of existing SKUs:<br><br>```python<br>def check | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.319546 | 9.34369 | 1.17449e-06 | 0 | 0.920911 | 5.14e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r03 | F01C_EN_concise | F01C | concise | main | 3 | 1053234892 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Sure, here's a Python function that accomplishes this:<br><br>```python<br>def process_sku(sku):<br>    # Trim the input string<br>    trimmed_sku = sku.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_sku | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.224219 | 9.9299 | 4.655e-07 | 0 | 0.947407 | 2.86e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r05 | F01C_EN_concise | F01C | concise | main | 5 | 1448489808 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim and uppercase the input<br>    trimmed_sku = input_sku.strip().upper()<br>    <br>    # Check if the trimmed SKU is already in the list<br>    if trimmed_sku in existing_sk | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.142123 | 5.15117 | 5.64951e-07 | 0 | 1.01129 | 6.28e-05 |
| F01C_EN_concise__t0.3_p1.0_k0_r07 | F01C_EN_concise | F01C | concise | main | 7 | 1069806245 | 0.3 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br>def process_sku(input_sku):<br>    # Trim the input string<br>    trimmed_sku = input_sku.strip()<br>    <br>    # Convert the trimmed string to uppercase<br>    uppercase_sku = trimmed_sku.upper()<br>    <br>    # Check if the | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 1.7728 | 0.19367 | 0.0267161 | 0.0907903 | 2.533 | 3.17329e-07 | 0 | 0.99539 | 3.21e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r01 | F01C_EN_concise | F01C | concise | main | 1 | 852298184 | 0.9 | 0.8 | 0 | 48 | 50 | 4 | 3 | 54 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.611275 | 3.37353 | 5.52604e-08 | 0 | 0.0832955 | 8.93e-05 |
| F01C_EN_concise__t0.9_p0.8_k0_r04 | F01C_EN_concise | F01C | concise | main | 4 | 3211855158 | 0.9 | 0.8 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | Here's a Python solution using the `re` module for regular expressions and the `str.upper()` method for uppercase conversion:<br><br>```python<br>import re<br><br>def trim_and_upper(text):<br>    # Trim the input text<br>    trimmed_text = | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 2.4451 | 0.19367 | 0.0267161 | 0.542341 | 26.5496 | 4.0379e-07 | 0 | 0.993778 | 5.17e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r01 | F01C_EN_concise | F01C | concise | main | 1 | 2713005784 | 0.9 | 1 | 0 | 48 | 50 | 4 | 3 | 54 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 1.01719 | 3.70162 | 5.67618e-08 | 0 | 0.084573 | 5.88e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r02 | F01C_EN_concise | F01C | concise | main | 2 | 4281640688 | 0.9 | 1 | 0 | 48 | 50 | 3 | 2 | 53 | True | False | eos | False | "A" | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 2.0719 | 11.7814 | 7.07447e-08 | 0 | 0.0644006 | 6.39e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r04 | F01C_EN_concise | F01C | concise | main | 4 | 957147191 | 0.9 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | To address this problem, we can follow these steps:<br><br>1. Trim the input to remove any leading or trailing whitespace.<br>2. Convert the trimmed string to uppercase to ensure the comparison is case-insensitive.<br>3. Check if the trimmed uppercase | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 0.617847 | 36.2133 | 2.65468e-07 | 0 | 0.968656 | 2.58e-05 |
| F01C_EN_concise__t0.9_p1.0_k0_r08 | F01C_EN_concise | F01C | concise | main | 8 | 2245926713 | 0.9 | 1 | 0 | 48 | 50 | 48 | 48 | 98 | False | True | length_cap | False | ```python<br># Define the input and the SKU<br>input_value = " abc "<br>sku = "ABC"<br><br># Trim the input value and convert it to uppercase<br>trimmed_uppercase_input_value = input_value.strip().upper()<br><br># Check if | False | ND | True | False | False | False | ND_truncamento | truncation | 4.90103 | 4.00331 | 0.19367 | 0.0267161 | 0.741039 | 34.6753 | 2.34176e-07 | 0 | 0.94375 | 3.26e-05 |
| F01C_EN_detailed__greedy_48 | F01C_EN_detailed | F01C | detailed | baseline | 0 | 2597728814 | ND | ND | ND | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0818602 | 8.94e-05 |
| F01C_EN_detailed__greedy_96 | F01C_EN_detailed | F01C | detailed | cap_diagnostic | 0 | 1871206088 | ND | ND | ND | 96 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0864141 | 4.35e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r01 | F01C_EN_detailed | F01C | detailed | main | 1 | 2302749121 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0935938 | 4.54e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r03 | F01C_EN_detailed | F01C | detailed | main | 3 | 1669209590 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0877626 | 5.67e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r07 | F01C_EN_detailed | F01C | detailed | main | 7 | 1845644169 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0940788 | 2.89e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r08 | F01C_EN_detailed | F01C | detailed | main | 8 | 4039027607 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0965542 | 5.71e-05 |
| F01C_EN_detailed__t0.3_p0.8_k0_r10 | F01C_EN_detailed | F01C | detailed | main | 10 | 1356175298 | 0.3 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0854182 | 6.87e-05 |
| F01C_EN_detailed__t0.3_p1.0_k0_r01 | F01C_EN_detailed | F01C | detailed | main | 1 | 2890683578 | 0.3 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0.000644254 | 0.818971 | 0.787952 | 0.000162318 | 5.28668e-05 | 8.7742e-11 | 0 | 0.0888295 | 3.36e-05 |
| F01C_EN_detailed__t0.9_p0.8_k0_r01 | F01C_EN_detailed | F01C | detailed | main | 1 | 2666027242 | 0.9 | 0.8 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 0 | 0.818971 | 0.787952 | 0 | 0 | 0 | 0 | 0.0861145 | 6.05e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r01 | F01C_EN_detailed | F01C | detailed | main | 1 | 1010975003 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.088514 | 5.86e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r06 | F01C_EN_detailed | F01C | detailed | main | 6 | 2295845539 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.087365 | 4.2e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r08 | F01C_EN_detailed | F01C | detailed | main | 8 | 486646938 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False | DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.276016 | 0.173674 | 6.49939e-08 | 0 | 0.0871709 | 4.42e-05 |
| F01C_EN_detailed__t0.9_p1.0_k0_r09 | F01C_EN_detailed | F01C | detailed | main | 9 | 3399177588 | 0.9 | 1 | 0 | 48 | 69 | 4 | 3 | 73 | True | False | eos | False |  DUPLICADO | True | True | True | True | True | False | sucesso_estrito | ND | 1.85613 | 1.03457 | 0.818971 | 0.787952 | 0.27033 | 5.41682 | 6.49939e-08 | 0 | 0.0870955 | 5.6e-05 |
| F04_EN_concise__greedy_48 | F04_EN_concise | F04 | concise | baseline | 0 | 2039568222 | ND | ND | ND | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.284674 | 4.41e-05 |
| F04_EN_concise__greedy_96 | F04_EN_concise | F04 | concise | cap_diagnostic | 0 | 723345812 | ND | ND | ND | 96 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.283237 | 0.0001318 |
| F04_EN_concise__t0.3_p0.8_k0_r01 | F04_EN_concise | F04 | concise | main | 1 | 697092047 | 0.3 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0 | 0.723687 | 0.525842 | 0 | 0 | 0 | 0 | 0.311777 | 9.06e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r01 | F04_EN_concise | F04 | concise | main | 1 | 136394793 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.289609 | 0.0001084 |
| F04_EN_concise__t0.3_p1.0_k0_r02 | F04_EN_concise | F04 | concise | main | 2 | 1497440038 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.294271 | 4.77e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r07 | F04_EN_concise | F04 | concise | main | 7 | 4013234856 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.30993 | 0.0001026 |
| F04_EN_concise__t0.3_p1.0_k0_r09 | F04_EN_concise | F04 | concise | main | 9 | 684643883 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.273215 | 5.38e-05 |
| F04_EN_concise__t0.3_p1.0_k0_r10 | F04_EN_concise | F04 | concise | main | 10 | 2888666346 | 0.3 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.101133 | 0.723687 | 0.525842 | 0.0130568 | 0.033724 | 5.09391e-08 | 0 | 0.275825 | 5.63e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r01 | F04_EN_concise | F04 | concise | main | 1 | 754338243 | 0.9 | 0.8 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.0503129 | 0.306492 | 1.63993e-07 | 0 | 0.290522 | 4.47e-05 |
| F04_EN_concise__t0.9_p0.8_k0_r05 | F04_EN_concise | F04 | concise | main | 5 | 1318086096 | 0.9 | 0.8 | 0 | 48 | 46 | 10 | 9 | 56 | True | False | eos | False | [1, 2, 3] | True | True | True | True | True | False | sucesso_estrito | ND | 1.30127 | 0.70438 | 0.723687 | 0.525842 | 0.151193 | 4.39892 | 1.63993e-07 | 0 | 0.220311 | 6.77e-05 |
| F04_EN_concise__t0.9_p1.0_k0_r01 | F04_EN_concise | F04 | concise | main | 1 | 2365828575 | 0.9 | 1 | 0 | 48 | 46 | 14 | 13 | 60 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.30127 | 1.09152 | 0.723687 | 0.525842 | 0.138384 | 0.698546 | 1.67569e-07 | 0 | 0.316413 | 5.97e-05 |
| F04_EN_detailed__greedy_48 | F04_EN_detailed | F04 | detailed | baseline | 0 | 319000471 | ND | ND | ND | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.245524 | 0.0001069 |
| F04_EN_detailed__greedy_96 | F04_EN_detailed | F04 | detailed | cap_diagnostic | 0 | 2798276822 | ND | ND | ND | 96 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.242044 | 7.17e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r01 | F04_EN_detailed | F04 | detailed | main | 1 | 3850318051 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.268073 | 5.22e-05 |
| F04_EN_detailed__t0.3_p0.8_k0_r04 | F04_EN_detailed | F04 | detailed | main | 4 | 166222295 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.247535 | 0.0001132 |
| F04_EN_detailed__t0.3_p0.8_k0_r08 | F04_EN_detailed | F04 | detailed | main | 8 | 2118834864 | 0.3 | 0.8 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0 | 0 | 0 | 0 | 0.256038 | 6.73e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r01 | F04_EN_detailed | F04 | detailed | main | 1 | 3583183786 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.251995 | 7.77e-05 |
| F04_EN_detailed__t0.3_p1.0_k0_r09 | F04_EN_detailed | F04 | detailed | main | 9 | 850372591 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.252791 | 0.0001012 |
| F04_EN_detailed__t0.3_p1.0_k0_r10 | F04_EN_detailed | F04 | detailed | main | 10 | 1922518253 | 0.3 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.0148867 | 0.799455 | 0.692938 | 0.0566739 | 0.276428 | 2.47754e-10 | 0 | 0.267872 | 0.0001081 |
| F04_EN_detailed__t0.9_p0.8_k0_r01 | F04_EN_detailed | F04 | detailed | main | 1 | 1285353443 | 0.9 | 0.8 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0680493 | 1.42408 | 1.48636e-07 | 0 | 0.296776 | 8.21e-05 |
| F04_EN_detailed__t0.9_p0.8_k0_r03 | F04_EN_detailed | F04 | detailed | main | 3 | 2168261285 | 0.9 | 0.8 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0 | 0.799455 | 0.692938 | 0.0680493 | 1.42408 | 1.48636e-07 | 0 | 0.301777 | 6.72e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r01 | F04_EN_detailed | F04 | detailed | main | 1 | 3502042860 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.243743 | 9.59e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r06 | F04_EN_detailed | F04 | detailed | main | 6 | 3960857631 | 0.9 | 1 | 0 | 48 | 58 | 14 | 13 | 72 | True | False | eos | False | ```json<br>[1, 2, 3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.149072 | 1.69453 | 1.49518e-07 | 0 | 0.288312 | 6.51e-05 |
| F04_EN_detailed__t0.9_p1.0_k0_r10 | F04_EN_detailed | F04 | detailed | main | 10 | 1540842073 | 0.9 | 1 | 0 | 48 | 58 | 12 | 11 | 70 | True | False | eos | False | ```json<br>[1,2,3]<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 1.23458 | 0.923872 | 0.799455 | 0.692938 | 0.173713 | 0.94286 | 1.49518e-07 | 0 | 0.245448 | 4.5e-05 |
| F10_EN_concise__greedy_48 | F10_EN_concise | F10 | concise | baseline | 0 | 3230197352 | ND | ND | ND | 48 | 37 | 31 | 30 | 68 | True | False | eos | False | Certainly! If a test fails, you should record "FAIL" in your test results. This indicates that the test did not pass the expected outcome. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0 | 0.2123 | 0.0249459 | 0 | 0 | 0 | 0 | 0.640081 | 5.72e-05 |
| F10_EN_concise__greedy_96 | F10_EN_concise | F10 | concise | cap_diagnostic | 0 | 3856845534 | ND | ND | ND | 96 | 37 | 31 | 30 | 68 | True | False | eos | False | Certainly! If a test fails, you should record "FAIL" in your test results. This indicates that the test did not pass the expected outcome. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 0 | 0.2123 | 0.0249459 | 0 | 0 | 0 | 0 | 0.622029 | 0.0001629 |
| F10_EN_concise__t0.3_p0.8_k0_r01 | F10_EN_concise | F10 | concise | main | 1 | 668772550 | 0.3 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If a test fails, you should record "FAIL" to indicate the failure. Here's an example of how you might record this in a test suite:<br><br>```python<br># Example test function<br>def test_example():<br>    try:<br> | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.235271 | 11.5117 | 8.21773e-07 | 0 | 0.951283 | 2.77e-05 |
| F10_EN_concise__t0.3_p0.8_k0_r08 | F10_EN_concise | F10 | concise | main | 8 | 3437012714 | 0.3 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If tests fail, you can record the result as "FAIL". This is a common practice in testing to clearly indicate the outcome of each test case. Here's an example of how you might record this in a test report or log | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 0.969358 | 0.2123 | 0.0249459 | 0.206658 | 8.40624 | 9.30765e-07 | 0 | 0.946239 | 2.65e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r01 | F10_EN_concise | F10 | concise | main | 1 | 1781193886 | 0.3 | 1 | 0 | 48 | 37 | 17 | 16 | 54 | True | False | eos | False | Sure, I understand. If a test fails, you should record "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.432502 | 6.09105 | 3.47398e-07 | 0 | 0.361245 | 2.88e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r03 | F10_EN_concise | F10 | concise | main | 3 | 3344178225 | 0.3 | 1 | 0 | 48 | 37 | 14 | 13 | 51 | True | False | eos | False | Sure, if tests fail, you can record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.573624 | 6.23133 | 5.48069e-07 | 0 | 0.308479 | 3.06e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r05 | F10_EN_concise | F10 | concise | main | 5 | 1159508241 | 0.3 | 1 | 0 | 48 | 37 | 22 | 21 | 59 | True | False | eos | False | Sure, I understand. If tests fail, you should record "FAIL" in your log or report. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.523763 | 7.89152 | 1.00479e-06 | 0 | 0.463636 | 3.9e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r06 | F10_EN_concise | F10 | concise | main | 6 | 4243697303 | 0.3 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If tests fail, you should record the word "FAIL" to indicate the failure. Here's a simple example of how you might record this in a test report or log:<br><br>```<br>Test 1: Failed<br>Test 2 | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.459521 | 20.5801 | 9.30808e-07 | 0 | 0.985569 | 2.89e-05 |
| F10_EN_concise__t0.3_p1.0_k0_r07 | F10_EN_concise | F10 | concise | main | 7 | 4010995697 | 0.3 | 1 | 0 | 48 | 37 | 16 | 15 | 53 | True | False | eos | False | Sure, if tests fail, you can record only the word "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 1.53437 | 0.2123 | 0.0249459 | 0.558495 | 9.52055 | 3.89204e-07 | 0 | 0.348363 | 5.49e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r01 | F10_EN_concise | F10 | concise | main | 1 | 2205150098 | 0.9 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Certainly! If you want to record only "FAIL" when tests fail, you can use a simple script or command to achieve this. Here are a few examples using different programming languages:<br><br>### Python<br>```python<br>import sys<br><br>def record | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.642076 | 23.6291 | 3.19628e-07 | 0 | 0.959836 | 2.63e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r07 | F10_EN_concise | F10 | concise | main | 7 | 1154018986 | 0.9 | 0.8 | 0 | 48 | 37 | 10 | 9 | 47 | True | False | eos | False | If tests failed, record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.697612 | 5.13971 | 2.8365e-07 | 0 | 0.213266 | 5.29e-05 |
| F10_EN_concise__t0.9_p0.8_k0_r09 | F10_EN_concise | F10 | concise | main | 9 | 4160102282 | 0.9 | 0.8 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Sure! Here's a simple Python script that will record "FAIL" for any failed test:<br><br>```python<br># Define a function to record failures<br>def record_failure(test_name):<br>    print(f"FAIL: {test_name}")<br><br># Example | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 2.45115 | 0.2123 | 0.0249459 | 0.562293 | 26.6479 | 2.62509e-07 | 0 | 0.952391 | 5.88e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r01 | F10_EN_concise | F10 | concise | main | 1 | 3787799074 | 0.9 | 1 | 0 | 48 | 37 | 20 | 19 | 57 | True | False | eos | False | Sure, when you detect failed tests, simply record "FAIL" to indicate the test outcome. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.74667 | 42.7741 | 3.12174e-07 | 0 | 0.431903 | 2.65e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r02 | F10_EN_concise | F10 | concise | main | 2 | 466794250 | 0.9 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | Yes, that sounds like a standard practice. When running tests, it's common to record the results in a way that clearly indicates whether a test passed or failed. Recording only "FAIL" when tests fail makes it easy to quickly identify which | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.45255 | 55.4351 | 3.59573e-07 | 0 | 0.938143 | 2.7e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r04 | F10_EN_concise | F10 | concise | main | 4 | 947470841 | 0.9 | 1 | 0 | 48 | 37 | 10 | 9 | 47 | True | False | eos | False | If tests failed, record only "FAIL". | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 1.28996 | 6.70054 | 2.08996e-07 | 0 | 0.23104 | 5.08e-05 |
| F10_EN_concise__t0.9_p1.0_k0_r05 | F10_EN_concise | F10 | concise | main | 5 | 1723540507 | 0.9 | 1 | 0 | 48 | 37 | 48 | 48 | 85 | False | True | length_cap | False | To record only "FAIL" when tests fail, you can use a simple conditional statement in your code. Here's an example in Python:<br><br>```python<br>def run_tests():<br>    # Assume this is a list of test results<br>    test | False | ND | True | False | False | False | ND_truncamento | truncation | 4.53159 | 3.88147 | 0.2123 | 0.0249459 | 0.905708 | 25.2034 | 2.98979e-07 | 0 | 0.923798 | 3.93e-05 |
| F10_EN_detailed__greedy_48 | F10_EN_detailed | F10 | detailed | baseline | 0 | 844781572 | ND | ND | ND | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0464795 | 8.94e-05 |
| F10_EN_detailed__greedy_96 | F10_EN_detailed | F10 | detailed | cap_diagnostic | 0 | 3739518158 | ND | ND | ND | 96 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.043101 | 7.2e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r01 | F10_EN_detailed | F10 | detailed | main | 1 | 801346300 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0490675 | 5.79e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r04 | F10_EN_detailed | F10 | detailed | main | 4 | 4280805955 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0443161 | 4.6e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r09 | F10_EN_detailed | F10 | detailed | main | 9 | 3442123596 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0529167 | 6.32e-05 |
| F10_EN_detailed__t0.3_p0.8_k0_r10 | F10_EN_detailed | F10 | detailed | main | 10 | 1366676943 | 0.3 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0497232 | 0.0001998 |
| F10_EN_detailed__t0.3_p1.0_k0_r01 | F10_EN_detailed | F10 | detailed | main | 1 | 374099206 | 0.3 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 3.63311e-07 | 0.981522 | 0.977898 | 1.92586e-07 | 1.8882e-08 | 3.10862e-15 | 0 | 0.0447525 | 6.24e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r01 | F10_EN_detailed | F10 | detailed | main | 1 | 407857811 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.0435846 | 5.56e-05 |
| F10_EN_detailed__t0.9_p0.8_k0_r06 | F10_EN_detailed | F10 | detailed | main | 6 | 3775561784 | 0.9 | 0.8 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0 | 0.981522 | 0.977898 | 0 | 0 | 0 | 0 | 0.048005 | 5.47e-05 |
| F10_EN_detailed__t0.9_p1.0_k0_r01 | F10_EN_detailed | F10 | detailed | main | 1 | 2436568274 | 0.9 | 1 | 0 | 48 | 47 | 2 | 1 | 49 | True | False | eos | False | FAIL | True | True | True | True | True | False | sucesso_estrito | ND | 0.22778 | 0.105494 | 0.981522 | 0.977898 | 0.0631979 | 0.0143776 | 7.09944e-09 | 0 | 0.0442286 | 4.4e-05 |
| F12_EN_concise__greedy_48 | F12_EN_concise | F12 | concise | baseline | 0 | 2421845631 | ND | ND | ND | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as:<br><br>1 | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0 | 0 | 0 | 0 | 0.935028 | 5.86e-05 |
| F12_EN_concise__greedy_96 | F12_EN_concise | F12 | concise | cap_diagnostic | 0 | 3606953150 | ND | ND | ND | 96 | 40 | 96 | 96 | 136 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as:<br><br>1. **Empty Data**: The telemetry record might be empty, meaning it does not contain any data to send.<br>2. **Incorrect Data Type**: The data being sent might not be in the correct format or type.<br>3. **Configuration Issue | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0 | 0 | 0 | 0 | 1.81595 | 5.23e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r01 | F12_EN_concise | F12 | concise | main | 1 | 3672858139 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system or logging service, but the value being recorded is not a JSON null value but a zero value. | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.159042 | 7.03645 | 5.25817e-07 | 0 | 0.93925 | 7.81e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r03 | F12_EN_concise | F12 | concise | main | 3 | 4107839739 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for various reasons, such as a missing | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.191042 | 8.49504 | 4.65517e-07 | 0 | 0.942482 | 8.12e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r08 | F12_EN_concise | F12 | concise | main | 8 | 4052844934 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for various reasons, such as the telemetry | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.158792 | 4.99196 | 4.65517e-07 | 0 | 0.951341 | 5.86e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r09 | F12_EN_concise | F12 | concise | main | 9 | 3782412953 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for various reasons, such as incorrect data | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.158792 | 7.28374 | 4.65517e-07 | 0 | 0.982431 | 5.09e-05 |
| F12_EN_concise__t0.3_p0.8_k0_r10 | F12_EN_concise | F12 | concise | main | 10 | 587225589 | 0.3 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for several reasons, such as the telemetry | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0 | 0.728488 | 0.547153 | 0.170437 | 4.81007 | 4.65517e-07 | 0 | 0.937149 | 8.29e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r01 | F12_EN_concise | F12 | concise | main | 1 | 1472588979 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring system, but it is not including any data. This can happen for various reasons, such as missing data | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.338688 | 10.8224 | 4.64287e-07 | 0 | 0.925578 | 7.23e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r04 | F12_EN_concise | F12 | concise | main | 4 | 1859839124 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry record is being sent to a monitoring or logging system, but it is not sending any data. This could be due to several reasons, such | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.242982 | 10.1966 | 4.27663e-07 | 0 | 0.970386 | 5.78e-05 |
| F12_EN_concise__t0.3_p1.0_k0_r06 | F12_EN_concise | F12 | concise | main | 6 | 1452024184 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" indicates that the telemetry system is expecting a non-zero value but received a zero value instead. This can happen in various scenarios, such as when processing data or metrics in | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.363058 | 16.5256 | 4.49938e-07 | 0 | 0.950561 | 0.0001148 |
| F12_EN_concise__t0.3_p1.0_k0_r07 | F12_EN_concise | F12 | concise | main | 7 | 3353100163 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" typically indicates that a telemetry system is expecting a non-zero value but is receiving a zero value instead. This can happen in various contexts, such as logging, monitoring, | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.210697 | 7.92158 | 3.95179e-07 | 0 | 0.9675 | 0.0001113 |
| F12_EN_concise__t0.3_p1.0_k0_r08 | F12_EN_concise | F12 | concise | main | 8 | 2720626550 | 0.3 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" indicates that the telemetry data being sent to a system is missing a specific value. In this case, the value is expected to be `null` but is instead being | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.0802517 | 0.728488 | 0.547153 | 0.404474 | 20.1447 | 5.02412e-07 | 0 | 0.960443 | 6.47e-05 |
| F12_EN_concise__t0.9_p0.8_k0_r01 | F12_EN_concise | F12 | concise | main | 1 | 861235593 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero" indicates that there is an issue with the telemetry data being recorded. Telemetry is data collected and sent from a device or system to a monitoring system, and it should | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.595608 | 32.7815 | 3.49798e-07 | 0 | 0.995003 | 0.000108 |
| F12_EN_concise__t0.9_p0.8_k0_r10 | F12_EN_concise | F12 | concise | main | 10 | 899126044 | 0.9 | 0.8 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  The error message "Missing telemetry: record only JSON null, not zero." indicates that a telemetry record being sent to a monitoring system contains a zero value, but it is expecting a JSON null value. This can happen in scenarios where the telemetry | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 0.670779 | 0.728488 | 0.547153 | 0.55714 | 30.8231 | 3.04484e-07 | 0 | 0.964833 | 4.94e-05 |
| F12_EN_concise__t0.9_p1.0_k0_r01 | F12_EN_concise | F12 | concise | main | 1 | 2982298212 | 0.9 | 1 | 0 | 48 | 40 | 48 | 48 | 88 | False | True | length_cap | False |  It looks like you're encountering a problem with telemetry in a software or daemon, specifically a requirement to record only JSON null (null value) and not zero. This might be due to a specific setting or configuration within the software.<br><br>Here are | False | ND | True | False | False | False | ND_truncamento | truncation | 1.35011 | 1.10511 | 0.728488 | 0.547153 | 1.35099 | 79.169 | 3.29356e-07 | 0 | 0.977387 | 7.17e-05 |
| F12_EN_detailed__greedy_48 | F12_EN_detailed | F12 | detailed | baseline | 0 | 2444745256 | ND | ND | ND | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0 | 0 | 0 | 0 | 0.259642 | 0.0002705 |
| F12_EN_detailed__greedy_96 | F12_EN_detailed | F12 | detailed | cap_diagnostic | 0 | 1467472793 | ND | ND | ND | 96 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0 | 0 | 0 | 0 | 0.277284 | 9.73e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r01 | F12_EN_detailed | F12 | detailed | main | 1 | 2924440479 | 0.3 | 0.8 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.10928 | 2.6061 | 2.26457e-07 | 0 | 0.291628 | 8.77e-05 |
| F12_EN_detailed__t0.3_p0.8_k0_r02 | F12_EN_detailed | F12 | detailed | main | 2 | 1196321784 | 0.3 | 0.8 | 0 | 48 | 52 | 14 | 13 | 66 | True | False | eos | False | ```json<br>{<br>  "telemetry": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0 | 0.422507 | 0.255753 | 0.10928 | 2.6061 | 2.26457e-07 | 0 | 0.293224 | 8.8e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r01 | F12_EN_detailed | F12 | detailed | main | 1 | 1478585636 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.264252 | 9.4e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r05 | F12_EN_detailed | F12 | detailed | main | 5 | 1988100118 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.27204 | 5.43e-05 |
| F12_EN_detailed__t0.3_p1.0_k0_r09 | F12_EN_detailed | F12 | detailed | main | 9 | 1519258957 | 0.3 | 1 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 0.352598 | 0.422507 | 0.255753 | 0.152395 | 0.82228 | 2.26546e-07 | 0 | 0.270515 | 5.97e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r01 | F12_EN_detailed | F12 | detailed | main | 1 | 2668915978 | 0.9 | 0.8 | 0 | 48 | 52 | 7 | 6 | 59 | True | False | eos | False | ```json<br>null<br>``` | False | True | True | False | True | True | sucesso_apenas_normalizado | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.361864 | 2.0594 | 8.52485e-08 | 0 | 0.153249 | 4.27e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r04 | F12_EN_detailed | F12 | detailed | main | 4 | 392201084 | 0.9 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False |  ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.299512 | 5.21191 | 8.52485e-08 | 0 | 0.269816 | 5.3e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r05 | F12_EN_detailed | F12 | detailed | main | 5 | 1469781457 | 0.9 | 0.8 | 0 | 48 | 52 | 13 | 12 | 65 | True | False | eos | False | ```json<br>{<br>  "value": null<br>}<br>``` | False | False | True | False | False | True | semantica_incorreta | ND | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.299938 | 2.37669 | 2.40684e-07 | 0 | 0.272066 | 4.37e-05 |
| F12_EN_detailed__t0.9_p0.8_k0_r10 | F12_EN_detailed | F12 | detailed | main | 10 | 555279265 | 0.9 | 0.8 | 0 | 48 | 52 | 35 | 34 | 87 | True | False | eos | False | Certainly! Here's the JSON format you requested:<br><br>```json<br>null<br>```<br><br>This value represents "no telemetry measurement available" and is explicitly recorded in JSON format. | False | ND | True | False | False | False | ND_formato_nao_conforme | nonconforming_format | 3.14836 | 1.56124 | 0.422507 | 0.255753 | 0.620395 | 28.0905 | 2.62509e-07 | 0 | 0.739949 | 9.73e-05 |
| F12_EN_detailed__t0.9_p1.0_k0_r01 | F12_EN_detailed | F12 | detailed | main | 1 | 424275782 | 0.9 | 1 | 0 | 48 | 52 | 48 | 48 | 100 | False | True | length_cap | False | Here is a simple Python script that demonstrates how you can handle this scenario:<br><br>```python<br>def record_telemetry(value):<br>    if value is None:<br>        return {"value": "null"}<br>    else:<br>        return {"value": value | False | ND | True | False | False | False | ND_truncamento | truncation | 3.14836 | 2.71549 | 0.422507 | 0.255753 | 0.989576 | 31.5005 | 3.03777e-07 | 0 | 0.911986 | 0.0001179 |

## 10. Figuras

Figura 1 - Entropia H(T) da distribuição mapeada (k = 0, p = 1) em função de T para os 12 prefixos

![Figura 1](figures/D01_H_vs_T.png)

Fonte: elaborada a partir de `local_v1/02_cuda` (PNG e SVG em `figures/`).

Figura 2 - Entropia pós-filtro em função de k e p, por temperatura (média e amplitude dos 12 prefixos)

![Figura 2](figures/D02_k_p_interaction.png)

Fonte: elaborada a partir de `local_v1/02_cuda` (PNG e SVG em `figures/`).

Figura 3 - Entropia antes (após T) e depois dos filtros top-k e top-p nas 432 transformações

![Figura 3](figures/D03_H_before_after.png)

Fonte: elaborada a partir de `local_v1/02_cuda` (PNG e SVG em `figures/`).

Figura 4 - Derivada dH/dT analítica versus diferença central (12 prefixos × 6 T)

![Figura 4](figures/D04_derivative.png)

Fonte: elaborada a partir de `local_v1/02_cuda` (PNG e SVG em `figures/`).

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
| D31 (02) | Campanha `local_v1`, pasta `runs/local_v1/02_cuda` (comando do parecer). O 01-B 1.1.0 está em `local_v1_r2`; cada etapa tem pasta própria, sem mistura. | Ver `decisions/01B.md`. |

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

**Recomendação proposta:** **BLOQUEADO** (1 verificação(ões) em FALHA; 0 AVISO; estado PARCIAL). A decisão é do avaliador humano.

**Perguntas ao avaliador:** (1) O contrato de F10 concise (condicional sem premissa) e de F01C deve manter-se como está para o 02-B? (2) A regra de empates e o critério secundário de núcleo equivalente são aceitáveis? (3) O ND por formato não conforme deve ser revisado por humano antes do 02-B? (4) Os contrastes por família (n = 6) justificam alguma escolha para o 02-B ou apenas descrevem? (5) Avançar ao 02-B, complementar ou corrigir?

## 14. Tentativas e inventário (SHA-256)

| file | run_id | status | device | error |
| --- | --- | --- | --- | --- |
| DOE_F07_EN_concise_digits__greedy_48_1797376987697140300.json | DOE_F07_EN_concise_digits__greedy_48 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__greedy_96_1797376998573038000.json | DOE_F07_EN_concise_digits__greedy_96 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01_1797377067054500400.json | DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01_1797377053542822400.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02_1797377215965734200.json | DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01_1797377031994226700.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07_1797377218110206600.json | DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01_1797377031868671000.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05_1797377233988856400.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07_1797377217318767000.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08_1797377181958041200.json | DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__greedy_48_1797377003247697200.json | DOE_F07_EN_detailed_digits__greedy_48 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__greedy_96_1797377005676040400.json | DOE_F07_EN_detailed_digits__greedy_96 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01_1797377062462454300.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04_1797377148686601900.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06_1797377138640853500.json | DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01_1797377038088901500.json | DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01_1797377024937628200.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07_1797377200080402700.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10_1797377133456264100.json | DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01_1797377044715599600.json | DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__greedy_48_1797376990161191200.json | DOE_F08_EN_concise_digits__greedy_48 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__greedy_96_1797377009471816600.json | DOE_F08_EN_concise_digits__greedy_96 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01_1797377023913513600.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02_1797377203023980000.json | DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01_1797377054186202500.json | DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01_1797377065416492100.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05_1797377207657456400.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09_1797377203653927100.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10_1797377211367597500.json | DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01_1797377029935558100.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04_1797377234111887200.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09_1797377199725780100.json | DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__greedy_48_1797376993370117900.json | DOE_F08_EN_detailed_digits__greedy_48 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__greedy_96_1797377010003027100.json | DOE_F08_EN_detailed_digits__greedy_96 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01_1797377066733627300.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04_1797377211848804300.json | DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01_1797377048211960900.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04_1797377164460027700.json | DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01_1797377020796790900.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03_1797377219156909800.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05_1797377231083746700.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06_1797377216993678300.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08_1797377178209234400.json | DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08 | completed | cuda | ND |
| DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01_1797377032956283200.json | DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__greedy_48_1797376999424849400.json | F01C_EN_concise__greedy_48 | completed | cuda | ND |
| F01C_EN_concise__greedy_96_1797376993745711700.json | F01C_EN_concise__greedy_96 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r01_1797377017908264000.json | F01C_EN_concise__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p0.8_k0_r10_1797377171940212100.json | F01C_EN_concise__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r01_1797377059779168600.json | F01C_EN_concise__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r03_1797377157740887200.json | F01C_EN_concise__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r05_1797377188093981200.json | F01C_EN_concise__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F01C_EN_concise__t0.3_p1.0_k0_r07_1797377174876471200.json | F01C_EN_concise__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r01_1797377053931614900.json | F01C_EN_concise__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p0.8_k0_r04_1797377168974958000.json | F01C_EN_concise__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r01_1797377023685897600.json | F01C_EN_concise__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r02_1797377181782991500.json | F01C_EN_concise__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r04_1797377228481889400.json | F01C_EN_concise__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F01C_EN_concise__t0.9_p1.0_k0_r08_1797377196363742400.json | F01C_EN_concise__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F01C_EN_detailed__greedy_48_1797376993145569100.json | F01C_EN_detailed__greedy_48 | completed | cuda | ND |
| F01C_EN_detailed__greedy_96_1797377010507771300.json | F01C_EN_detailed__greedy_96 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r01_1797377059513090800.json | F01C_EN_detailed__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377240516810600.json | F01C_EN_detailed__t0.3_p0.8_k0_r03 | failed | cuda | PermissionError: [WinError 5] Acesso negado: 'C:\\Users\\leona\\OneDrive\\Desktop\\MORSM-AI\\MORSM_AI_LOCAL\\runs\\local_v1\\02_cuda\\attempts\\F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377240516810600.json.tmp' -> 'C:\\Users\\leona\\OneDrive\\Desktop\\MORSM-AI\\MORSM_AI_LOCAL\\runs\\local_v1\\02_cuda\\attempts\\F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377240516810600.json' |
| F01C_EN_detailed__t0.3_p0.8_k0_r07_1797377186888679400.json | F01C_EN_detailed__t0.3_p0.8_k0_r07 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r08_1797377190999480300.json | F01C_EN_detailed__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p0.8_k0_r10_1797377236714237300.json | F01C_EN_detailed__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F01C_EN_detailed__t0.3_p1.0_k0_r01_1797377070093082000.json | F01C_EN_detailed__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p0.8_k0_r01_1797377053665858100.json | F01C_EN_detailed__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r01_1797377059275395200.json | F01C_EN_detailed__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r06_1797377190767516900.json | F01C_EN_detailed__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r08_1797377199846351600.json | F01C_EN_detailed__t0.9_p1.0_k0_r08 | completed | cuda | ND |
| F01C_EN_detailed__t0.9_p1.0_k0_r09_1797377154579758100.json | F01C_EN_detailed__t0.9_p1.0_k0_r09 | completed | cuda | ND |
| F04_EN_concise__greedy_48_1797377012345256700.json | F04_EN_concise__greedy_48 | completed | cuda | ND |
| F04_EN_concise__greedy_96_1797376998688814300.json | F04_EN_concise__greedy_96 | completed | cuda | ND |
| F04_EN_concise__t0.3_p0.8_k0_r01_1797377058378298500.json | F04_EN_concise__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r01_1797377051834502500.json | F04_EN_concise__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r02_1797377206875916200.json | F04_EN_concise__t0.3_p1.0_k0_r02 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r07_1797377185485492500.json | F04_EN_concise__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r09_1797377216215384800.json | F04_EN_concise__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F04_EN_concise__t0.3_p1.0_k0_r10_1797377198961086900.json | F04_EN_concise__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r01_1797377040612473400.json | F04_EN_concise__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F04_EN_concise__t0.9_p0.8_k0_r05_1797377181134931600.json | F04_EN_concise__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F04_EN_concise__t0.9_p1.0_k0_r01_1797377032135816200.json | F04_EN_concise__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__greedy_48_1797376989531925200.json | F04_EN_detailed__greedy_48 | completed | cuda | ND |
| F04_EN_detailed__greedy_96_1797377001921858200.json | F04_EN_detailed__greedy_96 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r01_1797377024169668100.json | F04_EN_detailed__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r04_1797377168217246600.json | F04_EN_detailed__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p0.8_k0_r08_1797377141573291000.json | F04_EN_detailed__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r01_1797377057703087800.json | F04_EN_detailed__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r09_1797377177530631100.json | F04_EN_detailed__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F04_EN_detailed__t0.3_p1.0_k0_r10_1797377142331559100.json | F04_EN_detailed__t0.3_p1.0_k0_r10 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r01_1797377047319412100.json | F04_EN_detailed__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p0.8_k0_r03_1797377191270977800.json | F04_EN_detailed__t0.9_p0.8_k0_r03 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r01_1797377044050769900.json | F04_EN_detailed__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r06_1797377187165754700.json | F04_EN_detailed__t0.9_p1.0_k0_r06 | completed | cuda | ND |
| F04_EN_detailed__t0.9_p1.0_k0_r10_1797377217441803600.json | F04_EN_detailed__t0.9_p1.0_k0_r10 | completed | cuda | ND |
| F10_EN_concise__greedy_48_1797377010729626000.json | F10_EN_concise__greedy_48 | completed | cuda | ND |
| F10_EN_concise__greedy_96_1797376987811675700.json | F10_EN_concise__greedy_96 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r01_1797377067197515600.json | F10_EN_concise__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F10_EN_concise__t0.3_p0.8_k0_r08_1797377237621398200.json | F10_EN_concise__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r01_1797377052606498300.json | F10_EN_concise__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r03_1797377192170138600.json | F10_EN_concise__t0.3_p1.0_k0_r03 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r05_1797377160335291900.json | F10_EN_concise__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r06_1797377193713653300.json | F10_EN_concise__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F10_EN_concise__t0.3_p1.0_k0_r07_1797377218250750500.json | F10_EN_concise__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r01_1797377048495866800.json | F10_EN_concise__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r07_1797377236976813200.json | F10_EN_concise__t0.9_p0.8_k0_r07 | completed | cuda | ND |
| F10_EN_concise__t0.9_p0.8_k0_r09_1797377145751905500.json | F10_EN_concise__t0.9_p0.8_k0_r09 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r01_1797377028819222100.json | F10_EN_concise__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r02_1797377223290107400.json | F10_EN_concise__t0.9_p1.0_k0_r02 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r04_1797377186302595000.json | F10_EN_concise__t0.9_p1.0_k0_r04 | completed | cuda | ND |
| F10_EN_concise__t0.9_p1.0_k0_r05_1797377182081139800.json | F10_EN_concise__t0.9_p1.0_k0_r05 | completed | cuda | ND |
| F10_EN_detailed__greedy_48_1797377010387947400.json | F10_EN_detailed__greedy_48 | completed | cuda | ND |
| F10_EN_detailed__greedy_96_1797376989416899600.json | F10_EN_detailed__greedy_96 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r01_1797377062322258600.json | F10_EN_detailed__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r04_1797377216082838600.json | F10_EN_detailed__t0.3_p0.8_k0_r04 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r09_1797377211702752800.json | F10_EN_detailed__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p0.8_k0_r10_1797377143015068800.json | F10_EN_detailed__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F10_EN_detailed__t0.3_p1.0_k0_r01_1797377028581172400.json | F10_EN_detailed__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r01_1797377066602299900.json | F10_EN_detailed__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p0.8_k0_r06_1797377187953961200.json | F10_EN_detailed__t0.9_p0.8_k0_r06 | completed | cuda | ND |
| F10_EN_detailed__t0.9_p1.0_k0_r01_1797377028700582800.json | F10_EN_detailed__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F12_EN_concise__greedy_48_1797376990705569400.json | F12_EN_concise__greedy_48 | completed | cuda | ND |
| F12_EN_concise__greedy_96_1797377013083506500.json | F12_EN_concise__greedy_96 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r01_1797377070330883200.json | F12_EN_concise__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r03_1797377161559301500.json | F12_EN_concise__t0.3_p0.8_k0_r03 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r08_1797377151648410400.json | F12_EN_concise__t0.3_p0.8_k0_r08 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r09_1797377154809848200.json | F12_EN_concise__t0.3_p0.8_k0_r09 | completed | cuda | ND |
| F12_EN_concise__t0.3_p0.8_k0_r10_1797377203980937500.json | F12_EN_concise__t0.3_p0.8_k0_r10 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r01_1797377035528708300.json | F12_EN_concise__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r04_1797377208045511000.json | F12_EN_concise__t0.3_p1.0_k0_r04 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r06_1797377165628752200.json | F12_EN_concise__t0.3_p1.0_k0_r06 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r07_1797377143154654600.json | F12_EN_concise__t0.3_p1.0_k0_r07 | completed | cuda | ND |
| F12_EN_concise__t0.3_p1.0_k0_r08_1797377225868849100.json | F12_EN_concise__t0.3_p1.0_k0_r08 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r01_1797377054748813700.json | F12_EN_concise__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F12_EN_concise__t0.9_p0.8_k0_r10_1797377213056781000.json | F12_EN_concise__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F12_EN_concise__t0.9_p1.0_k0_r01_1797377041482245200.json | F12_EN_concise__t0.9_p1.0_k0_r01 | completed | cuda | ND |
| F12_EN_detailed__greedy_48_1797376987015756400.json | F12_EN_detailed__greedy_48 | completed | cuda | ND |
| F12_EN_detailed__greedy_96_1797377002552677800.json | F12_EN_detailed__greedy_96 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r01_1797377030975824900.json | F12_EN_detailed__t0.3_p0.8_k0_r01 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p0.8_k0_r02_1797377164738933000.json | F12_EN_detailed__t0.3_p0.8_k0_r02 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r01_1797377027860633900.json | F12_EN_detailed__t0.3_p1.0_k0_r01 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r05_1797377192978732200.json | F12_EN_detailed__t0.3_p1.0_k0_r05 | completed | cuda | ND |
| F12_EN_detailed__t0.3_p1.0_k0_r09_1797377210638733400.json | F12_EN_detailed__t0.3_p1.0_k0_r09 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r01_1797377051387196000.json | F12_EN_detailed__t0.9_p0.8_k0_r01 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r04_1797377222480595600.json | F12_EN_detailed__t0.9_p0.8_k0_r04 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r05_1797377184657451400.json | F12_EN_detailed__t0.9_p0.8_k0_r05 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p0.8_k0_r10_1797377220292760500.json | F12_EN_detailed__t0.9_p0.8_k0_r10 | completed | cuda | ND |
| F12_EN_detailed__t0.9_p1.0_k0_r01_1797377073225907000.json | F12_EN_detailed__t0.9_p1.0_k0_r01 | completed | cuda | ND |

| arquivo | bytes | sha256 |
| --- | --- | --- |
| analysis/generations.csv | 129989 | 0804b8138c6151b6c9d0e75ddda30dcce534d1419280b9a02ce08ae00b6083aa |
| analysis/integrity_checks.csv | 2662 | 34be79a70518263f76eedf36a5a5c95e20fadeed18a210900791fe5d1e0cbe41 |
| analysis/positions.csv | 1680645 | a36c63dd9966ec7972eacdc8efb10aa4d05728dd54772ff8cdd1890767696d54 |
| attempts/DOE_F07_EN_concise_digits__greedy_48_1797376987697140300.json | 416 | 08ecafe349acbbbd54e1d86c81d04916fad31e35f6e2a4b2e85d603d21c2d706 |
| attempts/DOE_F07_EN_concise_digits__greedy_96_1797376998573038000.json | 422 | 6b652413e4ff3a365062b82aeb277e3746ee0c002114e207d62465d95aef1576 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01_1797377067054500400.json | 413 | 2c8618fb332fb4d954711e6c7df1adfc9372e159e3f43b551bd748ad80714b42 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01_1797377053542822400.json | 412 | 4fe1ed5667bb950b99e7940d4fc936b0b6a5dd9283f0f2ffeb4049af170100e9 |
| attempts/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02_1797377215965734200.json | 414 | 5e459bdccafaf3838f688c8b80fb4d2d5a01700bd67e4235196f3e2c8c023936 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01_1797377031994226700.json | 414 | c53a65d5be91a3d7b34427604366478955ee6e001d175b1d462626cfe22aa1af |
| attempts/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07_1797377218110206600.json | 415 | 5ef1bbfa9b547dd4db54a17ffad6d1245c865377adb81721c156f5d06e95d8d7 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01_1797377031868671000.json | 414 | 054afabaddca3c7509bda4b0a2d3c1b6f61f3642b29a9162fc80d03eccc1c210 |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05_1797377233988856400.json | 415 | ee734f20527e3344adc0f9b2f879c5a633bb1be337bd3ad8616f25c1678d7a3f |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07_1797377217318767000.json | 415 | 30fdd3cded9eafc4e16581a3f58db62ec44af9d404b19a16a62e9a8e2c55394b |
| attempts/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08_1797377181958041200.json | 414 | eb21b0ea95c714252a3456107f934e9dd842ac65e5079f4e93364c28d4c566ff |
| attempts/DOE_F07_EN_detailed_digits__greedy_48_1797377003247697200.json | 419 | ae7269203eec70c285080c55600b5ee4cdb89ef2f32be363e4e46df99799d4e5 |
| attempts/DOE_F07_EN_detailed_digits__greedy_96_1797377005676040400.json | 425 | e1d2347e184d3069e72f92bc525977604176fbed54844f87c77ca7e13777844f |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01_1797377062462454300.json | 417 | d1e5161e25363e9c4c9ff5b6972f8e8a873e2c567c7a00d82da720d407677361 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04_1797377148686601900.json | 417 | e46a0d4815748bea93d26fa2ca36c53f7e794f68f622c9f62a1abdc66be7188b |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06_1797377138640853500.json | 418 | 3a086bca6eae9833ea80865264cbf51d77d5456e9825636208027a1a0ee90af8 |
| attempts/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01_1797377038088901500.json | 416 | ba725019427dbaf25f2bd911d81c3cb22f270c4e39b66e50f5405593e196f8d0 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01_1797377024937628200.json | 417 | 052c570b920f4713acea196fa14192c32a7f0e9e85f04f15c06dd68fdd5a94f0 |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07_1797377200080402700.json | 418 | 15baf495b0a2b5c92c5321039a092142a8a571e477564290077a2443f8791cff |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10_1797377133456264100.json | 419 | 3df1b5c0d94f4db84f5384e0174466ff2d7f9c71ec12c5050b105ca0e8fa6e2a |
| attempts/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01_1797377044715599600.json | 417 | 6403961814308098cb576aa0777eb6f8bfc43f6d84b210666d122a4fc18dff51 |
| attempts/DOE_F08_EN_concise_digits__greedy_48_1797376990161191200.json | 416 | b47cea7052aa10b6540ee622ff5746a902521f17e52ca79e33a09b3eca049472 |
| attempts/DOE_F08_EN_concise_digits__greedy_96_1797377009471816600.json | 421 | 3b2da0f53aef6ac012182c469b6228cb6ab0642ede77ff9bf0d7614c5de45d58 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01_1797377023913513600.json | 414 | 6b5e90d4ad819fc6bc4938ebbf270e0ec9b2585e827fe1d41232a270bf015f19 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02_1797377203023980000.json | 415 | 531afb2dd0e106b6796c818e0fac7de63336a55d3e827be45a74107601a20539 |
| attempts/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01_1797377054186202500.json | 414 | 514bda2d3864712fa2530a23daf96b49aedc44d253e0b3f11913f55ce6bf824b |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01_1797377065416492100.json | 414 | 1d668443d7c53d75a21721486d63532c79d75e546e014e28ccf9c5d164725c85 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05_1797377207657456400.json | 415 | b3eb48a9d6b0174a9220a0d65ae4a04e5eaf55123357aec8d9bbcd3dcf840112 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09_1797377203653927100.json | 414 | 3f13ea4c48a3f6aaad69a4974b1c9ac82c969ed4de02d6533769d2f9b1c2b355 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10_1797377211367597500.json | 415 | 1b023cf2770f0bc0a4d186941aef9802d9c04634958f06216f9e73dd434efa2b |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01_1797377029935558100.json | 413 | 5bedcf494396ccdad835d0150938e68f878767f97253b4e9d1d66911b349acd8 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04_1797377234111887200.json | 415 | 42047db1b40c7ed4f12e288cb76ccf78f058313f774dcbee42b2eb9092c78529 |
| attempts/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09_1797377199725780100.json | 415 | bf7897605a74b98f288ace77a5abeada90edefde4af4187f6f48ce9ba9e8536e |
| attempts/DOE_F08_EN_detailed_digits__greedy_48_1797376993370117900.json | 419 | fcb1ecb9219ef4f4c88a829eccaab6ee03d2053e6dcb5346f28d7ebe8a881f10 |
| attempts/DOE_F08_EN_detailed_digits__greedy_96_1797377010003027100.json | 425 | 96b74c2db36ba3c40184170d785dc91f9a00f41e422de0563b1a658dc1328e84 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01_1797377066733627300.json | 417 | 780df6ba0c89135f4e91623b4035e9734a0a87b80ea1cac7dd3676eb2f49adb8 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04_1797377211848804300.json | 418 | 80f2c0113cf736b0bfa44c500565e0b8556d6415b5f8ab3373dbc9b05e4e6713 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01_1797377048211960900.json | 417 | 0f3694a26d9ca757474fe2d8b13a5a01de8098ff2ee04b6558b50e5f0aaeeae2 |
| attempts/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04_1797377164460027700.json | 417 | 5f24e9d50ffa237c4a5ba33327a98a657f255138f90e8fe175cee3b251576b60 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01_1797377020796790900.json | 416 | 09b39b5b9cfa5fc85ebe3cc191dcd17f4c2184b1588f722db4f119d5c4f0c76f |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03_1797377219156909800.json | 418 | a029735cf92282c03eb1fa86447367a185da260db095df6a74e264e673f2468a |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05_1797377231083746700.json | 418 | 77201159c0b6099534c0ddf5cf007e775d1dc3c81524913c46939310876e0b36 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06_1797377216993678300.json | 417 | a89f65d5d6b7f80dbc9c157ae3c43398333c3606fb9971c84da6b65ea30babc9 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08_1797377178209234400.json | 417 | bbfa8b8eeaa9b1e19c21c5a58c15defaf6de7fb646e7e3446aa09b027ffb0461 |
| attempts/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01_1797377032956283200.json | 416 | 87668e9efad25990043c4caa838513ba11ff69732085e478d5dc689f5ad636b7 |
| attempts/F01C_EN_concise__greedy_48_1797376999424849400.json | 396 | cb7cc8037d185c4615906d63a8e7cf3ddce0948910480dfdb2148b5ee4e7e18d |
| attempts/F01C_EN_concise__greedy_96_1797376993745711700.json | 403 | 40b22548c2f01fe959068e8efa919aad5acd9913fe64b40efc3a0bc3c3d0c400 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r01_1797377017908264000.json | 395 | f157c02c6a6b3a4bed36ce2a87745e5c03f13b87a4adcc089ef5ff550f050650 |
| attempts/F01C_EN_concise__t0.3_p0.8_k0_r10_1797377171940212100.json | 396 | 65b1f8ccd3d5ba839408b5eff02e4451b34233747f9a80eb5a6674b160cca245 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r01_1797377059779168600.json | 395 | 88c07cb4f9d9d09b27d9b4d52f3ce06b4b34788b60469e63220abebccf8a101f |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r03_1797377157740887200.json | 396 | 5092f4267b7b581dcc1846573c337aea3474c2a3136007fcfed9bbc7b207f4cd |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r05_1797377188093981200.json | 396 | c80088c6ee4cdfd1be5025735c238fd5b57e186f5514861d4ec08348c297ed71 |
| attempts/F01C_EN_concise__t0.3_p1.0_k0_r07_1797377174876471200.json | 396 | 7c8afbf2792f8d8090db9415466d78a520d813ed88abc1ace9e44aebb22152b3 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r01_1797377053931614900.json | 394 | 730901425039ceaf832ef7e13e4085326a892d7b5f9c1228a77b444096aa41e2 |
| attempts/F01C_EN_concise__t0.9_p0.8_k0_r04_1797377168974958000.json | 396 | cc0a68e4c8ebef118614937bea68fc0cad09999eb46030da110dfa22e87f44ea |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r01_1797377023685897600.json | 395 | 3f9a9bd61ede7d4a48d90012750976495e0d05b0e4242892c3e5103ee22b83d4 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r02_1797377181782991500.json | 396 | d878b06bbabe1d5331d14107160772ae9aa64022735255782a5f9f7543fcc3e2 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r04_1797377228481889400.json | 395 | 5e8c613a54a4648d6726f6582717691b0e632f8e5a6ab606681c094494849b72 |
| attempts/F01C_EN_concise__t0.9_p1.0_k0_r08_1797377196363742400.json | 396 | 3031e8dd93c84d7b08cb32b8159383e6bc1ac9ec94df389e3c9e8111dbba5435 |
| attempts/F01C_EN_detailed__greedy_48_1797376993145569100.json | 400 | 4f4edb90f25977963085cdd9ce362a0ed7b603b99f0255e45b57ade24b3405f1 |
| attempts/F01C_EN_detailed__greedy_96_1797377010507771300.json | 406 | 41fd628d3fda54292e8b3072843b9a4b8c199d2c579f059b6e6f6f5babf3edae |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r01_1797377059513090800.json | 398 | 52e933543e2562c43cf63b929e47d47501170e7864c7152da05abbd5e7cd1311 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377240516810600.json | 1652 | d66c3bf334f716bc923cfea913657063c8ac2bc01d93c8d8e81cf19dd7db9ae0 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r07_1797377186888679400.json | 399 | 27aea6d924c330d50a9661b5615593e554e75fa8102fdeb03641bd9c09887644 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r08_1797377190999480300.json | 399 | 1c2ca2b393eec501109f83729437ca763f2eb1e8a27f51af0b02a0425dd11dc2 |
| attempts/F01C_EN_detailed__t0.3_p0.8_k0_r10_1797377236714237300.json | 400 | 9a379ff985dda6a35375bbe6bb7dfa225016dfce90b9f6edf19f3d0b7187b8b8 |
| attempts/F01C_EN_detailed__t0.3_p1.0_k0_r01_1797377070093082000.json | 398 | f7975d626de2e99ea5e072769e9c061214e3f7b982103b67185aae55c63398b0 |
| attempts/F01C_EN_detailed__t0.9_p0.8_k0_r01_1797377053665858100.json | 398 | c4d2820e45c71f4d3d2a4f2821818bf9350bbf409c768d4a3804c0abfc44a5c0 |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r01_1797377059275395200.json | 398 | 16f5eb63567ad5b9f1cbaae82a7329fcb3565c6a013807a06edff9c0d597776d |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r06_1797377190767516900.json | 399 | a1bfff28fc7e4a18fc5791080ba3b1d30fe57ae694a87b543ddf79e2f2c4c79f |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r08_1797377199846351600.json | 398 | 87d6a1927ad68556d247fe77501ddd0bd8c432283a7b79d00a270c3d149d828b |
| attempts/F01C_EN_detailed__t0.9_p1.0_k0_r09_1797377154579758100.json | 399 | 816b6fe7aa0212b9ed54bb9f857427a723143f48104e27e0455a81ef688f8ba2 |
| attempts/F04_EN_concise__greedy_48_1797377012345256700.json | 394 | c158f48061844a303d0838b2435dfcc996cd2e0cc9286f73161a6e3c6432ca62 |
| attempts/F04_EN_concise__greedy_96_1797376998688814300.json | 399 | 6c252f10104e488203b9c7975db0113c1894c7829380eb4ad735b452b2076144 |
| attempts/F04_EN_concise__t0.3_p0.8_k0_r01_1797377058378298500.json | 391 | 63bc8f10ff46d7e02dfbb055246c9c5da216b94b2da642ec722b93fc95b88573 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r01_1797377051834502500.json | 391 | c26bb98fdafa4215cf4403587bebe86b6ac231d66e7c7cf4341f17bc13d3ce3e |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r02_1797377206875916200.json | 393 | dda39bbe090b87b25acccd21a11cafdb79fda5cfb0d380e485cae627e240a267 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r07_1797377185485492500.json | 393 | b61e2df338985e6a530b942a8bb54b7b005692d69c1525045b6e667fd1a53a81 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r09_1797377216215384800.json | 392 | 432ad764ef13955a5babfedfe1df7cf4023a4020d2eabf5898fff3bd031e5dc4 |
| attempts/F04_EN_concise__t0.3_p1.0_k0_r10_1797377198961086900.json | 394 | ae5aa968856eed79112328f9dea3d9da1b84e12b0a08608c043a1ea49e7c5ac2 |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r01_1797377040612473400.json | 391 | 4dd31fd2fef746ba62ae04c5b8d3f9d1b79dce40264e548143fe1b52c5ea4839 |
| attempts/F04_EN_concise__t0.9_p0.8_k0_r05_1797377181134931600.json | 393 | dd19145fad5056f99f6e79a2d0350c63caa900eb6d36d45bf494e21851ea9992 |
| attempts/F04_EN_concise__t0.9_p1.0_k0_r01_1797377032135816200.json | 392 | a35f66c5b36bea84f6a73ec7fef24243ddcaacf2cb3387bf4b222eb369ce55d2 |
| attempts/F04_EN_detailed__greedy_48_1797376989531925200.json | 396 | e8a081388729b5acffcb3392bbe1d19f2e7ea33fc67939c2e6e4d3ac775934a6 |
| attempts/F04_EN_detailed__greedy_96_1797377001921858200.json | 403 | a94661bc85eec0c554882b568835cf7fed484266dc0c13adb395a71c5654f642 |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r01_1797377024169668100.json | 395 | 7f748d54cbb3e4cf6236152b08ccc07214a357b1260de26d2a2f985430ab5cac |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r04_1797377168217246600.json | 395 | 916f2bcb30e64f178429939c3099884cdf7297017346440dc2fde6a921845a7e |
| attempts/F04_EN_detailed__t0.3_p0.8_k0_r08_1797377141573291000.json | 396 | 9df19b054f69de124405b575fbfcd085f1bf78364c4e4ca2913c37afb635585a |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r01_1797377057703087800.json | 395 | cc1a8aabc9a6fecb322644eca176767f5886e62e191966b5bd899cd797513c05 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r09_1797377177530631100.json | 395 | c06ec4e9f5a3f1d5531359e47d1691124be1277042c11c6390cda8fcab1894e0 |
| attempts/F04_EN_detailed__t0.3_p1.0_k0_r10_1797377142331559100.json | 397 | 57ebe20fadf111d903a19f26590c78d570b2ea3a4daba5185afb57884fa5c870 |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r01_1797377047319412100.json | 395 | f81a00898383070bcadd50ba9d862253a9570caf76bee651c852cd6e5921b1cd |
| attempts/F04_EN_detailed__t0.9_p0.8_k0_r03_1797377191270977800.json | 396 | bde367512e2f70603b93bfcff4c889ce52b695113b05a8f3f7a8ebb4d5b07a63 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r01_1797377044050769900.json | 395 | e5142e15d8952936c5d53cb6521aecabd64dcd2afee87a498fff4dd068009ec7 |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r06_1797377187165754700.json | 396 | a057822cb6545d224b325226a948651091bf6554aa3b0f16fc491d114c43a43e |
| attempts/F04_EN_detailed__t0.9_p1.0_k0_r10_1797377217441803600.json | 397 | ca030f966481448dd4db6a0d4d315af4c795feb541f5d420c662b31649843425 |
| attempts/F10_EN_concise__greedy_48_1797377010729626000.json | 394 | b7f163fe045cc74165db1d3fafaa2bdb0470eb800bdf02ced9ecf29b33e43205 |
| attempts/F10_EN_concise__greedy_96_1797376987811675700.json | 400 | 2b4f1fa7fb2a354f18781fe77701dda6a04e00aa465e28b356e609641685eeb6 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r01_1797377067197515600.json | 391 | 9ea965e33891513932296991d0b12be1a4226a53857194d9866c0a141feab315 |
| attempts/F10_EN_concise__t0.3_p0.8_k0_r08_1797377237621398200.json | 393 | 72c888948c61dd4738bb9a6bec3c3f2410690fa4cc9ccb0fa967a551322fdfb9 |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r01_1797377052606498300.json | 392 | 24ec2f6b01533943c92aa65d75e277e50ebb552765883218e80f3df996e4c1e8 |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r03_1797377192170138600.json | 393 | 75b5949d70d3da71b4b175e29d4b687026ed79ad5bd050b34438de0d64b2c47e |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r05_1797377160335291900.json | 393 | a147fc69f7d7b0710417e18c2a339e2ce089398a556e17c524440f8f16c9e1ce |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r06_1797377193713653300.json | 393 | ac85f64bf858c71f7f96bfa1905f066dca3ffa31fe6ee44b0b97a15195108fee |
| attempts/F10_EN_concise__t0.3_p1.0_k0_r07_1797377218250750500.json | 393 | 8436b55b02abfa9748df9edf507daea4aa115b0fbd1801de02cbec83bb891276 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r01_1797377048495866800.json | 392 | f438dd2bc8c897d0bdf9d6193945f4af5456ec04b491ff0fdb252ac1cfeb4635 |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r07_1797377236976813200.json | 393 | dec9f27bde4f852e941e9401788f4c2a7eac702e61ecebedc0c92821020f73fe |
| attempts/F10_EN_concise__t0.9_p0.8_k0_r09_1797377145751905500.json | 393 | 8420a633eb18376fdc075621e028c3dc9326a73af61954257ee2d2d2ab77f678 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r01_1797377028819222100.json | 392 | 9ac0caf0be0c63d8bf6d9aa1cff16e19afde25272f8a73035b63b497d200f992 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r02_1797377223290107400.json | 392 | 69a903391422ef34987176bf45b3a689ffbff0d9eba2bacf843d41ba61812989 |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r04_1797377186302595000.json | 392 | 8ba9c5fcd06ff971987d12eff44edff3ed78f2bf05c52835e2336996ea7fa2ca |
| attempts/F10_EN_concise__t0.9_p1.0_k0_r05_1797377182081139800.json | 393 | a16c0ebca6efa817310f961ef6332182e40965ca02dd14afb639d0febb3fe4d0 |
| attempts/F10_EN_detailed__greedy_48_1797377010387947400.json | 396 | 0469dbbf58aa0bbf64f8900dc82dd94157c4691a3c2ed85caeca945121f860b6 |
| attempts/F10_EN_detailed__greedy_96_1797376989416899600.json | 403 | c59ca06458ef687d108fd66f64b32a020fd627354971ca534d38088bfa847e28 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r01_1797377062322258600.json | 394 | 10383532b0e2f012fe6df7baea9496ffd41338baf2e598667b925fb0957afacd |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r04_1797377216082838600.json | 396 | 23af51b733641b7fb7f98b54f55100ea1a2ad864f12b782e12d18c693cba5f35 |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r09_1797377211702752800.json | 396 | 5fcb912e0a25b7c86913a83fd775ffeaa81f0529dc85822874222fd492d7e3be |
| attempts/F10_EN_detailed__t0.3_p0.8_k0_r10_1797377143015068800.json | 397 | e434738a38b5c01045d15393e0c2e22a92cad98509529481dcc7d3688a447916 |
| attempts/F10_EN_detailed__t0.3_p1.0_k0_r01_1797377028581172400.json | 394 | 0091a2fa1a57130e89b07ab45b127c167beb83d080aae14aec81fa3bbea6308f |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r01_1797377066602299900.json | 394 | 98e9d05ae28ee78c2d6fac8b7bfcdd51fac5038f16021e25ca6095cc8fe4d354 |
| attempts/F10_EN_detailed__t0.9_p0.8_k0_r06_1797377187953961200.json | 396 | 63c92caf9ffcb48f740ebc9cd94dafd42d8c3326518e880e0965c3d034025476 |
| attempts/F10_EN_detailed__t0.9_p1.0_k0_r01_1797377028700582800.json | 395 | 78ae78c084ebcc09c7777eaa60f3532ad5dcfe4d6a8d5cfc666134157301f296 |
| attempts/F12_EN_concise__greedy_48_1797376990705569400.json | 394 | 056c0923dbd00c9dde726874f2ca8d50c2f42e44a5e31ba227dd6136c1abcd3d |
| attempts/F12_EN_concise__greedy_96_1797377013083506500.json | 400 | 521449cf053a22036312e0621b86c36c5d39d3647e75e109ad810d7620b5460d |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r01_1797377070330883200.json | 392 | 98a776283db1dd1f2c9a849aa8e61ae9d03185a48df8e05cfcac71b3c9d4ecaf |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r03_1797377161559301500.json | 393 | 8035a33f61aaade9ea4153e73bff42745149e5aa1c4f8d0ff3c628af9ba060a6 |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r08_1797377151648410400.json | 393 | b11346378c892eae51dc1c7395ca7f0722dfdb50752e93ffcddb277b2e7425da |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r09_1797377154809848200.json | 393 | 704b38ca9b0defe9f305d92b2a7b15a493b50204279d3cea6b5d6cac1ee10eaa |
| attempts/F12_EN_concise__t0.3_p0.8_k0_r10_1797377203980937500.json | 393 | 62de5676904ef54fa0a9193e80757663b3a3bf106df3e2e0fcef503022b73fa7 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r01_1797377035528708300.json | 392 | a47b6003487ace8922f3493daa3e90a39ce2a8210036b357c8a03f3bdd16c603 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r04_1797377208045511000.json | 393 | 7d97582c7bc4ce595d68a2f6228c5678f549b3282155090e5a17c1152c02bace |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r06_1797377165628752200.json | 393 | 423a8b3e1eed56c6cb2f7f8d8f71b8c8702ab1580be47583400b9eb617401b55 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r07_1797377143154654600.json | 393 | 291c4a1643725b818ab51b8cf599c95fc52cd3ab5d02515d575acb9df3faa8d1 |
| attempts/F12_EN_concise__t0.3_p1.0_k0_r08_1797377225868849100.json | 393 | f66cbe00af1fd7810cdab8789403d9366714ffbd7c886a0593e6d2582cf27323 |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r01_1797377054748813700.json | 391 | 24d52fec305f508aa0a55cdc81a949bc25701e23b9b537963f478732f87f0c04 |
| attempts/F12_EN_concise__t0.9_p0.8_k0_r10_1797377213056781000.json | 393 | be15aa3580bfa29e3497ec6e1c93b2956188df4bb61f07c2b89a8e939f3e7642 |
| attempts/F12_EN_concise__t0.9_p1.0_k0_r01_1797377041482245200.json | 392 | 1c4dc41360b451aa30897ab9c77fbdbc5a4c2cbff31b24c8a2cf1d03ccaef42f |
| attempts/F12_EN_detailed__greedy_48_1797376987015756400.json | 397 | ac483b6e6cf8cf7dc8e48faffff35a703e7d5d70450303c184cc57ec6a883a2b |
| attempts/F12_EN_detailed__greedy_96_1797377002552677800.json | 403 | de05f97b98993423ff3000cb38bd5392b26537b4bb2426beefd5835415a0b8b7 |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r01_1797377030975824900.json | 395 | 88af711d12fdd60613afb1b4d2c67ac8d6d9516e743e1eb43ee022c1f997a304 |
| attempts/F12_EN_detailed__t0.3_p0.8_k0_r02_1797377164738933000.json | 396 | 35a4a319ae7b7bfecfd0c50c19f9978665a02896ac3afb60a739534c227cee2e |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r01_1797377027860633900.json | 395 | 075bd47e871599e8bf9b20a2ce125b916ae81ad01d02df690cb29374ac1c36c7 |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r05_1797377192978732200.json | 396 | a92e01e27503d5da4337f82e6cec49c095966a259462a1807ba6fa39dd6121bb |
| attempts/F12_EN_detailed__t0.3_p1.0_k0_r09_1797377210638733400.json | 396 | 87dce9782aa067491fc254ea90fea8092aa2c86ca0570f22b9c126e4037745b8 |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r01_1797377051387196000.json | 395 | 8affbf03d1ef9026bc2b2e85c9d87c7125c0e92058fc937d47f8561dc73969d7 |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r04_1797377222480595600.json | 395 | 80253235f3d8bebe8b3b10650a8af093d0e8922682804d806acdef81be9f59ea |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r05_1797377184657451400.json | 396 | 74c5953cd9d25137cdfef23df4494a5026d986eff16d1e6152aef1c7d6c17ebf |
| attempts/F12_EN_detailed__t0.9_p0.8_k0_r10_1797377220292760500.json | 396 | b5eb1e58b2416dc7feabb55f26807bf8fab5cadafc85e0d5af99d8d08cc204a9 |
| attempts/F12_EN_detailed__t0.9_p1.0_k0_r01_1797377073225907000.json | 394 | e21456db3ddbab2e6e4ce405e893c834c76e0413cd7ac3692eae7a5c9805078c |
| console_full.log | 4898 | 327bb127e0f10759e1ed353817421ff4b85e48ad8fef6decaa11e4bb7d6e4653 |
| console_pilot.log | 3606 | 7f9c80fe034c44ea4adbe1b8f898065a17848dfc1dfee06b30bf75fc474975fd |
| figures/D01_H_vs_T.png | 101357 | 4e517ef3fe9e821df8ff695e837a56cdba75edc82e6edc864ae3be190462c241 |
| figures/D01_H_vs_T.svg | 42509 | 412c45f40a7e3990b9f1ca352e97d4962da51c18f298b22ca4c38697d8e0fefb |
| figures/D02_k_p_interaction.png | 55444 | e294403c3a5df26846b2f7e3e7e2d23c8dedae261e23de5a66c1d83e91c201ad |
| figures/D02_k_p_interaction.svg | 70546 | b5a930b64f958b14f42fdcc87a6f9e122c90ea043b6533e7c979d6f7a1f747b7 |
| figures/D03_H_before_after.png | 57582 | 3b19db6daeeb22ec302c9404c226bd59bbcaea5eff4537c3586554ff8a50e526 |
| figures/D03_H_before_after.svg | 105498 | 18cc16f0d099ab0acc21c57c6be38d27c8d35de5249b63aff668f073398c8478 |
| figures/D04_derivative.png | 42282 | 575d87d9b7958d065e9b29890532998d329d43cd2d95caa9de4964087df9b8bf |
| figures/D04_derivative.svg | 45177 | c60f6a2ba3e43e083224f455f62bd995be46f4605be0216265e6383366521562 |
| gate_pilot.txt | 6414 | 0cddcdf400515cd9f139673cf5df0eb4b495151dfce561bb88d36076dc72eb4a |
| plan.json | 156866 | 444fe3425a1215fc46fd09939937f78302f25fe8a25a92759429efdb1cb4bd46 |
| profile.json | 4629 | 09de910ec23cc5f99aedb3f8e3b7273a6a8c1f505a8c11ef5bcdac795ffa67b7 |
| protocol_ENVIRONMENT.json | 3913 | 06d8898911437fe141dce9176a4e7365149578ca4d05fd1d11099c454eb60c06 |
| protocol_FROZEN_02.json | 5164 | d34f28fc1235e6a00da405da53a38612b221263858fd4c537fd0eaf5a157a7c4 |
| raw/DOE_F07_EN_concise_digits__greedy_48.json | 4115 | b3e11d6a5a9538e0937e88d50ad9700b47ffa86b2cfcf4cc97b61a34dcd91cba |
| raw/DOE_F07_EN_concise_digits__greedy_96.json | 4120 | 8019a517003a2d610565d548227bac5da326fc882b9869f8b4083f6f8894e9f1 |
| raw/DOE_F07_EN_concise_digits__t0.3_p0.8_k0_r01.json | 4252 | c30afa2e9d2b6354a5923ed412d9a0d53536146dfac9afb1986a770484ac55ee |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r01.json | 4483 | 77d48000d7c0693eb6bb8abc7a311595ef9659ecf584fdf56789d0c906e289fc |
| raw/DOE_F07_EN_concise_digits__t0.3_p1.0_k0_r02.json | 4488 | 6efddf31c7bfcce8c2a5ff56700f3096843ae1b84ddc44f6a4608b81c8da3173 |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r01.json | 4382 | 8195d6b6f0186efe7dad5f3425ab359769816c22da303271d58ee7eb4912662d |
| raw/DOE_F07_EN_concise_digits__t0.9_p0.8_k0_r07.json | 4383 | a2917d5a71f1ba6a40854ff14b727d9e804f15090a8eda4a3d191c568051c8ce |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r01.json | 4408 | ec7756bb78e52ba11712920a943cc883ae6d49b2b50d2816a0fbb8dc6ab5ab5e |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r05.json | 4408 | d9acfe521e6e4fa9918963eadd9386a8a2d7e7f161c4d1b20738f01918178e93 |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r07.json | 4410 | 7b71ac29e08a412dfd6737007fd7cc6874e4a3130b6a154c96dabee514389395 |
| raw/DOE_F07_EN_concise_digits__t0.9_p1.0_k0_r08.json | 4409 | 8bec4f582aec1502cd3d0aee273f7d8812e2cc4de7daa73fc4da5f70497c65f0 |
| raw/DOE_F07_EN_detailed_digits__greedy_48.json | 49306 | f594177093b199a1c715ab3a85329874bfc05de703eb878c2c47542eda4cfc73 |
| raw/DOE_F07_EN_detailed_digits__greedy_96.json | 75821 | 05afcd942e0fe1846ed65f95f2d7119ed2ec7eecbaf1d651a286a4b9582b7d61 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r01.json | 52636 | b319badd01e08b78d173645bd1609ed92df123fd2fe9cec4b4b1f83b493ef201 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r04.json | 52598 | bef86ace741263a66ed07b96c564ea60824d74b81a0057aec2287399783f94a2 |
| raw/DOE_F07_EN_detailed_digits__t0.3_p0.8_k0_r06.json | 53009 | 9240129b15b9a9183ececbab9e133185feafc723579c98f421bfe8aa39a3ff4d |
| raw/DOE_F07_EN_detailed_digits__t0.3_p1.0_k0_r01.json | 55500 | 2e50101a5363db8f5dcf69115ee1abef27463d1abaa83d4c6d13d81134707ffc |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r01.json | 53705 | 7541f14bed12999b585915d1e17be2f1ece4c2448f2ebc8bfa8aea65d70d2c41 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r07.json | 53663 | 3e50776bc1527ac980f48a2fba62d314af5152d3adabe3ced0eee78ad50eeac7 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p0.8_k0_r10.json | 53666 | 02cd0fb06e2f23f300d75b7410d6844968e7dff3521a94f23d04ec8aa843a515 |
| raw/DOE_F07_EN_detailed_digits__t0.9_p1.0_k0_r01.json | 55924 | 514eea49d8b221af6eea6120ff32283eaad4cfa39919fab1e29648162616a4bd |
| raw/DOE_F08_EN_concise_digits__greedy_48.json | 11861 | 3279791e580619ede91f87d9c1ebb03cabcd241882cdcf47839c1df114d1d795 |
| raw/DOE_F08_EN_concise_digits__greedy_96.json | 11863 | cad73c9c00ed5dfdf05944959bd94690fc084de085ade26528091df683d5f4cc |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r01.json | 6427 | f7e47f3349a94f0a5ae98325613db626a08226525e39e359cfc0da931f5a7bc3 |
| raw/DOE_F08_EN_concise_digits__t0.3_p0.8_k0_r02.json | 12645 | a60b89bf68a8e62c2e6bf59cdb206a624dbda5c68ea32aee3ea81b44f562a08d |
| raw/DOE_F08_EN_concise_digits__t0.3_p1.0_k0_r01.json | 13058 | 78683d574f6492d892fadb04973f30d75b36c5ac5a927a116246fcf48704452d |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r01.json | 22771 | 04f589be72902b590ba54e9f89f8abcf2672674a7518edd31a61f708ec9f6430 |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r05.json | 8627 | 444f5256b321d9329bf35844623d1c0961dfa99fd8f1d41b4f719956206da4d1 |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r09.json | 7474 | 879d114a68bc669622ee1d7b1b1e2d614303df85a555bd7423076934e1c3da84 |
| raw/DOE_F08_EN_concise_digits__t0.9_p0.8_k0_r10.json | 7474 | 1e4b1ac3e21cdec99aacd6286e051cd252696dcab0e07106275767a2af964760 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r01.json | 23025 | d9d088cc9506435e3019d9eeb0a203cd585d66b69ec2cd7d1f085f6dfebacb87 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r04.json | 55173 | fe5179f9ddcc1a3a680e68bc8aad06729bba86536e67d5b55fa77fd54e021947 |
| raw/DOE_F08_EN_concise_digits__t0.9_p1.0_k0_r09.json | 4419 | 5ac069717397785d14df3b9c881804f1830ad9b56bc2ee43ccaa882576620496 |
| raw/DOE_F08_EN_detailed_digits__greedy_48.json | 9045 | 534b2ca856a19eae0662155d904028d7a8d665efb722f91c5d66176011a2772f |
| raw/DOE_F08_EN_detailed_digits__greedy_96.json | 9050 | 4b95b63149b9847c8a514ab2e883164cf38dd9b3f8b98faf76bfe691f03de073 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r01.json | 7781 | 0c5dd2dcd0585af825ac6b1894e45bcc037a3851c2174b1899512f8960a151d7 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p0.8_k0_r04.json | 22311 | 78c4ac16a8f712ace7654642469e23cb39241c6069948e0fc6ecf05f213218e3 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r01.json | 7842 | d97c0913cd2f9b682633b72851c4a4a0971aca20814acceab21d1f26b53cb650 |
| raw/DOE_F08_EN_detailed_digits__t0.3_p1.0_k0_r04.json | 7913 | 105ef43d868dde6224e2475617b67585cd389f1f0089ad2813b113e171df7dc2 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01.json | 53092 | cd1b4807bad41516bd45149e22ae6855cf002b8a8b2da0f487648e00700c76f4 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r03.json | 21442 | bd84ded3cf060681046878afda8078359cc45fad8b85d0ab20d5d253a8265eba |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r05.json | 53631 | de1308ecd03bea70f6b38c6cfaa6cff7f29191203062959bd6716f7a72f22cb2 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r06.json | 7795 | 7acd7cd1db1e87047cbb554037bc1fcc381285d4ab2636c4c6408af1e637d256 |
| raw/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r08.json | 53420 | d3c8840aa31714611da4ea7e8f876229587802e733f244f6383d666f73237f8e |
| raw/DOE_F08_EN_detailed_digits__t0.9_p1.0_k0_r01.json | 55978 | 489bc20486ff5f6de7cb6258cceca23caa94ffa44687745587c257cfaf860f02 |
| raw/F01C_EN_concise__greedy_48.json | 49214 | 0207a9b204a8ae7aced7bc304a85780c639ed69956a71dd2945d037ebea7010c |
| raw/F01C_EN_concise__greedy_96.json | 96478 | 681036dfbf9b90c0180cf043d62fd7fb9719a41f87cab91be31de0a2967afe33 |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r01.json | 52952 | 315e713f276cd1cc80f3d34b02fcbadf1a91cb3992fa78be620eedafefe47ad5 |
| raw/F01C_EN_concise__t0.3_p0.8_k0_r10.json | 52905 | 48402f18b4ff1530275429d0c6e84f3cd5fc2ce601384dca1e51cbdc47b09ae7 |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r01.json | 55564 | 7eaf38b5cdaa09fce0214f6c5605b36e1d90ed9a3d15c0fe67f8da6309993c6f |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r03.json | 55790 | 945200b08f10237524ad21e6bc6d9ebc241220a7ac559b5c7ea508f093bc944c |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r05.json | 55648 | 5e6f453ec468d546b6f8cd0519d3017f70741dc32121ad7b80d4011d97f1ec14 |
| raw/F01C_EN_concise__t0.3_p1.0_k0_r07.json | 55717 | 89d68503930376ae834698b1e052b8b999e65b1aff98d048797341ae9ec2138b |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r01.json | 6549 | 401ebdbb0f366894b6f76c6423f15f0e1db46a6ecf27274feb206b6a894647dc |
| raw/F01C_EN_concise__t0.9_p0.8_k0_r04.json | 53918 | ae0c420141dfb37321571026e7314bb1921840fcf86765f43049adf8025663af |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r01.json | 6745 | 1ee48927c284ba504e24f6a0b958600d6891e2cd1e8caea94fa7f7cc7fa3a95f |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r02.json | 5568 | 5a842e8f4e0ad51c121b19059c5770bd19564701fdf0cc61cda81bb2cb81bae9 |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r04.json | 55708 | 0cae9930b6c311a23b85c02f4cb24a5e7ed360428ccf1ff31a2eef17b4511de5 |
| raw/F01C_EN_concise__t0.9_p1.0_k0_r08.json | 55843 | a4e38afc81764d733c14e8d3c40de4f831e405eead365f4360edab0f4cbc1a25 |
| raw/F01C_EN_detailed__greedy_48.json | 6327 | 79540b4f21ca6990106b23185f28ff8ec72be45beda816f8e8f1603467d72578 |
| raw/F01C_EN_detailed__greedy_96.json | 6333 | 1246729bc3119d607bacfff9a581957382726295e3adade961dc89a90ad080e3 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r01.json | 6666 | fbe4dfd826183ae12a357c04d0bd253304291128b9e5e5ed48f92a3b2d8c5d15 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r03.json | 6666 | b463d37e5b56c9741413c9b1dabb2a525bf8f007bbb44c62348d856da490378f |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r07.json | 6665 | ee2db8bee684a1683f6ffdfaf0b69b6d41e19cf77f0f8c1de2999955247c6726 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r08.json | 6667 | 323e9961e773e4df0ba98061995ffef87be808949690d083e9b4c783b36cb4e4 |
| raw/F01C_EN_detailed__t0.3_p0.8_k0_r10.json | 6667 | 530f2529c51704f78c753aa54ddd7858564fd6afafe0af7a8ee4b66a4e455114 |
| raw/F01C_EN_detailed__t0.3_p1.0_k0_r01.json | 7113 | 8340990ba80623ed9d118bd660abbe49830e774d163d1312630ec8b0b79ecf37 |
| raw/F01C_EN_detailed__t0.9_p0.8_k0_r01.json | 6595 | a5a548c69e8d6731bc968b08be061268b16f2559b8939f1ea8b7f1258fad0a91 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r01.json | 6917 | 99f76680c1d8f34371e556296681d637714f137380c3bacef846931ae4b1083f |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r06.json | 6917 | b40de952b92a5dbf6bf7c408635613548f4fce6966443e99ee8ebafc8483e704 |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r08.json | 6916 | 7412e371747f45300098ed7c529f444783bbcfdc3a4a8b79c42494f7d7dbc31c |
| raw/F01C_EN_detailed__t0.9_p1.0_k0_r09.json | 6956 | 32bdd1ea0d4b7af235c378de86111e7506b7e6a1a36d079f22692b2798eabb50 |
| raw/F04_EN_concise__greedy_48.json | 15796 | aff71b00d70397b5da5ddd5ec5b890d1e25f6f21d79e9a71bfbe0b4585d5be96 |
| raw/F04_EN_concise__greedy_96.json | 15801 | 43c7c783557f8c96d4722408ee66e8be655e273118387d33bd06ca6517644f1a |
| raw/F04_EN_concise__t0.3_p0.8_k0_r01.json | 16669 | 96fc4078603970f04100025cbbdfd572bf1328ca50f2a616c6c50c6fd4be4e91 |
| raw/F04_EN_concise__t0.3_p1.0_k0_r01.json | 17568 | 9b179ec5e59f1716fea0b12888371acb21876064dc43ebd8021dbe78cca9b5cb |
| raw/F04_EN_concise__t0.3_p1.0_k0_r02.json | 17572 | dde559bfc3c40bca3099371e934730a85c6dd0588958b7417acfe65a4757255c |
| raw/F04_EN_concise__t0.3_p1.0_k0_r07.json | 17572 | 1963c0c8d7f9893d908e3200fc88271a69e5629beab400f9e04fd75055f241a5 |
| raw/F04_EN_concise__t0.3_p1.0_k0_r09.json | 17570 | 4b9b743ce4051c6ccaa40bda70bc975712e204ea1779bef8dc67d4b5b60e1e5c |
| raw/F04_EN_concise__t0.3_p1.0_k0_r10.json | 17572 | f992bd23d727f74aecbc940e00cc4c4efc0ab02c90974722d7f25f91ca018b5f |
| raw/F04_EN_concise__t0.9_p0.8_k0_r01.json | 16953 | 434203f61385ea505d8d6a5648a2beb107451bd0cef1f9a4ef5be49f814c618c |
| raw/F04_EN_concise__t0.9_p0.8_k0_r05.json | 12819 | f085d6345171acbd3cc724913c6cd9d910c1e3098488e2c3459da418c4e487ea |
| raw/F04_EN_concise__t0.9_p1.0_k0_r01.json | 17784 | 073e115b39da6f29fc8a0a0deb7a607a65c86db6625bfe3d99648875275fc04f |
| raw/F04_EN_detailed__greedy_48.json | 13957 | 13ff4364636c524c8a692a3183c58b4b2b675baada3626730ebb0ae308561917 |
| raw/F04_EN_detailed__greedy_96.json | 13964 | 40e2efd4c35a17816671fe86be833238630f2016d056796a911a9e72281c8883 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r01.json | 14715 | c231d2c4a10732e0eb2c78259afd5dd98b0bc64b1f5f60f6b897621c2ac97640 |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r04.json | 14715 | 1fde37888fdca7abd771b8e1705f2127b66d474b8197cd91be70b510d5739c6c |
| raw/F04_EN_detailed__t0.3_p0.8_k0_r08.json | 14716 | 138ee92e9bdfb66dbd3ab624e249babd524307c7826651e665bc355fd9456cb2 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r01.json | 15471 | a1a1a7454def53e769603d935920dd6cbb7a3f2ccdc90b9908850315e5e29a34 |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r09.json | 15470 | 67561d1f3bdab095caa461a0c9a163753f65ce6a2604d8c9dd6fb7dbba6e005e |
| raw/F04_EN_detailed__t0.3_p1.0_k0_r10.json | 15473 | 43e9d52d8ceae3621c2e5fe3aa9e47a6c17a85bef9ed28e8a5716c8d627c973e |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r01.json | 17184 | 4d1c4060cc0fcd84ec27fc25b6aaab66d15225f656c590e290ba938a0ee08643 |
| raw/F04_EN_detailed__t0.9_p0.8_k0_r03.json | 17185 | 2be327111f1855473da809c80660c7f62118c89ab8117c95e8fb2c1931d5b0e2 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r01.json | 15950 | 64be1c3bc54c0886591e8b8ca2284926a23f221b49661a46186ce59e4588a270 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r06.json | 18285 | 5887359513e8229108949642421564392978f2391f92d658ec8abfa75876a2b7 |
| raw/F04_EN_detailed__t0.9_p1.0_k0_r10.json | 15953 | 1ad97425a4d97971436e4171744b9ede14d8518dd40b471c43506ecf15ad570e |
| raw/F10_EN_concise__greedy_48.json | 32278 | 6a47a8bbb42544a786041ac6c04e32748210eae42a1f062b87405604d9cf8892 |
| raw/F10_EN_concise__greedy_96.json | 32284 | ab81918a7dbf47cb844e141d1e5b03628c01bc726341837c953c4810b04497a8 |
| raw/F10_EN_concise__t0.3_p0.8_k0_r01.json | 53099 | b28ea9bcbeed774ba20c9faadd1a69b14275e89d64e148318c5148926e7d888a |
| raw/F10_EN_concise__t0.3_p0.8_k0_r08.json | 52905 | fa5212223369047ecec2e40661e04e20887f0aeed9b58d5125972e0067f6912b |
| raw/F10_EN_concise__t0.3_p1.0_k0_r01.json | 20863 | c520ea783eeb164539abb17f3fe8e1f5e6eaf0759498d099ff08c0213f7aeb96 |
| raw/F10_EN_concise__t0.3_p1.0_k0_r03.json | 17409 | 8fa3783308b6a973d1aa1541005a2093a29c72779de5a17d522a3dd5b44c74dc |
| raw/F10_EN_concise__t0.3_p1.0_k0_r05.json | 26102 | e8d3ce595685ed490571745042f14fd3922555111b0f612c83944b4b0976765e |
| raw/F10_EN_concise__t0.3_p1.0_k0_r06.json | 55311 | 60e96b80eea8751ca1c03a7479f839c4b35a17a2a232ae3b09539bb9dc5d3ed3 |
| raw/F10_EN_concise__t0.3_p1.0_k0_r07.json | 19575 | 57a8c69df95a904719789b1c885270a8c4f68fc16f6623de392502c4d10808df |
| raw/F10_EN_concise__t0.9_p0.8_k0_r01.json | 53701 | 307eee05df281fcc729de7614e2a887741a34126d93cc3059e53c26b5feeeeda |
| raw/F10_EN_concise__t0.9_p0.8_k0_r07.json | 12875 | 3d29edddc5b4f6ba2717a3afc16c53c562270648fcb7fa23a4e81a4b8ab0f669 |
| raw/F10_EN_concise__t0.9_p0.8_k0_r09.json | 53618 | 4ed4b34b4a55b61f6a9747122e9ab6e0f1c2dc73d234ea6d6dae6247129df13b |
| raw/F10_EN_concise__t0.9_p1.0_k0_r01.json | 24225 | 280a19f1232b335da44961d6701b91211abee65b24a1a85a3f7eec92e4ef9433 |
| raw/F10_EN_concise__t0.9_p1.0_k0_r02.json | 55015 | 3da0c642c57e82f9c9966b55ef4010fe8edb5951a63eb96161e649412e09252c |
| raw/F10_EN_concise__t0.9_p1.0_k0_r04.json | 13027 | 06cf3aef08e8d7f4ba53a39f8a85abbbcb6a64c197616d737585e2bff1830d88 |
| raw/F10_EN_concise__t0.9_p1.0_k0_r05.json | 55420 | 369ec0c9b66a3117b1b6c2ea91e027b4ed44d1c896496eac98c7dc09da50e6a6 |
| raw/F10_EN_detailed__greedy_48.json | 4114 | 25b30d09781568a537adcb7c2b2759c5553aca99d5503c5fa9c92a1b84d536ee |
| raw/F10_EN_detailed__greedy_96.json | 4120 | f10b8d4bbe63b637d64806f6da73708728ceb6c3beba5f8bfc3725e008443893 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r01.json | 4261 | dd7bbd3f213565619711ca2e646a9582fb15db61d6df4c40f8a1f9c37847194a |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r04.json | 4264 | 107fd1e341ffe094e0d9a698ef5d8d95092316922c80c9055ae7a045cd275ba4 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r09.json | 4263 | 10813b5fbabc86120f11e665073cf0270259fd3f65cc776961cec739549307a9 |
| raw/F10_EN_detailed__t0.3_p0.8_k0_r10.json | 4265 | e9716f886b27cddea1adffbc054e7bb24e5724fe6753c8d8c4a829e76bf350d5 |
| raw/F10_EN_detailed__t0.3_p1.0_k0_r01.json | 4502 | 9024d1de0095144ae03ba14f404ecd8f07b1902d84387eb35c03c51b523f2516 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r01.json | 4250 | 44f55067da31f62be03522a4eeec381bf0432fcbfb51622a9ebcef4ff3273c45 |
| raw/F10_EN_detailed__t0.9_p0.8_k0_r06.json | 4253 | 7320990598ea2905e4c1e5458923852a8f920fc78ecb6b288458cc3b1bd84522 |
| raw/F10_EN_detailed__t0.9_p1.0_k0_r01.json | 4482 | fdc2ebd6fac64ebbb8ff0cf6f0b7e5f0f435716bffe56630c358bd6ed9f6460e |
| raw/F12_EN_concise__greedy_48.json | 49098 | afce0b9dc7b4f3ae082746f6bf0f51468448bb7d3b430f117f49a1f023006c1f |
| raw/F12_EN_concise__greedy_96.json | 96073 | dc14efc74fb0024628079a5027aba54bd1af3bac421c1876b7999b27b99ff4f9 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r01.json | 52972 | 47052921929c0c49d25456b478c981cddcde18a98a8f4594ec2a2490e005d8f0 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r03.json | 53063 | 6d291fb41a500eea778de122e2d7c444787501cbb207a86b036bb44e2253924c |
| raw/F12_EN_concise__t0.3_p0.8_k0_r08.json | 53011 | 9b8192b3b228427401cf5dcff11c661f797c5e18518bccb6c513171c33a0ef81 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r09.json | 53038 | 1d4f86addd744b337b07983308b77c493af70418643250f81231e4994e14c802 |
| raw/F12_EN_concise__t0.3_p0.8_k0_r10.json | 53095 | ec7dce79ecbdb3e22ff11935cb028cae8a29db978ab3f12337dd590066596d97 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r01.json | 55344 | d260ef07b6fe569a7e48c71a9eb549abcda1757ea9fd685f387698bb256b8e77 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r04.json | 55402 | 6f5f3ed18ee4a5f43e37905b121ae78d62e5ed0d0049f84c853681c18a874b43 |
| raw/F12_EN_concise__t0.3_p1.0_k0_r06.json | 55484 | 7d3566d27af5b8d14630604560d89f53c1513c6efa2870a95b4a98eb0bc68b2d |
| raw/F12_EN_concise__t0.3_p1.0_k0_r07.json | 55110 | 4f73c40b350cfe6884056920a75c2a0b79b232a2cb444ddb5b2b4db489422abc |
| raw/F12_EN_concise__t0.3_p1.0_k0_r08.json | 55476 | 29ffe7a19ba4b9bcb047b2793464df02ba3df4f8fd5512d4545cee893446cab0 |
| raw/F12_EN_concise__t0.9_p0.8_k0_r01.json | 53914 | fd42cb291e09ee6fa23e0567a51f9018a2c6975797062076f8fd16dbb9028713 |
| raw/F12_EN_concise__t0.9_p0.8_k0_r10.json | 53762 | 63a899130bdab973889810647e6aec795ad0b4e2ac0dae6a564459eb2f860f10 |
| raw/F12_EN_concise__t0.9_p1.0_k0_r01.json | 55270 | 7fa166ea8fb62b06e61ce80b809712aacd1da2c306489451ac0dd128c58f34d5 |
| raw/F12_EN_detailed__greedy_48.json | 14900 | bc8ef208fa1431ce3cef0bd4f7216e8cec02fb2f98f286949c94e6403016ccbf |
| raw/F12_EN_detailed__greedy_96.json | 14905 | ee26294a50d41ae6a6329b82c29ca74516aef8ab93e29ccc29d25063f5bc478a |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r01.json | 17074 | 57686e774875ca42083b9a01a323116327ef283c1faa88258fd1602d14502db4 |
| raw/F12_EN_detailed__t0.3_p0.8_k0_r02.json | 17076 | 5cec155339a2d424f20496d6cbe3e10e6ff79769f1f5b71eb0a68497c1724a65 |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r01.json | 16622 | 5829c6050f4b93f7f7d970c05d9514acfb0290624c875362a64883a4a247965d |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r05.json | 16625 | 258853871b08a2fd45c2386d24593b5928ef3db4fd910103d00a0bd524959ff0 |
| raw/F12_EN_detailed__t0.3_p1.0_k0_r09.json | 16626 | a99f8955f49008def54f8beb59d30ea3aaa9182cfdd191533a8fb414955addba |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r01.json | 9757 | 3c2172855e77eeab4cde5f9b0b5a2c3dfaea3e2b6f57b5255eb3ef45f2224a6e |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r04.json | 16094 | b60b39fd4a32c957cd3b113a769ade6fab33d4adf9632236c3d89a661f7f8c00 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r05.json | 16139 | 8daef7b252e52f38b0789efde3f7d03318d7076510546697df15e8df4912c908 |
| raw/F12_EN_detailed__t0.9_p0.8_k0_r10.json | 40137 | fd4595137c548ee0c780533e04358b228c13a39f03d1a96f34f4e0fe67dcb08b |
| raw/F12_EN_detailed__t0.9_p1.0_k0_r01.json | 55590 | 64997b20234685113094819a0e9a28990a2571126470c6d25e608cb77e7475d3 |
| repro/DOE_F08_EN_detailed_digits__t0.9_p0.8_k0_r01.json | 582 | 7510a7b552173db7c9e7d8f03648a68c50ebf3600d8bef144ef90ed43f4bbe9f |
| repro/F01C_EN_concise__t0.3_p0.8_k0_r01.json | 596 | 90f5521d3068670502fbe64d26d8ef9e52ef9d37cd690b7571cd5bc8a0e8a122 |
| repro/F01C_EN_concise__t0.9_p1.0_k0_r01.json | 211 | b30ba9b3ce95ea0e8d14df4b74d43edb3a1b018d88fa1fd696342bf1fcf594e6 |
| repro/F12_EN_detailed__greedy_48.json | 275 | 4f6013f871ebb5b0a9a3268576b07bbc6627bf8651ab6818284273692e0ae49a |
| source_hashes.json | 2292 | e9808a1b402d6585310b35a052619ea7f26130553245ab17a9378d52b3abdd65 |
| static_evidence/derivative_check.csv | 6503 | e469b22deae8f770ccd8a919e71e06611b6726075dd5e27fc9a4c57c5ea2bff9 |
| static_evidence/initial_logits.npz | 4024288 | 1c509b7b77e51773dbbff5ac1c60ba18fcd07a35000dd2be590f04eb9b02c1be |
| static_evidence/monotonicity_check.csv | 1022 | e5cddaacf9cc1b6ee4d9962bf5734b74e0c29fbb54a705394d0cd11f38f1f7df |
| static_evidence/README.txt | 700 | b1a64dfa5b9fa849a91fd3230343dcddd7891f1d882be5e477edf26c1feedb85 |
| static_logits.csv | 153228 | 5e42a7c46ffef4dfe37cb85388fa70b80963dd533d67b12bb88c1a9d970947dc |
| traceback.txt | 1174 | f8aae2b3a08f6f49df987ec4ca9e11f8f65adad376033347162f5682c7142ffa |
