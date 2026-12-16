# MORSM-AI — Referencial matemático e estatístico do projeto completo

**Versão:** 1.1 (consolidada) — 16/12/2026
**Base:** `MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md` (SHA-256 `0d9c19f6e2b2e353de6574249716cc7816e7fc744e6280edca5870ef34aa7c53`) e `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md` (SHA-256 `45e231f20ffa008f9cf9bbb89ad029e5a86ba15aa9f2ec1940c132ae1654c291`), ambos preservados sem alteração.
**Gerado por:** `build_referencial_v1_1.py`; o corpo do v1.0 (da seção 0 até as referências) entra integral e cada bloco MAT recebe uma linha **Estado v1.1**; o cabeçalho do v1.0 (versão, natureza, projeto, ambiente e o parágrafo sobre identidades) é substituído por este e permanece no arquivo v1.0.
**Natureza:** documento vivo; uma revisão futura cria a versão 1.2 sem apagar esta.

> **O que muda na v1.1.** (1) Cada bloco é classificado como **IDENTIDADE MATEMÁTICA** (vale por construção, sob os pressupostos declarados), **MÉTODO TESTADO** (implementado, testado e aplicado a dados reais num passo executado), **HIPÓTESE TESTADA** (afirmação empírica já confrontada com dados, com o resultado) ou **PROPOSTA NÃO TESTADA** (planejamento; nenhum resultado). (2) A extensão do 02-B.M foi incorporada como MAT-22. (3) Os usos futuros da geometria de Mahalanobis (DOE, misturas, otimização robusta, monitoramento) estão em MAT-23, todos como propostas não autorizadas. (4) Correções: formulação do truncamento (04.3), variância em três níveis (06.4), cópia dos arquivos congelados (MAT-12). Nenhuma equação do v1.0 foi alterada.

## Controle de versões

| Versão | Data | Conteúdo | SHA-256 |
|---|---|---|---|
| 1.0 | 15/12/2026 | Referencial completo, MAT-00 a MAT-21 | `0d9c19f6e2b2e353de6574249716cc7816e7fc744e6280edca5870ef34aa7c53` |
| 1.1-ext-02BM | 16/12/2026 | Extensão Mahalanobis (MAT-M01 a M07), Passo 02-B.M | `45e231f20ffa008f9cf9bbb89ad029e5a86ba15aa9f2ec1940c132ae1654c291` |
| 1.1 | 16/12/2026 | Consolidação: v1.0 integral + estados + MAT-22 + MAT-23 + quadro validado × hipótese | este arquivo |

## Validado × hipótese × proposta (estado em 16/12/2026)

Só entram resultados conferidos nos relatórios locais e adendos citados; os Passos 01, 01-B e 02 estão nos respectivos relatórios e pareceres e não são resumidos aqui.

| Afirmação | Classe | Resultado | Evidência |
|---|---|---|---|
| $T_{tot}=T_{in}+T_{out}$, EOS incluído, truncado ⇔ sem EOS ∧ $T_{out}$ = cap | regra de medida, conferida (não é identidade) | 4620/4620 registros do 02-B; 160 truncados; 0 com EOS no teto | relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0` |
| $H_{raw,1}$, $p_{max}$, margem e $T_{in}$ dependem só do prefixo | MÉTODO TESTADO | amplitude 0 nas 10 gerações de cada uma das 312 variantes | relatório 02-B.M rev1 e adendo `02BM-closing-1.0.0` |
| Atributos pré-geração úteis como preditor operacional (modelo C) | HIPÓTESE TESTADA | NÃO DEMONSTRADA: critério atendido em 3/3 respostas na CV por instância, 1/3 no LOFO e 0/3 no externo; no externo a prevalência (Brier 0,2502) supera C (0,3000) | relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0` |
| A discriminação agrupada de C vem de diferenças entre famílias | HIPÓTESE TESTADA | compatível, não demonstrada: C em GROUP, AUC agrupada 0,7719 × média por família 0,4916 (0,5833 sem F08); não se afirma ausência de sinal dentro das famílias | relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0`; relatório 02-B.M rev1 e adendo `02BM-closing-1.0.0` |
| Mahalanobis (D_LW) acrescenta valor preditivo a C | HIPÓTESE TESTADA | NÃO DEMONSTRADA; Brier D_LW × C: GROUP 0,1949 × 0,1942; LOFO 0,2424 × 0,2307; EXT 0,2957 × 0,3000; sem vantagem sobre a euclidiana. **Linha encerrada** por decisão do responsável (16/12/2026) | relatório 02-B.M rev1 e adendo `02BM-closing-1.0.0` |
| Distância ao centro identifica famílias novas | HIPÓTESE TESTADA | NÃO DEMONSTRADA: AUC de origem 0,511 [0,457; 0,564]; externas, exceto X01, no centro da nuvem | relatório 02-B.M rev1 e adendo `02BM-closing-1.0.0` |
| kNN sinaliza novidade | HIPÓTESE TESTADA — exploratória, não validada | AUC de origem 0,732 [0,682; 0,779], IC sem ajuste de multiplicidade; origem externa é proxy | relatório 02-B.M rev1 e adendo `02BM-closing-1.0.0` |
| Distância como regra de abstenção | HIPÓTESE TESTADA | só diagnóstico: reduz risco ao rejeitar famílias novas inteiras; as curvas de D²_LW e de $1-\hat p$ se cruzam, sem superioridade de nenhuma | relatório 02-B.M rev1 e adendo `02BM-closing-1.0.0` |
| Temperatura 0,9 × 0,3 reduz o sucesso normalizado | HIPÓTESE TESTADA | replicado em sinal no domínio: −7,22 p.p. [−12,22; −2,41] (desenvolvimento) e −10,83 p.p. [−17,08; −4,38] (externas); intervalo de predição para família nova [−20,67; +6,23] inclui zero; não é regra universal | relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0` |
| Estilo detalhado × conciso altera o sucesso | HIPÓTESE TESTADA | NÃO DEMONSTRADA: −4,63 p.p. [−10,93; +2,04] no desenvolvimento, +3,75 p.p. [−3,75; +11,25] nas externas | relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0` |
| Contrato estruturado aumenta tokens e truncamento | HIPÓTESE TESTADA | tokens +12,92 (dev) e +6,025 (ext); truncamento +8,80 p.p. no dev, concentrado em F08 (92/97) | relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0` |
| concise/plain/T0,3 é o tratamento a usar | HIPÓTESE TESTADA | não dominado no desenvolvimento e nas externas, mas não único: baseline, não ótimo robusto | relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0` |
| O "V_intra" do Pareto é ruído de amostragem | HIPÓTESE TESTADA | NÃO como variância estocástica pura: V_intra = $W+B_I$. A parcela entre sementes é minoritária na variância total (21,1 % dev; 18,1 % ext), maioria dentro de V_intra no agregado (71 % dev; 77 % ext) e menor que B_I no tratamento primário concise/plain/T0,3 (W 10,87; B_I 23,85) | relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0` |
| Efeito do feedback F0–F3 no reparo | PROPOSTA NÃO TESTADA | campanha 02-C não executada | — |
| RSM, misturas, robustez, otimização, Static/Adaptive | PROPOSTA NÃO TESTADA | — | MAT-09 a MAT-21, MAT-23 |

## 0. Instruções permanentes ao Claude Code

1. Ler este documento em conjunto com `CLAUDE.md`, `README.md` e o prompt específico do passo autorizado. Consultar somente a seção necessária durante a implementação para evitar consumo desnecessário de contexto. Não executar automaticamente os passos 03–10.
2. Fontes internas prioritárias: `historico/01.md`, `01B.md`, `02.md`, `02B.md`, `02C.md`, corpora/planos congelados de `data/` e novos relatórios locais aprovados. O starter Python foi reconstruído dos relatórios, não dos notebooks originais. Auditar diferenças antes de alegar reprodução literal. Não usar resultados históricos como se fossem novas observações.
3. Identificar cada família de equações por seu código (MAT-XX). Em cada relatório indicar equação, versão, hipótese, implementação, teste de validação, unidade, dados usados, resultado e limitação.
4. Classificar métodos: **[BASE]** identidade/definição matemática ou regra de mensuração; **[P01/P02]** protocolo anterior a reexecutar localmente; **[PROPOSTA]** metodologia futura a validar e congelar antes de utilizar; **[OPCIONAL]** alternativa, somente se justificada. Uma identidade pode estar correta e ainda assim ser inadequada ao problema sob pressupostos violados.
5. Antes de qualquer inferência real, congelar plano, seeds, modelo/tokenizer, implementação, critérios de qualidade, regras de parada, hipóteses, estimador, tolerâncias, margens e versão do ambiente. GPU e CPU, FP16 e FP32, modelo e tokenizer diferentes constituem perfis diferentes; não misturar silenciosamente. Fallback não pode mascarar erro de código.
6. Usar testes analíticos e sintéticos separados dos dados reais. A execução bem-sucedida de um teste matemático não constitui evidência empírica. Se uma hipótese não for sustentada, preservar o resultado negativo; não ajustar a regra retrospectivamente para obter melhor indicador.
7. Nunca substituir ND por zero. Separar unidade experimental, réplica, bloco, tarefa, instância, família, posição de token e tentativa. Não tratar posições ou testes da mesma corrida como independentes. Preservar raw, log de tentativas, hashes, versões e justificativas.
8. Quando alterar modelo ou equação empírica, registrar `DECISIONS.md`, `CHANGELOG.md`, `PROTOCOL.md` e nova versão desta referência, sem apagar a anterior. Qualquer mudança após observar dados é exploratória e exige confirmação independente. Para reclassificar respostas antigas, usar avaliação versionada separada, com original preservado.
9. Gerar relatório mesmo com bloqueio, incluindo traceback, cobertura do plano, denominadores e resultados parciais. Não declarar PASS científico automaticamente. O usuário autoriza o próximo passo após avaliação.
10. Os modelos locais medem inferência experimental; os tokens do Claude Code durante desenvolvimento são outro processo. Não confundir consumo lógico de contexto, tokens gerados, tokens faturáveis, cache e custo monetário.

### 0.1. Histórico e limites de evidência

| Etapa | Evidência histórica (Colab) | Situação nesta referência |
|---|---|---|
| 01 | 48 textos, 12 controles, 24 pontuações de continuação fixa | Reexecução local, não geração livre |
| 01-B | 6.000 sequências sintéticas, 84 textos, estimadores e geração | Reexecução local; revisar equivalência e viés |
| 02 | 432 transformações de logits fixos, 504 gerações (480 principais) | Fatorial exploratório, sem RSM quadrática |
| 02-B | 720 gerações principais + 60 de código | Multivariada, avaliação de código e Pareto discreto |
| 02-C | 780 registros reavaliados, 0/144 novas correções registradas | Auditoria histórica concluída; efeito do feedback ainda não observado |
| 03–10 | Planejamento; piloto antigo do agente e simulações não são validação confirmatória | Propostas sujeitas a novos gates |

O 02-C histórico reportou 277→389 sucessos em 720 respostas curtas, consumo original 61.430 tokens; 59/60 códigos funcionalmente aprovados após revisão; F08 com 9 corretas, 79 incorretas, 32 indeterminadas. São referências históricas de reprodutibilidade, não metas a forçar nem efeitos prospectivos. O 02-B histórico indicou piora da predição fora da família ao incorporar métricas informacionais. A utilidade de entropia como preditor geral permanece não demonstrada.

### 0.2. Índice de aplicação

| Passo | Seções deste documento | Decisão principal |
|---|---|---|
| 00 | MAT-00, 11, 12 | Integridade e perfil computacional |
| 01 | MAT-01, 02 | Medir representação e informação |
| 01-B | MAT-02, 03, 05 | Avaliar estimadores e efeitos de redação |
| 02 | MAT-04, 05, 06 | Compreender amostragem, consumo, robustez discreta |
| 02-B | MAT-05, 06, 07 | Avaliar generalização e funcionalidade |
| 02-C | MAT-06, 07, 08 | Normalização e custo causal do feedback |
| 03 | MAT-09, 10 | Ajustar e validar superfícies de resposta |
| 04 | MAT-13 | Otimizar composição do contexto |
| 05 | MAT-14, 15 | Média, variância e covariância sob ruído |
| 06 | MAT-16, 17 | Otimização robusta multiobjetivo e risco |
| 07 | MAT-18 | Confirmação em projetos e não inferioridade |
| 08 | MAT-19 | Transferência para outros modelos e Claude Code |
| 09 | MAT-20 | Static/Adaptive, atualização e drift |
| 10 | MAT-21 | Relatório, artigo e reprodutibilidade |

## MAT-00 — Notação, unidades e estrutura experimental [BASE]

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (notação e convenções de medida); aplicada em todos os passos executados.

Para evitar conflitos entre $T$ (temperatura e tokens) e $B$ (orçamento e matriz quadrática), adotar:

| Símbolo | Definição |
|---|---|
| $\tau$ | Temperatura de amostragem, adimensional |
| $p_{\mathrm{top}}$, $k$ | Top-P e Top-K |
| $T_{in},T_{out},T_{tot}$ | Contagem de tokens de entrada, saída e total |
| $\mathcal B$ | Orçamento suplementar de contexto, em tokens |
| $\mathbf B$ | Matriz simétrica de coeficientes quadráticos da RSM |
| $\mathbf x\in\mathbb R^d$ | Fatores de processo quantitativos codificados |
| $\mathbf m\in\mathbb R^q$ | Proporções da mistura, soma 1 |
| $\mathbf z\in\mathbb R^s$ | Fatores de ruído quantitativos, centrados quando declarado |
| $c$ | Fator categórico ou vetor de contrastes |
| $u=(\mathbf m,\mathbf x,c)$ | Decisão controlável |
| $g,j,r$ | Família/projeto, instância/caso, réplica/semente |
| $h,t$ | Índice de chamada/turno e de posição do token |
| $Y$ | Resposta escalar genérica; $\mathbf Y$ vetor de respostas |
| $S$ | Indicador binário de sucesso; usar $s_t$ para surpresa informacional |
| $Q$ | Qualidade funcional de 0 a 100 (projetos completos) |
| $\mu_Y,\sigma_Y^2$ | Média e variância operacionais |
| $\widehat{\boldsymbol\beta}$, $\mathbf X$ | Estimativa dos parâmetros e matriz de planejamento/modelo |
| $\Sigma_z$ | Covariância da distribuição operacional dos ruídos |
| $\Sigma_\varepsilon$ | Covariância residual das respostas |

**Unidade:** no 02/02-B uma geração em um prompt e condição de amostragem; no 02-C uma tentativa de correção de um caso inicial fixo; nos projetos completos um workload/sessão independente, contendo tarefas encadeadas. Uma semente repetida entre tratamentos pode produzir pareamento, não novos projetos. Famílias e casos deliberadamente selecionados não constituem amostra aleatória de toda programação. Definir população-alvo, pesos, estimando e horizonte antes de inferência.

**Unidades:** entropia em bits/símbolo ou bits/token, probabilidade adimensional, variância de tokens em tokens², tempo em s, Q em pontos percentuais de uma escala 0–100; reportar diferenças de probabilidades em pontos percentuais quando pertinente. ND é indefinido/ausente, não zero. Todas as raízes, logs e divisões exigem domínio válido.

## MAT-01 — Tokenização, comprimento e orçamento [P01/P02]

### 01.1. Representação

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (definições) + MÉTODO TESTADO: contagem pelo prompt renderizado, identidade do tokenizer (151936; 271 não mapeados; EOS 151645/151643) verificada em todos os perfis (Passos 01–02-B).

$$ (v_1,\ldots,v_N)=\operatorname{Tok}_{M}(s),\qquad N=|\operatorname{Tok}_{M}(s)| $$

$M$ é a revisão fixa do tokenizer. Para o texto $s$, $L_b=|\operatorname{UTF8}(s)|$ bytes e $L_c$ é o número de pontos de código Unicode (não número de grafemas). Registrar IDs, peças, roundtrip e tokens especiais. O token não é necessariamente uma palavra.

