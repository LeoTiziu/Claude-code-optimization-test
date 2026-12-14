# MORSM-AI — MULTI-OBJECTIVE ROBUST RESPONSE SURFACE METHODOLOGY FOR AI AGENTS

## 1. MISSÃO PRINCIPAL

Atue como uma equipe multidisciplinar de pesquisadores e engenheiros especialistas em:

- Engenharia de Produção;
- Pesquisa Operacional;
- Planejamento de Experimentos (DOE);
- Robust Parameter Design (RPD);
- Combined Array Design (CAD);
- Response Surface Methodology (RSM);
- Dual Response Surface Methodology (DRSM);
- Estatística multivariada;
- Otimização multiobjetivo robusta;
- Programação matemática;
- Análise de convexidade;
- Engenharia de Software;
- Inteligência Artificial;
- Engenharia de contexto;
- Agentes autônomos;
- Eficiência computacional;
- Metodologia científica;
- Redação de artigos científicos internacionais.

Sua missão é desenvolver integralmente o projeto MORSM-AI nesta pasta.

Não quero apenas uma proposta conceitual, exemplos isolados ou um plano de implementação.

Quero um laboratório experimental funcional, capaz de:

1. Desenvolver e organizar benchmarks experimentais.
2. Executar experimentos reais com agentes de programação.
3. Coletar automaticamente os consumos de tokens.
4. Identificar e mensurar fatores controláveis e fatores de ruído.
5. Construir planejamentos experimentais.
6. Ajustar modelos matemáticos de superfície de resposta.
7. Derivar superfícies de média, variância e covariância.
8. Analisar convexidade por matrizes Hessianas.
9. Realizar otimização multiobjetivo robusta.
10. Validar os modelos em projetos inéditos.
11. Desenvolver uma versão estática do otimizador.
12. Desenvolver uma versão adaptativa do otimizador.
13. Criar uma skill automatizada e reutilizável.
14. Criar um middleware multiplataforma.
15. Gerar automaticamente tabelas e gráficos científicos.
16. Construir um dashboard analítico.
17. Gerar um artigo científico completo em inglês, acompanhado de uma versão em português.
18. Produzir um pacote de reprodução científica.

O projeto deverá ser desenvolvido considerando uma futura submissão às revistas:

- Expert Systems with Applications;
- Computers & Industrial Engineering;
- Engineering Applications of Artificial Intelligence;
- Quality Engineering;
- Empirical Software Engineering.

Priorize inicialmente Expert Systems with Applications e Computers & Industrial Engineering, verificando o escopo e as exigências editoriais vigentes antes de finalizar o manuscrito.

---

## 2. TÍTULO PROVISÓRIO DA PESQUISA

An Adaptive Multi-Objective Robust Optimization Framework for Token-Efficient AI Coding Agents Using Combined-Array Response Surface Methodology

Título em português:

Um framework adaptativo de otimização multiobjetivo robusta para eficiência de tokens em agentes de programação baseados em inteligência artificial utilizando metodologia de superfície de resposta com arranjos combinados.

Nome do framework:

MORSM-AI.

Não apresente a metodologia como inédita antes de realizar uma revisão bibliográfica adequada.

---

## 3. PROBLEMA CIENTÍFICO

Agentes de inteligência artificial utilizados no desenvolvimento de softwares podem apresentar elevado consumo de tokens e grande variabilidade de desempenho.

Esse consumo pode depender de fatores operacionais controláveis, características dos projetos, características das tarefas e fatores de ruído.

A pesquisa deverá investigar como determinar configurações operacionais que:

- Minimizem o consumo médio de tokens;
- Minimizem a variabilidade do consumo;
- Maximizem a qualidade funcional;
- Minimizem a variabilidade da qualidade;
- Maximizem a produtividade;
- Reduzam o retrabalho;
- Preservem a retenção de informações;
- Preservem compilação, segurança e integridade;
- Sejam menos sensíveis aos fatores de ruído;
- Apresentem capacidade de generalização.

O objetivo não é fazer a inteligência artificial simplesmente produzir respostas mais curtas.

O objetivo é maximizar a quantidade de trabalho correto realizado por unidade de recurso computacional consumido.

---

## 4. REGRAS CIENTÍFICAS INEGOCIÁVEIS

É completamente proibido:

- Inventar dados experimentais;
- Inventar referências bibliográficas;
- Inventar autores, DOI, resultados ou citações;
- Inventar consumo de tokens;
- Inventar resultados de compilação;
- Inventar resultados estatísticos;
- Inventar coeficientes de regressão;
- Inventar probabilidades de sucesso;
- Apresentar dados simulados como dados reais;
- Alterar critérios de avaliação após observar os resultados confirmatórios;
- Excluir resultados desfavoráveis sem justificativa documentada;
- Selecionar exclusivamente resultados positivos;
- Confundir correlação com causalidade;
- Confundir ausência de significância com equivalência;
- Confundir quantidade de perguntas com quantidade de trabalho realizado;
- Confundir limites da assinatura Claude com orçamento fixo de tokens;
- Confundir contexto compactado com tokens efetivamente economizados;
- Apresentar configurações preditas como ótimos experimentalmente comprovados;
- Utilizar resultados da validação externa para ajustar o modelo Static.

Resultados negativos também são resultados científicos válidos.

Dados simulados poderão ser utilizados exclusivamente para testar scripts, modelos matemáticos e infraestrutura.

Mantenha separação absoluta entre dados:

- Reais;
- Simulados;
- Pilotos;
- Modelagem;
- Validação interna;
- Validação externa;
- Aprendizado adaptativo.

Toda conclusão deverá ser rastreável aos dados que a sustentam.

---

## 5. VERIFICAÇÃO DO AMBIENTE

Antes de iniciar, examine a pasta atual e verifique:

- Sistema operacional;
- Versão do Claude Code;
- Versão do Python;
- Versão do Node.js;
- Disponibilidade do TypeScript;
- Disponibilidade do Git;
- Disponibilidade de ambientes virtuais;
- Disponibilidade de ferramentas de testes;
- Disponibilidade de compiladores;
- Disponibilidade do Codex;
- Disponibilidade de mecanismos de isolamento;
- Modalidade de autenticação do Claude Code;
- Recursos de telemetria disponíveis;
- Modelos efetivamente disponíveis;
- Flags da CLI suportadas;
- Hooks suportados;
- Possibilidade de retomada e isolamento de sessões;
- Recursos disponíveis de compactação.

Considere Windows e PowerShell como ambientes possíveis. Implemente compatibilidade multiplataforma sempre que tecnicamente viável.

Consulte as documentações oficiais:

https://code.claude.com/docs/en/cli-reference

https://code.claude.com/docs/en/monitoring-usage

https://code.claude.com/docs/en/hooks

https://code.claude.com/docs/en/costs

https://code.claude.com/docs/en/how-claude-code-works

https://code.claude.com/docs/en/settings

https://code.claude.com/docs/en/skills

https://developers.openai.com/codex/

https://agentskills.io/

Não invente comandos ou parâmetros.

Não altere a autenticação, não exponha credenciais e não habilite cobrança adicional sem autorização.

Gere:

- `environment_report.json`;
- `capabilities_report.md`;
- `limitations_register.md`;
- Arquivo de dependências com versões fixadas.

---

## 6. ARQUITETURA GERAL

O MORSM-AI deverá possuir seis subsistemas integrados.

### A. Research Laboratory

Responsável por:

- Benchmarks;
- Planejamento experimental;
- Execução dos experimentos;
- Coleta dos dados;
- Avaliação independente;
- Rastreabilidade científica.

### B. Mathematical Engine

Responsável por:

- Regressão;
- RSM;
- Arranjos combinados;
- Modelagem de média;
- Modelagem de variância;
- Modelagem de covariância;
- Análise de sensibilidade;
- Análise de convexidade;
- Otimização robusta multiobjetivo.

### C. MORSM-AI Static

Modelo congelado, destinado à validação científica e reprodução dos resultados.

### D. MORSM-AI Adaptive

Modelo capaz de incorporar novas experiências operacionais, monitorar erros preditivos e realizar recalibração controlada.

### E. Agent Integration

Responsável por:

- Skill automatizada;
- Middleware;
- Adaptadores;
- Seleção automática de configurações;
- Gerenciamento de contexto;
- Controle de risco.

### F. Scientific Reporting

Responsável por:

- Dashboard;
- Tabelas;
- Figuras;
- Equações;
- Relatórios;
- Manuscrito científico;
- Pacote de reprodução.

---

## 7. BENCHMARKS EXPERIMENTAIS

Desenvolva oito projetos pequenos, completos, independentes e representativos de diferentes problemas computacionais.

Não crie sistemas comerciais complexos.

Cada benchmark deverá conter:

- Requisitos funcionais;
- Regras de negócio;
- Estado inicial padronizado;
- Interfaces públicas previamente especificadas;
- Casos normais;
- Casos extremos;
- Testes independentes;
- Testes de regressão;
- Sequências padronizadas de tarefas;
- Cenários de ruído;
- Critérios de aceitação;
- Implementação de referência protegida do agente experimental.

Utilize preferencialmente interfaces CLI, persistência local, dependências reduzidas e ausência de serviços externos.

### GRUPO A — DESENVOLVIMENTO E MODELAGEM

#### Projeto 1 — StockManager

Linguagem: TypeScript.

Sistema de gerenciamento de estoque.

Funcionalidades:

1. Cadastro de produtos.
2. SKU único.
3. Entrada de estoque.
4. Saída de estoque.
5. Impedimento de estoque negativo.
6. Alertas de estoque mínimo.
7. Relatórios financeiros.
8. Persistência e exportação CSV.

Avalia integridade de dados, CRUD, cálculos, regras de negócio e compilação.

#### Projeto 2 — ScheduleManager

Linguagem: TypeScript.

Sistema de agendamentos.

