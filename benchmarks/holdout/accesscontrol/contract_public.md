# AccessControl — contrato público

## 2. Projeto solicitado (contrato público)

Desenvolva **AccessControl**, uma aplicação CLI pequena, completa e testável. Node.js + TypeScript (strict); sem bibliotecas de execução externas, salvo dependência congelada justificada. Starter com `package.json`, `tsconfig.json`, `src/cli.ts`; `npm run build` deve gerar `dist/cli.js`. Entrada: `node dist/cli.js --data PATH`. `npm test` para testes públicos/internos.

Entidades e regras do domínio: Usuário fictício: id,nome,ativo. Papel: id,nome. Permissão: recurso,acao (strings exatas, sem wildcard). Associação usuário/papel e papel/permissão; auditoria append-only. Não implementar autenticação real, exploração ou acesso a serviços externos.

### Contrato comum de execução (público)

Aplicação local, sem rede, sem banco externo, sem GUI e sem credenciais. Persistir em JSON no caminho explicitamente indicado por `--data PATH`. Processar uma solicitação JSON por processo, lida de stdin, no formato `{"op":"nome.da.operacao","args":{...}}`. Escrever exatamente um objeto JSON em stdout, seguido de newline:

- sucesso: `{"ok":true,"data":...}` (exit code 0);
- erro esperado: `{"ok":false,"error":{"code":"CODIGO","message":"texto curto"}}` (exit code 1).

Códigos padronizados: `ENTRADA_INVALIDA`, `NAO_ENCONTRADO`, `DUPLICADO`, `CONFLITO`, `DADOS_CORROMPIDOS`, `SEM_ROTA` (quando aplicável), `OPERACAO_INVALIDA`. O avaliador verifica código e estrutura, não texto literal da mensagem. Operações desconhecidas retornam `OPERACAO_INVALIDA`. IDs são strings não vazias, sensíveis à caixa, fornecidos pelo chamador, salvo normalização expressamente descrita. Argumentos obrigatórios inválidos não alteram o estado; não aceitar valores booleanos como números. Listas vazias retornam `[]`; relatórios vazios retornam contagens zero e valores sem definição como null. Objetos retornados incluem os campos especificados no domínio; criação/alteração devolve o registro atualizado, listagens devolvem arrays. Definir e congelar exemplos concretos de saída antes do DOE, sem alterar a semântica deste contrato.

Arquivo inexistente representa estado inicial vazio; arquivo corrompido deve causar erro explícito sem sobrescrita. Gravações devem ocorrer apenas após todas as validações e utilizar substituição segura do arquivo (arquivo temporário no mesmo diretório e rename/replace). O benchmark é de processo único; concorrência entre escritores não é requisito. Não usar relógio real para regras que exigem data de referência: recebê-la por argumento. Ordenações de IDs e strings são lexicográficas por pontos de código Unicode, sem dependência de locale. Para respostas numéricas não monetárias, use tolerância absoluta/relativa de 1e-8 no avaliador, salvo regra distinta.

## 3. Requisitos funcionais (contrato público)

| ID | Funcionalidade | Requisito |
|---|---|---|
| F01 | Usuários | usuario.criar {id,nome}; ID único, nome não vazio, ativo=true. usuario.ativar {id,ativo}; usuário inativo nunca autorizado. |
| F02 | Papéis | papel.criar {id,nome}; ID único, nome não vazio; nenhum papel possui permissão por padrão. papel.listar {}, por id. |
| F03 | Permissões | papel.conceder {papelId,recurso,acao}; validar papel e strings não vazias; pares exatos e únicos; rejeitar wildcard literal * em recurso ou ação. |
| F04 | Associações | usuario.atribuir {usuarioId,papelId}; ambos existem; associação única; usuario.papeis {usuarioId}, por id. |
| F05 | Autorização | acesso.verificar {usuarioId,recurso,acao}; retornar permitido booleano; usuário ausente/inativo -> false; permitir somente correspondência exata em papel atribuído; união dos papéis; negar por padrão. |
| F06 | Privilégio mínimo | acesso.permissoes {usuarioId}; retornar pares efetivos únicos, ordenados por recurso/acao; usuário inativo ou sem papéis -> []; sem herança implícita. |
| F07 | Revogação | papel.revogar {papelId,recurso,acao}; usuario.removerPapel {usuarioId,papelId}; rejeitar associação inexistente; efeitos imediatos, mantendo outros caminhos legítimos de acesso. |
| F08 | Auditoria e persistência | auditoria.listar {}; ordem de inserção, sequência monotônica; registrar concessões, revogações, atribuições, remoções, ativações e verificações com resultado; sem senhas ou dados sensíveis; persistência. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## Esclarecimentos congelados

- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
- Respostas: usuário `{id,nome,ativo}`; papel `{id,nome}`; `papel.conceder|revogar` → `{papelId,recurso,acao}`; `usuario.atribuir|removerPapel` → `{usuarioId,papelId}`; `usuario.papeis` → `[{id,nome}]` por id; `acesso.verificar` → `{permitido}`; `acesso.permissoes` → `[{recurso,acao}]` únicos, por recurso e ação.
- `acesso.verificar` com usuário inexistente ou inativo → `{permitido:false}` (nunca erro por usuário ausente); `acesso.permissoes` de usuário inexistente → `NAO_ENCONTRADO`. `recurso` e `acao` são strings não vazias.
- Wildcard: qualquer `recurso` ou `acao` que **contenha** `*` → `ENTRADA_INVALIDA` ao conceder. Correspondência exata e sensível a caixa.
- `papel.revogar` de permissão não concedida e `usuario.removerPapel` sem associação → `NAO_ENCONTRADO`. `usuario.ativar {id, ativo:boolean}` devolve o usuário.
- `auditoria.listar` → lista `{seq,tipo,…,resultado}` com `seq` 1, 2, 3… consecutivo. Tipos e campos: `concessao`/`revogacao` `{papelId,recurso,acao}`; `atribuicao`/`remocao` `{usuarioId,papelId}`; `ativacao` `{usuarioId,ativo}`; `verificacao` `{usuarioId,recurso,acao}`. `resultado` = `"OK"` nas mudanças e `"PERMITIDO"`/`"NEGADO"` nas verificações (inclusive usuário ausente ou inativo). Só operações bem-sucedidas geram registro. A auditoria não contém nomes de usuário, senhas nem qualquer campo além dos listados.
