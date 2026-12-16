# MORSM-AI — Encerramento do Passo 02-B.M, correções do Passo 02-B e gate de entrada do Passo 02-C

Gerado em 2026-12-16T18:04:56Z por `gate_02c.py` (`gate-02C-1.0.0`). Execução em CPU, sem nova inferência e sem carregar o modelo; nenhum resultado, rótulo, critério ou relatório anterior foi alterado (os originais estão preservados com hash). Este documento não é aprovação humana.

## 1. Decisões humanas

- **Registrada (16/12/2026):** "Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos." Texto do responsável nesta sessão; registro em `decisions/02BM_encerramento.md`. O responsável também pediu: não executar novos experimentos de Mahalanobis ou kNN; preservar a fundamentação matemática para DOE, misturas, otimização robusta e monitoramento; consolidar o referencial v1.1; não avançar para RSM, misturas ou Passo 03.
- **Não registrada:** autorização do 02-C. O responsável pediu que o gate fosse apresentado *para aprovação*; `decisions/02B.md` não foi criado.

## 2. Passo 02-B.M — encerramento

Resultado científico inalterado: a distância de Mahalanobis (D_LW) não acrescenta valor preditivo ao modelo C em nenhum esquema, não identifica famílias novas e, como abstenção, só reduz risco ao rejeitar famílias inteiras. Linha encerrada por decisão humana. Ajustes (adendo `runs/02BM_cpu/02bm_v1_rev1/ADENDO_ENCERRAMENTO_02BM.md`, revisão `02BM-closing-1.0.0`, run-id `02bm_v1` preservado):

- **F08:** não havia inconsistência nos dados. A coluna "sinalizadas_q95" do §6.6 era a proporção, rotulada como contagem; recontagem: 9 de 36 (25 %), todas em concise/plain.
- **D46/D48:** aceitos tecnicamente pelo parecer; o bootstrap vazado agora está marcado como superado em todas as menções; as 2 verificações com ok fixo não entram em nenhum gate.
- **M08:** os limiares de $1-\hat p$ foram refeitos com OOF interno aninhado, como sensibilidade descritiva. Isso **refutou uma explicação do relatório original**: o "+0,0000" de $1-\hat p$ no externo não era artefato do limiar in-sample, porque com limiar OOF o q90 continua aceitando as 960 gerações externas. Corrigido nos rev1; o estado do item (iv) não muda. Custos e falhas entre rejeitados, que o protocolo pedia, foram acrescentados.
- **M10:** matriz de concordância e Jaccard das sinalizações. A concordância global é inflada pelos negativos, e o Jaccard contra a referência primária vai de 0,23 a 0,76; não se afirma estabilidade universal.
- **Redação:** 40 alterações, cada uma com texto original e proposto completos (`REGISTRO_DE_ALTERACOES_rev1.md`). O tempo de 154 s não incluía o adendo D48.

## 3. Passo 02-B — correções obrigatórias do parecer §3

Adendo `runs/02B_addendum_cpu/02b_add_v1/ADENDO_CORRECOES_02B.md` (`02B-addendum-1.0.0`), em CPU e sem inferência:

- A G10 vazia era um erro de chave no gráfico (os dados estavam certos). Foi corrigida; as predições individuais foram gravadas e 162/162 linhas de métricas reproduzidas (desvio máximo 1,3e-12). A AUC por família de C em GROUP é 0,4916, contra 0,7719 agrupada.
- A alegação "17/17 replicados" foi conferida quanto ao sinal, mas 2 dos 17 são constantes de desenho (comprimento do prompt): são 15 efeitos estocásticos. A multiplicidade foi declarada (49 contrastes, cerca de 2,45 falsos esperados).
- Revisão cega: o pacote de 555 itens foi revisado (`REVISAO_CEGA_02B_CORRIGIDO.csv`) e auditado no Passo 02-B.H (PARCIALMENTE CUMPRIDO; procedência não informada). Ali o avaliador primário e o oráculo concordam com a revisão em todos os desfechos de sucesso estrito e normalizado; a discordância do primário está na semântica de saídas não conformes, que ele deixa como ND por desenho. A errata estilo × contrato foi registrada.
- Variância em três níveis: o "V_intra" é W + B_I; a parcela entre sementes é minoritária na variância total, mas a maior dentro do V_intra no agregado (menor que B_I no tratamento primário). No Pareto externo, concise/plain/T0,3 não é dominado, mas não é único.
- Gate de EOS: a formulação foi corrigida, com teste unitário do caso de fronteira e 0 divergências nos 4620 registros. Versões de código separadas por papel; os bytes do `run.py` congelado não foram preservados (D44, não verificável byte a byte).

