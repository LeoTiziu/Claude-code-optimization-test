# TaskManager — contrato público

## 2. Projeto solicitado (contrato público)

Desenvolva **TaskManager**, uma aplicação CLI pequena, completa e testável. Node.js + TypeScript (strict); sem bibliotecas de execução externas, salvo dependência congelada justificada. Starter com `package.json`, `tsconfig.json`, `src/cli.ts`; `npm run build` deve gerar `dist/cli.js`. Entrada: `node dist/cli.js --data PATH`. `npm test` para testes públicos/internos.

Entidades e regras do domínio: Tarefa: id,titulo,prioridade,prazo,status,dependencias. Prioridade inteira 1 a 5 (5 mais alta); prazo ISO 8601 UTC ou null. Status PENDENTE,EM_ANDAMENTO,CONCLUIDA. Dependência A->B significa que A depende de B.

### Contrato comum de execução (público)

Aplicação local, sem rede, sem banco externo, sem GUI e sem credenciais. Persistir em JSON no caminho explicitamente indicado por `--data PATH`. Processar uma solicitação JSON por processo, lida de stdin, no formato `{"op":"nome.da.operacao","args":{...}}`. Escrever exatamente um objeto JSON em stdout, seguido de newline:

- sucesso: `{"ok":true,"data":...}` (exit code 0);
- erro esperado: `{"ok":false,"error":{"code":"CODIGO","message":"texto curto"}}` (exit code 1).

Códigos padronizados: `ENTRADA_INVALIDA`, `NAO_ENCONTRADO`, `DUPLICADO`, `CONFLITO`, `DADOS_CORROMPIDOS`, `SEM_ROTA` (quando aplicável), `OPERACAO_INVALIDA`. O avaliador verifica código e estrutura, não texto literal da mensagem. Operações desconhecidas retornam `OPERACAO_INVALIDA`. IDs são strings não vazias, sensíveis à caixa, fornecidos pelo chamador, salvo normalização expressamente descrita. Argumentos obrigatórios inválidos não alteram o estado; não aceitar valores booleanos como números. Listas vazias retornam `[]`; relatórios vazios retornam contagens zero e valores sem definição como null. Objetos retornados incluem os campos especificados no domínio; criação/alteração devolve o registro atualizado, listagens devolvem arrays. Definir e congelar exemplos concretos de saída antes do DOE, sem alterar a semântica deste contrato.

Arquivo inexistente representa estado inicial vazio; arquivo corrompido deve causar erro explícito sem sobrescrita. Gravações devem ocorrer apenas após todas as validações e utilizar substituição segura do arquivo (arquivo temporário no mesmo diretório e rename/replace). O benchmark é de processo único; concorrência entre escritores não é requisito. Não usar relógio real para regras que exigem data de referência: recebê-la por argumento. Ordenações de IDs e strings são lexicográficas por pontos de código Unicode, sem dependência de locale. Para respostas numéricas não monetárias, use tolerância absoluta/relativa de 1e-8 no avaliador, salvo regra distinta.

## 3. Requisitos funcionais (contrato público)

| ID | Funcionalidade | Requisito |
|---|---|---|
| F01 | Cadastro | tarefa.criar {id,titulo,prioridade,prazo}; ID único; título não vazio; status PENDENTE e dependências vazias. tarefa.obter {id}. |
| F02 | Prioridades | tarefa.prioridade {id,prioridade}; somente não concluída; validação 1–5. |
| F03 | Prazos | tarefa.prazo {id,prazo}; ISO UTC ou null; somente não concluída; tarefa.atrasadas {agora}; não concluídas com prazo < agora, ordenar por prazo/id. |
| F04 | Dependências | tarefa.dependencia {id,dependeDe}; ambos existem, não iguais; rejeitar duplicata; somente tarefa PENDENTE; salvar atomicamente. |
| F05 | Ciclos | Ao adicionar dependência, rejeitar qualquer ciclo direto ou indireto; manter grafo anterior. |
| F06 | Ordenação | tarefa.ordenar {}; retornar IDs de tarefas não concluídas em ordem topológica, dependências concluídas satisfeitas; entre elegíveis usar prioridade desc, prazo asc (null por último), id asc. |
| F07 | Estados | tarefa.status {id,status}; permitir PENDENTE->EM_ANDAMENTO->CONCLUIDA somente se todas as dependências estiverem CONCLUIDA; rejeitar saltos, reversões e repetição. |
| F08 | Relatório e persistência | tarefa.relatorio {}; contagens por status e quantidade bloqueada por dependências não concluídas; tarefa.listar {status?}, por id; persistência entre processos. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## Esclarecimentos congelados

- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
- Datas: exatamente `YYYY-MM-DDTHH:MM:SSZ`; `prazo` é opcional (ausente = `null`). Tarefa: `{id,titulo,prioridade,prazo,status,dependencias}` (dependências na ordem de inclusão). `tarefa.dependencia {id:A, dependeDe:B}` significa A depende de B e devolve A.
- `dependencia`: auto dependência → `ENTRADA_INVALIDA`; repetida → `DUPLICADO`; tarefa A não PENDENTE → `CONFLITO`; ciclo (direto ou indireto) → `CONFLITO`; IDs inexistentes → `NAO_ENCONTRADO`.
- `tarefa.status`: só a sequência PENDENTE → EM_ANDAMENTO → CONCLUIDA; salto, reversão ou repetição → `CONFLITO`; **concluir** exige todas as dependências CONCLUIDA (iniciar não exige); status desconhecido → `ENTRADA_INVALIDA`.
- `tarefa.prioridade` e `tarefa.prazo` em tarefa CONCLUIDA → `CONFLITO`. `tarefa.atrasadas {agora}`: não concluídas com `prazo < agora` (estrito), por prazo e id; `agora` ISO válido obrigatório.
- `tarefa.ordenar` → lista de IDs das não concluídas. Em cada passo os elegíveis são as tarefas cujas dependências não concluídas já foram emitidas; escolha: maior prioridade, menor prazo (`null` por último), menor id.
- `tarefa.relatorio` → `{porStatus:{PENDENTE,EM_ANDAMENTO,CONCLUIDA}, bloqueadas}` (bloqueada = não concluída com ao menos uma dependência não CONCLUIDA). `tarefa.listar {status?}` por id.