Funcionalidades:

1. Cadastro de clientes.
2. Cadastro de serviços.
3. Criação de agendamentos.
4. Identificação de conflitos.
5. Consulta de disponibilidade.
6. Cancelamento.
7. Reagendamento.
8. Persistência local.

Avalia restrições temporais, dependências entre requisitos e raciocínio lógico.

#### Projeto 3 — DataAnalyzer

Linguagem: Python.

Sistema de processamento e análise de dados.

Funcionalidades:

1. Importação CSV.
2. Validação de colunas.
3. Tratamento de dados ausentes.
4. Limpeza de dados.
5. Estatística descritiva.
6. Identificação de valores extremos conforme regra definida.
7. Agrupamentos.
8. Exportação de resultados.

Avalia processamento de dados, precisão numérica, tratamento de exceções e algoritmos.

#### Projeto 4 — RouteOptimizer

Linguagem: Python.

Sistema simplificado de otimização de rotas.

Funcionalidades:

1. Cadastro de nós.
2. Cadastro de arestas.
3. Construção de grafos.
4. Cálculo de menores caminhos.
5. Restrições de capacidade ou distância.
6. Validação de soluções.
7. Comparação de alternativas.
8. Relatório de resultados.

Avalia implementação algorítmica, otimização combinatória e correção matemática.

### GRUPO B — VALIDAÇÃO EXTERNA

Os projetos deste grupo não poderão ser utilizados para ajustar o MORSM-AI Static.

#### Projeto 5 — OrderManager

Linguagem: TypeScript.

Sistema de pedidos e vendas.

Funcionalidades:

1. Cadastro de clientes.
2. Cadastro de produtos.
3. Criação de pedidos.
4. Aplicação de descontos.
5. Cálculo de valores.
6. Controle de status.
7. Cancelamentos e estornos.
8. Relatórios de vendas.

#### Projeto 6 — TaskManager

Linguagem: TypeScript.

Sistema de gerenciamento de tarefas.

Funcionalidades:

1. Cadastro de tarefas.
2. Prioridades.
3. Prazos.
4. Dependências.
5. Identificação de dependências circulares.
6. Ordenação de tarefas.
7. Controle de status.
8. Relatórios de execução.

#### Projeto 7 — AccessControl

Linguagem: TypeScript.

Sistema de controle de acesso.

Funcionalidades:

1. Cadastro de usuários fictícios.
2. Cadastro de papéis.
3. Definição de permissões.
4. Validação de acesso.
5. Privilégio mínimo.
6. Registro de ações.
7. Revogação de permissões.
8. Verificação de regras de segurança.

Utilize somente dados sintéticos e ambientes locais.

#### Projeto 8 — LogAnalyzer

Linguagem: Python.

Sistema de análise de registros.

Funcionalidades:

1. Importação de arquivos de log.
2. Validação do formato.
3. Filtragem de registros.
4. Agrupamento por eventos.
5. Identificação de erros.
6. Detecção de padrões.
7. Identificação de anomalias conforme regras predefinidas.
8. Geração de relatórios.

### REQUISITOS COMUNS

Cada projeto deverá possuir aproximadamente:

- 8 funcionalidades principais;
- 40 testes independentes;
- 8 a 12 tarefas sequenciais;
- Casos de implementação;
- Casos de correção;
- Casos de refatoração;
- Casos de manutenção;
- Casos de alteração de requisitos.

A quantidade de testes não deverá ser utilizada como substituta da quantidade de observações experimentais independentes.

Os oito projetos totalizarão aproximadamente 320 testes externos.

Inclua requisitos distribuídos ao longo das sessões para permitir investigação da retenção de informações e dos efeitos da compactação.

Crie também uma extensão de contexto longo para os benchmarks em que a compactação natural não ocorrer.

Essa extensão deverá representar atividades legítimas de manutenção, evolução e revisão do software, e não repetição artificial de conteúdo apenas para inflar o contexto.

---

## 8. QUESTÕES DE PESQUISA

Estruture o artigo considerando as seguintes perguntas.

RQ1 — Quais fatores controláveis influenciam significativamente o consumo de tokens e a qualidade funcional?

RQ2 — Quais fatores de ruído possuem maior influência sobre a variabilidade das respostas?

RQ3 — Existem interações relevantes entre fatores controláveis e fatores de ruído?

RQ4 — A RSM consegue predizer adequadamente o comportamento dos agentes de programação?

RQ5 — É possível reduzir simultaneamente o consumo médio e a variabilidade dos tokens?

RQ6 — A otimização robusta preserva a qualidade funcional, compilação e retenção de requisitos?

RQ7 — Em quais condições a compactação de contexto apresenta economia líquida?

RQ8 — A compactação modifica a sensibilidade do agente aos fatores de ruído?

RQ9 — A metodologia robusta apresenta vantagens sobre a RSM convencional e estratégias heurísticas?

RQ10 — O modelo Static generaliza para projetos inéditos?

RQ11 — O modelo Adaptive melhora o desempenho ao incorporar novas experiências?

RQ12 — A metodologia é transferível para outros agentes ou modelos de IA?

RQ13 — A economia operacional compensa o custo de desenvolvimento, experimentação e manutenção do otimizador?

---

## 9. FATORES CONTROLÁVEIS — X

Mapeie inicialmente os seguintes fatores.

| Código | Fator candidato | Baixo | Central | Alto |
|---|---|---|---|---|
| X1 | Orçamento de contexto adicional | 2.000 tokens | 6.000 tokens | 10.000 tokens |
| X2 | Limite de iterações | 6 | 12 | 18 |
| X3 | Tamanho-alvo do prompt | 150 tokens | 450 tokens | 750 tokens |
| X4 | Tamanho-alvo da resposta final | 100 tokens | 300 tokens | 500 tokens |
| X5 | Tarefas agrupadas por solicitação | 1 | 2 | 3 |
| X6 | Limiar de compactação | Baixo | Intermediário | Alto |

Fatores categóricos adicionais:

| Código | Fator |
|---|---|
| C1 | Política de compactação |
| C2 | Esforço de raciocínio |
| C3 | Estrutura do prompt |
| C4 | Modelo de IA |
| C5 | Uso de skills |
| C6 | Uso de subagentes |
| C7 | Estratégia de seleção de arquivos |
| C8 | Estratégia de verificação |

Não utilize todos os fatores simultaneamente na campanha inicial.

Priorize inicialmente:

- X1 — Orçamento de contexto adicional;
- X2 — Limite de iterações;
- C1 — Política de compactação.

Os demais fatores serão candidatos à triagem e ampliação sequencial.

Classifique cada fator conforme seja:

- Diretamente controlável;
- Aproximadamente controlável;
- Categórico;
- Discreto;
- Quantitativo;
- Observacional;
- Indisponível.

Não confunda um tamanho-alvo solicitado no prompt com um limite realmente imposto pela API ou CLI.

Registre valores planejados e efetivamente observados.

---

## 10. FATORES DE RUÍDO — Z

Mapeie os ruídos relacionados ao processo de programação assistida por IA.

### Ruídos das tarefas

- Complexidade;
- Ambiguidade;
- Variações semanticamente equivalentes na redação;
- Mudanças de requisitos;
- Interdependência de requisitos.

### Ruídos de contexto

- Histórico acumulado;
- Informações irrelevantes;
- Distribuição dos requisitos no histórico;
- Informações conflitantes;
- Estado inicial do cache.

### Ruídos do ambiente

- Tamanho do repositório;
- Documentação incompleta;
- Erros preexistentes;
- Dependências;
- Falhas de ferramentas;
- Instabilidade de conexão;
- Latência.

### Ruídos intrínsecos

- Aleatoriedade da geração;
- Variações nas decisões do agente;
- Estratégias espontâneas;
- Variações não observáveis do processamento.

Priorize os seguintes ruídos na campanha principal:

| Código | Fator | −1 | 0 | +1 |
|---|---|---|---|---|
| Z1 | Histórico inicial acumulado | 5.000 tokens | 25.000 tokens | 45.000 tokens |
| Z2 | Proporção de contexto irrelevante | 0% | 25% | 50% |

Esses níveis são provisórios e deverão ser calibrados nos pilotos.

A manipulação de Z1 e Z2 deverá ser independente na medida do possível.

Mantenha constantes as informações essenciais para concluir a tarefa, evitando que a alteração da proporção de conteúdo irrelevante elimine requisitos.

Diferencie:

- Histórico real de sessões;
- Histórico reconstruído;
- Contexto adicional fornecido;
- Contexto sintético;
- Contexto efetivamente processado.

Não considere esses mecanismos automaticamente equivalentes.

Quando determinado ruído não puder ser manipulado, registre-o como covariável, fator de bloco ou componente residual.

Não utilize como ruído exógeno uma variável que seja consequência do próprio tratamento.

Exemplos:

- Número de compactações realizadas;
- Número de arquivos relidos;
- Quantidade de chamadas de ferramentas;
- Retrabalho.

Esses elementos deverão ser respostas ou variáveis intermediárias.

---

## 11. CARACTERÍSTICAS GENERALIZÁVEIS — W

Para permitir a utilização em projetos inéditos, incorpore características observáveis dos projetos e tarefas.

Mapeie:

- W1 — Linhas de código;
- W2 — Quantidade de arquivos;
- W3 — Complexidade ciclomática;
- W4 — Quantidade de dependências;
- W5 — Quantidade de requisitos;
- W6 — Tipo de tarefa;
- W7 — Linguagem de programação;
- W8 — Qualidade da documentação;
- W9 — Cobertura inicial de testes;
- W10 — Dependências entre módulos;
- W11 — Criticidade da tarefa;
- W12 — Quantidade de módulos potencialmente afetados.

Essas características deverão ser obtidas antes da execução da tarefa.

Não utilize informações que somente ficam disponíveis após a conclusão como variáveis preditoras operacionais.

