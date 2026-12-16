# MORSM-AI — Passo 02-B.H: auditoria dos avaliadores por revisão cega — relatório final

**Protocolo** `02BH-local-1.0.0` · **análise** `02BH-analysis-1.0.0` · **run-id** `02bh_v1` · CPU, sem inferência de LLM · **estado computacional** `COMPUTACIONAL_COMPLETO` · **revisão científica:** pendente. Autorização: `decisions/02BH.md`. Protocolo congelado antes de abrir a chave: `PROTOCOL_02BH.md` (SHA-256 `b4fd122579ca69bf7bc99d1528e9319c534219f7b4e290d4778f039aa4c38061`).

## 0. Resumo

- **Procedência da revisão:** não informada: o arquivo não identifica o revisor, o método, eventual assistência por IA nem as condições de independência e cegamento; nada disso foi confirmado pelo responsável até esta execução.
- **Integridade:** o arquivo revisado tem os 555 identificadores e as cinco colunas fixas idênticas ao pacote cego; a junção com a chave é um a um; os totais conferem com os esperados em 16/16 itens.
- **Concordância com a revisão (3 classes, 555 itens):** avaliador primário 0,335 (kappa 0,208); oráculo 0,959 (kappa 0,904). A amostra é enriquecida (346 itens escolhidos por divergência em F08): estas taxas **não** estimam a acurácia dos avaliadores na campanha.
- **Impacto:** nos 409 registros revisados dos blocos primários, a revisão muda o sucesso estrito em 0 itens para sucesso e 0 para não sucesso, e o sucesso normalizado em 0 e 0; no bloco de teto, fora do primário, diverge em 0 (estrito) e 0 (normalizado) de 146. Contrastes fatoriais cuja conclusão (IC exclui zero ou sinal) muda: 0 de 28; vereditos preditivos de C que mudam: 0 de 6. Como as discordâncias da revisão com os avaliadores estão só na semântica de saídas que eles deixaram como ND por formato, que não entram nos desfechos de sucesso, o recálculo sai idêntico quase por construção. As conclusões sobre sucesso, efeitos fatoriais e valor preditivo **não são refutadas no subconjunto revisado**, e o resultado negativo de Mahalanobis não precisa ser reconsiderado; isso não valida a campanha, porque os registros não revisados não foram examinados.

## 1. Integridade e procedência

| verificacao | observado | esperado | ok |
| --- | --- | --- | --- |
| SHA-256 do pacote cego original | 16952ffb99204d46efeab0a49f92bebedbb3b82dddede6765bc742e65fb30cfa | 16952ffb99204d46efeab0a49f92bebedbb3b82dddede6765bc742e65fb30cfa | True |
| SHA-256 do arquivo revisado (congelado em decisions/02BH.md) | 4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10 | 4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10 | True |
| colunas do revisado = colunas do pacote | ['review_id', 'familia', 'formato_exigido', 'gabarito', 'saida_original', 'terminou_com_EOS', 'formato_conforme', 'semantica', 'equivalente_nao_conforme', 'observacao'] | ['review_id', 'familia', 'formato_exigido', 'gabarito', 'saida_original', 'terminou_com_EOS', 'formato_conforme', 'semantica', 'equivalente_nao_conforme', 'observacao'] | True |
| 555 review_id únicos e iguais aos do pacote | 555 únicos de 555 | 555 | True |
| coluna fixa idêntica ao pacote: familia | 0 | 0 | True |
| coluna fixa idêntica ao pacote: formato_exigido | 0 | 0 | True |
| coluna fixa idêntica ao pacote: gabarito | 0 | 0 | True |
| coluna fixa idêntica ao pacote: saida_original | 0 | 0 | True |
| coluna fixa idêntica ao pacote: terminou_com_EOS | 0 | 0 | True |
| vocabulário de formato_conforme | ok | ['ND', 'não', 'sim'] | True |
| vocabulário de semantica | ok | ['ND', 'correta', 'incorreta'] | True |
| vocabulário de equivalente_nao_conforme | ok | ['não', 'sim'] | True |
| chave: review_id únicos | True | True | True |
| junção revisão × chave um a um, sem ausentes | {'both': 555, 'left_only': 0, 'right_only': 0} | {'both': 555} | True |
| run_id da chave existem nos registros do 02-B | 555 | 555 | True |
| família da chave = família do registro = família do pacote | 0 | 0 | True |
| classe do avaliador primário na chave = classe recalculada dos registros | 0 | 0 | True |
| saída do pacote = resposta do registro | 0 | 0 | True |
| EOS do pacote = EOS do registro | 0 | 0 | True |
| campanha 02-B inalterada (manifesto antes/depois) | 9426 | 9426 | True |
| figuras: marcas desenhadas = esperadas e > 0 (6 painéis em 5 figuras) | 6 | 6 | True |
| analisador estatístico: código de saída | 0 | 0 | True |
| torch/transformers não importados | [] | [] | True |

Totais esperados (informados pelo responsável) × observados:

| item | esperado | observado | confere |
| --- | --- | --- | --- |
| total | 555 | 555 | True |
| formato sim | 133 | 133 | True |
| formato não | 402 | 402 | True |
| formato ND | 20 | 20 | True |
| semântica correta | 129 | 129 | True |
| semântica incorreta | 406 | 406 | True |
| semântica ND | 20 | 20 | True |
| equivalentes não conformes | 58 | 58 | True |
| correta & conforme | 71 | 71 | True |
| correta & não conforme | 58 | 58 | True |
| incorreta & conforme | 62 | 62 | True |
| incorreta & não conforme | 344 | 344 | True |
| F08 total | 382 | 382 | True |
| F08 correta | 31 | 31 | True |
| F08 incorreta | 331 | 331 | True |
| F08 ND | 20 | 20 | True |

**Procedência.** não informada: o arquivo não identifica o revisor, o método, eventual assistência por IA nem as condições de independência e cegamento; nada disso foi confirmado pelo responsável até esta execução. O arquivo revisado chegou ao projeto ao lado do pacote cego, sem metadados de revisor. Por isso a revisão é tratada aqui como **revisão de referência de procedência não confirmada**, e não como revisão humana independente; C05 fica no máximo PARCIALMENTE CUMPRIDO até a confirmação. Cegamento: o pacote não trazia tratamento nem classes automáticas, e a chave ficava em pasta separada; o cegamento era procedimental e não pode ser verificado a posteriori. Indicador observável, sem conclusão sobre a autoria: o campo `observacao` tem 425 comentários preenchidos com só 26 textos distintos, padrão compatível com preenchimento padronizado ou assistido; junto com a concordância total com o oráculo nos itens de divergência (§3), isso reforça a necessidade de confirmar a procedência.

## 2. Classes da revisão

A classe da revisão segue `PROTOCOL_02BH.md` §2 (a normalização permitida é só a retirada de um bloco integral cercado; expressões equivalentes não são promovidas):

| classe | itens |
| --- | --- |
| semantica_incorreta | 406 |
| sucesso_estrito | 71 |
| semantica_correta_sem_sucesso | 37 |
| sucesso_apenas_normalizado | 21 |
| ND_truncamento | 20 |

