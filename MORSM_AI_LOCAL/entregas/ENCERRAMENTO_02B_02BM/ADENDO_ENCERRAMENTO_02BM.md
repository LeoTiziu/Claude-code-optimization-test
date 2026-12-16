# MORSM-AI — Passo 02-B.M: adendo de encerramento (`02BM-closing-1.0.0`)

Gerado em 2026-12-16T16:45:53Z por `closing_02bm.py` + `closing_02bm_report.py` (SHA-256 `8f0849cd7334327a…` / `991bfe1d0af7f582…`), em CPU, sem nova inferência e sem carregar o modelo. Origem: exportação `runs/02BM_cpu/02bm_v1` (run-id `02bm_v1` preservado), manifesto antes e depois com 130 arquivos, idêntico = True. Parecer aplicado: `MORSM_AI_PARECER_02BM_ENCERRAMENTO_E_TRANSICAO_02C.md` (SHA-256 `5c4d04694f8cb2b31c1fd4fe198a4f16b7320da64f86b5e4f8e41ce875fde88b`), §3. Relatório final original: SHA-256 `4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f` (preservado); revisão: `MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md`.

**Decisão humana registrada** (texto do responsável nesta sessão, 16/12/2026): "Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos." Registro: `decisions/02BM_encerramento.md`. A decisão encerra a linha preditiva; não autoriza o 02-C. Nenhum experimento novo de Mahalanobis ou kNN foi feito: as seções abaixo são recontagens, a sensibilidade do M08 que o parecer pediu e a matriz de concordância do M10.

## 1. Reconciliação F08 (§6.2 × §6.6)

Causa: a tabela do §6.6 agregava o indicador `flag95` com média (`('flag95','mean')`) e rotulava o resultado como contagem. O "1" de concise/plain era 9/9 = 100 %. Recontagem a partir dos escores LOFO (`distance_scores.csv`) e do limiar q95 de cada referência LOFO (`thresholds.csv`), com a soma dos estratos verificada contra o total de sinalizadas e o indicador salvo, para as seis famílias:

| familia | n | sinalizadas_total | soma_estratos | flag_salvo_igual | taxa_family_diagnostics | taxa_recalculada | ok |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F01C | 36 | 21 | 21 | True | 0.5833 | 0.5833 | True |
| F04 | 36 | 0 | 0 | True | 0 | 0 | True |
| F07 | 36 | 12 | 12 | True | 0.3333 | 0.3333 | True |
| F08 | 36 | 9 | 9 | True | 0.25 | 0.25 | True |
| F10 | 36 | 3 | 3 | True | 0.0833 | 0.0833 | True |
| F12 | 36 | 0 | 0 | True | 0 | 0 | True |

F08 por estilo × contrato, com contagem e proporção:

| familia | style | contract | n | sinalizadas | mediana | proporcao | limiar_q95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F08 | concise | plain | 9 | 9 | 14.1065 | 1 | 9.8666 |
| F08 | concise | structured | 9 | 0 | 7.7109 | 0 | 9.8666 |
| F08 | detailed | plain | 9 | 0 | 4.5507 | 0 | 9.8666 |
| F08 | detailed | structured | 9 | 0 | 5.2485 | 0 | 9.8666 |

As duas tabelas do relatório eram consistentes; só o rótulo estava errado. Tabela corrigida para todas as famílias em `analysis/f08_lofo_style_contract.csv`. Nenhuma figura usava essa coluna.

## 2. D46, D48, bootstrap superado e verificações fixas

O parecer aceitou tecnicamente D46 e D48 como correções documentadas, condicionadas à preservação da tentativa e das versões. Esta revisão tem identificador próprio (`02BM-closing-1.0.0`), mantém o run-id `02bm_v1` e não altera `EXPORT_MANIFEST_02BM.json`; o manifesto da revisão é `EXPORT_MANIFEST_02BM_rev1.json`.

