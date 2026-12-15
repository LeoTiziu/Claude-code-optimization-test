# MORSM-AI — Protocolo v1.1: correções matemáticas, estatísticas e experimentais

**Prompt operacional para Claude Code | 15/12/2026**  
**Base:** relatório técnico MORSM-AI de 15/12/2026, 15 páginas, commit reportado `c496580`, e pareceres metodológico e matemático subsequentes.  
**Natureza:** revisão incremental do projeto existente; não é uma ordem para iniciar a campanha de IA nem um protocolo confirmatório já aprovado.

## 1. Missão e regras de execução

Atue como pesquisador de Engenharia de Produção, estatístico especialista em DOE/RSM robusta, pesquisador operacional e engenheiro de software. Leia este arquivo integralmente e implemente as correções no repositório existente. Não recrie o MORSM-AI, não descarte os benchmarks, não substitua resultados reais por simulados e não reinicie a campanha experimental.

O objetivo é tornar coerente e auditável o encadeamento **DOE → modelo combinado → momentos na escala da resposta → análise de convexidade e sensibilidade → controle de risco estatístico → otimização multiobjetivo robusta → confirmação → Static → validação externa → Adaptive → artigo**.

- Comece inspecionando o estado real do Git, arquivos, testes, dados brutos, decisões, limitações e autorização. Não presuma que o commit atual é o do relatório. Não sobrescreva alterações do usuário; preserve a história e registre diferenças.
- Execute autonomamente as etapas locais determinísticas e testes. Utilize Python para cálculos, simulações, relatórios e gráficos; evite chamadas de LLM para trabalho determinístico.
- **Não execute novas chamadas experimentais ao Claude, Codex ou outros agentes sem autorização escrita do usuário para a fase correspondente.** O relatório indica 49,38 M de 50 M tokens processados autorizados, restando 0,62 M naquele momento; reconcilie o saldo atual. Não interprete esse saldo como limite da assinatura Pro.
- Não autorize automaticamente as 64 corridas, não altere autenticação, cobrança ou permissões globais, não use mecanismos para contornar limites do serviço e não envie dados privados a terceiros.
- Preserve os quatro projetos de validação externa P05–P08: nenhum resultado deles poderá orientar escolha de modelos, hiperparâmetros, métricas, distribuição dos ruídos, regras de seleção ou critérios de aceitação do Static.
- Diferencie dados `real`, `pilot`, `simulation`, `fixture`, `development_confirmation`, `external_static`, `adaptive_prospective`. Dados simulados jamais devem alimentar resultados empíricos do artigo ou um modelo disponibilizado como validado.
- Não invente referências, coeficientes, resultados, comandos, capacidades do agente ou conclusões. Se faltar evidência, use `pending`, `not_observed`, `not_estimable`, `inconclusive` ou equivalente, com motivo.
- Versione todas as decisões novas após D26 (ou após a última decisão real), com data, evidência, alternativas, justificativa e impacto. Não renumere nem apague decisões anteriores. Atualize o registro L01–L21 conforme as evidências, sem marcar limitações como resolvidas apenas porque um módulo foi implementado.

## 2. Estado inicial a reconciliar

Os itens abaixo são **reportados no PDF, não uma auditoria independente do código**. Confirme-os nos artefatos do repositório antes de utilizá-los como resultados.

| Item | Estado reportado | Fonte no PDF |
|---|---|---|
| Benchmarks | 8, com 40 casos por projeto, 33 mutantes detectados | p. 3 |
| Framework | 127 testes passando | pp. 1, 14 |
| Piloto | 8 execuções concluídas, todas com Q=100 e 10/10 tarefas; 7 do desenho comparativo e 1 referência | pp. 7–9 |
| P02 baixo consumo | PILOT-07 truncado/interrompido em T01; não substituído pela referência P03 | p. 8 |
| Bloqueios de assinatura | PILOT-05 e PILOT-REF, repetidos com novos IDs | p. 9 |
| Orçamento | 49,38 M / 50 M tokens processados | pp. 1, 13 |
| Leitura de cache | 95,4–97,8% de Y1 | p. 4 |
| Compactação | Nenhum evento observado | p. 8 |
| Avaliador | v1→v2 corrigiu falso negativo em PILOT-05-R1 | p. 9 |
| DOE D-ótimo | 64 corridas, 20 parâmetros com blocos, posto 20, 44 g.l. residuais; modelo ampliado com 23 parâmetros, posto 23 | p. 5 |
| L20 | 58–76% de violações verdadeiras da restrição de qualidade na simulação original; elipse muito conservadora | pp. 9–12 |
| Transferência | Codex CLI ausente no ambiente reportado | p. 13 |

Recalcule a comparação dos três pares completos (P01, P03 e P04): baseline 17,62 M e candidato 15,80 M; economia agregada aproximada de 10,33%, a partir dos valores arredondados do PDF. Use os dados brutos para os valores finais. Não trate a economia como significativa, robusta ou atribuível a um fator isolado. Preserve o P02 incompleto, os bloqueios, o custo das tentativas e o resultado original do avaliador v1. Não selecione apenas execuções bem-sucedidas para estimar a eficiência de uma política.

### Artefatos existentes a localizar primeiro

`DECISIONS.md`, `PROGRESS.md`, `reports/environment/limitations_register.md`, `benchmarks/`, `evaluator/`, `experiment/design/cad_phase2.csv`, `experiment/design/cad_phase2_diagnostics.json`, `results/P0x/pilot/`, `reports/pilot/pilot_comparison.csv`, `reports/simulation/optimization_recovery.md`, `reports/simulation/optimization_recovery.json`, `research/literature/`, `manuscript/`.

Os nomes são aqueles reportados. Adapte ao layout real, reutilizando componentes e evitando módulos duplicados. Gere `reports/protocol_v1_1/audit_baseline.md` com inventário, hashes, origem dos dados, inconsistências e resultado dos testes iniciais.

## 3. Sequência metodológica obrigatória

```mermaid
flowchart TD
 A[Auditar dados e infraestrutura existentes] --> B[Definir X, Z, W, respostas e estimandos]
 B --> C[Validar telemetria, avaliador e isolamento]
 C --> D[Corrigir modelos matemáticos e simulações locais]
 D --> E{Gate local aprovado?}
 E -- Não --> C
 E -- Sim --> F[Minipiloto autorizado e calibração]
 F --> G{Fatores ativos e dados informativos?}
 G -- Não --> B
 G -- Sim --> H[DOE combinado sequencial e autorizado]
 H --> I[Ajustar e validar modelos por resposta]
 I --> J[Derivar média, variância, covariância e Hessianas]
 J --> K[Estimar risco e incerteza dos modelos]
 K --> L[Otimização multiobjetivo e Pareto]
 L --> M[Confirmação independente no grupo A]
 M --> N{Critérios satisfeitos?}
 N -- Não --> H
 N -- Sim --> O[Congelar MORSM-AI Static]
 O --> P[Validação externa no grupo B]
 P --> Q[Adaptive prospectivo em novos cenários]
 Q --> R[Skill, middleware, tabelas, gráficos e artigo]
```