## 3. Comparação dos avaliadores com a revisão

Matrizes de confusão em 6 classes (linhas: revisão; colunas: avaliador):

Avaliador primário:

| revisão \ avaliador | sucesso_estrito | sucesso_apenas_normalizado | semantica_correta_sem_sucesso | semantica_incorreta | ND_truncamento | ND_formato_nao_conforme |
| --- | --- | --- | --- | --- | --- | --- |
| sucesso_estrito | 71 | 0 | 0 | 0 | 0 | 0 |
| sucesso_apenas_normalizado | 0 | 21 | 0 | 0 | 0 | 0 |
| semantica_correta_sem_sucesso | 0 | 0 | 1 | 0 | 0 | 36 |
| semantica_incorreta | 0 | 0 | 0 | 73 | 0 | 333 |
| ND_truncamento | 0 | 0 | 0 | 0 | 20 | 0 |
| ND_formato_nao_conforme | 0 | 0 | 0 | 0 | 0 | 0 |

Oráculo:

| revisão \ avaliador | sucesso_estrito | sucesso_apenas_normalizado | semantica_correta_sem_sucesso | semantica_incorreta | ND_truncamento | ND_formato_nao_conforme |
| --- | --- | --- | --- | --- | --- | --- |
| sucesso_estrito | 71 | 0 | 0 | 0 | 0 | 0 |
| sucesso_apenas_normalizado | 0 | 21 | 0 | 0 | 0 | 0 |
| semantica_correta_sem_sucesso | 0 | 0 | 28 | 0 | 0 | 9 |
| semantica_incorreta | 0 | 0 | 0 | 392 | 0 | 14 |
| ND_truncamento | 0 | 0 | 0 | 0 | 20 | 0 |
| ND_formato_nao_conforme | 0 | 0 | 0 | 0 | 0 | 0 |

A Figura H1 mostra as mesmas matrizes de confusão em 6 classes, com a contagem de itens em cada célula: à esquerda o avaliador primário, à direita o oráculo; as linhas são a classe da revisão e a diagonal é a concordância.

<p align="center">Figura H1 - Matrizes de confusão dos avaliadores contra a revisão</p>

![Matrizes de confusão dos avaliadores contra a revisão](figures/H1_matrizes_confusao.png)

Fonte: elaboração própria a partir da revisão cega e da chave do Passo 02-B (sem nova inferência).

Métricas (referência = revisão). Nas análises binárias, ND conta como "não correta" (n = todos os itens do recorte), exceto na linha "só casos completos", que exclui os itens com ND na revisão ou no avaliador e informa o n:

| recorte | avaliador | analise | n | concordancia | kappa | TP | FP | FN | TN | acuracia | precisao | recall | especificidade | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| todos (555) | avaliador primário | 6 classes | 555 | 0.3351 | 0.2484 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| todos (555) | avaliador primário | 3 classes (correta/incorreta/ND) | 555 | 0.3351 | 0.2081 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| todos (555) | avaliador primário | binária: semantica_correta (ND = não correta) | 555 | ND | 0.7986 | 93 | 0 | 36 | 426 | 0.9351 | 1 | 0.7209 | 1 | 0.8378 |
| todos (555) | avaliador primário | binária: sucesso_estrito | 555 | ND | 1 | 71 | 0 | 0 | 484 | 1 | 1 | 1 | 1 | 1 |
| todos (555) | avaliador primário | binária: sucesso_normalizado | 555 | ND | 1 | 92 | 0 | 0 | 463 | 1 | 1 | 1 | 1 | 1 |
| todos (555) | avaliador primário | binária: semântica correta, só casos completos (sem ND na revisão nem no avaliador) | 166 | ND | 1 | 93 | 0 | 0 | 73 | 1 | 1 | 1 | 1 | 1 |
| todos (555) | oráculo | 6 classes | 555 | 0.9586 | 0.9101 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| todos (555) | oráculo | 3 classes (correta/incorreta/ND) | 555 | 0.9586 | 0.9037 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| todos (555) | oráculo | binária: semantica_correta (ND = não correta) | 555 | ND | 0.9534 | 120 | 0 | 9 | 426 | 0.9838 | 1 | 0.9302 | 1 | 0.9639 |
| todos (555) | oráculo | binária: sucesso_estrito | 555 | ND | 1 | 71 | 0 | 0 | 484 | 1 | 1 | 1 | 1 | 1 |
| todos (555) | oráculo | binária: sucesso_normalizado | 555 | ND | 1 | 92 | 0 | 0 | 463 | 1 | 1 | 1 | 1 | 1 |
| todos (555) | oráculo | binária: semântica correta, só casos completos (sem ND na revisão nem no avaliador) | 512 | ND | 1 | 120 | 0 | 0 | 392 | 1 | 1 | 1 | 1 | 1 |
| sem F08 (sensibilidade) | avaliador primário | 6 classes | 173 | 0.9306 | 0.8923 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| sem F08 (sensibilidade) | avaliador primário | 3 classes (correta/incorreta/ND) | 173 | 0.9306 | 0.8681 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| sem F08 (sensibilidade) | avaliador primário | binária: semantica_correta (ND = não correta) | 173 | ND | 0.93 | 92 | 0 | 6 | 75 | 0.9653 | 1 | 0.9388 | 1 | 0.9684 |
| sem F08 (sensibilidade) | avaliador primário | binária: sucesso_estrito | 173 | ND | 1 | 71 | 0 | 0 | 102 | 1 | 1 | 1 | 1 | 1 |
| sem F08 (sensibilidade) | avaliador primário | binária: sucesso_normalizado | 173 | ND | 1 | 92 | 0 | 0 | 81 | 1 | 1 | 1 | 1 | 1 |
| sem F08 (sensibilidade) | avaliador primário | binária: semântica correta, só casos completos (sem ND na revisão nem no avaliador) | 161 | ND | 1 | 92 | 0 | 0 | 69 | 1 | 1 | 1 | 1 | 1 |
| sem F08 (sensibilidade) | oráculo | 6 classes | 173 | 0.9306 | 0.8923 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| sem F08 (sensibilidade) | oráculo | 3 classes (correta/incorreta/ND) | 173 | 0.9306 | 0.8681 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| sem F08 (sensibilidade) | oráculo | binária: semantica_correta (ND = não correta) | 173 | ND | 0.93 | 92 | 0 | 6 | 75 | 0.9653 | 1 | 0.9388 | 1 | 0.9684 |
| sem F08 (sensibilidade) | oráculo | binária: sucesso_estrito | 173 | ND | 1 | 71 | 0 | 0 | 102 | 1 | 1 | 1 | 1 | 1 |
| sem F08 (sensibilidade) | oráculo | binária: sucesso_normalizado | 173 | ND | 1 | 92 | 0 | 0 | 81 | 1 | 1 | 1 | 1 | 1 |
| sem F08 (sensibilidade) | oráculo | binária: semântica correta, só casos completos (sem ND na revisão nem no avaliador) | 161 | ND | 1 | 92 | 0 | 0 | 69 | 1 | 1 | 1 | 1 | 1 |
| 346 selecionados por divergência | avaliador primário | 6 classes | 346 | 0 | 0 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| 346 selecionados por divergência | avaliador primário | 3 classes (correta/incorreta/ND) | 346 | 0 | 0 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| 346 selecionados por divergência | avaliador primário | binária: semantica_correta (ND = não correta) | 346 | ND | 0 | 0 | 0 | 27 | 319 | 0.922 | ND | 0 | 1 | ND |
| 346 selecionados por divergência | avaliador primário | binária: sucesso_estrito | 346 | ND | ND | 0 | 0 | 0 | 346 | 1 | ND | ND | 1 | ND |
| 346 selecionados por divergência | avaliador primário | binária: sucesso_normalizado | 346 | ND | ND | 0 | 0 | 0 | 346 | 1 | ND | ND | 1 | ND |
| 346 selecionados por divergência | avaliador primário | binária: semântica correta, só casos completos (sem ND na revisão nem no avaliador) | 0 | ND | ND | 0 | 0 | 0 | 0 | ND | ND | ND | ND | ND |
| 346 selecionados por divergência | oráculo | 6 classes | 346 | 1 | 1 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| 346 selecionados por divergência | oráculo | 3 classes (correta/incorreta/ND) | 346 | 1 | 1 | ND | ND | ND | ND | ND | ND | ND | ND | ND |
| 346 selecionados por divergência | oráculo | binária: semantica_correta (ND = não correta) | 346 | ND | 1 | 27 | 0 | 0 | 319 | 1 | 1 | 1 | 1 | 1 |
| 346 selecionados por divergência | oráculo | binária: sucesso_estrito | 346 | ND | ND | 0 | 0 | 0 | 346 | 1 | ND | ND | 1 | ND |
| 346 selecionados por divergência | oráculo | binária: sucesso_normalizado | 346 | ND | ND | 0 | 0 | 0 | 346 | 1 | ND | ND | 1 | ND |
| 346 selecionados por divergência | oráculo | binária: semântica correta, só casos completos (sem ND na revisão nem no avaliador) | 346 | ND | 1 | 27 | 0 | 0 | 319 | 1 | 1 | 1 | 1 | 1 |

