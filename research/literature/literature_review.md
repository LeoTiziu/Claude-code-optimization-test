# Revisão da literatura — rascunho v0 (revisão narrativa, não sistemática)

**Tipo e escopo.** Revisão narrativa, **não** PRISMA. Fontes: Crossref, arXiv, ACL Anthology e páginas oficiais, com buscas registradas em `search_log.csv` (29). Scopus, Web of Science, IEEE Xplore e ACM DL não foram consultadas. Cada afirmação abaixo vem de uma ficha (`fichas.md`) cujo trecho literal foi conferido na página do PDF; a página citada é a do PDF baixado (preprint, salvo indicação). A interpretação ("para o MORSM-AI") é deste projeto. Os fundamentos de RSM e DOE (Box e Wilson, Vining e Myers, Myers et al., Derringer e Suich, Deb et al.) têm metadados verificados, mas seus textos ainda não foram lidos; por isso não aparecem aqui com afirmações de conteúdo.

## 1. Eficiência e custo de agentes de programação

[li2026tokeneconomizer] reduz o custo médio em tokens em 18,4–30,9% com sucesso comparável, por um controlador externo que injeta micro-habilidades, poda ferramentas e interrompe ciclos de falha (p. 1). O estudo usa 5 configurações agente–modelo nas mesmas 277 tarefas (p. 7), três seeds com desvio-padrão (p. 8) e custo que inclui a sobrecarga do controlador (p. 17); a configuração foi fixada em execuções de desenvolvimento nos mesmos repositórios avaliados (p. 15). [lulla2026agentsmd] observa queda de cerca de 20% nos tokens de saída com AGENTS.md (p. 4), concentrada em poucas execuções muito caras (p. 4), sem medir a correção (p. 4). [zhao2026pairing] mostra que os tokens cobrados por tarefa resolvida variam mais de 20 vezes entre harnesses (p. 1). [li2026morewithless] parte de que uma mesma tarefa admite caminhos com menos tokens (p. 2) e alerta que limitar contexto ou interações pode descartar informação relevante (p. 1).

*Para o MORSM-AI:* o consumo varia muito com a configuração e tem cauda pesada, o que justifica modelar variância e não só média; a economia precisa ser avaliada junto com a qualidade.

## 2. Compactação e gestão de contexto

[lindenbauer2025complexity] verifica que o mascaramento de observações mantém a taxa de resolução (p. 7), que as estratégias reduzem custo em mais de 50% (p. 9) e que gerar resumos custa até 7,2% do custo da instância (p. 9). [chen2026compactbench] mostra perda de informação relevante sob compactação agressiva (p. 11) e efeito do momento da compactação dependente do tipo de tarefa (p. 7). [dixit2026focus] parte do crescimento linear do histórico e do custo quadrático de inferência (p. 1) e trata a compressão como preservação de decisões (p. 9). [tirmazi2026compaction] inicia a análise formal da compactação (p. 1).

*Para o MORSM-AI:* sustenta o fator C1, a medida de retenção (Y4) e a regra de contar o custo do próprio resumo na economia líquida.

## 3. Compressão e otimização de prompts

[jiang2023llmlingua] comprime prompts com um controlador de orçamento por componente (p. 3) e registra perda de desempenho em compressões excessivas (p. 9). [pan2024llmlingua2] usa destilação de dados a partir de um LLM (p. 2). [zehle2025capo] trata o comprimento do prompt como objetivo adicional (p. 2) e usa teste t pareado na eliminação de candidatos (p. 29).

*Para o MORSM-AI:* técnicas que atuam sobre a entrada de uma chamada; não otimizam a configuração de um agente em sessão longa nem consideram ruído.

## 4. DOE e RSM aplicados a LLMs

[mao2026mixture] mostra que a escolha da mistura de dados de pré-treino tem a estrutura de um experimento de misturas (p. 1) e usa delineamentos I-ótimos robustos ao modelo (p. 9). [ying2026orderofaddition] usa experimentos de ordem de adição para a ordem dos elementos do prompt (p. 1). [vazquez2025factorial] avalia LLMs como construtores de fatoriais fracionados (p. 1), uso inverso ao do MORSM-AI.

*Para o MORSM-AI:* há precedentes de DOE e RSM com LLMs, mas nas fontes lidas nenhum trata configuração de agentes, fatores de ruído ou otimização robusta de média e variância.

## 5. Benchmarks de agentes de programação

[jimenez2023swebench] reúne 2.294 problemas de issues reais em 12 repositórios (p. 1). [zhang2025swebenchlive] aponta risco de sobreajuste a benchmarks estáticos (p. 3). [zhu2026swecontext] observa que os benchmarks tratam tarefas como independentes (p. 1) e propõe medir eficiência em tokens no reaproveitamento de contexto (p. 2).

*Para o MORSM-AI:* os 8 benchmarks próprios são menores e controlados (estado inicial congelado, casos independentes, requisitos distribuídos ao longo das tarefas), condição para o DOE, com custo de validade externa a declarar.

## 6. Método em estudos empíricos com LLMs e custo de avaliação

[baltes2025guidelines] trata a falta de versão, configuração ou parâmetros como motivo de revisão (p. 24) e a seção de limitações genérica como problema mais sério (p. 59). [wagner2024guidelines] lembra que o desempenho pode mudar com o tempo mesmo com versão conhecida (p. 1) e que não relatar parâmetros prejudica a reprodutibilidade (p. 1). [asgari2026morewithless] observa que mudanças de modelo, prompt, ferramentas ou ambiente exigem testes repetidos (p. 1) e estima a taxa de sucesso com erro de 0,8 ponto usando 20% do orçamento (p. 18).

*Para o MORSM-AI:* registrar versão, parâmetros e bloco temporal de cada ensaio; declarar a ausência de baseline com LLM aberto; avaliar localmente sem chamadas de IA.