**Bootstrap com reajuste vazado.** Nos relatórios originais, 10 de 13 menções usavam a versão agrupada, marcavam a congelada como superada, descreviam o vazamento ou eram linha do inventário; as outras 3 (MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md linha 59; MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md linha 634; MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW.md linha 53) citavam o bootstrap congelado sem a marca (tabela do plano e tempo de execução) e foram corrigidas nos rev1. Nos rev1: 14/14 (`analysis/superseded_audit_originais.csv`, `superseded_audit_rev1.csv`). O gate científico usa o bootstrap com reajuste? False. Escopo da auditoria: os dois relatórios originais e os dois rev1, por busca textual. As cópias dos originais em `entregas/PASSO_02BM/` e no ZIP de evidências de `02bm_v1` são preservadas sem alteração e continuam com a marcação original; a tabela `refit_bootstrap.csv` e as figuras não são reescritas.

**Verificações com ok fixo.** 2 linhas da execução principal (modelos sem previsão finita (ND declarados); rótulos e custos iguais aos históricos) eram gravadas como OK sem poder falhar. Elas não entram em nenhum gate: o estado COMPUTACIONAL_COMPLETO se sustenta nas 11 verificações reais da execução principal (todas OK = True) e nas 6 do adendo D48 (todas OK = True), que substituíram as duas fixas por verificações reais. As contagens "11 + 6 verificações" e "30 testes" vêm dos registros da campanha; nesta revisão não foram reproduzidas, exceto o que se recalcula aqui.

## 3. Tempo de execução (os 154 s)

Os 154 s do REPORT_FOR_REVIEW são a soma de `analysis/runtime.csv` da execução principal (153,9 s); não incluem o adendo D48 (`runtime_addendum.csv`: 83,3 s). Corrigido no REPORT_FOR_REVIEW rev1.

## 4. M08: limiares de $\hat p$ por OOF interno aninhado (sensibilidade)

Para cada dobra externa (GROUP 5, LOFO 6, externo 1), o modelo C foi reajustado em GroupKFold(5) por instância **dentro do treino externo**, cada ajuste interno com sua própria escolha de C por validação cruzada agrupada; as probabilidades fora da amostra internas dão os quantis de $1-\hat p$ e $1-|2\hat p-1|$ nos alvos pré-fixados do protocolo (50, 60, 70, 80, 90, 95, 99 e 100 %). As probabilidades das gerações de teste são as da execução congelada. Nenhum desfecho de teste entra nos limiares. O gate (iv) original não muda: isto é adendo de sensibilidade.

No alvo q90 (todas as regras e quantis em `analysis/m08_oof_sensitivity.csv`; limiares por dobra em `analysis/m08_oof_thresholds.csv`):