Recortes adicionais (só F08; fora dos 346) em `analysis/comparacao_avaliadores.csv`.

**Leitura.** O avaliador primário discorda da revisão em 369 itens (3 classes), dos quais 369 são respostas que ele deixou como ND por formato e a revisão julgou correta ou incorreta; o oráculo discorda em 23 (23 do mesmo tipo). Nenhum dos dois deu sucesso (estrito ou normalizado) a algo que a revisão não considera sucesso, nem negou sucesso a algo que ela considera (0 divergências nesses desfechos): a discordância está na semântica de saídas não conformes, que o protocolo congelado do avaliador primário deixa indeterminada por desenho (regra mais estreita para F08, declarada antes da geração: nota das formas aceitas em `manifest/contract_audit.csv` da campanha 02-B e divergência declarada nos fixtures, `step02b.fixtures`). Nos 346 itens escolhidos por divergência entre os avaliadores, a revisão concorda com o oráculo em 346. Isso é compatível com o oráculo estar certo nesses casos, mas também com uma revisão que siga a mesma lógica aritmética; sem a procedência, a independência entre revisão e oráculo não pode ser afirmada.

**Natureza das inferências.** Os IC, o McNemar e o teste do analisador abaixo são **descritivos da amostra revisada**: ela foi montada para conter divergências (346 de 555), então nenhum deles estima a acurácia dos avaliadores na campanha, e o McNemar no recorte completo é em parte circular (as discordâncias foram selecionadas). A concordância do "sucesso normalizado" também é em parte circular: a classe da revisão usa o oráculo para decidir se a retirada da cerca torna a saída conforme (`PROTOCOL_02BH.md` §2); a revisão valida diretamente só a semântica e o "formato conforme = sim".

**Bootstrap de instâncias** (IC 95 % percentil; B = 2000; as trajetórias pareadas do teto ficam na instância; descritivo):

| metrica | quem | estimativa | ic_lo | ic_hi | B_valid | instancias | B | semente | recorte |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| concordância 3 classes | avaliador primário | 0.3351 | 0.2158 | 0.5693 | 2000 | 71 | 2000 | 20261231 | todos |
| concordância 3 classes | oráculo | 0.9586 | 0.9273 | 0.9769 | 2000 | 71 | 2000 | 20261231 | todos |
| concordância 3 classes | primário − oráculo | -0.6234 | -0.7567 | -0.3636 | 2000 | 71 | 2000 | 20261231 | todos |
| kappa 3 classes | avaliador primário | 0.2081 | 0.1173 | 0.4138 | 2000 | 71 | 2000 | 20261231 | todos |
| kappa 3 classes | oráculo | 0.9037 | 0.8548 | 0.9411 | 2000 | 71 | 2000 | 20261231 | todos |
| kappa 3 classes | primário − oráculo | -0.6956 | -0.8004 | -0.4594 | 2000 | 71 | 2000 | 20261231 | todos |
| acurácia binária semântica correta (ND = não correta) | avaliador primário | 0.9351 | 0.9048 | 0.9709 | 2000 | 71 | 2000 | 20261231 | todos |
| acurácia binária semântica correta (ND = não correta) | oráculo | 0.9838 | 0.9683 | 0.9935 | 2000 | 71 | 2000 | 20261231 | todos |
| acurácia binária semântica correta (ND = não correta) | primário − oráculo | -0.0486 | -0.0796 | -0.0142 | 2000 | 71 | 2000 | 20261231 | todos |
| concordância 3 classes | avaliador primário | 0.9306 | 0.8889 | 0.9651 | 2000 | 62 | 2000 | 20261231 | sem F08 |
| concordância 3 classes | oráculo | 0.9306 | 0.8889 | 0.9651 | 2000 | 62 | 2000 | 20261231 | sem F08 |
| concordância 3 classes | primário − oráculo | 0 | 0 | 0 | 2000 | 62 | 2000 | 20261231 | sem F08 |
| kappa 3 classes | avaliador primário | 0.8681 | 0.7954 | 0.9302 | 2000 | 62 | 2000 | 20261231 | sem F08 |
| kappa 3 classes | oráculo | 0.8681 | 0.7954 | 0.9302 | 2000 | 62 | 2000 | 20261231 | sem F08 |
| kappa 3 classes | primário − oráculo | 0 | 0 | 0 | 2000 | 62 | 2000 | 20261231 | sem F08 |
| acurácia binária semântica correta (ND = não correta) | avaliador primário | 0.9653 | 0.9371 | 0.9886 | 2000 | 62 | 2000 | 20261231 | sem F08 |
| acurácia binária semântica correta (ND = não correta) | oráculo | 0.9653 | 0.9371 | 0.9886 | 2000 | 62 | 2000 | 20261231 | sem F08 |
| acurácia binária semântica correta (ND = não correta) | primário − oráculo | 0 | 0 | 0 | 2000 | 62 | 2000 | 20261231 | sem F08 |

