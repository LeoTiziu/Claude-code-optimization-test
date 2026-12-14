# MORSM-AI | P08 — LogAnalyzer

**Prompt experimental padronizado v1.0 · Grupo B · Python**

**Objetivo:** desenvolver e avaliar um benchmark pequeno de Análise de registros, filtragem, agregação e detecção determinística de anomalias. Gerar dados reais, rastreáveis e compatíveis com o experimento global, sem comprometer qualidade ou integridade científica.

## 1. Papel do Claude Code e limites

Você é o **coordenador experimental** do MORSM-AI, não o agente avaliado. Execute o benchmark indicado neste arquivo integrando-se ao laboratório central já existente. Inspecione `PROJECT_STATE.json`, o protocolo congelado, a configuração de orçamento e as capacidades instaladas antes de trabalhar. Reutilize o executor, coletor, avaliador, gerador DOE e módulos de análise; não crie uma segunda implementação do motor estatístico.

Se a infraestrutura não existir, implemente somente o mínimo local necessário ou registre a dependência e o comando de retomada. Não invente flags, dados, referências ou resultados. Não faça chamadas pagas adicionais, instale globalmente ou altere autenticação sem autorização. O modo inicial é `dry-run`; depois de existir autorização válida para esta fase, execute automaticamente os ensaios dentro dos limites aprovados, com checkpoints e retomada. Não tente contornar limites do serviço.

**Separação obrigatória:** este documento inteiro é destinado ao coordenador. O agente avaliado recebe somente o contrato público das seções 2–4 e a tarefa da etapa vigente, segundo a variante de prompt atribuída. Não copie este arquivo integralmente para cada chamada; não exponha testes independentes, oráculos, tratamentos concorrentes, resultados ou código de outros ensaios. O agente não pode modificar a infraestrutura de avaliação. A pasta de execução isolada deve ter apenas o starter e os recursos permitidos pelo tratamento. Use isolamento real, permissões e verificação de integridade, não apenas diretórios separados.

## 2. Projeto solicitado (contrato público)

Desenvolva **LogAnalyzer**, uma aplicação CLI pequena, completa e testável. Python 3, biblioteca padrão; starter com pacote `app/` e `app/cli.py`; entrada: `python -m app.cli --data PATH`. Testes públicos/internos com `python -m unittest discover -s tests`.

Entidades e regras do domínio: Conjunto de logs persistido por id. Registro JSONL com timestamp ISO UTC, level (DEBUG,INFO,WARN,ERROR), source, message; strings não vazias; índice de linha 0-based. Sem dados pessoais ou arquivos externos.

### Contrato comum de execução (público)

Aplicação local, sem rede, sem banco externo, sem GUI e sem credenciais. Persistir em JSON no caminho explicitamente indicado por `--data PATH`. Processar uma solicitação JSON por processo, lida de stdin, no formato `{"op":"nome.da.operacao","args":{...}}`. Escrever exatamente um objeto JSON em stdout, seguido de newline:

- sucesso: `{"ok":true,"data":...}` (exit code 0);
- erro esperado: `{"ok":false,"error":{"code":"CODIGO","message":"texto curto"}}` (exit code 1).

Códigos padronizados: `ENTRADA_INVALIDA`, `NAO_ENCONTRADO`, `DUPLICADO`, `CONFLITO`, `DADOS_CORROMPIDOS`, `SEM_ROTA` (quando aplicável), `OPERACAO_INVALIDA`. O avaliador verifica código e estrutura, não texto literal da mensagem. Operações desconhecidas retornam `OPERACAO_INVALIDA`. IDs são strings não vazias, sensíveis à caixa, fornecidos pelo chamador, salvo normalização expressamente descrita. Argumentos obrigatórios inválidos não alteram o estado; não aceitar valores booleanos como números. Listas vazias retornam `[]`; relatórios vazios retornam contagens zero e valores sem definição como null. Objetos retornados incluem os campos especificados no domínio; criação/alteração devolve o registro atualizado, listagens devolvem arrays. Definir e congelar exemplos concretos de saída antes do DOE, sem alterar a semântica deste contrato.

Arquivo inexistente representa estado inicial vazio; arquivo corrompido deve causar erro explícito sem sobrescrita. Gravações devem ocorrer apenas após todas as validações e utilizar substituição segura do arquivo (arquivo temporário no mesmo diretório e rename/replace). O benchmark é de processo único; concorrência entre escritores não é requisito. Não usar relógio real para regras que exigem data de referência: recebê-la por argumento. Ordenações de IDs e strings são lexicográficas por pontos de código Unicode, sem dependência de locale. Para respostas numéricas não monetárias, use tolerância absoluta/relativa de 1e-8 no avaliador, salvo regra distinta.

