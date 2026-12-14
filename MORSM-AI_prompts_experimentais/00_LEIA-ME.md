# MORSM-AI — Pacote de prompts experimentais v1.0

Oito prompts Markdown autocontidos para a **sessão coordenadora** do Claude Code, correspondentes aos oito benchmarks do projeto MORSM-AI. Eles especificam o pedido de desenvolvimento, a sequência padronizada de tarefas, o protocolo experimental, as respostas e os artefatos de resultados. Não são os prompts brutos para alimentar integralmente cada ensaio; o coordenador extrai o contrato público e a tarefa vigente, mantendo o avaliador externo protegido.

## 1. Arquivos e alocação inicial

| ID | Arquivo | Grupo | Linguagem | Papel | Ensaios previstos |
|---|---|---|---|---|---:|
| P01 | [StockManager](P01_stockmanager_PROMPT.md) | A | TypeScript | Piloto e DOE | 18 |
| P02 | [ScheduleManager](P02_schedulemanager_PROMPT.md) | A | TypeScript | Piloto e DOE | 18 |
| P03 | [DataAnalyzer](P03_dataanalyzer_PROMPT.md) | A | Python | Piloto e DOE | 18 |
| P04 | [RouteOptimizer](P04_routeoptimizer_PROMPT.md) | A | Python | Piloto e DOE | 18 |
| P05 | [OrderManager](P05_ordermanager_PROMPT.md) | B | TypeScript | Static + Adaptive | 36 |
| P06 | [TaskManager](P06_taskmanager_PROMPT.md) | B | TypeScript | Static + Adaptive | 36 |
| P07 | [AccessControl](P07_accesscontrol_PROMPT.md) | B | TypeScript | Static + Adaptive | 36 |
| P08 | [LogAnalyzer](P08_loganalyzer_PROMPT.md) | B | Python | Static + Adaptive | 36 |

**Total preliminar: 216 ensaios** (8 pilotos, 64 ajuste, 96 validação externa Static, 48 avaliação prospectiva Adaptive) e 320 casos de aceitação propostos (40 por benchmark). O tamanho definitivo depende de pilotos, estimabilidade, replicações, potência e orçamento. Os 64 ensaios de ajuste são um DOE global, não oito delineamentos independentes. As 96 e 48 execuções são avaliações propostas, não garantia de poder estatístico ou generalização universal. Não há resultados reais neste pacote.

## 2. Como usar

1. Extraia o ZIP na raiz do laboratório MORSM-AI, em `prompts/benchmarks/` (ou diretório equivalente), sem copiar os documentos para as sandboxes dos agentes avaliados. Conserve o `result.schema.json` e este guia ao lado dos prompts.
2. Na sessão coordenadora do Claude Code, use o comando textual abaixo para o primeiro projeto; depois repita trocando o caminho. Não instale os oito arquivos como skills globais e não os carregue integralmente a cada tarefa experimental.

```text
Leia prompts/benchmarks/P01_stockmanager_PROMPT.md e integre o benchmark ao MORSM-AI existente. Use o contrato público e as tarefas padronizadas, preserve o avaliador independente e siga a fase e a linha da matriz experimental autorizadas. Comece em dry-run, valide os artefatos locais e só execute chamadas reais dentro do orçamento aprovado. Gere os resultados no esquema comum e atualize o estado central do projeto.
```

3. Primeiro prepare os projetos A e congele requisitos, fixtures, oráculos e critérios. Os projetos B podem ser preparados antes, mas seus resultados devem permanecer reservados ao processo de ajuste. Execute o piloto; valide a coleta e a viabilidade de compactação. Gere a matriz global, confirme o orçamento e só então execute a campanha.
4. Ajuste e selecione os modelos usando exclusivamente A. Congele o Static e verifique hashes. Execute os quatro benchmarks B para validação externa. Para Adaptive, use novos cenários cronológicos e registre predições antes de observar cada resultado; preserve o modelo Static.
5. Consolide dados em uma linha por ensaio e tabelas filhas. Execute as análises locais e atualize o artigo a partir dos resultados reais. Os comandos efetivos dependem dos módulos implementados no laboratório; os prompts não pressupõem que uma CLI própria `morsm` já esteja instalada.

## 3. Cenários candidatos para validação externa

Para cada projeto B, definir seis workloads/cenários confirmatórios antes da avaliação e congelar todos os hashes. A política de escolha de X/C difere por método; os ruídos atribuídos são comuns aos métodos pareados. Exemplo de distribuição inicial, a revisar antes do congelamento:

| Cenário | Z1 histórico | Z2 irrelevância | Workload |
|---|---|---|---|
| V01 | baixo | baixo | implementação padronizada |
| V02 | baixo | alto | implementação equivalente com contexto auxiliar |
| V03 | alto | baixo | manutenção com histórico legítimo |
| V04 | alto | alto | manutenção com contexto auxiliar |
| V05 | central | central | correção ou refatoração predefinida |
| V06 | central | alto | alteração de requisito predefinida |

Como alguns cenários diferem simultaneamente em workload e ruído, não use essa tabela de validação para atribuir efeitos causais isolados; a identificação de efeitos vem do DOE global. A validação mede desempenho pareado sob cenários completos. Para Adaptive, reservar A01–A06 com novas tarefas/checkpoints, sem reutilizar V01–V06 como avaliação prospectiva. Repetições adicionais podem ser necessárias para estimar variabilidade. Se o mecanismo de compactação não for executável ou a intervenção não ocorrer, registrar e limitar a interpretação.

## 4. Contrato de resultados

`result.schema.json` é um JSON Schema (Draft 2020-12) para o arquivo agregado de cada ensaio. Métricas indisponíveis usam `null` e motivo em `missing_reasons`. O schema valida estrutura e faixas básicas; o laboratório deve também validar relações entre campos (por exemplo: testes executados = aprovados + reprovados; planejados = executados + não executados; tarefas corretas <= planejadas; totais de tokens sem duplicação conforme fonte). Os prompts fornecem também as colunas mínimas da exportação plana. Dados simulados são separados e nunca usados como resultado real. Resultados e gráficos devem ter procedência e versão.

## 5. Decisões adotadas neste pacote

- TypeScript nos cinco benchmarks previstos anteriormente e Python nos outros três; todos com interface CLI JSON por stdin, persistência local e 10 etapas de trabalho.
- Cinco casos de teste por requisito funcional, pesos iguais por requisito; testes críticos e prontidão são restrições, não substitutos de qualidade.
- X1/X2/C1 e Z1/Z2 mantidos conforme o plano inicial; níveis são candidatos até verificação piloto. Tamanho da resposta é monitorado, não fator manipulado na campanha inicial.
- Implementações de referência, oráculos, cenários e testes são tarefas do coordenador a criar e congelar, não artefatos já executados neste pacote.
- O pacote define contratos e solicitações, não cria os oito softwares nem executa o Claude Code; não apresenta telemetria ou resultados experimentais.