**McNemar exato** (acerto de cada avaliador em relação à revisão; b = só o primário acerta, c = só o oráculo acerta; descritivo):

| recorte | analise | n | primario_certo_oraculo_errado | primario_errado_oraculo_certo | p_exato | aplicavel |
| --- | --- | --- | --- | --- | --- | --- |
| todos | semantica_correta (ND = não correta) | 555 | 0 | 27 | 1.49e-08 | True |
| todos | sucesso_estrito | 555 | 0 | 0 | ND | False |
| todos | sucesso_normalizado | 555 | 0 | 0 | ND | False |
| todos | 3 classes | 555 | 0 | 346 | 1.40e-104 | True |
| sem F08 | semantica_correta (ND = não correta) | 173 | 0 | 0 | ND | False |
| sem F08 | sucesso_estrito | 173 | 0 | 0 | ND | False |
| sem F08 | sucesso_normalizado | 173 | 0 | 0 | ND | False |
| sem F08 | 3 classes | 173 | 0 | 0 | ND | False |

**Analisador estatístico obrigatório** (`analise_estatistica.py`, modo `grupos`, uso `explicacao`; acurácia em 3 classes por instância, pareada entre os avaliadores, 71 instâncias): veredito COM RESSALVAS; teste Wilcoxon pareado; p = 0.007685794055213263; efeito δ de Cliff = 0,07; achados: AVISO VARIANCIAS_DIFERENTES: variâncias diferentes entre grupos (Levene); código de saída 0. Nenhuma decisão do projeto depende desse teste. O δ de Cliff pequeno com p baixo reflete muitos empates (instâncias com acerto 1 nos dois avaliadores) e poucas instâncias F08 com diferença grande; o teste é descritivo, pelas razões acima.

## 4. Por família e por estrato

| familia | avaliador | n | revisao_correta | revisao_ND | concordancia_6 | concordancia_3 | kappa_3 | FP_correta | FN_correta |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01C | avaliador primário | 32 | 13 | 0 | 0.9375 | 0.9375 | 0.8797 | 0 | 0 |
| F01C | oráculo | 32 | 13 | 0 | 0.9375 | 0.9375 | 0.8797 | 0 | 0 |
| F04 | avaliador primário | 18 | 13 | 0 | 0.7778 | 0.7778 | 0.5663 | 0 | 2 |
| F04 | oráculo | 18 | 13 | 0 | 0.7778 | 0.7778 | 0.5663 | 0 | 2 |
| F07 | avaliador primário | 15 | 6 | 0 | 1 | 1 | 1 | 0 | 0 |
| F07 | oráculo | 15 | 6 | 0 | 1 | 1 | 1 | 0 | 0 |
| F08 | avaliador primário | 382 | 31 | 20 | 0.0654 | 0.0654 | 0.0048 | 0 | 30 |
| F08 | oráculo | 382 | 31 | 20 | 0.9712 | 0.9712 | 0.888 | 0 | 3 |
| F10 | avaliador primário | 30 | 22 | 0 | 1 | 1 | 1 | 0 | 0 |
| F10 | oráculo | 30 | 22 | 0 | 1 | 1 | 1 | 0 | 0 |
| F12 | avaliador primário | 16 | 9 | 0 | 0.875 | 0.875 | 0.7746 | 0 | 1 |
| F12 | oráculo | 16 | 9 | 0 | 0.875 | 0.875 | 0.7746 | 0 | 1 |
| X01 | avaliador primário | 15 | 8 | 0 | 0.9333 | 0.9333 | 0.875 | 0 | 1 |
| X01 | oráculo | 15 | 8 | 0 | 0.9333 | 0.9333 | 0.875 | 0 | 1 |
| X02 | avaliador primário | 16 | 7 | 0 | 0.9375 | 0.9375 | 0.8797 | 0 | 1 |
| X02 | oráculo | 16 | 7 | 0 | 0.9375 | 0.9375 | 0.8797 | 0 | 1 |
| X03 | avaliador primário | 16 | 6 | 0 | 0.9375 | 0.9375 | 0.873 | 0 | 1 |
| X03 | oráculo | 16 | 6 | 0 | 0.9375 | 0.9375 | 0.873 | 0 | 1 |
| X04 | avaliador primário | 15 | 14 | 0 | 0.9333 | 0.9333 | 0.4828 | 0 | 0 |
| X04 | oráculo | 15 | 14 | 0 | 0.9333 | 0.9333 | 0.4828 | 0 | 0 |

A Figura H2 compara, por família, a concordância em 3 classes do avaliador primário e do oráculo com a revisão; o n de cada família aparece no eixo. As famílias têm números muito diferentes de itens, porque o pacote foi enriquecido em divergências de F08.

<p align="center">Figura H2 - Concordância com a revisão por família</p>

![Concordância com a revisão por família](figures/H2_concordancia_familia.png)

Fonte: elaboração própria a partir da revisão cega e da chave do Passo 02-B (sem nova inferência).

A Figura H3 mostra, por família, os falsos positivos (o avaliador diz "correta" e a revisão não) e os falsos negativos (a revisão diz "correta" e o avaliador não), na análise binária com ND contado como não correta.

<p align="center">Figura H3 - Falsos positivos e falsos negativos por família</p>

![Falsos positivos e falsos negativos por família](figures/H3_falsos_positivos_negativos.png)

Fonte: elaboração própria a partir da revisão cega e da chave do Passo 02-B (sem nova inferência).

Kappa baixo com concordância alta (por exemplo, X04: 14/15 e kappa 0,48) é efeito de prevalência: quase todos os itens da família estão numa classe só.

Por estrato de seleção:

