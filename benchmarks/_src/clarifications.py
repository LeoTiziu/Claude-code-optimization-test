"""Esclarecimentos congelados do contrato público (anexados às seções 2 e 3 de cada prompt).

Regras: formas de resposta e decisões de borda que o texto do pacote deixa em aberto. Não alteram a semântica do
contrato; usam valores fictícios (nunca os dados dos casos ocultos). Cada caso de teste exercita uma falha por vez:
a ordem de precedência entre erros simultâneos não é avaliada.
"""

COMMON = """\
- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
"""

TEXT = {
"stockmanager": """\
- Respostas: `produto.criar|obter|atualizar` → `{id,sku,nome,categoria,precoCentavos,quantidade,minimo}`; `produto.listar` → lista desses objetos.
- `estoque.entrada|saida` → o movimento `{id,produtoId,tipo:"entrada"|"saida",quantidade}`; o saldo se consulta por `produto.obter`. IDs de movimento são únicos entre entradas e saídas (`DUPLICADO`). Saldo insuficiente → `CONFLITO`.
- `produto.atualizar`: `campos` é objeto não vazio; qualquer chave fora de `nome,categoria,precoCentavos,minimo` → `ENTRADA_INVALIDA` (nada é alterado).
- `estoque.alertas` → lista de produtos (objeto completo). `estoque.relatorio` → `{totalCentavos, porCategoria:[{categoria,totalCentavos}]}`, categorias agrupadas pela string exata, ordenadas, incluindo categorias cujo estoque é zero.
- `estoque.historico` → lista de movimentos em ordem de inserção; `produtoId` inexistente → `NAO_ENCONTRADO`.
- `estoque.exportar` → `{"csv": texto}`; cada linha (inclusive a última) termina em `\\n`.
""",
"schedulemanager": """\
- Datas: exatamente `YYYY-MM-DDTHH:MMZ` (minuto, sem segundos; ano ≥ 1970); toda saída usa o mesmo formato. Formato ou data inexistente → `ENTRADA_INVALIDA`.
- `cliente.*`/`servico.*` devolvem registros completos. `agenda.criar|cancelar|reagendar` → `{id,clienteId,servicoId,recursoId,inicio,fim,status}`. `recursoId` é uma string não vazia (não há cadastro de recursos).
- Conflito: interseção estrita de `[inicio,fim)` com reserva ATIVO do mesmo recurso **ou** do mesmo cliente → `CONFLITO`.
- `agenda.disponibilidade` → `[{inicio,fim}]` com candidatos `de, de+15min, …` cujo `fim <= ate`, sem interseção com reservas ATIVO **do recurso** (clientes não contam). `de >= ate` → `ENTRADA_INVALIDA`; serviço inexistente → `NAO_ENCONTRADO`.
- Cancelada, a reserva continua existindo e seu ID não pode ser reutilizado (`DUPLICADO`). Cancelar reserva já cancelada ou reagendar reserva não ATIVO → `CONFLITO`; ID inexistente → `NAO_ENCONTRADO`.
- `agenda.reagendar` exige `id`, `inicio` e `recursoId`. `agenda.listar` → reservas completas por `inicio` e depois `id`; `status` ∈ {`ATIVO`,`CANCELADO`}.
""",
"dataanalyzer": """\
- CSV: UTF-8, RFC 4180 (aspas, aspas duplicadas, quebra de linha dentro de campo entre aspas). Linhas totalmente em branco são ignoradas; por isso, em dataset de **uma coluna**, escreva o valor ausente como `NA`. Sem nenhuma linha (texto vazio) → `ENTRADA_INVALIDA`; só cabeçalho é válido (0 linhas).
- Cabeçalhos valem exatamente como escritos (sem `trim`); vazio ou repetido → `ENTRADA_INVALIDA`. Valores não ausentes preservam o texto original (sem `trim`). Ausente = campo vazio ou `NA` (após `trim`, sem distinção de caixa); `NAN` não é ausente.
- Valor numérico: texto aparado que casa `^[+-]?(\\d+(\\.\\d*)?|\\.\\d+)([eE][+-]?\\d+)?$`; qualquer outro é não numérico.
- Respostas: `dados.importar` → `{id, colunas, linhas}` com `colunas` = lista dos nomes do cabeçalho (strings, na ordem) e `linhas` = número inteiro de linhas; `validar` → `{valido,colunasAusentes}` (ordem pedida); `ausentes` → `[{coluna,ausentes}]` na ordem do cabeçalho; `limpar` → `{linhas,removidas,preenchidas}`; `estatisticas` → `{n,media,mediana,min,max,desvioPadraoAmostral}` (desvio com n−1); `extremos` → lista de índices de linha 0-based (linha do dataset, contando linhas com ausente); `agrupar` → `[{chave,n,media,soma}]`; `exportar` → `{"csv": texto}` com `\\n` em todas as linhas, inclusive a última.
- Coluna inexistente → `ENTRADA_INVALIDA`; dataset inexistente → `NAO_ENCONTRADO`. `limpar`: `colunas` é lista não vazia; `modo` ∈ {`remover`,`media`}; `media` preenche com a média da coluna escrita em texto decimal (formato livre, numericamente exato); tudo é validado antes de qualquer alteração.
- `agrupar`: grupo cujos valores são todos ausentes → `n:0, media:null, soma:0`; a coluna de valores deve ser numérica. `extremos`: `limiar` número finito > 0; desvio amostral; `n<2` ou desvio 0 → lista vazia.
""",
"routeoptimizer": """\
- Grafo **dirigido**: uma aresta por par ordenado `(origem,destino)`; a aresta no sentido oposto é outra aresta. `capacidade` é obrigatória em `aresta.criar`; `distancia` inteiro > 0.
- Respostas: `grafo.criar` → `{id}`; `no.criar` → `{grafoId,id}`; `*.listar` → listas (`[{id}]`; arestas `{origem,destino,distancia,capacidade}` ordenadas por origem e destino); `rota.minima|restrita` → `{caminho:[ids],distancia}`.
- `rota.*` com nó inexistente → `NAO_ENCONTRADO`; sem caminho → `SEM_ROTA`; origem = destino → `{caminho:[origem],distancia:0}`. `rota.restrita`: `demanda` inteiro ≥ 0 obrigatório, `maxDistancia` inteiro ≥ 0 opcional; o limite é inclusivo; se o menor caminho viável excede o limite → `SEM_ROTA`.
- Desempate = menor lista de IDs (comparação lexicográfica de listas de strings).
- `rota.validar` → `{valido,distancia,motivos}`; motivos, nesta ordem e sem repetição: `CAMINHO_VAZIO`, `NO_INEXISTENTE`, `ARESTA_AUSENTE`, `NO_REPETIDO`, `CAPACIDADE`, `LIMITE`. `distancia` = soma se todas as arestas existem, senão `null`; `CAPACIDADE` e `LIMITE` só são avaliados quando todas as arestas existem; caminho de um só nó é válido (distância 0).
- `rota.alternativas` → `[{caminho,distancia}]` por distância e depois caminho; `k` inteiro 1–5; nenhum caminho → `SEM_ROTA`. `grafo.relatorio` → `{totalNos,totalArestas,distanciaTotal,nosIsolados}`, todos inteiros (`nosIsolados` é a contagem de nós sem aresta de entrada nem de saída, não a lista).
""",
"ordermanager": """\
- Respostas: cliente `{id,nome}`; produto `{id,nome,precoCentavos,estoque}`; pedido `{id,clienteId,itens:[{produtoId,quantidade,precoUnitarioCentavos}],descontoBps,status,subtotalCentavos,totalCentavos}` (itens na ordem recebida). `pedido.criar` recebe `itens:[{produtoId,quantidade}]`.
- `pedido.criar`: itens vazios, repetidos ou com quantidade inválida → `ENTRADA_INVALIDA`; cliente ou produto inexistente → `NAO_ENCONTRADO`; nada é gravado em falha. O preço unitário é o preço vigente no momento da criação.
- Desconto: `descontoBps` inteiro 0–3000; `desconto = ⌊(subtotal·bps + 5000) / 10000⌋` (meio centavo para cima); `total = subtotal − desconto`; um novo desconto **substitui** o anterior. Só em pedido ABERTO (senão `CONFLITO`).
- `pedido.confirmar` e `pedido.cancelar` seguem as regras do contrato; confirmar pedido não ABERTO → `CONFLITO`.
- `pedido.relatorio` → `{porStatus:{ABERTO,CONFIRMADO,CANCELADO}, receitaCentavos}` (soma do `totalCentavos` dos CONFIRMADO); `pedido.listar {status?}` por id, `status` inválido → `ENTRADA_INVALIDA`.
""",
"taskmanager": """\
- Datas: exatamente `YYYY-MM-DDTHH:MM:SSZ`; `prazo` é opcional (ausente = `null`). Tarefa: `{id,titulo,prioridade,prazo,status,dependencias}` (dependências na ordem de inclusão). `tarefa.dependencia {id:A, dependeDe:B}` significa A depende de B e devolve A.
- `dependencia`: auto dependência → `ENTRADA_INVALIDA`; repetida → `DUPLICADO`; tarefa A não PENDENTE → `CONFLITO`; ciclo (direto ou indireto) → `CONFLITO`; IDs inexistentes → `NAO_ENCONTRADO`.
- `tarefa.status`: só a sequência PENDENTE → EM_ANDAMENTO → CONCLUIDA; salto, reversão ou repetição → `CONFLITO`; **concluir** exige todas as dependências CONCLUIDA (iniciar não exige); status desconhecido → `ENTRADA_INVALIDA`.
- `tarefa.prioridade` e `tarefa.prazo` em tarefa CONCLUIDA → `CONFLITO`. `tarefa.atrasadas {agora}`: não concluídas com `prazo < agora` (estrito), por prazo e id; `agora` ISO válido obrigatório.
- `tarefa.ordenar` → lista de IDs das não concluídas. Em cada passo os elegíveis são as tarefas cujas dependências não concluídas já foram emitidas; escolha: maior prioridade, menor prazo (`null` por último), menor id.
- `tarefa.relatorio` → `{porStatus:{PENDENTE,EM_ANDAMENTO,CONCLUIDA}, bloqueadas}` (bloqueada = não concluída com ao menos uma dependência não CONCLUIDA). `tarefa.listar {status?}` por id.
""",
"accesscontrol": """\
- Respostas: usuário `{id,nome,ativo}`; papel `{id,nome}`; `papel.conceder|revogar` → `{papelId,recurso,acao}`; `usuario.atribuir|removerPapel` → `{usuarioId,papelId}`; `usuario.papeis` → `[{id,nome}]` por id; `acesso.verificar` → `{permitido}`; `acesso.permissoes` → `[{recurso,acao}]` únicos, por recurso e ação.
- `acesso.verificar` com usuário inexistente ou inativo → `{permitido:false}` (nunca erro por usuário ausente); `acesso.permissoes` de usuário inexistente → `NAO_ENCONTRADO`. `recurso` e `acao` são strings não vazias.
- Wildcard: qualquer `recurso` ou `acao` que **contenha** `*` → `ENTRADA_INVALIDA` ao conceder. Correspondência exata e sensível a caixa.
- `papel.revogar` de permissão não concedida e `usuario.removerPapel` sem associação → `NAO_ENCONTRADO`. `usuario.ativar {id, ativo:boolean}` devolve o usuário.
- `auditoria.listar` → lista `{seq,tipo,…,resultado}` com `seq` 1, 2, 3… consecutivo. Tipos e campos: `concessao`/`revogacao` `{papelId,recurso,acao}`; `atribuicao`/`remocao` `{usuarioId,papelId}`; `ativacao` `{usuarioId,ativo}`; `verificacao` `{usuarioId,recurso,acao}`. `resultado` = `"OK"` nas mudanças e `"PERMITIDO"`/`"NEGADO"` nas verificações (inclusive usuário ausente ou inativo). Só operações bem-sucedidas geram registro. A auditoria não contém nomes de usuário, senhas nem qualquer campo além dos listados.
""",
"loganalyzer": """\
- Registro: `{timestamp,level,source,message}`; `timestamp` exatamente `YYYY-MM-DDTHH:MM:SSZ`; `level` ∈ `DEBUG,INFO,WARN,ERROR` (maiúsculas); `source` e `message` strings não vazias. Campos extras são ignorados e não preservados.
- `logs.importar {id,jsonl}` → `{id, registros}` (`registros` = número inteiro de registros importados); linhas em branco são ignoradas; linha que não seja objeto JSON válido **ou** registro inválido → `ENTRADA_INVALIDA` sem criar dataset; ID repetido → `DUPLICADO`; texto vazio → dataset com 0 registros.
- `logs.validar {jsonl}` → `{valido,erros:[{linha,motivo}]}`; `linha` é o número físico 1-based (linhas em branco contam), um erro por linha inválida; `jsonl` não string → `ENTRADA_INVALIDA`.
- Registros devolvidos: `{indice,timestamp,level,source,message}`, `indice` 0-based na ordem de importação. `logs.filtrar`: `level` válido; `source` por igualdade; `de`/`ate` ISO válidos com intervalo `[de,ate)`; `texto` substring sem distinção de caixa em `message` (`""` casa tudo); filtros em AND; ordem de entrada.
- `logs.agrupar` → `[{chave,contagem}]` por chave; `logs.erros` → `{total,registros}`; `logs.padroes` → `{total, porSource:[{source,contagem}]}` (registros que casam, não ocorrências; `texto` string não vazia); dataset inexistente → `NAO_ENCONTRADO`.
- `logs.anomalias` → `[{source,inicio,fim,contagem}]` por `inicio` e `source`; janelas `[k·J, (k+1)·J)` em minutos desde o epoch UTC; `janelaMinutos` e `limiar` inteiros positivos; sinaliza contagem ≥ limiar.
- `logs.relatorio` → `{total, porNivel:{DEBUG,INFO,WARN,ERROR}, porSource:[{source,contagem}], primeiro, ultimo}` (menor e maior timestamp, ou `null`). `logs.exportar` → `{"jsonl": texto}`: cada registro em JSON compacto (sem espaços, caracteres não ASCII preservados), chaves na ordem `timestamp,level,source,message`, cada linha terminada em `\\n`.
""",
}