| scheme | rotulo | cobertura_alvo | coverage | dif_cobertura | risk | sel_brier | rejeitados | falhas_rejeitadas | fail_rejected | successes_rejected | tokens_accepted_mean | tokens_rejected_mean | empates_no_limiar |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | D²_LW (OOF interno, congelado) | 0.9 | 0.8843 | -0.0157 | 0.4822 | 0.1851 | 250 | 145 | 0.58 | 105 | 87.444 | 89.056 | 0 |
| GROUP | 1 − p̂, limiar in-sample (congelado) | 0.9 | 0.8981 | -0.0019 | 0.4433 | 0.2087 | 220 | 206 | 0.9364 | 14 | 84.8046 | 112.55 | 0 |
| GROUP | 1 − p̂, limiar OOF interno (sensibilidade) | 0.9 | 0.9144 | 0.0144 | 0.4552 | 0.204 | 185 | 167 | 0.9027 | 18 | 85.5818 | 109.503 | 0 |
| GROUP | 1 − \|2p̂ − 1\|, limiar in-sample (congelado) | 0.9 | 0.9005 | 0.0005 | 0.4823 | 0.1881 | 215 | 128 | 0.5953 | 87 | 88.218 | 82.3163 | 0 |
| GROUP | 1 − \|2p̂ − 1\|, limiar OOF interno (sensibilidade) | 0.9 | 0.9028 | 0.0028 | 0.4841 | 0.1883 | 210 | 122 | 0.581 | 88 | 88.1318 | 82.9762 | 0 |
| LOFO | D²_LW (OOF interno, congelado) | 0.9 | 0.7083 | -0.1917 | 0.4248 | 0.2215 | 630 | 416 | 0.6603 | 214 | 85.2569 | 93.3952 | 0 |
| LOFO | 1 − p̂, limiar in-sample (congelado) | 0.9 | 0.8843 | -0.0157 | 0.4476 | 0.2359 | 250 | 211 | 0.844 | 39 | 83.4518 | 119.556 | 0 |
| LOFO | 1 − p̂, limiar OOF interno (sensibilidade) | 0.9 | 0.8657 | -0.0343 | 0.4396 | 0.2366 | 290 | 244 | 0.8414 | 46 | 82.7636 | 119.014 | 0 |
| LOFO | 1 − \|2p̂ − 1\|, limiar in-sample (congelado) | 0.9 | 0.8819 | -0.0181 | 0.4829 | 0.2278 | 255 | 146 | 0.5725 | 109 | 88.7281 | 79.4314 | 0 |
| LOFO | 1 − \|2p̂ − 1\|, limiar OOF interno (sensibilidade) | 0.9 | 0.875 | -0.025 | 0.4862 | 0.2276 | 270 | 147 | 0.5444 | 123 | 88.8905 | 78.8111 | 0 |
| EXT | D²_LW (OOF interno, congelado) | 0.9 | 0.8438 | -0.0563 | 0.4704 | 0.3129 | 150 | 109 | 0.7267 | 41 | 83.337 | 60.1 | 0 |
| EXT | 1 − p̂, limiar in-sample (congelado) | 0.9 | 1 | 0.1 | 0.5104 | 0.3 | 0 | 0 | ND | 0 | 79.7062 | ND | 0 |
| EXT | 1 − p̂, limiar OOF interno (sensibilidade) | 0.9 | 1 | 0.1 | 0.5104 | 0.3 | 0 | 0 | ND | 0 | 79.7062 | ND | 0 |
| EXT | 1 − \|2p̂ − 1\|, limiar in-sample (congelado) | 0.9 | 0.8958 | -0.0042 | 0.5233 | 0.3068 | 100 | 40 | 0.4 | 60 | 80.7395 | 70.82 | 0 |
| EXT | 1 − \|2p̂ − 1\|, limiar OOF interno (sensibilidade) | 0.9 | 0.8438 | -0.0563 | 0.5333 | 0.3105 | 150 | 58 | 0.3867 | 92 | 80.963 | 72.92 | 0 |

**Empates.** As probabilidades de C são constantes dentro de cada variante × temperatura (as 5 sementes têm os mesmos atributos e tratamento), então muitas gerações têm escores iguais e a cobertura realizada anda em degraus. O treino externo tem entre 344 e 432 valores distintos de $\hat p$ interno. A coluna `empates_no_limiar` conta gerações de teste com escore exatamente no limiar: 0 em todas as regras e alvos (os limiares são quantis interpolados).

**Correção de uma interpretação do relatório original.** O §6.5(b) atribuía o "+0,0000" de $1-\hat p$ no externo (q90 aceita todas as externas) ao limiar calculado com probabilidades in-sample. Com o limiar por OOF interno o q90 continua aceitando as 960 gerações externas (nenhuma tem $1-\hat p$ acima do limiar). Para esse ponto e essa regra, a explicação original não se sustenta; a constatação não é uma explicação causal alternativa. Corrigido nos rev1; o estado do item (iv) não depende dela.

**Leitura (descritiva).** As coberturas realizadas diferem do alvo e entre as regras, então nenhuma diferença de risco aqui é comparação a cobertura igual nem teste de superioridade; por isso nenhuma inferência é feita e o analisador estatístico não se aplica. Comparando cada ponto de D²_LW com o ponto de $1-\hat p$ (limiar OOF) de cobertura mais próxima, até 0,05 de distância (`analysis/m08_curve_crossing.csv`): GROUP: 8 pares, D²_LW com risco menor em 0, $1-\hat p$ em 8; LOFO: 5 pares, D²_LW com risco menor em 1, $1-\hat p$ em 4; externo: 4 pares, D²_LW com risco menor em 4, $1-\hat p$ em 0. As curvas se cruzam: nenhuma regra é superior em todas as coberturas. O OOF interno também não aproximou a cobertura realizada da nominal no q90 de $1-\hat p$ (GROUP -0,002 (in-sample) → 0,014 (OOF); LOFO -0,016 (in-sample) → -0,034 (OOF)). As curvas de $1-\hat p$ com limiar in-sample e com limiar OOF são próximas porque a ordenação é a mesma por construção; mudam só os pontos de corte. A Figura M-F11 mostra as curvas empíricas completas. Não houve política de contingência executada, logo nenhuma economia é alegada.