| estrato | avaliador | n | revisao_correta | revisao_ND | concordancia_6 | concordancia_3 | kappa_3 | FP_correta | FN_correta |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01C: amostra das concordâncias (30) | avaliador primário | 30 | 13 | 0 | 1 | 1 | 1 | 0 | 0 |
| F01C: amostra das concordâncias (30) | oráculo | 30 | 13 | 0 | 1 | 1 | 1 | 0 | 0 |
| F04: amostra das concordâncias (15) | avaliador primário | 15 | 11 | 0 | 0.9333 | 0.9333 | 0.837 | 0 | 0 |
| F04: amostra das concordâncias (15) | oráculo | 15 | 11 | 0 | 0.9333 | 0.9333 | 0.837 | 0 | 0 |
| F07: amostra das concordâncias (15) | avaliador primário | 15 | 6 | 0 | 1 | 1 | 1 | 0 | 0 |
| F07: amostra das concordâncias (15) | oráculo | 15 | 6 | 0 | 1 | 1 | 1 | 0 | 0 |
| F08: amostra das concordâncias (30) | avaliador primário | 30 | 3 | 20 | 0.8333 | 0.8333 | 0.5935 | 0 | 2 |
| F08: amostra das concordâncias (30) | oráculo | 30 | 3 | 20 | 0.8333 | 0.8333 | 0.5935 | 0 | 2 |
| F08: divergência avaliador × oráculo (todas, inclui trajetórias pareadas do teto) | avaliador primário | 346 | 27 | 0 | 0 | 0 | 0 | 0 | 27 |
| F08: divergência avaliador × oráculo (todas, inclui trajetórias pareadas do teto) | oráculo | 346 | 27 | 0 | 1 | 1 | 1 | 0 | 0 |
| F10: amostra das concordâncias (30) | avaliador primário | 30 | 22 | 0 | 1 | 1 | 1 | 0 | 0 |
| F10: amostra das concordâncias (30) | oráculo | 30 | 22 | 0 | 1 | 1 | 1 | 0 | 0 |
| F12: amostra das concordâncias (15) | avaliador primário | 15 | 8 | 0 | 0.9333 | 0.9333 | 0.8739 | 0 | 0 |
| F12: amostra das concordâncias (15) | oráculo | 15 | 8 | 0 | 0.9333 | 0.9333 | 0.8739 | 0 | 0 |
| ND por formato: amostra cega do 02-B (nd_sample.csv) | avaliador primário | 14 | 6 | 0 | 0 | 0 | 0 | 0 | 6 |
| ND por formato: amostra cega do 02-B (nd_sample.csv) | oráculo | 14 | 6 | 0 | 0 | 0 | 0 | 0 | 6 |
| X01: amostra das concordâncias (15) | avaliador primário | 15 | 8 | 0 | 0.9333 | 0.9333 | 0.875 | 0 | 1 |
| X01: amostra das concordâncias (15) | oráculo | 15 | 8 | 0 | 0.9333 | 0.9333 | 0.875 | 0 | 1 |
| X02: amostra das concordâncias (15) | avaliador primário | 15 | 6 | 0 | 1 | 1 | 1 | 0 | 0 |
| X02: amostra das concordâncias (15) | oráculo | 15 | 6 | 0 | 1 | 1 | 1 | 0 | 0 |
| X03: amostra das concordâncias (15) | avaliador primário | 15 | 5 | 0 | 1 | 1 | 1 | 0 | 0 |
| X03: amostra das concordâncias (15) | oráculo | 15 | 5 | 0 | 1 | 1 | 1 | 0 | 0 |
| X04: amostra das concordâncias (15) | avaliador primário | 15 | 14 | 0 | 0.9333 | 0.9333 | 0.4828 | 0 | 0 |
| X04: amostra das concordâncias (15) | oráculo | 15 | 14 | 0 | 0.9333 | 0.9333 | 0.4828 | 0 | 0 |

## 5. Auditoria semântica e normalização

Das 58 respostas equivalentes não conformes, 21 são recuperáveis pela regra congelada de normalização (retirada de cerca integral); as demais exigiriam regra nova e **não** são promovidas a sucesso normalizado:

| regra | familia | itens |
| --- | --- | --- |
| recuperável pela regra congelada (cerca integral) | F01C | 1 |
| recuperável pela regra congelada (cerca integral) | F04 | 11 |
| recuperável pela regra congelada (cerca integral) | X02 | 6 |
| recuperável pela regra congelada (cerca integral) | X03 | 1 |
| recuperável pela regra congelada (cerca integral) | X04 | 2 |
| regra nova: LaTeX | F08 | 3 |
| regra nova: cerca com tag não permitida ou cerca não integral | F04 | 2 |
| regra nova: crase inline | X02 | 1 |
| regra nova: equivalência aritmética (não promovida) | F08 | 28 |
| regra nova: estrutura JSON/representação | F12 | 1 |
| regra nova: texto extra / explicação | X01 | 1 |
| regra nova: texto extra / explicação | X03 | 1 |

A Figura H5 resume quantas das 58 respostas equivalentes não conformes cada regra recuperaria; em verde, a regra congelada.

<p align="center">Figura H5 - Potencial de recuperação por normalização</p>

![Potencial de recuperação por normalização](figures/H5_normalizacao.png)

Fonte: elaboração própria a partir da revisão cega do Passo 02-B (sem nova inferência).

## 6. Investigação da F08

As 382 respostas F08 foram analisadas pela árvore sintática (`ast.parse`), sem avaliar código; valores numéricos só pelo avaliador aritmético restrito do oráculo. Categoria principal (prioridade em `PROTOCOL_02BH.md` §5):

| categoria | respostas |
| --- | --- |
| denominador fora da raiz | 123 |
| desvios incorretos (termos ausentes ou entre pares) | 88 |
| erro de cálculo da média | 56 |
| erro de cálculo da variância (divisor) | 40 |
| expressão matematicamente equivalente | 28 |
| truncamento | 20 |
| expressão fora do subconjunto analisável (texto, funções, domínio inválido) | 8 |
| erro de cálculo da variância (soma já calculada errada, divisor correto) | 7 |
| erro de cálculo da variância (aritmético) | 4 |
| erro de precedência (divisão só do último termo) | 4 |
| representação em LaTeX (fora do subconjunto analisável) | 3 |
| outros | 1 |

Categoria × semântica da revisão:

| categoria | ND | correta | incorreta |
| --- | --- | --- | --- |
| denominador fora da raiz | 0 | 0 | 123 |
| desvios incorretos (termos ausentes ou entre pares) | 0 | 0 | 88 |
| erro de cálculo da média | 0 | 0 | 56 |
| erro de cálculo da variância (aritmético) | 0 | 0 | 4 |
| erro de cálculo da variância (divisor) | 0 | 0 | 40 |
| erro de cálculo da variância (soma já calculada errada, divisor correto) | 0 | 0 | 7 |
| erro de precedência (divisão só do último termo) | 0 | 0 | 4 |
| expressão fora do subconjunto analisável (texto, funções, domínio inválido) | 0 | 0 | 8 |
| expressão matematicamente equivalente | 0 | 28 | 0 |
| outros | 0 | 0 | 1 |
| representação em LaTeX (fora do subconjunto analisável) | 0 | 3 | 0 |
| truncamento | 20 | 0 | 0 |

**Prevalência dos indicadores** (acumulam por resposta; a categoria principal acima escolhe um só por prioridade, por isso subestima erros concomitantes, por exemplo média e divisor errados na mesma expressão):

| indicador | respostas |
| --- | --- |
| denominador fora da raiz | 125 |
| erro de precedência | 5 |
| erro de média | 91 |
| desvios incorretos | 104 |
| divisor da variância errado ou ausente | 101 |
| cerca | 125 |
| LaTeX | 22 |
| truncado | 20 |
| forma canônica sqrt(N) com N errado | 4 |

**Valor × procedimento.** 2 respostas com divergência detectada entre valor final e procedimento: valor errado com estrutura não reconhecida pelo detector: 1; valor correto com procedimento fora do padrão (forma alternativa ou compensação): 1. É um limite inferior: em 70 respostas o procedimento não é auditável (ND: LaTeX, fora do subconjunto analisável ou truncadas) ou só em parte (soma já calculada: só o divisor é visível). Fora da F08 as respostas não trazem procedimento (rótulo, número ou lista), e a verificação não se aplica. A revisão julga só o valor final. Lista em `analysis/auditoria_f08.csv`.