Os retornos a etapas experimentais exigem orçamento aprovado. Se não houver candidato viável, o fluxo deve produzir uma conclusão negativa ou inconclusiva, não forçar o congelamento de um ótimo validado.

## 4. Auditoria da telemetria e definição de respostas

### 4.1. Manter Y1 e introduzir custo equivalente

Preserve os códigos e significados atuais no banco de dados. Introduza novos campos por migração versionada, sem renomear silenciosamente Y1–Y8.

A métrica primária histórica é o volume de tokens processados por requisições únicas:

$$T_{proc}=\sum_{r\in\mathcal R}(t^{in}_r+t^{cc}_r+t^{cr}_r+t^{out}_r).$$

Verifique a semântica de cada campo, incluindo subagentes, criação/leitura de cache, métricas incrementais versus acumuladas e o identificador usado na deduplicação. Reconcilie transcript JSONL, saída JSON e OpenTelemetry sem somá-los entre si. Registre uso por tarefa apenas quando a soma reconciliar com o total. Dados ausentes não são zero.

Crie indicadores paralelos:

| Campo novo (nome sugerido) | Definição |
|---|---|
| `tokens_processed` | Y1 histórico, incluindo cache |
| `tokens_without_cache_read` | entrada + criação de cache + saída; não confundir com entrada comum |
| `tokens_input`, `tokens_cache_create`, `tokens_cache_read`, `tokens_output` | Componentes reais separados |
| `tokens_equivalent_input` | Consumo ponderado por preços relativos à entrada, por modelo/regime de cache |
| `api_cost_equivalent_usd` | Custo hipotético pela tabela de API, não faturamento da assinatura |
| `plan_usage_observed` | Indicador de utilização da assinatura apenas se verificável; caso contrário, nulo |
| `requests_unique` | Requisições únicas; variável diagnóstica pós-tratamento |
| `tokens_per_request` | Y1 / requisições, quando denominador positivo |
| `tasks_correct`, `tokens_per_correct_task` | Produtividade com critérios por tarefa previamente congelados |
| `final_response_tokens` | Tokens da resposta final visível, separados da saída total; estimativa rotulada se necessário |

Para um único regime de preços e modelo:

$$T_{eq}=T_{in}+w_oT_{out}+w_cT_{cc}+w_rT_{cr},\qquad w_j=p_j/p_{in}.$$

Se houver múltiplos regimes, calcule o custo por requisição e categoria, em USD, antes de agregar; use um preço de entrada de referência fixo se precisar de uma unidade equivalente comum. Verifique a documentação oficial aplicável à versão/modelo e congele tabela, data, URL, preços e TTLs. Não assuma pesos ilustrativos como preços reais. Não use custo equivalente como proxy comprovada de limites da assinatura.

### 4.2. Eficiência e limites de contabilização

$$\eta=10^6\frac{\sum_i N_{corretas,i}}{\sum_i T_i},\qquad CTC=\frac{\sum_i T_i}{\sum_i N_{corretas,i}}.$$

Inclua consumo de tentativas falhas, truncadas e recuperação; declare razões indefinidas quando o denominador for zero. Separe falhas da política (ex.: limite de turnos) de bloqueios externos (ex.: assinatura), reportando também uma perspectiva operacional que inclua todos os custos. Não impute qualidade final ausente como aprovação. Defina previamente se tarefa não concluída conta como ausência de sucesso no estimando operacional e mantenha esse indicador separado de casos de teste não executados.

Separe custo marginal após checkpoint de custo completo, incluindo preparação do histórico. Contabilize compactação, skill e retrabalho uma única vez. Reporte economia em Y1, custo equivalente, saída e produtividade; uma redução de Y1 não implica redução proporcional da utilização do plano.

**Aceitação:** testes de duplicação, uso ausente, retomadas, subagentes, falhas parciais, cache com diferentes regimes e reconciliação; exportações em CSV/JSON e dicionário de dados atualizado.

## 5. Fatores controláveis, ruídos e características W

### 5.1. Preservar o desenho atual até recalibração

| Fator | Papel | Níveis atuais reportados (provisórios) |
|---|---|---|
| X1 | Contexto adicional relevante | 1.000 / 2.000 / 3.000 tokens estimados |
| X2 | Limite de turnos por tarefa | 6 / 12 / 18 |
| c (C1) | Política de compactação | padrão / antecipada |
| Z1 | Histórico inicial reconstruído | 5.000 / 15.000 / 25.000 tokens estimados |
| Z2 | Fração irrelevante do histórico | 0 / 0,25 / 0,50 |

Registre níveis atribuídos e realizados. Os valores de contexto são estimados; a relação observada de aproximadamente 1,66 token por token estimado no pacote é preliminar, não um conversor universal. Calibre sem assumir que todo cache criado é contexto adicional. Registre hashes e composição do pacote, distinguindo X1 de Z1/Z2, e configuração-base do agente.

Verifique a semântica de `--max-turns` na CLI instalada, separando turnos da CLI, mensagens, requisições únicas, chamadas de ferramentas, subagentes e motivo de parada. O limite atribuído é fator; a contagem realizada, resposta diagnóstica. A busca final deverá respeitar valores inteiros e suportados. Baseline sem limite explícito não é automaticamente equivalente a X2=18.

### 5.2. Revisar a parametrização dos ruídos

Como `Z1` é o volume total e `Z2` sua fração irrelevante, as quantidades absolutas são:

$$Z_{irr}=Z_1Z_2,\qquad Z_{rel}=Z_1(1-Z_2).$$

Compare duas especificações antes de escolher:

- **A:** manter Z1/Z2 e incluir, se estimável, a interação entre ruídos, testando falta de ajuste.
- **B (preferência para avaliação):** usar quantidades absolutas de histórico relevante suplementar e irrelevante, mantendo requisitos essenciais invariantes. Fixar conteúdo, ordem e condição de entrega ou randomizar conforme protocolo.

Não presuma que a transformação gera fatores estatisticamente independentes ou domínio retangular. Recalcule candidatos, covariâncias, limites e estimabilidade; não extrapole para combinações impossíveis. Não conte X1 como parte do mesmo ruído sem distinguir seu papel causal.

Histórico fornecido via `CLAUDE.md` é **pacote reconstruído**, não histórico real de mensagens. Mantenha o primeiro como tratamento controlado e valide separadamente com histórico legítimo/checkpoints quando viável. Evite conteúdo repetitivo artificial. Não declare perda de contexto conversacional quando só avaliou leitura de arquivo persistente.

### 5.3. Distribuição operacional dos ruídos

Defina uma distribuição de referência conjunta finita, inicialmente de cenários explícitos, com pesos documentados. O DOE não é amostra aleatória da utilização real. Estime distribuições empíricas apenas quando houver dados representativos.

Compare perfis leve, uniforme e intenso (pesos marginais candidatos 60/30/10, 1/3 em cada nível, 15/35/50). Defina a distribuição conjunta separadamente, considerando correlação e restrições de suporte; independência é hipótese, não fato. Calcule $\mu_Z$ e $\Sigma_Z$ para cada perfil. Congele a distribuição usada pelo Static antes da validação externa.