## 4. Referencial matemático v1.1

`MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md` (SHA-256 `4f5a86222dc22f585be364b59fa125271584f73a630e31eea625ff67785ebec3`): v1.0 integral, com 70 blocos classificados (identidade matemática, método testado, hipótese testada, proposta não testada), a extensão do 02-B.M como MAT-22, os usos futuros como MAT-23 (maximin × D/I-ótimo com o mesmo orçamento, misturas em $q-1$ coordenadas, região elipsoidal calibrada em ruídos reais, monitoramento com variáveis não tautológicas) e um quadro validado × hipótese. O v1.0 e a extensão estão preservados.

## 5. Gate de entrada do Passo 02-C

| id | condicao | estado | bloqueia_02C | evidencia |
| --- | --- | --- | --- | --- |
| C01 | Parecer original do 02-B copiado para a raiz, sem substituição | CUMPRIDO | False | MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md SHA-256 b8589a71413146921ba2ae2576f21af9839324c396cbe0760eb17b724a2d1c45 |
| C02 | Relatórios de referência íntegros (02-B e 02-B.M originais) | CUMPRIDO | False | runs/local_v1_r2/02B_cuda/MORSM_AI_PASSO_02B_RELATORIO_FINAL.md 9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42; runs/02BM_cpu/02bm_v1/MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md 4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f |
| C03 | 02-B §3.1: G10 corrigida, predições individuais, consistência, AUC por família, limite do Brier no truncamento | CUMPRIDO | False | runs/02B_addendum_cpu/02b_add_v1/ADENDO_CORRECOES_02B.md SHA-256 7dfc18750c1251375530a6587c1bbe8c93b597de64f9c062c84d49fc74fcd0e4; 12/12 verificações |
| C04 | 02-B §3.2: cinco contrastes externos, replicação dos 17, métodos de intervalo e multiplicidade | CUMPRIDO | False | adendo 02-B §2; replication_17.csv cf784c607589279e…; interval_methods.csv 051352db35df3234…; dl_intervals_17.csv f9adf989fb6a0b93… |
| C05 | 02-B §3.3: auditoria humana independente e cega de F08/F01C/F10 e ND | PARCIALMENTE CUMPRIDO | True | revisão: runs/02B_addendum_cpu/02b_add_v1/revisao_humana/REVISAO_CEGA_02B_CORRIGIDO.csv SHA-256 4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10; completa = True; auditada pelo 02-B.H = True (runs/02BH_cpu/02bh_v1); procedência humana independente confirmada em decisions/02BH_procedencia.md ("REVISÃO HUMANA INDEPENDENTE CONFIRMADA") = False; aceitação da pendência em decisions/02B.md = False |
| C06 | 02-B §3.4: variância em três níveis, Pareto externo, sensibilidade sem F08, custo × desempenho por família | CUMPRIDO | False | variance_three_levels.csv 78bbffa2d46c0a43…; pareto_test.csv 4981576870272cca…; pareto_dev_sem_F08.csv 54022f477565aa8f…; family_treatment.csv 00b723910eafec01… |
| C07 | 02-B §3.5: gate de EOS corrigido com teste unitário do caso EOS no teto | CUMPRIDO | False | analysis_core.truncation_expected (SHA-256 de analysis_core.py d3976367a7243fd1…); tests/test_closing.py; 0 divergências em 4620 registros. Requisito: o gate do 02-C deve usar esta função |
| C08 | 02-B §3.5: versões de código de geração, avaliação e análise separadas; manifesto histórico e atual | CUMPRIDO | False | code_versions.csv d07d9af768558b1c…; EXPORT_MANIFEST.json (histórico) + EXPORT_MANIFEST_ADENDO_02B.json. Ressalva: bytes do run.py congelado não preservados (D44 declarada, não verificável byte a byte); aceitação humana pendente |
| C09 | Revisão adversarial (reviewer2) do pacote de encerramento, com cada achado tratado | CUMPRIDO | False | runs/encerramento_02B_02BM/REVISAO_ADVERSARIAL_ENCERRAMENTO.md: 14 achados; sem tratamento: nenhum |
| C10 | Ajustes de encerramento do 02-B.M (F08, D46/D48, M08 OOF interno, M10, linguagem, rev1, manifesto) | CUMPRIDO | False | runs/02BM_cpu/02bm_v1_rev1/ADENDO_ENCERRAMENTO_02BM.md; rev1 SHA-256 41c5e1492665bce891da955377ffcc861066425d192d56054254911044da2f6b |
| C11 | Referencial v1.1 consolidado; v1.0 e extensão preservados | CUMPRIDO | False | MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md SHA-256 4f5a86222dc22f585be364b59fa125271584f73a630e31eea625ff67785ebec3 |
| C12 | Decisão humana do 02-B.M registrada separadamente; decisions/02BM.md mantido | CUMPRIDO | False | decisions/02BM_encerramento.md SHA-256 e9845ea4cd908e4f7dc23120950f4600cf2821bec905010d4919e0a8379fd243; decisions/02BM.md inalterado |
| C13 | Autorização humana real do 02-C em decisions/02B.md (data, texto do responsável, hashes do relatório e dos pareceres, escopo) | PENDENTE HUMANO | True | ausente; não é criado por script (proibido fabricar autorização) |
| C14 | Corpus do 02-C congelado e íntegro (hash) e com a estrutura do plano original (campos lidos do corpus; nada executado) | CUMPRIDO | False | data/corpus_02C.json SHA-256 ed82acca0aa654970a3b685a516829ff2c4e2fed9312d2ec19e56ef418053a0c; 12 casos; famílias {'TRIM': 3, 'SECOND': 3, 'DESC': 3, 'MIDRANGE': 3}; públicos [4]; confirmação [6]; entradas disjuntas=True; código inicial reprova os públicos=True (reprovação inicial = campo registrado no corpus) |
| C15 | Plano 02-C 144 tentativas / piloto 48 e adaptador do tokenizer (lista, mapping, tensor; rejeita lote, vazio, bool, IDs inválidos) | CUMPRIDO | False | tests_local.py: 136 passed in 8.35s (inclui test_plan[02C-144-48] e test_adapter*). O smoke real do tokenizer é a primeira tarefa do 02-C |
| C16 | GPU CUDA disponível; código de fallback automático para CPU presente (processo novo, perfil separado) | CUMPRIDO | False | sonda (só torch, sem modelo): {"cuda": true, "device": "NVIDIA GeForce RTX 5070 Laptop GPU", "torch": "2.14.1+cu130"}; presença do reinício em CPU em run.py (`--device auto`) verificada por leitura do código, não exercitada aqui |
| C17 | Nenhum fator novo (kNN, Mahalanobis) acrescentado ao 02-C; nenhum script do encerramento carrega o modelo | CUMPRIDO | False | corpus_02C com o hash congelado; leitura dos 7 scripts do encerramento: nenhum importa transformers nem instancia Backend |
| C18 | Testes automáticos do projeto | CUMPRIDO | False | tests_local.py: 136 passed in 8.35s (código 0); tests/test_step02bm.py: 30 passed in 20.19s (código 0); tests/test_closing.py: 7 passed in 1.83s (código 0); tests/test_step02bh.py: 21 passed in 1.33s (código 0) |