Valor correto pela auditoria sintática × semântica correta pela revisão:

| auditoria_valor_correto | False | True |
| --- | --- | --- |
| False | 351 | 3 |
| True | 0 | 28 |

**Dependência.** A auditoria F08 extrai os parâmetros com `oracle_02b.extract` e avalia o valor com o mesmo avaliador aritmético restrito do oráculo (`oracle_02b._arith`); o alvo √V é recalculado à parte. Por isso a concordância entre auditoria, oráculo e revisão não é evidência independente sobre o oráculo. Como verificação parcial, um segundo avaliador escrito à parte (aritmética racional exata com `fractions`, `step02bh.value_exact`) reproduz o valor em 351 de 351 expressões analisáveis (0 fora do seu subconjunto).

A Figura H4 mostra a distribuição das 382 respostas F08 pela categoria principal de erro.

<p align="center">Figura H4 - Categorias de erro nas respostas F08</p>

![Categorias de erro nas respostas F08](figures/H4_f08_categorias.png)

Fonte: elaboração própria a partir das respostas F08 do Passo 02-B (sem nova inferência).

**Classificações automáticas originais.** Em F08, a classe semântica (3 classes) do avaliador primário coincide com a da revisão em 25/382 respostas e a do oráculo em 371/382. O avaliador primário deixou 357 respostas F08 como ND por formato; a revisão as julgou: incorreta 327, correta 30. O oráculo deixou 11 como ND por formato (incorreta 8, correta 3 pela revisão). No sucesso estrito, que é o desfecho usado nas conclusões, o avaliador primário diverge da revisão em 0 respostas F08 e o oráculo em 0.

## 7. Impacto científico (sensibilidade)

As classes da revisão substituem as do avaliador primário só nos 409 registros revisados dos blocos primários (nenhuma extrapolação). Mudanças de rótulo por família:

| familia | revisados | estrito_ganho | estrito_perda | norm_ganho | norm_perda |
| --- | --- | --- | --- | --- | --- |
| F01C | 32 | 0 | 0 | 0 | 0 |
| F04 | 18 | 0 | 0 | 0 | 0 |
| F07 | 15 | 0 | 0 | 0 | 0 |
| F08 | 236 | 0 | 0 | 0 | 0 |
| F10 | 30 | 0 | 0 | 0 | 0 |
| F12 | 16 | 0 | 0 | 0 | 0 |
| X01 | 15 | 0 | 0 | 0 | 0 |
| X02 | 16 | 0 | 0 | 0 | 0 |
| X03 | 16 | 0 | 0 | 0 | 0 |
| X04 | 15 | 0 | 0 | 0 | 0 |

Bloco de teto (fora do primário; só conferência):

| bloco | revisados | estrito_diverge | normalizado_diverge |
| --- | --- | --- | --- |
| cap (trajetórias pareadas; fora do primário) | 146 | 0 | 0 |

Taxas de sucesso:

| grupo | versao | n | sucesso_estrito | sucesso_normalizado |
| --- | --- | --- | --- | --- |
| dev | original | 2160 | 0.3694 | 0.5065 |
| dev | corrigido (só revisados) | 2160 | 0.3694 | 0.5065 |
| test | original | 960 | 0.401 | 0.4896 |
| test | corrigido (só revisados) | 960 | 0.401 | 0.4896 |

Contrastes fatoriais (sucesso estrito e normalizado, p.p.):

| grupo | metrica | termo | efeito_original | ic_original | efeito_corrigido | ic_corrigido | excl_zero_original | excl_zero_corrigido | mesmo_sinal |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dev | success_pp | S | -2.778 | [-8.981; 3.799] | -2.778 | [-8.981; 3.799] | False | False | True |
| dev | success_pp | C | -2.222 | [-5.278; 0.648] | -2.222 | [-5.278; 0.648] | False | False | True |
| dev | success_pp | T | -6.852 | [-11.391; -2.130] | -6.852 | [-11.391; -2.130] | True | True | True |
| dev | success_pp | SC | 2.593 | [0.093; 5.000] | 2.593 | [0.093; 5.000] | True | True | True |
| dev | success_pp | ST | -0.556 | [-3.519; 2.500] | -0.556 | [-3.519; 2.500] | False | False | True |
| dev | success_pp | CT | 1.111 | [-1.204; 3.426] | 1.111 | [-1.204; 3.426] | False | False | True |
| dev | success_pp | SCT | 1.481 | [-1.389; 4.444] | 1.481 | [-1.389; 4.444] | False | False | True |
| dev | normalized_success_pp | S | -4.63 | [-10.928; 2.039] | -4.63 | [-10.928; 2.039] | False | False | True |
| dev | normalized_success_pp | C | -1.296 | [-4.259; 1.852] | -1.296 | [-4.259; 1.852] | False | False | True |
| dev | normalized_success_pp | T | -7.222 | [-12.222; -2.407] | -7.222 | [-12.222; -2.407] | True | True | True |
| dev | normalized_success_pp | SC | 2.778 | [-0.278; 5.556] | 2.778 | [-0.278; 5.556] | False | False | True |
| dev | normalized_success_pp | ST | -0.556 | [-3.796; 2.778] | -0.556 | [-3.796; 2.778] | False | False | True |
| dev | normalized_success_pp | CT | 2.778 | [0.185; 5.370] | 2.778 | [0.185; 5.370] | True | True | True |
| dev | normalized_success_pp | SCT | 2.407 | [-0.556; 5.556] | 2.407 | [-0.556; 5.556] | False | False | True |
| test | success_pp | S | 1.042 | [-5.208; 7.500] | 1.042 | [-5.208; 7.500] | False | False | True |
| test | success_pp | C | -2.292 | [-6.250; 1.250] | -2.292 | [-6.250; 1.250] | False | False | True |
| test | success_pp | T | -11.875 | [-17.500; -6.250] | -11.875 | [-17.500; -6.250] | True | True | True |
| test | success_pp | SC | 2.708 | [-1.042; 6.250] | 2.708 | [-1.042; 6.250] | False | False | True |
| test | success_pp | ST | 2.292 | [-1.047; 5.625] | 2.292 | [-1.047; 5.625] | False | False | True |
| test | success_pp | CT | 2.292 | [-1.875; 6.458] | 2.292 | [-1.875; 6.458] | False | False | True |
| test | success_pp | SCT | 2.292 | [-1.042; 6.042] | 2.292 | [-1.042; 6.042] | False | False | True |
| test | normalized_success_pp | S | 3.75 | [-3.750; 11.250] | 3.75 | [-3.750; 11.250] | False | False | True |
| test | normalized_success_pp | C | -0.417 | [-4.167; 2.917] | -0.417 | [-4.167; 2.917] | False | False | True |
| test | normalized_success_pp | T | -10.833 | [-17.083; -4.375] | -10.833 | [-17.083; -4.375] | True | True | True |
| test | normalized_success_pp | SC | 3.75 | [-0.000; 7.292] | 3.75 | [-0.000; 7.292] | False | False | True |
| test | normalized_success_pp | ST | 3.333 | [-0.833; 7.083] | 3.333 | [-0.833; 7.083] | False | False | True |
| test | normalized_success_pp | CT | 2.5 | [-1.255; 6.458] | 2.5 | [-1.255; 6.458] | False | False | True |
| test | normalized_success_pp | SCT | 3.333 | [-0.208; 6.875] | 3.333 | [-0.208; 6.875] | False | False | True |

