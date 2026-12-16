# MORSM-AI — Adendo de encerramento do Passo 02-B.H (critério C05) e investigação do SHA-256 do REPORT_FOR_REVIEW

Gerado em 2026-12-16T18:42:57Z por `closing_02bh.py` (`02BH-closing-1.0.0`), em CPU, sem inferência. Nenhum arquivo de `runs/02BH_cpu/02bh_v1/` foi alterado; o relatório 02-B.H (SHA-256 `9a543da4d1dbfa50bd82839e69c67a380753d5985067f90e6f5a00a8643a9723`) continua sendo o registro original.

## 1. Declaração do responsável (C05)

Texto recebido nesta sessão, registrado sem alteração em `decisions/02BH_procedencia.md`:

> Como responsável pelo projeto, confirmo que a revisão cega dos 555 registros foi realizada manualmente por uma terceira pessoa independente, sem acesso às classificações dos avaliadores automáticos e sem participação no desenvolvimento desses avaliadores.
>
> Autorizo o encerramento do critério C05.

É uma **declaração do responsável**, não uma verificação do software. Não foram fornecidos nome, identificador pseudonimizado, data da revisão nem evidência adicional, e nada disso foi inventado. Ficam registradas as limitações: um único revisor (sem concordância entre revisores), amostra enriquecida por divergências (não representativa da campanha) e dependência parcial do oráculo na classe "sucesso apenas normalizado", derivada pela regra congelada de normalização aplicada com o oráculo.

## 2. Conferências do software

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
| contagem esperada: total | 555 | 555 | True |
| contagem esperada: formato sim | 133 | 133 | True |
| contagem esperada: formato não | 402 | 402 | True |
| contagem esperada: formato ND | 20 | 20 | True |
| contagem esperada: semântica correta | 129 | 129 | True |
| contagem esperada: semântica incorreta | 406 | 406 | True |
| contagem esperada: semântica ND | 20 | 20 | True |
| contagem esperada: equivalentes não conformes | 58 | 58 | True |
| contagem esperada: correta & conforme | 71 | 71 | True |
| contagem esperada: correta & não conforme | 58 | 58 | True |
| contagem esperada: incorreta & conforme | 62 | 62 | True |
| contagem esperada: incorreta & não conforme | 344 | 344 | True |
| contagem esperada: F08 total | 382 | 382 | True |
| contagem esperada: F08 correta | 31 | 31 | True |
| contagem esperada: F08 incorreta | 331 | 331 | True |
| contagem esperada: F08 ND | 20 | 20 | True |
| classe da revisão sucesso_estrito | 71 | 71 | True |
| classe da revisão sucesso_apenas_normalizado | 21 | 21 | True |
| classe da revisão semantica_correta_sem_sucesso | 37 | 37 | True |
| classe da revisão semantica_incorreta | 406 | 406 | True |
| classe da revisão ND_truncamento | 20 | 20 | True |
| nenhuma revisão em ND_formato_nao_conforme | 0 | 0 | True |
| cópia preservada em 02bh_v1/entradas idêntica: REVISAO_CEGA_02B.csv | 16952ffb99204d46efeab0a49f92bebedbb3b82dddede6765bc742e65fb30cfa | 16952ffb99204d46efeab0a49f92bebedbb3b82dddede6765bc742e65fb30cfa | True |
| cópia preservada em 02bh_v1/entradas idêntica: REVISAO_CEGA_02B_CORRIGIDO.csv | 4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10 | 4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10 | True |
| cópia preservada em 02bh_v1/entradas idêntica: CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv | ca90e80b41da6cbb9f175c507cfe968212615b1255eacf8b60d771690baa79b1 | ca90e80b41da6cbb9f175c507cfe968212615b1255eacf8b60d771690baa79b1 | True |
| hashes dos dois CSVs registrados em decisions/02BH.md antes da abertura da chave | True | True | True |
| 02-B.H COMPUTACIONAL_COMPLETO e SHA do relatório = STATUS.json | COMPUTACIONAL_COMPLETO; 9a543da4d1dbfa50bd82839e69c67a380753d5985067f90e6f5a00a8643a9723 | COMPUTACIONAL_COMPLETO; 9a543da4d1dbfa50bd82839e69c67a380753d5985067f90e6f5a00a8643a9723 | True |
| declaração do responsável registrada (decisions/02BH_procedencia.md) com o marcador e os hashes dos CSVs e do relatório | True | True | True |

Classes da revisão (regra congelada): semantica_incorreta 406, sucesso_estrito 71, semantica_correta_sem_sucesso 37, sucesso_apenas_normalizado 21, ND_truncamento 20. Essas contagens são verificações da amostra, não metas para a campanha nova.

**C05: CUMPRIDO** (47/47 conferências), com base na declaração do responsável e nas conferências acima.

## 3. Divergência de SHA-256 do REPORT_FOR_REVIEW do 02-B.H

Hashes completos observados em cada cópia:

| origem | sha256 | bytes | nota |
| --- | --- | --- | --- |
| inventário §9 do RELATORIO_FINAL do 02-B.H (escrito antes do REPORT_FOR_REVIEW final) | 68864baf9eb5ba88f2770b83234bcf51e85b918e2e540ba54f4c3b1f72ade30b | 4407 | valor citado pelo avaliador como "manifesto 68864baf…" |
| runs/02BH_cpu/02bh_v1 (cópia exportada) | 8b744820f2e1ff7b2dbdf1c1043bd288af38983665612498cc1f05fd2e125558 | 4407 | arquivo atual |
| EXPORT_MANIFEST_02BH.json (manifesto da exportação, SHA conferido na cópia) | 8b744820f2e1ff7b2dbdf1c1043bd288af38983665612498cc1f05fd2e125558 | ND |  |
| pasta de trabalho local (origem da exportação) | 8b744820f2e1ff7b2dbdf1c1043bd288af38983665612498cc1f05fd2e125558 | 4407 | mtime UTC 2026-12-16T18:02:50.372770786+00:00 |
| MORSM_AI_PASSO_02BH_EVIDENCIAS.zip | 8b744820f2e1ff7b2dbdf1c1043bd288af38983665612498cc1f05fd2e125558 | 4407 |  |
| git HEAD (commit 4528027) | 8b744820f2e1ff7b2dbdf1c1043bd288af38983665612498cc1f05fd2e125558 | ND |  |
| pasta de trabalho, tentativa preservada attempt1 | 6269597189ab0009b4928232c5b38f89b52134a9a08d097c99c35c7a400d71cf | 3343 | execução anterior, protocolo/código diferentes |
| pasta de trabalho, tentativa preservada attempt2 | b76378d77c4aaac1dd2f9f0df3abad64b68af3d56c53f267eea24d4a31bea9f2 | 3343 | execução anterior, protocolo/código diferentes |
| pasta de trabalho, tentativa preservada attempt3_prereview | d3e045eee5978c636b63e7203423cbd6788adf02f4dd2f2ec5cd7de43bffca01 | 3415 | execução anterior, protocolo/código diferentes |

Arquivos cujo hash no inventário §9 do relatório difere do arquivo exportado: 2 de 50.

| arquivo | registrado | atual | bytes_registrado | bytes_atual |
| --- | --- | --- | --- | --- |
| MORSM_AI_PASSO_02BH_REPORT_FOR_REVIEW.md | 68864baf9eb5ba88f2770b83234bcf51e85b918e2e540ba54f4c3b1f72ade30b | 8b744820f2e1ff7b2dbdf1c1043bd288af38983665612498cc1f05fd2e125558 | 4407 | 4407 |
| STATUS.json | 2b55399b1d33c60d53983cb93ee9b206071afb2cab06005dfa583d87f3a4838a | 1c01abfd2121033da92d0d94f3a3d955510e062dc37504f9b12f70b7ea90809b | 256 | 256 |

**Evidência sobre a origem.**

- O `logs/console.log` da pasta de trabalho registra 2 execuções completas do 02-B.H no mesmo diretório: 2026-12-16T18:02:18Z (COMPUTACIONAL_COMPLETO, ZIP 52 arquivos); 2026-12-16T18:02:50Z (COMPUTACIONAL_COMPLETO, ZIP 64 arquivos).
- Em `step02bh_report.py`, o inventário do relatório é calculado na linha 242, e o REPORT_FOR_REVIEW só é reescrito depois, pela chamada `review()` da linha 243 (gravação na linha 195); o `STATUS.json` é gravado na linha 244, também depois. O inventário exclui só o próprio relatório; ele lê o REPORT_FOR_REVIEW e o STATUS.json que já estiverem na pasta.
- Os arquivos divergentes no inventário são exatamente os dois gravados depois dele (REPORT_FOR_REVIEW e STATUS.json): sim. Os dois têm o mesmo tamanho nas duas versões, como esperado se só um SHA-256 e um carimbo UTC embutidos mudaram; isso é compatível com a explicação, não a prova.
- O REPORT_FOR_REVIEW atual contém o SHA-256 do relatório final (sim); o valor registrado no inventário tem o mesmo tamanho em bytes do arquivo atual (sim).

**Conclusão.** A explicação compatível com essas evidências é que o inventário da segunda execução leu o REPORT_FOR_REVIEW deixado pela primeira (que citava o SHA-256 do relatório da primeira execução, 64 caracteres, mesmo tamanho), e em seguida `review()` o substituiu pelo texto que cita o relatório da segunda. **Isso não é verificável byte a byte:** o relatório e o REPORT_FOR_REVIEW da primeira execução não foram preservados (a segunda sobrescreveu a pasta), e a substituição do SHA embutido por cada um dos 74 hashes encontrados nos arquivos da pasta de trabalho não reproduziu o valor registrado; o SHA do relatório da primeira execução não aparece em nenhum arquivo preservado. Não se presume que a diferença seja só editorial: o conteúdo da versão `68864baf…` é desconhecido.

O que é verificável: o arquivo exportado, a cópia na pasta de trabalho, o ZIP de evidências, o `EXPORT_MANIFEST_02BH.json` e o commit `4528027` têm o **mesmo** SHA-256; só o inventário §9 do relatório diverge. Nenhum resultado numérico depende do REPORT_FOR_REVIEW, que é um resumo gerado do relatório.

**Correção da causa.** O defeito de ordem fica registrado; `step02bh_report.py` não foi alterado (código do 02-B.H preservado). Os scripts do 02-C calculam o inventário depois de escrever todos os arquivos e não incluem no manifesto o próprio manifesto.

## 4. Manifesto novo

`MANIFEST_02BH_rev1.json` (`manifest-02BH-rev1`): 57 arquivos de `runs/02BH_cpu/02bh_v1/` com SHA-256 e bytes; escopo e divergência conhecida declarados no próprio arquivo; não inclui a si mesmo. O manifesto e o inventário antigos ficam preservados sem alteração.

## 5. O que este adendo não faz

- Não altera C13: a autorização do 02-C é registrada à parte, em `decisions/02B.md`.
- Não reclassifica nenhum registro histórico nem muda resultados do 02-B, do 02-B.M ou do 02-B.H.
