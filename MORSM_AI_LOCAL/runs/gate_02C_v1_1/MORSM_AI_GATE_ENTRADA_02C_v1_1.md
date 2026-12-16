# MORSM-AI — Gate de entrada do Passo 02-C (versão 1.1.0)

Gerado em 2026-12-16T18:55:21Z por `gate_02c.py` (`gate-02C-1.1.0`). Execução em CPU, sem inferência e sem carregar o modelo; a sonda de GPU importa só o `torch` num processo separado. Nenhum relatório ou resultado anterior foi alterado. O gate 1.0.0 e o relatório consolidado ficam preservados em `runs/encerramento_02B_02BM/`.

## 1. Decisões humanas registradas

- `decisions/02BM_encerramento.md`: SHA-256 `e9845ea4cd908e4f7dc23120950f4600cf2821bec905010d4919e0a8379fd243`
- `decisions/02BH_procedencia.md`: SHA-256 `85b23890919a9246f8ed77c51e1a11860242f00816ee6d46d01d93ef1b3036f1`
- `decisions/02B.md`: SHA-256 `7d787b229b189c09bb52633f6ace40b7e06abd4af3d95c36192df26b9264fa3e`

A autorização do 02-C e a aceitação de D44, D46 e D48 vêm do texto do responsável, reproduzido em `decisions/02B.md`. A procedência da revisão cega (C05) é uma **declaração** do responsável, e não uma verificação do software. O script confere só a presença de data, hashes, "autoriz" e "escopo"; o texto humano exige leitura humana.

## 2. Checklist (18 condições)