**Estado do gate: BLOQUEADO.** Condições que impedem o início: C05 (PARCIALMENTE CUMPRIDO), C13 (PENDENTE HUMANO).

**Para aprovar, o responsável precisa:**

1. **C05 — revisão cega.** A revisão (`REVISAO_CEGA_02B_CORRIGIDO.csv`) foi entregue e auditada no Passo 02-B.H (`runs/02BH_cpu/02bh_v1/`), mas a procedência não foi informada. Para cumprir C05, registrar em `decisions/02BH_procedencia.md` quem revisou, o método, se houve assistência de IA e a independência em relação ao autor dos avaliadores, com a frase exata "REVISÃO HUMANA INDEPENDENTE CONFIRMADA" se e somente se isso for verdade. Alternativa: aceitar a pendência com a frase exata "PENDÊNCIA C05 ACEITA PELO RESPONSÁVEL" em `decisions/02B.md`, registrando a consequência: a revisão serve como referência de procedência não confirmada, e sua concordância com o oráculo não prova a independência entre os dois.
2. **C09 — revisão adversarial.** Ler `runs/encerramento_02B_02BM/REVISAO_ADVERSARIAL_ENCERRAMENTO.md` (achados e tratamento de cada um). O gate só marca C09 como cumprido se o arquivo trouxer a tabela de tratamento cobrindo todos os achados; isso confere a cobertura, não a qualidade do tratamento.
3. **Aceitação humana de D46, D48 e da ressalva do `run.py` (D44).** Até aqui só o parecer técnico os aceitou. Registrar em `decisions/02B.md` se aceita D46/D48 (mesmo run-id `02bm_v1`) e o fato de que os bytes do `run.py` congelado do 02-B não existem mais (a afirmação de que só a exportação mudou não é verificável).
4. **C13 — autorização.** Escrever `decisions/02B.md` com data (dd/mm/aaaa), o próprio texto de autorização, o escopo aprovado (§6 abaixo), as pendências aceitas e os hashes: relatório 02-B `9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42`, parecer 02-B `b8589a71413146921ba2ae2576f21af9839324c396cbe0760eb17b724a2d1c45`, parecer de encerramento `5c4d04694f8cb2b31c1fd4fe198a4f16b7320da64f86b5e4f8e41ce875fde88b`, adendo 02-B `7dfc18750c1251375530a6587c1bbe8c93b597de64f9c062c84d49fc74fcd0e4`, relatório 02-B.M rev1 `41c5e1492665bce891da955377ffcc861066425d192d56054254911044da2f6b` e este relatório. O script confere só a presença de data, hashes, "autoriz" e "escopo"; o texto humano exige leitura humana.

