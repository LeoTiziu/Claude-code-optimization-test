# Proposta do piloto (FASE 13) — aguarda autorização do usuário

Nada abaixo foi executado. O executor está em dry-run e recusa chamadas reais sem `config/authorizations/pilot.json` com `"authorized": true`.

## O que o piloto faz
8 ensaios (2 por projeto do grupo A: P01–P04), cada um com as 10 tarefas T01–T10 em sessão contínua (`--session-id` + `--resume`), ou seja **80 chamadas** `claude -p`. Por projeto, uma configuração convencional (M0: sem contexto adicional, sem limite de turnos) e uma candidata de baixo consumo (X1 = 2 000 tokens, X2 = 12 turnos); ruídos no centro (Z1 = 25 000 tokens, Z2 = 25 %), compactação padrão. Ordem aleatória (semente 20261214) em `experiment/design/pilot_plan.json`. Dados de pilotagem **não** são evidência confirmatória.

## O que o piloto precisa responder (sondas)
| Sonda | Pergunta | Como é medida |
|---|---|---|
| L14 | `--max-turns` é aceito e imposto? | código de saída e `num_turns` no JSON da tarefa |
| L13 | o `CLAUDE.md` do workspace entra no contexto? | tokens de cache da 1ª requisição vs. tamanho do pacote |
| L05 | o `~/.claude/CLAUDE.md` global e plugins do usuário entram nos ensaios? | tokens de cache da 1ª requisição de um ensaio sem pacote |
| L09 | quais campos o JSON de resultado traz? | `task_*.json` |
| L08 | formato dos eventos OTel | só se OTel for ligado (opcional) |
| L02 | a compactação nativa ocorre com Z1 = 25 000? | eventos PreCompact/PostCompact |
| L16 | os casos têm falso negativo (código correto reprovado por ambiguidade)? | inspeção dos casos reprovados de cada ensaio |
| — | dispersão entre replicações, consumo por ensaio, tempo | `results/**/result.json` |

## Pré-requisitos que dependem de você
1. **Isolamento real (L06).** Hoje: workspace fora do repositório, negação de leitura de pastas protegidas via `--settings`, hook que bloqueia caminhos protegidos, avaliação só depois do agente. Isso não impede um `Bash` de ler pastas do usuário. Para o piloto de **calibração** (sem validade confirmatória) é aceitável se você aceitar o risco; para a campanha confirmatória exige Docker (daemon hoje parado) ou usuário do Windows dedicado.
2. **Tetos de orçamento** (copie `config/authorizations/pilot.example.json` para `pilot.json`): `max_trials` (proposto 8), `max_total_tokens`, `max_tokens_per_trial`, `max_wall_minutes_per_trial`. **Não há estimativa de consumo por ensaio**: o único dado local é que uma requisição com contexto de ~135 mil tokens já usa ~130 mil de leitura de cache. Sugestão: começar com **1 ensaio** (`max_trials: 1`), ler os números reais e só então liberar os 7 restantes.
3. **Limites da assinatura Pro** não são orçamento fixo de tokens (L03): o piloto pode ser interrompido pelo limite de uso; o executor registra a interrupção e permite retomar.

## Critérios de parada (config/budget.yaml)
Limite de uso atingido; erro sistemático de coleta (ensaio sem tokens); falha do isolamento; mudança inesperada de versão do agente; violação de integridade (hash do starter ou dos casos); consumo acima do teto por ensaio; necessidade de mudança metodológica.

## Saídas
`results/P0x/pilot/PILOT-0k/` com `result.json` (validado), telemetria deduplicada, `tests.csv`, `patch.diff`, `summary.md`; `results/P0x/experiments.csv`; importação no SQLite (`morsm.dbimport`).
