# Fichas de leitura (geradas de fichas.json; trechos conferidos na página do PDF)

Status: VERIFICADO = trecho literal encontrado na página indicada. 'Relação' é interpretação deste projeto.

## li2026tokeneconomizer

**Objetivo:** Reduzir o custo em tokens de agentes de programação com um controlador externo adaptativo, em caixa-preta.

- Controlador externo que decide micro-habilidades a injetar, ferramentas a podar e quando intervir em ciclos de falha. — p. 1: "which operational micro-skills to inject, (ii) which persistently irrelevant tools to prune, and (iii) when to intervene in unproductive failure loops" **[VERIFICADO]**
- Redução média de custo em tokens de 18,4–30,9% com sucesso de tarefa comparável (Claude Code, Codex, Copilot CLI). — p. 1: "TokenEconomizer reduces the average token cost by 18.4–30.9% with comparable task success" **[VERIFICADO]**
- Qualidade medida por Pass@1 no SWE-Bench e eficiência por custo médio sensível a cache. — p. 7: "efficiency is mean cache-aware cost" **[VERIFICADO]**
- O benefício leva algumas tarefas para aparecer: os repositórios ficam mais baratos a partir da sexta tarefa. — p. 8: "all become cheaper by the sixth task and remain cheaper thereafter" **[VERIFICADO]**
- Cinco configurações agente–modelo (Claude Code com Sonnet 5 e Opus 4.8, Copilot CLI, Codex com dois modelos) nas mesmas 277 tarefas SWE-Bench de 6 repositórios. — p. 7: "Every setting runs the same 277 SWE-Bench tasks from 6 repositories" **[VERIFICADO]**
- Execução padrão em esforço de raciocínio alto, comparada a esforço médio e baixo como métodos alternativos. — p. 7: "default execution is the unmodified agent at high reasoning effort, with no external control" **[VERIFICADO]**
- Três seeds por configuração; tabelas reportam o desvio-padrão entre seeds. — p. 8: "subscripts give the standard deviation across the three seeds" **[VERIFICADO]**
- Seeds diferem só pelo não determinismo do próprio agente. — p. 15: "seeds differ only in the agent’s own nonde- terminism" **[VERIFICADO]**
- O custo efetivo inclui as chamadas auxiliares do controlador, cobradas uma única vez por tarefa. — p. 17: "Each auxiliary call is charged exactly once to the task boundary that invokes it" **[VERIFICADO]**
- Os valores do controlador foram fixados antes das execuções principais, em execuções de desenvolvimento nos mesmos seis repositórios do SWE-Bench. — p. 15: "All values were fixed before the main runs, in earlier development runs on the same six SWE-Bench repositories" **[VERIFICADO]**
- Os parâmetros funcionam como ajustes que trocam economia adicional por maior risco de decisão errada, escolhidos pelo usuário ao longo da fronteira custo–qualidade. — p. 13: "Each adjustment trades additional savings against a higher risk of a wrong decision" **[VERIFICADO]**
- Compactar o contexto em pontos aprendidos aparece entre os controles a que o mesmo padrão se aplicaria. — p. 13: "compacting context at learned points" **[VERIFICADO]**

**Relação com o MORSM-AI:** Trabalho concorrente mais próximo: mesmo objetivo (custo de coding agents, incluindo Claude Code), por controle adaptativo heurístico. Trata a dispersão como desvio-padrão entre 3 seeds (não determinismo do agente) e o esforço de raciocínio como método alternativo, sem fatores de ruído controlados (histórico, contexto irrelevante), sem modelo de superfície de resposta e sem otimização de média e variância. Custo sensível a cache com sobrecarga do controlador incluída: semelhante à economia líquida do MORSM-AI, mas em métrica de custo e não em tokens processados (Y1). A configuração foi fixada em execuções de desenvolvimento nos mesmos repositórios avaliados, sem grupo de validação reservado como o grupo B do MORSM-AI; a escolha do ponto na fronteira custo–qualidade fica com o usuário, sem otimização sistemática. A compactação em pontos aprendidos é citada como extensão possível, que é o fator C1 do MORSM-AI.

## lulla2026agentsmd

**Objetivo:** Medir o efeito de um arquivo AGENTS.md na eficiência de um agente de programação.

- Agente único: OpenAI Codex. — p. 2: "The agent used in this study is OpenAI Codex" **[VERIFICADO]**
- Tokens de saída médios caem cerca de 20% com AGENTS.md. — p. 4: "a reduction of 1,153.35 tokens (≈20.08%)" **[VERIFICADO]**
- O efeito médio vem sobretudo de poucas execuções de custo muito alto. — p. 4: "AGENTS.md primarily reduces token usage in a small number of very high-cost runs" **[VERIFICADO]**
- As métricas não avaliam a correção das mudanças produzidas. — p. 4: "these metrics do not capture whether agent-produced changes are correct" **[VERIFICADO]**