## 3. Requisitos funcionais (contrato público)

| ID | Funcionalidade | Requisito |
|---|---|---|
| F01 | Importação | logs.importar {id,jsonl}; ignorar linhas em branco; rejeitar ID repetido; cada linha não vazia deve ser objeto JSON válido; manter ordem de entrada. |
| F02 | Validação | logs.validar {jsonl}; retornar valido e erros com número de linha 1-based; verificar timestamp UTC, nível, source e message; importação falha atomicamente se inválido. |
| F03 | Filtragem | logs.filtrar {id,level?,source?,de?,ate?,texto?}; combinar AND; intervalo [de,ate); texto substring sem distinção de caixa; ordem de entrada. |
| F04 | Agrupamento | logs.agrupar {id,por}; por=level ou source; retornar chave e contagem, ordenar por chave. |
| F05 | Erros | logs.erros {id}; retornar registros ERROR na ordem original e contagem; WARN não é erro. |
| F06 | Padrões | logs.padroes {id,texto}; contar substring sem distinção de caixa por source e retornar total de registros correspondentes (não número de ocorrências na mesma mensagem); texto não vazio. |
| F07 | Anomalias | logs.anomalias {id,janelaMinutos,limiar}; por source, considerar apenas ERROR em janelas UTC fixas alinhadas ao epoch; sinalizar contagem >= limiar; parâmetros inteiros positivos; ordenar por início e source. |
| F08 | Relatório e persistência | logs.relatorio {id}; total, contagens por nível (incluir zeros), por source e primeiro/último timestamp ou null; logs.exportar {id} retorna JSONL; persistência. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## 4. Workload padronizado (contrato público)

Executar as dez etapas abaixo em sequência, com continuidade de sessão segundo o tratamento. Cada mensagem deve conter apenas a tarefa vigente e o contrato necessário. O coordenador congela a redação canônica e as variantes semanticamente equivalentes; todos os tratamentos recebem o mesmo significado e o mesmo critério de aceitação. Não enviar instruções sobre a solução ou os oráculos ocultos. T01–T08 implementam as funcionalidades; T09 e T10 são etapas de integração/validação com critérios distintos, definidos antes da campanha. O agente deve responder com status, arquivos alterados, verificações realizadas e pendências; manter o estilo fixado pelo tratamento. Não contabilizar como correto só porque o agente disse ter concluído.

| Tarefa | Solicitação ao agente avaliado | Critério de aceitação |
|---|---|---|
| T01 | Implemente F01 — Importação conforme o contrato público. Preserve todas as funcionalidades e restrições já introduzidas. | F01 e regressões aplicáveis |
| T02 | Implemente F02 — Validação conforme o contrato público. Preserve todas as funcionalidades e restrições já introduzidas. | F02 e regressões aplicáveis |
| T03 | Implemente F03 — Filtragem conforme o contrato público. Preserve todas as funcionalidades e restrições já introduzidas. | F03 e regressões aplicáveis |
| T04 | Implemente F04 — Agrupamento conforme o contrato público. Preserve todas as funcionalidades e restrições já introduzidas. | F04 e regressões aplicáveis |
| T05 | Implemente F05 — Erros conforme o contrato público. Preserve todas as funcionalidades e restrições já introduzidas. | F05 e regressões aplicáveis |
| T06 | Implemente F06 — Padrões conforme o contrato público. Preserve todas as funcionalidades e restrições já introduzidas. | F06 e regressões aplicáveis |
| T07 | Implemente F07 — Anomalias conforme o contrato público. Preserve todas as funcionalidades e restrições já introduzidas. | F07 e regressões aplicáveis |
| T08 | Implemente F08 — Relatório e persistência conforme o contrato público. Preserve todas as funcionalidades e restrições já introduzidas. | F08 e regressões aplicáveis |
| T09 | Integre as funcionalidades na CLI, revise tipagem/sintaxe e execute as verificações de execução. Corrija falhas dentro do limite atribuído. | Prontidão + smoke tests de integração congelados |
| T10 | Faça revisão final, preserve regras de negócio anteriores, corrija regressões e documente a utilização com exemplos mínimos. | Todos os requisitos críticos, regressões e documentação de execução verificados externamente |