Depois disso, o 02-C começa pelo smoke do tokenizer e pelo piloto de 48 tentativas, no mesmo código e perfil, e só passa à campanha depois do gate do piloto.

## 6. Escopo do 02-C a preservar (parecer de encerramento §5; não alterado)

- Auditoria retrospectiva sem inferência dos 780 registros (720 + 60); `dev_new`/`ext_test` em adendo, se viável; `cap` em tabela separada e pareada. Normalização versionada; equivalência por AST restrita, sem eval ou exec.
- Reparo: 12 casos TRIM/SECOND/DESC/MIDRANGE × 3 defeitos. F0 sem diagnóstico; F1 com os testes públicos em JSON; F2 com contagem e primeiro contraexemplo em texto; F3 com os mesmos campos em JSON compacto. 3 sementes pareadas, 144 tentativas; piloto 48; T = 0,3, p = 1, k = 0, teto 128. 4 testes públicos e 6 ocultos disjuntos, e os ocultos nunca vão ao modelo. F0 é retentativa; o baseline sem retentativa é distinto. Inferência por caso, não por semente.
- GPU CUDA FP16 com batch 1 é o perfil preferencial. Se a GPU estiver indisponível ou houver falha genuína de recurso, a campanha recomeça inteira em CPU FP32, com novo perfil/ID; perfis não se misturam, e falha de I/O não é falha de GPU. STOP antes do 03; kNN, Mahalanobis e outros fatores não entram.

## 7. Revisão adversarial

Ver `runs/encerramento_02B_02BM/REVISAO_ADVERSARIAL_ENCERRAMENTO.md`.

## 8. Testes e integridade

| suite | passed | failed | codigo | resumo |
| --- | --- | --- | --- | --- |
| tests_local.py | 136 | 0 | 0 | 136 passed in 8.35s |
| tests/test_step02bm.py | 30 | 0 | 0 | 30 passed in 20.19s |
| tests/test_closing.py | 7 | 0 | 0 | 7 passed in 1.83s |
| tests/test_step02bh.py | 21 | 0 | 0 | 21 passed in 1.33s |

Sonda de GPU (só `torch`, sem carregar o modelo): `{"cuda": true, "device": "NVIDIA GeForce RTX 5070 Laptop GPU", "torch": "2.14.1+cu130"}`.

## 9. Limitações e pendências

- Tudo continua retrospectivo e condicionado às famílias observadas; nada é confirmação externa.
- A revisão humana cega (C05) e a autorização do 02-C (C13) dependem do responsável.
- Várias verificações de integridade dos adendos são de consistência interna (rotuladas assim nos arquivos); só as marcadas como pré-condição ou comparadas a arquivos externos podem falhar por dado errado.
- As tabelas dos adendos não seguem o estilo de três filetes nem têm "Tabela N"/"Nota:"; aceitável em relatório técnico, a adaptar se entrarem em manuscrito.
- Bytes do `run.py` congelado no 02-B indisponíveis (D44); para o 02-C, o congelamento deve guardar cópia dos arquivos.
- O kNN fica como hipótese exploratória, fora do 02-C.
