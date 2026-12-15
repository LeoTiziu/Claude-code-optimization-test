# RouteOptimizer — contrato público

## 2. Projeto solicitado (contrato público)

Desenvolva **RouteOptimizer**, uma aplicação CLI pequena, completa e testável. Python 3, biblioteca padrão; starter com pacote `app/` e `app/cli.py`; entrada: `python -m app.cli --data PATH`. Testes públicos/internos com `python -m unittest discover -s tests`.

Entidades e regras do domínio: Grafo dirigido persistido por id; nós com id; arestas com origem,destino,distancia (inteiro positivo),capacidade (inteiro não negativo). Uma aresta por par ordenado, sem laços. Demandas e limites inteiros não negativos.

### Contrato comum de execução (público)

Aplicação local, sem rede, sem banco externo, sem GUI e sem credenciais. Persistir em JSON no caminho explicitamente indicado por `--data PATH`. Processar uma solicitação JSON por processo, lida de stdin, no formato `{"op":"nome.da.operacao","args":{...}}`. Escrever exatamente um objeto JSON em stdout, seguido de newline:

- sucesso: `{"ok":true,"data":...}` (exit code 0);
- erro esperado: `{"ok":false,"error":{"code":"CODIGO","message":"texto curto"}}` (exit code 1).

Códigos padronizados: `ENTRADA_INVALIDA`, `NAO_ENCONTRADO`, `DUPLICADO`, `CONFLITO`, `DADOS_CORROMPIDOS`, `SEM_ROTA` (quando aplicável), `OPERACAO_INVALIDA`. O avaliador verifica código e estrutura, não texto literal da mensagem. Operações desconhecidas retornam `OPERACAO_INVALIDA`. IDs são strings não vazias, sensíveis à caixa, fornecidos pelo chamador, salvo normalização expressamente descrita. Argumentos obrigatórios inválidos não alteram o estado; não aceitar valores booleanos como números. Listas vazias retornam `[]`; relatórios vazios retornam contagens zero e valores sem definição como null. Objetos retornados incluem os campos especificados no domínio; criação/alteração devolve o registro atualizado, listagens devolvem arrays. Definir e congelar exemplos concretos de saída antes do DOE, sem alterar a semântica deste contrato.

Arquivo inexistente representa estado inicial vazio; arquivo corrompido deve causar erro explícito sem sobrescrita. Gravações devem ocorrer apenas após todas as validações e utilizar substituição segura do arquivo (arquivo temporário no mesmo diretório e rename/replace). O benchmark é de processo único; concorrência entre escritores não é requisito. Não usar relógio real para regras que exigem data de referência: recebê-la por argumento. Ordenações de IDs e strings são lexicográficas por pontos de código Unicode, sem dependência de locale. Para respostas numéricas não monetárias, use tolerância absoluta/relativa de 1e-8 no avaliador, salvo regra distinta.

## 3. Requisitos funcionais (contrato público)

| ID | Funcionalidade | Requisito |
|---|---|---|
| F01 | Grafo | grafo.criar {id}; grafo.listar {}; ID único; lista por id; grafo inicialmente vazio. |
| F02 | Nós | no.criar {grafoId,id}; ID único por grafo; no.listar {grafoId}, por id. |
| F03 | Arestas | aresta.criar {grafoId,origem,destino,distancia,capacidade}; validar nós, distância >0, capacidade >=0; rejeitar duplicatas e laços. aresta.listar {grafoId}, por origem/destino. |
| F04 | Caminho mínimo | rota.minima {grafoId,origem,destino}; menor distância total; desempate por sequência lexicográfica de IDs; origem=destino retorna caminho unitário, distância 0; sem caminho -> SEM_ROTA. |
| F05 | Restrições | rota.restrita {grafoId,origem,destino,demanda,maxDistancia?}; usar apenas arestas com capacidade >= demanda; exigir distância total <= máximo se fornecido; mesmas regras de desempate. |
| F06 | Validação | rota.validar {grafoId,caminho,demanda?,maxDistancia?}; retornar valido,distancia e motivos quando inválido; caminho não vazio, nós existentes, arestas dirigidas válidas, sem repetição de nós. |
| F07 | Alternativas | rota.alternativas {grafoId,origem,destino,k,demanda?}; até k caminhos simples distintos, ordenados por distância e sequência lexicográfica, k inteiro de 1 a 5; grafos pequenos (até 30 nós no benchmark). |
| F08 | Relatório e persistência | grafo.relatorio {grafoId}; retornar totalNos,totalArestas,distanciaTotal e total de nós sem arestas incidentes; persistência entre processos. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## Esclarecimentos congelados

- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
- Grafo **dirigido**: uma aresta por par ordenado `(origem,destino)`; a aresta no sentido oposto é outra aresta. `capacidade` é obrigatória em `aresta.criar`; `distancia` inteiro > 0.
- Respostas: `grafo.criar` → `{id}`; `no.criar` → `{grafoId,id}`; `*.listar` → listas (`[{id}]`; arestas `{origem,destino,distancia,capacidade}` ordenadas por origem e destino); `rota.minima|restrita` → `{caminho:[ids],distancia}`.
- `rota.*` com nó inexistente → `NAO_ENCONTRADO`; sem caminho → `SEM_ROTA`; origem = destino → `{caminho:[origem],distancia:0}`. `rota.restrita`: `demanda` inteiro ≥ 0 obrigatório, `maxDistancia` inteiro ≥ 0 opcional; o limite é inclusivo; se o menor caminho viável excede o limite → `SEM_ROTA`.
- Desempate = menor lista de IDs (comparação lexicográfica de listas de strings).
- `rota.validar` → `{valido,distancia,motivos}`; motivos, nesta ordem e sem repetição: `CAMINHO_VAZIO`, `NO_INEXISTENTE`, `ARESTA_AUSENTE`, `NO_REPETIDO`, `CAPACIDADE`, `LIMITE`. `distancia` = soma se todas as arestas existem, senão `null`; `CAPACIDADE` e `LIMITE` só são avaliados quando todas as arestas existem; caminho de um só nó é válido (distância 0).
- `rota.alternativas` → `[{caminho,distancia}]` por distância e depois caminho; `k` inteiro 1–5; nenhum caminho → `SEM_ROTA`. `grafo.relatorio` → `{totalNos,totalArestas,distanciaTotal,nosIsolados}`, todos inteiros (`nosIsolados` é a contagem de nós sem aresta de entrada nem de saída, não a lista).
