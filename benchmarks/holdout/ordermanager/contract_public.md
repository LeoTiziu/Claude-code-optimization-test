# OrderManager — contrato público

## 2. Projeto solicitado (contrato público)

Desenvolva **OrderManager**, uma aplicação CLI pequena, completa e testável. Node.js + TypeScript (strict); sem bibliotecas de execução externas, salvo dependência congelada justificada. Starter com `package.json`, `tsconfig.json`, `src/cli.ts`; `npm run build` deve gerar `dist/cli.js`. Entrada: `node dist/cli.js --data PATH`. `npm test` para testes públicos/internos.

Entidades e regras do domínio: Cliente: id,nome. Produto: id,nome,precoCentavos,estoque. Pedido: id,clienteId,itens (produtoId,quantidade,precoUnitarioCentavos),descontoBps,status,subtotalCentavos,totalCentavos. Status ABERTO,CONFIRMADO,CANCELADO. IDs fornecidos pelo chamador.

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
| F02 | Produtos | produto.criar {id,nome,precoCentavos,estoque}; preço e estoque inteiros não negativos; produto.listar {}, por id. |
| F03 | Pedido | pedido.criar {id,clienteId,itens}; itens não vazios, quantidade inteira positiva, produto existente, sem duplicatas; registrar preço vigente; status ABERTO; não reservar estoque. |
| F04 | Descontos | pedido.desconto {id,descontoBps}; inteiro de 0 a 3000 (0–30%); somente ABERTO. Desconto em centavos arredondado meio para cima sobre subtotal*descontoBps/10000. |
| F05 | Cálculos | pedido.obter {id}; subtotal = soma preço unitário*quantidade; total = subtotal menos desconto; manter valores inteiros e preços registrados. |
| F06 | Confirmação | pedido.confirmar {id}; somente ABERTO; verificar estoque de todos os itens antes de debitar; confirmar atomicamente; sem estoque -> CONFLITO. |
| F07 | Cancelamento e estorno | pedido.cancelar {id}; ABERTO -> CANCELADO sem estoque; CONFIRMADO -> CANCELADO devolvendo quantidades exatamente uma vez; CANCELADO -> CONFLITO. |
| F08 | Relatórios e persistência | pedido.relatorio {}; contar por status e somar totalCentavos apenas de CONFIRMADO; pedido.listar {status?}, por id; persistência entre processos. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## Esclarecimentos congelados

- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
- Respostas: cliente `{id,nome}`; produto `{id,nome,precoCentavos,estoque}`; pedido `{id,clienteId,itens:[{produtoId,quantidade,precoUnitarioCentavos}],descontoBps,status,subtotalCentavos,totalCentavos}` (itens na ordem recebida). `pedido.criar` recebe `itens:[{produtoId,quantidade}]`.
- `pedido.criar`: itens vazios, repetidos ou com quantidade inválida → `ENTRADA_INVALIDA`; cliente ou produto inexistente → `NAO_ENCONTRADO`; nada é gravado em falha. O preço unitário é o preço vigente no momento da criação.
- Desconto: `descontoBps` inteiro 0–3000; `desconto = ⌊(subtotal·bps + 5000) / 10000⌋` (meio centavo para cima); `total = subtotal − desconto`; um novo desconto **substitui** o anterior. Só em pedido ABERTO (senão `CONFLITO`).
- `pedido.confirmar` e `pedido.cancelar` seguem as regras do contrato; confirmar pedido não ABERTO → `CONFLITO`.
- `pedido.relatorio` → `{porStatus:{ABERTO,CONFIRMADO,CANCELADO}, receitaCentavos}` (soma do `totalCentavos` dos CONFIRMADO); `pedido.listar {status?}` por id, `status` inválido → `ENTRADA_INVALIDA`.
