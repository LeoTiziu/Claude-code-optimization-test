# Próximas ações (ordem de execução)

Regra de retomada automática: ver CLAUDE.md. Itens marcados **[usuário]** dependem de decisão ou autorização humana; os demais são locais e podem avançar sozinhos.

## Feito (sessão 2, 2026-12-14)
Pacote de prompts v1.0 integrado: 8 benchmarks CLI (320 casos, 35 críticos, 33 mutantes, retenção R01–R04), contratos públicos + esclarecimentos, tarefas T01–T10, pacotes de contexto X1/Z1/Z2, executor v2 com snapshot por tarefa e avaliação por estágio, resultados no schema do pacote, experiments.csv, modo fixture. 89 testes passando.

## Bloqueadores do piloto
1. **[usuário]** Isolamento real (L06): iniciar o Docker (e decidir a imagem/credenciais) ou criar usuário do Windows dedicado. Hoje só há workspace fora do repositório + negação de leitura + hook.
2. **[usuário]** Autorização única do orçamento do piloto: copiar `config/authorizations/pilot.example.json` para `pilot.json`, ajustar os tetos e trocar `authorized` para `true`.

## Locais pendentes (podem avançar sozinhos)
3. Importar `results/**/result.json` no SQLite (`morsm.db`) e exportar CSV/XLSX/JSON; dicionário de dados.
4. Monitor de compactação: consolidar eventos PreCompact/PostCompact (hook) e `claude_code.compaction` (OTel) em `compactions`; workload de contexto longo legítimo (extensão de manutenção dos benchmarks).
5. Tabelas automáticas (benchmarks, fatores, ruídos, níveis, matriz CAD) em CSV/XLSX/LaTeX/Markdown com versão dos dados e do script; figuras F01–F04 (arquitetura, fluxo, benchmarks, delineamento) em PDF/SVG/PNG 300 dpi.
6. Dashboard (instalar streamlit/plotly no venv; páginas com estados "dados pendentes").
7. Adaptador Codex como interface sem execução (L07); skill: medir o consumo da própria skill no piloto.
8. Revisão bibliográfica verificável (seção 44): buscar, verificar cada referência (DOI/URL) e registrar buscas; nada sem verificação.
9. Esqueleto do manuscrito (LaTeX, EN e PT) com campos pendentes de autoria/financiamento/IA; geração automática de fragmentos só com dados reais.
10. Protocolo v1 (congelar após o piloto): níveis, X2 (`--max-turns`), mecanismo de contexto (L13), definição de retrabalho (Y5), pesos, margem de não inferioridade.

## Depois do piloto
11. Recalibrar níveis; revisar o CAD (`morsm plan`); congelar protocolo, testes e critérios; apresentar orçamento da campanha de modelagem e pedir autorização.
12. Campanha de modelagem (64 ensaios) → RSM convencional e robusta → convexidade → otimização → FREEZE MODEL (Static) → validação externa no grupo B (96) → Adaptive (48).