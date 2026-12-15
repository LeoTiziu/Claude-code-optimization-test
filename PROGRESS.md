# Progresso

## 2026-12-14 — sessão 1

Nenhum ensaio com IA executado. Todos os números abaixo vêm de testes de software ou de dados sintéticos.

**FASE 01 (ambiente): concluída.** `scripts/inspect_env.py` → `reports/environment/environment_report.json`; `capabilities_report.md`; `limitations_register.md` (L01–L12); `requirements.lock`.

**FASE 02 (estrutura/protocolo): parcial.** README, CLAUDE.md, AGENTS.md, DECISIONS.md (D01–D10), `config/*.yaml`, `research/protocol/protocol_v0.md` (rascunho), arquivos de estado.

**FASE 03–05 (benchmarks): grupo A completo, grupo B pendente (D07).**

| Projeto | Linguagem | Testes | Críticos | Referência Q | Starter Q |
|---|---|---|---|---|---|
| StockManager | TypeScript | 42 | 8 | 100 | 0 |
| ScheduleManager | TypeScript | 38 | 9 | 100 | 0 |
| DataAnalyzer | Python | 42 | 9 | 100 | 0 |
| RouteOptimizer | Python | 35 | 8 | 100 | 0 |

Cada um com 10 tarefas (implementação, mudança de requisito, refatoração, correção) e regras reveladas ao longo das tarefas (D05). Manifesto SHA-256 dos testes estável entre CRLF/LF.

**FASE 06–08 (telemetria/executor/compactação): implementado em dry-run.** Transcript deduplicado por `requestId` (campos confirmados localmente), parser OTLP, reconciliação, hook (limite de chamadas, caminhos protegidos, PreCompact/PostCompact), cadeia `--session-id`/`--resume`, orçamento com autorização explícita, SQLite, avaliador independente.

**FASE 09–12 (motor matemático, delineamento, otimização): implementado e validado com dados sintéticos.** Monte Carlo × fórmulas de média/variância, Hessianas analíticas × numéricas, PSD de 2ΔΣΔᵀ, ponto estacionário analítico, ε-restrito, NSGA-II × desirability, não inferioridade por cluster. CAD Fase 2 gerado (64 corridas, critério Ds, 28 g.l. de erro puro) e plano do piloto (8 ensaios).

Bugs encontrados e corrigidos durante a sessão: critério Ds devolvia +∞ para delineamento singular; hashes dependiam de CRLF/LF; truncamento do `--help` escondia flags; mensagem de erro da CLI quebrava fora do repositório.

**CLI**: `doctor`, `inspect`, `plan`, `validate`, `evaluate`, `experiment` (dry-run), `resume`, `recommend` (Safe sem modelo), `report`; `analyze/optimize/freeze/adapt/run` recusam com código 2 até haver dados reais.

**Skill**: `skills/morsm-ai/SKILL.md` + `references/modes.md`.

Testes do framework: 68 passed (pytest, exit 0). Validação de benchmarks: exit 0.

## 2026-12-14 — sessão 2 (pacote de prompts experimentais v1.0)

Entrada do usuário: pasta `MORSM-AI_prompts_experimentais/` (8 prompts, schema de resultados, regra de execução). Verificação: seções genéricas idênticas nos 8; 216 ensaios previstos; as 4 divergências com a sessão 1 (interface, regras, 40 casos, schema) levaram à **substituição** dos benchmarks (D11). Nenhum ensaio com IA executado.

- **Benchmarks 8/8** em CLI JSON (TS: P01, P02, P05, P06, P07; Python: P03, P04, P08). 40 casos de aceitação cada (5 por requisito), críticos marcados (4–5), 4 grupos de retenção R01–R04 (2 verificações cada), 3–5 mutantes por projeto, todos detectados. Total: 320 casos, 35 críticos, 33 mutantes.
- **Avaliador único** (morsm/evaluate.py): casos como passos sobre o mesmo `--data`; build em cópia limpa (TS: toolchain fixado); estágio por caso (D12); prontidão = build + fumaça; documentação executável.
- **Achados da validação:** nulo × nulo no desempate da referência P06 (bug corrigido); CSV de uma coluna não distingue campo vazio de linha em branco (esclarecido); contagens erradas nos meus casos (corrigidas antes do congelamento); caso com duas falhas simultâneas removido (D18).
- **Contratos públicos** (seções 2–3 dos prompts, literais) + esclarecimentos congelados; `tasks.json` com T01–T10.
- **Pacotes de contexto** X1/Z1/Z2 (único, determinístico, Z1 independente de Z2, sem vazamento de operações).
- **Executor v2:** mensagens por tarefa, `--max-turns`, snapshot por tarefa, avaliação por estágio, `result.json` validado (schema + consistência), `experiments.csv`, artefatos por ensaio, modo fixture.
- **Retomada automática:** regra em CLAUDE.md e rotina de sessão (CronCreate, hora cheia + 17 min). A rotina só vive enquanto a sessão do VS Code estiver aberta.