**Relação com o MORSM-AI:** Evidência de que contexto adicional estruturado (análogo ao fator X1 do MORSM-AI) altera consumo e sua cauda; reforça medir variância e não só média. Limitação explícita de não medir qualidade, que o MORSM-AI trata com avaliador independente.

## lindenbauer2025complexity

**Objetivo:** Comparar estratégias de gestão de contexto de agentes (mascaramento de observações vs. resumo por LLM).

- Mascaramento de observações mantém taxas de resolução altas. — p. 7: "Observation Masking proves to be remarkably effective at maintaining high solve rates" **[VERIFICADO]**
- Ambas as estratégias reduzem custo em mais de 50% de forma significativa e consistente. — p. 9: "both significantly and consistently reducing cost by > 50%" **[VERIFICADO]**
- Gerar resumos custa até 7,2% do custo total da instância. — p. 9: "accounts for up to 7.2% of the total instance cost" **[VERIFICADO]**

**Relação com o MORSM-AI:** Base para o fator C1 (política de compactação) e para a regra de economia líquida do MORSM-AI: o custo do próprio resumo deve entrar no consumo completo.

## tirmazi2026compaction

**Objetivo:** Iniciar a análise formal da compactação de contexto.

- A compactação de contexto praticamente não tinha análise formal. — p. 1: "context compaction has received essentially no formal analysis" **[VERIFICADO]**
- Dois jogos modelam as estratégias: seleção de um subconjunto e geração de uma mensagem limitada. — p. 1: "The Context Selection Game models context compaction algorithms that select a subset" **[VERIFICADO]**

**Relação com o MORSM-AI:** Fundamento teórico para interpretar retenção (Y4) após compactação; versão preliminar (preprint).

## chen2026compactbench

**Objetivo:** Benchmark de compactação do contexto de trabalho em tarefas longas de agentes.

- Modelos atuais perdem informação relevante sob compactação agressiva. — p. 11: "current models still lose substantial task-relevant information under aggressive compaction" **[VERIFICADO]**
- Em programação, o desempenho cresce quando a compactação ocorre mais tarde (64,0% a 86,1%). — p. 7: "Coding shows the opposite pattern, increasing from 64.0% to 72.7% and 86.1%" **[VERIFICADO]**

**Relação com o MORSM-AI:** Sustenta medir retenção (Y4) e o momento da compactação como variáveis; o efeito depende do tipo de tarefa, o que justifica bloquear por projeto.

## mao2026mixture

**Objetivo:** Tratar a mistura de dados de pré-treino de LLM como experimento de misturas com RSM e delineamento ótimo.

- O fluxo de mistura por proxies tem a estrutura de um experimento de misturas clássico. — p. 1: "this workflow has the structure of a classical mixture experiment" **[VERIFICADO]**
- Usa delineamentos I-ótimos robustos ao modelo. — p. 9: "model-robust I-optimal designs" **[VERIFICADO]**

**Relação com o MORSM-AI:** Precedente metodológico mais próximo (RSM e delineamento ótimo aplicados a LLM), mas no pré-treino, sem agentes, sem fatores de ruído nem robustez; não ocupa o nicho do MORSM-AI.

## ying2026orderofaddition

**Objetivo:** Usar experimentos de ordem de adição para otimizar a ordem dos elementos de um prompt.

- Método sistemático com experimentos de ordem de adição para quantificar o efeito da ordem dos elementos do prompt. — p. 1: "uses order-of-addition experiments to quantify the ordering effect of elements in a prompt" **[VERIFICADO]**

**Relação com o MORSM-AI:** DOE aplicado a prompts (relaciona-se com o fator C3, estrutura do prompt); não trata consumo nem robustez a ruído.

## baltes2025guidelines

**Objetivo:** Diretrizes para estudos empíricos de engenharia de software com LLMs.

- Falta de versão, configuração ou parâmetros costuma gerar pedido de revisão menor. — p. 24: "Missing version, configuration, or parameter information is typically a minor revision request" **[VERIFICADO]**
- Ausência de seção de limitações, ou seção genérica, é problema mais sério. — p. 59: "The absence of a limitation section, or one that is formulaic or insufficiently specific, is a more serious concern" **[VERIFICADO]**

**Relação com o MORSM-AI:** Lista de verificação para o manuscrito (versão do modelo, configuração, traços de sessão, baseline com LLM aberto, limitações específicas). O MORSM-AI não tem baseline com LLM aberto: registrar como ameaça. Página do preprint arXiv; a versão publicada pode ter outra paginação.