Use W observável antes da execução (ex.: requisitos da tarefa, tamanho inicial do repositório, tipo de tarefa). Com quatro projetos de ajuste, comece com poucas características, sem confundir linguagem e projeto nem utilizar métricas pós-tratamento. Não use número efetivo de chamadas, retrabalho ou compactações realizadas como ruídos exógenos.

## 6. Avaliador e modelagem da qualidade: resolver o efeito teto

Preserve a métrica de qualidade por requisito já utilizada. Para os oito requisitos de pesos iguais, com indicador $S_j$ de aprovação integral:

$$Q_{req}=\frac{100}{8}\sum_{j=1}^{8}S_j.$$

Ela só assume 0, 12,5, …, 100. Logo $P(Q_{req}\ge95)=P(Q_{req}=100)$: o modelo anterior de qualidade normal contínua não representa diretamente esse evento. Não substitua o requisito de qualidade original por outra métrica silenciosamente.

Acrescente:

- `quality_requirement_pct`: Q histórico.
- `quality_case_pct`: percentual dos 40 casos aprovados, com resolução de 2,5 p.p. quando todos forem executáveis; registre casos não executados separadamente e a cobertura de execução. Caso a métrica operacional conte casos não verificados como ausência de sucesso, identifique-a como distinta da taxa entre testes executados.
- `critical_pass`: aprovação integral dos casos críticos exigíveis.
- `workload_success`: evento binário de aceitação, com regra congelada (prontidão, requisitos obrigatórios, casos críticos, regressões e documentação conforme contrato). Reporte-o separadamente do evento Qreq=100 se as regras não forem equivalentes.
- `retention_pct`: atendimento efetivo aos requisitos distribuídos no histórico.
- Prontidão, compilação TypeScript, importação/execução Python, erros e regressões separados; compilar não equivale a funcionar.

### 6.1. Revalidação e workloads informativos

Reexecute a avaliação local de todos os snapshots piloto disponíveis com o mesmo avaliador congelado, mantendo versões anteriores e diferenças. Amplie testes de mutação, incluindo falsos positivos, falsos negativos, casos-limite e falhas de prontidão. Verifique os hashes e critérios por estágio. Não altere a verdade de referência para favorecer tratamento algum.

Crie extensões versionadas de dois benchmarks do grupo A para atividades de manutenção: correção de defeitos preexistentes, mudança legítima de requisito antigo, alteração entre módulos, casos extremos e refatoração sem regressões. Use níveis restritivos de turnos em minipiloto para tornar observáveis falhas e limites de qualidade. Não enfraqueça os testes nem modifique P05–P08 com base em resultados externos.

Preferir workloads curtos em checkpoints independentes para reduzir custo, sem perder encadeamento quando ele for necessário ao estudo da compactação. Um workload reduzido é uma nova unidade experimental; não agregue seus tokens aos de workloads completos como se fossem equivalentes. Registre versão, escopo e critérios de comparabilidade.

### 6.2. Modelo probabilístico

Modele o evento de sucesso diretamente por regressão logística regularizada ou modelo hierárquico parcimonioso quando houver eventos informativos. Para análise de requisitos, considere:

$$\operatorname{logit}(p_j)=f_j(X,Z,c,W),\quad E[Q_{req}\mid X,Z,c,W]=\frac{100}{8}\sum_jp_j.$$

$$\operatorname{Var}(Q_{req}\mid X,Z,c,W)=\left(\frac{100}{8}\right)^2\left[\sum_jp_j(1-p_j)+2\sum_{i<j}\operatorname{Cov}(S_i,S_j)\right].$$

Considere dependência entre requisitos: não multiplique probabilidades marginais para estimar aprovação integral sem hipótese validada. Use modelagem conjunta, efeito de sessão ou distribuição empírica/regularizada conforme os dados. A resposta binária de sucesso tem variância $p(1-p)$, não uma superfície de dispersão livre. Integre os momentos condicionais sobre Z pela lei da variância total.

Não ajuste 17–23 coeficientes de qualidade a dados sem falhas ou com separação completa sem registrar não estimabilidade. Regularização ou priori não cria evidência de falhas inexistente. Se persistir efeito teto, reporte limites empíricos e qualidade como restrição/critério de confirmação, sem declarar uma superfície preditiva confiável ou probabilidade validada.

## 7. Modelo RSM robusto: derivação e correções

Use RSM convencional como referência comparativa ajustada aos mesmos dados elegíveis, não como pré-requisito matemático da RSM combinada. Para uma resposta contínua adequada à escala modelada:

$$Y(X,Z,c)=\beta_0+b^TX+X^TBX+\gamma^TZ+X^T\Delta Z+\tau c+cu^TX+cv^TZ+\varepsilon.$$

O modelo básico tem 17 parâmetros para dois controles, dois ruídos e uma política binária. O relatório prevê três efeitos de bloco (20 parâmetros) e três interações bloco × X2 para ln(Y1) (23 parâmetros). Reavalie estimabilidade se alterar fatores ou termos. Use $B$ simétrica com metade do coeficiente de interação em cada elemento fora da diagonal. Preserve hierarquia dos termos.

Para cada categoria c fixada e perfil W/bloco pertinente, defina:

$$m(X,c)=\beta_0+\tau c+(b+cu)^TX+X^TBX,$$
$$a(X,c)=\gamma+\Delta^TX+cv.$$

Inclua os termos de W/bloco em m ou a quando pertinentes à especificação. Se $E[\varepsilon\mid X,Z,c,W]=0$:

$$\mu_Y=m+a^T\mu_Z,$$
$$\sigma_Y^2=a^T\Sigma_Za+E_Z[\operatorname{Var}(\varepsilon\mid X,Z,c,W)].$$

Com ruídos centrados, covariância fixa em X e variância residual constante, a média reduz-se a m e a variância torna-se quadrática. Definindo $g_c=\gamma+cv$:

$$\sigma_Y^2=g_c^T\Sigma_Zg_c+\sigma_\varepsilon^2+2X^T\Delta\Sigma_Zg_c+X^T\Delta\Sigma_Z\Delta^TX.$$

$$H_\mu=2B,\qquad H_{\sigma^2}=2\Delta\Sigma_Z\Delta^T\succeq0.$$

A conclusão de convexidade vale para esta variância na escala modelada e sob as hipóteses declaradas. Não garante convexidade do problema multiobjetivo, das restrições, do modelo transformado de volta ou de variâncias heterocedásticas. Com covariâncias fixas, média não nula altera o termo linear da média, não sua Hessiana. Para c discreto, avalie cada política separadamente; não calcule uma Hessiana contínua de categorias.

Se houver heterocedasticidade, compare variância residual constante com modelo parcimonioso, por exemplo $\log s^2(X)=\alpha_0+h^TX+X^TAX$, apenas se houver replicações e adequação. Se incluir ruídos quadráticos, derive os momentos adicionais a partir da distribuição conjunta; não reutilize a fórmula linear sem correção.

### 7.1. Correção prioritária de ln(Y1) — retornar à escala original

Para $L=\ln T=\eta(X,Z,c,W)+\varepsilon$, com erro condicional normal de variância $s^2$:

$$m_T(Z)=E[T\mid X,Z,c,W]=\exp(\eta+s^2/2),$$
$$v_T(Z)=\operatorname{Var}(T\mid X,Z,c,W)=(\exp(s^2)-1)\exp(2\eta+s^2).$$

Para cenários discretos $z_k$ com pesos $w_k$ somando 1:

$$\mu_T=\sum_kw_km_T(z_k),$$
$$V_{T,Z}=\sum_kw_k[m_T(z_k)-\mu_T]^2,$$
$$V_{T,res}=\sum_kw_kv_T(z_k),\qquad V_{T,total}=V_{T,Z}+V_{T,res}.$$

Se a distribuição de erros for incompatível com normalidade, valide alternativas como retransformation/smearing com momentos adequados ou integração empírica; não use apenas $\exp(\hat\eta)$ como média de T. Se marginalizar sobre projetos, inclua a variância entre projetos e declare os pesos; não confunda média de variâncias condicionais com variância marginal. Para a política de projeto novo, avalie o efeito desconhecido e sua incerteza.

**Auditoria D24/L21:** verificar se o código atual otimiza somente $\sigma_Z$ ou a dispersão operacional total. Reporte ambas. Na formulação principal, use a variância total operacional dos tokens na escala original. Não adicione incerteza dos coeficientes a essa variância como se fosse um ruído físico; trate-a separadamente no controle de risco.

### 7.2. Covariância e sensibilidade

Para respostas vetoriais lineares em Z, condicionadas aos controles:

$$\Sigma_Y=G(X,c,W)\Sigma_ZG(X,c,W)^T+E_Z[\Sigma_\varepsilon(X,Z,c,W)].$$

Para escalas não lineares ou respostas mistas, use a lei da covariância total com momentos conjuntos e hipóteses explicitadas. Não fabrique covariância residual se não for estimável.

$$\nabla_Z E[Y\mid X,Z,c]=a(X,c),$$

na escala linear modelada. Para tokens log-transformados, a sensibilidade da média em escala original deve considerar a exponencial e, se aplicável, a dependência da variância residual em Z. Para ruídos independentes, $V_k=a_k^2\operatorname{Var}(Z_k)$ é contribuição na escala linear; para ruídos correlacionados, mostre termos cruzados ou atribuição validada (sem percentuais aditivos indevidos). Em escala não linear, utilize integração/sensibilidade por cenários.

### 7.3. Auditoria de convexidade

Calcule as Hessianas das funções realmente utilizadas no otimizador (média e variância de T original, desvio-padrão se utilizado, respostas probabilísticas, etc.) e não apenas as da escala de regressão. Compare derivadas analíticas com diferenciação numérica/autodiferenciação; registre tolerâncias, autovalores e classificação. Se apenas amostrar Hessianas em uma grade, reporte evidência local/numérica, não prova global. Para as funções quadráticas, faça prova algébrica sob hipóteses explícitas. Não use esfera para tentar corrigir viabilidade estatística: o relatório D25 mostrou que a esfera não resolveu L20 e pode excluir ótimos. Respeite o domínio experimental e restrições físicas, com enumeração das variáveis discretas.

**Aceitação:** testes analíticos com soluções conhecidas, integração/Monte Carlo com sementes fixadas e tolerâncias justificadas, checagem de PSD, médias e variâncias não negativas, limites de probabilidade e equivalência entre cálculo matricial e expansão.

## 8. Resolver L20: otimização robusta com controle de risco estatístico

A limitação L20 é o problema central desta revisão. Diferencie risco operacional (ruídos e aleatoriedade) da incerteza estatística (coeficientes estimados, especificação e transferência). Não use a restrição normal $\mu_Q-1,645\sigma_Q\ge95$ para a qualidade discreta real. Na simulação original ela era uma hipótese de trabalho, não uma propriedade demonstrada do benchmark.

Defina, para distribuição operacional previamente fixada e tarefa/perfil W:

$$p_s(X,c,W)=E_{Z\mid W}[P(S=1\mid X,Z,c,W)],$$

onde S é o evento de sucesso definido no protocolo. Se o evento de interesse for exatamente Qreq=100, use esse evento; não confunda eventos distintos.

Implemente três camadas:

1. **Modelo probabilístico:** calcular $\hat p_s$ e calibração, incerteza e discriminação quando os dados permitirem. Se não houver informação de falhas, retornar ausência de evidência suficiente.
2. **Incerteza da seleção:** avaliar um limite inferior $L_{1-\delta}[p_s(X,c,W)]\ge p_{min}$. Comparar bootstrap paramétrico com banda simultânea/calibração sobre a região de busca discreta, e alternativa bayesiana hierárquica quando justificada. Um intervalo pontual após selecionar o ótimo não controla automaticamente o erro de seleção. Diferenciar limite de confiança frequentista, limite de credibilidade bayesiano e probabilidade preditiva. Não afirmar garantias sem verificar cobertura e pressupostos.
3. **Confirmação independente:** candidatos permanecem não confirmados até novas corridas sob condições pré-especificadas, com avaliação independente. Se nenhum candidato for viável, retornar `no_validated_candidate` e manter baseline/conservador; não relaxar critérios após observar resultados.

A meta candidata $p_{min}=0,95$ e confiança unilateral de 95% serão avaliadas quanto à viabilidade amostral antes da fase confirmatória. Não são valores já aprovados ou requisitos editoriais. Com n ensaios Bernoulli independentes e identicamente distribuídos, todos bem-sucedidos, o limite exato inferior unilateral de 95% é $0,05^{1/n}$. Para n=8, 24 e 59, aproximadamente 68,77%, 88,27% e 95,05%. Isso demonstra por que 24 execuções de uma política não comprovam confiabilidade de 95%; não aplique esse cálculo diretamente a dados agrupados e heterogêneos. Para falhas observadas use o procedimento binomial exato apropriado quando suas hipóteses forem satisfeitas. Nos demais casos, respeite blocos, dependência e população-alvo.

Não confundir a meta probabilística com o teste de não inferioridade da qualidade média. São duas perguntas distintas e complementares.

## 9. Refazer o estudo de simulação (sem chamadas à IA)

Preserve os arquivos e resultados originais D24–D26 como cenário histórico. Crie uma suíte de verdades simuladas versionadas, não apenas uma verdade escolhida para beneficiar a metodologia.

### Cenários mínimos

| Cenário | Verdade geradora |
|---|---|
| S0 | Reproduzir a simulação original como teste de regressão, rotulada como contínua hipotética |
| S1 | Tokens lognormais e qualidade por oito requisitos dependentes (via efeito latente de sessão, por exemplo) |
| S2 | Qualidade próxima ao teto e falhas raras |
| S3 | Fronteira de qualidade informativa e interações controle × ruído |
| S4 | Compactação sem efeito vs com efeito, heterocedasticidade e/ou ruídos correlacionados |
| S5 | Misspecificação: termos omitidos, variação entre projetos ou efeitos de bloco × turno |
| S6 | Região de fato inviável sob a restrição de sucesso escolhida |

Use CV de 5% e 10% como hipóteses históricas e faça análise de sensibilidade adicional. Os pilotos sem replicação não estimam esses CV. Gere Qreq a partir de requisitos e não por normal contínua truncada sem justificativa. Modele a dependência dos requisitos e o evento de sucesso com verdade computável por integração ou simulação de alta precisão independente da etapa de ajuste.

