# DataAnalyzer — contrato público

## 2. Projeto solicitado (contrato público)

Desenvolva **DataAnalyzer**, uma aplicação CLI pequena, completa e testável. Python 3, biblioteca padrão; starter com pacote `app/` e `app/cli.py`; entrada: `python -m app.cli --data PATH`. Testes públicos/internos com `python -m unittest discover -s tests`.

Entidades e regras do domínio: Dataset persistido por id, cabeçalho único e linhas com campos texto ou null; coluna numérica interpretada sob demanda. CSV UTF-8, delimitador vírgula, primeira linha cabeçalho, RFC 4180; sem dependências externas obrigatórias. Valores numéricos finitos, ponto decimal.

### Contrato comum de execução (público)

Aplicação local, sem rede, sem banco externo, sem GUI e sem credenciais. Persistir em JSON no caminho explicitamente indicado por `--data PATH`. Processar uma solicitação JSON por processo, lida de stdin, no formato `{"op":"nome.da.operacao","args":{...}}`. Escrever exatamente um objeto JSON em stdout, seguido de newline:

- sucesso: `{"ok":true,"data":...}` (exit code 0);
- erro esperado: `{"ok":false,"error":{"code":"CODIGO","message":"texto curto"}}` (exit code 1).

Códigos padronizados: `ENTRADA_INVALIDA`, `NAO_ENCONTRADO`, `DUPLICADO`, `CONFLITO`, `DADOS_CORROMPIDOS`, `SEM_ROTA` (quando aplicável), `OPERACAO_INVALIDA`. O avaliador verifica código e estrutura, não texto literal da mensagem. Operações desconhecidas retornam `OPERACAO_INVALIDA`. IDs são strings não vazias, sensíveis à caixa, fornecidos pelo chamador, salvo normalização expressamente descrita. Argumentos obrigatórios inválidos não alteram o estado; não aceitar valores booleanos como números. Listas vazias retornam `[]`; relatórios vazios retornam contagens zero e valores sem definição como null. Objetos retornados incluem os campos especificados no domínio; criação/alteração devolve o registro atualizado, listagens devolvem arrays. Definir e congelar exemplos concretos de saída antes do DOE, sem alterar a semântica deste contrato.

Arquivo inexistente representa estado inicial vazio; arquivo corrompido deve causar erro explícito sem sobrescrita. Gravações devem ocorrer apenas após todas as validações e utilizar substituição segura do arquivo (arquivo temporário no mesmo diretório e rename/replace). O benchmark é de processo único; concorrência entre escritores não é requisito. Não usar relógio real para regras que exigem data de referência: recebê-la por argumento. Ordenações de IDs e strings são lexicográficas por pontos de código Unicode, sem dependência de locale. Para respostas numéricas não monetárias, use tolerância absoluta/relativa de 1e-8 no avaliador, salvo regra distinta.

## 3. Requisitos funcionais (contrato público)

| ID | Funcionalidade | Requisito |
|---|---|---|
| F01 | Importação | dados.importar {id,csv}; csv é texto; preservar ordem das linhas; rejeitar ID duplicado; vazio ou NA (após trim, sem distinção de caixa) vira null. |
| F02 | Validação | dados.validar {id,colunas}; retornar colunasAusentes e valido; rejeitar cabeçalhos vazios/duplicados e linhas com largura errada na importação. |
| F03 | Ausentes | dados.ausentes {id}; retornar total por coluna, ordem do cabeçalho. |
| F04 | Limpeza | dados.limpar {id,colunas,modo}; modo remover exclui linhas com null nas colunas escolhidas; modo media preenche null com média numérica de valores válidos por coluna; rejeitar coluna inexistente, não numérica ou sem valores para média; salvar atomicamente. |
| F05 | Estatística | dados.estatisticas {id,coluna}; ignorar null; rejeitar valor não numérico/não finito; retornar n,media,mediana,min,max,desvioPadraoAmostral; n=1 implica desvio null; n=0 implica estatísticas null. |
| F06 | Extremos | dados.extremos {id,coluna,limiar}; usar |(valor-media)/s| > limiar, s amostral; limiar positivo; n<2 ou s=0 resulta lista vazia; retornar índices de linha 0-based, ordem crescente. |
| F07 | Agrupamento | dados.agrupar {id,chave,coluna}; agrupar valores numéricos por chave textual (null em grupo próprio); ignorar valores null na coluna numérica; retornar chave,n,media,soma; ordenar chaves lexicamente, null por último. |
| F08 | Exportação e persistência | dados.exportar {id}; CSV na ordem original de cabeçalhos e linhas; null como campo vazio, escaping correto; dados persistem entre processos. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## Esclarecimentos congelados

- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
- CSV: UTF-8, RFC 4180 (aspas, aspas duplicadas, quebra de linha dentro de campo entre aspas). Linhas totalmente em branco são ignoradas; por isso, em dataset de **uma coluna**, escreva o valor ausente como `NA`. Sem nenhuma linha (texto vazio) → `ENTRADA_INVALIDA`; só cabeçalho é válido (0 linhas).
- Cabeçalhos valem exatamente como escritos (sem `trim`); vazio ou repetido → `ENTRADA_INVALIDA`. Valores não ausentes preservam o texto original (sem `trim`). Ausente = campo vazio ou `NA` (após `trim`, sem distinção de caixa); `NAN` não é ausente.
- Valor numérico: texto aparado que casa `^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$`; qualquer outro é não numérico.
- Respostas: `dados.importar` → `{id, colunas, linhas}` com `colunas` = lista dos nomes do cabeçalho (strings, na ordem) e `linhas` = número inteiro de linhas; `validar` → `{valido,colunasAusentes}` (ordem pedida); `ausentes` → `[{coluna,ausentes}]` na ordem do cabeçalho; `limpar` → `{linhas,removidas,preenchidas}`; `estatisticas` → `{n,media,mediana,min,max,desvioPadraoAmostral}` (desvio com n−1); `extremos` → lista de índices de linha 0-based (linha do dataset, contando linhas com ausente); `agrupar` → `[{chave,n,media,soma}]`; `exportar` → `{"csv": texto}` com `\n` em todas as linhas, inclusive a última.
- Coluna inexistente → `ENTRADA_INVALIDA`; dataset inexistente → `NAO_ENCONTRADO`. `limpar`: `colunas` é lista não vazia; `modo` ∈ {`remover`,`media`}; `media` preenche com a média da coluna escrita em texto decimal (formato livre, numericamente exato); tudo é validado antes de qualquer alteração.
- `agrupar`: grupo cujos valores são todos ausentes → `n:0, media:null, soma:0`; a coluna de valores deve ser numérica. `extremos`: `limiar` número finito > 0; desvio amostral; `n<2` ou desvio 0 → lista vazia.