## jiang2023llmlingua

**Objetivo:** Comprimir prompts em níveis (grosso a fino) para acelerar a inferência de LLMs.

- Controlador de orçamento aloca taxas de compressão diferentes a partes do prompt. — p. 3: "we introduce a budget controller to dynam- ically allocate different compression ratios to var- ious components in prompts" **[VERIFICADO]**
- Há queda notável de desempenho em compressões excessivas (25x–30x no GSM8K). — p. 9: "notable per- formance drop when trying to achieve exces- sively high compression ratios such as 25x-30x on GSM8K" **[VERIFICADO]**

**Relação com o MORSM-AI:** Compressão de prompt antes da chamada: reduz entrada, não otimiza a configuração do agente; referência para o fator X1 (quanto contexto adicional) e para o limite em que compressão vira perda de qualidade. Páginas do preprint arXiv; a versão publicada (EMNLP 2023) tem outra paginação.

## pan2024llmlingua2

**Objetivo:** Compressão de prompt independente de tarefa por destilação de dados.

- Usa destilação de dados a partir de um LLM (GPT-4) para comprimir prompts sem perder informação crucial. — p. 2: "We propose a data distillation procedure to derive knowledge from an LLM (GPT-4) to compress the prompts without losing crucial information" **[VERIFICADO]**
- Aponta que a entropia de informação pode ser métrica subótima de compressão. — p. 1: "information entropy may be a suboptimal compression metric" **[VERIFICADO]**

**Relação com o MORSM-AI:** Mesma linha de LLMLingua (redução de entrada); não trata agentes em sessões longas nem variância de consumo.

## zehle2025capo

**Objetivo:** Otimização de prompts com consciência de custo.

- Integra racing e otimização multiobjetivo, com o comprimento do prompt como objetivo adicional via penalidade. — p. 2: "incorporating prompt length as an additional objective through a penalty" **[VERIFICADO]**
- Há troca entre prompts longos e número de passos dentro do mesmo orçamento. — p. 29: "long prompts consume significant portions of the budget and therefore permit fewer steps within the same budget constraints" **[VERIFICADO]**
- Usa teste t pareado no racing para eliminar prompts piores. — p. 29: "paired t-test for racing" **[VERIFICADO]**

**Relação com o MORSM-AI:** Precedente de otimização multiobjetivo com custo e de teste estatístico pareado na seleção; otimiza o prompt de uma tarefa, não a configuração de um agente nem a robustez a ruído.

## dixit2026focus

**Objetivo:** Compressão de contexto de agentes sem treino, preservando decisões futuras.

- O histórico de interação cresce linearmente com o tamanho da tarefa, com custo de inferência quadrático. — p. 1: "LLM agents accumulate interaction histories that grow linearly with task length, causing quadratic inference cost scaling" **[VERIFICADO]**
- Reformula compressão como preservação causal de decisões, não redução de redundância. — p. 9: "We reformulate context compression as a decision-preserving causal abstraction problem, rather than a redundancy reduction task" **[VERIFICADO]**

**Relação com o MORSM-AI:** Política de compactação alternativa (C1); critério de preservação de decisões dialoga com a retenção (Y4). Preprint sob revisão.

## zhao2026pairing

**Objetivo:** Comparar de forma controlada pares harness–modelo em agentes de programação leves.

- Leaderboards reportam configurações fixas, não comparações controladas entre pares. — p. 1: "existing leaderboards primarily report fixed harness–model configurations rather than controlled comparisons across alternative pairings" **[VERIFICADO]**
- Tokens cobrados por tarefa resolvida variam mais de 20 vezes entre harnesses. — p. 1: "charged tokens per resolved task vary by more than 20-fold" **[VERIFICADO]**

**Relação com o MORSM-AI:** Evidência de grande variação de consumo por tarefa resolvida conforme a configuração (análogo ao CTC do MORSM-AI) e de que a escolha da configuração é decisão central; motiva tratar o modelo/harness (C4) como fator ou bloco.

## jimenez2023swebench

**Objetivo:** Benchmark de resolução de issues reais do GitHub por modelos de linguagem.

- Publicado como artigo de conferência no ICLR 2024 (cabeçalho do PDF). — p. 1: "Published as a conference paper at ICLR 2024" **[VERIFICADO]**
- 2.294 problemas de engenharia de software de issues reais em 12 repositórios Python. — p. 1: "2,294 software engi- neering problems drawn from real GitHub issues and corresponding pull requests across 12 popular Python repositories" **[VERIFICADO]**

**Relação com o MORSM-AI:** Benchmark de referência da área; os benchmarks do MORSM-AI são menores e controlados (estado inicial congelado, casos independentes, requisitos distribuídos), o que é necessário para DOE mas limita a validade externa.