Execute inicialmente 500 réplicas por cenário quando computacionalmente viável, com sementes e precisão Monte Carlo documentadas. Calcule o ótimo verdadeiro no **mesmo domínio executável**, não em turnos fracionários (o ótimo original de 14,7 turnos não é executável). Separe conjunto de ajuste, seleção e confirmação simulada.

### Comparadores e métricas de recuperação

Compare plug-in, margem calibrada, banda de confiança simultânea/alternativa probabilística e confirmação independente. Inclua elipse e esfera originais somente como comparadores históricos, sem adotar uma restrição geométrica arbitrária como solução de L20. Calibre procedimentos em cenários/sementes separados daqueles usados na avaliação final.

Reportar, com denominadores explícitos:

- Fração de réplicas com candidato declarado factível.
- Fração de candidatos factíveis na verdade entre os declarados factíveis.
- Fração de réplicas totais que retornam solução realmente factível e fração que retornam solução falsa/nenhuma solução.
- Frequência de violação verdadeira, magnitude da violação e arrependimento do custo apenas para soluções comparáveis, além de cobertura e calibração dos limites de risco.
- Erro de predição de média, variância e probabilidade; sensibilidade a distribuição de Z, amostra, CV e especificação.
- Custo experimental e número de corridas necessários; comparar desenho fixo e ampliação sequencial com orçamento equivalente.

Não declarar a L20 resolvida com base em apenas um cenário favorável ou em 100% de viabilidade condicional de um método que quase nunca retorna solução. Fixe previamente critérios de desempenho da simulação e reporte trade-offs entre segurança e disponibilidade de soluções. A simulação de 704 corridas da versão anterior não estabelece uma necessidade amostral universal.

**Artefatos:** `simulation_protocol_v1_1.md`, `simulation_recovery_v1_1.csv/json`, gráficos de cobertura, falsa viabilidade, abstinência, custo e arrependimento, e parecer sobre L20 distinguindo mitigação em simulação de validação empírica pendente.

## 10. Testar a compactação antes do DOE principal

Nenhuma compactação foi observada no piloto. Verifique a versão instalada, os recursos de sessão e os hooks de compactação efetivamente disponíveis; não invente flags nem automatize comandos interativos por mecanismos não suportados. O limiar mínimo de 100 mil tokens consta do ambiente reportado, não é uma propriedade universal de futuras versões.

Proponha teste mecanístico com checkpoints comparáveis e histórico legítimo de trabalho:

- A: continuar sessão sem intervenção adicional (gerenciamento padrão, que pode compactar automaticamente).
- B: compactação nativa antecipada/estruturada, quando controlável e realmente observada.
- C: reinicializar sessão com resumo externo estruturado, como tratamento diferente.

Registre política atribuída e realizada, eventos, contexto antes/depois, tempo, consumo da intervenção, retenção, leituras redundantes, compilação e regressões posteriores. Avalie economia até a conclusão das mesmas tarefas. Preserve toda tentativa e diferencie análise por tratamento atribuído da análise de aderência.

Se C1 não produzir tratamentos distintos, não alocar metade do DOE a ele. Reprojetar o DOE sem C1 e seus termos, ou substituir por uma intervenção de contexto identificável, com outra nomenclatura e modelo, sem fingir que é compactação nativa. Se a compactação for investigada em experimento separado, mantenha seus resultados e limites de generalização separados do DOE principal.

Inclua também uma comparação exploratória de resposta final concisa versus convencional, mantendo a equivalência de requisitos e contabilizando saída total e resposta visível. Esse era um objetivo original ainda não testado; não é obrigatório adicioná-lo ao DOE principal antes de medir seu efeito.

## 11. Isolamento e integridade (L06, L05 e L16)

Implemente isolamento verificável antes de qualquer nova campanha científica: Docker, VM ou usuário dedicado com controles equivalentes, conforme disponibilidade e autorização. A pasta isolada e os hooks de bloqueio não são suficientes por si sós. O processo experimental deve acessar apenas starter, contrato público, tarefa, dependências autorizadas e artefatos do próprio ensaio.

Proteja testes ocultos, soluções de referência, resultados anteriores, holdout, arquivos globais do usuário e configurações não autorizadas. Verifique variáveis de ambiente, MCP, skills, memória, plugins, diretórios home e credenciais. Monte apenas recursos necessários e não exponha secrets em logs. Use acesso de rede mínimo compatível com execução autorizada. Não desative segurança ou mude autenticação para viabilizar isolamento.

Implemente testes locais negativos de acesso aos artefatos protegidos e de integridade; hashes atestam integridade, não ausência de leitura. O avaliador deve executar em processo/ambiente separado sobre cópia de snapshot. Não forneça casos ocultos ou feedback detalhado que permita sobreajuste ao agente.

**Gate obrigatório:** se o ambiente não suportar isolamento suficiente, documente o bloqueio e suspenda a campanha confirmatória. Pilotos anteriores permanecem exploratórios, mesmo após corrigir o executor.

## 12. DOE combinado: preservar e aprimorar, não descartar

O D-ótimo atual é candidato principal, não delineamento definitivo. A regra D19 compara D, Ds e I, e o relatório indica D com 44 pontos distintos, 20 g.l. de erro puro, condição 7,09 e VIF máximo 1,62; I tem 55 pontos e 9 g.l. de erro puro, com menor variância máxima de predição na grade reportada. Reproduza os diagnósticos pelo CSV e código real. Verifique se a identificação de replicações inclui bloco, workload e tratamento completos; somente condições idênticas geram erro puro.

Antes de aprovar a matriz:

1. Verificar posto, graus de liberdade, aliases, condição, VIF, eficiência e variância de predição em toda a região factível de X/Z/c, inclusive extremos de ruído e cada categoria real; não avaliar exclusivamente Z=0 e c=0 se c=0 não é executável.
2. Verificar precisão de X×Z e, se presente, c×Z, assim como estimabilidade dos modelos com blocos × X2 e parametrizações alternativas de Z.
3. Distribuir replicações independentes por região, não apenas no centro; distinguir dispersão residual de diferenças entre cenários e projetos.
4. Se mudar os fatores, reconstruir a matriz, documentar a antiga e a nova e reavaliar graus de liberdade. Não impor CCD por conveniência quando a estrutura for mista.
5. Separar delineamento de respostas contínuas da informação necessária para regressão logística; posto completo não garante eventos suficientes ou calibração de probabilidades.

### DOE sequencial e econômico

Preserve a matriz de 64 como planejamento candidato. Após o minipiloto e nova autorização, execute lotes balanceados e aleatorizados de modo que a matriz acumulada seja estimável para as inferências pretendidas. Proponha novos pontos informativos próximos à fronteira de qualidade e regiões de incerteza elevada, além de replicações e pontos de exploração. Compare a estratégia com desenho fixo em simulações sob orçamento igual. Pré-especifique critérios de aquisição, regras de parada, registro dos pontos selecionados e análise que respeite a seleção adaptativa; se usar os mesmos dados para explorar e confirmar, trate as conclusões como exploratórias.

