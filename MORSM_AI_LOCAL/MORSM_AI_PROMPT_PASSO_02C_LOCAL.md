# MORSM-AI — Passo 02-C: normalização, feedback e reparo funcional

## 0. Mandato e limites

Atue como engenheiro de experimentação, estatístico e pesquisador de LLMs. Trabalhe na pasta existente do MORSM-AI no computador local (8 GB de VRAM e 32 GB de RAM). Reutilize o ambiente, o corpus, o modelo e o protocolo já congelados. Não reconstrua o projeto do zero. Não repita os passos 01, 01-B, 02, 02-B, 02-B.M ou 02-B.H. Não avance ao Passo 03.

A declaração do responsável nesta conversa é: a revisão dos 555 registros foi realizada manualmente por outra pessoa, sem acesso às classificações dos avaliadores automáticos e sem participação no desenvolvimento desses avaliadores. Registre como declaração do responsável, não como verificação independente pelo software. Não invente nome, assinatura, data da revisão ou evidências adicionais. Registre identificador pseudonimizado do revisor se fornecido. Reconheça que houve um único revisor, amostragem enriquecida por divergências e dependência parcial do oráculo na classificação de normalização. Não afirme validade universal ou concordância inter-revisores.

C05 pode ser encerrado após conferir o CSV congelado, a chave, o cruzamento e a declaração acima. C13 é separado: só pode ser cumprido se o responsável fornecer autorização explícita e aceitar D44, D46 e D48. Este arquivo é um plano de execução, não uma autorização por si só. Se C13 estiver ausente, execute apenas as verificações documentais permitidas e pare antes de qualquer inferência. Não gere autorização humana em nome do responsável.

## 1. Encerramento e rastreabilidade

1. Leia os relatórios 02-B, 02-B.M rev1, 02-B.H, seus adendos, pareceres, protocolos, checklist/gate mais recente, revisão adversarial, `decisions/` e referencial matemático v1.1 (especialmente MAT-08).
2. Registre a declaração de C05, vinculada aos hashes dos CSVs original e revisado e do relatório 02-B.H. Preserve os arquivos antigos; gere adendo de encerramento versionado.
3. Investigue a divergência de SHA-256 do REPORT_FOR_REVIEW do 02-B.H (manifesto `68864baf...`, cópia revisada `8b744820...`); calcule os hashes reais completos, identifique a origem se possível e registre o que não for verificável. Não sobrescreva silenciosamente o manifesto. Gere manifesto novo com versão, escopo e hashes. Não assuma que houve somente edição editorial sem evidência.
4. Confira a revisão adversarial C09 e o tratamento dos achados. D44: bytes do run.py histórico indisponíveis; D46: correção computacional; D48: correção do bootstrap. A aceitação deve vir do responsável. Em `decisions/02B.md` registre data real, texto de autorização recebido, escopo e hashes exigidos pelo gate (relatório 02-B, parecer 02-B, parecer de encerramento, adendo 02-B, relatório 02-B.M rev1, relatório consolidado e adendo 02-B.H). Não use prefixos de hash como hashes completos.
5. Reexecute o checklist de 18 condições. Não declare PASS por mera presença de arquivo. Se existir bloqueio, pare e reporte. Preserve o resultado negativo de Mahalanobis como preditor no desenho anterior. Não realize testes novos de Mahalanobis ou kNN.

## 2. Auditoria retrospectiva (CPU, sem inferência)

Analise os 780 registros históricos previstos (720 + 60), com reconciliação de IDs e origem dos dados; prefira registros brutos quando existentes. Se reconstruídos de Markdown, documente limitações de escapes/espaços e não os apresente como bytes originais. Dev_new/ext_test podem ser apresentados em adendo separado se viáveis; mantenha cap em tabela pareada separada. Não duplique observações.

Mantenha o avaliador histórico e a regra de normalização congelada. Nas 555 respostas auditadas, 71 foram estritas, 21 apenas normalizadas pela regra existente, 37 semanticamente corretas sem sucesso pelo protocolo, 406 incorretas e 20 ND por truncamento. Esses números são verificações da amostra, não metas da campanha nova. Diferencie normalização (transformar representação), equivalência aritmética, correção procedimental e reparo semântico. Novas regras, se avaliadas retrospectivamente conforme protocolo, devem ter versão própria e ser descritas como exploratórias; não redefina sucessos históricos. Não use `eval`, `exec`, importações arbitrárias ou execução de código não confiável; use parser/interpretador AST com lista de operações permitidas, limites de recursos e rejeição segura. Preserve valores literais `null` nos CSVs (`keep_default_na=False`).