Veredito preditivo do 02-B (A, B e C):

| scheme | response | Brier_A_original | Brier_A_corrigido | Brier_B_original | Brier_B_corrigido | Brier_C_original | Brier_C_corrigido | AUC_C_original | AUC_C_corrigido | pre_geracao_util_original | pre_geracao_util_corrigido |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CV agrupada por instância (5) | normalized_success | 0.2508 | 0.2508 | 0.2483 | 0.2483 | 0.1942 | 0.1942 | 0.7719 | 0.7719 | True | True |
| CV agrupada por instância (5) | success | 0.2336 | 0.2336 | 0.2359 | 0.2359 | 0.2185 | 0.2185 | 0.6491 | 0.6491 | True | True |
| LOFO (família retida) | normalized_success | 0.2826 | 0.2826 | 0.2967 | 0.2967 | 0.2307 | 0.2307 | 0.6958 | 0.6958 | True | True |
| LOFO (família retida) | success | 0.2697 | 0.2697 | 0.281 | 0.281 | 0.3733 | 0.3733 | 0.3066 | 0.3066 | False | False |
| TESTE externo (famílias novas) | normalized_success | 0.2502 | 0.2502 | 0.268 | 0.268 | 0.3 | 0.3 | 0.5079 | 0.5079 | False | False |
| TESTE externo (famílias novas) | success | 0.2412 | 0.2412 | 0.2419 | 0.2419 | 0.2452 | 0.2452 | 0.5428 | 0.5428 | False | False |

**Conclusão sobre o impacto.** nos 409 registros revisados dos blocos primários, a revisão muda o sucesso estrito em 0 itens para sucesso e 0 para não sucesso, e o sucesso normalizado em 0 e 0; no bloco de teto, fora do primário, diverge em 0 (estrito) e 0 (normalizado) de 146. Contrastes fatoriais cuja conclusão (IC exclui zero ou sinal) muda: 0 de 28; vereditos preditivos de C que mudam: 0 de 6. Como as discordâncias da revisão com os avaliadores estão só na semântica de saídas que eles deixaram como ND por formato, que não entram nos desfechos de sucesso, o recálculo sai idêntico quase por construção. As conclusões sobre sucesso, efeitos fatoriais e valor preditivo **não são refutadas no subconjunto revisado**, e o resultado negativo de Mahalanobis não precisa ser reconsiderado; isso não valida a campanha, porque os registros não revisados não foram examinados.

## 8. Estado do C05 e limitações

**C05: PARCIALMENTE CUMPRIDO.** A revisão está completa (555/555 itens classificados, integridade conferida, chave aberta só depois do congelamento) e foi auditada aqui, mas a procedência (revisor humano independente, método, assistência de IA) não foi confirmada pelo responsável. C05 passa a CUMPRIDO só com essa confirmação registrada por escrito, ou com a aceitação explícita da pendência em `decisions/02B.md`. C13 não foi alterado.

**Desvio D55 (depois de ver os resultados da tentativa 1).** O detector de procedimento da F08 marcava como erro estrutural formas válidas: sem divisor quando n − 1 = 1, a fórmula (x₁ − x₂)²/2 para n = 2 e somas de quadrados já calculadas (não auditáveis). Na tentativa 2, a regra de "soma já calculada" ficou larga demais e capturou quadrados de valores sem subtrair a média, que são desvios incorretos; foi restringida a numerador formado por uma única constante. Depois da revisão adversarial (emenda 2): o divisor visível de somas já calculadas com valor errado passou a ser auditado; "representação" foi separada de "fora do subconjunto analisável"; a divisão fora da raiz passou a ser reconhecida também com termo extra (ex.: `sqrt(...)/2 - 1`); os rótulos de regra nova da normalização foram refinados (tag de cerca não permitida, crase inline, texto antes da resposta); e foi acrescentado um segundo avaliador numérico independente. Todas as correções foram feitas antes da exportação, com testes novos (`FROZEN_02BH_amend1.json`, `FROZEN_02BH_amend2.json`). Mudaram os indicadores do detector (desvios, divisor, forma alternativa, erro estrutural), as categorias da F08, a coluna valor × procedimento e os rótulos de regra da normalização; o §5 do `PROTOCOL_02BH.md` fica superado nesses pontos pelas emendas. Classes, métricas, comparações com os avaliadores e impacto não dependem do detector. As saídas das tentativas 1 e 2 estão em `attempts/`.

- A amostra é enriquecida por divergências e por escolha de famílias; nenhuma taxa estima a campanha.
- A procedência da revisão não foi confirmada; se a revisão teve assistência de IA, ela não é independente do mesmo tipo de erro dos avaliadores automáticos.
- A auditoria sintática da F08 reconhece só as formas previstas; o que ela não reconhece fica em "outros" ou "representação".
- A substituição de rótulos vale só para os registros revisados; não foi aplicada à campanha.

## 9. Arquivos