Use efeitos de bloco fixos como análise principal inicial (somente quatro projetos A), com bloco × X2 pré-especificado a verificar. Efeitos aleatórios como sensibilidade, não como estimativa confiável de uma população ampla com quatro projetos. A política para projetos inéditos não pode depender de coeficiente de bloco desconhecido: defina explicitamente predição por W ou marginalização por uma distribuição de referência com incerteza adicional. Na validação por projeto excluído, não use o efeito fixo do projeto retido estimado a partir de suas respostas.

## 13. Minipiloto complementar — somente após autorização

Proponha até 19 novas execuções, em blocos condicionais, não um orçamento já autorizado:

| Bloco | Finalidade | Máximo inicial candidato |
|---|---|---:|
| B1 | Completar a condição P02 baixo consumo, preservando a tentativa truncada e distinguindo eventual mudança do executor | 1 |
| B2 | Replicar condições em dois benchmarks A, incluindo centro e região informativa | 6 |
| B3 | Investigar limites restritivos de turnos e qualidade observável | 4 |
| B4 | Verificar ocorrência e efeito de compactação em comparação mecanística | 4 |
| B5 | Comparar resposta final concisa e convencional | 4 |
| Total | Plano exploratório sujeito a viabilidade e orçamento | 19 |

Os quantitativos são candidatos, não análise de potência. Defina a matriz exata, condições de pareamento, checkpoints, número de tarefas e critérios de parada antes de pedir autorização. Se as 4 execuções de B4 não permitirem comparação de todos os tratamentos, priorize A vs B (ou A vs C quando B inviável), deixando o terceiro tratamento para etapa adicional autorizada. Se o orçamento não comportar uma repetição completa do P02, preserve o dado ausente, sem fingir que o piloto foi completado.

O usuário deverá receber uma proposta incremental por bloco com estimativa de consumo baseada nos pilotos reais e incerteza, custo equivalente, objetivo científico e saldo. Não execute todo o plano automaticamente. Use as novas evidências para decidir se 64 corridas, um plano menor ou uma ampliação sequencial se justifica. Não altere holdout.

## 14. Ajuste e validação estatística antes da otimização

Implemente uma portaria que avalie cada resposta e cada finalidade (descrição, predição, otimização, confirmação). Não selecione o modelo apenas pelo R² predito.

- Contínuas: ajuste RSM na escala apropriada, verifique resíduos, heterocedasticidade, influência, falta de ajuste e erro puro quando estimáveis; registre transformação, coeficientes e incerteza.
- Binárias/proporções/contagens: use modelos adequados, com diagnóstico de separação, calibração, Brier/log-loss quando aplicáveis e validação agrupada; não force ANOVA/OLS a todas as respostas.
- Valide por projeto excluído, com seleção de modelos e transformações dentro das partições; preserve replicações e workloads relacionados em grupos. Reporte limitações de apenas quatro projetos.
- Relate RMSE/MAE, intervalos e cobertura, variância prevista vs observada, estabilidade de rankings e capacidade de identificar região viável. R² alto não substitui validação.
- Inclua todos os ensaios elegíveis conforme regras pré-especificadas, falhas e dados ausentes; analise sensibilidade a interrupções externas e critérios de tratamento dos truncamentos.
- Não estime efeitos causais a partir de comparações observacionais ou de mudanças simultâneas de múltiplos fatores sem desenho apropriado.

Retorne `fit_for_exploration`, `fit_for_optimization`, `insufficient_evidence` ou equivalente, com critérios e justificativas. Se o modelo não for adequado para otimizar, não o promova por ausência de alternativa.

## 15. Otimização multiobjetivo robusta

### Formulação principal

Na escala original e para perfil/distribuição operacional W fixados, considere:

$$\min_{X,c\in\Omega(W)}\left[\mu_T(X,c,W),\ V_{T,total}(X,c,W),\ -\mu_Q(X,c,W),\ V_{Q,total}(X,c,W)\right]^T.$$

A formulação de quatro objetivos só será empregada quando os momentos da qualidade forem estimáveis e úteis. Caso não sejam, a análise primária será a fronteira entre média e variabilidade de tokens sob restrições explícitas de sucesso/qualidade. Não minimize a variância da qualidade sem restringir a média ou o sucesso (uma política que falha sempre tem variância zero).

$$L_{1-\delta}[p_s(X,c,W)]\ge p_{min}.$$

Acrescente critérios críticos, retenção e demais requisitos obrigatórios adequados ao workload, sem pressupor que serão demonstráveis. Declare os critérios cujo atendimento ainda é incerto. Use Y1 como métrica primária histórica; gere fronteiras/sensibilidade para custo equivalente e saída separadamente, com regra pré-especificada de escolha e sem selecionar a posteriori a métrica mais favorável.

### Métodos e domínio

- Compare ε-restrito como referência interpretável, desirability, escalarização $\mu_T+\lambda\sigma_T$ para vários λ e NSGA-II como comparador opcional. Com poucas dimensões, priorize enumeração exata das categorias/turnos e busca contínua limitada para fatores realmente contínuos; se contexto só puder ser construído em níveis discretos, enumere também esses níveis.
- Não arredonde uma solução fracionária e a declare factível sem reavaliar objetivos e restrições. Aplique limites do domínio experimental e parâmetros efetivamente suportados.
- Compare métodos com mesmas funções, restrições, orçamento e dados. Diferencie algoritmo solucionador do método que construiu a política. Calcule conjunto não dominado, hipervolume apenas com normalização/referência fixa, estabilidade e viabilidade.
- Se o domínio estiver vazio após controle de risco, retorne ausência de solução validada e proponha coleta adicional direcionada à fronteira (sujeita a autorização).
- Não acrescente técnicas apenas para aumentar a complexidade do artigo. Otimização distribucionalmente robusta, CVaR, PCA e novos algoritmos são extensões condicionais, não requisitos desta correção.

Compare políticas M0 baseline convencional, M1 heurística de economia, M2 RSM convencional baseada nas médias, M3 RSM robusta, e M4 RSM robusta com controle de risco estatístico. Para a campanha externa prevista de quatro métodos, mantenha M0–M2 e use a versão robusta final (M3 ou M4, selecionada e congelada no grupo A) como MORSM-AI Static. Compare M3 vs M4 internamente/simulação ou em campanha adicional autorizada. Não mude o número de tratamentos silenciosamente.

## 16. Confirmação, não inferioridade e congelamento Static

Selecione candidatos de Pareto usando regra pré-especificada, não o melhor resultado observado no holdout. Execute corridas de confirmação novas no grupo A, pareadas com baseline quando apropriado, variando ruídos e respeitando a unidade experimental. Dimensione a amostra para perguntas confirmatórias com variabilidade dos pilotos adicionais, custos e agrupamento. Inclua incerteza de seleção no procedimento de confirmação se múltiplos candidatos forem testados.

