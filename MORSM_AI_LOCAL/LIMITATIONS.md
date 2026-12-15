# Limitações conhecidas (Passo 01)

- **Corpus reconstruído.** `data/corpus_01.json` foi extraído do relatório Markdown histórico, não do JSON bruto do notebook; a seção 10 do relatório compara textos, alvos e IDs com as tabelas históricas.
- **Equivalência semântica pendente.** As traduções PT/EN e as variantes concise/detailed não tiveram revisão humana (`human_review_pending`); diferenças de comprimento não implicam equivalência de conteúdo.
- **Amostra pequena e não aleatória.** 12 famílias (tokenização) e 6 famílias (teacher forcing) escolhidas por desenho; intervalos bootstrap são descritivos, não inferência populacional; nenhum teste de hipótese.
- **Alvos curtos.** As referências têm de 1 a 7 tokens; a CE é dominada pela primeira posição, onde o modelo prefere aberturas como "Sure"/"```". Teacher forcing mede previsibilidade de uma continuação fixa, não qualidade nem sucesso funcional.
- **Suporte do Hcond plug-in.** Em textos curtos, muitos contextos ocorrem uma única vez; Hcond ≈ 0 reflete suporte, não previsibilidade. H0 cresce com N por construção.
- **Hardware diferente do Colab.** GPU local (RTX 5070 Laptop, FP16) versus Tesla T4: kernels diferentes geram diferenças numéricas pequenas em logits; reprodutibilidade bit a bit entre hardware não é prometida.
- **Controles sintéticos.** Sequências de símbolos não são linguagem; servem só para validar estimadores (H0 invariante à ordem; Hcond sensível).
- **Manifesto de misturas.** Apenas instrumentação: B = 0, proporções indefinidas; contagens stand-alone não equivalem a tokens renderizados.
- **01-B — fatorial sem réplica.** Uma geração gulosa por célula e 4 famílias: não há erro puro nem inferência confirmatória; efeitos são descritivos e heterogêneos.
- **01-B — avaliador conservador.** Respostas com texto extra ou fora do formato exato recebem ND (não há busca de substrings); a taxa de sucesso é apresentada como limite inferior e como taxa entre semânticas conhecidas.
- **01-B — simulação.** As verdades são populacionais; o vencedor de RMSE depende de N, K e estrutura e não define estimador universal para textos reais curtos.
- **Determinismo de GPU.** Não foi forçado `torch.use_deterministic_algorithms`; uma passagem por probe; repetição local pode diferir no último dígito.
