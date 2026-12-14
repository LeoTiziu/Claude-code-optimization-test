# Registro de limitações

Cada limitação tem efeito declarado sobre o desenho e estado. Atualize; não apague.

| ID | Limitação | Efeito | Tratamento | Estado |
|---|---|---|---|---|
| L01 | `--max-turns` documentado, mas ausente do `--help` da 2.1.332; teste sem chamada à IA foi inconclusivo | X2 pode não ser imposto pela CLI | X2 implementado como limite de **chamadas de ferramenta** via hook PreToolUse (exit 2); X2 classificado como *aproximadamente controlável*; confirmar `--max-turns` no piloto | aberto |
| L02 | `--autocompact` só aceita `auto` ou ≥ 100k tokens | Com Z1 ≤ 45k a compactação nativa não ocorre nos workloads curtos | extensão de contexto longo legítima (seção 7); política "antecipada" usa limiar ≥ 100k; nível de X6 recalibrado no piloto | aberto |
| L03 | Assinatura Pro: uso incluído, sem cobrança por token; `--max-budget-usd` é estimativa do cliente | custo em US$ é só **equivalente** a preço de lista; limites de uso da assinatura não são orçamento fixo de tokens | métrica primária em tokens; custo equivalente rotulado como estimativa | permanente |
| L04 | Sem `--max-turns`/limite de saída imposto: X3 e X4 (tamanhos-alvo de prompt e resposta) só podem ser *solicitados* | não são limites reais | registrar planejado e observado; X3/X4 fora da campanha inicial | permanente |
| L05 | `--bare` não lê OAuth; ensaios precisam de `--setting-sources project,local` + `--strict-mcp-config` | `~/.claude/CLAUDE.md` global e plugins do usuário podem ainda ser carregados (não verificado) | sonda no piloto: comparar tokens de cache da 1a requisição com e sem esses arquivos; se contaminar, usar usuário do SO dedicado | aberto |
| L06 | Docker instalado com daemon parado; sem usuário dedicado | isolamento atual = workspace fora do repositório + negação de leitura em settings + hook que bloqueia caminhos protegidos + testes copiados só após o agente terminar | **insuficiente para a campanha confirmatória** (seção 14); exigir Docker ou usuário do SO separado antes da Fase 2 | aberto |
| L07 | Codex CLI ausente | RQ12 (transferência) não executável agora | adaptador Codex fica como interface sem execução | aberto |
| L08 | Nome do atributo de evento nos logs OTLP do Claude Code não consta da documentação lida | parser OTel pode não reconhecer eventos | parser aceita `event.name` ou corpo; validar no piloto; transcript é a fonte primária | aberto |
| L09 | Campos do JSON de `--output-format json` não documentados nas páginas lidas | não usar o resultado JSON como fonte primária de tokens | fonte primária = transcript deduplicado; JSON e OTel só para reconciliação | aberto |
| L10 | Contexto do histórico (Z1) e irrelevante (Z2) injetado por arquivos/prompt, não por histórico real de sessões | "histórico reconstruído/sintético" ≠ histórico real (seção 10) | rotular cada ensaio com o mecanismo; medir contexto efetivamente processado pelos tokens de cache da 1a requisição | aberto |
| L11 | Pacote npm `tsc@2.0.4` (deprecado, não é o TypeScript) baixado pelo `npx tsc` durante a inspeção | nenhum efeito no projeto; ficou no cache do npx | toolchain usa `evaluator/toolchain` com TypeScript fixado | registrado |
| L12 | plotly/streamlit/pyarrow ausentes | dashboard e Parquet não rodam ainda | instalar no venv quando a fase do dashboard começar | aberto |
