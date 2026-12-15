# Lacuna de pesquisa — rascunho v0 (não congelado)

**Escopo da evidência.** Este rascunho usa só as 20 fichas de leitura de `fichas.md` (trechos conferidos na página do PDF) e os metadados verificados de `references_ledger.csv`. A busca foi feita no Crossref, no arXiv e na ACL Anthology; Scopus, Web of Science, IEEE Xplore e ACM DL **não foram consultadas**. Por isso nenhuma frase abaixo afirma ineditismo: o texto descreve o que as fontes lidas fazem e o que nelas não aparece.

## O que as fontes lidas fazem

1. **Redução de custo de agentes de programação por controle adaptativo.** [li2026tokeneconomizer] propõe um controlador externo que escolhe micro-habilidades, poda ferramentas e intervém em ciclos de falha, com redução média de custo de 18,4–30,9% e sucesso comparável (p. 1). A qualidade é Pass@1 e a eficiência é custo médio sensível a cache (p. 7); o benefício aparece após algumas tarefas (p. 8).
2. **Efeito de arquivos de contexto.** [lulla2026agentsmd] mede, com um único agente (p. 2), queda de cerca de 20% nos tokens de saída médios com AGENTS.md (p. 4), concentrada em poucas execuções de custo muito alto (p. 4), sem avaliar a correção das mudanças (p. 4).
3. **Gestão e compactação de contexto.** [lindenbauer2025complexity] mostra que o mascaramento de observações mantém a taxa de resolução (p. 7), que as estratégias reduzem custo em mais de 50% (p. 9) e que gerar resumos custa até 7,2% do custo da instância (p. 9). [chen2026compactbench] mostra perda de informação relevante sob compactação agressiva (p. 11), com efeito do momento da compactação dependente do tipo de tarefa (p. 7). [tirmazi2026compaction] inicia a análise formal da compactação (p. 1).
4. **Planejamento de experimentos aplicado a LLMs.** [mao2026mixture] trata a mistura de dados de pré-treino como experimento de misturas (p. 1) com delineamentos I-ótimos (p. 9). [ying2026orderofaddition] usa experimentos de ordem de adição para a ordem dos elementos do prompt (p. 1).
5. **Método em estudos empíricos com LLMs.** [baltes2025guidelines] fixa exigências de relato (versão, configuração, parâmetros, p. 24; limitações específicas, p. 59).

## O que não aparece nessas fontes

Esta seção registra combinações que **não foram encontradas nas 20 fontes lidas**. Isso não basta para afirmar ineditismo.

- **Ruído modelado explicitamente.** Nos trechos lidos, nenhuma fonte trata a variabilidade do consumo como resposta modelada a partir de fatores de ruído (histórico acumulado, contexto irrelevante) em arranjo combinado controle × ruído. [lulla2026agentsmd] reporta média, mediana e desvio-padrão sem separar ruído de controle. [li2026tokeneconomizer] trata a dispersão como desvio-padrão entre três seeds (p. 8), que diferem só pelo não determinismo do agente (p. 15), e compara níveis de esforço de raciocínio como métodos alternativos (p. 7). Não há, nos trechos lidos, fatores de ruído controlados nem modelo de média e variância.
- **Seleção da configuração com validação externa reservada.** Em [li2026tokeneconomizer], os valores do controlador foram fixados em execuções de desenvolvimento nos mesmos seis repositórios usados na avaliação (p. 15) e os parâmetros servem de ajustes que o usuário move na fronteira custo–qualidade (p. 13). Nos trechos lidos não há escolha de configuração por modelo ajustado em um grupo e validado em projetos reservados.
- **Superfície de resposta de configuração de agentes.** As fontes de DOE ([mao2026mixture], [ying2026orderofaddition]) não tratam configuração operacional de agentes de programação nem otimização multiobjetivo de média e variância de tokens com restrição de qualidade. [zehle2025capo] faz otimização multiobjetivo com custo, tratando o comprimento do prompt como objetivo (p. 2), mas sobre o prompt de uma tarefa e não sobre a configuração de um agente.
- **Retenção de requisitos sob compactação em workload sequencial com avaliador independente.** [chen2026compactbench] mede perda de informação sob compactação, e [lindenbauer2025complexity] mede custo e resolução. Nenhuma das duas acompanha a retenção de regras de negócio introduzidas em tarefas anteriores e verificadas por casos congelados.

## Pergunta de lacuna (provisória)

Em que medida um modelo de superfície de resposta com arranjo combinado (controle × ruído) prevê média e variância do consumo de tokens de um agente de programação e permite escolher configurações que reduzam ambas sem perder qualidade nem retenção, de forma que generalize para projetos não usados no ajuste?

## Pendências antes de usar no manuscrito

- Busca em Scopus e Web of Science (acesso institucional do usuário) com as mesmas strings de `search_log.csv`.
- Ler os textos completos dos fundamentos de RSM/DOE (acesso pago) e os dois livros (ISBN pendente).
- [li2026tokeneconomizer]: seção de método lida (seeds, configurações, custo com sobrecarga do controlador); apêndices C e F lidos (configuração fixada em desenvolvimento nos mesmos repositórios; ajustes manuais).
- Reescrever com a revista-alvo escolhida e citar no padrão dela.