Relate transições por classe, quantos casos são recuperáveis sem nova inferência, falsos positivos contra referência independente quando disponível, casos indeterminados, custo/latência de normalização e limites da inferência retrospectiva. Não confunda equivalência do resultado com validade do procedimento. Se a equivalência depende do próprio oráculo, declare a circularidade parcial.

## 3. Protocolo de reparo congelado

Use `data/corpus_02C.json` e os casos já definidos, sem substituição oportunista. Valide o hash contra o manifesto vigente e a estrutura:

- 4 famílias: TRIM, SECOND, DESC, MIDRANGE; 3 defeitos construídos por família = 12 casos.
- 4 estratégias: F0 (nova tentativa sem diagnóstico), F1 (todos os testes públicos em JSON), F2 (contagem de falhas e primeiro contraexemplo em texto), F3 (exatamente os mesmos campos informacionais de F2 em JSON compacto).
- 3 sementes pareadas por caso, iguais entre tratamentos: 12 × 4 × 3 = 144 tentativas na campanha. Piloto de 48 conforme protocolo existente. Uma tentativa por braço. Se o protocolo não explicitar se o piloto integra as 144, resolva documentalmente antes da geração; não conte uma execução duas vezes e não incorpore piloto usado para modificar o protocolo à análise confirmatória sem justificativa prévia.
- T=0,3; top-p=1; top-k=0 (desativado); max_new_tokens=128. Preserve modelo, revisão, tokenizer, chat template, política de EOS e demais configurações congeladas. Compare com o baseline de código defeituoso sem retentativa, que é distinto de F0.
- 4 testes públicos e 6 ocultos disjuntos por caso. Verifique o gabarito independente e a falha inicial. Não mostre os testes ocultos, suas entradas, saídas ou diagnósticos ao modelo; não os use para selecionar feedback, prompt ou correção. Separe fisicamente materiais de geração e avaliação. Avalie em ambiente seguro com limites de recursos.
- Sessão limpa por tentativa, sem memória entre braços. Mesma tarefa, código inicial e instruções comuns. Apenas o tratamento de feedback varia. Aleatorize a ordem das execuções com semente registrada, dentro das restrições congeladas.
- F1 versus F0, F2 versus F0, F3 versus F0 são contrastes de estratégia; F3 versus F2 compara representação com informação equivalente; F1 versus F3 compara conteúdo/volume dentro de JSON, não um efeito causal puro do número de tokens. Não introduza fatores novos.

## 4. Ambiente local e gates

Antes de inferir, execute testes unitários, smoke do tokenizer e checks de corpus, seeds, feedback, EOS, métricas, avaliador, segurança, isolamento dos testes ocultos e armazenamento. Reutilize a função `analysis_core.truncation_expected` conforme gate C07, incluindo EOS exatamente no teto. Verifique se IDs de tokens são válidos e se o adaptador lida com lista, mapping e tensor sem aceitar entradas inválidas. Investigue a falha histórica AssertionError do Colab se pertinente, sem ocultá-la nem presumir sua causa.

Perfil preferencial CUDA FP16, batch=1, GPU 8 GB. Se CUDA indisponível ou ocorrer falha genuína de recurso (OOM, por exemplo), registre exceção, limpe recursos, preserve o run parcial e reinicie integralmente a campanha em CPU FP32 com novo run_id e perfil. Não misture GPU/CPU na análise principal nem troque o modelo silenciosamente. Erros de I/O, lógica, avaliador ou asserção não são motivos para fallback de GPU. Pare, diagnostique e teste antes de reexecutar. Se o CPU também falhar, preserve evidências e reporte bloqueio. Use checkpoint atômico por tentativa e retomada somente sob o mesmo perfil e protocolo, sem duplicação. Registre ambiente, versões, hardware, revisão do modelo e hashes; arquive os bytes exatos dos scripts e configurações congelados.

Execute piloto de 48 tentativas apenas após C13 e demais gates. Aplique o gate de piloto já congelado, sem ajustar critérios ao desempenho observado. Gate deve verificar integridade/validade operacional, não exigir que feedback produza ganho positivo. Se o piloto falhar, interrompa, produza relatório, preserve dados e documente alterações em novo run/protocolo quando necessárias. Se passar, prossiga conforme autorização e protocolo da campanha de 144. Não avalie efeito confirmatório usando dados de tuning. Pare após 02-C.

## 5. Respostas, unidades e análise