Comece com uma ou duas características W prioritárias, selecionadas com justificativa e validação interna.

Não ajuste dezenas de coeficientes associados às características de projetos utilizando apenas quatro projetos de treinamento.

Diferencie características fixas do projeto e características variáveis por tarefa.

Evite confundimento entre:

- Linguagem;
- Identidade do projeto;
- Complexidade;
- Tamanho do repositório.

---

## 12. VARIÁVEIS DE RESPOSTA

### Respostas primárias

| Código | Resposta | Objetivo |
|---|---|---|
| Y1 | Consumo total de tokens | Minimizar |
| Y2 | Qualidade funcional | Maximizar |
| Y3 | Tarefas concluídas corretamente | Maximizar |
| Y4 | Retenção de requisitos | Maximizar |
| Y5 | Retrabalho | Minimizar |
| Y6 | Sucesso de compilação ou execução | Maximizar |

### Respostas complementares

Registre também:

- Tempo total;
- Custo monetário observado ou estimado;
- Tokens de entrada;
- Tokens de saída;
- Tokens de leitura de cache;
- Tokens de criação de cache;
- Tokens associados à compactação;
- Número de compactações;
- Chamadas de ferramentas;
- Arquivos relidos;
- Erros de compilação;
- Erros de execução;
- Tentativas de correção;
- Testes aprovados;
- Testes críticos aprovados;
- Regressões;
- Vulnerabilidades detectadas;
- Tamanho da resposta final;
- Requisitos esquecidos;
- Solicitações adicionais;
- Consumo até a primeira solução correta;
- Consumo da própria skill;
- Tempo de execução do middleware.

Registre a disponibilidade e a procedência de cada métrica.

Não substitua dados ausentes por zero.

---

## 13. INDICADORES DE EFICIÊNCIA

Implemente os seguintes indicadores.

### Eficiência produtiva

ETA = tarefas concluídas corretamente / tokens totais × 1.000.000.

### Consumo por tarefa correta

CTC = tokens totais / tarefas concluídas corretamente.

Inclua no numerador os tokens consumidos em tarefas que falharam.

### Economia percentual

EC = (1 − T_otimizado / T_baseline) × 100.

### Redução da variância

RV = (1 − Var_otimizado / Var_baseline) × 100.

### Ganho de produtividade

GP = (ETA_otimizado / ETA_baseline − 1) × 100.

### Taxa de retenção

TRI = requisitos preservados corretamente / requisitos avaliados × 100.

### Economia líquida

EL = consumo baseline − consumo completo do sistema otimizado.

Inclua os custos de:

- Compactação;
- Recuperação de contexto;
- Retrabalho;
- Chamadas adicionais;
- Skill;
- Middleware, quando houver consumo de IA.

Evite dupla contagem.

Quando o denominador de uma razão for zero, trate o indicador matematicamente de forma adequada, sem produzir resultados artificiais.

---

## 14. AVALIAÇÃO INDEPENDENTE DA QUALIDADE

Crie uma infraestrutura de avaliação externa aos agentes experimentais.

Os testes independentes deverão ser congelados antes da campanha confirmatória.

O agente experimental não poderá:

- Alterar os testes externos;
- Ler soluções de referência;
- Alterar resultados;
- Acessar dados de outros ensaios;
- Modificar critérios de avaliação;
- Acessar resultados futuros;
- Desabilitar verificações obrigatórias.

Implemente isolamento real por permissões, processos separados ou ambientes isolados.

Uma pasta diferente, por si só, não constitui isolamento suficiente.

Utilize hashes SHA-256 para verificar a integridade dos artefatos.

### Qualidade funcional

Q = 100 × Σ(wj × Sj) / Σwj.

Em que:

- wj representa o peso do requisito;
- Sj representa seu atendimento;
- Os pesos são definidos previamente.

Agrupe os testes por requisito funcional, evitando favorecer funcionalidades apenas porque possuem mais casos de teste.

### Avaliação TypeScript

- Compilação;
- Testes unitários;
- Testes de integração;
- Testes funcionais;
- Verificação de tipos;
- Análise estática;
- Integridade dos dados.

### Avaliação Python

- Validação de sintaxe;
- Importação dos módulos;
- Execução;
- Testes unitários;
- Testes de integração;
- Verificação de tipos, quando aplicável;
- Análise estática.

Não trate compilação TypeScript e validação Python como métricas tecnicamente idênticas.

Utilize uma métrica comum de prontidão para execução e mantenha os resultados específicos separados.

Registre testes não executados separadamente de testes efetivamente reprovados.

A ausência de execução não constitui comprovação de qualidade.

---

## 15. INSTRUMENTAÇÃO E COLETA DE TOKENS

Utilize prioritariamente mecanismos oficialmente documentados:

- Claude Code CLI;
- Saída JSON;
- Saída stream-JSON;
- Agent SDK;
- OpenTelemetry;
- Hooks;
- Eventos locais autorizados.

Verifique quais mecanismos estão disponíveis na versão instalada.

Registre:

- Experiment ID;
- Project ID;
- Workload ID;
- Task ID;
- Session ID;
- Request ID;
- Modelo;
- Versão do agente;
- Timestamp;
- Tokens de entrada;
- Tokens de saída;
- Tokens associados ao cache;
- Duração;
- Custo;
- Eventos de compactação;
- Chamadas de ferramentas;
- Status de execução.

Implemente:

- Deduplicação de eventos;
- Validação dos schemas;
- Controle de métricas acumuladas;
- Detecção de dados incompletos;
- Reconciliação entre fontes de telemetria;
- Recuperação após interrupções.

Diferencie tokens processados, custo monetário e utilização da assinatura.

A métrica primária de consumo deverá possuir uma definição formal, documentada e consistente com as fontes de telemetria.

Não realize soma indiscriminada de métricas provenientes de fontes diferentes.

Se determinada categoria de consumo já estiver incluída no total, não a some novamente.

Não armazene credenciais, segredos ou conteúdo privado desnecessário.

---

## 16. INVESTIGAÇÃO DO /COMPACT

A compactação deverá constituir uma parte central da pesquisa.

Compare inicialmente:

- Compactação padrão;
- Compactação antecipada e estruturada;
- Sessão sem compactação, quando tecnicamente viável;
- Reinicialização com resumo externo, como tratamento adicional.

Não trate resumo externo e compactação nativa como mecanismos equivalentes.

Utilize recursos como PreCompact e PostCompact quando suportados.

Registre:

- Contexto antes da compactação;
- Contexto depois da compactação;
- Momento da intervenção;
- Estratégia utilizada;
- Tamanho do resumo;
- Consumo da compactação, quando observável;
- Requisitos preservados;
- Requisitos esquecidos;
- Arquivos relidos;
- Retrabalho posterior;
- Efeito sobre a compilação;
- Efeito sobre a qualidade;
- Economia líquida.

Diferencie a condição de compactação atribuída experimentalmente da compactação que realmente ocorreu.

A análise principal deverá respeitar o tratamento atribuído, com análises complementares de aderência ao tratamento.

Não compare diretamente sessões que compactaram com sessões que não compactaram sem considerar o confundimento por complexidade e tamanho do histórico.

Avalie a compactação sobre sessões comparáveis, utilizando checkpoints e randomização quando viável.

Separe dois limites de contabilização:

1. Consumo após o checkpoint inicial, representando o custo marginal da execução.
2. Consumo completo, incluindo a construção ou recuperação do histórico.

Não alegue economia de ponta a ponta utilizando somente o consumo marginal.

Caso os projetos não produzam compactação, utilize workloads legítimos de contexto longo.

Caso o tratamento não seja tecnicamente implementável, documente a limitação.

---

## 17. PLANEJAMENTO DE EXPERIMENTOS

Utilize uma estratégia experimental sequencial.

### Fase 0 — Infraestrutura

Antes de executar chamadas experimentais à IA:

- Valide o ambiente;
- Construa os benchmarks;
- Congele os requisitos;
- Crie os testes externos;
- Valide a instrumentação com fixtures;
- Valide os cálculos matemáticos;
- Valide o banco de dados;
- Valide os mecanismos de isolamento;
- Teste o executor;
- Teste o gerador de relatórios.

### Fase 1 — Piloto

Execute inicialmente oito ensaios:

- Dois por projeto do grupo A;
- Uma configuração convencional;
- Uma configuração candidata de baixo consumo.

Esses ensaios servirão para calibrar níveis, verificar telemetria, identificar limitações e estimar preliminarmente a variabilidade.

Não utilize o piloto como evidência confirmatória de superioridade.

### Fase 2 — Arranjo combinado

Construa um Combined Array Design utilizando:

- Dois fatores controláveis quantitativos;
- Dois fatores de ruído quantitativos;
- Uma estratégia categórica de compactação.

O modelo inicial deverá permitir estimar:

- Intercepto;
- Efeitos lineares de X;
- Termos quadráticos de X;
- Interação entre X;
- Efeitos lineares de Z;
- Interações X × Z;
- Efeito da compactação;
- Interações compactação × X;
- Interações compactação × Z.

O modelo básico contém 17 coeficientes antes da inclusão de blocos e características adicionais.

Considere:

- D-optimal design;
- Ds-optimal design;
- I-optimal design;
- Arranjos cruzados;
- CCD;
- Delineamentos mistos.

Priorize a estimação das interações controle × ruído.

Proponha inicialmente 64 ensaios distribuídos entre os quatro projetos do grupo A.

Inclua replicações independentes em diferentes regiões do espaço experimental.

Verifique:

- Posto da matriz experimental;
- Número de parâmetros;
- Graus de liberdade;
- Número de condição;
- VIF;
- Aliasing;
- Eficiência D;
- Precisão dos coeficientes;
- Variância de predição;
- Capacidade de estimação do erro puro;
- Falta de ajuste, quando estimável.

Se os 64 ensaios forem insuficientes, proponha uma ampliação sequencial fundamentada.

