# Relatório de isolamento (protocolo v1.1, seção 11; L05, L06, L16)

Data: 2026-12-15. Verificação local, sem chamadas à IA.

## Estado verificado

| Item | Situação | Evidência |
|---|---|---|
| Docker | CLI e daemon ativos nesta sessão (`docker info` código 0, servidor 29.9.3) | comando executado em 2026-12-15 |
| Contêiner de ensaio | **não implementado** (sem imagem, sem montagem mínima, sem política de rede) | `morsm/runner.py` executa `claude -p` no host |
| Usuário dedicado do SO | não existe | L06 |
| Workspace | fora do repositório (`~/.morsm_runs`); `prepare_workspace` recusa caminho interno | D08 |
| Leitura de caminhos protegidos | negada por regra `permissions.deny` em settings do ensaio + hook `PreToolUse` | `runner.py`, linhas da montagem de `settings` |
| Variáveis de ambiente | o processo do agente herda `os.environ` inteiro (HOME, perfil, credenciais da sessão) | `runner.py`: `env = {**os.environ, ...}` |
| Configuração global | `--setting-sources project,local` e `--strict-mcp-config` reduzem a carga de `~/.claude`, mas não impedem leitura de arquivos do usuário por ferramenta | L05 |
| Avaliador | roda depois do agente, sobre cópia do snapshot, em processo separado | `evaluate.score_run` |
| Testes ocultos / soluções | fora do workspace; integridade por `evaluator/MANIFEST.sha256` (hash atesta integridade, não ausência de leitura) | seção 11 |

## Conclusão

**Gate de isolamento NÃO aprovado.** A combinação atual (pasta separada, regra de negação e hook) não é suficiente para a campanha confirmatória. Os pilotos anteriores continuam exploratórios.

## O que falta (exige decisões do usuário, não feitas aqui)

1. Escolher o mecanismo: contêiner Docker (agora viável, daemon ativo) ou usuário Windows dedicado.
2. Decidir como a CLI do agente se autentica dentro do isolamento **sem** alterar a autenticação atual nem expor segredos em logs (por exemplo, montagem somente leitura de uma credencial dedicada, se o serviço permitir). Não foi alterada nenhuma autenticação.
3. Política de rede mínima compatível com a execução autorizada.
4. Depois da implementação: testes negativos locais (tentativa de ler `evaluator/independent_tests`, `evaluator/reference_solutions`, `benchmarks/holdout`, resultados anteriores e `~/.claude` de dentro do ensaio deve falhar), executados com fixture, sem chamar a IA.

Até lá, novas campanhas científicas ficam suspensas; o minipiloto proposto só pode rodar como calibração exploratória e com autorização explícita.