| id | condicao | estado | bloqueia_02C | evidencia |
| --- | --- | --- | --- | --- |
| C01 | Parecer original do 02-B copiado para a raiz, sem substituição | CUMPRIDO | False | MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md SHA-256 b8589a71413146921ba2ae2576f21af9839324c396cbe0760eb17b724a2d1c45 |
| C02 | Relatórios de referência íntegros (02-B e 02-B.M originais) | CUMPRIDO | False | runs/local_v1_r2/02B_cuda/MORSM_AI_PASSO_02B_RELATORIO_FINAL.md 9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42; runs/02BM_cpu/02bm_v1/MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md 4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f |
| C03 | 02-B §3.1: G10 corrigida, predições individuais, consistência, AUC por família, limite do Brier no truncamento | CUMPRIDO | False | runs/02B_addendum_cpu/02b_add_v1/ADENDO_CORRECOES_02B.md SHA-256 7dfc18750c1251375530a6587c1bbe8c93b597de64f9c062c84d49fc74fcd0e4; 12/12 verificações |
| C04 | 02-B §3.2: cinco contrastes externos, replicação dos 17, métodos de intervalo e multiplicidade | CUMPRIDO | False | adendo 02-B §2; replication_17.csv cf784c607589279e…; interval_methods.csv 051352db35df3234…; dl_intervals_17.csv f9adf989fb6a0b93… |
| C05 | 02-B §3.3: auditoria humana independente e cega de F08/F01C/F10 e ND | CUMPRIDO | False | revisão: runs/02B_addendum_cpu/02b_add_v1/revisao_humana/REVISAO_CEGA_02B_CORRIGIDO.csv SHA-256 4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10; completa = True; auditada pelo 02-B.H = True (runs/02BH_cpu/02bh_v1); declaração de revisão humana independente em decisions/02BH_procedencia.md ("REVISÃO HUMANA INDEPENDENTE CONFIRMADA", declaração do responsável, não verificada pelo software) e adendo de encerramento runs/02BH_cpu/02bh_v1_encerramento (47/47 conferências, SHA-256 76ac15650f842e67b4ed7910f38a6a0d51a0bc15aacafea05ac9790746fb166e) = True; aceitação da pendência em decisions/02B.md = False |
| C06 | 02-B §3.4: variância em três níveis, Pareto externo, sensibilidade sem F08, custo × desempenho por família | CUMPRIDO | False | variance_three_levels.csv 78bbffa2d46c0a43…; pareto_test.csv 4981576870272cca…; pareto_dev_sem_F08.csv 54022f477565aa8f…; family_treatment.csv 00b723910eafec01… |
| C07 | 02-B §3.5: gate de EOS corrigido com teste unitário do caso EOS no teto; o gate do 02-C usa a mesma função | CUMPRIDO | False | analysis_core.truncation_expected (SHA-256 de analysis_core.py d3976367a7243fd1…); tests/test_closing.py; 0 divergências em 4620 registros. Requisito: o gate do 02-C deve usar esta função |
| C08 | 02-B §3.5: versões de código de geração, avaliação e análise separadas; manifesto histórico e atual | CUMPRIDO | False | code_versions.csv d07d9af768558b1c…; EXPORT_MANIFEST.json (histórico) + EXPORT_MANIFEST_ADENDO_02B.json. Ressalva: bytes do run.py congelado não preservados (D44 declarada, não verificável byte a byte); aceitação humana pendente |
| C09 | Revisão adversarial (reviewer2) do pacote de encerramento, com cada achado tratado | CUMPRIDO | False | runs/encerramento_02B_02BM/REVISAO_ADVERSARIAL_ENCERRAMENTO.md: 14 achados; sem tratamento: nenhum |
| C10 | Ajustes de encerramento do 02-B.M (F08, D46/D48, M08 OOF interno, M10, linguagem, rev1, manifesto) | CUMPRIDO | False | runs/02BM_cpu/02bm_v1_rev1/ADENDO_ENCERRAMENTO_02BM.md; rev1 SHA-256 41c5e1492665bce891da955377ffcc861066425d192d56054254911044da2f6b |
| C11 | Referencial v1.1 consolidado; v1.0 e extensão preservados | CUMPRIDO | False | MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md SHA-256 4f5a86222dc22f585be364b59fa125271584f73a630e31eea625ff67785ebec3 |
| C12 | Decisão humana do 02-B.M registrada separadamente; decisions/02BM.md mantido | CUMPRIDO | False | decisions/02BM_encerramento.md SHA-256 e9845ea4cd908e4f7dc23120950f4600cf2821bec905010d4919e0a8379fd243; decisions/02BM.md inalterado |
| C13 | Autorização humana real do 02-C em decisions/02B.md (data, texto do responsável, hashes do relatório e dos pareceres, escopo) | CUMPRIDO | False | conteúdo mínimo presente; o texto humano exige conferência humana |
| C14 | Corpus do 02-C congelado e íntegro (hash), estrutura do plano original, oráculo independente, falha inicial reproduzida e materiais de geração/avaliação separados | CUMPRIDO | False | data/corpus_02C.json SHA-256 ed82acca0aa654970a3b685a516829ff2c4e2fed9312d2ec19e56ef418053a0c; 12 casos; famílias {'TRIM': 3, 'SECOND': 3, 'DESC': 3, 'MIDRANGE': 3}; públicos [4]; confirmação [6]; entradas disjuntas=True; código inicial reprova os públicos=True; oráculo = gabarito em 12/12; código inicial reinterpretado reproduz o registrado em 12/12 e reprova ≥ 1 público em 12/12; material de geração sem testes ocultos e derivado do corpus = True (geração 4818b64705c314ed…, avaliação cc6d266347659cba…) |
| C15 | Plano 02-C 144 tentativas / piloto 48, adaptador do tokenizer (lista, mapping, tensor; rejeita lote, vazio, bool, IDs inválidos) e protocolo 02-C congelado | CUMPRIDO | False | tests_local.py: 136 passed in 8.93s (inclui test_plan[02C-144-48] e test_adapter*); tests/test_step02c.py: 34 passed in 0.43s; protocol/FROZEN_02C.json (02C-local-1.0.0, pytest 170 passed in 9.61s) confere com os arquivos atuais. O smoke real do tokenizer é a primeira tarefa do 02-C, depois deste gate |
| C16 | GPU CUDA disponível; código de fallback automático para CPU presente (processo novo, perfil separado) | CUMPRIDO | False | sonda (só torch, sem modelo): {"cuda": true, "device": "NVIDIA GeForce RTX 5070 Laptop GPU", "torch": "2.14.1+cu130"}; presença do reinício em CPU em run.py (`--device auto`) verificada por leitura do código, não exercitada aqui |
| C17 | Nenhum fator novo (kNN, Mahalanobis) acrescentado ao 02-C; nenhum script do encerramento carrega o modelo | CUMPRIDO | False | corpus_02C com o hash congelado; leitura dos 9 scripts do encerramento: nenhum importa transformers nem instancia Backend |
| C18 | Testes automáticos do projeto | CUMPRIDO | False | tests_local.py: 136 passed in 8.93s (código 0); tests/test_step02bm.py: 30 passed in 19.86s (código 0); tests/test_closing.py: 7 passed in 1.84s (código 0); tests/test_step02bh.py: 21 passed in 1.33s (código 0); tests/test_step02c.py: 34 passed in 0.43s (código 0) |

**Estado do gate: APTO: autorização registrada; inferências do 02-C liberadas.** Condições que impedem o início: nenhuma.

Próximos passos dentro do escopo autorizado: smoke do tokenizer (não científico), piloto de 48, gate do piloto congelado (`PROTOCOL_02C.md` §9), campanha de 144, avaliação em processo separado, gate final e relatórios. STOP antes do Passo 03.

## 3. Testes

| suite | passed | failed | codigo | resumo |
| --- | --- | --- | --- | --- |
| tests_local.py | 136 | 0 | 0 | 136 passed in 8.93s |
| tests/test_step02bm.py | 30 | 0 | 0 | 30 passed in 19.86s |
| tests/test_closing.py | 7 | 0 | 0 | 7 passed in 1.84s |
| tests/test_step02bh.py | 21 | 0 | 0 | 21 passed in 1.33s |
| tests/test_step02c.py | 34 | 0 | 0 | 34 passed in 0.43s |

Sonda de GPU (só `torch`): `{"cuda": true, "device": "NVIDIA GeForce RTX 5070 Laptop GPU", "torch": "2.14.1+cu130"}`.

## 4. Limitações

- C05 repousa numa declaração de revisor único, sem identificador; a amostra revisada é enriquecida por divergências.
- C08 (D44): os bytes do `run.py` congelado do 02-B não existem; a ressalva foi aceita pelo responsável. O 02-C arquiva os bytes exatos em `repro/`.
- C16 confere a presença do fallback no código, sem exercitá-lo.