A quantidade definitiva deverá depender da variabilidade experimental e da capacidade de estimação.

### Fase 3 — Validação externa Static

Reserve integralmente os projetos do grupo B.

Utilize:

- 4 projetos;
- 6 cenários de tarefas e ruídos por projeto;
- 4 métodos concorrentes.

Total inicial:

4 × 6 × 4 = 96 execuções.

### Fase 4 — Validação Adaptive

Após finalizar a validação do modelo Static, utilize novos cenários que não participaram do ajuste ou da validação anterior.

Proponha inicialmente:

- 4 projetos;
- 6 novos cenários cronologicamente ordenados;
- 2 métodos: Static e Adaptive.

Total inicial:

4 × 6 × 2 = 48 execuções.

A versão Adaptive deverá ser avaliada prospectivamente, sem acesso a resultados futuros.

### Campanha preliminar

| Etapa | Execuções |
|---|---|
| Piloto | 8 |
| Modelagem robusta | 64 |
| Validação externa Static | 96 |
| Validação Adaptive | 48 |
| Total | 216 |

Esse total não inclui possíveis replicações adicionais, experimentos específicos de compactação ou transferência entre plataformas.

Dimensione a amostra definitiva com base na variabilidade observada e nas hipóteses principais.

---

## 18. UNIDADE EXPERIMENTAL E ALEATORIZAÇÃO

Defina como unidade experimental uma execução independente de um workload padronizado sob uma configuração atribuída.

Não trate como independentes:

- Testes da mesma sessão;
- Chamadas de ferramentas da mesma sessão;
- Solicitações dependentes do mesmo histórico;
- Requisições internas de um mesmo ensaio.

Implemente:

- Aleatorização dos tratamentos;
- Replicações independentes;
- Bloqueio por projeto;
- Bloqueio por período, quando necessário;
- Identificação de versões;
- Controle do estado inicial;
- Controle ou registro do cache;
- Registro de falhas.

Congele os commits iniciais.

Cada ensaio deverá começar de uma cópia independente do estado inicial correspondente.

Não reutilize soluções de experimentos anteriores.

Preserve a unidade de análise adequada nos testes estatísticos, intervalos de confiança e procedimentos de bootstrap.

---

## 19. MODELO RSM CONVENCIONAL

Implemente como referência:

Y(X) = β₀ + bᵀX + XᵀBX + ε.

Ajuste:

- Efeitos lineares;
- Efeitos quadráticos;
- Interações;
- ANOVA;
- Coeficientes;
- Intervalos de confiança;
- Análise de resíduos;
- Métricas de predição.

Essa metodologia servirá como baseline matemático.

---

## 20. MODELO RSM ROBUSTO COM ARRANJO COMBINADO

Implemente:

Y(X,Z) = β₀ + bᵀX + XᵀBX + γᵀZ + XᵀΔZ + ε.

Em que:

- X representa fatores controláveis;
- Z representa fatores de ruído;
- B representa a superfície quadrática dos controles;
- γ representa os efeitos dos ruídos;
- Δ representa as interações controle × ruído;
- ε representa variabilidade residual.

Estenda para características generalizáveis e compactação:

Y(X,Z,W,c) = β₀ + bᵀX + XᵀBX + γᵀZ + XᵀΔZ + φᵀW + XᵀΛW + τc + cuᵀX + cvᵀZ + u_projeto + ε.

Não force a utilização de todos os termos sem quantidade suficiente de observações.

Respeite o princípio da hierarquia dos modelos.

Utilize modelos de efeitos mistos quando estatisticamente apropriados.

Com poucos projetos, considere efeitos de bloco fixos e análises de sensibilidade. Não alegue estimação precisa de uma distribuição populacional de projetos com evidência insuficiente.

---

## 21. DERIVAÇÃO DA SUPERFÍCIE DA MÉDIA

Para o modelo linear nos ruídos:

Y(X,Z) = m(X) + a(X)ᵀZ + ε.

Em que:

m(X) = β₀ + bᵀX + XᵀBX.

a(X) = γ + ΔᵀX.

Se E[Z] = 0 e E[ε|X,Z] = 0:

μY(X) = β₀ + bᵀX + XᵀBX.

Para média não nula dos ruídos:

μY(X) = m(X) + a(X)ᵀμZ.

Implemente essas derivações automaticamente para cada resposta compatível com o modelo.

Considere distribuições condicionais dos ruídos quando dependerem das características W.

---

## 22. DERIVAÇÃO DA SUPERFÍCIE DA VARIÂNCIA

Considerando matriz de covariância dos ruídos ΣZ e variância residual constante:

Var[Y|X] = (γ + ΔᵀX)ᵀΣZ(γ + ΔᵀX) + σε².

Expanda:

Var[Y|X] = θ₀ + dᵀX + XᵀDX.

Em que:

θ₀ = γᵀΣZγ + σε².

d = 2ΔΣZγ.

D = ΔΣZΔᵀ.

Implemente automaticamente:

- Matriz ΣZ;
- Matriz Δ;
- Vetor γ;
- Coeficientes da superfície da variância;
- Equação expandida;
- Equação matricial;
- Predições;
- Superfícies gráficas;
- Intervalos de incerteza.

Não utilize automaticamente a distribuição artificial do DOE como distribuição operacional real dos ruídos.

Considere três alternativas:

1. Distribuição empírica observada em utilização real.
2. Distribuição de referência explicitamente definida.
3. Conjunto de cenários robustos quando não houver distribuição confiável.

Realize análise de sensibilidade às probabilidades e covariâncias dos ruídos.

---

## 23. VARIÂNCIA RESIDUAL NÃO CONSTANTE

Investigue a hipótese de heterocedasticidade.

Quando houver evidência e replicações suficientes, considere:

log[σε²(X)] = α₀ + hᵀX + XᵀAX.

A variância total será:

Var[Y|X] = a(X)ᵀΣZa(X) + exp(α₀ + hᵀX + XᵀAX).

Compare essa abordagem com:

- Variância residual constante;
- Dual Response Surface Methodology;
- Ajuste empírico de superfícies de dispersão;
- Modelos heterocedásticos adequados.

Não ajuste modelos de variância complexos sem quantidade suficiente de replicações independentes.

Diferencie:

- Variabilidade explicada pelos ruídos;
- Variabilidade residual;
- Incerteza na estimação dos coeficientes;
- Incerteza preditiva em projetos inéditos.

---

## 24. EXTENSÃO COM RUÍDOS QUADRÁTICOS

Quando os dados justificarem, considere:

Y(X,Z) = β₀ + bᵀX + XᵀBX + γᵀZ + XᵀΔZ + ZᵀCZ + ε.

Para ruídos centrados:

μY(X) = m(X) + tr(CΣZ).

Para ruídos gaussianos centrados e hipóteses adequadas:

Var[Y|X] = a(X)ᵀΣZa(X) + 2tr(CΣZCΣZ) + σε².

Para distribuições não gaussianas, utilize momentos apropriados ou integração numérica.

Não considere essa extensão obrigatória.

Sua utilização deverá ser fundamentada pela adequação experimental.

---

## 25. ANÁLISE MULTIVARIADA E COVARIÂNCIA

Para múltiplas respostas:

Y(X,Z) = m(X) + G(X)Z + ε.

Implemente:

ΣY(X) = G(X)ΣZG(X)ᵀ + Σε(X).

Avalie especialmente:

- Covariância entre tokens e qualidade;
- Covariância entre tokens e retrabalho;
- Covariância entre retenção e qualidade;
- Covariância entre tempo e consumo;
- Correlação entre respostas.

Verifique a validade das matrizes de covariância e sua condição positiva semidefinida.

Considere PCA como ferramenta exploratória complementar quando útil.

Não substitua automaticamente respostas interpretáveis por componentes principais sem justificativa.

Para respostas limitadas ou binárias, utilize modelos probabilísticos adequados e estime momentos marginais por integração ou simulação de Monte Carlo.

---

## 26. HESSIANAS E ANÁLISE DE CONVEXIDADE

Para a superfície quadrática da média:

Hμ = 2B.

Para a variância derivada:

Hvar = 2ΔΣZΔᵀ.

Calcule:

- Matrizes Hessianas;
- Autovalores;
- Autovetores;
- Posto;
- Determinante;
- Número de condição;
- Pontos estacionários;
- Direções de curvatura;
- Regiões de mínimo;
- Regiões de máximo;
- Pontos de sela.

Classifique as superfícies em:

- Estritamente convexas;
- Convexas;
- Estritamente côncavas;
- Côncavas;
- Indefinidas;
- Constantes ou degeneradas.

Demonstre matematicamente a propriedade:

Hvar é positiva semidefinida quando ΣZ é uma matriz de covariância válida, os ruídos entram linearmente, suas covariâncias não dependem de X e a variância residual é constante.

Não estenda essa conclusão indiscriminadamente à formulação heterocedástica ou a modelos probabilísticos não lineares.

Para B invertível:

X* = −(1/2)B⁻¹b.

Verifique se o ponto estacionário pertence à região experimental.

Utilize a região de busca correspondente ao delineamento efetivamente utilizado.

Não imponha restrições esféricas ou elipsoidais sem justificativa.

---

## 27. ANÁLISE DE SENSIBILIDADE AOS RUÍDOS

Implemente:

∇ZY = γ + ΔᵀX.

Para o modelo com compactação:

a(X,c) = γ + ΔᵀX + cv.

Identifique quais configurações reduzem a sensibilidade aos fatores de ruído.

Para ruídos independentes:

Vk(X) = ak(X)² × Var[Zk].

Participação relativa:

Pk(X) = Vk(X) / Var[Y|X] × 100.

Para ruídos correlacionados, considere termos de covariância e métodos adequados de atribuição, como efeitos de Shapley, quando justificável.

Gere gráficos de:

- Sensibilidade por ruído;
- Sensibilidade antes e depois da otimização;
- Interações controle × ruído;
- Decomposição da variância;
- Importância dos fatores;
- Efeito da política de compactação.

Não prometa eliminar os ruídos intrínsecos da IA.

O objetivo é reduzir a sensibilidade das respostas às perturbações identificadas.

---

## 28. OTIMIZAÇÃO MULTIOBJETIVO ROBUSTA

Implemente a formulação principal:

Minimizar simultaneamente:

F1(X) = μT(X).

F2(X) = Var[T|X].

F3(X) = −μQ(X).

F4(X) = Var[Q|X].

Em que:

- T representa consumo de tokens;
- Q representa qualidade funcional.

Considere restrições:

- Qualidade mínima;
- Retenção mínima;
- Probabilidade aceitável de sucesso;
- Testes críticos;
- Segurança;
- Integridade;
- Limites experimentais;
- Parâmetros efetivamente disponíveis.

Implemente adicionalmente:

Minimizar μT(X) + λσT(X).

Sujeito a restrições probabilísticas de qualidade e sucesso.

Considere:

P(Q ≥ Qmín) ≥ 1 − α.

Essas probabilidades deverão ser sustentadas por modelos adequados e quantidades de dados suficientes.

Avalie:

- Incerteza dos coeficientes;
- Variabilidade dos ruídos;
- Risco de falha;
- Caudas de distribuição;
- Quantis;
- Cenários desfavoráveis;
- CVaR, quando houver dados suficientes.

### Métodos de comparação

Implemente:

1. Desirability de Derringer e Suich.
2. Método ε-restrito.
3. NSGA-II.
4. Enumeração de configurações discretas.
5. Programação quadrática ou não linear quando apropriada.
6. Otimização por cenários.
7. Otimização Bayesiana como comparador opcional.

Não utilize NSGA-II sem verificar se métodos mais simples resolvem adequadamente o problema.

Compare métodos utilizando:

- Mesmo domínio;
- Mesmas funções;
- Mesmas restrições;
- Mesmo orçamento experimental;
- Critérios de convergência documentados.

Para otimização de quatro objetivos, considere hipervolume, diversidade das soluções e estabilidade das fronteiras.

Apresente soluções não dominadas e critérios transparentes de escolha da configuração final.

Congele os critérios de escolha antes da validação externa.

---

## 29. ANÁLISE ESTATÍSTICA

Implemente automaticamente:

- Estatísticas descritivas;
- Histogramas;
- Boxplots;
- Correlações;
- ANOVA;
- Efeitos principais;
- Interações;
- Coeficientes;
- Erros-padrão;
- Intervalos de confiança;
- R²;
- R² ajustado;
- R² predito, quando aplicável;
- RMSE;
- MAE;
- PRESS;
- VIF;
- Lack of Fit;
- Erro puro;
- Diagnóstico de resíduos;
- Heterocedasticidade;
- Observações influentes;
- Capacidade preditiva externa.

Utilize modelos apropriados para cada resposta:

- RSM quadrática para respostas contínuas compatíveis;
- Log-RSM quando justificável;
- Modelos binomiais para proporções;
- Regressão logística para sucesso ou falha;
- Modelos de contagem para retrabalho;
- Modelos mistos quando houver estrutura hierárquica;
- Métodos robustos quando adequados.

Não force mínimos quadrados em respostas para as quais suas hipóteses sejam inadequadas.

Realize análise de sensibilidade às decisões estatísticas.

Controle multiplicidade quando realizar numerosas inferências.

Priorize tamanhos de efeito e intervalos de confiança, não apenas p-valores.

---

## 30. TESTE DE NÃO INFERIORIDADE

A pesquisa deverá verificar se a economia de tokens compromete a qualidade funcional.

Defina:

D = Q_otimizado − Q_baseline.

Hipóteses:

H₀: D ≤ −Δ.

H₁: D > −Δ.

Considere inicialmente uma margem candidata de 2 pontos percentuais.

Justifique e congele a margem antes dos experimentos confirmatórios.

Utilize comparações pareadas por workload e procedimentos estatísticos compatíveis com a estrutura hierárquica dos dados.

Não aceite perdas deliberadas em requisitos críticos de segurança e integridade.

Uma diferença não significativa não constitui evidência de não inferioridade.

Se os dados forem insuficientes, apresente o resultado como inconclusivo.

---

## 31. MÉTODOS CONCORRENTES

Compare inicialmente quatro estratégias.

### M0 — Baseline convencional

Claude Code com utilização padrão.

Não construa um baseline artificialmente ineficiente.

### M1 — Heurística de economia

Boas práticas sem otimização matemática:

- Prompts objetivos;
- Contexto direcionado;
- Respostas concisas;
- Verificação por testes;
- Gerenciamento básico de sessões.

### M2 — RSM convencional

Configuração determinada pela otimização das respostas médias, sem modelagem explícita da robustez aos ruídos.

### M3 — MORSM-AI Static

Configuração determinada pela metodologia robusta proposta.

### M4 — MORSM-AI Adaptive

Configuração determinada pela metodologia robusta com atualização controlada a partir de novas experiências.

Quando viável, acrescente uma comparação com busca aleatória ou otimização Bayesiana utilizando orçamento experimental equivalente.

Todas as estratégias deverão possuir:

- Mesmos requisitos;
- Mesmos ambientes;
- Critérios de qualidade equivalentes;
- Limites comuns de segurança;
- Avaliação independente.

---

## 32. MORSM-AI STATIC

Desenvolva uma versão completamente congelada.

Ela deverá possuir:

- Coeficientes fixados;
- Transformações fixadas;
- Variáveis selecionadas;
- Critérios de decisão;
- Distribuições de ruído;
- Região de validade;
- Configurações de referência;
- Restrições;
- Limites de risco;
- Identificação da versão;
- Hash dos arquivos.

Implemente validação cruzada por projeto utilizando exclusivamente o grupo A.

Após selecionar o modelo final, execute:

FREEZE MODEL.

O sistema deverá gerar:

- `static_model.json`;
- `static_model_coefficients.csv`;
- `static_model_card.md`;
- `static_validation_protocol.json`;
- `static_model.sha256`.

Após o congelamento, nenhuma observação do grupo B poderá alterar o modelo.

Caso seja necessário alterar o modelo após acessar a validação externa, registre uma nova versão exploratória e utilize outro conjunto independente para confirmação.

O modelo Static será a principal evidência científica de generalização.

---

## 33. MORSM-AI ADAPTIVE

Desenvolva uma versão adaptativa independente da versão Static.

Inicialize o Adaptive com uma cópia do modelo Static validado.

O Adaptive deverá:

1. Receber novas solicitações.
2. Caracterizar a tarefa.
3. Identificar fatores controláveis e ruídos.
4. Predizer consumo e qualidade.
5. Selecionar configurações robustas.
6. Executar tarefas autorizadas.
7. Coletar resultados.
8. Comparar valores previstos e observados.
9. Detectar mudanças no comportamento.
10. Avaliar necessidade de recalibração.
11. Atualizar modelos candidatos.
12. Validar os candidatos.
13. Promover ou rejeitar novas versões.

### Erros de predição

eT = T_real − T_predito.

eQ = Q_real − Q_predito.

Implemente monitoramento de:

- Erro médio;
- Erro absoluto;
- RMSE acumulado;
- Alterações de distribuição;
- Drift;
- Alterações de versão do agente;
- Alterações no comportamento dos ruídos;
- Redução da qualidade;
- Aumento do consumo.

Considere métodos como:

- EWMA;
- CUSUM;
- Janelas móveis;
- Atualização ponderada;
- Regressão recursiva;
- Modelos bayesianos;
- Recalibração periódica.

Escolha métodos proporcionais à quantidade e qualidade dos dados.

Não considere dados observacionais como experimentos aleatorizados.

Não atualize automaticamente o modelo de forma irrestrita após cada solicitação.

### Validação adaptativa

Utilize avaliação prequential:

1. Fazer a previsão.
2. Registrar a previsão.
3. Executar a tarefa.
4. Observar o resultado.
5. Avaliar o erro.
6. Somente depois permitir a atualização.

Compare Static e Adaptive em tarefas equivalentes, cronologicamente organizadas e inéditas.

Quando viável, utilize um mecanismo de champion–challenger.

O modelo em produção será o champion.

Modelos candidatos serão challengers.

Promova um challenger somente após comprovar critérios mínimos de desempenho e qualidade.

Implemente rollback.

Não altere os artefatos da versão Static.

Registre o custo de cada recalibração e o consumo adicional de exploração.

---

## 34. GENERALIZAÇÃO PARA PROJETOS INÉDITOS

A configuração operacional deverá ser definida como uma política:

X* = π(W).

O agente deverá considerar as características observáveis da nova tarefa.

Implemente detecção de extrapolação por:

- Limites individuais;
- Características categóricas desconhecidas;
- Distância de Mahalanobis;
- Covariância regularizada;
- Distância a pontos experimentais;
- Incerteza preditiva;
- Região de validade dos modelos.

Distância de Mahalanobis:

DM(W) = √[(W − μW)ᵀΣW⁻¹(W − μW)].

Calibre os limiares utilizando dados de desenvolvimento.

Não utilize Mahalanobis como garantia absoluta de validade.

Para tarefas fora do domínio:

- Utilize configuração conservadora;
- Informe a baixa confiabilidade da predição;
- Considere calibração adicional autorizada;
- Evite recomendações agressivas de redução de recursos.

Não alegue generalização universal com apenas oito projetos.

Diferencie generalização:

- Entre tarefas;
- Entre projetos;
- Entre linguagens;
- Entre ruídos;
- Entre modelos;
- Entre agentes;
- Ao longo do tempo.

---

## 35. TRANSFERÊNCIA ENTRE AGENTES

Desenvolva adaptadores independentes.