$$ D_b=N/L_b,\qquad D_c=L_c/N,\qquad D_w=N/L_w $$

$L_w$ é a quantidade de palavras segundo regra explícita. Razões com denominador zero são ND. O custo renderizado é:

$$ T_{in}=|\operatorname{Tok}_M(\operatorname{ChatTemplate}(\text{mensagens}))|,\quad O=T_{in}-N. $$

Não somar comprimentos tokenizados isoladamente supondo aditividade. Template, delimitadores e fronteiras podem alterar a segmentação. Validar IDs do chat pela renderização seguida de tokenização sem duplicar tokens especiais. Para teacher forcing, conferir igualdade dos IDs obtidos por concatenação e tokenização conjunta; se não coincidir, explicitar qual continuação tokenizada foi pontuada.

### 01.2. Comparações pareadas

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (definições de Δ e R) + MÉTODO TESTADO no Passo 01/01-B; razões entre tokenizers não são transferíveis.

Para a família $g$, comparar estratégias A e B:

$$ \Delta_g=T_{A,g}-T_{B,g},\qquad R_g=100\frac{T_{B,g}-T_{A,g}}{T_{B,g}}. $$

$R_g>0$ indica redução de A em relação a B. Média de razões e razão de totais têm estimandos diferentes. Não generalizar economia de um tokenizer para outro; conservar equivalência semântica de traduções.

## MAT-02 — Teoria da informação e teacher forcing [P01/P02]

### 02.1. Entropia empírica marginal

> **Estado v1.1:** IDENTIDADE MATEMÁTICA + MÉTODO TESTADO (Passo 01).

$$ n_i=\sum_{t=1}^N \mathbf1(v_t=i),\qquad \widehat p_i=n_i/N,\qquad \widehat H_0=-\sum_{i:n_i>0}\widehat p_i\log_2\widehat p_i. $$

Convenção $0\log 0=0$. Para $K_{obs}$ símbolos observados:

$$0\le\widehat H_0\le\log_2 K_{obs}\le\log_2 N,\quad K_{eff}=2^{\widehat H_0},\quad H_{norm}=\widehat H_0/\log_2 K_{obs}. $$

$H_{norm}$ é ND para $K_{obs}\le1$. A entropia marginal não informa ordem, significado, dificuldade, correção ou retenção. Seu limite depende de N; não otimizar diretamente H0 esperando maximizar qualidade.

### 02.2. Transições e informação mútua

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (identidades de H e I) + MÉTODO TESTADO (Passos 01/01-B); a interpretação em amostra curta é limitada, como o texto declara.

Para $N\ge2$, usar os mesmos $n=N-1$ pares adjacentes:

$$ n_{ab}=\sum_{t=1}^{N-1}\mathbf1(v_t=a,v_{t+1}=b),\quad p_{ab}=n_{ab}/n,\quad p_{a\cdot}=\sum_b p_{ab},\quad p_{\cdot b}=\sum_a p_{ab}. $$

$$ H(A,B)=-\sum_{ab}p_{ab}\log_2p_{ab},\qquad H(B|A)=H(A,B)-H(A)=-\sum_{ab:p_{ab}>0}p_{ab}\log_2(p_{ab}/p_{a\cdot}). $$

$$ I(A;B)=H(B)-H(B|A)=\sum_{ab:p_{ab}>0}p_{ab}\log_2\frac{p_{ab}}{p_{a\cdot}p_{\cdot b}}. $$

Usar marginais derivadas dos pares, não $H_0$ de todos os N tokens como substituto de H(B). As identidades valem para a mesma distribuição. Em amostra curta com contextos únicos, Hcond plug-in pode ser zero e MI alta sem evidência de previsibilidade em novas sequências. Reportar ocupação, número de contextos singleton, N/K² e histogramas. N<2: ND. N-gramas repetidos: para ordem $a$, $r_a=1-\#\text{n-gramas distintos}/(N-a+1)$, quando N≥a.

Para processo estacionário, taxa de entropia $h=\lim_{n\to\infty}H(V_n|V_1,\ldots,V_{n-1})$, quando existe; não equiparar automaticamente a Hcond de primeira ordem.

### 02.3. Probabilidades do modelo

> **Estado v1.1:** IDENTIDADE MATEMÁTICA + MÉTODO TESTADO: $H_{raw,1}$, $p_{max}$ e margem medidos nos Passos 02/02-B; invariância exata ao sorteio para prefixo fixo verificada em 3120 gerações (amplitude 0; 02-B.M).

Com logits $\ell_{t,i}$ para a posição t e prefixo anterior, distribuição crua:

$$ p_{t,i}=\frac{e^{\ell_{t,i}}}{\sum_j e^{\ell_{t,j}}},\quad \log p_{t,i}=\ell_{t,i}-\operatorname{LSE}(\boldsymbol\ell_t). $$

Calcular logsumexp estável, e entropia sobre toda a cabeça ou suporte explicitamente indicado:

$$ H_{pred,t}=-\sum_i p_{t,i}\log_2p_{t,i},\quad p_{max,t}=\max_i p_{t,i},\quad M_t=p_{(1),t}-p_{(2),t}. $$

$p_{(1)},p_{(2)}$ são as duas maiores probabilidades. Rank do alvo: $1+\#\{i:p_i>p_{alvo}\}$, explicitar política de empate. Top-5 para visualização, massa restante $1-\sum_{i\in top5}p_i$; nunca usar só top-5 para H completa.

### 02.4. Surpresa, cross-entropy e perplexidade

> **Estado v1.1:** IDENTIDADE MATEMÁTICA + MÉTODO TESTADO (teacher forcing no Passo 01). KL/JS [OPCIONAL]: PROPOSTA NÃO TESTADA.

Para continuação fixa $v^*_{1:L}$, teacher forcing condiciona cada posição à referência anterior, não a uma saída livre:

$$ s_t=-\log_2P_M(v_t^*|s,v_{<t}^*),\quad S_{seq}=\sum_{t=1}^L s_t,\quad CE=S_{seq}/L,\quad PPL=2^{CE}. $$

$$ P_M(v^*_{1:L}|s)=\prod_{t=1}^L P_M(v_t^*|s,v_{<t}^*)=2^{-S_{seq}},\qquad BPB=S_{seq}/L_{b,alvo}. $$

Alinhar logits da posição anterior ao token-alvo; declarar inclusão/exclusão de EOS e mesmos critérios para comparações. Não multiplicar probabilidades pequenas em ponto flutuante: acumular log. CE de referência e média Hpred têm significados diferentes; CE não é necessariamente maior que Hpred para uma realização observada. PPL depende do tokenizer e da referência; BPB só torna comparações mais interpretáveis para textos idênticos e sob protocolo equivalente. Surpresa da resposta conhecida não é feature disponível na decisão antes de gerar.

**[OPCIONAL]** Para distribuições comparáveis em suporte comum:

$$ D_{KL}(P||Q)=\sum_i p_i\log_2(p_i/q_i),\quad H(P,Q)=H(P)+D_{KL}(P||Q),\quad JS(P,Q)=\tfrac12 D_{KL}(P||M)+\tfrac12 D_{KL}(Q||M),\ M=(P+Q)/2. $$

KL é assimétrica e pode ser infinita; JS em bits ∈[0,1]. Considerar apenas se a pergunta experimental justificar; não confundir distribuição empírica dos símbolos com distribuição condicional do modelo. Entropias de Rényi/Tsallis não fazem parte do protocolo inicial; eventual extensão exige definição, justificativa, controle de multiplicidade e comparação independente.

## MAT-03 — Estimação de entropia, simulação e testes [P01/P02]

### 03.1. Estimadores

> **Estado v1.1:** MÉTODO TESTADO (Passo 01-B: viés e RMSE em processos sintéticos); nenhum estimador eleito como universal.

Plug-in: fórmula de MAT-02. Para amostra de tamanho n, Miller–Madow:

$$ \widehat H_{MM}=\widehat H_{plugin}+\frac{K_{obs}-1}{2n\ln 2}. $$

Correção de primeira ordem; não pressupor bom desempenho em suporte esparso ou transições dependentes. Aplicar separadamente às entropias necessárias para Hcond/MI, com marginais coerentes, mesmo N−1 para os pares. Não cortar valores negativos ou acima do limite; reportar fração fora de faixa.

Dirichlet simétrico com parâmetro $a=1/2$ no suporte conhecido de tamanho K:

$$ \widetilde p_i=\frac{n_i+a}{n+Ka},\quad \widehat H_{D}=-\sum_i\widetilde p_i\log_2\widetilde p_i. $$

