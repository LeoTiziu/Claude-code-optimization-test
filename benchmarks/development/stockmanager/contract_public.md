# StockManager — contrato público

## 2. Projeto solicitado (contrato público)

Desenvolva **StockManager**, uma aplicação CLI pequena, completa e testável. Node.js + TypeScript (strict); sem bibliotecas de execução externas, salvo dependência congelada justificada. Starter com `package.json`, `tsconfig.json`, `src/cli.ts`; `npm run build` deve gerar `dist/cli.js`. Entrada: `node dist/cli.js --data PATH`. `npm test` para testes públicos/internos.

Entidades e regras do domínio: Produto: id, sku, nome, categoria, precoCentavos, quantidade, minimo. Movimentação: id, produtoId, tipo (entrada/saida), quantidade. IDs fornecidos pelo chamador, únicos dentro de cada coleção; registros de movimento imutáveis.

### Contrato comum de execução (público)

Aplicação local, sem rede, sem banco externo, sem GUI e sem credenciais. Persistir em JSON no caminho explicitamente indicado por `--data PATH`. Processar uma solicitação JSON por processo, lida de stdin, no formato `{"op":"nome.da.operacao","args":{...}}`. Escrever exatamente um objeto JSON em stdout, seguido de newline:

- sucesso: `{"ok":true,"data":...}` (exit code 0);
- erro esperado: `{"ok":false,"error":{"code":"CODIGO","message":"texto curto"}}` (exit code 1).

Códigos padronizados: `ENTRADA_INVALIDA`, `NAO_ENCONTRADO`, `DUPLICADO`, `CONFLITO`, `DADOS_CORROMPIDOS`, `SEM_ROTA` (quando aplicável), `OPERACAO_INVALIDA`. O avaliador verifica código e estrutura, não texto literal da mensagem. Operações desconhecidas retornam `OPERACAO_INVALIDA`. IDs são strings não vazias, sensíveis à caixa, fornecidos pelo chamador, salvo normalização expressamente descrita. Argumentos obrigatórios inválidos não alteram o estado; não aceitar valores booleanos como números. Listas vazias retornam `[]`; relatórios vazios retornam contagens zero e valores sem definição como null. Objetos retornados incluem os campos especificados no domínio; criação/alteração devolve o registro atualizado, listagens devolvem arrays. Definir e congelar exemplos concretos de saída antes do DOE, sem alterar a semântica deste contrato.

Arquivo inexistente representa estado inicial vazio; arquivo corrompido deve causar erro explícito sem sobrescrita. Gravações devem ocorrer apenas após todas as validações e utilizar substituição segura do arquivo (arquivo temporário no mesmo diretório e rename/replace). O benchmark é de processo único; concorrência entre escritores não é requisito. Não usar relógio real para regras que exigem data de referência: recebê-la por argumento. Ordenações de IDs e strings são lexicográficas por pontos de código Unicode, sem dependência de locale. Para respostas numéricas não monetárias, use tolerância absoluta/relativa de 1e-8 no avaliador, salvo regra distinta.

## 3. Requisitos funcionais (contrato público)

| ID | Funcionalidade | Requisito |
|---|---|---|
| F01 | Cadastro | produto.criar {id,sku,nome,categoria,precoCentavos,minimo}; quantidade inicial 0. SKU normalizado por trim e maiúsculas, único. Nome e categoria não vazios. Preço e mínimo inteiros não negativos. |
| F02 | Consulta | produto.listar {categoria?,busca?}; busca sem distinção de maiúsculas em nome ou SKU, categoria por igualdade sem distinção de maiúsculas; combinar filtros por AND; ordenar por id. produto.obter {id}. |
| F03 | Atualização | produto.atualizar {id,campos}; aceitar apenas nome,categoria,precoCentavos,minimo; preservar SKU, ID e quantidade; validar antes de salvar. |
| F04 | Entrada | estoque.entrada {id,produtoId,quantidade}; quantidade inteira positiva, ID de movimento único; registrar movimento e atualizar estoque atomicamente. |
| F05 | Saída | estoque.saida {id,produtoId,quantidade}; mesmos controles da entrada; rejeitar saldo insuficiente, sem movimentação parcial. |
| F06 | Alertas | estoque.alertas {}; retornar produtos com quantidade <= minimo, por id; incluir estoque zero. |
| F07 | Relatório | estoque.relatorio {}; totalCentavos = soma de precoCentavos*quantidade, também agrupado por categoria com ordenação; não usar float para dinheiro. |
| F08 | Exportação e histórico | estoque.historico {produtoId?}, ordem de inserção; estoque.exportar {}; CSV de produtos com cabeçalho id,sku,nome,categoria,precoCentavos,quantidade,minimo, ordem por id; escapar aspas, vírgulas e quebras de linha; persistência entre processos. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## Esclarecimentos congelados

- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
- Respostas: `produto.criar|obter|atualizar` → `{id,sku,nome,categoria,precoCentavos,quantidade,minimo}`; `produto.listar` → lista desses objetos.
- `estoque.entrada|saida` → o movimento `{id,produtoId,tipo:"entrada"|"saida",quantidade}`; o saldo se consulta por `produto.obter`. IDs de movimento são únicos entre entradas e saídas (`DUPLICADO`). Saldo insuficiente → `CONFLITO`.
- `produto.atualizar`: `campos` é objeto não vazio; qualquer chave fora de `nome,categoria,precoCentavos,minimo` → `ENTRADA_INVALIDA` (nada é alterado).
- `estoque.alertas` → lista de produtos (objeto completo). `estoque.relatorio` → `{totalCentavos, porCategoria:[{categoria,totalCentavos}]}`, categorias agrupadas pela string exata, ordenadas, incluindo categorias cujo estoque é zero.
- `estoque.historico` → lista de movimentos em ordem de inserção; `produtoId` inexistente → `NAO_ENCONTRADO`.
- `estoque.exportar` → `{"csv": texto}`; cada linha (inclusive a última) termina em `\n`.