## wagner2024guidelines

**Objetivo:** Propor diretrizes de avaliação para estudos empíricos com LLMs.

- O desempenho reportado pode mudar com o tempo mesmo com versão conhecida, sobretudo em modelos comerciais. — p. 1: "the reported performance for the studied tasks can change over time, especially for commercial models that evolve beyond version identiﬁers" **[VERIFICADO]**
- Não relatar parâmetros afeta a reprodutibilidade. — p. 1: "not reporting the parameter settings impacts the reproducibility of the research" **[VERIFICADO]**

**Relação com o MORSM-AI:** Fundamenta registrar versão do agente, parâmetros e bloco temporal em cada ensaio e não prometer reprodução idêntica (já previsto no MORSM-AI).

## vazquez2025factorial

**Objetivo:** Avaliar LLMs na construção de fatoriais fracionados de dois níveis.

- LLMs constroem delineamentos ótimos de 8, 16 e 32 corridas com até oito fatores. — p. 1: "the LLMs can effectively construct optimal 8-, 16-, and 32-run designs with up to eight factors" **[VERIFICADO]**

**Relação com o MORSM-AI:** LLM como ferramenta de DOE, não DOE de LLM; fora do escopo direto (fora da .bib).

## zhang2025swebenchlive

**Objetivo:** Benchmark de resolução de issues continuamente atualizado e resistente a contaminação.

- Benchmark resistente a contaminação, reprodutível e continuamente atualizável. — p. 3: "a contamination-resistant, reproducible, and continuously updat- able benchmark" **[VERIFICADO]**
- Modelos podem estar sobreajustados a benchmarks estáticos como o SWE-bench. — p. 3: "existing models may be overfitting to static benchmarks like SWE-bench" **[VERIFICADO]**

**Relação com o MORSM-AI:** Ameaça à validade relevante para o MORSM-AI: benchmarks fixos podem ser contaminados; os 8 benchmarks do MORSM-AI são novos e privados ao laboratório, mas precisam de controle de vazamento entre ensaios (isolamento, L06).

## zhu2026swecontext

**Objetivo:** Benchmark para reaproveitamento de experiência entre tarefas relacionadas por agentes de programação.

- Benchmarks atuais tratam as tarefas como independentes e não avaliam o reaproveitamento de experiência. — p. 1: "They largely treat tasks as independent and do not assess whether agents can reuse previous experience across related problems" **[VERIFICADO]**
- Propõe avaliar variação de acurácia, tempo de solução com contexto e eficiência em tokens. — p. 2: "task accuracy variation, context aware solving time, and token efficiency" **[VERIFICADO]**

**Relação com o MORSM-AI:** Relaciona-se com o workload sequencial do MORSM-AI (T01–T10 na mesma sessão) e com X1 (contexto adicional relevante); trata reaproveitamento entre tarefas, não configuração ótima nem robustez.

## li2026morewithless

**Objetivo:** Treinar agentes de programação eficientes em tokens por aprendizado por reforço hierárquico.

- Métodos de inferência que manipulam contexto ou limitam interações arriscam descartar informação relevante. — p. 1: "overlooking the risk of discarding task-relevant information" **[VERIFICADO]**
- Para uma mesma tarefa há caminhos de resolução com menos tokens (variação de eficiência). — p. 2: "for a given task, it is possible to achieve successful resolution through a more efficient reasoning path with fewer tokens" **[VERIFICADO]**

**Relação com o MORSM-AI:** Atua no treino do modelo (fora do alcance de um usuário de agente comercial); apoia a premissa do MORSM-AI de que o consumo varia para a mesma tarefa e de que limitar contexto ou interações pode custar qualidade (restrição de não inferioridade). Candidato a More with Less do prompt mestre (identidade não confirmada).

## asgari2026morewithless

**Objetivo:** Seleção de casos de teste em caixa-preta para reduzir o custo de avaliar agentes.

- Mudanças de modelo, prompt, scaffold, ferramentas ou ambiente exigem testes repetidos de sistemas agênticos. — p. 1: "changes to the model, prompt, scaffold, tools, or execution environment require repeated testing" **[VERIFICADO]**
- Com 20% do orçamento, a seleção reduziu o custo de avaliação em 79% com erro absoluto de 0,8 ponto percentual na taxa de sucesso. — p. 18: "The absolute error in Success Rate estimation is 0.8 percentage points in both cases" **[VERIFICADO]**

**Relação com o MORSM-AI:** Relevante para o custo da própria pesquisa (seção 43 do prompt mestre): avaliar agentes é caro e repetido; o MORSM-AI avalia com casos locais determinísticos sem chamadas de IA. Candidato a More with Less do prompt mestre (identidade não confirmada).

