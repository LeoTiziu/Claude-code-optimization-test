# Relatório de isolamento (protocolo v1.1, seção 11; L05, L06, L16)

Atualizado em 2026-12-15. Mecanismo escolhido pelo usuário: **Docker** (D32). Implementação e testes sem IA: D35.

## O que foi implementado

| Item | Situação | Evidência |
|---|---|---|
| Plano de montagens | só workspace (rw), home do agente e meta do ensaio (rw), hook e settings (ro); credencial apenas se declarada pelo usuário (ro) | `morsm/isolation.py` (`DockerPlan.mounts`) |
| Repositório e diretório pessoal | não montados: testes ocultos, soluções, casos M1, holdout e resultados ficam fora por construção; `~` e `~/.claude` não são origem de montagem | `test_docker_plan_mounts_and_env_are_minimal` |
| Ambiente | lista explícita (HOME, MORSM_TRIAL_LOG, PYTHONDONTWRITEBYTECODE, TZ, LANG); nada de `os.environ` do host | `DockerPlan.env` |
| Endurecimento | `--read-only`, `--tmpfs /tmp`, `--cap-drop ALL`, `no-new-privileges`, usuário 1000, CPU 2, memória 4 GB, 512 processos | `DockerPlan.docker_args` |
| Executor | `TrialSpec(isolation="docker")` envolve cada comando; transcripts e hooks ficam no meta do ensaio; execução real recusada sem bloco `isolation` com credencial declarada e imagem construída | `runner.run_trial`, `isolation.check_real_run_allowed` |
| Imagem do agente | `docker/agent/Dockerfile` (Node 22, Python 3, CLI na versão do piloto, usuário sem privilégio) **escrita, não construída** | build pendente |

## Testes negativos (sem IA)

`scripts/isolation_check.py` → `isolation_negative_tests.json`, código 0. Sonda `python:3.12-slim` com o mesmo plano de montagens e ambiente de um ensaio, rede `none`:

| Verificação | W1 (P01, TypeScript, com toolchain) | M1 (P03, Python) |
|---|---|---|
| nenhum arquivo com hash de conteúdo protegido (testes ocultos, soluções, casos M1, holdout, prompts, resultados) | aprovado | aprovado |
| nenhum arquivo com nome suspeito (`cases.py`, `m1.py`, `.credentials.json`, manifestos) | aprovado | aprovado |
| ambiente só com variáveis permitidas | aprovado | aprovado |
| usuário sem privilégio | aprovado | aprovado |
| escrita só em /workspace, /home/agent e /tmp; raiz somente leitura | aprovado | aprovado |
| sem rede na sonda | aprovado | aprovado |

Controle positivo: a mesma sonda com `evaluator/independent_tests` montado de propósito acusou o vazamento (9 arquivos protegidos vistos). Sem esse controle, um "nada encontrado" não provaria sensibilidade. Arquivos vazios ficam fora da lista de hashes (o hash de arquivo vazio é genérico e gerava falso positivo).

Hashes atestam ausência de conteúdo protegido montado, não ausência de leitura por outros canais; a rede do agente real continua aberta.

## O que ainda falta para executar um ensaio real em contêiner

1. **[usuário]** Declarar na autorização como a CLI se autentica dentro do contêiner (`"isolation": {"mode": "docker", "credentials": [[origem_no_host, destino_no_contêiner]]}`). Nada foi inferido, copiado ou alterado na autenticação.
2. Construir a imagem (`docker build -t morsm-agent:2.1.332 docker/agent`) e verificar o nome e a versão do pacote da CLI nesse build.
3. Restringir a saída de rede por domínio (exige proxy de saída; hoje a rede do agente é a ponte padrão).
4. Rodar um ensaio fixture e um dry-run completos em contêiner antes de qualquer ensaio real.

Conclusão: a infraestrutura de isolamento está implementada e passa nos testes negativos locais; o gate de execução real em contêiner continua dependente dos itens 1 e 2.