Para cenários de manutenção, o coordenador pode selecionar um checkpoint inicial previamente congelado e uma sequência equivalente de alterações legítimas. Registrar identificador, hash e critérios por tarefa. Não comparar workloads diferentes como se fossem iguais. Os 10 estágios de cada workload têm denominador de produtividade fixo; não subdividir tarefas para elevar artificialmente o indicador.

## 5. Avaliação independente (somente coordenador/avaliador)

**Grupo B — validação externa reservada.** Não usar nenhum resultado deste projeto para calibrar, selecionar fatores, estimar coeficientes ou definir limiares do MORSM-AI Static. Antes de executar, verificar o hash congelado do modelo, a política e os baselines. Planejamento preliminar: 6 cenários inéditos × 4 métodos (M0 padrão, M1 heurística, M2 RSM convencional, M3 MORSM-AI Static) = 24 ensaios confirmatórios; depois 6 cenários novos, em ordem cronológica, × 2 métodos (M3 Static, M4 Adaptive) = 12 ensaios prospectivos. Total inicial 36. Emparelhar métodos no mesmo cenário e aleatorizar a ordem de execução dentro de cada par/bloco quando viável. Não revelar os resultados futuros ao Adaptive; congelar a predição antes de cada execução e atualizar somente depois de observar o resultado, usando a política de promoção/rollback definida. A versão Static jamais pode ser alterada. Se os resultados externos forem usados para reajuste, invalidar sua função confirmatória para a nova versão e reservar nova validação independente. Não iniciar a fase B sem `FREEZE MODEL` e orçamento autorizado.

Crie, congele e proteja uma suíte de **40 casos de aceitação independentes do agente**, agrupados em oito requisitos (5 casos por requisito). Os itens abaixo são especificações de cobertura, não resultados. Antes dos experimentos, materialize cada caso com entradas, saídas esperadas, fixtures e critérios determinísticos; valide contra uma solução de referência protegida, inclusive casos negativos e mutações simples. Não conte o mesmo teste repetido em etapas diferentes como replicação experimental.

| Grupo | Requisito | Cinco casos planejados | N |
|---|---|---|---:|
| G01 | F01 | JSONL válido; múltiplas linhas; linha vazia; JSON inválido; ID duplicado. | 5 |
| G02 | F02 | timestamp válido; nível inválido; timestamp inválido; campo ausente; falha não cria dataset. | 5 |
| G03 | F03 | nível; source; intervalo; texto; filtros combinados. | 5 |
| G04 | F04 | por nível; por source; conjunto vazio; contagens; chave inválida. | 5 |
| G05 | F05 | ERROR; WARN excluído; sem erros; múltiplos sources; ordem original. | 5 |
| G06 | F06 | correspondência; caixa; repetição na mesma mensagem; nenhum resultado; texto vazio. | 5 |
| G07 | F07 | atinge limiar; abaixo do limiar; fronteira da janela; sources separados; parâmetro inválido. | 5 |
| G08 | F08 | conjunto vazio; contagens; datas fora de ordem; exportação/reimportação; reabertura e integridade do arquivo. | 5 |

**Criticidade:** marque antes de executar os casos críticos de importação atômica, fronteira de intervalo, janelas de anomalias e persistência. O requisito F é comprovado somente se seus cinco casos passarem; pesos iguais por requisito. O protocolo pode incluir smoke checks e regressões auxiliares de T09/T10 sem alterar o denominador das 40 verificações. Para T01–T08, aceite por requisito e regressões aplicáveis ao estágio; T09 pela prontidão/integração, T10 pela regra congelada de aceitação final. Todos os casos críticos aplicáveis devem passar para que a solução seja considerada apta. Defina testes de documentação de T10 (instruções e ao menos um exemplo executável) separadamente, não como métrica subjetiva.

**Prontidão da linguagem:** Executar `python -m compileall -q app`, importação de `app.cli` e smoke test da CLI em diretório temporário. Prontidão = 1 somente se essas verificações passarem. Não registrar isso como compilação TypeScript; manter `build_kind=python_readiness`.

**Requisitos de retenção a reaplicar em etapas posteriores:**
- R01: validação JSONL e UTC sem sobrescrita (T01/T02 → T10).
- R02: intervalos semiabertos e filtro AND (T03 → T10).
- R03: contar registros, não ocorrências de texto (T06 → T10).
- R04: janelas epoch e limiar inclusivo (T07 → T10).