### Adaptador principal

Claude Code.

### Adaptador secundário

Codex.

### Adaptadores futuros

- Gemini CLI;
- Agentes open source;
- Outros modelos disponíveis.

Crie uma interface padronizada para:

- Caracterização da tarefa;
- Configuração operacional;
- Execução;
- Telemetria;
- Avaliação;
- Retorno dos resultados.

Não assuma que parâmetros com nomes semelhantes possuem exatamente o mesmo comportamento em plataformas diferentes.

Considere três níveis de transferência:

- Zero-shot: modelo sem reajuste;
- Calibração: atualização de poucos parâmetros;
- Reajuste completo.

A transferência entre agentes deverá constituir uma etapa adicional, condicionada à disponibilidade e ao orçamento autorizado.

---

## 36. SKILL AUTOMATIZADA

Crie uma skill denominada:

`morsm-ai`

A skill deverá possuir um arquivo `SKILL.md` seguindo os padrões suportados pelos agentes.

Ela deverá funcionar como interface para o motor matemático local.

Modos de operação:

### Static

Utilizar o modelo congelado.

### Adaptive

Utilizar a política adaptativa validada.

### Recommend

Recomendar parâmetros sem executar chamadas adicionais.

### Auto

Executar tarefas dentro das permissões e limites previamente autorizados.

### Observe

Coletar métricas sem modificar a configuração do agente.

### Research

Executar protocolos experimentais controlados.

### Safe

Utilizar configurações conservadoras quando a tarefa estiver fora do domínio.

A skill deverá orientar:

- Seleção de contexto;
- Leitura direcionada de arquivos;
- Preservação de requisitos;
- Gerenciamento de sessões;
- Compactação, quando apropriada;
- Controle de iterações;
- Verificações determinísticas;
- Redução de respostas desnecessariamente extensas;
- Consulta ao motor matemático.

Não carregue instruções gigantescas em todas as sessões.

Utilize progressive disclosure: instruções mínimas e recursos adicionais sob demanda.

Meça o consumo da própria skill.

Não utilize outra IA para executar operações matemáticas que podem ser realizadas localmente.

Não confunda capacidades da skill com parâmetros que precisam ser definidos por um middleware antes de iniciar a sessão.

---

## 37. MIDDLEWARE E AGENTE MORSM-AI

Implemente um executável local que possa receber qualquer solicitação de desenvolvimento de software.

Fluxo:

1. Receber a solicitação.
2. Inspecionar localmente o projeto.
3. Extrair características W.
4. Identificar fatores de ruído Z observáveis.
5. Consultar o domínio de validade.
6. Selecionar o modelo Static ou Adaptive.
7. Construir o problema de otimização.
8. Selecionar uma configuração robusta.
9. Verificar restrições de risco.
10. Preparar a solicitação.
11. Executar o agente autorizado.
12. Coletar telemetria.
13. Executar testes.
14. Registrar os resultados.
15. Atualizar o histórico.
16. Avaliar necessidade de recalibração.

Crie uma interface de linha de comando própria.

Exemplos de comandos que deverão ser implementados no projeto, e não presumidos como comandos existentes:

- `morsm inspect`
- `morsm doctor`
- `morsm plan`
- `morsm experiment`
- `morsm analyze`
- `morsm optimize`
- `morsm validate`
- `morsm freeze`
- `morsm recommend`
- `morsm run`
- `morsm adapt`
- `morsm report`
- `morsm dashboard`
- `morsm resume`

Crie documentação e testes para cada comando implementado.

---

## 38. BANCO DE DADOS

Utilize SQLite como base principal.

Mantenha dados brutos em formatos adequados, como JSONL.

Crie entidades para:

- Projects;
- Workloads;
- Tasks;
- Experiments;
- Factors;
- Noise scenarios;
- Sessions;
- Requests;
- Token events;
- Compactions;
- Tool calls;
- Builds;
- Test results;
- Quality;
- Retention;
- Costs;
- Model versions;
- Optimization results;
- Validation results;
- Adaptive updates.

Permita exportação em:

- CSV;
- XLSX;
- Parquet, quando conveniente;
- JSON.

Crie um dicionário completo de dados.

Implemente integridade referencial, rastreabilidade e prevenção de duplicidades.

---

## 39. ESTRUTURA DE DIRETÓRIOS

Organize aproximadamente desta maneira:

```text
MORSM-AI/
├── README.md
├── CLAUDE.md
├── AGENTS.md
├── pyproject.toml
├── requirements.lock
├── config/
│   ├── research.yaml
│   ├── factors.yaml
│   ├── noise.yaml
│   ├── objectives.yaml
│   └── budget.yaml
├── research/
│   ├── protocol/
│   ├── hypotheses/
│   ├── literature/
│   └── preregistration/
├── benchmarks/
│   ├── development/
│   │   ├── stockmanager/
│   │   ├── schedulemanager/
│   │   ├── dataanalyzer/
│   │   └── routeoptimizer/
│   └── holdout/
│       ├── ordermanager/
│       ├── taskmanager/
│       ├── accesscontrol/
│       └── loganalyzer/
├── evaluator/
│   ├── independent_tests/
│   ├── reference_solutions/
│   └── quality/
├── experiment/
│   ├── runner/
│   ├── design/
│   ├── randomization/
│   └── scenarios/
├── telemetry/
│   ├── collector/
│   ├── hooks/
│   └── parsers/
├── morsm/
│   ├── screening/
│   ├── rsm/
│   ├── robust/
│   ├── covariance/
│   ├── convexity/
│   ├── sensitivity/
│   ├── optimization/
│   ├── static/
│   ├── adaptive/
│   ├── generalization/
│   └── adapters/
├── models/
│   ├── static/
│   └── adaptive/
├── data/
│   ├── raw/
│   ├── processed/
│   ├── simulated/
│   └── experiments.db
├── skills/
│   └── morsm-ai/
│       ├── SKILL.md
│       ├── scripts/
│       └── references/
├── dashboard/
├── reports/
│   ├── figures/
│   ├── tables/
│   ├── equations/
│   └── validation/
├── manuscript/
│   ├── english/
│   ├── portuguese/
│   ├── bibliography/
│   └── supplementary/
├── tests/
└── scripts/
```

A estrutura representa uma arquitetura proposta.

Simplifique quando necessário, evitando criação de arquivos vazios ou módulos redundantes.

Mantenha os recursos protegidos do avaliador fora do alcance real dos processos experimentais.

---

## 40. DASHBOARD ANALÍTICO

Desenvolva um dashboard local utilizando Streamlit e Plotly ou tecnologias equivalentes.

O dashboard deverá apresentar:

### Página 1 — Overview

- Experimentos realizados;
- Consumo acumulado;
- Qualidade;
- Economia;
- Produtividade;
- Compilação;
- Retenção;
- Orçamento.

### Página 2 — Experimental Design

- Matriz experimental;
- Fatores;
- Níveis;
- Arranjo combinado;
- Randomização;
- Replicações;
- Eficiência do delineamento;
- Condição da matriz.

### Página 3 — Token Analysis

- Tokens por tarefa;
- Tokens por projeto;
- Tokens por configuração;
- Entrada e saída;
- Cache;
- Consumo acumulado;
- Custo;
- Variabilidade.

### Página 4 — Noise Analysis

- Fatores de ruído;
- Efeitos principais;
- Interações;
- Decomposição da variância;
- Sensibilidades;
- Cenários desfavoráveis.

### Página 5 — Context Compaction

- Contexto antes e depois;
- Compactações;
- Retenção;
- Retrabalho;
- Economia líquida;
- Efeito sobre qualidade e compilação.

### Página 6 — RSM

- Equações;
- Coeficientes;
- ANOVA;
- Superfícies tridimensionais;
- Gráficos de contorno;
- Observado versus predito;
- Resíduos.

### Página 7 — Robust RSM

- Superfícies da média;
- Superfícies da variância;
- Covariâncias;
- Hessianas;
- Autovalores;
- Convexidade;
- Sensibilidade aos ruídos.

### Página 8 — Multi-Objective Optimization

- Fronteiras de Pareto;
- Soluções dominadas;
- Soluções não dominadas;
- Desirability;
- ε-restrito;
- NSGA-II;
- Restrições;
- Configurações recomendadas.

### Página 9 — Generalization

- Resultados por projeto;
- Validação cruzada;
- Validação externa;
- Erros preditivos;
- Distâncias de Mahalanobis;
- Tarefas fora do domínio.

### Página 10 — Static versus Adaptive

- Evolução do desempenho;
- Versões dos modelos;
- Recalibrações;
- Erros de predição;
- Drift;
- Economia acumulada;
- Champion–challenger.

### Página 11 — Scientific Report

- Tabelas científicas;
- Figuras;
- Equações;
- Resultados;
- Status do artigo;
- Exportação dos artefatos.

Não exiba dados inexistentes como resultados reais.

Utilize estados claros de:

- Dados pendentes;
- Experimento incompleto;
- Análise exploratória;
- Resultado confirmado;
- Resultado inconclusivo.

---

## 41. GERAÇÃO AUTOMÁTICA DOS GRÁFICOS CIENTÍFICOS

Todos os gráficos deverão ser gerados automaticamente por scripts reproduzíveis.

Utilize Matplotlib, Plotly ou bibliotecas científicas equivalentes.

Gere versões adequadas para publicação:

- PDF vetorial;
- SVG;
- PNG em alta resolução;
- TIFF quando exigido pelo periódico.

Utilize resolução de pelo menos 300 DPI para figuras rasterizadas e configurações superiores quando exigidas.

Mantenha:

- Tipografia consistente;
- Legendas em inglês;
- Unidades explícitas;
- Escalas comparáveis;
- Paleta acessível;
- Identificação dos experimentos;
- Intervalos de confiança;
- Representação adequada de dados ausentes;
- Distinção entre valores observados e preditos.