Para qualidade, defina $D=Q_{opt}-Q_{baseline}$ e teste unilateral $H_0:D\le-\Delta$ versus $H_1:D>-\Delta$. A margem candidata de 2 p.p. deve ser justificada e congelada antes da validação, considerando a granularidade da métrica e relevância prática. Use comparação pareada por cenário com método apropriado à dependência e à distribuição, incluindo bootstrap agrupado se houver grupos suficientes. Não use p>0,05 como evidência de equivalência. Não aceite perdas deliberadas em segurança e integridade. Para sucesso binário, considere também diferença de riscos/probabilidades e incerteza; não confunda esse teste com a meta absoluta de confiabilidade.

Para consumo, estime economia com intervalos de confiança e tamanho de efeito. Para variabilidade, compare sob a mesma distribuição de cenários, incluindo custo de falhas e replicações; não confunda variância residual com variância total. Declare inconclusão quando amostra insuficiente.

Somente após ajuste, escolha e confirmação interna, congele o Static: coeficientes, escalas, distribuição de Z, W, domínio, critérios, baseline, estratégia de fallback, código e hashes. O congelamento é anterior à avaliação do grupo B. Se não houver confirmação suficiente, pode haver uma versão candidata congelada para estudo exploratório, mas ela não pode ser rotulada como política validada.

A validação externa mantém a proposta histórica de 4 projetos × 6 cenários × 4 métodos = 96 execuções, sujeita a redimensionamento e autorização. São 24 execuções por método, não 96 da mesma política. Apresente resultados por projeto e agregados; preserve as diferenças de linguagens, critérios e contexto. Não ajuste Static após acesso aos resultados externos; qualquer revisão vira nova versão exploratória, com nova validação independente.

## 17. Adaptive, generalização e integração operacional

Mantenha Static e Adaptive como artefatos separados. Inicialize Adaptive de uma cópia da versão congelada adequada. Use novos cenários posteriores aos da validação Static, previsão registrada antes da execução, resultado posterior e atualização apenas com dados já observados. Preserve uma trilha cronológica de versões, previsões, políticas, custo e decisão de promoção.

- Compare Static e Adaptive em condições equivalentes; planejamento histórico: 4 projetos × 6 novos cenários × 2 métodos = 48 execuções, sujeito a orçamento, dependência e potência.
- Monitorar erro de tokens, qualidade, distribuição dos ruídos, versão da plataforma e drift; EWMA/CUSUM apenas com parâmetros calibrados. Não reestimar todos os coeficientes após cada tarefa sem evidência.
- Usar exploração controlada quando autorizada, registrar política de seleção e, quando aplicável, probabilidades de atribuição. Dados observacionais não se tornam experimentos randomizados por serem novos. Não alegar efeito causal de adaptação sem protocolo apropriado.
- Champion–challenger, validação prospectiva e rollback. Não promover versões que reduzam consumo às custas de falhas críticas ou risco não aceitável. Incluir custo adicional de aprendizagem na economia líquida.
- Detectar extrapolação por limites individuais, categorias desconhecidas, distância ao suporte e Mahalanobis regularizada quando a amostra suportar. Uma distância baixa não garante validade. Para tarefas fora do domínio, use fallback conservador e informe incerteza.
- Skill/middleware devem usar o motor matemático local; medir seu próprio overhead. Não carregar o protocolo científico inteiro em toda sessão do agente. Manter `CLAUDE.md` e `SKILL.md` operacionais curtos, com referências sob demanda. Não habilitar recomendações agressivas por padrão sem modelo validado.
- Transferência para Codex/outros agentes somente se ambiente e orçamento permitirem; verificar capacidades reais, sem presumir equivalência dos parâmetros. Codex estava ausente no ambiente reportado (L07).

## 18. Controle de orçamento e viabilidade econômica

O relatório estima 356,9 M tokens processados para 64 corridas recalibradas, cerca de 5,58 M por corrida; são estimativas simuladas, não observações. O volume extrapolado para a campanha inteira pode ultrapassar 1,2 bilhão de tokens processados se as demais corridas tiverem consumo semelhante. Não apresente essa extrapolação como previsão validada, custo de API ou consumo da assinatura.

Recalcule o custo com dados reais por tipo de workload, componentes de cache e cenário. Prefira reduzir a unidade de trabalho ou usar checkpoints legítimos quando cientificamente adequado, em vez de aumentar a campanha sem informação. Estime custo por fase e incerteza, consumo de desenvolvimento, validação, falhas, adaptação e manutenção. Calcule o ponto de equilíbrio em unidades comparáveis:

$$N^*=\frac{C_{investimento}}{C_{baseline,tarefa}-C_{otimizado,tarefa}}$$

somente se a economia líquida for positiva e a qualidade comparável. Faça separadamente para tokens processados e custo equivalente. Não confunda ensaio com tarefa.

O executor deve bloquear novos experimentos ao atingir orçamento, limite de utilização, erro de telemetria, falha de isolamento ou mudança inesperada de versão. Distinga teto efetivamente imposto antes/durante requisição de teto observado entre tarefas. Se não houver controle rígido, utilize estimativa conservadora de próxima execução e reserva de segurança, expondo risco de ultrapassagem; não prometa limite que não consegue garantir. Registre livro-razão append-only, retomadas e custo parcial. Não tente contornar rate limits.

## 19. Literatura, artigo e entregáveis automáticos

A revisão existente é narrativa, não PRISMA; o relatório registra 28 fontes, 26 com metadados verificados, 20 com fichas de leitura e 18 preprints. Não apresente a lacuna como confirmada. Reforce cinco eixos: planejamento robusto com arranjo combinado, respostas duais/multivariadas, otimização sob incerteza dos modelos, delineamento sequencial, eficiência e generalização de agentes. Atualize a busca e o ledger com fontes verificadas; não invente dados bibliográficos, textos completos ou acessos institucionais. Scopus e Web of Science estavam pendentes; se não disponíveis, declarar a limitação. Distinguir revisão de metadados de leitura efetiva e preprint de trabalho revisado por pares.

Referências iniciais para conferência individual (não inserir na bibliografia definitiva sem verificação): Vining e Myers, abordagem dual de Taguchi e RSM; Response Surface Methods and the Use of Noise Variables; Miró-Quesada/Del Castillo/Peterson, otimização robusta probabilística; NIST Engineering Statistics Handbook; Penn State STAT 503, Robust Parameter Designs; literatura de calibração/seleção de modelos, não inferioridade e delineamento sequencial; estudos de eficiência e compactação de coding agents. Não apresentar a convexidade da variância linear em ruídos como descoberta inédita do projeto.

Direcionar inicialmente para Computers & Industrial Engineering e Expert Systems with Applications, reconfirmando escopo e exigências oficiais antes da submissão. A estrutura do artigo deve distinguir fundamentação conhecida, contribuição proposta, simulação metodológica, piloto empírico e validação confirmatória. Não gerar manuscrito de resultados completos se faltar evidência. Gere o texto em EN/PT e LaTeX, atualizando formatos existentes quando viável; mantenha campos autorais e declarações para revisão humana.

### Tabelas e gráficos a gerar localmente