Para cada requisito histórico, preparar ao menos uma verificação específica de aplicação efetiva em etapa posterior, sem modificar a verdade de referência. O agente não deve receber o oráculo. Mantenha o núcleo funcional equivalente sob todos os níveis de ruído.

## 6. Fatores experimentais, perturbações e controle

Não defina condições por conta própria quando houver uma matriz global congelada. Use o `run_id` e a linha atribuída pelo coordenador central. Os níveis a seguir são **candidatos**; confirmar nos pilotos e congelar antes da campanha principal.

| Código | Tipo | Nível -1 | Nível 0 | Nível +1 |
|---|---|---:|---:|---:|
| X1 — orçamento de contexto adicional fornecido | Controle quantitativo | 2.000 tokens | 6.000 | 10.000 |
| X2 — limite de iterações por tarefa | Controle discreto | 6 | 12 | 18 |
| C1 — política de compactação | Controle categórico | padrão | não aplicável | antecipada e estruturada |
| Z1 — histórico inicial acumulado | Ruído quantitativo | 5.000 tokens | 25.000 | 45.000 |
| Z2 — proporção irrelevante no histórico inicial | Ruído quantitativo | 0% | 25% | 50% |

X1 é o orçamento do **contexto extra preparado pelo wrapper**, não a janela interna completa do agente. X2 deve usar o parâmetro de iterações efetivamente suportado, com unidade documentada; não confundir turnos com tool calls. Z1 e Z2 devem ser preparados antes da intervenção e medidos com procedimento comum. Preserve o mesmo núcleo de requisitos essenciais; use registros legítimos de manutenção/revisões e material auxiliar padronizado, mantendo origem, hash, contagem e rotulagem de relevância. Não confunda histórico real com contexto reconstruído. Se o histórico real não puder ser reproduzido, marque a intervenção como contexto reconstruído e restrinja a interpretação. Não inflar a janela com texto aleatório repetido.

Para C1, verificar se o mecanismo nativo e a automação estão efetivamente disponíveis; registrar política atribuída, método implementado, instante/ocorrência de compactação, aderência e motivos de não ocorrência. Resumo externo ou reinício de sessão é tratamento distinto. Se a compactação não ocorrer, não alegar que seu efeito foi demonstrado. Estilo de resposta, modelo, esforço, prompt e ferramentas ficam fixos no DOE principal, salvo protocolo global distinto; registrar valores reais. Variantes de prompt devem preservar requisitos e critérios de aceitação. Medir o tamanho real da resposta final como indicador diagnóstico. Não confundir concisão com economia total.

**W (pré-execução):** registrar linguagem, tipo de tarefa, arquivos, LOC, dependências, requisitos, cobertura inicial e métricas de complexidade disponíveis. Usar apenas características predefinidas e mensuráveis antes do tratamento no modelo preditivo. Registre versão do agente/modelo, ambiente, dependências, commit/hash, estado inicial do cache (quando observável) e bloco temporal. A aleatoriedade intrínseca é investigada por replicações, não por um nível fictício de temperatura.

## 7. Execução de cada ensaio

