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