| Produto | Conteúdo |
|---|---|
| T01 / F01 | Rastreabilidade do piloto: estados, tentativas, versões e comparações completas |
| T02 / F02 | Componentes de tokens/cache, custo equivalente e produtividade por workload |
| T03 / F03 | Qreq, Qcase, prontidão, casos críticos e retenção |
| T04 / F04 | Fatores, parametrização dos ruídos, distribuições e DOE revisado |
| T05 / F05 | Diagnóstico de delineamento, replicações e variância de predição |
| T06 / F06 | Modelos, coeficientes, diagnóstico e predição fora do projeto |
| T07 / F07 | Média/variância na escala original, decomposição residual e por ruído |
| T08 / F08 | Hessianas/autovalores, sensibilidades e covariâncias estimáveis |
| T09 / F09 | Simulação L20: falsa viabilidade, abstinência, cobertura e arrependimento |
| T10 / F10 | Fronteiras de Pareto, restrições e configurações executáveis |
| T11 / F11 | Compactação e concisão, resultados reais quando existirem |
| T12 / F12 | Confirmação, não inferioridade e intervalos de economia |
| T13 / F13 | Generalização Static por projeto, baseline e heurística |
| T14 / F14 | Adaptive prospectivo, drift, versões e custo de recalibração |
| T15 / F15 | Orçamento, economia líquida e ponto de equilíbrio |

Gere somente produtos sustentados por dados; quando indisponíveis, registre a razão e deixe a figura/tabela pendente. Use gráficos com unidades, escalas e intervalos apropriados, legendas EN e exportação vetorial/raster conforme padrão editorial. Separe fisicamente `simulation/` e `empirical/`. Toda tabela, gráfico e frase numérica do artigo deve apontar para dataset, versão, script e análise correspondentes. Não misture gráficos ilustrativos com resultados. Atualize dashboard e manuscrito por comandos reproduzíveis sem novas chamadas ao agente.

## 20. Gates de execução e critérios de aceitação

### Gate G0 — Auditoria do estado atual (local)

- [ ] Inventário do repositório, reconciliação dos pilotos e orçamento atualizado.
- [ ] Testes existentes executados, diferenças e limitações documentadas.
- [ ] Snapshots/versões do avaliador preservados e reavaliados quando disponíveis.

### Gate G1 — Correções implementadas e testadas (local)

- [ ] Telemetria reconciliada e custo equivalente versionado.
- [ ] Qreq/Qcase/sucesso crítico separados e modelo probabilístico respeitando suporte.
- [ ] Média, variância total, covariância e Hessianas revisadas, incluindo ln(Y1).
- [ ] Domínio discreto/contínuo corretamente aplicado; ausência de solução tratada.
- [ ] Novas simulações realistas e comparação de procedimentos L20, com denominadores e cobertura.
- [ ] Isolamento e testes negativos verificados; orçamento e recuperação testados com fixtures.
- [ ] Relatório dos testes do framework, sem mascarar falhas.

### Gate G2 — Liberação do minipiloto (depende do usuário)

- [ ] Matriz e critérios do minipiloto, estimativa de consumo, saldo e risco de ultrapassagem.
- [ ] Autorização escrita explícita para os blocos a executar.
- [ ] Intervenções executáveis e plano de telemetria/isolamento aprovado.

### Gate G3 — Liberação do DOE (depende do usuário)

- [ ] Minipiloto informa replicações e níveis; condição de compactação ativa ou redesenho documentado.
- [ ] DOE revisado com estimabilidade, precisão e estratégia sequencial.
- [ ] Respostas informativas, protocolo, hipóteses, margem, distribuição de ruídos, regras de análise e orçamento registrados antes da fase confirmatória.
- [ ] Nova autorização escrita.

### Gate G4 — Candidato e Static

- [ ] Modelos passam na portaria para finalidade de otimização ou limitações explicitadas.
- [ ] Controle de risco e Pareto calculados na escala e domínio corretos.
- [ ] Corridas de confirmação internas autorizadas e avaliadas.
- [ ] Static congelado com manifesto e critérios; holdout intocado até o congelamento.

### Gate G5 — Validação, Adaptive e artigo

- [ ] Validação externa autorizada, executada com modelo fixo, sem vazamento.
- [ ] Adaptive prospectivo avaliado separadamente, se autorizado.
- [ ] Manuscrito e gráficos reproduzidos a partir de dados reais, conclusões limitadas à evidência.
- [ ] Auditoria matemática, estatística, bibliográfica e de rastreabilidade; pendências humanas registradas.

Gate local aprovado não equivale a autorização de orçamento. Não marque G2–G5 como concluídos enquanto os experimentos correspondentes não tiverem ocorrido. Se houver bloqueio, preserve artefatos e prossiga apenas com trabalho local que não dependa daquele gate.

## 21. Arquivos de controle e saída desta revisão

Reutilize o layout existente. Crie ou atualize, preferencialmente em `reports/protocol_v1_1/`:

```text
reports/protocol_v1_1/
  audit_baseline.md
  correction_matrix.csv
  telemetry_audit.md
  quality_evaluator_audit.md
  mathematical_audit.md
  noise_scenarios.json
  design_review.md
  simulation_protocol_v1_1.md
  simulation_recovery_v1_1.csv
  risk_validation_report.md
  isolation_report.md
  minipilot_proposal.md
  budget_projection.csv
  gate_status.json
  protocol_v1_1_draft.md
  next_actions.md
```

Em `correction_matrix.csv`, use: `id,priority,source,problem,change,affected_files,test_evidence,status,blocker,next_action`. Inclua L20, L06, L21, L14, L13, L10, L05, L02, L16, L18 e L07, conforme pertinência. Atualize `DECISIONS.md`, `PROGRESS.md`, registro de limitações e estado do projeto. O protocolo é rascunho até aprovação das decisões confirmatórias; congele com hash e data quando autorizado.

## 22. Ordem imediata de trabalho

1. Inspecione repositório, leia relatório e compare o estado real com a seção 2.
2. Execute testes e auditoria local dos dados, avaliador, telemetria e isolamento.
3. Implemente correções de respostas, momentos, convexidade, qualidade probabilística e domínio executável.
4. Refaça a simulação L20, compare métodos e produza relatórios automáticos.
5. Revise DOE, ruídos e protocolo de minipiloto usando apenas evidência disponível.
6. Atualize documentação, testes, tabelas e manuscrito, sem inventar resultados.
7. Apresente um relatório final desta fase local contendo mudanças reais, testes executados, resultados simulados claramente rotulados, limitações ainda abertas, impacto sobre a metodologia, status de gates e orçamento proposto por bloco.
8. **Pare antes de novas chamadas experimentais.** Aguarde autorização explícita do usuário para os blocos do minipiloto. Não execute automaticamente a campanha de 64 corridas nem acesse resultados do holdout para ajustar o modelo.

### Critério final

Esta revisão é bem-sucedida quando a sequência matemática e estatística é consistente, os testes locais demonstram as propriedades sob suas hipóteses, os resultados são rastreáveis e o próximo experimento é justificável. Não é necessário obter resultados positivos para considerar a revisão útil. O objetivo é produzir uma política que economize tokens e reduza variabilidade sem sacrificar qualidade, com evidência científica suficiente, não forçar uma conclusão desejada.

**Comece pela auditoria G0. Implemente os itens locais de G1. Ao final, informe exatamente o que foi corrigido, o que foi testado, o que permanece pendente e quais decisões exigem autorização.**
