# Próximas ações (ordem de execução)

Regra de retomada automática: ver CLAUDE.md. Itens marcados **[usuário]** dependem de decisão ou autorização humana; os demais são locais e podem avançar sozinhos.

## Protocolo v1.1 (2026-12-15)
Fase local G0/G1 feita (D27–D31; `reports/protocol_v1_1/`). Pendências locais em `reports/protocol_v1_1/next_actions.md` (portaria de modelos, extensões de manutenção de 2 benchmarks A, revisão do DOE na região inteira, texto de métodos do manuscrito, testes negativos de isolamento).
- Feito (D32–D36): portaria de modelos, workload de manutenção M1 (P03, P04), isolamento Docker com testes negativos, avaliador UTF-8.
- **[usuário]** Isolamento (L06): Docker escolhido (D32); falta declarar a credencial do agente no contêiner e construir a imagem.
- **[usuário]** Autorização por bloco do minipiloto (`reports/protocol_v1_1/minipilot_proposal.md`).
- **[usuário]** L20: aceitar abstenção, ampliar informação perto da fronteira ou rever p_min; congelar WS-v1, Δ, perfil de ruído e regra de escolha.

## Feito (sessão 2, 2026-12-14)
Pacote de prompts v1.0 integrado: 8 benchmarks CLI (320 casos, 35 críticos, 33 mutantes, retenção R01–R04), contratos públicos + esclarecimentos, tarefas T01–T10, pacotes de contexto X1/Z1/Z2, executor v2 com snapshot por tarefa e avaliação por estágio, resultados no schema do pacote, experiments.csv, modo fixture. 89 testes passando.

Proposta do piloto para decisão: `reports/pilot_proposal.md` (sugestão: autorizar primeiro 1 ensaio).

**Piloto (2026-12-15):** 8 ensaios concluídos (todos 10/10, Q=100) e PILOT-07 interrompido por `error_max_turns`; 49,38 M de 50 M tokens usados. Executor corrigido (D22): tarefa truncada no `--max-turns` não encerra mais o ensaio (L19) e o teto por ensaio é aplicado entre tarefas, com teto por projeto opcional (L18).
- **[usuário]** Nova autorização de orçamento (`config/authorizations/pilot.json` ou da próxima fase) com os tetos por ensaio desejados (`max_tokens_per_trial_by_project`, ex. P02 ≈ 10 M observado).
- **[usuário]** Benchmarks mais difíceis ou mais tarefas: todos os ensaios concluídos atingiram Q=100 (teto de qualidade).

**Níveis recalibrados e otimização testada com dados simulados (D23):** X1 1000/2000/3000, Z1 5000/15000/25000; relatório em `reports/simulation/optimization_recovery.md` (`scripts/simulate_optimization.py`). Achados a decidir no protocolo v1 **[usuário]**: o ótimo estimado viola a restrição de qualidade verdadeira na maioria das réplicas (L20: corridas de confirmação + margem) e há viés por interações bloco × fator (L21: resolvido no modelo por D24, ln(Y1) + bloco × X2). Pendente **[usuário]**: margem da restrição de qualidade (L20); a restrição esférica x'x <= rho^2 foi testada e não resolve (D25); a elipse de Bonferroni 95 % (D26) é conservadora demais para 64 corridas (99 % sem ponto viável).

## Bloqueadores do piloto
1. **[usuário]** Isolamento real (L06): iniciar o Docker (e decidir a imagem/credenciais) ou criar usuário do Windows dedicado. Hoje só há workspace fora do repositório + negação de leitura + hook.
2. **[usuário]** Autorização única do orçamento do piloto: copiar `config/authorizations/pilot.example.json` para `pilot.json`, ajustar os tetos e trocar `authorized` para `true`.

## Itens locais (estado em 2026-12-14: todos os itens locais executáveis sem o usuário foram concluídos; o restante depende de decisão, acesso ou dados do piloto)
3. ~~Importar resultados no SQLite~~ **feito** (`morsm.dbimport`, dicionário gerado). Ligado ao CLI: `morsm report --export` (feito).
4. ~~Monitor de compactação e extensão de contexto longo~~ **feito** (`morsm.compaction`, `morsm.long_context`); T11–T15 integradas ao executor (`TrialSpec(long_context=True)`, fora do denominador de Y3, regressão vs T10 registrada) — feito.
5. ~~Tabelas T01–T04 e figuras F01–F04~~ **feitas** (`scripts/make_static_artifacts.py`). F02 com conector em cotovelo (feito). Demais figuras F05–F33 dependem de dados reais.
6. ~~Dashboard~~ **feito** (``dashboard/app.py``, 11 páginas com estado declarado; ``morsm dashboard`` mostra o comando). Páginas analíticas se preenchem quando houver ensaios reais.
7. ~~Adaptador Codex como interface~~ **feito** (`morsm.adapters`; nenhuma flag do Codex presumida, L07). Pendente: medir o consumo da própria skill no piloto.
8. ~~Revisão bibliográfica verificável (seção 44)~~ **entregáveis locais feitos**: ledger (28; 26 verificadas; 20 lidas), `search_log.csv` (29 buscas), 20 fichas com trechos conferidos, `literature_database.xlsx`, `literature_clusters.csv` (7 grupos), `literature_review.md` (narrativa, não PRISMA), `research_gap.md`, `.bib` (25 entradas verificadas). Pendentes que dependem do usuário **[usuário]**: busca em Scopus/WoS (acesso institucional); ISBN/edições dos livros RSM e DAE; textos completos de Box & Wilson, Vining & Myers, Myers et al., Derringer & Suich, Deb et al. (acesso pago) para fichas de conteúdo.
9. ~~Esqueleto do manuscrito~~ **feito**, agora com Revisão da literatura e Lacuna gerados de `research/literature` (EN e PT; `\cite` só de chaves verificadas na `.bib`; teste). Pendente **[usuário]**: compilar o PDF exige instalar uma distribuição LaTeX (pdflatex ausente; instalação global não feita sem autorização). Resultados, abstract e declarações dependem de dados reais e dos autores.
10. **[depois do piloto]** Protocolo v1 (congelar após o piloto): níveis, X2 (`--max-turns`), mecanismo de contexto (L13), definição de retrabalho (Y5), pesos, margem de não inferioridade.

## Depois do piloto
11. Recalibrar níveis; revisar o CAD (`morsm plan`); congelar protocolo, testes e critérios; apresentar orçamento da campanha de modelagem e pedir autorização.
12. Campanha de modelagem (64 ensaios) → RSM convencional e robusta → convexidade → otimização → FREEZE MODEL (Static) → validação externa no grupo B (96) → Adaptive (48).