A Figura M-F11 mostra, em cada esquema, o risco entre aceitos (taxa de falha) contra a cobertura realizada nos oito alvos, para D²_LW e para as duas regras de $\hat p$ com limiar OOF interno; a regra $1-\hat p$ com limiar in-sample da execução congelada aparece em cinza tracejado. Curva mais baixa à mesma cobertura é melhor.

<p align="center">Figura M-F11 - Risco e cobertura com limiares de p̂ por OOF interno</p>

![Risco e cobertura com limiares de p̂ por OOF interno](figures/MF11_m08_oof_sensibilidade.png)

Fonte: elaboração própria a partir das tabelas do Passo 02-B.M e do OOF interno recalculado (sem nova inferência).

**Custos e falhas entre rejeitados na execução congelada (q90).** O protocolo pedia taxa de falha entre rejeitados, sucessos rejeitados e custos observados; estavam em `risk_coverage.csv`, mas o relatório não os mostrava:

| scheme | score | n | n_accepted | coverage | risk | fail_rejected | successes_rejected | tokens_accepted_mean | tokens_rejected_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | LW | 2160 | 1910 | 0.8843 | 0.4822 | 0.58 | 105 | 87.444 | 89.056 |
| GROUP | E | 2160 | 1930 | 0.8935 | 0.4746 | 0.6522 | 80 | 85.3964 | 106.378 |
| GROUP | kNN | 2160 | 2010 | 0.9306 | 0.4905 | 0.5333 | 70 | 88.9134 | 70.44 |
| GROUP | fail | 2160 | 1940 | 0.8981 | 0.4433 | 0.9364 | 14 | 84.8046 | 112.55 |
| GROUP | err | 2160 | 1945 | 0.9005 | 0.4823 | 0.5953 | 87 | 88.218 | 82.3163 |
| LOFO | LW | 2160 | 1530 | 0.7083 | 0.4248 | 0.6603 | 214 | 85.2569 | 93.3952 |
| LOFO | E | 2160 | 1480 | 0.6852 | 0.4588 | 0.5691 | 293 | 79.1074 | 106.181 |
| LOFO | kNN | 2160 | 1100 | 0.5093 | 0.3555 | 0.6368 | 385 | 81.7973 | 93.684 |
| LOFO | fail | 2160 | 1910 | 0.8843 | 0.4476 | 0.844 | 39 | 83.4518 | 119.556 |
| LOFO | err | 2160 | 1905 | 0.8819 | 0.4829 | 0.5725 | 109 | 88.7281 | 79.4314 |
| EXT | LW | 960 | 810 | 0.8438 | 0.4704 | 0.7267 | 41 | 83.337 | 60.1 |
| EXT | E | 960 | 900 | 0.9375 | 0.4922 | 0.7833 | 13 | 81.1856 | 57.5167 |
| EXT | kNN | 960 | 690 | 0.7188 | 0.5551 | 0.3963 | 163 | 80.1159 | 78.6593 |
| EXT | fail | 960 | 960 | 1 | 0.5104 | ND | 0 | 79.7062 | ND |
| EXT | err | 960 | 860 | 0.8958 | 0.5233 | 0.4 | 60 | 80.7395 | 70.82 |

## 5. M10: concordância das sinalizações

Escores das variantes de referência recalculados com as mesmas referências do M10 e conferidos contra `sensitivity.csv` (desvio máximo 1.1e-16). Contagem e taxa de sinalizadas (> q95 da própria referência), Spearman, Jaccard dos positivos e concordância contra a primária:

| variante | n | sinalizadas | taxa | spearman_vs_primaria | jaccard_vs_primaria | concordancia_vs_primaria |
| --- | --- | --- | --- | --- | --- | --- |
| primária | 312 | 21 | 0.0673 | 1 | 1 | 1 |
| sem F01C | 312 | 45 | 0.1442 | 0.8813 | 0.4043 | 0.9103 |
| sem F04 | 312 | 14 | 0.0449 | 0.8869 | 0.6667 | 0.9776 |
| sem F07 | 312 | 43 | 0.1378 | 0.9618 | 0.4884 | 0.9295 |
| sem F08 | 312 | 20 | 0.0641 | 0.9354 | 0.3667 | 0.9391 |
| sem F10 | 312 | 22 | 0.0705 | 0.9719 | 0.6538 | 0.9712 |
| sem F12 | 312 | 16 | 0.0513 | 0.9989 | 0.7619 | 0.984 |
| 3 atributos | 312 | 24 | 0.0769 | 0.8213 | 0.5 | 0.9519 |
| robusta | 312 | 16 | 0.0513 | 0.9946 | 0.6818 | 0.9776 |
| média de instância | 312 | 91 | 0.2917 | 0.9809 | 0.2308 | 0.7756 |
| Mahalanobis convencional | 312 | 25 | 0.0801 | 0.9733 | 0.5333 | 0.9551 |
| pseudoinversa | 312 | 25 | 0.0801 | 0.9733 | 0.5333 | 0.9551 |
| OAS em vez de Ledoit–Wolf | 312 | ND | ND | ND | ND | ND |

A concordância global é inflada pelos negativos, que predominam (a primária sinaliza ~7 % das 312 variantes). O Jaccard mede a coincidência das variantes sinalizadas e é bem menor. A referência por média de instância sinaliza 29,17 % com concordância 77,56 %. OAS não tem limiar OOF e fica ND, sem valor inventado. D_LW_loio continua sem calibração da diferença de tamanho da referência (limitação mantida; não muda a conclusão negativa). Matriz completa: `analysis/m10_flag_concordance.csv`.

A Figura M-F12 mostra o índice de Jaccard entre as variantes sinalizadas por cada par de referências (1 = mesmas variantes sinalizadas; 0 = nenhuma em comum).

<p align="center">Figura M-F12 - Jaccard das variantes sinalizadas entre referências</p>

![Jaccard das variantes sinalizadas entre referências](figures/MF12_m10_jaccard.png)

Fonte: elaboração própria a partir das referências do M10 recalculadas no Passo 02-B.M (sem nova inferência).

## 6. Correções de redação

Aplicadas em `MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md` (32 alterações) e `MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW_rev1.md` (8), cada uma com texto original e proposto completos, tipo e referencial em `REGISTRO_DE_ALTERACOES_rev1.md`: estabilidade numérica ≠ validade preditiva; associação agregada não causal; sem afirmar ausência absoluta de sinal intrafamília; kNN não promovido; κ menor e estável pelos critérios, não "bem condicionada"; F08; M10; M08; erro de digitação de $1-\hat p$; tempo de 154 s. A distinção AUC agrupada × macro (C em GROUP: 0,7719 × 0,4916; sem F08 0,5833) e a declaração de IC sem ajuste de multiplicidade já constavam do §6.4 original e foram mantidas.

## 7. Integridade e limitações

| verificação | ok | detalhe |
| --- | --- | --- |
| [registro] hash do parecer de encerramento | True | 5c4d04694f8c |
| [pré-condição; aborta antes se falhar] relatório e REPORT_FOR_REVIEW originais = hashes citados | True | 4f3fa2583041 / ee4cd5317115 |
| F08: soma dos estratos = sinalizadas; indicador e taxa salvos reproduzidos (6 famílias) | True | 6/6 |
| rev1: menções ao bootstrap com reajuste usam a versão agrupada, a marcam superada ou descrevem o vazamento | True | 14/14 (originais: 10/13) |
| gate científico não usa bootstrap com reajuste nem as verificações com ok fixo (texto de gate_scientific.csv) | True |  |
| M08 OOF interno completo e finito em 12 dobras × 8 alvos | True | 96 limiares |
| M10: escores recalculados = sensitivity.csv (≤ 1e−9) | True | 1.1e-16 |
| figuras: marcas desenhadas = esperadas e > 0 em cada painel | True | 4 painéis |
| [consistência interna; apply() aborta antes se falhar] cada trecho alterado ocorre uma vez no original (exceto links de figura) | True | 32 + 8 alterações |
| manifesto da exportação 02bm_v1 idêntico antes/depois | True | 130 arquivos |
| torch/transformers não importados | True |  |

- Retrospectivo e não confirmatório, como o 02-B.M; nenhum critério, resposta, corpus, modelo ou divisão foi alterado.
- A sensibilidade do M08 continua sem cobertura igual entre regras; nenhuma superioridade é afirmada.
- D_LW_loio sem calibração de tamanho; OAS sem limiar (ND).
