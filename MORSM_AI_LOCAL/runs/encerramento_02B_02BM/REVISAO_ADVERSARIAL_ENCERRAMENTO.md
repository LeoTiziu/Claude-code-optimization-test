# Revisão adversarial do pacote de encerramento (02-B.M, correções do 02-B, referencial v1.1, gate do 02-C)

Revisor: agente `academic-q1:reviewer2` (contexto novo, somente leitura), em 16/12/2026, sobre os adendos, os relatórios rev1, o referencial v1.1, o gerador do gate e os scripts. O revisor não editou nada. O tratamento abaixo foi feito pelo autor do pacote; esta revisão é um revisor de modelo de linguagem, não revisão humana nem substitui a revisão cega do 02-B (C05).

Resultado do revisor: nenhum achado CRÍTICO que invalide resultados científicos; gate corretamente BLOQUEADO; 7 IMPORTANTES e 7 MENORES.

## Achados

**A1. [IMPORTANTE, FACTUAL]** A afirmação "V_intra mede sobretudo heterogeneidade entre tarefas, não ruído de amostragem" era falsa: V_intra = W + B_I e dentro dele a parcela entre sementes é a maior no agregado (71 % no desenvolvimento, 77 % nas externas); só no tratamento primário concise/plain/T0,3 domina B_I.

**A2. [IMPORTANTE, METODOLÓGICO]** A afirmação direcional "em cobertura semelhante, 1 − p̂ não é superado" sobrevivia nos rev1 e era contradita por parte das curvas (LOFO cobertura ~0,47 e externo).

**A3. [IMPORTANTE, METODOLÓGICO]** "17/17 caem no intervalo de predição" é vacuoso (o intervalo inclui zero em 16 dos 17) e "12 excluem zero" inclui 2 constantes de desenho (restam 10 de 15).

**A4. [IMPORTANTE, METODOLÓGICO]** Lógica do gate podia liberar falsamente: C13 por existência do arquivo, C09 por existência do arquivo, C05 sem caminho para aceitação explícita, C16/C17/C14 com redação que sugeria verificação executada.

**A5. [IMPORTANTE, EDITORIAL]** Condições de aprovação incompletas (faltavam C09, aceitação humana de D46/D48 e da ressalva do run.py, consequências de C05) e "perguntas respondidas" sugerindo decisão humana inexistente; pergunta 3 obsoleta.

**A6. [IMPORTANTE, FACTUAL]** Relatório consolidado desatualizado (contagem de alterações) e fora do projeto (só no diretório de trabalho).

**A7. [IMPORTANTE, METODOLÓGICO]** Linguagem causal e promoção do kNN remanescentes ("o kNN identifica melhor", "é exatamente o tipo de sinal que não transfere", "vem quase toda de diferenças entre famílias", "não de ganho real").

**A8. [MENOR, METODOLÓGICO]** Alcance da "refutação" do M08: vale só para o q90 externo de 1 − p̂; a nova causa era a condição reescrita; o OOF interno não aproximou a cobertura da nominal; "curvas coincidem" era impreciso.

**A9. [MENOR, METODOLÓGICO]** Verificações de integridade com pouco poder de falha (tautológicas ou que aceitam tabela vazia) e auditoria do bootstrap superado com escopo limitado.

**A10. [MENOR, METODOLÓGICO]** Correção do gate de EOS não integrada ao step02b.py; o 02-C só herda se usar a função.

**A11. [MENOR, METODOLÓGICO]** Critério de Brier do truncamento descrito sem a condição Brier(C) < Brier(A); delta_alcancavel não definido.

**A12. [MENOR, METODOLÓGICO]** Classificação do referencial: texto fixo "derivações continuam identidades" em ~45 blocos não conferidos; MAT-04.3 e quadro inconsistentes; MAT-06.2 com rótulo excessivo; quinta etiqueta para o kNN; "integral" com 5 linhas de cabeçalho suprimidas.

**A13. [MENOR, EDITORIAL]** "Fonte:" das figuras com nome de arquivo; tabelas sem "Tabela N", "Nota:" e estilo de três filetes.

**A14. [MENOR, rastreabilidade]** Recomendação técnica do parecer (kNN) apresentada no parágrafo de decisão humana; chave do pacote cego na mesma pasta da folha de revisão.

Lacunas de cobertura dos pareceres apontadas: equivalência textual dos contratos (parecer 02-B §3.3); tabela de intervalos DL (§3.2); pendências anteriores documentadas (§3.5); hashes de C04/C06/C07/C08 no checklist (parecer de encerramento §4); classificação por equação (parecer de encerramento §6).

