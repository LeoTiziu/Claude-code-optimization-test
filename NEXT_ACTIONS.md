# Próximas ações (ordem de execução)

Bloqueadores do piloto em **negrito**.

1. **Pacotes de contexto (X1, Z1, Z2)**: construir corpora legítimos por projeto (notas de revisão de código, changelog, discussões de manutenção) em `experiment/scenarios/corpus/<projeto>/{relevant,irrelevant}`, o montador determinístico por semente e testes que garantam que as instruções essenciais não mudam com Z1/Z2. Injeção via `--append-system-prompt-file` na 1a chamada (snapshot do prompt de sistema mantém nas seguintes).
2. **Isolamento (L06)**: decidir entre Docker (iniciar o daemon; imagem com node 24 + python 3.13 + claude) ou usuário do Windows dedicado. Até lá, só piloto de calibração, declarado como tal.
3. **Decisão do usuário sobre D01** (métrica primária com ou sem leitura de cache).
4. Sondas sem custo relevante a incluir no piloto: aceitação de `--max-turns` (L01), carregamento do `~/.claude/CLAUDE.md` global com `--setting-sources project,local` (L05), formato OTLP (L08), campos do JSON de resultado (L09).
5. Apresentar o orçamento do piloto (8 ensaios × 10 tarefas) e pedir autorização única → criar `config/authorizations/pilot.json`.
6. Após o piloto: recalibrar níveis, revisar o CAD (`morsm plan`), congelar protocolo v1, testes e critérios.
7. Grupo B (holdout): construir os 4 projetos (OrderManager, TaskManager, AccessControl, LogAnalyzer) antes da Fase 3 (D07).
8. Monitor de compactação: consolidar eventos do hook (PreCompact/PostCompact) e do OTel em `compactions`; workload de contexto longo legítimo.
9. Importação dos ensaios no SQLite (`morsm.db`) e exportações CSV/XLSX.
10. Geração de tabelas (script `tabelas_abnt.py`/LaTeX) e figuras F01–F04 (só as que não dependem de dados: arquitetura, fluxograma, benchmarks, delineamento).
11. Revisão bibliográfica verificável (seção 44) com registro de buscas; nenhuma referência sem verificação.
12. Dashboard (instalar streamlit/plotly; L12), adaptador Codex (L07), manuscrito.