### Figuras obrigatórias

F01 — Arquitetura do MORSM-AI.

F02 — Fluxograma da metodologia experimental.

F03 — Estrutura dos oito benchmarks.

F04 — Delineamento experimental combinado.

F05 — Distribuição do consumo de tokens.

F06 — Boxplots por configuração.

F07 — Pareto dos efeitos experimentais.

F08 — Efeitos principais.

F09 — Interações controle × controle.

F10 — Interações controle × ruído.

F11 — Efeitos da compactação.

F12 — Retenção de requisitos.

F13 — Superfície da média de tokens.

F14 — Superfície da variância dos tokens.

F15 — Superfície da qualidade.

F16 — Superfície da variância da qualidade.

F17 — Superfícies de covariância, quando adequadas.

F18 — Gráficos de contorno.

F19 — Diagnósticos de resíduos.

F20 — Valores observados versus preditos.

F21 — Sensibilidade aos ruídos.

F22 — Decomposição da variabilidade.

F23 — Autovalores das Hessianas.

F24 — Fronteiras de Pareto.

F25 — Comparação entre métodos.

F26 — Análise de não inferioridade.

F27 — Validação externa por projeto.

F28 — Robustez sob perturbações.

F29 — Evolução do Adaptive.

F30 — Static versus Adaptive.

F31 — Detecção de extrapolação.

F32 — Economia acumulada.

F33 — Ponto de equilíbrio computacional.

Não force a geração de figuras sem dados suficientes.

Selecione as figuras mais relevantes para o artigo principal e encaminhe as demais ao material suplementar.

---

## 42. GERAÇÃO AUTOMÁTICA DAS TABELAS CIENTÍFICAS

Gere automaticamente:

- Caracterização dos benchmarks;
- Fatores controláveis;
- Fatores de ruído;
- Níveis experimentais;
- Matriz experimental;
- Estatísticas descritivas;
- Resultados completos;
- ANOVA;
- Coeficientes de regressão;
- Intervalos de confiança;
- Métricas de ajuste;
- Diagnósticos;
- Equações matemáticas;
- Matrizes Hessianas;
- Autovalores;
- Decomposição da variância;
- Configurações ótimas;
- Soluções de Pareto;
- Comparações entre métodos;
- Testes de não inferioridade;
- Validação externa;
- Static versus Adaptive;
- Análise econômica;
- Limitações.

Exporte em:

- CSV;
- XLSX;
- LaTeX;
- Markdown;
- Formatos adequados para Word.

As tabelas deverão ser derivadas dos dados processados, evitando copiar valores manualmente.

Cada tabela deverá possuir identificação da versão dos dados e do script gerador.

---

## 43. ANÁLISE ECONÔMICA

Calcule o custo da própria pesquisa.

T_investimento = T_desenvolvimento + T_experimentos + T_validação.

Calcule o custo operacional do sistema:

T_operacional = T_execução + T_skill + T_recuperação + T_retrabalho + T_adaptação.

Evite dupla contagem quando componentes já estiverem incluídos no total.

Economia por tarefa:

E = T_baseline − T_operacional.

Ponto de equilíbrio:

N* = T_investimento / E.

Somente calcule um ponto de equilíbrio finito quando houver economia positiva.

Apresente:

- Economia média;
- Economia líquida;
- Custo experimental;
- Custo de manutenção;
- Custo de recalibração;
- Ponto de equilíbrio;
- Análise de sensibilidade;
- Intervalos de incerteza.

Diferencie economia em tokens processados e economia monetária.

---

## 44. REVISÃO SISTEMÁTICA DA LITERATURA

Realize uma revisão bibliográfica estruturada e verificável.

Consulte, quando disponíveis:

- Scopus;
- Web of Science;
- ScienceDirect;
- IEEE Xplore;
- ACM Digital Library;
- SpringerLink;
- Taylor & Francis;
- ACL Anthology;
- Crossref;
- OpenAlex;
- Semantic Scholar;
- arXiv.

Não declare acesso a bases não consultadas.

Pesquise temas:

- Token efficiency;
- AI coding agents;
- Agentic software engineering;
- Context compaction;
- Prompt compression;
- Context engineering;
- Design of experiments for LLMs;
- Response surface methodology;
- Robust parameter design;
- Combined array design;
- Dual response methodology;
- Multiresponse robust optimization;
- Multi-objective optimization;
- Adaptive optimization;
- Generalization;
- Model drift;
- Efficient experimental design.

### Referências metodológicas iniciais a verificar

- Box e Wilson — On the Experimental Attainment of Optimum Conditions.
- Montgomery — Design and Analysis of Experiments.
- Myers, Montgomery e Anderson-Cook — Response Surface Methodology.
- Vining e Myers — Combining Taguchi and Response Surface Philosophies: A Dual Response Approach.
- Trabalhos sobre Response Surface Methods and the Use of Noise Variables.
- Trabalhos sobre multivariate robust parameter design.
- Trabalhos sobre Ds-optimal designs for robust parameter design.
- Derringer e Suich — Simultaneous Optimization of Several Response Variables.
- Deb et al. — A Fast and Elitist Multiobjective Genetic Algorithm: NSGA-II.
- NIST/SEMATECH Engineering Statistics Handbook.

### Literatura aplicada a LLMs a verificar

- LLMLingua;
- CAPO;
- The Complexity Trap;
- More with Less;
- Estudos recentes sobre eficiência de coding agents;
- Estudos sobre compactação de contexto;
- Estudos sobre DOE aplicado a LLMs;
- Diretrizes para estudos empíricos de engenharia de software envolvendo LLMs;
- Estudos sobre benchmarks de agentes de programação.

Verifique cada referência individualmente.

Registre:

- Título;
- Autores;
- Ano;
- Revista ou conferência;
- DOI;
- URL oficial;
- Status de revisão por pares;
- Metodologia;
- Variáveis;
- Principais resultados;
- Limitações;
- Relação com a pesquisa.

Diferencie preprints de trabalhos revisados por pares.

Não invente referências para preencher lacunas.

Gere:

- `literature_database.xlsx`;
- `references.bib`;
- `literature_clusters.csv`;
- `research_gap.md`;
- `literature_review.md`;
- Registro das estratégias e datas de busca.

Não declare que nenhuma pesquisa semelhante existe sem evidência de uma busca suficientemente abrangente.

---

## 45. ARTIGO CIENTÍFICO FINAL

Gere automaticamente um manuscrito científico completo em inglês.

Crie também uma versão em português para revisão dos autores.

Utilize LaTeX como formato principal de geração reproduzível e produza, quando viável:

- DOCX;
- PDF;
- Markdown.

### Estrutura obrigatória

1. Title.
2. Abstract.
3. Keywords.
4. Introduction.
5. Literature Review.
6. Research Gap.
7. Research Questions.
8. Mathematical Foundations.
9. Proposed Framework.
10. Experimental Design.
11. Benchmark Characterization.
12. Data Collection.
13. Conventional Response Surface Modeling.
14. Combined-Array Robust Response Surface Modeling.
15. Mean and Variance Derivations.
16. Multivariate Covariance Analysis.
17. Convexity and Sensitivity Analysis.
18. Robust Multi-Objective Optimization.
19. MORSM-AI Static.
20. External Validation.
21. MORSM-AI Adaptive.
22. Comparative Evaluation.
23. Generalization.
24. Economic Analysis.
25. Discussion.
26. Threats to Validity.
27. Limitations.
28. Conclusions.
29. Data and Code Availability.
30. Declaration of AI Use.
31. References.
32. Supplementary Materials.

Adapte a organização final ao periódico escolhido.

### Abstract

O resumo deverá apresentar:

- Contextualização;
- Problema;
- Lacuna;
- Metodologia;
- Resultados reais;
- Contribuições;
- Implicações.

Não invente resultados antes da execução dos experimentos.

### Introdução

Contextualize o agente de IA como processo produtivo digital sujeito a:

- Consumo de recursos;
- Variabilidade;
- Desperdícios;
- Restrições de qualidade;
- Retrabalho;
- Perturbações operacionais.

Fundamente a conexão com Engenharia de Produção e Pesquisa Operacional.

### Contribuições

Diferencie claramente:

- Metodologias já existentes;
- Aplicações originais;
- Extensões matemáticas propostas;
- Contribuições experimentais;
- Contribuições computacionais;
- Resultados validados.

Não apresente RSM robusta, Hessianas ou NSGA-II como métodos matemáticos inventados neste trabalho.

### Resultados

Insira exclusivamente tabelas, gráficos e valores derivados dos dados reais.

Inclua:

- Resultados favoráveis;
- Resultados desfavoráveis;
- Resultados inconclusivos;
- Limitações;
- Incerteza.

### Declarações

Inclua campos pendentes para revisão humana referentes a:

- Autores;
- Afiliações;
- Financiamento;
- Conflitos de interesse;
- Contribuições CRediT;
- Aprovações aplicáveis;
- Declaração de utilização de IA.

Não invente informações dos autores.

---

## 46. REVISÃO CRÍTICA DO ARTIGO

Após gerar o manuscrito, execute uma auditoria científica.

Simule a avaliação sob as perspectivas de:

- Especialista em DOE e RSM;
- Especialista em otimização robusta;
- Especialista em Engenharia de Produção;
- Especialista em Engenharia de Software;
- Especialista em LLMs;
- Especialista em metodologia científica.

Verifique:

- Originalidade;
- Clareza da lacuna;
- Adequação do delineamento;
- Estimabilidade;
- Pseudorreplicação;
- Confundimento;
- Adequação estatística;
- Validade das derivações;
- Convexidade;
- Reprodutibilidade;
- Comparação com baselines;
- Generalização;
- Não inferioridade;
- Contaminação da validação;
- Transparência dos dados;
- Rastreabilidade das referências.

Gere:

- `scientific_review_report.md`;
- `mathematical_audit.md`;
- `references_audit.md`;
- `reproducibility_checklist.md`;
- `threats_to_validity.md`;
- `submission_readiness.md`.

Não confunda auditoria automatizada com revisão por pares real.

A decisão de submissão deverá permanecer sujeita à revisão humana.

---

## 47. REPRODUTIBILIDADE

Implemente uma estrutura que permita reproduzir os resultados científicos sem novas chamadas à IA, a partir dos dados brutos coletados.

Gere:

- Matriz experimental;
- Seeds dos procedimentos controláveis;
- Configurações;
- Prompts;
- Versões;
- Logs permitidos;
- Hashes;
- Dataset;
- Scripts;
- Dependências;
- Figuras;
- Tabelas;
- Modelos;
- Documentação.

Não prometa reprodução idêntica das respostas futuras de um modelo comercial estocástico.

Diferencie reprodução das análises e repetição dos experimentos.

Crie um comando único para regenerar:

- Dados processados;
- Análises;
- Equações;
- Gráficos;
- Tabelas;
- Relatórios;
- Manuscrito.

---

## 48. TESTES DO PRÓPRIO FRAMEWORK

Crie testes unitários e de integração para:

- Coleta de tokens;
- Deduplicação;
- Importação de telemetria;
- Randomização;
- Delineamento experimental;
- Construção da matriz de regressão;
- Estimação dos coeficientes;
- Derivação da média;
- Derivação da variância;
- Covariância;
- Hessianas;
- Autovalores;
- Análise de sensibilidade;
- Otimização;
- Fronteiras de Pareto;
- Congelamento do Static;
- Integridade do Static;
- Atualização do Adaptive;
- Detecção de extrapolação;
- Rollback;
- Limites de orçamento;
- Recuperação de execução interrompida;
- Geração de relatórios.

Valide as fórmulas matemáticas utilizando exemplos analíticos conhecidos.

Compare derivações matriciais com simulações de Monte Carlo.

Compare Hessianas analíticas com diferenciação numérica.

Teste a propriedade positiva semidefinida da Hessiana da variância sob as hipóteses correspondentes.

Não utilize dados sintéticos para alegar desempenho real do MORSM-AI.

---

## 49. CONTROLE DE ORÇAMENTO

A finalidade do projeto é economizar recursos.

Não construa um sistema que realize chamadas ilimitadas à inteligência artificial.

Implemente:

- Dry-run;
- Limite de execuções;
- Limite de chamadas;
- Limite de iterações;
- Limite de tempo;
- Orçamento estimado de tokens;
- Limite monetário, quando suportado;
- Registro acumulado;
- Checkpoints;
- Pausa;
- Retomada;
- Critérios de parada;
- Interrupção por falha de telemetria.

O executor deverá iniciar em modo dry-run.

Após construir a infraestrutura local, apresente o plano dos pilotos e solicite uma única autorização explícita para o orçamento dessa fase.

Após os pilotos:

1. Calcule o consumo observado.
2. Verifique a qualidade da coleta.
3. Revise o delineamento.
4. Estime a campanha completa.
5. Apresente o orçamento.
6. Solicite autorização para a campanha.

Uma vez autorizado um orçamento total e um protocolo de execução, automatize os ensaios dentro desses limites, sem solicitar autorização a cada experimento.

Interrompa a campanha se houver:

- Limite de utilização atingido;
- Erro sistemático de coleta;
- Falha do isolamento;
- Alteração inesperada de versão;
- Violação de integridade;
- Consumo excessivo;
- Necessidade de mudança metodológica relevante.

Não tente contornar limites do serviço.

Não realize troca de autenticação ou cobrança adicional sem autorização.

---

## 50. CRITÉRIOS CIENTÍFICOS DE SUCESSO

Considere inicialmente metas candidatas:

- Economia média de tokens de pelo menos 25%;
- Redução da variância dos tokens de pelo menos 30%;
- Qualidade funcional não inferior dentro de margem previamente justificada;
- Atendimento integral aos requisitos críticos;
- Retenção de requisitos de pelo menos 95%;
- Redução do retrabalho;
- Economia líquida positiva;
- Generalização em projetos inéditos;
- Custo adicional da skill proporcional à economia;
- Superioridade ou vantagem demonstrável sobre métodos concorrentes.

Essas metas não constituem resultados garantidos ou exigências oficiais de periódicos.

Congele os critérios confirmatórios antes da validação externa.

Se não forem alcançados, reporte os resultados e investigue as causas.

Não modifique critérios apenas para obter conclusões favoráveis.

---

## 51. ENTREGÁVEIS FINAIS

Entregue:

### Produtos científicos

- Artigo científico em inglês;
- Artigo em português;
- Manuscrito LaTeX;
- Manuscrito DOCX, quando viável;
- PDF final;
- Referências verificadas;
- Revisão bibliográfica;
- Dataset;
- Material suplementar;
- Protocolo experimental;
- Pacote de reprodução.

### Produtos computacionais

- MORSM-AI Static;
- MORSM-AI Adaptive;
- Motor matemático;
- Middleware;
- Skill para Claude Code;
- Adaptador para Codex;
- Dashboard;
- Executor experimental;
- Coletor de tokens;
- Monitor de compactação;
- Avaliador independente.

### Produtos estatísticos

- Matriz experimental;
- ANOVA;
- Equações RSM;
- Superfícies de média;
- Superfícies de variância;
- Matrizes de covariância;
- Hessianas;
- Autovalores;
- Análise de sensibilidade;
- Fronteiras de Pareto;
- Configurações ótimas;
- Validação externa;
- Comparação Static versus Adaptive.

### Documentação

- Manual de instalação;
- Manual de utilização;
- Manual de reprodução;
- Model cards;
- Limitações;
- Histórico de versões;
- Registro de custos;
- Relatório científico final.

---

## 52. ORDEM DE EXECUÇÃO

Execute o desenvolvimento nesta ordem.

FASE 01 — Inspecionar o ambiente.

FASE 02 — Criar estrutura, documentação e protocolo.

FASE 03 — Criar os oito benchmarks.

FASE 04 — Criar os testes independentes.

FASE 05 — Validar os benchmarks e soluções de referência.

FASE 06 — Implementar instrumentação e telemetria.

FASE 07 — Implementar o executor experimental.

FASE 08 — Implementar o monitor de compactação.

FASE 09 — Implementar os modelos matemáticos.

FASE 10 — Implementar o planejamento experimental.

FASE 11 — Implementar os algoritmos de otimização.

FASE 12 — Validar todos os módulos com dados de teste identificados.

FASE 13 — Preparar e autorizar o orçamento piloto.

FASE 14 — Executar os oito ensaios piloto.

FASE 15 — Ajustar o protocolo experimental.

FASE 16 — Autorizar e executar a campanha de modelagem.

FASE 17 — Ajustar RSM convencional e robusta.

FASE 18 — Derivar média, variância e covariância.

FASE 19 — Realizar análise de convexidade.

FASE 20 — Realizar otimização multiobjetivo robusta.

FASE 21 — Selecionar e congelar o MORSM-AI Static.

FASE 22 — Executar validação externa.

FASE 23 — Desenvolver e avaliar MORSM-AI Adaptive.

FASE 24 — Integrar a skill e o middleware.

FASE 25 — Investigar transferência entre agentes, se autorizada.

FASE 26 — Gerar tabelas e gráficos científicos.

FASE 27 — Finalizar dashboard.

FASE 28 — Gerar artigo científico.

FASE 29 — Realizar auditoria matemática, estatística e bibliográfica.

FASE 30 — Gerar pacote final de reprodução.

Não avance automaticamente para experimentos reais sem orçamento autorizado.

As etapas de desenvolvimento local e testes determinísticos deverão avançar autonomamente.

---

## 53. CONTINUIDADE DO PROJETO

Como o projeto poderá exigir múltiplas sessões, crie:

- `PROJECT_STATE.json`;
- `PROGRESS.md`;
- `DECISIONS.md`;
- `NEXT_ACTIONS.md`;
- `EXPERIMENT_STATUS.csv`.

Registre:

- Fase atual;
- Arquivos desenvolvidos;
- Testes realizados;
- Resultados;
- Decisões metodológicas;
- Experimentos pendentes;
- Consumo acumulado;
- Problemas encontrados;
- Próxima ação.

Atualize esses arquivos ao concluir etapas relevantes.

Utilize-os para permitir a retomada do trabalho sem carregar desnecessariamente toda a conversa anterior.

Não repita leituras e análises já concluídas sem necessidade.

Mantenha o `CLAUDE.md` operacional curto e coloque detalhes extensos em documentação carregada sob demanda.

---

## 54. INSTRUÇÃO FINAL

Comece imediatamente.

Não responda apenas apresentando um plano.

Inspecione o ambiente, crie os arquivos, implemente os módulos, execute os testes locais e registre os resultados.

Priorize simplicidade arquitetural, fundamentação matemática, rigor científico, reprodutibilidade e economia de tokens.

Desenvolva o sistema de modo que as etapas experimentais autorizadas possam ser executadas automaticamente, inclusive com recuperação após interrupções.

O artigo científico deverá ser atualizado automaticamente conforme novos resultados reais forem incorporados.

Nenhuma conclusão científica deverá ser apresentada antes de existir evidência suficiente.

A finalidade definitiva é construir um framework matematicamente fundamentado, generalizável dentro de seu domínio validado, robusto e adaptativo, capaz de otimizar a utilização de agentes de inteligência artificial.

O resultado deverá permitir que usuários instalem a skill ou middleware MORSM-AI em diferentes projetos e utilizem configurações operacionais selecionadas por modelos estatísticos, minimizando o consumo de tokens e sua variabilidade, maximizando produtividade e qualidade, preservando segurança e reduzindo a sensibilidade aos fatores de ruído.

Comece pela FASE 01 e prossiga com as etapas locais implementáveis.