| arquivo | bytes | SHA-256 |
| --- | --- | --- |
| analysis/analisador_estatistico.csv | 214 | 4f6ee1ae6dd972abd1049d7535a7ef84d17f70dc450e270407e77391bbc81a37 |
| analysis/auditoria_f08.csv | 194171 | ae9698f754c92f1a4785f75d7ac3ae51dacd086584dd53b34f2e3822944471db |
| analysis/auditoria_normalizacao.csv | 19269 | fa4e1596e2bca5cf837fcfe00b04ec560df91231d7d50fc9dd062b428efd9f39 |
| analysis/bootstrap_instancias.csv | 2436 | 8c2633ef65add29e5d964bf3a5f4240636943c9a2c24ba7114c2285d1faf1780 |
| analysis/comparacao_avaliadores.csv | 7719 | e5716e8e50d71c34267a9c28f16ebca974c3d425922b372bee3e91928685fed9 |
| analysis/conferencia_totais.csv | 515 | a6a771e77669059b1139a33c0607b6aa6ab797e590a39cfa321dd0962ba98d50 |
| analysis/divergencias_revisao_cega.csv | 138897 | 080bde06199c8025a33b582eb456986b3ad8035ce3bb87dd7273bd31180bb028 |
| analysis/figure_checks.csv | 117 | 4dc9bc09234b6b6cf3b0bff3b98e1ff02dcd8ffbc513ea51d2705e9113a743c3 |
| analysis/impacto_factorial.csv | 3186 | ac249200709f74f4491d70a80ad3b7d4039a138f24e6abca22df8e21b2b62393 |
| analysis/impacto_flips.csv | 242 | f8afc885cb0b475e9602fd07e115baca59760817e3e16868d3748068ad2f9674 |
| analysis/impacto_flips_cap.csv | 111 | f47dce6fd54333a0110de5d5be4a48ca9836a868e8f35efe7c5bb529620f9138 |
| analysis/impacto_pred.csv | 1460 | 513cd94f64b8d4fbd6bfd274223b94b37aa0b9e8a34798d3f93d0322169f3381 |
| analysis/impacto_rates.csv | 321 | 5b064dd413e75e6db5ff161e479501462576560a1382516262dfc650a25e0b78 |
| analysis/integrity_checks.csv | 2211 | 72bb0352cfc55dd578c2815e97584442a54490e769b15f0126a6816a346d0c1a |
| analysis/matriz_confusao_avaliador_primario_3classes.csv | 79 | 901761a6f678d0de3423ad485c965cf0e869129bc8e94eb76309f980ad86af1f |
| analysis/matriz_confusao_avaliador_primario_6classes.csv | 359 | ddbdbf2b2d8ab8a9eb90a87b56aaf5cb92c7781bde7b4142f24522955d6d346b |
| analysis/matriz_confusao_oraculo_3classes.csv | 79 | 22e1ef86c21017cc8c7187b4f89efa59f4d13e8961cfbce16aae114d8602733b |
| analysis/matriz_confusao_oraculo_6classes.csv | 359 | 5b5ed3a4a3a8abff9ea31ca2d6863eb90d5c6f5a199bd65c68cd789ce7888189 |
| analysis/mcnemar.csv | 504 | 62b11e03e3c601d0b84f7f0d91a6705be0d54d9823d2c82dff110ebb0fd1e4e5 |
| analysis/metricas_por_estrato.csv | 2518 | b936ae25d1a95609848b437c04d58118301400cb94c6088b8c74248c2d95fb9a |
| analysis/metricas_por_familia.csv | 1495 | 3275b305a2876476c8f731567b7eb74e6f577f3b0e6e302f2dbc8a625ff5b76b |
| analysis/revisao_juncao_chave.csv | 175332 | b47650b1d5cd98586413485989ead099cfcd01b314eec1b214c240265dd7f2f1 |
| analysis/runtime.csv | 49 | 5f10c2f9c9b4c92a711c2aa09f9dca964cda455d35e5aba27f26567200144335 |
| analysis/stats/in_concordancia_instancia.csv | 3180 | 0061ee7225865a049975f00e267f0989edaf68c8fb86f95c7328b1322559f11e |
| analysis/stats/passo02bh_primario_vs_oraculo.json | 1010 | 475f780b0e822b01c4b5e48ded81406405b60ad49144c0a7644e5e54fa9a0566 |
| analysis/stats/passo02bh_primario_vs_oraculo.md | 1283 | 0a6c157a0185997132c009f28d2c6951d7add547afc8b520cb32e5c1c8be901d |
| attempts/attempt1/auditoria_f08.csv | 184600 | c0481cf21c7a0e059605cbd0464ef1e16f24826094df32844c62f987ce129d7d |
| attempts/attempt1/auditoria_normalizacao.csv | 19252 | 838a2453071e72cbd3276288dafde8814ba4e0e6994763f1dae76c6b1d45ff40 |
| attempts/attempt1/STATUS.json | 256 | 6cb7b8354ab5f692f92ef4ad0e6bab5fcafe66f4bf4ef90e317558dbc1bee865 |
| attempts/attempt2/auditoria_f08.csv | 188026 | d8541021924a66e3114745f2f8e909db2f1e296c5b860339831d0a6d4a30fa89 |
| attempts/attempt2/auditoria_normalizacao.csv | 19252 | 838a2453071e72cbd3276288dafde8814ba4e0e6994763f1dae76c6b1d45ff40 |
| attempts/attempt2/STATUS.json | 256 | 1c0dcd8c4c14aca92bdffc5c5f7a0cf1658cf4f01c79162073d57a7e897d9335 |
| attempts/attempt3_prereview/auditoria_f08.csv | 187169 | 61f03c7a2e26b8da89c0aaf9dd06b43899a5dbf66a70ebb95ae2d97c4cd4aefc |
| attempts/attempt3_prereview/auditoria_normalizacao.csv | 19252 | 838a2453071e72cbd3276288dafde8814ba4e0e6994763f1dae76c6b1d45ff40 |
| attempts/attempt3_prereview/STATUS.json | 256 | bb6aab811726a1a896dae4e1262c0a7bfe7e310180ba750648dcf1bb6f2fc897 |
| entradas/CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv | 106515 | ca90e80b41da6cbb9f175c507cfe968212615b1255eacf8b60d771690baa79b1 |
| entradas/REVISAO_CEGA_02B.csv | 72269 | 16952ffb99204d46efeab0a49f92bebedbb3b82dddede6765bc742e65fb30cfa |
| entradas/REVISAO_CEGA_02B_CORRIGIDO.csv | 105473 | 4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10 |
| figures/H1_matrizes_confusao.png | 94739 | 43b8a45447d6866f5e9f990a6131ef05a8c353cbac408982962db02466d5b3d5 |
| figures/H1_matrizes_confusao.svg | 69376 | f5586799c55f2ce3792403d7b114fa56e810f948a195ddb0106f1b1043e81a3c |
| figures/H2_concordancia_familia.png | 41816 | 0ccf50a552142c7d2ed42214bbd2d952000cf9c985af98708bdd3ea90ae6ae9f |
| figures/H2_concordancia_familia.svg | 47350 | 1ff6ca9df4a6fffce5eef4185ea77c2f88d6218ccf11dfd54bb5cdbd6dc7490c |
| figures/H3_falsos_positivos_negativos.png | 44657 | 2023e22f091433b3a4da3158ae389f8d90e514322fd2eda8fd912a500af85dbd |
| figures/H3_falsos_positivos_negativos.svg | 63076 | 1bea18e89a5d4131bde7cb8fb5cf4b0f7b2c1f97dc84d5c5d5736b228e7846ac |
| figures/H4_f08_categorias.png | 76655 | dcd98f66a4f6c2b59e6894e4c2655882010cf4389431925b99df3e02e401f7f4 |
| figures/H4_f08_categorias.svg | 81183 | 0a80acabd3aa4e84814e700fa5b5200f0667714875c701f2e6604c40efa34ea9 |
| figures/H5_normalizacao.png | 52552 | 8875c31f1c97c7e047c93f8c7cbe16b91c44c7f53c5856c477a9986ebc86e8ce |
| figures/H5_normalizacao.svg | 56809 | 326e3de0bc92df9d9204d4532a36594fa4a1f96a66f4e0c8a253c44e8d80cb18 |
| MORSM_AI_PASSO_02BH_REPORT_FOR_REVIEW.md | 4407 | 68864baf9eb5ba88f2770b83234bcf51e85b918e2e540ba54f4c3b1f72ade30b |
| STATUS.json | 256 | 2b55399b1d33c60d53983cb93ee9b206071afb2cab06005dfa583d87f3a4838a |