O revisor conferiu e achou correto: reconciliação F08 (9/36, todas em concise/plain; o "1" era 9/9); M10 (linha a linha); M08 aninhado sem vazamento (e o teste metamórfico existe); 162/162 métricas e predições do adendo 02-B; números do quadro do referencial contra os relatórios e CSVs; ausência de aprovação humana fabricada; gate BLOQUEADO por C05, C09 e C13; escopo do 02-C fiel ao parecer.

## Tratamento dos achados

| id | estado | tratamento |
|---|---|---|
| A1 | CORRIGIDO | Adendo 02-B §4 reescrito (W minoritária na variância total; maioria dentro de V_intra; menor que B_I no tratamento primário); linha do quadro do referencial v1.1 corrigida. |
| A2 | CORRIGIDO | Rev1 (relatório e REPORT_FOR_REVIEW) e adendo de encerramento passam a descrever o cruzamento das curvas, com contagem de pares por esquema (`m08_curve_crossing.csv`); H4 segue "diagnóstico apenas"; linha do referencial corrigida. |
| A3 | CORRIGIDO | Adendo 02-B §2 declara que o intervalo de predição inclui zero em 16 de 17, que a replicação é de sinal, e reporta 10 de 15 estocásticos com intervalo externo excluindo zero; tabela DL dos 17 adicionada (`dl_intervals_17.csv`). |
| A4 | CORRIGIDO | `gate_02c.py`: C13 exige data, hashes, "autoriz" e "escopo" no arquivo; C09 exige tabela de tratamento cobrindo todos os achados; estado "PENDÊNCIA ACEITA PELO RESPONSÁVEL" para C05 só com frase literal em decisions/02B.md; C14, C16 e C17 reescritos como leitura de campo ou de código, não execução. O conteúdo humano continua exigindo leitura humana. |
| A5 | CORRIGIDO | Relatório consolidado §5 com quatro condições (C05, C09, D46/D48/run.py, C13) e consequências de aceitar C05; rev1 separa decisão humana de recomendação técnica e marca a aceitação de D46/D48 como pendente; pergunta 3 anotada como obsoleta. |
| A6 | CORRIGIDO | Contagem agora lida das entradas do registro; relatório, checklist e ZIP regenerados e exportados para `runs/encerramento_02B_02BM/`. |
| A7 | CORRIGIDO | Substituições registradas no REGISTRO_DE_ALTERACOES_rev1 (hipóteses em vez de causas; kNN "teve AUC maior neste conjunto, não promovido"); adendo 02-B e referencial ajustados ("compatível", não "apoiada"). |
| A8 | CORRIGIDO | Texto passa a dizer que a explicação original não se sustenta no q90 externo, que não é explicação causal alternativa, que a cobertura nominal não melhorou e que as curvas diferem só no ponto de corte; MAT-22 ajustado. |
| A9 | PARCIAL | Linhas rotuladas "[registro]", "[pré-condição]" e "[consistência interna]"; marcas conferidas como esperadas = desenhadas e > 0; verificação do bootstrap com tabela vazia agora reprova; gate científico confere também o texto de gate_scientific.csv. Escopo da auditoria do bootstrap superado declarado (relatórios originais e rev1); cópias em entregas/ e ZIPs antigos não são reescritas, por preservação. |
| A10 | DECLARADO | Requisito registrado no adendo 02-B (§5) e no checklist C07: o gate do 02-C deve usar `analysis_core.truncation_expected`; step02b.py permanece congelado. |
| A11 | CORRIGIDO | Adendo 02-B §1 descreve o critério completo (B − 0,01 e C < A) e o papel de delta_alcancavel, com o caso LOFO. |
| A12 | CORRIGIDO | Texto fixo dos blocos futuros trocado por "não conferidas na v1.1"; MAT-04.3 e a linha do quadro como regra de medida; MAT-06.2 com ressalva da revisão pendente; kNN na classe "hipótese testada, exploratória"; cabeçalho declara o que do v1.0 foi substituído. A classificação continua por bloco, não por equação (declarado). |
| A13 | DECLARADO | "Fonte:" das figuras sem nome de arquivo; estilo de três filetes não aplicado nos relatórios técnicos (declarado em Limitações do consolidado). |
| A14 | CORRIGIDO | Decisão humana e recomendação técnica separadas no rev1; chave do pacote cego movida para `chave_revisao_humana/`, com o cegamento declarado como procedimental. |
| lacunas | CORRIGIDO | Equivalência dos contratos (adendo 02-B §3), tabela DL, pendências anteriores e hashes no checklist adicionados; classificação por equação declarada como não feita. |