Testes do framework: 89 passed (pytest, exit 0). Validação dos 8 benchmarks: exit 0.
**Adições do fim da sessão 2:** importação no SQLite + exportação CSV/JSON/XLSX + dicionário de dados (`morsm.dbimport`); monitor de compactação com aderência e economia líquida por limite de contabilização (`morsm.compaction`); extensão de contexto longo T11–T15 (`morsm.long_context`); tabelas T01–T04 e figuras F01–F04 (`scripts/make_static_artifacts.py`); proposta do piloto (`reports/pilot_proposal.md`).
**Achado metodológico (D19):** o CAD escolhido por Ds previa 6–16× pior no centro da região de X; a regra de seleção foi trocada e o D-ótimo passou a ser o delineamento da Fase 2 (Ds equivalente, variância de predição no centro 12,2 em vez de 75,8). 95 testes passando.
**Retomada automática (rodada 1):** `morsm report --export` (importação no SQLite + CSV/JSON/XLSX + dicionário) e `morsm.adapters` (interface Claude Code/Codex; Codex sem flags presumidas). 97 testes passando; validação dos 8 benchmarks exit 0.

**Retomada automática (rodada 2):** cenário de contexto longo no executor (T11–T15 após T10, fora do denominador de produtividade; snapshot final avaliado e regressões vs T10 registradas em notes e build.json); F02 com conector em cotovelo. 98 testes passando; validação dos 8 benchmarks exit 0.

**Rodada 3:** dashboard Streamlit (11 páginas da seção 40, estado declarado por página, simulado só com opção explícita e rotulado; renderização testada com AppTest). 103 testes passando; validação dos 8 benchmarks exit 0.

**Rodada 4:** esqueleto do manuscrito EN/PT (27 seções da seção 45; fragmento de métodos gerado de config, validação e delineamento; resultados, abstract e declarações pendentes; nenhuma referência criada). 104 testes passando; validação dos 8 benchmarks exit 0.

**Rodada 5:** revisão bibliográfica iniciada com verificação no Crossref: Box & Wilson (1951), Derringer & Suich (1980), Deb et al. (2002), Myers, Kim & Griffiths (1997) e página do NIST/SEMATECH verificados; Vining & Myers e livro RSM pendentes (HTTP 429); Montgomery DAE não localizado com o autor correto. Ledger, log de buscas e .bib só com verificados; teste exige que toda entrada da .bib esteja verificada no ledger. 104 testes; validação exit 0.

**Rodada 6:** Vining & Myers (1990) verificado; livros RSM e DAE seguem sem registro no Crossref (só resenhas). Literatura de LLM com metadados arXiv verificados: LLMLingua, LLMLingua-2, CAPO, The Complexity Trap (revisão por pares não confirmada; comentários dos autores registrados); "More with Less" ambíguo (2 candidatos, fora da .bib). 104 testes; validação exit 0.

**Rodada 7:** LLMLingua verificado como publicado (EMNLP 2023, ACL Anthology). Novas fontes com metadados arXiv: eficiência de coding agents (AGENTS.md, TokenEconomizer, Pairing Matters), compactação (Context Compaction Theory, CompAct-Bench, FOCUS), diretrizes ESE com LLM (Wagner et al.; Baltes et al.) e benchmarks (SWE-bench Live, SWE Context Bench). Busca por DOE aplicado a LLMs sem resultados (registrada). Ledger 24 (22 verificadas), .bib 16. 104 testes; validação exit 0.

**Rodada 8:** Baltes et al. verificado como publicado (Empirical Software Engineering 32(2), DOI 10.1007/s10664-026-10922-3; número do artigo não verificado); SWE-bench original (arXiv 2310.06770, preprint); DOE/RSM aplicados a LLMs: Mao & Du (RSM e delineamento ótimo para mistura de dados), Ying, Vazquez & Xu (ordem de adição em prompts), Vazquez et al. (LLMs construindo fatoriais). Ledger 28 (26 verificadas), .bib 19, 27 buscas. Erro de quebra de linha no ledger repetido e corrigido (o teste o detectou). 104 testes; validação exit 0.

