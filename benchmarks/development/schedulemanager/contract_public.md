# ScheduleManager — contrato público

## 2. Projeto solicitado (contrato público)

Desenvolva **ScheduleManager**, uma aplicação CLI pequena, completa e testável. Node.js + TypeScript (strict); sem bibliotecas de execução externas, salvo dependência congelada justificada. Starter com `package.json`, `tsconfig.json`, `src/cli.ts`; `npm run build` deve gerar `dist/cli.js`. Entrada: `node dist/cli.js --data PATH`. `npm test` para testes públicos/internos.

Entidades e regras do domínio: Cliente: id,nome. Serviço: id,nome,duracaoMinutos. Agendamento: id,clienteId,servicoId,recursoId,inicio,fim,status. Datas ISO 8601 UTC (Z), precisão de minuto; intervalos semiabertos [inicio,fim). IDs fornecidos pelo chamador.

### Contrato comum de execução (público)

Aplicação local, sem rede, sem banco externo, sem GUI e sem credenciais. Persistir em JSON no caminho explicitamente indicado por `--data PATH`. Processar uma solicitação JSON por processo, lida de stdin, no formato `{"op":"nome.da.operacao","args":{...}}`. Escrever exatamente um objeto JSON em stdout, seguido de newline:

- sucesso: `{"ok":true,"data":...}` (exit code 0);
- erro esperado: `{"ok":false,"error":{"code":"CODIGO","message":"texto curto"}}` (exit code 1).

Códigos padronizados: `ENTRADA_INVALIDA`, `NAO_ENCONTRADO`, `DUPLICADO`, `CONFLITO`, `DADOS_CORROMPIDOS`, `SEM_ROTA` (quando aplicável), `OPERACAO_INVALIDA`. O avaliador verifica código e estrutura, não texto literal da mensagem. Operações desconhecidas retornam `OPERACAO_INVALIDA`. IDs são strings não vazias, sensíveis à caixa, fornecidos pelo chamador, salvo normalização expressamente descrita. Argumentos obrigatórios inválidos não alteram o estado; não aceitar valores booleanos como números. Listas vazias retornam `[]`; relatórios vazios retornam contagens zero e valores sem definição como null. Objetos retornados incluem os campos especificados no domínio; criação/alteração devolve o registro atualizado, listagens devolvem arrays. Definir e congelar exemplos concretos de saída antes do DOE, sem alterar a semântica deste contrato.

Arquivo inexistente representa estado inicial vazio; arquivo corrompido deve causar erro explícito sem sobrescrita. Gravações devem ocorrer apenas após todas as validações e utilizar substituição segura do arquivo (arquivo temporário no mesmo diretório e rename/replace). O benchmark é de processo único; concorrência entre escritores não é requisito. Não usar relógio real para regras que exigem data de referência: recebê-la por argumento. Ordenações de IDs e strings são lexicográficas por pontos de código Unicode, sem dependência de locale. Para respostas numéricas não monetárias, use tolerância absoluta/relativa de 1e-8 no avaliador, salvo regra distinta.

## 3. Requisitos funcionais (contrato público)

| ID | Funcionalidade | Requisito |
|---|---|---|
| F01 | Clientes | cliente.criar {id,nome}; ID único, nome não vazio. cliente.listar {}, por id. |
| F02 | Serviços | servico.criar {id,nome,duracaoMinutos}; duração inteira 1–480, nome não vazio, ID único. servico.listar {}, por id. |
| F03 | Reserva | agenda.criar {id,clienteId,servicoId,recursoId,inicio}; calcular fim pela duração do serviço; status ATIVO; validar referências e horário. |
| F04 | Conflitos | Em agenda.criar e agenda.reagendar, rejeitar interseção com reservas ATIVO do mesmo recurso OU cliente; limites adjacentes são válidos. |
| F05 | Disponibilidade | agenda.disponibilidade {recursoId,servicoId,de,ate}; janelas UTC em passos de 15 min desde de, fim <= ate; excluir conflitos do recurso ativo; ordenar por início. |
| F06 | Cancelamento | agenda.cancelar {id}; ATIVO -> CANCELADO; cancelar novamente retorna CONFLITO; liberar horário e manter registro. |
| F07 | Reagendamento | agenda.reagendar {id,inicio,recursoId}; somente ATIVO; preservar duração original; ignorar a própria reserva na checagem; conflito não altera registro. |
| F08 | Consulta e persistência | agenda.listar {clienteId?,recursoId?,status?}; filtros AND, ordenar por início e id; preservar registros entre processos. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## Esclarecimentos congelados

- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
- Datas: exatamente `YYYY-MM-DDTHH:MMZ` (minuto, sem segundos; ano ≥ 1970); toda saída usa o mesmo formato. Formato ou data inexistente → `ENTRADA_INVALIDA`.
- `cliente.*`/`servico.*` devolvem registros completos. `agenda.criar|cancelar|reagendar` → `{id,clienteId,servicoId,recursoId,inicio,fim,status}`. `recursoId` é uma string não vazia (não há cadastro de recursos).
- Conflito: interseção estrita de `[inicio,fim)` com reserva ATIVO do mesmo recurso **ou** do mesmo cliente → `CONFLITO`.
- `agenda.disponibilidade` → `[{inicio,fim}]` com candidatos `de, de+15min, …` cujo `fim <= ate`, sem interseção com reservas ATIVO **do recurso** (clientes não contam). `de >= ate` → `ENTRADA_INVALIDA`; serviço inexistente → `NAO_ENCONTRADO`.
- Cancelada, a reserva continua existindo e seu ID não pode ser reutilizado (`DUPLICADO`). Cancelar reserva já cancelada ou reagendar reserva não ATIVO → `CONFLITO`; ID inexistente → `NAO_ENCONTRADO`.
- `agenda.reagendar` exige `id`, `inicio` e `recursoId`. `agenda.listar` → reservas completas por `inicio` e depois `id`; `status` ∈ {`ATIVO`,`CANCELADO`}.