É entropia da média posterior de probabilidades, **não** média posterior da entropia. Para pares, aplicar prior a K² células e derivar marginais do joint; para H0 usar prior marginal explicitamente separado. Não pressupor que o vocabulário observado é suporte verdadeiro. Caso se deseje a média posterior de H como alternativa: com $a_i'=n_i+a$ e $A'=\sum_i a_i'$, $E[H(p)|n]=(\psi(A'+1)-\sum_i(a_i'/A')\psi(a_i'+1))/\ln2$, onde $\psi$ é digama. Esta alternativa não substitui silenciosamente o estimador anterior.

### 03.2. Processos sintéticos conhecidos

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (verdades analíticas) + MÉTODO TESTADO (campanha sintética do 01-B).

N={30,120,500,2000,10000}; K={2,4,8,32}; estruturas IID uniforme, periódico com fase uniforme, Markov estacionário simétrico; 100 repetições/condição, 60 condições = 6.000 sequências, 54.000 estimativas (3 métricas × 3 métodos). Referência:

- IID: $H_0=H(B|A)=\log_2 K$, $I=0$.
- Periódico: $H_0=\log_2 K$, $H(B|A)=0$, $I=\log_2 K$ na distribuição estacionária.
- Markov: $P_{ii}=0,7$, $P_{ij}=0,3/(K-1)$ para $i\ne j$, $\pi_i=1/K$; inicializar na estacionária.

$$ H(B|A)=-0,7\log_2(0,7)-0,3\log_2[0,3/(K-1)],\quad I=\log_2K-H(B|A). $$

A verdade populacional periódica não exige histograma exatamente uniforme para qualquer realização finita. Comparar estimativa à verdade de referência, não a um estimador de outra amostra.

### 03.3. Viés, dispersão e erro quadrático

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (MSE = viés² + variância com divisor R) + MÉTODO TESTADO (01-B).

Para R replicações de uma estimativa $\widehat\theta_r$ e verdade $\theta$:

$$ \overline{\widehat\theta}=R^{-1}\sum_r\widehat\theta_r,\quad Bias=\overline{\widehat\theta}-\theta,\quad Var_{pop}=R^{-1}\sum_r(\widehat\theta_r-\overline{\widehat\theta})^2. $$

$$ MSE=R^{-1}\sum_r(\widehat\theta_r-\theta)^2=Bias^2+Var_{pop},\quad RMSE=\sqrt{MSE},\quad MCSE=\frac{s_{R-1}}{\sqrt R}. $$

A identidade MSE utiliza divisor R; MCSE para média de simulações independentes usa DP amostral. Reportar R, viés, RMSE, MCSE, faixa, ocupação e singleton. Comparar métodos por estrutura/N/K, não eleger vencedor universal em corpus reduzido.

### 03.4. Permutação e múltiplas comparações

> **Estado v1.1:** MÉTODO TESTADO (permutações do Passo 01); Bonferroni/Holm são regras de procedimento.

Permutar ordem dos tokens mantendo histograma, sob nulidade de ordem permutável. Para estatística W, alternativa inferior (ex. Hcond observado menor):

$$ p_{perm}=\frac{1+\sum_{b=1}^{B_p}\mathbf1(W^{(b)}\le W_{obs})}{B_p+1}. $$

Definir direção antes; alternativa superior inverte desigualdade, bilateral usar estatística de afastamento predefinida. $B_p=1000$ por texto na campanha de 48 textos. Bonferroni: $p_{adj}=\min(1,m p)$ ou $\alpha/m$. Holm como alternativa predefinida. O teste depende da nulidade e da troca válida; não é teste de compreensão do modelo.

## MAT-04 — Temperatura, Top-K, Top-P e geração [P01/P02]

### 04.1. Transformação da distribuição

> **Estado v1.1:** IDENTIDADE MATEMÁTICA ($dH/d\tau$ derivada e conferida numericamente no Passo 02) + MÉTODO TESTADO.

Para conjunto V de IDs válidos, $\tau>0$ e logits fixos:

$$ p_i(\tau)=\frac{\exp(\ell_i/\tau)}{\sum_{j\in V}\exp(\ell_j/\tau)},\quad i\in V. $$

A cabeça crua inclui IDs não mapeados; registrar massa removida $\sum_{i\notin V}p^{raw}_i$ antes da renormalização. Não mascarar sem registrar o efeito. Definir $Z(\tau)=\sum_{i\in V}e^{\ell_i/\tau}$ e $\bar\ell=\sum_i p_i\ell_i$:

$$ H(\tau)=[\ln Z(\tau)-\bar\ell/\tau]/\ln2. $$

Derivação: $\frac{d\ln Z}{d\tau}=-\bar\ell/\tau^2$ e $\frac{d\bar\ell}{d\tau}=-\operatorname{Var}_{p_\tau}(\ell)/\tau^2$; portanto

$$\boxed{\frac{dH}{d\tau}=\frac{\operatorname{Var}_{p_\tau}(\ell)}{\tau^3\ln2}\ge0.}$$

Só vale para logits e suporte fixos, sem filtros que mudam o conjunto. Não implica que temperatura maior aumente comprimento, qualidade ou entropia média de trajetórias diferentes.

### 04.2. Filtros

> **Estado v1.1:** MÉTODO TESTADO: filtros conferidos contra os scores reais da biblioteca (tolerância 2e−4; Passos 02/02-B).

Top-K: $A_k=\{i:\ell_i\ge\ell_{(k)}\}$ (implementação por limiar admite empates); k=0 desativa. $p_i^{(k)}=p_i\mathbf1(i\in A_k)/\sum_{j\in A_k}p_j$. Top-P: ordenar probabilidades após os filtros anteriores; menor m tal que $\sum_{i=1}^m p_{(i)}^{(k)}\ge p_{top}$, com política de empate explícita e inclusão do token de cruzamento; $p_{top}=1$ desativa conceitualmente. Definir $A=A_k\cap A_p$ e

$$ q_i=\frac{p_i\mathbf1(i\in A)}{\sum_{j\in A}p_j},\quad M_{removed}=1-\sum_{i\in A}p_i,\quad H_{policy}=-\sum_i q_i\log_2q_i. $$

Registrar suporte matemático e suporte numérico efetivo, ordem de filtros e tolerâncias. Validar contra scores pós-processamento da biblioteca real; diferenças por empates/precisão não são resolvidas inventando resultados. Em greedy, $q$ pontual no argmax e $H_{policy}=0$, não entropia do softmax. Não calcular $\tau=0$ pela divisão acima.

### 04.3. Geração livre

> **Estado v1.1:** MÉTODO TESTADO (regra de medida sob a política de parada EOS/cap, não identidade; Passos 02/02-B). **Formulação corrigida (v1.1):** sob parada só por EOS ou teto, truncado ⇔ (sem EOS) ∧ ($T_{out}$ = cap); EOS no último token permitido não é truncamento (`analysis_core.truncation_expected`; 0 divergências nos 4620 registros do 02-B).

$$ v_t\sim q_t(\cdot|v_{<t},s),\quad \bar H_{traj} = L^{-1}\sum_{t=1}^L H_{policy,t}. $$

A trajetória é condicionada à saída gerada. Registrar seed, EOS, cap e stop reason. Truncamento = atingiu cap sem EOS (ou censura específica da política declarada). Saídas interrompidas não são respostas completas. H da trajetória é observação pós-geração; não usar como preditor disponível antes da decisão sem definir política sequencial.

Passo 02: 12 prefixos × 6 temperaturas × 3 valores k × 2 valores p =432 transformações, não 432 logits independentes. 480 gerações amostrais + 24 greedy para diagnóstico cap48/96; greedy repetido não mede erro estocástico.

## MAT-05 — DOE, efeitos fatoriais e inferência exploratória [P01/P02]

### 05.1. Codificação e interação

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (contraste balanceado) + MÉTODO TESTADO (contrastes por instância com bootstrap por instância, Passos 02/02-B). Resultados substantivos no quadro "Validado × hipótese".

Para fator quantitativo em unidade natural $X_i$:

$$ x_i=(X_i-X_{0i})/\Delta_i,\quad \Delta_i=(X_{Hi}-X_{Lo})/2,\quad X_{0i}=(X_{Hi}+X_{Lo})/2. $$

Fatores categóricos binários podem usar −1/+1 para contraste, não continuidade física. Modelo fatorial $2^k$ completo:

$$ Y=\beta_0+\sum_i\beta_i x_i+\sum_{i<j}\beta_{ij}x_ix_j+\cdots+\varepsilon. $$

Para termo A (subconjunto de fatores), $s_A=\prod_{i\in A}x_i$ e médias de célula $\bar Y_c$ balanceadas:

$$ Effect_A=2\frac1{2^k}\sum_c \bar Y_c s_{A,c},\quad \widehat\beta_A=Effect_A/2. $$

Definir qual nível é +1, inclusive estilos. Para sucesso binário, efeito em diferença de proporções; ×100 em p.p. Calcular por família/instância e distribuição, não apenas média. Interação significa que efeito de um fator depende dos demais; não confundir efeito de redação com efeito isolado de comprimento. Em desbalanceamento, usar modelo apropriado e médias marginais explicitamente ponderadas, não contraste balanceado ingênuo.

| Etapa | Arranjo histórico |
|---|---|
| 01 | 12 famílias × 2 idiomas × 2 estilos |
| 01-B | 4 famílias × 2 idiomas × 2 estilos × 2 representações numéricas, além de originais/correções |
| 02 | 6 famílias × 2 estilos × 2 temperaturas × 2 top-p × 10 seeds =480 |
| 02-B | 18 instâncias × 2 estilos × 2 contratos × 2 temperaturas × 5 seeds =720 |
| 02-B código | 3 tarefas × 2 estilos × 2 contratos × 5 seeds =60 |
| 02-C | 12 casos × 4 estratégias × 3 seeds =144 |

Randomização, bloqueio e pareamento definidos no plano. Réplicas de sementes estimam variabilidade condicional de geração, não heterogeneidade da população de tarefas. Comparações múltiplas e análises pós-hoc devem ser explicitadas. Os fatoriais de dois níveis não permitem separar efeitos quadráticos puros; não ajustar RSM quadrática identificável a partir deles.

### 05.2. Efeitos de bloco [PROPOSTA quando aplicável]

> **Estado v1.1:** PROPOSTA NÃO TESTADA.

$$ Y_{gjr}=f(u_{gjr})+b_g+b_{j(g)}+\varepsilon_{gjr}. $$

Usar blocos fixos para projetos intencionais ou efeitos aleatórios se hipótese de população de grupos for sustentada. Interações bloco×controle quando planejadas e identificáveis. Para proporções usar GLMM/logit ou modelo marginal com agrupamento; não aplicar OLS sem verificar suporte e estimando. Não tratar apenas três sementes como fundamento de precisão confirmatória.

## MAT-06 — Consumo, qualidade, dispersão e eficiência [BASE/P01/P02]

### 06.1. Tokens por chamada e trajetória

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (contabilidade $T_{tot}=T_{in}+T_{out}$) + MÉTODO TESTADO: verificada em todos os registros dos Passos 01–02-B.

$$ T_{tot,h}=T_{in,h}+T_{out,h},\quad T_{acum}=\sum_{h=0}^{R}(T_{in,h}+T_{out,h}). $$

Incluir EOS se gerado e contar input IDs reais. Contexto repetido a cada chamada conta novamente como entrada lógica. No local, KV cache interno não elimina a definição lógica de tokens da chamada; custo físico/tempo são medidas diferentes. Se custo inicial não observado (caso 02-C artificial), medir $T_{correção}$ incremental; não atribuir zero ao custo desconhecido. Tentativas interrompidas: custo conhecido no ledger, desconhecido marcado ND.

$$ \Delta T_{fb}=T_{in}(s+fb)-T_{in}(s),\quad T_{fb,isolado}=|Tok(fb)|. $$

A primeira medida captura marginal renderizada, a segunda tamanho isolado. Feedback já está em $T_{in}$; não adicioná-lo novamente. Separar tempos de carga/aquecimento, inferência, validação e tempo completo; throughput $T_{out}/t_{geração}$ quando positivo.

### 06.2. Qualidade operacional e semântica

> **Estado v1.1:** MÉTODO TESTADO com ressalva: avaliador primário e oráculo independente do 02-B concordam em 92,41 % (346 divergências, todas em F08); a revisão humana cega está PENDENTE (pacote no adendo 02-B), então a validade do oráculo não está estabelecida.

Separar indicadores: EOS/resposta completa E; formato F; semântica C∈{correto,incorreto,ND}; sintaxe V; estrutura A; suporte ao avaliador U; testes públicos P e de confirmação H. Para respostas curtas e código, respectivamente (critérios exatos versionados):

$$ S_{strict}=\mathbf1(E\land F\land[C=correto]),\quad S_{norm}=\mathbf1(E\land F_{norm}\land[C_{norm}=correto]). $$

$$ S_{code}=\mathbf1(E\land V\land A\land U\land P\land H\land F_{aceito}). $$

Quando a campanha usa apenas seis testes funcionais (02-B), P/H representam o conjunto disponível, não inventar conjunto de confirmação. A normalização retira apenas um envoltório integral permitido; não corrige algoritmo, não extrai resposta por substring, não recupera truncamento. Código fora do subconjunto: funcionalidade ND, não falha lógica demonstrada. Compilação valida sintaxe, não execução nem qualidade. Testes finitos demonstram aprovação no domínio avaliado, não universalidade.

Se n planejadas válidas avaliadas, c corretas, e incorretas, d ND, n=c+e+d:

$$ p_{demonstrado}=c/n,\quad p_{sem}\in[c/n,(c+d)/n],\quad p_{cond}=c/(c+e). $$

O intervalo é limite lógico, não IC. p_cond exclui ND, pode sofrer seleção. Sucesso operacional estrito/normalizado usa total válido como denominador e ND como não demonstrado. Falhas de infraestrutura são reportadas separadamente; não sumir com elas nem classificá-las automaticamente como erro semântico. Reportar cobertura n/N_planejado.

### 06.3. Eficiência e custo por sucesso

> **Estado v1.1:** IDENTIDADE MATEMÁTICA + MÉTODO TESTADO (CPS e $E_{1000}$, Passos 02/02-B).

$$ \widehat p_s=\frac1n\sum_i S_i,\quad CPS=\frac{\sum_i T_i}{\sum_i S_i},\quad E_{1000}=1000\frac{\sum_i S_i}{\sum_i T_i}. $$

CPS inclui todas as tentativas do conjunto, não somente sucessos. Se nenhum sucesso, CPS ND (risco operacional elevado); não zero. Economia relativa ao baseline: $R=100(1-CPS_{novo}/CPS_{base})$. Comparações com denominadores válidos e custo equivalente. Redução de CPS após reclassificação não reduz retroativamente tokens incorridos.

Exemplo histórico 02-C: $61430/277\approx221,77$ e $61430/389\approx157,92$ tokens/sucesso; redução relativa $1-277/389\approx28,79\%$. É ganho sob novo critério operacional, não efeito prospectivo de economia de tokens. Separar ganhos de normalização e de mudança de avaliador.

### 06.4. Variância total

> **Estado v1.1:** IDENTIDADE MATEMÁTICA (lei da variância total) + MÉTODO TESTADO. **Extensão v1.1:** decomposição em três níveis $W+B_I+B_F$ (sementes, instâncias, famílias), identidade conferida com erro ≤ 5,7e−13 no adendo 02-B; o "V_intra" de família = $W+B_I$, não variância estocástica pura.

$$ \bar Y=n^{-1}\sum_i Y_i,\quad s^2=(n-1)^{-1}\sum_i(Y_i-\bar Y)^2,\quad CV=s/|\bar Y| $$

CV somente se média não zero e escala de razão apropriada. Com grupo G e pesos $w_g\ge0$, $\sum w_g=1$:

$$ \mu=\sum_g w_g\mu_g,\quad \boxed{Var(Y)=\underbrace{\sum_g w_g\sigma_g^2}_{\text{intra}}+\underbrace{\sum_g w_g(\mu_g-\mu)^2}_{\text{entre}}}. $$

A decomposição empírica exata usa variâncias com divisor n_g e pesos n_g/n; para política de pesos iguais por tarefa, usar 1/G em todas as parcelas. Variância com n_g=1 é aritmeticamente zero na distribuição empírica de um ponto, mas não estima variabilidade do processo: marcar ND nas tabelas de robustez. Para um conjunto balanceado de R réplicas, variância amostral intra pode ser usada para estimar variância condicional; distinguir decomposição empírica e estimadores. Correção do entre-grupos por erro de estimação, se desejada, precisa modelo explícito.

Para S Bernoulli, $Var(S|g)=p_g(1-p_g)$. Em resposta binária a variância não é objetivo independente da média no nível Bernoulli; considerar heterogeneidade de $p_g$, falhas críticas e risco por grupo em vez de minimizar indiscriminadamente $p(1-p)$ (que também é zero quando p=0).

### 06.5. Intervalo de Wilson [P02]

> **Estado v1.1:** MÉTODO TESTADO (descritivo por célula, Passos 02/02-B).

Para $k$ sucessos em n observações Bernoulli independentes com p comum, $\widehat p=k/n$, $z=\Phi^{-1}(1-\alpha/2)$:

$$ CI_W=\frac{\widehat p+z^2/(2n)\ \pm\ z\sqrt{\widehat p(1-\widehat p)/n+z^2/(4n^2)}}{1+z^2/n}. $$

Usar por célula condicional como descrição; não usar n=720 como tamanho independente para inferência de generalização por famílias. Para dependência, bootstrap por cluster, modelo hierárquico ou análise pareada no nível correto. Para um limite unilateral usar z unilateral e declarar. Não interpretar Wilson de dados selecionados como garantia para tarefa nova.

## MAT-07 — Estatística multivariada e predição [P02]

### 07.1. Covariância, correlação e PCA

> **Estado v1.1:** MÉTODO TESTADO (PCA e Spearman sobre prompts distintos, 02-B; exploratória, não preditiva).

$$ z_{ij}=(x_{ij}-\bar x_j)/s_j,\quad \mathbf R=\frac1{n-1}\mathbf Z^T\mathbf Z. $$

Excluir/tratar variáveis constantes; se usar covariância em vez de correlação, justificar escalas. Pearson $r_{ab}=cov(a,b)/(s_as_b)$. Spearman = Pearson dos ranks com tratamento de empates (fórmula $1-6\sum d_i^2/[n(n^2-1)]$ apenas sem empates).

$$ \mathbf R\mathbf v_j=\lambda_j\mathbf v_j,\quad \mathbf V^T\mathbf V=I,\quad PC_j=\mathbf Z\mathbf v_j,\quad VE_j=\lambda_j/\sum_k\lambda_k. $$

Covariância de escores = diagonal de autovalores na mesma padronização. Distinguir coeficientes/autovetores de cargas de correlação: $loading_{ij}=\sqrt{\lambda_j}v_{ij}$ para Z com variância unitária. Sinal do autovetor é arbitrário. Variância explicada acumulada = soma VE. Preservar variância nas entradas não garante preservação do sinal para Y. Passo 02-B: PCA e Spearman sobre 72 prompts distintos, não sobre 720 linhas repetidas. Hraw_first, pmax e margem são redundantes em parte; medir, não impor.

### 07.2. Regressão logística

> **Estado v1.1:** MÉTODO TESTADO (logística regularizada, escala e C escolhidos só no treino; 02-B e 02-B.M).

$$ \eta_i=\beta_0+\mathbf w_i^T\boldsymbol\beta,\quad p_i=\operatorname{logit}^{-1}(\eta_i)=1/(1+e^{-\eta_i}),\quad \log[p_i/(1-p_i)]=\eta_i. $$

$$ \ell(\beta)=\sum_i[S_i\ln p_i+(1-S_i)\ln(1-p_i)],\quad \widehat\beta=\arg\min_\beta[-\ell(\beta)+\lambda\|\beta_{penalizado}\|_2^2/2]. $$

Intercepto usualmente não penalizado; especificar convenção da biblioteca, C vs λ, codificação e scaler. $e^{\beta_j}$ é razão de chances por uma unidade, condicionada aos demais fatores, não variação direta de probabilidade. Para dados agregados binomiais, incluir n e k corretamente, não peso inventado. Para separação completa/raridade, regularizar ou usar alternativa justificada. Modelar sucesso estrito e normalizado separadamente; não transformar ND em correção comprovada.

### 07.3. Validação e métricas

> **Estado v1.1:** MÉTODO TESTADO (LOFO, CV agrupada por instância, teste externo, Brier, log loss, AUC agrupada e por família, calibração; 02-B e 02-B.M). Utilidade dos atributos pré-geração: HIPÓTESE TESTADA — NÃO DEMONSTRADA. A observação [OPCIONAL] de Mahalanobis foi testada no 02-B.M (MAT-22): NÃO DEMONSTRADA como preditor.

Leave-One-Family-Out: para cada g, ajustar SOMENTE nas demais famílias e prever g. Scaler, imputação, dummies, PCA preditiva, seleção de features e hiperparâmetros dentro do treino; se tuning, validação interna por grupo. Métricas de referência, saída e avaliador posterior são vazamento para decisões pré-geração.

$$ Brier=n^{-1}\sum_i(p_i-S_i)^2,\qquad LogLoss=-n^{-1}\sum_i[S_i\ln p_i+(1-S_i)\ln(1-p_i)]. $$

$$ AUC=\frac1{n_+n_-}\sum_{i:S_i=1}\sum_{j:S_j=0}\left[\mathbf1(p_i>p_j)+\frac12\mathbf1(p_i=p_j)\right]. $$

AUC ND se ausência de uma classe. Brier e log loss menores são melhores; AUC mede ordenação, não calibração. Relatar clipping numérico de probabilidade na log loss, curvas de calibração por bins e, quando identificável, intercepto/slope de calibração. Macro = média das métricas por família com denominador explícito; micro = métrica sobre previsões out-of-fold reunidas (não necessariamente média ponderada de AUC). Comparar com prevalência do treino, baseline com fatores e baseline+diagnósticos; preservar resultado negativo. Reportar incerteza por grupos e pequeno número de grupos.

**[OPCIONAL]** Distância de Mahalanobis para domínio de aplicabilidade em features quantitativas treinadas:

$$ D_M^2(w)=(w-\widehat\mu)^T\widehat\Sigma^{-1}(w-\widehat\mu). $$

Usar inversa regularizada/pseudoinversa se singular, com tratamento de direções nulas; calibrar limiar no treino e validação. $\chi^2$ é aproximação sob distribuição normal multivariada com parâmetros conhecidos, não garantia. Para mistura, reduzir a q−1 coordenadas independentes; categorias e limites físicos devem ser verificados separadamente.

## MAT-08 — Feedback, normalização e correção [P02]

> **Estado v1.1:** PROPOSTA NÃO TESTADA quanto ao efeito do feedback (protocolo do 02-C definido, campanha local não executada); as definições de $d$, $R_{count}$ e custo incremental são identidades de medida.

Para cada caso j, réplica r e tratamento a∈{F0,F1,F2,F3}, $S_{jra},T_{jra}$. F0 sem diagnóstico, F1 todos públicos em JSON, F2 resumo textual, F3 mesmos campos de F2 em JSON compacto. Casos de confirmação disjuntos dos públicos. A tarefa e código inicial são mantidos; só o feedback varia segundo o plano. F1 vs F2 altera volume e representação, F1 vs F3 altera volume mantendo representação JSON, F3 vs F2 explora representação com conteúdo equivalente. Fixar cap e parâmetros.

$$ d^S_{jr,a:b}=S_{jra}-S_{jrb},\quad d^T_{jr,a:b}=T_{jra}-T_{jrb},\quad \widehat\Delta_Y=J^{-1}\sum_{j=1}^J R^{-1}\sum_{r=1}^R d^Y_{jr,a:b}. $$

12 casos e 3 seeds pareadas = 36 observações por política, não 36 casos independentes. Bootstrap: reamostrar J casos com reposição, mantendo todos os pares/seeds do caso, recalcular média; percentis 2,5%/97,5% para descrição exploratória (2.000 amostras). Fazer sensibilidade por família; poucos clusters e casos intencionais não permitem cobertura universal. Separar resultado por tratamento, comparações pareadas F1/2/3 vs F0, F3 vs F2, F1 vs F3. Não usar testes de confirmação para decidir correção dentro do mesmo ensaio.

Se $b_i$ indica aprovação inicial do teste i e $a_i$ após correção, regressão funcional:

$$ R_{count}=\sum_i\mathbf1(b_i=1,a_i=0),\quad R_{any}=\mathbf1(R_{count}>0),\quad R_{rate}=R_{count}/\sum_i b_i. $$

Última razão ND se nenhum teste inicialmente passou; quando suporte indeterminado, regressão também ND. Reportar aprovação pública e confirmação separadamente. Códigos iniciais intencionalmente defeituosos não representam distribuição natural de erros. Controle sem nova tentativa: custo adicional zero e nenhum caso corrigido por construção, CPS ND. Não confundir esse ponto com custo de uma solução completa.

**[PROPOSTA]** Quando houver múltiplas correções, indicador de resolução até r: $S_{\le r}=\mathbf1(\exists h\le r:S_h=1)$ para política que para ao sucesso. Custo esperado sob horizonte H:

$$ E[T_{acum}]=\sum_{h=0}^H P(A_h=1)E[T_h|A_h=1], $$

onde A_h indica que a chamada h ocorreu. Não supor independência de tentativas. Se p fixo e independente (hipótese simplificada, não realista sem teste), sucesso até H tentativas = $1-(1-p)^H$; não usar como modelo padrão do agente.

## MAT-09 — RSM convencional, delineamento e análise canônica [PROPOSTA: passo 03]

### 09.1. Delineamento e região experimental

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

A RSM é um modelo local, empírico. Usar os fatores selecionados nos passos anteriores e faixas viáveis, com ao menos três níveis nos fatores cujo termo quadrático se deseja estimar. Temperatura, orçamento de contexto e limites de geração são candidatos; cap é discreto e censura comprimento; não confundir comprimento observado (resposta) com controle. Top-K e número de turnos são discretos; representação/estilo são categóricos. A seleção é prospectiva, não decidida por este documento.

Para d fatores contínuos, CCD completo: $n=2^d+2d+n_0$ (fatorial + axiais + centros), ou substituir $2^d$ pelo número de pontos fatoriais efetivamente escolhido. Para CCD rotacional clássico com núcleo fatorial completo, $\alpha=(2^d)^{1/4}$; face-centrado: $\alpha=1$. Box–Behnken clássico: $n=2d(d-1)+n_0$ para d≥3. Confirmar viabilidade de cada nível e necessidade de blocos/réplicas. CCD circunscrito, inscrito e face-centrado não têm a mesma região de busca. Não presumir que a esfera $x^Tx\le\rho^2$ sempre representa o domínio do delineamento.

$$ \mathcal X=\{x:l_i\le x_i\le u_i,\ g_j(x)\le0,\ h_k(x)=0\}. $$

Se a região esférica for escolhida e justificada: $\|x\|_2\le\rho$ equivale a $x^Tx\le\rho^2$, e não $x^Tx\le\rho$. A restrição esférica pode ter interseção com limites físicos. Para domínio discreto, enumerar ou usar otimização mista; não arredondar ótimo contínuo sem revalidar viabilidade e qualidade.

### 09.2. Modelo de primeira e segunda ordem

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

$$ Y=\beta_0+b^Tx+\varepsilon \quad\text{(primeira ordem)}, $$

$$ \boxed{Y=\beta_0+b^Tx+x^T\mathbf B x+\varepsilon}\quad\text{(segunda ordem)}. $$

Forma expandida: $Y=\beta_0+\sum_i\beta_i x_i+\sum_i\beta_{ii}x_i^2+\sum_{i<j}\beta_{ij}x_ix_j+\varepsilon$. Na matriz simétrica B: $B_{ii}=\beta_{ii}$ e $B_{ij}=B_{ji}=\beta_{ij}/2$. Essa divisão por 2 evita dupla contagem. Número de parâmetros para quadrático completo sem blocos: $p=1+2d+d(d-1)/2=(d+1)(d+2)/2$. É necessário posto p e graus de liberdade residuais; não suficiente para validação.

Para fator categórico c binário, exemplo hierárquico: $\eta(x,c)=\beta_0+b^Tx+x^TBx+\tau_c c+c\,u_c^Tx$. Só incluir interações c×quadráticos quando delineamento e dados permitirem estimá-las; c não é temperatura contínua. Para mais de dois níveis usar contrastes de posto adequado.

### 09.3. Mínimos quadrados e incerteza

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Com linha de regressão $f_i^T=[1,x_i^T,x_{i1}^2,\ldots,x_{id}^2,x_{i1}x_{i2},\ldots]$ mais blocos/termos declarados:

$$ \mathbf y=\mathbf X\beta+\varepsilon,\quad \widehat\beta=(X^TX)^{-1}X^Ty,\quad \widehat y=X\widehat\beta,\quad e=y-\widehat y. $$

Implementar por QR/SVD (`lstsq`), não inversão explícita como padrão. Para pesos conhecidos W: $\widehat\beta_W=(X^TWX)^{-1}X^TWy$. Sob erros independentes homoscedásticos, $Cov(\widehat\beta)=\sigma^2(X^TX)^{-1}$, $\widehat\sigma^2=SSE/(n-p)$, $SSE=e^Te$. Para heteroscedasticidade/dependência, usar modelo de variância, GLS, HC ou cluster robust conforme unidade e número de grupos; pequena quantidade de clusters limita inferência.

Para nova linha $f_0$ e pressupostos clássicos:

$$ \widehat\mu_0=f_0^T\widehat\beta,\quad SE_{mean}=s\sqrt{f_0^T(X^TX)^{-1}f_0},\quad SE_{pred}=s\sqrt{1+f_0^T(X^TX)^{-1}f_0}. $$

IC de média = $\widehat\mu_0\pm t_{1-\alpha/2,n-p}SE_{mean}$; intervalo de predição de uma nova observação = mesma forma com $SE_{pred}$. Estes são intervalos pontuais sob modelo válido. Não são garantia simultânea da qualidade em ponto selecionado pela otimização. Para seleção sobre domínio, bandas simultâneas, bootstrap de todo pipeline ou validação externa.

### 09.4. Gradiente, Hessiana, convexidade e ponto estacionário

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

$$ \nabla\widehat Y=b+2Bx,\qquad H=\nabla^2\widehat Y=2B. $$

Se B não singular:

$$ x_s=-\tfrac12 B^{-1}b,\quad \widehat Y_s=\beta_0-\tfrac14 b^TB^{-1}b. $$

Resolver sistema linear em vez de inverter. Se B singular, verificar consistência de $2Bx=-b$; pode haver nenhum ponto estacionário ou conjunto de soluções. Usar SVD e tolerância dependente da escala. Não classificar ponto de sela como ótimo. Na decomposição canônica $B=P\Lambda P^T$, $w=P^T(x-x_s)$, tem-se:

$$ \widehat Y=\widehat Y_s+\sum_{i=1}^d\lambda_i w_i^2. $$

| Autovalores de B (ou Hessiana, mesmo sinal) | Geometria |
|---|---|
| Todos positivos | Estritamente convexa; mínimo estacionário único |
| Todos negativos | Estritamente côncava; máximo estacionário único |
| Positivos e negativos | Indefinida; sela |
| Não negativos, algum zero | Convexa sem estrita convexidade; possível degeneração |
| Não positivos, algum zero | Côncava sem estrita concavidade; possível degeneração |

O ponto estacionário pode estar fora do domínio; o ótimo restrito pode estar na fronteira. Hessiana em unidades naturais: se $x=D^{-1}(X-X_0)$, $H_X=D^{-T}H_xD^{-1}$. Não comparar magnitudes de autovalores de escalas diferentes sem declaração.

### 09.5. Caminho de melhoria e análise de crista

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Primeira ordem: direção de máxima ascensão codificada $b/\|b\|$; descida $-b/\|b\|$, se b≠0. Passos físicos respeitam $D$ e domínio. Para objetivo quadrático restrito a $\|x\|=\rho$ e multiplicador λ: $(B+\lambda I)x=-b/2$, junto a $x^Tx=\rho^2$ (convenção de minimizar com Lagrangiana $\widehat Y+\lambda(x^Tx-\rho^2)$). Avaliar singularidades e todos os candidatos relevantes; KKT necessário sob qualificações, suficiente só sob convexidade adequada. Para bola fechada, λ≥0 e complementaridade. Sequência RSM: screening → primeira ordem → caminho/pontos de confirmação → curvatura → segundo grau → validação. Não usar a mesma amostra para escolher, ajustar e confirmar sem separar o viés de seleção.

## MAT-10 — Adequação, seleção e diagnóstico de superfícies [PROPOSTA]

### 10.1. Ajuste e erro de predição

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Com intercepto e OLS usual:

$$ SST=\sum_i(y_i-\bar y)^2,\quad R^2=1-SSE/SST,\quad R^2_{adj}=1-\frac{SSE/(n-p)}{SST/(n-1)}. $$

$R^2$ ND quando SST=0; ajustar modelo adequado para teto de qualidade, não inventar variância. Se modelo não contém intercepto convencional (misturas), verificar se espaço contém constante e qual definição de SST é aplicável.

$$ PRESS=\sum_i[e_i/(1-h_{ii})]^2,\quad H_X=X(X^TX)^{-1}X^T,\quad R^2_{pred}=1-PRESS/SST. $$

PRESS acima é LOOCV para OLS com especificação fixa, não validação por família; se $h_{ii}=1$ é indefinido. R² pred pode ser negativo. Para generalização, construir previsões fora de grupo e reportar RMSE, MAE, R² out-of-fold com baseline declarado:

$$ RMSE=\sqrt{n^{-1}\sum_i(y_i-\widehat y_i)^2},\quad MAE=n^{-1}\sum_i|y_i-\widehat y_i|. $$

Seleção por validade, erro preditivo, parcimônia, hierarquia dos termos e domínio, não por R² isolado ou p-valores automáticos. Usar validação aninhada para seleção de modelos, transformações e hiperparâmetros. Reportar modelo completo e reduzido com justificativa.

### 10.2. Erro puro e falta de ajuste (LOF)

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para m condições distintas replicadas (mesma linha de modelo, bloco e protocolo), $n=\sum_i n_i$, média por condição $\bar y_i$:

$$ SS_{PE}=\sum_{i=1}^m\sum_{j=1}^{n_i}(y_{ij}-\bar y_i)^2,\quad df_{PE}=n-m, $$

$$ SS_{LOF}=SSE-SS_{PE}=\sum_i n_i(\bar y_i-\widehat y_i)^2,\quad df_{LOF}=m-p,\quad F_{LOF}=\frac{SS_{LOF}/(m-p)}{SS_{PE}/(n-m)}. $$

Requer ambos graus positivos, erro puro positivo e hipóteses clássicas de independência, variância comum e normalidade para referência F. Se não identificável, ND com motivo. Falta de ajuste não significativa não prova modelo correto; potência pode ser insuficiente. Para GLM/misto usar procedimentos adequados, não transplantar F clássico.

### 10.3. Posto, multicolinearidade e influência

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

$$ rank(X)=p,\qquad \kappa_2(X)=s_{max}(X)/s_{min}(X),\qquad VIF_j=1/(1-R_j^2). $$

$s_i$ singulares de X e $R_j^2$ da regressão da coluna j nas demais com intercepto adequado. Reportar escala, tolerância, alias e posto. Evitar intercepto com todas as proporções (dependência exata). $\kappa(X^TX)=\kappa(X)^2$ em posto completo; não confundir números de condição. VIF não é significativo para colunas perfeitamente aliased; use rank primeiro.

Resíduo studentizado interno $r_i=e_i/[s\sqrt{1-h_{ii}}]$, distância de Cook $D_i=r_i^2h_{ii}/[p(1-h_{ii})]$. Gráficos resíduos vs ajuste/ordem/fatores, QQ, leverage; avaliar testes de heteroscedasticidade e normalidade como diagnóstico, não gate automático. Pontos influentes não são removidos apenas para aumentar R². Investigar causa e relatar análises com/sem exclusão justificada.

### 10.4. Transformações e respostas não gaussianas

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para resposta positiva, Box–Cox:

$$ y^{(\lambda)}=(y^\lambda-1)/\lambda\ (\lambda\ne0),\qquad y^{(0)}=\ln y. $$

O parâmetro é escolhido dentro do treino; incluir Jacobiano se comparar verossimilhanças em escalas diferentes. Se $\ln Y=\eta(x)+\varepsilon$ com $\varepsilon\sim N(0,s^2(x))$:

$$ E[Y|x]=e^{\eta+s^2/2},\quad Var(Y|x)=(e^{s^2}-1)e^{2\eta+s^2}. $$

Sem normalidade, usar smearing $\widehat E[Y|x]=e^{\widehat\eta(x)}n^{-1}\sum_i e^{e_i}$ quando distribuição residual aplicável, ou estimativa condicional/simulação. $e^{\eta}$ é mediana sob lognormal, não média. Não otimizar média/variância de log tokens e rotular como escala original. Para tokens inteiros positivos, avaliar GLM Gamma/log, contagem ou alternativas; cap e truncamento exigem interpretação de resposta censurada, não ignorar casos truncados. Para sucesso e testes: logística/binomial, beta-binomial se sobredispersão justificada, modelos mistos se dependência; não impor normalidade a Q discreta/limitada.

## MAT-11 — Delineamentos ótimos e planejamento amostral [PROPOSTA]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para conjunto de candidatos factíveis $\mathcal C$, $f(u)$ vetor de regressão, matriz de informação $M=\sum_i n_i f(u_i)f(u_i)^T$ (sob variância constante; em GLM, usar informação local com pesos declarados):

- D-ótimo: maximizar $\log\det M$; reduz volume da elipsoide de parâmetros no modelo especificado.
- A-ótimo: minimizar $tr(M^{-1})$; depende de escala dos parâmetros.
- I-ótimo: minimizar $\int_{\mathcal X} f(u)^T M^{-1} f(u)d\xi(u)$, com distribuição-alvo ξ definida.
- G-ótimo: minimizar $\max_{u\in\mathcal X} f(u)^T M^{-1}f(u)$.
- Ds-ótimo: se parâmetros de interesse θ e nuisance ν, maximizar $\log\det(M_{\theta\theta}-M_{\theta\nu}M_{\nu\nu}^{-1}M_{\nu\theta})$; exige bloco nuisance invertível.

Planejar replicações, blocos, restrições e erro puro além do critério de informação. Avaliar variância de predição na região de uso, não só determinante. Normalizar M por n quando comparar desenhos de tamanhos diferentes, e indicar qual convenção. Critério D-eficiência relativo de igual especificação: $100[\det(M_1/n_1)/\det(M_*/n_*)]^{1/p}$. Não afirmar optimalidade global de busca heurística sem prova. No projeto anterior houve proposta de 64 corridas combinadas; não é número obrigatório para o novo desenho local. Recalcular após escolha de fatores e orçamento.

## MAT-12 — Reprodutibilidade computacional e gates [BASE/PROPOSTA]

> **Estado v1.1:** MÉTODO TESTADO (hashes, congelamento, ledger $N_{plan}=N_{valid}+N_{failed}+N_{pending}+N_{invalid}$ e gates usados desde o Passo 01). Lição do 02-B (v1.1): o congelamento deve guardar cópia dos arquivos, não só os hashes.

Para cada run, hash SHA-256 de protocolo, código, dados, modelo/tokenizer, plano e avaliador; usar IDs distintos de execução, tentativa e perfil. Verificar cardinalidade e unicidade:

$$ N_{plan}=N_{valid}+N_{failed}+N_{pending}+N_{invalid} $$

Categorias mutuamente exclusivas por corrida planejada, com histórico de tentativas em ledger separado. Relatar custo de tentativas descartadas/conhecido/ND. Integridade: $T_{out}=|output\_ids|$, $T_{in}=|prefix\_ids|$, $T_{tot}=T_{in}+T_{out}$; sucesso exige resposta completa. Teste de consistência $\|a-b\|\le atol+rtol\|b\|$ com escala e tolerância congeladas. Não trocar tolerância para ocultar divergência.

Para GPU→CPU, preservar perfil e todas as corridas da GPU, reiniciar campanha no perfil CPU conforme protocolo. Em análises de desempenho temporal, sincronizar GPU nas fronteiras de medição, separar warm-up e relatar distribuição, não comparar latência CPU/GPU como se intervenção de prompt. Smokes/fixtures fora da amostra. Antes do gate computacional: todos os ensaios, arquivos e invariantes obrigatórios presentes; gate científico é revisão humana distinta.

## MAT-13 — Planejamento de misturas informacionais [PROPOSTA: passo 04]

### 13.1. Definição física do orçamento

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Diferenciar contexto obrigatório (requisitos, código indispensável, instruções de segurança) e suplementação. Para q=3 componentes iniciais — código contextual adicional, documentação, feedback — definir quantidades suplementares $b_i\ge0$ e orçamento total:

$$ \mathcal B=\sum_{i=1}^q b_i,\qquad m_i=b_i/\mathcal B,\quad m_i\ge0,\quad \sum_{i=1}^q m_i=1,\quad b_i=\mathcal B m_i. $$

Se $\mathcal B=0$, braço sem suplementação e m indefinida, não vetor de zeros no simplex. O orçamento pode ser variável de processo independente da composição. Alocação de tokens é discreta; selecionar blocos semanticamente íntegros. Definir alocação pretendida e realizada com tokenizer fixo; medir tokens isolados e incremento real de prompt $\Delta T=T_{renderizado}-T_{obrigatório}$. Como tokenização não aditiva, $\sum b_i$ isolado pode divergir de ΔT; informar diferença, fronteiras, overhead, duplicações e ordem. Não alegar orçamento exato sem regra de contabilização. Se for necessária decomposição marginal aditiva, definir ordem fixa de inserção e $b_i=T(S_{1:i})-T(S_{1:i-1})$, que telescopa mas depende da ordem e pode gerar incremento negativo por fusão; nesse caso usar orçamento alocado não negativo como composição física e não forçar proporções negativas.

$$ \delta_B=\Delta T-\mathcal B_{alocado},\quad e_m=\|m_{real}-m_{alvo}\|_1. $$

Registrar e_m somente se ambas composições forem definidas segundo a mesma regra; não fabricar fechamento normalizando grandezas incompatíveis. Não misturar tarefas em que feedback não existe com braços de reparo sem explicitar restrição de disponibilidade. Não remover requisitos essenciais para atingir m.

### 13.2. Simplex, restrições e desenhos

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

$$ \mathcal M=\{m:\mathbf1^Tm=1,\ L_i\le m_i\le U_i,\ Am\le d\}. $$

Viabilidade básica: $\sum L_i\le1\le\sum U_i$; restrições adicionais exigem teste de viabilidade. Para limites inferiores e $L=\sum L_i<1$, pseudo-componentes $v_i=(m_i-L_i)/(1-L)$, $m_i=L_i+(1-L)v_i$; $\sum v_i=1$. Limites superiores ainda precisam ser impostos.

Simplex-lattice {q,h}: $m_i=a_i/h$, $a_i\in\mathbb Z_{\ge0}$, $\sum a_i=h$; número de pontos distintos $\binom{q+h-1}{h}$. Para q=3,h=2: seis pontos, saturados para quadrático, incluir centros/outros pontos e réplicas para adequação. Simplex-centroid: centroides de subconjuntos não vazios, $2^q-1$ pontos (q=3: 7). Se vértices puros são inválidos, usar Extreme Vertices/D/I-ótimo em região restrita, não extrapolar para componentes puros. Coordenadas baricêntricas para gráfico ternário.

### 13.3. Modelos de Scheffé

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

A soma 1 gera dependência com intercepto. Formas canônicas sem intercepto redundante:

$$ \eta_1(m)=\sum_i\beta_i m_i, $$

$$ \boxed{\eta_2(m)=\sum_i\beta_i m_i+\sum_{i<j}\beta_{ij}m_i m_j}, $$

$$ \eta_{SC}(m)=\eta_2(m)+\sum_{i<j<k}\beta_{ijk}m_i m_j m_k. $$

Cúbico completo, se necessário: adicionar $\sum_{i<j}\delta_{ij}m_i m_j(m_i-m_j)$ ao especial cúbico. Coeficiente linear = resposta no vértice puro, somente se esse ponto for factível/interpretável. Coeficiente de interação mede desvio da interpolação linear; no ponto 50/50, desvio = $\beta_{ij}/4$. Linear: q parâmetros; quadrático: $q+\binom q2$; especial cúbico acrescenta $\binom q3$. Não incluir $m_i^2$ junto de todos lineares e interações sem tratar dependência ($m_i^2=m_i-\sum_{j\ne i}m_im_j$).

### 13.4. Curvatura no simplex

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Escrever $\eta=\beta^Tm+m^TB_m m$, $B_{m,ij}=\beta_{ij}/2$ e diagonal zero. Hessiana ambiente $2B_m$ não decide convexidade restrita ao simplex. Use matriz Z cujas colunas ortonormais geram espaço tangente $\mathbf1^T Z=0$:

$$ H_{tan}=Z^T(2B_m)Z. $$

Ou elimine $m_q=1-\sum_{i<q}m_i$ e use Hessiana nas q−1 coordenadas; sinais equivalentes por congruência. Para mínimo interno na face: $\nabla\eta+\lambda\mathbf1=0$ na face ativa, respeitar desigualdades e complementaridade. Avaliar vértices/arestas e regiões viáveis, nunca otimizar componentes livremente em hipercubo ignorando soma 1.

### 13.5. Mistura × processo

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Com $\phi(m)$ base de Scheffé e $\psi(x,c)$ base de processo, construir modelo por produto tensorial e hierarquia:

$$ f(m,x,c)=\phi(m)^T\Theta\psi(x,c). $$

Exemplo com quantidade $x_B$ codificada e composição quadrática: $\sum_i m_i(\beta_i+\gamma_i x_B+\delta_i x_B^2)+\sum_{i<j}m_i m_j(\beta_{ij}+\gamma_{ij}x_B)$. Não é obrigatório usar todos os produtos. Evitar adicionar interceptos redundantes porque $\sum m_i=1$. Verificar posto e custo. Comparar escolha por capacidade de predição em combinações novas e viabilidade semântica. Mistura é proposta ainda não estimada.

## MAT-14 — RSM robusta: média, variância e ruídos [PROPOSTA: passo 05]

### 14.1. Modelo combinado de controle e ruído

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para decisão u=(m,x,c), ruído z e erro estocástico ε, modelo linear em ruído:

$$ \boxed{Y(u,z)=f(u)+a(u)^Tz+\varepsilon.} $$

No caso sem mistura, com processo quadrático, ruídos lineares e c binário:

$$ Y=\beta_0+b^Tx+x^TBx+\gamma^Tz+x^T\Delta z+\tau_c c+c\,u_c^Tx+c\,v_c^Tz+\varepsilon, $$

$$ f(x,c)=\beta_0+\tau_c c+(b+c u_c)^Tx+x^TBx,\quad a(x,c)=\gamma+\Delta^Tx+c v_c. $$

$\Delta$ é d×s; $\gamma,v_c$ s×1; $u_c$ d×1. Para mistura, a(u) pode conter bases de mistura e interações processo×mistura escolhidas prospectivamente. Exemplo $a_j(u)=\phi(m)^T A_j\psi(x,c)$. Usar ruídos identificáveis/variáveis mensuráveis, não rótulos vagos.

| Ruído candidato | Medição proposta | Observação |
|---|---|---|
| Dificuldade/tipo de tarefa | Família, características predefinidas, testes/requisitos, medidas prévias sem resposta oculta | Não confundir dificuldade com erro realizado |
| Histórico acumulado | Tokens renderizados e profundidade de turnos | Controlável em simulação, ruído em operação |
| Contexto irrelevante | Fração de tokens segundo regras e orçamento | Não presumir independência do tamanho total |
| Tipo de falha | Sintaxe, estrutura, lógica, diagnóstico, regressão | Construir cenários de forma independente |
| Aleatoriedade de geração | Sementes replicadas por condição | Variabilidade residual/pareamento, não variável quantitativa contínua |
| Ambiente/modelo | Perfil, backend, precisão, revisão | Tratar por blocos/estudo separado, não ruído automaticamente |

### 14.2. Derivação de média e variância (forma geral)

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Sob $E[\varepsilon|u,z]=0$, $E[z|u]=\mu_z(u)$ e $Cov(z|u)=\Sigma_z(u)$:

$$ \mu_Y(u)=E_z[E(Y|u,z)]=f(u)+a(u)^T\mu_z(u), $$

$$ \boxed{\sigma_Y^2(u)=Var_z(E[Y|u,z])+E_z[Var(Y|u,z)]=a(u)^T\Sigma_z(u)a(u)+E_z[\sigma_\varepsilon^2(u,z)].} $$

A decomposição decorre da lei da variância total e não requer normalidade. Se z centrado, distribuição constante em u e erro homoscedástico independente, reduz a:

$$ \boxed{\mu_Y=f(u),\qquad \sigma_Y^2=a(u)^T\Sigma_z a(u)+\sigma_\varepsilon^2.} $$

Covariâncias entre ruídos importam: $a^T\Sigma a=\sum_i a_i^2\sigma_i^2+2\sum_{i<j}a_i a_j\sigma_{ij}$. Se erro não tem média condicional zero, a forma acima não é válida; incorporar média residual e covariâncias (na soma de variáveis, termo $2Cov(a^Tz,\varepsilon)$). Centrar/escalar ruídos e estimar pesos operacionais; níveis experimentais não são automaticamente distribuição real. Não incluir variabilidade entre tarefas duas vezes se já estiver no modelo de z/bloco.

### 14.3. Gradiente e Hessiana da variância — derivação principal

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Fixar c, mistura (quando aplicável) e $\Sigma_z$ constante. Para $a=\gamma+cv_c+\Delta^Tx$:

$$ V(x)= (\gamma+cv_c)^T\Sigma_z(\gamma+cv_c)+2x^T\Delta\Sigma_z(\gamma+cv_c)+x^T\Delta\Sigma_z\Delta^Tx+\sigma_\varepsilon^2. $$

$$ \nabla_x V=2\Delta\Sigma_z a(x),\qquad \boxed{H_V=2\Delta\Sigma_z\Delta^T.} $$

Para todo vetor d, $d^TH_Vd=2(\Delta^Td)^T\Sigma_z(\Delta^Td)\ge0$ se $\Sigma_z$ PSD. Portanto V é convexa sob as hipóteses e a média tem Hessiana $2B$ (não necessariamente convexa). Posto de $H_V\le\min(d,s,rank\Sigma_z,rank\Delta)$, podendo ser singular. Não presumir solução única. Sem restrições, mínimo de V resolve $\Delta\Sigma_z\Delta^Tx=-\Delta\Sigma_z(\gamma+cv_c)$; usar solução de mínimos quadrados/pseudoinversa quando consistente e verificar domínio. Se existir x com a(x) no núcleo de Σ, componente propagado do ruído é zero; variabilidade residual permanece.

Com a(u) não afim, mas Σ constante:

$$ \nabla V=2J_a^T\Sigma_z a+\nabla V_\varepsilon,\quad H_V=2J_a^T\Sigma_z J_a+2\sum_{j=1}^s(\Sigma_z a)_j H_{a_j}+H_{V_\varepsilon}. $$

$J_a$ s×dim(u). O segundo termo pode ser indefinido; se Σ varia com u acrescentar derivadas de Σ (ou usar autodiferenciação verificada). Não transferir a garantia de convexidade simples para modelo mistura×processo ou heteroscedástico. Para $SD=\sqrt V>0$, $\nabla SD=\nabla V/(2\sqrt V)$ e $H_{SD}=H_V/(2\sqrt V)-(\nabla V\nabla V^T)/(4V^{3/2})$. No caso afim, Σ PSD e variância residual constante não negativa, SD também é convexa por ser norma de vetor afim aumentado; essa propriedade não vale genericamente.

### 14.4. Ruído quadrático [OPCIONAL, só se identificável]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

$$ Y=f(u)+a(u)^Tz+z^TC(u)z+\varepsilon,\quad C=C^T. $$

Para z centrado com covariância Σ: $E[Y]=f+tr(C\Sigma)$. Para z gaussiano centrado e erro independente homoscedástico:

$$ Var(Y)=a^T\Sigma a+2tr(C\Sigma C\Sigma)+\sigma_\varepsilon^2. $$

Covariância entre termo linear e quadrático é zero pela simetria gaussiana. Sem normalidade, usar momentos de terceira/quarta ordem ou integração empírica; não aplicar fórmula de traço automaticamente. Se ruído tem média não zero, recentrar, absorver termos constantes e lineares e refazer cálculo. Introduzir quadráticos somente com desenho que os estime e validação de adequação.

### 14.5. Modelo dual de média e dispersão [OPCIONAL]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Alternativa quando variância residual depende da condição: $E[Y|u,z]=f(u,z)$, $\ln\sigma_\varepsilon^2(u,z)=g(u,z)$, portanto $\sigma^2=e^g>0$. Para réplicas normais independentes em uma condição, $(r-1)s^2/\sigma^2\sim\chi^2_{r-1}$; isso permite avaliar modelo de dispersão com pesos/likelihood adequados. Com poucas réplicas, variância de célula é instável e log de zero é indefinido: não adicionar constante arbitrária sem sensibilidade. Preferir modelagem conjunta de localização-escala ou regularização, validando a distribuição. Heteroscedasticidade não é simples ruído constante.

## MAT-15 — Robustez multivariada, integração e incerteza [PROPOSTA]

### 15.1. Matriz de covariância das respostas

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para r respostas contínuas e s ruídos, $\mathbf Y=f(u)+A(u)z+\varepsilon$, A r×s. Sob média condicional residual zero:

$$ \boldsymbol\mu_Y=f+A\mu_z,\qquad \boxed{\Sigma_Y=A\Sigma_z A^T+E_z[\Sigma_\varepsilon(u,z)]}. $$

Elementos diagonais são variâncias; fora da diagonal, covariâncias entre consumo, tempo e outras respostas. Para respostas j,k com vetores a_j e a_k, $Cov(Y_j,Y_k)=a_j^T\Sigma_z a_k+E[Cov(\varepsilon_j,\varepsilon_k|z)]$. Verificar simetria, PSD, unidades e correlação. Estimativas pequenas podem exigir shrinkage: $\widehat\Sigma_\lambda=(1-\lambda)\widehat\Sigma+\lambda D$, D alvo PSD, λ escolhido no treino. Não otimizar traço sem padronizar unidades; determinante depende de escala. Para agregação linear $L=w^T\mathbf Y$: $E[L]=w^T\mu$, $Var(L)=w^T\Sigma_Yw$. Para binárias e qualidade discreta, obter covariâncias pela distribuição conjunta/avaliação de cenários, não assumir gaussianidade porque matriz de covariância existe.

### 15.2. Integração exata/discreta ou Monte Carlo

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para cenários $z_j$ com pesos $w_j$ somando 1, modelos condicionais $m_j=E[Y|u,z_j]$, $v_j=Var(Y|u,z_j)$:

$$ \boxed{\mu_Y=\sum_jw_jm_j,\qquad V_Y=\sum_jw_j[v_j+(m_j-\mu_Y)^2]}. $$

Vetorial: $\Sigma_Y=\sum_jw_j[\Sigma_j+(m_j-\mu)(m_j-\mu)^T]$. Para Monte Carlo independente, amostrar da distribuição conjunta realista, usar média e variância de amostra, reportar erro Monte Carlo. Para comparação de decisões, usar cenários comuns (common random numbers) e declarar pareamento. Não confundir grade uniforme de três níveis com distribuição operacional real; comparar pesos alternativos, correlação e cenários adversos.

Exemplo lognormal condicional: usar m_j e v_j de MAT-10, depois integrar, não exponenciar média global. Para sucesso logístico, $p_s(u)=\sum_jw_j\operatorname{logit}^{-1}(\eta(u,z_j))$, em geral diferente de $\operatorname{logit}^{-1}(E\eta)$. Para qualidade por requisitos correlacionados, calcular distribuição de Q conjuntamente (simulação ou amostra de vetores de testes), não multiplicar probabilidades marginais sem independência sustentada.

### 15.3. Propagação por método delta [OPCIONAL]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para função suave $g(W)$, $W$ com média μ e covariância Σ pequena na escala de curvatura:

$$ E[g(W)]\approx g(\mu)+\tfrac12 tr(H_g(\mu)\Sigma),\quad Var(g(W))\approx \nabla g(\mu)^T\Sigma\nabla g(\mu). $$

Vetor de saídas: $Cov(g(W))\approx J_g\Sigma J_g^T$. Aproximações locais; validar por simulação se não linearidade alta, bordas, caudas ou discreto.

### 15.4. Separar aleatoriedade e incerteza do modelo

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para parâmetros β incertos (distribuição de bootstrap ou posterior declarada):

$$ Var(Y_{novo}|dados,u)=E_\beta[Var(Y|\beta,u)]+Var_\beta(E[Y|\beta,u]). $$

Primeira parcela: variabilidade operacional; segunda: incerteza da estimativa. Não confundir erro padrão da média com DP operacional. Na otimização, estimativa da segunda parcela não deve ser adicionada ao ruído físico e chamada de variância do processo sem rotulagem. Usar incerteza de parâmetros para construir decisões conservadoras e confirmação. Para modelos lineares, $Var(\widehat\mu(u))=f(u)^TCov(\widehat\beta)f(u)$ quando f é a base pertinente à média, não à observação futura.

## MAT-16 — Otimização multiobjetivo e região factível [PROPOSTA: passo 06]

### 16.1. Formulação central do MORSM-AI

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Seja u=(m,x,c) e Z o vetor de ruídos, com qualidade funcional p_s e risco de regressão p_reg. Formulação inicial candidata:

$$ \boxed{\min_{u\in\mathcal U}\ F(u)=\begin{bmatrix}\mu_T(u)\\\sigma_T^2(u)\\1-p_s(u)\\p_{reg}(u)\\\mu_{tempo}(u)\end{bmatrix}} $$

sujeita, quando aplicável, a:

$$ \mathbf1^Tm=1,\ m\ge0,\ m\in\mathcal M,\ x\in\mathcal X,\ c\in\mathcal C_c,\ \mathcal B\ge0,\ \text{orçamento total e limites de segurança}, $$

$$ P(Q\ge Q_{min}|u)\ge1-\alpha_{op},\qquad P(\text{falha crítica}|u)\le\alpha_{crit}. $$

O braço B=0 é tratado separadamente, sem proporções. Restrições podem incluir limite de latência e não inferioridade em relação a baseline. Qmin, αop, αcrit e pesos não são definidos neste documento; escolher por requisito operacional e estudo de potência antes da confirmação. Não precisa incluir simultaneamente todos os objetivos correlacionados: analisar redundância, custos de mensuração e finalidade científica. Para evitar trivialidade (zero tokens por não responder), qualidade e cobertura mínima são essenciais. Não declarar viabilidade se nenhuma decisão atender às restrições.

### 16.2. Pareto e métricas de comparação

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para minimização, u domina v se $F_i(u)\le F_i(v)$ para todo i e desigualdade estrita em pelo menos um i. Fronteira = decisões não dominadas entre factíveis; uma projeção 2D não determina dominância 3D. Na etapa 02/02-B/02-C, calcular Pareto discreto só nas configurações completas observadas (média de tokens, variância intra, 1−p). Usar estimativas e incerteza, não afirmar ótimo populacional.

Para comparar algoritmos, usar mesma região, orçamento de avaliações, seeds, critérios, ponto de referência, normalização, repetições. Hypervolume = volume da união dos hiper-retângulos $[F(u),r]$ para ponto de referência r pior que os pontos considerados em todos os objetivos. Não escolher r após ver resultados para favorecer algoritmo; reportar escala. Outras métricas (IGD, cobertura) somente com referência comum claramente definida; não alegar fronteira verdadeira quando desconhecida.

### 16.3. Soma ponderada e robustez escalar

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

$$ J_w(u)=\sum_i w_i\widetilde F_i(u),\quad w_i\ge0,\quad\sum_iw_i=1,\quad \widetilde F_i=(F_i-L_i)/(U_i-L_i). $$

Escalas L,U previamente definidas, U>L, orientação de minimização. Soma ponderada pode perder pontos não suportados de uma fronteira não convexa. Para uma política robusta de consumo:

$$ J_\lambda(u)=\mu_T(u)+\lambda\sigma_T(u),\quad \lambda\ge0. $$

λ adimensional quando ambas em tokens. Se usar $\mu_T+\lambda V_T$, λ tem unidade 1/token, salvo padronização. $\mu+\lambda\sigma$ não é quantil universal, só tem interpretação probabilística sob condições específicas; escolher λ e testar sensibilidade. Caso linear-quadrático de MAT-14, objetivo média + λ variância tem Hessiana $2B+2\lambda\Delta\Sigma_z\Delta^T$ (λ na unidade apropriada), que pode continuar indefinida. A variância convexa não implica objetivo combinado convexo.

### 16.4. Método ε-restrito

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

$$ \min_u F_1(u)\quad\text{s.a. }F_j(u)\le\epsilon_j\ (j=2,\ldots,r),\quad u\in\mathcal U. $$

Varrer limites factíveis e confirmar qualidade; desempate lexicográfico ou pequena penalização definida antes para evitar soluções fracamente eficientes. Útil para impor p_s e qualidade, inclusive fronteiras não convexas/discretas. Não declarar ponto ótimo sem verificar restrições reais e incerteza.

### 16.5. Desejabilidade de Derringer–Suich [OPCIONAL]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para maximizar Y, $d(Y)=0$ se Y≤L, $[(Y-L)/(U-L)]^s$ se L<Y<U, 1 se Y≥U. Para minimizar, d=1 se Y≤L, $[(U-Y)/(U-L)]^t$ no intervalo, 0 se Y≥U. Para alvo A entre L,U: ramo crescente até A com denominador A−L; ramo decrescente após A com denominador U−A; zero fora da faixa. Expoentes s,t>0.

$$ D(u)=\left(\prod_{j=1}^r d_j(u)^{w_j}\right)^{1/\sum_jw_j},\quad \max D(u). $$

Pesos positivos nas respostas incluídas; d=0 em qualquer requisito com peso positivo implica D=0. Usar limites clínicos/operacionais ou de engenharia previamente definidos, não extremos retrospectivos sem justificativa. Desejabilidade não garante restrição probabilística; se exigir confiabilidade, manter restrição explícita. Não multiplicar probabilidades e chamar de desejabilidade sem definição.

### 16.6. NSGA-II e métodos numéricos [OPCIONAL]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

NSGA-II usa ordenação não dominada, seleção por rank, distância de crowding e operadores evolutivos. Para ponto interior em uma frente ordenada pelo objetivo j, contribuição $d_{ij}=(F_{i+1,j}-F_{i-1,j})/(F_{max,j}-F_{min,j})$; extremos recebem prioridade, faixa zero ignorada de modo consistente. Somar contribuições. Preservar simplex por parametrização/projeção e regras de reparo; tratar discretos/categóricos explicitamente. Verificar viabilidade em cada avaliação. Algoritmo genético não demonstra ótimo global; comparar com grade, solução analítica ou solver determinístico onde possível. KKT para problema diferenciável contínuo: $\nabla J+\sum\lambda_i\nabla g_i+\sum\nu_j\nabla h_j=0$, $g\le0$, $h=0$, $\lambda\ge0$, $\lambda_i g_i=0$. Condições de suficiência dependem de convexidade e restrições; não se aplicam diretamente à decisão categórica. Para Hessianas indefinidas usar multi-start, busca global ou grade com resolução declarada; validar pontos finais com experimentos reais.

## MAT-17 — Restrições probabilísticas, caudas e risco de violação [PROPOSTA]

### 17.1. Restrição de chance

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

$$ P(Q\ge Q_{min}|u)\ge1-\alpha_{op}. $$

Se Q realmente normal com média μ e DP σ, então para σ>0:

$$ \mu_Q-z_{1-\alpha_{op}}\sigma_Q\ge Q_{min}. $$

Q dos projetos é discreta/limitada (historicamente 0;12,5;...;100), portanto **não usar normalidade como padrão**. Para σ=0 verificar deterministicamente. Essa condição utiliza parâmetros verdadeiros; substituí-los por estimativas não assegura a restrição. No piloto anterior do agente, qualidade saturada e simulações indicaram risco de violação; esse problema permanece aberto e exige estimativa conservadora e confirmação independente.

Alternativa por cenários: $\widehat p_Q=\sum_j w_j\mathbf1(Q_j\ge Q_{min})$ para observações/simulações conjuntas válidas; distinguir cenário de observação real. Para observações independentes Bernoulli e p comum, limite inferior exato unilateral de Clopper–Pearson $p_L=Beta^{-1}(\alpha_{conf};k,n-k+1)$ se k>0, e 0 se k=0. No caso todos n bem-sucedidos: $p_L=\alpha_{conf}^{1/n}$. Impor $p_L\ge1-\alpha_{op}$ exige dados suficientes; em agrupamento usar procedimento por cluster/hierárquico justificado. αconf é incerteza inferencial, αop é probabilidade de falha operacional, não o mesmo parâmetro.

Exemplo ilustrativo, não dimensão final: para 95% de confiança unilateral e confiabilidade ≥95% com zero falha e independência, $n\ge\lceil\ln(0,05)/\ln(0,95)\rceil=59$. 59 sementes no mesmo projeto não garantem 59 projetos independentes. Em caso de seleção de u na mesma amostra, limite pontual é insuficiente; confirmar em amostra bloqueada independente e controlar multiplicidade.

### 17.2. Limite sem normalidade [OPCIONAL]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Cantelli: se μ>Qmin e variância finita, $P(Q<Q_{min})\le\sigma^2/[\sigma^2+(\mu-Q_{min})^2]$. Condição suficiente conservadora:

$$ \mu_Q-Q_{min}\ge\sigma_Q\sqrt{(1-\alpha_{op})/\alpha_{op}}. $$

Não garante boa decisão se estimativas de μ/σ forem incertas; pode ser muito conservadora para resposta limitada/discreta. Avaliar limites mais adequados ao suporte e disponibilidade de dados. Para restrições simultâneas, regra de união $P(\cup_i A_i)\le\sum_iP(A_i)$; dividir orçamento de risco não supõe independência, mas pode ser conservador.

### 17.3. VaR e CVaR para perda (tokens, atraso, falha ponderada)

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para perda L (maior pior), nível α próximo de 1:

$$ VaR_\alpha(L)=\inf\{t:P(L\le t)\ge\alpha\}, $$

$$ \boxed{CVaR_\alpha(L)=\min_{\eta\in\mathbb R}\left[\eta+\frac{E[(L-\eta)_+]}{1-\alpha}\right]},\quad (a)_+=\max(a,0). $$

Para cenários, substituir esperança por $\sum_j w_j(L_j-\eta)_+$. Essa definição trata átomos/empates, diferente de simples média de valores maiores que um quantil em distribuições discretas. α de CVaR é nível de cauda, distinto de αop. Se pouco dado na cauda, reportar incerteza e análise de sensibilidade, não confiar em estimativa instável. Exemplo robusto: minimizar $\mu_T$ e CVaR_0,95(T), sujeito a qualidade; comparar com média+DP. Worst-case $\min_u\max_{z\in\mathcal Z}L(u,z)$ só se conjunto Z plausível; não confundir com risco probabilístico. Robustez à distribuição: explorar conjunto de pesos/covariâncias plausíveis, com limites transparentes; não é necessário adotar DRO formal sem dados.

### 17.4. Incerteza da solução e confirmação

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Reamostrar clusters, reajustar superfícies, recalcular ótimo e restrições em cada amostra; relatar distribuição de u*, F, taxa de inviabilidade e sensibilidade. Avaliar violação em novos cenários/novos ensaios, não apenas no modelo que otimizou. Se $J^*_{true}$ conhecido apenas em simulação: regret absoluto $J(u_{est})-J^*_{true}$ e relativo quando referência positiva; em dados reais ótimo verdadeiro é desconhecido. Probabilidade de cobertura da restrição não se confunde com pequeno regret de consumo. Não substituir validação real por simulação.

## MAT-18 — Projetos completos, qualidade, não inferioridade e potência [PROPOSTA: passo 07]

### 18.1. Qualidade funcional e retenção

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para G requisitos, cada um com testes independentes do agente (não necessariamente estatisticamente independentes), $A_{gi}\in\{0,1\}$, requisito aprovado $R_g=\prod_{i\in I_g}A_{gi}$ quando todos são obrigatórios. Com pesos $w_g>0$:

$$ Q=100\frac{\sum_{g=1}^G w_g R_g}{\sum_g w_g},\qquad S_{crit}=\prod_{i\in I_{crit}}A_i. $$

Q anterior usou G=8, pesos iguais, 5 testes por requisito, 40 casos por projeto; não congelar isso como único desenho futuro. Reportar aprovação por teste, requisito, tarefa, execução, regressão, documentação e critérios críticos. Se teste não foi avaliado, status ND, qualidade demonstrada inferior pode contar como não aprovação com indicação. Não diluir falha crítica por média elevada. Mutantes: $MS=\#mutantes\ válidos\ detectados/\#mutantes\ válidos$; excluir equivalentes só com justificativa independente. Testes públicos para feedback; confirmação externa em ambiente isolado e sem acesso do agente; executar código candidato completo apenas em sandbox restrito/container/usuário dedicado com limites de tempo/memória/IO/rede e sem segredos.

Para tarefas sequenciais, se $E_k$ conjunto de requisitos que deveriam estar satisfeitos até k, $Ret_k=\sum_{g\in E_{k-1}}\mathbf1(R_{g,k}=1)/|E_{k-1}|$ (conjunto esperado previamente fixado). Alternativamente, retenção dos efetivamente aprovados antes usa denominador $\sum_g R_{g,k-1}$ e numerador $\sum_g R_{g,k-1}R_{g,k}$; nomear explicitamente o estimando. ND se denominador vazio. Regressão de requisito: $\sum_g R_{g,k-1}(1-R_{g,k})$. Não interpretar confirmação textual como retenção real.

### 18.2. Comparação pareada e não inferioridade

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Baseline A e política MORSM-AI B no mesmo projeto/cenário, ordem randomizada, sessões limpas. Para qualidade, $D_i=Q_{B,i}-Q_{A,i}$; margem pré-fixada δ_Q>0 aceitável em pontos de Q:

$$ H_0:E[D]\le-\delta_Q,\quad H_1:E[D]>-\delta_Q. $$

Não inferioridade se limite inferior unilateral (com método adequado a clusters/discreta) >−δ_Q; adicionalmente critérios críticos e qualidade absoluta satisfeitos. Para economia de tokens, $D_{T,i}=T_{A,i}-T_{B,i}$; superioridade se limite inferior >0 ou meta mínima pré-definida. Para log-razão quando ambos positivos: $d_i=\ln(T_{B,i}/T_{A,i})$, razão geométrica $e^{\bar d}$, economia $1-e^{\bar d}$; não equivale à redução da média aritmética. Declarar métrica primária e multiplicidade. Ausência de diferença significativa não prova equivalência/não inferioridade. Exigir qualidade E economia conforme estratégia de teste planejada.

### 18.3. Dimensionamento [PROPOSTA, exemplos analíticos]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Para diferenças pareadas aproximadamente normais, DP σ_D, efeito esperado μ_D e margem δ_Q, aproximação unilateral:

$$ n\approx\left[\frac{(z_{1-\alpha}+z_{1-\beta})\sigma_D}{\mu_D+\delta_Q}\right]^2,\qquad \mu_D+\delta_Q>0. $$

Para superioridade de economia pareada, substituir denominador pelo efeito mínimo de interesse. Arredondar para cima, usar cálculo t/simulação para amostra pequena e variabilidade hierárquica, prever perdas. Se clusters de tamanho m e ICC ρ, efeito de desenho aproximado $DE=1+(m-1)\rho$ em desenhos simples; não substituir simulação de poder para estrutura aninhada complexa. Para proporções pareadas, usar discordâncias/McNemar ou modelos apropriados, não fórmula de duas proporções independentes. Variância de sementes dentro do projeto não estima DP de diferenças entre novos projetos. A proposta de quatro projetos de ajuste e quatro externos é ponto de partida, não garantia de potência; aumentar conforme piloto e estimando. Pré-especificar critérios de parada e margem de não inferioridade, não escolher após observar resultados.

## MAT-19 — Transferência para Claude Code e outros LLMs [PROPOSTA: passo 08]

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Modelo local fornece controle de logits/temperatura e tokenizer; Claude Code pode não expor as mesmas variáveis. Confirmar documentação/CLI e telemetria no momento da transferência. Não aplicar coeficientes locais diretamente a modelo fechado. Recalibrar fatores acessíveis (orçamento de contexto, representação, turnos, compactação, seleção de feedback etc.). Não iniciar campanha proprietária sem autorização explícita de orçamento.

Para conjunto de requisições únicas $\mathcal R$ do agente e subagentes, se a semântica dos campos da API confirmar que são disjuntos:

$$ T_{processado}=\sum_{r\in\mathcal R}(t_{in,r}+t_{cc,r}+t_{cr,r}+t_{out,r}), $$

$$ T_{sem\ leitura\ cache}=\sum_r(t_{in,r}+t_{cc,r}+t_{out,r}),\quad T_{cache\ read}=\sum_r t_{cr,r}. $$

cc = criação de cache, cr = leitura; deduplicar por request_id e reconciliar com resultado/telemetria. Não somar duas vezes campos que sejam agregados; ausência de campo crítico = ND, nunca zero presumido. Custo monetário se preços aplicáveis conhecidos:

$$ C_{money}=\sum_r\sum_{k\in\{in,cc,cr,out\}}\pi_{k,r}t_{k,r}/10^6 $$

com π por milhão de tokens, moeda, modelo e vigência explícitos; considerar tiers, cache, assinatura e política de faturamento real. Não igualar tokens processados a faturados; preço não é propriedade matemática constante. Comparações entre tokenizers/modelos: desempenho funcional, consumo no próprio tokenizer, tempo, custo medido, bytes de conteúdo como medida complementar; não usar razão de entropia bruta como equivalência de capacidade. O modelo local não representa agentic tool-use do Claude sem avaliação externa.

## MAT-20 — MORSM-AI Static e Adaptive [PROPOSTA: passo 09]

### 20.1. Static

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Congelar coeficientes, transformação, avaliador, limites e política $\pi_0(w)$ de seleção de u por features pré-decisão. Hash e versão; treinamento em projetos A, validação externa B, sem retroalimentar B no Static. Para tarefa fora do domínio, fallback pré-especificado (baseline ou humano), registrar cobertura e custo. Não alterar política congelada para melhorar a validação retrospectiva.

### 20.2. Adaptive — atualização incremental

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

Avaliação prequencial: para nova tarefa t, prever/decidir com $\theta_{t-1}$, executar, avaliar e registrar $\ell_t$, só então atualizar $\theta_t$. Média de perdas prequenciais $\bar\ell_t=t^{-1}\sum_{i=1}^t\ell_i$. Para regressão linear com regressores f_t, recursive least squares com fator de esquecimento $0<\lambda_f\le1$ e P inicial PSD definida:

$$ K_t=\frac{P_{t-1}f_t}{\lambda_f+f_t^TP_{t-1}f_t},\quad \widehat\beta_t=\widehat\beta_{t-1}+K_t(y_t-f_t^T\widehat\beta_{t-1}), $$

$$ P_t=\lambda_f^{-1}(P_{t-1}-K_tf_t^TP_{t-1}). $$

Válido para objetivo quadrático de mínimos quadrados ponderados no tempo, não atualização logística automática. Para binárias, usar modelo incremental apropriado, validação e calibração; não adaptar por uma única falha. Verificar estabilidade numérica, regularização, mudança de distribuição de tarefas e seleção causada pela própria política. Se logar somente ação escolhida, contrafactuais não observados; não estimar efeito causal sem condições de exploração/propensões e suporte.

### 20.3. Monitoramento de drift

> **Estado v1.1:** PROPOSTA NÃO TESTADA (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)

EWMA para indicador W_t (erro, custo residual, etc.): $Z_t=\lambda W_t+(1-\lambda)Z_{t-1}$, $0<\lambda\le1$. Sob referência IID estável com média μ0, variância σ², $Z_0=\mu_0$, limites ilustrativos:

$$ UCL_t,LCL_t=\mu_0\pm L\sigma\sqrt{\frac{\lambda}{2-\lambda}[1-(1-\lambda)^{2t}]}. $$

CUSUM de duas direções para W padronizado com referência zero: $C_t^+=\max(0,C_{t-1}^++W_t-k)$, $C_t^-=\max(0,C_{t-1}^--W_t-k)$; sinal se algum exceder h. Calibrar k,h,L, ARL e taxa de alarmes em dados estáveis/simulação realista, respeitando autocorrelação. EWMA e CUSUM são alarmes, não prova de causa ou autorização automática de mudança. Monitorar qualidade crítica e custo, separar drift de perfil computacional de mudança de tarefa.

Champion–challenger: congelar candidato, avaliar em janela/casos independentes conforme protocolo de não inferioridade, aprovar somente com melhoria sustentada e restrições satisfeitas; caso contrário manter campeão. Rollback para última política aprovada. Static nunca atualizado. Versionar dados, política e modelo; impedir contaminação de teste e reporte otimista por adaptação retrospectiva.

## MAT-21 — Relatório científico, verificação e publicação [PROPOSTA: passo 10]

### 21.1. Checklist matemático por etapa

> **Estado v1.1:** MÉTODO TESTADO como prática (checklist usado nos relatórios dos passos executados).

| Código | Verificação mínima | Resultado esperado da verificação, não da hipótese científica |
|---|---|---|
| MAT-01 | roundtrip, IDs e fronteiras do template | contagem reconciliada |
| MAT-02 | distribuição uniforme/constante, Hcond/MI, CE/PPL | identidades com tolerância |
| MAT-03 | 6.000 sequências, referência Markov, MSE | reprodução de propriedades, não ranking forçado |
| MAT-04 | derivada numérica vs analítica; filtros, empates, EOS | concordância dentro do protocolo |
| MAT-05 | contraste em resposta sintética com efeitos conhecidos | recuperação de coeficientes e posto |
| MAT-06 | decomposição da variância e custo; n=1/zero sucessos | ND e denominadores corretos |
| MAT-07 | PCA, LOFO, baseline de prevalência, leakage | predições out-of-fold, AUC ND quando necessário |
| MAT-08 | oracle, feedback equivalente, testes públicos/ocultos | pares completos, nenhuma fuga de testes |
| MAT-09/10 | gradiente/Hessiana e estacionário analítico vs numérico; LOF | classificação correta em convexa/côncava/sela/singular |
| MAT-11/12 | posto, informação, hashes, retomada e fallback | plano factível, raw imutável |
| MAT-13 | fechamento, posto Scheffé, Hessiana tangente | composição factível e alocação auditável |
| MAT-14/15 | propagação média/variância/covariância vs Monte Carlo | concordância sob hipóteses, falha detectada fora delas |
| MAT-16/17 | Pareto com dominados conhecidos, restrições, CVaR em dados discretos | nenhum ótimo inviável declarado |
| MAT-18 | mutantes, potência e confirmação externa | evidência independente e unidade correta |
| MAT-19 | ledger reconciliado por requisição e campos ausentes | ausência ND, sem dupla contagem |
| MAT-20 | simulação de drift, atualização após predição e rollback | Static imutável, Adaptive auditável |

Testes sintéticos sugeridos adicionais: (i) RSM com B=diag(1,−1) e b conhecido, detectar sela; (ii) ruído correlacionado, comparar aᵀΣa ao Monte Carlo; (iii) caso de covariância singular e mínimo não único; (iv) mistura linear que recupera vértices e interação quadrática cujo desvio em 50/50 é βij/4; (v) ótimo de baixo custo inviável por qualidade, garantir rejeição; (vi) Q saturada com poucas observações, não declarar probabilidade 1; (vii) geração sem EOS, não promover sucesso; (viii) ND por avaliador não suportado e normalização que não reescreve código. Não executar fases futuras somente para cumprir essa lista agora.

### 21.2. Estrutura do relatório por passo

> **Estado v1.1:** MÉTODO TESTADO como prática.

- Identificação da etapa, protocolo, versão matemática e IDs MAT utilizados, hash, data UTC, ambiente, origem dos dados e diferenças em relação ao Colab.
- Objetivo, hipóteses verificáveis, unidade experimental, fatores/níveis, desenho, repetições, randomização, critérios de exclusão e parada.
- Equações implementadas e correspondência com funções/arquivos, demonstrações ou pressupostos, testes analíticos/sintéticos separados, tolerâncias.
- Dados reais com cobertura, valores por corrida, tabela de faltantes e erros, classificação semântica/operacional, consumo, latência e intervalos.
- Modelos ajustados: coeficientes, erros-padrão/IC quando defensáveis, matriz de covariância de parâmetros, ANOVA/diagnósticos quando aplicáveis, resíduos, validação por grupos, métrica primária, comparação de baselines.
- Otimização (somente na fase autorizada): domínio, objetivos/unidades, pesos, restrições, soluções viáveis/inviáveis, Pareto, sensibilidade, incerteza, confirmação prospectiva. Não afirmar solução global sem prova.
- Discussão: hipóteses sustentadas/não sustentadas, resultados negativos, riscos, limitações de generalização, decisões tomadas sem orientação explícita, mudanças e perguntas ao avaliador.
- Gate computacional e parecer científico proposto PASS / PASS COM RESSALVAS / BLOQUEADO, nunca avanço automático. Incluir arquivo `MORSM_AI_PASSO_<ETAPA>_RELATORIO_FINAL.md`, `REPORT_FOR_REVIEW.md` e ZIP de evidências conforme `CLAUDE.md`.

### 21.3. Registro de mudança matemática (modelo de registro)

> **Estado v1.1:** MÉTODO TESTADO como prática (este documento segue o modelo de registro).

```yaml
change_id: MAT-XX-R01
status: proposta | aprovada | rejeitada
stage: NN
old_equation_or_rule: ...
new_equation_or_rule: ...
reason: ...
assumptions_changed: ...
evidence_before_decision: ...
post_hoc: true_or_false
expected_effect_on_estimand: ...
code_and_tests: ...
required_reanalysis_or_new_runs: ...
report_hash: ...
approval: pending
```

Revisar a referência com versionamento semântico: mudança editorial sem alteração de cálculo; revisão menor para complementos compatíveis; revisão maior/protocolo novo se alterar estimando, delineamento, critérios de qualidade ou comparabilidade. O registro deve indicar se é possível reprocessar raw sem novas inferências ou se são necessários novos ensaios. Nunca corrigir números diretamente no relatório sem recalcular a partir da evidência.


## MAT-22 — Geometria de Mahalanobis, atipicidade e risco preditivo (consolidação da extensão 02-B.M)

> **Estado v1.1:** MAT-22.1 a 22.3 (padronização, $D_E^2$, $D_M^2$, Ledoit–Wolf, PCA, kNN) — IDENTIDADE MATEMÁTICA nas identidades e MÉTODO TESTADO na implementação (`step02bm.py`, 30 testes). MAT-22.4 (limiares e abstenção) — MÉTODO TESTADO como procedimento; como hipótese preditiva, NÃO DEMONSTRADA (02-B.M). MAT-22.5 e 22.7 — PROPOSTA NÃO TESTADA. MAT-22.6 — derivação IDENTIDADE MATEMÁTICA; uso PROPOSTA NÃO TESTADA. A linha "Mahalanobis como preditor pré-geração" está encerrada neste desenho (decisão do responsável, 16/12/2026); a fundamentação fica preservada para os usos de MAT-23. Na sensibilidade do encerramento, com limiar de $\hat p$ por OOF interno, a regra $1-\hat p$ tem a mesma ordenação por construção e curvas risco–cobertura próximas das de limiar in-sample (muda só o ponto de corte); o q90 continua aceitando todas as gerações externas (constatação para esse ponto e essa regra) e a cobertura realizada não se aproximou da nominal.

### 22.1. Padronização e geometria (era MAT-M01)

Referência de treino com $n$ linhas (uma por variante de prompt, nunca uma por geração repetida) e $p$ atributos. Para o atributo $j$:

$$u_j=\frac{x_j-\bar x_{j,\mathrm{tr}}}{s_{j,\mathrm{tr}}},\qquad s_{j,\mathrm{tr}}=\Big[\tfrac1n\textstyle\sum_i(x_{ij}-\bar x_{j,\mathrm{tr}})^2\Big]^{1/2}\ \ (\text{ddof}=0).$$

Atributo com $s_{j,\mathrm{tr}}\le 10^{-12}\max(1,|\bar x_{j,\mathrm{tr}}|)$ é constante na referência e sai (registrado). Covariância das variáveis padronizadas (com ddof = 0 ela é a matriz de correlação de Pearson):

$$S=\frac1n\sum_{i=1}^n(u_i-\bar u)(u_i-\bar u)^{\mathsf T}.$$

$$D_E^2=\lVert u-\bar u\rVert_2^2,\qquad D_M^2=(u-\bar u)^{\mathsf T}S^{-1}(u-\bar u).$$

Espectro $S=V\Lambda V^{\mathsf T}$, $\lambda_1\ge\dots\ge\lambda_p$; posto; $\kappa_2=\lambda_1/\lambda_p$; $\log\det S$. $D_M^2$ é calculada por Cholesky e `solve`, nunca por inversão explícita; é **ND** se $S$ não for definida positiva ou $\kappa_2>10^8$. A pseudoinversa só entra como sensibilidade, com o posto declarado. Spearman não é covariância e não substitui $S$.

Propriedades usadas nos testes: $D_M^2=D_E^2$ quando $S=I$; $D_M^2$ é invariante a transformação afim invertível $x\mapsto Ax+b$ aplicada à referência e à consulta (o shrinkage não tem essa invariância); $D^2\ge0$ e $D^2=0$ no centro. **A distância não é probabilidade de acerto.**

### 22.2. Ledoit–Wolf (era MAT-M02)

$$S_{LW}=(1-\lambda)S+\lambda\,\frac{\operatorname{tr}S}{p}\,I,\qquad 0\le\lambda\le1,\qquad D_{LW}^2=(u-\bar u)^{\mathsf T}S_{LW}^{-1}(u-\bar u).$$

Implementação: `sklearn.covariance.LedoitWolf(assume_centered=True)` sobre $U-\bar u$ da referência; o teste confere a identidade acima com erro ≤ 1e−12. Registrar $\lambda$, espectro de $S_{LW}$, $\kappa_2$ e o resíduo relativo de `solve`. A otimalidade assintótica do estimador supõe observações independentes; as quatro variantes de uma instância não são, portanto o 02-B.M avalia a sensibilidade por instância e família e não reivindica otimalidade. OAS é alternativa de diagnóstico, nunca escolhida pelo conjunto externo.

### 22.3. PCA, vizinhança e diagnóstico pós-geração (era MAT-M03)

Escores $a=V^{\mathsf T}(u-\bar u)$. Com todos os componentes não degenerados,

$$D_M^2=\sum_{j=1}^p\frac{a_j^2}{\lambda_j}\quad(\text{identidade conferida em teste}).$$

Com $r$ = menor $k$ cuja variância acumulada no treino é ≥ 0,90: $T_r^2=\sum_{j\le r}a_j^2/\lambda_j$ e $Q_r=\sum_{j>r}a_j^2$. Se $r=p$, $Q_r\equiv0$ e não discrimina. kNN: média das distâncias euclidianas padronizadas aos 5 vizinhos da referência, excluindo os da mesma instância da consulta.

Diagnóstico pós-geração (separado, descritivo): por célula variante × temperatura, $(\bar T_{out},\ \overline{H}_{policy},\ \text{taxa de truncamento},\ \text{taxa de sucesso normalizado})$. Uma distância que contém sucesso ou truncamento **não** prediz esses mesmos desfechos.

### 22.4. Limiares e atipicidade (era MAT-M04)

Para $x\sim\mathcal N_p(\mu,\Sigma)$ com parâmetros conhecidos, $D_M^2\sim\chi^2_p$. Isso **não** se aplica a parâmetros estimados, a estimadores regularizados, a referências pequenas ou a dados não normais. O 02-B.M usa quantis empíricos 0,90/0,95/0,99 de escores **fora da amostra** da própria referência de treino (`GroupKFold(5)` por instância dentro do treino); 0,95 é o limiar descritivo principal e 0,99 é só sensibilidade. Sem promessa de cobertura, de taxa de alarme falso ou de equivalência com a carta $T^2$ de Hotelling. Ser de família externa é **proxy** de novidade, não rótulo de fora da distribuição.

**Abstenção seletiva** (retrospectiva). Com limiar $q$ aprendido no treino, aceitar se $D^2\le q$:

$$c(q)=\frac{n_{\text{aceitos}}}{n},\qquad R(q)=\frac{1}{n_{\text{aceitos}}}\sum_{i\,\in\,\text{aceitos}}(1-y_i)\quad(\text{ND se }n_{\text{aceitos}}=0).$$

Risco de falha ($1-\hat p$) e risco de erro de classificação ($1-|2\hat p-1|$) são escores distintos e não se confundem.

**Predição com termo de distância** (feature determinística dos atributos de C, sem informação nova):

$$\operatorname{logit}(p_i)=\beta_0+\beta^{\mathsf T}w_i+\beta_D D_i^2,\qquad p_i=\frac{1}{1+\exp[-(\beta_0+\beta^{\mathsf T}w_i+\beta_D D_i^2)]}.$$

Métricas (definidas em MAT-07.3): $BS=n^{-1}\sum(\hat p_i-y_i)^2$, $BSS=1-BS_{\text{modelo}}/BS_{\text{ref}}$, log loss, AUC (ND sem uma das classes), AP com prevalência, ECE em bins fixos. Toda referência, padronização, PCA e vizinhança é reajustada dentro de cada treino, inclusive nos folds internos da escolha de hiperparâmetros.

### 22.5. Seleção de candidatos (Passos 03–04) [PROPOSTA, não executada] (era MAT-M05)

$$\max_{A\subseteq\mathcal C,\ |A|=m}\ \min_{i\ne j\in A}\sqrt{(x_i-x_j)^{\mathsf T}\Sigma^{-1}(x_i-x_j)}.$$

Comparar, com o mesmo orçamento $m$, região, replicação, blocos e modelo: seleção aleatória, maximin euclidiano, maximin Mahalanobis e D/I-ótimo. Em DOE têm prioridade o posto completo, $\det(X^{\mathsf T}X)$, a variância de predição $\sigma^2 f(x)^{\mathsf T}(X^{\mathsf T}X)^{-1}f(x)$ e o erro fora da amostra; maximin não garante estimabilidade de uma superfície. $\Sigma$ dos candidatos é estimada sem desfechos e congelada. Em misturas, $\sum_j m_j=1$ torna $\Sigma$ singular: usar $q-1$ coordenadas ortonormais de contraste, ou ilr apenas com composições estritamente positivas e tratamento de zeros justificado; nunca inverter diretamente a matriz de todas as proporções.

### 22.6. Robustez elipsoidal (Passos 05–06) [BASE: derivação; PROPOSTA: uso] (era MAT-M06)

Ruídos contínuos $z$ com centro $\mu_z$ e $\Sigma_z$ SPD; região $\mathcal U_\rho=\{z:(z-\mu_z)^{\mathsf T}\Sigma_z^{-1}(z-\mu_z)\le\rho^2\}$. Se $Y(x,z)=f(x)+a(x)^{\mathsf T}(z-\mu_z)+\varepsilon$, com ruído centrado e $\varepsilon$ independente de média zero: $E[Y\mid x]=f(x)$ e $\operatorname{Var}(Y\mid x)=a(x)^{\mathsf T}\Sigma_z a(x)+\sigma_\varepsilon^2$.

**Derivação.** Escreva $z-\mu_z=\Sigma_z^{1/2}v$; então $z\in\mathcal U_\rho\iff\lVert v\rVert\le\rho$, e $a^{\mathsf T}(z-\mu_z)=(\Sigma_z^{1/2}a)^{\mathsf T}v$. Por Cauchy–Schwarz, $|(\Sigma_z^{1/2}a)^{\mathsf T}v|\le\lVert\Sigma_z^{1/2}a\rVert\,\lVert v\rVert\le\rho\sqrt{a^{\mathsf T}\Sigma_z a}$, com igualdade em $v^\*=\pm\rho\,\Sigma_z^{1/2}a/\lVert\Sigma_z^{1/2}a\rVert$ (se $a\ne0$; se $a=0$ o termo é nulo). Logo

$$\max_{z\in\mathcal U_\rho}E[Y\mid x,z]=f(x)+\rho\sqrt{a(x)^{\mathsf T}\Sigma_z a(x)},\qquad \min_{z\in\mathcal U_\rho}E[Y\mid x,z]=f(x)-\rho\sqrt{a(x)^{\mathsf T}\Sigma_z a(x)}.$$

(Conferido numericamente em `tests/test_step02bm.py::test_ellipsoid_worst_case_formula`, apenas como identidade.) Os extremos valem para a média condicional, não para o erro residual, que é ilimitado. Se a região real intersecta o elipsoide com outras restrições, as expressões são limites, não necessariamente atingíveis. Para resposta binária com logit linear no ruído, a pior probabilidade vem da sigmoide monotônica aplicada ao menor logit; com termos quadráticos, o subproblema é próprio. $\rho$ é calibrado em ruídos operacionais medidos; a covariância dos quatro atributos pré-geração **não** é, automaticamente, a covariância dos ruídos. Ruídos categóricos (família) entram como cenários explícitos. A região de incerteza ($z$) não é a região experimental de decisão ($x$).

### 22.7. Static e Adaptive (Passos 08–09) [PROPOSTA] (era MAT-M07)

Monitorar $D^2$ contra uma referência congelada (hash da média, da covariância e do limiar). Distância individual não é a estatística $T^2$ de Hotelling com limites de controle das fases I/II; estes exigem pressupostos próprios. A versão Adaptive só atualiza média e covariância com lotes verificados, com controle de drift, validação, rollback e sem usar famílias de teste; o Static nunca é recalibrado em silêncio. Comparar o custo do monitoramento com o benefício operacional.

### 22.8. Implementação e testes de referência (02-B.M)

`step02bm.py`: `Geometry` (M01–M03), `inner_oof`/`Ref` (M04), `Features`/`fit_predict` (pipeline aninhado), `m08_tables` (risco–cobertura). `tests/test_step02bm.py`: identidade, diagonal, correlacionado, invariância afim, não negatividade, PCA = forma quadrática, fórmula LW, colinearidade, mal condicionamento, atributo constante, IQR nulo, kNN, elipsoide, vazamento, métricas.


## MAT-23 — Usos futuros da geometria de Mahalanobis [PROPOSTA; nenhuma autorizada para execução]

> **Estado v1.1:** PROPOSTA NÃO TESTADA em todos os itens. Cada uso exige experimento próprio, protocolo congelado e gate humano; nada aqui é promovido ao MORSM-AI Static ou Adaptive sem esse experimento (parecer de encerramento do 02-B.M, §6).

### 23.1. Seleção de candidatos (Passos 03–04)

Distância maximin de Mahalanobis (MAT-22.5) como critério de espalhamento, sempre comparada, com o mesmo orçamento $m$, a seleção aleatória, maximin euclidiano e delineamentos D- e I-ótimos. Critérios de prioridade em DOE: posto completo de $\mathbf X$, $\det(\mathbf X^{\mathsf T}\mathbf X)$ e variância de predição $\sigma^2 f(x)^{\mathsf T}(\mathbf X^{\mathsf T}\mathbf X)^{-1}f(x)$ na região de interesse. Maximin não garante estimabilidade de uma superfície.

### 23.2. Misturas (Passo 04)

Como $\sum_j m_j=1$, a covariância das $q$ proporções é singular. Usar $q-1$ coordenadas independentes (contrastes ortonormais); a transformação ilr só com composições estritamente positivas e com tratamento de zeros justificado. Nunca inverter a matriz de todas as proporções.

### 23.3. Robustez elipsoidal (Passos 05–06)

Região $\mathcal U_\rho=\{z:(z-\mu_z)^{\mathsf T}\Sigma_z^{-1}(z-\mu_z)\le\rho^2\}$ para ruídos **contínuos e correlacionados**, com $\mu_z$, $\Sigma_z$ e $\rho$ calibrados em ruídos operacionais medidos, **não** na covariância dos quatro atributos pré-geração. Para média condicional linear nos ruídos, $E[Y\mid x,z]=f(x)+a(x)^{\mathsf T}(z-\mu_z)$, os extremos sobre $\mathcal U_\rho$ são

$$ f(x)\pm\rho\sqrt{a(x)^{\mathsf T}\Sigma_z\,a(x)}, $$

(derivação por Cauchy–Schwarz em MAT-22.6). Valem para a média condicional, não para o erro residual, que é ilimitado; com restrições adicionais são limites, não necessariamente atingíveis. Ruídos categóricos (família, tipo de tarefa) entram por cenários explícitos, não por elipsoide.

### 23.4. Monitoramento pós-geração (Passos 08–09)

Exige variáveis não tautológicas (uma distância que contém o sucesso não prediz o sucesso), referência congelada com hash, distinção entre distância individual e carta $T^2$ de Hotelling (fases I/II) e validação prospectiva. A versão Adaptive só atualiza média e covariância com lotes verificados, controle de drift e rollback.


## Referências de apoio e proveniência

### Internas — fundamento do protocolo já executado

- `historico/01.md`: tokenização, controles sintéticos, teacher forcing e equações informacionais.
- `historico/01B.md`: estimadores de entropia, simulações, permutações e fatorial de representações.
- `historico/02.md`: derivada temperatura–entropia, filtros, efeitos, variância e custo.
- `historico/02B.md`: avaliação funcional, multivariada, LOFO e Pareto discreto.
- `historico/02C.md`: auditoria, normalização e desenho de feedback (campanha bloqueada historicamente).
- `CLAUDE.md` e prompts das partes 1/2: especificação local, gates, roadmap, regras de segurança e reprodutibilidade. O presente referencial expande a matemática sem modificar esses arquivos nem autorizar outros passos.
- Relatório técnico anterior MORSM-AI: proposta de arranjo combinado, risco de violação de restrição de qualidade e distinção entre Static/Adaptive; não tratar o piloto antigo como validação confirmatória do novo estudo.

### Externas — orientação para fundamentação (consultar originais antes de redigir artigo)

- NIST/SEMATECH, e-Handbook of Statistical Methods: seleção de delineamentos e RSM. https://www.itl.nist.gov/div898/handbook/pri/section3/pri33.htm ; https://www.itl.nist.gov/div898/handbook/pri/section3/pri336.htm
- NIST/SEMATECH, mixture designs e mistura × processo. https://itl.nist.gov/div898/handbook/pri/section5/pri54.htm ; https://www.itl.nist.gov/div898/handbook/pri/section5/pri545.htm
- Boyd, S.; Vandenberghe, L. *Convex Optimization*. Cambridge University Press, 2004. https://web.stanford.edu/~boyd/cvxbook/ — convexidade, condições de otimalidade e formulação.
- Rockafellar, R. T.; Uryasev, S. (2000). Optimization of conditional value-at-risk. DOI: https://doi.org/10.21314/JOR.2000.038 — formulação de risco de cauda.
- scikit-learn, Probability calibration. https://scikit-learn.org/stable/modules/calibration — interpretação de probabilidade, Brier e log loss; verificar versão efetivamente instalada.
- Paninski, L. (2003). Estimation of entropy and mutual information. Referência já registrada no relatório 01-B: https://sites.stat.columbia.edu/liam/research/abstracts/info_est-nc-abs.html — viés e limitações dos estimadores; conferir original para citação final.

As fórmulas do documento são uma síntese técnica para o projeto. As referências externas acima constituem apoio inicial, não revisão sistemática nem atribuição de todas as derivações a uma única fonte. Complementar, verificar bibliografia primária e obter autorização para novos experimentos em cada etapa. Não inventar DOI ou resultados publicados.

---

**Conclusão:** o núcleo matemático proposto é a integração entre teoria da informação (diagnóstico), mensuração de qualidade e custo (evidência), RSM e misturas (modelos locais), propagação de ruídos (robustez), otimização multiobjetivo com qualidade protegida por restrições conservadoras e avaliada por confirmação independente (decisão). As hipóteses que não se sustentarem serão removidas ou reformuladas, com registro. O propósito é produzir uma política útil e validada, não confirmar a priori que entropia, RSM quadrática ou qualquer algoritmo particular será o melhor método.

### Referências da extensão 02-B.M (metadados não conferidos em fonte primária)

Listadas como aparecem em `MORSM_AI_PASSO_02BM_PROTOCOLO_MAHALANOBIS.md` §14; os metadados **não foram conferidos** em fonte primária nesta etapa (pendência de verificação antes de qualquer uso em artigo):

- Ledoit, O.; Wolf, M. (2004). A well-conditioned estimator for large-dimensional covariance matrices. *Journal of Multivariate Analysis*, 88(2), 365–411. doi:10.1016/S0047-259X(03)00096-4.
- Lee, K.; Lee, K.; Lee, H.; Shin, J. (2018). A Simple Unified Framework for Detecting Out-of-Distribution Samples and Adversarial Attacks. NeurIPS 31.
- NIST/SEMATECH e-Handbook of Statistical Methods, seção 6.5.4.3.3.
- Documentação do scikit-learn, `LedoitWolf` (versão local 1.9.1).