**Rodada 9:** fichas de leitura de 8 fontes prioritárias (TokenEconomizer, AGENTS.md, Complexity Trap, Context Compaction Theory, CompAct-Bench, Mao & Du, Ying et al., Baltes et al.). Ollama usado só para recuperação (bge-m3; 980 trechos indexados), conforme decisão do usuário de 2026-09-25 sobre modelos locais; trechos redigidos pelo Claude e 21/21 conferidos literalmente na página do PDF por `scripts/verify_fichas.py`. PDFs fora do git. 106 testes; validação exit 0.

**Rodada 10:** rascunho da lacuna de pesquisa (`research/literature/research_gap.md`) restrito às 8 fichas; descreve o que as fontes fazem e o que não aparece nelas, sem afirmar ineditismo; pergunta de lacuna provisória; contraste com TokenEconomizer marcado como não conferido na seção de método. Teste garante que só fontes com ficha são citadas e que cada página citada pertence à ficha. 107 testes; validação exit 0.

**Rodada 11:** seção de método do TokenEconomizer lida pela busca local: 5 configurações agente–modelo, 277 tarefas SWE-Bench, três seeds com desvio-padrão (só não determinismo do agente), esforço de raciocínio tratado como método, custo efetivo com sobrecarga do controlador. Ficha ampliada (26 trechos conferidos) e lacuna v0 atualizada (contraste agora apoiado em páginas). 107 testes; validação exit 0.

**Rodada 12:** apêndices C e F do TokenEconomizer: configuração fixada em execuções de desenvolvimento nos mesmos seis repositórios avaliados; parâmetros como ajustes manuais na fronteira custo–qualidade; compactação em pontos aprendidos citada como extensão (fator C1 do MORSM-AI). Ficha com 29 trechos conferidos; lacuna v0 ganhou o ponto da seleção de configuração com validação externa reservada. 107 testes; validação exit 0.

**Rodada 13:** fichas de mais 12 fontes (20 no total, todos os trechos conferidos na página); `literature_database.xlsx`, `literature_clusters.csv` e `literature_review.md` (narrativa, 6 eixos) gerados de ledger e fichas; .bib com 25 entradas verificadas. Defeitos corrigidos: linha do ledger com vírgulas sem aspas (Pairing Matters) e duas linhas coladas no log de buscas; novo teste exige CSV bem formado. 110 testes; validação exit 0.

**Rodada 14:** versões em inglês da revisão e da lacuna (traduções fiéis, mesmas citações e páginas); lacuna atualizada para as 20 fichas (CAPO acrescentado como contraste); manuscrito EN/PT com seções Revisão da literatura e Lacuna geradas automaticamente (conversor Markdown→LaTeX, \\cite só de chaves da .bib; Vazquez et al. incluído na .bib por ser citado). Todos os itens locais executáveis sem o usuário estão concluídos. 113 testes; validação exit 0.

## 2026-12-15 — piloto, 1 ensaio autorizado
Docker iniciado (29.9.3; não usado neste ensaio). PILOT-01 (P03 DataAnalyzer, candidata de baixo consumo, X1=2000, X2=12, Z1=25000, Z2=25%) executado no host como calibração: status completed, 10/10 tarefas, Q=100, retenção 100, 40/40 casos, críticos 5/5, Y1=4.150.140 tokens (31 requisições; leitura de cache 3.960.684; sem cache 189.456), 256 s, sem compactação. Sondas: --max-turns aceito sem erro, mas T01 registrou num_turns=13 com limite 12 (imposição a esclarecer, L14); 1a requisição criou 112.750 tokens de cache contra ~27 mil estimados do pacote (resto: prompt do sistema, ferramentas e possivelmente configuração global do usuário; L05/L13 não resolvidas sem ensaio de referência). Defeito L17: tokens por tarefa inconsistentes.

**Piloto, rodada 2 (2026-12-15):** PILOT-05 e PILOT-REF interrompidos pelo limite de 5 horas da assinatura Pro (texto da CLI: "You've hit your 5-hour limit · resets 12:30am (America/Sao_Paulo)"), na 1a tarefa; não são falha do agente nem dado válido. Reclassificados como blocked (D20); o executor passou a detectar o limite, parar a campanha e permitir repetição com novo run_id (`--rerun-blocked`). Tokens já consumidos no orçamento: 4.486.896; ensaios válidos: 1 (PILOT-01); vagas restantes na autorização: 2. Nenhuma repetição feita automaticamente. 115 testes; validação exit 0.