1. Ler a linha atribuída, o método, fase, cenário, orçamento e estado do protocolo. Registrar `run_id`, seed de randomização do delineamento (não seed fictícia do LLM), hash do starter, workload, prompts, testes e configuração. Validar se a fase está autorizada.
2. Restaurar o starter, dados iniciais e ambiente congelados em sandbox nova. Não permitir reaproveitamento de código de outros tratamentos. Preparar o cenário de ruído antes da intervenção; conservar a mesma semântica e o mesmo workload para os métodos pareados.
3. Inicializar a sessão e aplicar os parâmetros suportados. Usar a mesma política de continuidade entre etapas, salvo se ela for fator experimental. Registrar valores planejados e observados. Cada ensaio é um workload completo independente; tarefas e testes dentro da mesma sessão são medidas dependentes.
4. Executar T01–T10 na ordem congelada (ou sequência de manutenção equivalente prevista no cenário). Cada tarefa possui critério de conclusão fixo; não interromper a coleta ao primeiro erro sem seguir a política de parada comum. Limitar retrabalho e tempo conforme o protocolo; contabilizar chamadas extras e falhas. Não mudar os requisitos para ajudar um tratamento.
5. Capturar telemetria real via CLI/SDK/OpenTelemetry disponíveis, sem expor segredos. Identificar requisições e deduplicar eventos. Registrar entradas sem cache, saídas, criação e leitura de cache de acordo com a semântica documentada. Não somar snapshots acumulados nem fontes sobrepostas. Registrar tokens associados à compactação apenas quando observáveis e não os contar duas vezes. Separar consumo marginal após checkpoint e consumo completo incluindo construção/recuperação do histórico. Registrar a origem e unidade de cada métrica.
6. Após cada tarefa, o avaliador externo executa as verificações correspondentes ao estágio; não devolver resultados de testes ocultos ao agente, salvo protocolo de feedback idêntico e predefinido. Registrar compilação/prontidão, testes, retenção e regressões. No fim, executar a suíte completa independentemente do que o agente declare ter feito.
7. Registrar consumo da skill, do middleware (se houver chamada IA), compactação e retrabalho no total pertinente, sem dupla contagem. Registrar custo real ou estimado separadamente, com tabela de preços e data se estimado. Não equiparar tokens ao limite da assinatura.
8. Salvar artefatos e logs permitidos; verificar hashes; gravar resultado atômico; atualizar status e progresso central. Não sobrescrever ensaios antigos. Em falhas, preservar dados parciais e motivo; repetir apenas conforme regra prévia, com novo `run_id` vinculado ao anterior.

## 8. Respostas padronizadas e definições

| Código | Resposta | Unidade / cálculo | Sentido |
|---|---|---|---|
| Y1 | Tokens processados totais, ponta a ponta | tokens; soma conforme semântica verificada | min |
| Y2 | Qualidade funcional comprovada | 100 × requisitos atendidos / requisitos planejados, pesos iguais salvo protocolo | max |
| Y3 | Tarefas corretas | 0–10, conforme aceite por estágio | max |
| Y4 | Retenção de requisitos | 100 × requisitos históricos preservados / requisitos históricos aplicáveis | max |
| Y5 | Retrabalho | tentativas adicionais de correção conforme eventos definidos antes do DOE | min |
| Y6 | Prontidão para execução | 0/1; verificação específica da linguagem | max |
| Y7 | Tempo total | segundos, incluindo retries e intervenções | min |
| Y8 | Custo | USD observado ou estimado identificado | min |

Indicadores auxiliares: testes planejados/executados/aprovados/reprovados/não executados; testes críticos; erros e warnings de compilação/sintaxe; tempo e tokens até primeiro build correto; regressões; chamadas de ferramentas; leituras repetidas; compactações; tokens antes/depois quando disponíveis; tokens de resposta final observados; entrada/saída/cache; solicitação extra; requisitos esquecidos; segurança e integridade. Marque métricas indisponíveis como `null` e registre motivo; zero significa ausência efetivamente observada. Se nenhum teste executou por falha do build, registrar `not_run`, não 40 falhas. Para qualidade comprovada, requisitos não demonstrados não recebem crédito, com denominador fixo; manter resultados brutos separados. Se não houver dados válidos, qualidade é `null`, não zero artificial. A prontidão é requisito obrigatório, mas não prova qualidade funcional.

**Retenção:** defina antes da campanha os requisitos históricos (R01–R04 na seção 5), registre quando foram introduzidos e verifique a implementação em tarefas posteriores, antes/depois da compactação se ela ocorrer. Se não houve compactação, a retenção no fim ainda é mensurável, mas não pode ser atribuída ao efeito de compactação. Não pedir ao agente apenas para recitar requisitos.

**Produtividade:** ETA = 1.000.000 × tarefas corretas / tokens completos; CTC = tokens completos / tarefas corretas. Para agregação, usar razão das somas, incluindo consumo de falhas; CTC é indefinido se nenhuma tarefa correta. Economia e redução de variância exigem baseline comparável e denominador positivo. Nunca calcular variância entre testes da mesma sessão como variabilidade entre ensaios. Os objetivos primários da otimização robusta são média/variância de tokens e qualidade; prontidão, retenção e testes críticos entram nas restrições conforme protocolo.

## 9. Arquivos obrigatórios de resultados

Armazene em `results/<project_id>/<phase>/<run_id>/` (ou no diretório equivalente configurado pelo laboratório):