Registre por caso, semente e braço: prompt bruto/renderizado e hashes, tokens de entrada (com template), tokens de feedback, saída incluindo EOS conforme política, total de tokens da tentativa, tempo de inferência e avaliação, stop reason, truncamento, saída original, sintaxe, estrutura, suporte, testes aprovados (públicos/ocultos separadamente), sucesso funcional, regressão, erros técnicos, versão do avaliador. Preserve as respostas inválidas e informe denominadores. Não conte falhas de infraestrutura como falhas semânticas sem regra explícita. ND é explícito; sucesso operacional primário deve usar regra congelada, com sensibilidade para ND. Não estime custo de geração do código inicial construído: ele não foi incorrido; não declare economia end-to-end medida quando só se observou custo de reparo. Não duplique tokens de feedback (já incluídos no prompt renderizado).

Para caso j, semente r e braço a:

$$T_{jra}=T_{in,jra}+T_{out,jra}.$$

$$S_{jra}=\mathbf{1}\{\text{sucesso funcional conforme protocolo}\}.$$

$$\widehat\Delta_{Y,a:b}=\frac1J\sum_{j=1}^J\frac1R\sum_{r=1}^R(Y_{jra}-Y_{jrb}).$$

Reportar diferenças pareadas em tokens, pontos percentuais de sucesso, latência, truncamento e regressão. Para cada teste i inicialmente aprovado (b_i=1), com a_i após correção:

$$R_{count}=\sum_i\mathbf1(b_i=1,a_i=0),\quad R_{any}=\mathbf1(R_{count}>0),\quad R_{rate}=R_{count}/\sum_i b_i.$$

Se nenhum teste foi aprovado inicialmente ou suporte for indeterminado, trate a razão como ND. Separe públicos/ocultos e indique denominadores. Não confunda taxa de testes aprovados com taxa de casos totalmente corrigidos.

$$E_a=\frac{\sum_{jr} T_{jra}}{\sum_{jr} S_{jra}}$$

Tokens observados de reparo por sucesso (ND/infinito quando não houver sucesso; informar convenção). Inclua custo de tentativas malsucedidas. Não interpretar como custo de uma política de retentativas ilimitadas. Reporte média, mediana, dispersão, quantis, taxa de sucesso e ND por braço e família. Mostre Pareto empírico entre tokens e falha, com variabilidade/regressão como dimensões adicionais claramente definidas; não declare ótimo global.

Unidade de inferência: caso (J=12), não 36 réplicas nem 144 tentativas independentes. Bootstrap pareado por caso, 2.000 reamostragens conforme MAT-08, mantendo sementes e braços de cada caso. Intervalos percentílicos de 95% descritivos, condicionados a casos intencionais e poucos clusters; sensibilidade por família. Reporte contrastes planejados, tamanho de efeito e incerteza, sem seleção de resultados positivos ou causalidade além do desenho. Se usar testes múltiplos, explicite ajuste e limitações. Não afirme generalização ao Claude Code comercial a partir do modelo aberto local.

## 6. Saídas obrigatórias

Gere em pasta versionada da etapa, sem sobrescrever resultados anteriores:

- `MORSM_AI_PASSO_02C_RELATORIO_FINAL.md`: escopo, hipóteses, equações, ambiente, gates, desvios, métodos, resultados completos e interpretação, limitações, decisão PASS/PASS COM RESSALVAS/FAIL/PENDENTE com justificativa e recomendações para 03.
- `MORSM_AI_PASSO_02C_REPORT_FOR_REVIEW.md`: resumo autossuficiente, tabelas numéricas, contrastes, checklist, hashes, caminhos, bloqueios e perguntas para avaliação; incluir resultados negativos e todas as falhas.
- `MORSM_AI_PASSO_02C_EVIDENCIAS.zip`: protocolo, scripts congelados, configs, manifesto SHA-256 sem autorreferência, logs, testes, tabelas, gráficos, dados brutos permitidos e registro de desvios. Mantenha testes ocultos em artefato de avaliação separado dos prompts; não vaze para o modelo executor da geração.
- CSVs de auditoria retrospectiva, piloto, campanha por tentativa, sumário por braço/família, contrastes pareados, regressão, Pareto, erros e gates; nomes alinhados ao padrão existente.
- Figuras PNG (e SVG/PDF quando já previsto): transições de normalização, sucesso público/oculto, tokens por braço e por caso, contrastes pareados com IC, regressões, Pareto. Todas com unidades, n e denominadores; distinguir piloto de campanha.

Atualize o referencial matemático somente por adendo versionado, distinguindo identidade matemática, proposta, hipótese testada e evidência observada. Não invente valores ausentes. Relatórios parciais devem indicar n efetivo e bloqueio, sem simular resultados. Verifique hashes de saída após escrita final; manifesto não deve incluir hash de si mesmo. Encerre com a lista de artefatos para revisão e STOP: não inicie RSM, misturas, otimização robusta ou outros experimentos sem nova autorização.