**Piloto, 3 ensaios válidos (P03, ruído Z no centro, n = 1 por configuração, sem inferência):** PILOT-01 (X1=2000, X2=12): 4.150.140 tokens, 10/10, Q=100. PILOT-05-R1 (convencional, só pacote Z): 4.400.399 tokens, 0/10, Q=87,5 (F01 reprovado: agente devolveu colunas como contagem; esclarecimento ambíguo; fumaça usa caso funcional e zerou a prontidão em todas as etapas). PILOT-REF-R1 (sem pacote): 4.175.621 tokens, 10/10, Q=100. Cache criado na 1a requisição: 16.217 (sem pacote) / 58.011 (Z) / 112.750 (X1+Z): o CLAUDE.md entra no contexto (L13), mas a estimativa chars/4 subestima e a diferença X1+Z vs Z não é explicada só por X1. Retenção 100 nos três; sem compactação. Propostas pendentes de decisão: esclarecer 'colunas' e trocar a fumaça por verificação de envelope (D21).

**Avaliador v2 (D21):** esclarecimentos com tipos explícitos (P03 colunas = lista; contagens em P03, P04, P08; regra de plurais); fumaça só de envelope; tolerância ONE_OF para colunas no P03 (contrato v1.0 ambíguo). Reavaliação local dos 3 ensaios (v1 preservado): PILOT-01 10/10 Q=100; PILOT-05-R1 0→10/10, Q 87,5→100, prontidão 0→1; PILOT-REF-R1 10/10 Q=100. Benchmarks revalidados (8/8, mutantes detectados). 116 testes; validação exit 0.

**Piloto, lote 3 (2026-12-15):** 5 de 6 ensaios concluídos (PILOT-02, 03, 04, 06, 08), todos 10/10 e Q=100; PILOT-07 (P02, baixo consumo) parou na T01 por error_max_turns (limite X2 imposto pela CLI) e o executor encerrou o ensaio (L19). Tokens (n = 1 por configuração): P01 7,14 M conv. / 6,37 M baixo; P02 10,01 M conv.; P03 4,40 / 4,15 M; P04 6,08 / 5,28 M. Teto por ensaio de 6 M excedido em 4 ensaios (só alerta, L18). Consumo total do piloto: 49.381.621 de 50 M autorizados. Contexto na 1a requisição ~57–61 mil tokens nos ensaios com pacote, exceto PILOT-01 (112.750, o primeiro da sessão): a diferença atribuída antes ao X1 não se repete. Teto de qualidade: todos os concluídos em Q=100.

**Executor, D22 (2026-12-15):** L19 resolvido: `error_max_turns` marca a tarefa como truncada e o ensaio segue até T10 (outros erros da CLI ainda encerram o ensaio). L18 mitigado: o teto por ensaio é conferido depois de cada tarefa pelo Y1 acumulado no transcript; ao atingi-lo, o ensaio para como `partial` com alerta no livro-razão; a autorização aceita teto por projeto (`max_tokens_per_trial_by_project`). Dois testes novos com CLI simulada (sem IA). Nenhum ensaio novo executado; resultados anteriores inalterados.

**D23 (2026-12-15), níveis recalibrados e teste da otimização com dados simulados:** X1 1000/2000/3000 e Z1 5000/15000/25000 tokens estimados; CAD codificado inalterado (só unidades naturais); plano do piloto congelado com os níveis executados; T02–T04 e F04 regenerados. Custo previsto da campanha de 64 corridas: 418,6 → 356,9 M tokens (extrapolação de n = 1). Monte Carlo (500 réplicas, CV 5 % e 10 %): o ótimo verdadeiro (X1 = 1000, X2 ≈ 14,7 turnos) é aproximado com arrependimento mediano de 1,7–2,8 % entre as escolhas viáveis, mas o ótimo estimado viola a restrição de qualidade verdadeira em 58–76 % das réplicas (o otimizador escolhe a fronteira mais otimista; margem de incerteza e modelos reduzidos ajudam pouco) e interações bloco × fator omitidas enviesam x1:x2 e x1:z1 em ~0,07 M tokens. Analisador estatístico na 1a réplica: APTO COM RESSALVAS para otimização (Y1: 0 erros, 2 avisos — Box–Cox sugere log, sem confirmação; Q: 0 erros, 1 aviso), exit 0.

