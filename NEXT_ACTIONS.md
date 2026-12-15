# Próximas ações (ordem de execução)

Regra de retomada automática: ver CLAUDE.md. Itens marcados **[usuário]** dependem de decisão ou autorização humana; os demais são locais e podem avançar sozinhos.

## Feito (sessão 2, 2026-12-14)
Pacote de prompts v1.0 integrado: 8 benchmarks CLI (320 casos, 35 críticos, 33 mutantes, retenção R01–R04), contratos públicos + esclarecimentos, tarefas T01–T10, pacotes de contexto X1/Z1/Z2, executor v2 com snapshot por tarefa e avaliação por estágio, resultados no schema do pacote, experiments.csv, modo fixture. 89 testes passando.

Proposta do piloto para decisão: `reports/pilot_proposal.md` (sugestão: autorizar primeiro 1 ensaio).

## Bloqueadores do piloto
1. **[usuário]** Isolamento real (L06): iniciar o Docker (e decidir a imagem/credenciais) ou criar usuário do Windows dedicado. Hoje só há workspace fora do repositório + negação de leitura + hook.
2. **[usuário]** Autorização única do orçamento do piloto: copiar `config/authorizations/pilot.example.json` para `pilot.json`, ajustar os tetos e trocar `authorized` para `true`.

## Locais pendentes (podem avançar sozinhos)
3. ~~Importar resultados no SQLite~~ **feito** (`morsm.dbimport`, dicionário gerado). Ligado ao CLI: `morsm report --export` (feito).
4. ~~Monitor de compactação e extensão de contexto longo~~ **feito** (`morsm.compaction`, `morsm.long_context`); T11–T15 integradas ao executor (`TrialSpec(long_context=True)`, fora do denominador de Y3, regressão vs T10 registrada) — feito.
5. ~~Tabelas T01–T04 e figuras F01–F04~~ **feitas** (`scripts/make_static_artifacts.py`). F02 com conector em cotovelo (feito). Demais figuras F05–F33 dependem de dados reais.
6. ~~Dashboard~~ **feito** (``dashboard/app.py``, 11 páginas com estado declarado; ``morsm dashboard`` mostra o comando). Páginas analíticas se preenchem quando houver ensaios reais.
7. ~~Adaptador Codex como interface~~ **feito** (`morsm.adapters`; nenhuma flag do Codex presumida, L07). Pendente: medir o consumo da própria skill no piloto.
8. Revisão bibliográfica verificável (seção 44) — **em andamento**: 26 fontes verificadas, 19 na `.bib`; **8 fichas de leitura** com 21 trechos literais conferidos na página do PDF (`research/literature/fichas.md`; busca local bge-m3 via Ollama só para recuperar trechos). Rascunho `research_gap.md` v0 feito (só fontes lidas, cada citação com página conferida por teste, sem alegar ineditismo). Seção de método do TokenEconomizer lida (3 seeds, DP entre seeds, esforço como método, custo com sobrecarga do controlador; 26 trechos conferidos nas fichas). Apêndices C/F do TokenEconomizer lidos (29 trechos conferidos). Próximo: fichas das fontes ainda sem ficha (LLMLingua, LLMLingua-2, CAPO, FOCUS, Pairing Matters, SWE-bench, Wagner et al., Vazquez et al.); fichas das fontes restantes; busca em Scopus/WoS depende de acesso institucional **[usuário]**; livros RSM/DAE (ISBN com o usuário); "More with Less" (2 candidatos).
9. ~~Esqueleto do manuscrito~~ **feito** (`scripts/build_manuscript.py`: `manuscript/{english,portuguese}/main.tex` com 27 seções, métodos gerados das fontes, resultados e abstract pendentes, bibliografia vazia até a revisão verificada). Pendente: compilar PDF (pdflatex ausente) e preencher com dados reais.
10. Protocolo v1 (congelar após o piloto): níveis, X2 (`--max-turns`), mecanismo de contexto (L13), definição de retrabalho (Y5), pesos, margem de não inferioridade.

## Depois do piloto
11. Recalibrar níveis; revisar o CAD (`morsm plan`); congelar protocolo, testes e critérios; apresentar orçamento da campanha de modelagem e pedir autorização.
12. Campanha de modelagem (64 ensaios) → RSM convencional e robusta → convexidade → otimização → FREEZE MODEL (Static) → validação externa no grupo B (96) → Adaptive (48).