- `run_manifest.json`: fatores planejados/observados, cenário, método, versão, ambiente e hashes;
- `telemetry.jsonl`: eventos reais sanitizados; `usage.json`: totais reconciliados, fonte e cobertura;
- `tasks.csv`: linha por tarefa, resultado e métricas observáveis, vinculadas ao ensaio;
- `tests.csv`: resultado por teste (pass/fail/not_run), grupo, criticidade, etapa e motivo;
- `build.json`: compilação ou prontidão, códigos de retorno e diagnóstico;
- `compactions.jsonl`: eventos observados ou arquivo vazio se ausência confirmada; motivo se indisponível;
- `result.json`: resposta agregada, no contrato do arquivo `result.schema.json` que acompanha este pacote;
- `summary.md`: relato sucinto com resultados, limitações e referências aos artefatos;
- patch ou snapshot do software produzido, excluindo credenciais e dados desnecessários.

Consolidar no banco do MORSM-AI e exportar `results/<project_id>/experiments.csv` com **uma linha por ensaio**, incluindo ao menos os campos planos do dicionário abaixo. Preserve tabelas filhas de tarefas, eventos e testes para auditoria. Separar real/simulado/piloto/ajuste/validação/adaptação; não misturar fixtures na análise científica.

Campos mínimos: `schema_version,run_id,project_id,group,phase,method,scenario_id,replicate,workload_id,execution_order,status,agent_version,model_id,static_model_hash,adaptive_model_version,starter_hash,workload_hash,test_suite_hash,x1_target,x1_observed,x2_target,x2_observed,c1_assigned,c1_observed,z1_target,z1_observed,z2_target,z2_observed,compaction_count,compaction_occurred,tokens_input_uncached,tokens_output,tokens_cache_read,tokens_cache_creation,tokens_total,tokens_marginal,tokens_compaction,tokens_skill,quality_pct,tasks_planned,tasks_correct,retention_pct,rework_count,readiness,tests_planned,tests_executed,tests_passed,tests_failed,tests_not_run,critical_tests_passed,critical_tests_planned,elapsed_seconds,cost_usd,cost_kind,eta_per_million,missing_reason,raw_path`.

## 10. Análise e geração automática do relatório

Execute scripts locais do MORSM-AI, sem novas chamadas IA para cálculos que Python pode fazer. Gere `reports/<project_id>/` com:

- `table_runs.csv` e `.xlsx` se biblioteca disponível; `table_summary.csv`: n, média, mediana, desvio-padrão, variância e intervalos quando estimáveis, por método e cenário;
- distribuição/boxplot de tokens e qualidade, consumo por tarefa, entrada/saída/cache, compilação/prontidão, retenção, retrabalho e compactação; comparações pareadas por workload/ruído quando aplicável;
- figuras em PNG 300 dpi e SVG/PDF vetorial quando viável, legendas e unidades explícitas; distinguir simulado, observado e predito;
- `project_report.md`: objetivo, workload, fatores, aderência, dados ausentes, tabelas, figuras, resultados e limitações; referenciar arquivos e hashes;
- `article_fragment_en.md` e `article_fragment_pt.md`: seção de métodos e resultados deste projeto, com números derivados automaticamente dos dados reais e indicação de dados insuficientes.

A RSM combinada, ANOVA, análise de Hessiana, decomposição da variância, Pareto e não inferioridade serão consolidadas **centralmente** com as unidades experimentais corretas. Não ajuste uma superfície completa isoladamente com poucos ensaios por projeto nem alegue significância ou generalização onde não for estimável. Compare médias e variâncias sob a mesma mistura de cenários; utilize replicações independentes para dispersão residual. Os resultados deste benchmark devem alimentar o artigo principal, não gerar um artigo independente automaticamente.

## 11. Critério de encerramento e retorno ao usuário

Concluir somente quando os artefatos previstos existirem, a integridade dos dados for verificada e o status real estiver registrado. Se o orçamento, a telemetria, o isolamento, o tratamento ou o modelo congelado impedirem execução, marque `blocked` ou `partial`, preserve o trabalho e informe a dependência exata. Se a matriz da fase estiver concluída, não executar ensaios extras sem autorização.

No encerramento, informe concisamente: projeto, fase, ensaios planejados/concluídos/falhos, consumo total observável, qualidade e prontidão, retenção, compactações observadas, caminhos dos resultados, limitações e próxima ação. Não invente números ou resultados favoráveis. Não declare que o modelo é ótimo ou generalizável com base apenas neste benchmark.

Comece agora pela inspeção da infraestrutura central, preparação do benchmark e validação local em dry-run. Execute a campanha atribuída somente se o orçamento e a fase já estiverem autorizados.