**D24 (2026-12-15), modelo de Y1 em ln com bloco × X2:** especificação centralizada em `plan.analysis_spec` (23 parâmetros; CAD inalterado estima o modelo: posto 23, 41 g.l. residuais, VIF máx. 2,03). Simulação refeita com os dois modelos de Y1 lado a lado (500 réplicas, CV 5 % e 10 %): ajuste sem ruído R² 0,987 → 0,9997; R² de predição de Y1 0,939 → 0,967 (CV 5 %) e 0,850 → 0,873 (CV 10 %); arrependimento mediano 2,3 → 1,6 % (plug-in, CV 5 %); viabilidade da qualidade inalterada (L20 continua aberto: depende do modelo de Q). Analisador em ln(Y1) com bloco × X2: APTO COM RESSALVAS para otimização, 0 erros, 2 avisos (resíduo estudentizado > 2,5 sem significância de Bonferroni; sem confirmação), exit 0; o aviso de transformação desapareceu; modelo completo R² de predição 0,969 > reduzido 0,962.

**D25 (2026-12-15), restrição esférica avaliada:** x'x <= rho^2 implementada como opção e testada (rho 1,0/1,1/1,2; 500 réplicas): viabilidade verdadeira do ótimo estimado 23–37 %, igual à região quadrada; rho = 1 exclui o ótimo verdadeiro. Não adotada (não corrige L20, que é otimismo na fronteira da restrição de qualidade ao longo de x2). Seção nova em `reports/simulation/optimization_recovery.md`.

**D26 (2026-12-15), elipse de confiança de Bonferroni 95 % na otimização:** pior caso de Q (inferior) e Y1 (superior) no elipsoide dos coeficientes, 97,5 % por resposta; k = 6,38 (Q) e 6,80 (ln Y1). Em 500 réplicas por CV, 99 % sem ponto viável; quando há (1 %), viável na verdade (P = 0,981) e 5,6 % mais caro. Viável só com ~704 corridas (11 réplicas do CAD). Correção no relatório: a viabilidade passou a declarar a fração de réplicas com ponto viável estimado em todas as variantes.

**Protocolo v1.1, fase local G0/G1 (2026-12-15; D27–D31):** auditoria de linha de base, correções matemáticas e estatísticas e nova simulação da L20, sem chamadas à IA (`reports/protocol_v1_1/`). Orçamento reconciliado: 49.381.621 tokens em 11 tentativas, saldo 618.379 de 50 M. Pares completos (P01, P03, P04): 17.619.885 → 15.797.405 tokens, economia agregada de 10,34 % em Y1 mas só 0,30 % em custo equivalente de API (5 min), descritiva (n = 1, X1 e X2 mudaram juntos, P02 incompleto). Todos os snapshots concluídos reavaliados com o avaliador v2 (v1 preservado): 8/8 com sucesso, modelo de sucesso `not_estimable` (L23). Novos módulos `costs` (custo equivalente com preço oficial congelado, regimes de cache 5 min/1 h), `quality` (Q_req, Q_case, cobertura, WS-v1, Clopper–Pearson, logística com estimabilidade), `moments` (retransformação lognormal, V_T,total em três parcelas, perfis de ruído), `simv11` (verdades S1–S6, domínio executável de 78 candidatos); migração versionada do SQLite (`token_metrics`, `quality_v11`). Auditoria: D24 otimizava só σ_Z (≈ 10 % de V_T,total na verdade S1); erro puro real do CAD = 3 g.l. com bloco na identidade (L22). Simulação (500 réplicas × 6 cenários × 2 CV, protocolo registrado antes): plug-in com 47–75 % de soluções falsas; só confirmação independente ou abstenção atendem os critérios; L20 "mitigada em simulação ao custo de alta abstenção; validação empírica pendente". S0 reexecutado idêntico ao arquivo. Isolamento: daemon Docker ativo, mas gate não aprovado (L06). Testes: 149 passed (exit 0); benchmarks 8/8 PASS (exit 0).

**Protocolo v1.1, segunda etapa local (2026-12-15; D32–D36):** portaria de modelos (`morsm/portaria.py`; piloto real `insufficient_evidence`; réplica simulada: ln T apta à otimização para projetos conhecidos e inapta para projeto inédito); workload de manutenção M1 em P03 e P04 (23 casos ocultos cada, regressão W1 por etapa, mutantes 5/5, todas as etapas não triviais; integrado ao executor e testado em modo fixture); Docker escolhido pelo usuário e isolamento implementado (montagem mínima, ambiente explícito, raiz somente leitura; testes negativos sem IA aprovados com controle positivo); avaliador com E/S UTF-8 fixada (o resultado dependia do terminal; reavaliações v2 idênticas). Novas limitações L24 (lacuna de cobertura W1 no P04) e L25 (resolvida). Pendente **[usuário]**: credencial do agente no contêiner e construção da imagem.
