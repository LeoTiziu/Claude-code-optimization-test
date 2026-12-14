# Relatório de capacidades do ambiente

Gerado em 2026-12-14 a partir de `scripts/inspect_env.py` (saída completa em
`environment_report.json`) e da documentação oficial lida na mesma data.
Cada item indica a procedência: **[cmd]** saída de comando local, **[doc]**
documentação oficial (URL), **[obs]** observação de arquivo local.

| Item | Estado | Procedência |
|---|---|---|
| SO | Windows 11 (NT 10.0.26300), PowerShell 5.1 e Git Bash | [cmd] |
| Claude Code | 2.1.332 | [cmd] `claude --version` |
| Autenticação | claude.ai, assinatura **Pro** (sem chave de API) | [cmd] `claude auth status` (só authMethod/subscriptionType lidos) |
| Python | 3.13.15; venv do projeto `.venv` (system-site-packages) | [cmd] |
| Pacotes científicos | numpy 2.5.4, scipy 1.18.1, pandas 3.1.0, statsmodels 0.15.0, scikit-learn 1.9.1, pymoo 0.6.2, matplotlib 3.11.2, openpyxl 3.1.5, python-docx 1.2.0 | [cmd] |
| Instalados no venv | pytest 9.2.0, jsonschema 4.26.0 | [cmd] |
| Ausentes | plotly, streamlit, pyarrow (dashboard e Parquet) | [cmd] |
| Node.js | v24.22.0, remoção de tipos TypeScript nativa (`process.features.typescript = strip`) | [cmd] |
| TypeScript | não global; fixado em `evaluator/toolchain` (5.9.3, @types/node 24.10.1) | [cmd] |
| Git | 2.54.0 | [cmd] |
| Docker | cliente instalado; **daemon parado** | [cmd] |
| WSL | presente no PATH | [cmd] |
| Codex CLI | **não instalado** | [cmd] |
| Gemini CLI, pdflatex, pandoc | não encontrados | [cmd] |

## Flags da CLI relevantes para os fatores

| Flag | Presente no `--help` | Uso no MORSM-AI |
|---|---|---|
| `-p/--print`, `--output-format json\|stream-json` | sim | execução não interativa e coleta |
| `--session-id`, `--resume` | sim | sequência de tarefas na mesma sessão (histórico real) |
| `--model`, `--effort` (low…max) | sim | C4, C2 |
| `--autocompact <auto\|tokens>` | sim; valor mínimo 100k tokens | C1 / X6 |
| `--max-turns` | **não aparece no `--help`**; documentado como "print mode only" [doc cli-reference] | X2; aceitação a confirmar no piloto |
| `--max-budget-usd` | sim; estimativa do cliente, não fatura [doc cli-reference] | não aplicável à assinatura Pro |
| `--settings`, `--setting-sources` | sim | hooks do ensaio; isolar configurações do usuário |
| `--strict-mcp-config` | sim | sem servidores MCP do usuário |
| `--bare` | sim; **não lê OAuth/keychain** | inutilizável com assinatura Pro |
| `--allowed-tools`, `--disallowed-tools`, `--permission-mode` | sim | permissões do agente |
| `--disable-slash-commands` | sim | C5 (desliga skills) |
| `--json-schema` | sim | saída estruturada (não usada nos ensaios) |

## Telemetria

| Mecanismo | Estado | Procedência |
|---|---|---|
| Transcript JSONL por sessão (`~/.claude/projects/<dir>/<sessão>.jsonl`) | `message.usage` com `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`; cada resposta aparece em várias linhas com o mesmo `usage` (79 linhas → 23 mensagens únicas nesta sessão) | [obs] só chaves lidas |
| OpenTelemetry | `CLAUDE_CODE_ENABLE_TELEMETRY=1`; exportadores otlp/console; evento `claude_code.api_request` (input exclui cache) e `claude_code.compaction` (`pre_tokens`, `post_tokens`, `trigger`) | [doc monitoring-usage] |
| Hooks | 34 eventos, incluindo PreToolUse (bloqueio por exit 2 ou `permissionDecision: deny`), PreCompact (`trigger`, `custom_instructions`; stdout vira instrução de resumo, ≤ 10.000 caracteres) e PostCompact (`compact_summary`) | [doc hooks] |
| Campos do resultado de `--output-format json` | não documentados nas páginas lidas | a confirmar no piloto |
