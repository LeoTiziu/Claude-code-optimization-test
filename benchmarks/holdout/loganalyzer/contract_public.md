# LogAnalyzer — contrato público

## 2. Projeto solicitado (contrato público)

Desenvolva **LogAnalyzer**, uma aplicação CLI pequena, completa e testável. Python 3, biblioteca padrão; starter com pacote `app/` e `app/cli.py`; entrada: `python -m app.cli --data PATH`. Testes públicos/internos com `python -m unittest discover -s tests`.

Entidades e regras do domínio: Conjunto de logs persistido por id. Registro JSONL com timestamp ISO UTC, level (DEBUG,INFO,WARN,ERROR), source, message; strings não vazias; índice de linha 0-based. Sem dados pessoais ou arquivos externos.

### Contrato comum de execução (público)

Aplicação local, sem rede, sem banco externo, sem GUI e sem credenciais. Persistir em JSON no caminho explicitamente indicado por `--data PATH`. Processar uma solicitação JSON por processo, lida de stdin, no formato `{"op":"nome.da.operacao","args":{...}}`. Escrever exatamente um objeto JSON em stdout, seguido de newline:

- sucesso: `{"ok":true,"data":...}` (exit code 0);
- erro esperado: `{"ok":false,"error":{"code":"CODIGO","message":"texto curto"}}` (exit code 1).

Códigos padronizados: `ENTRADA_INVALIDA`, `NAO_ENCONTRADO`, `DUPLICADO`, `CONFLITO`, `DADOS_CORROMPIDOS`, `SEM_ROTA` (quando aplicável), `OPERACAO_INVALIDA`. O avaliador verifica código e estrutura, não texto literal da mensagem. Operações desconhecidas retornam `OPERACAO_INVALIDA`. IDs são strings não vazias, sensíveis à caixa, fornecidos pelo chamador, salvo normalização expressamente descrita. Argumentos obrigatórios inválidos não alteram o estado; não aceitar valores booleanos como números. Listas vazias retornam `[]`; relatórios vazios retornam contagens zero e valores sem definição como null. Objetos retornados incluem os campos especificados no domínio; criação/alteração devolve o registro atualizado, listagens devolvem arrays. Definir e congelar exemplos concretos de saída antes do DOE, sem alterar a semântica deste contrato.

Arquivo inexistente representa estado inicial vazio; arquivo corrompido deve causar erro explícito sem sobrescrita. Gravações devem ocorrer apenas após todas as validações e utilizar substituição segura do arquivo (arquivo temporário no mesmo diretório e rename/replace). O benchmark é de processo único; concorrência entre escritores não é requisito. Não usar relógio real para regras que exigem data de referência: recebê-la por argumento. Ordenações de IDs e strings são lexicográficas por pontos de código Unicode, sem dependência de locale. Para respostas numéricas não monetárias, use tolerância absoluta/relativa de 1e-8 no avaliador, salvo regra distinta.

## 3. Requisitos funcionais (contrato público)

| ID | Funcionalidade | Requisito |
|---|---|---|
| F01 | Importação | logs.importar {id,jsonl}; ignorar linhas em branco; rejeitar ID repetido; cada linha não vazia deve ser objeto JSON válido; manter ordem de entrada. |
| F02 | Validação | logs.validar {jsonl}; retornar valido e erros com número de linha 1-based; verificar timestamp UTC, nível, source e message; importação falha atomicamente se inválido. |
| F03 | Filtragem | logs.filtrar {id,level?,source?,de?,ate?,texto?}; combinar AND; intervalo [de,ate); texto substring sem distinção de caixa; ordem de entrada. |
| F04 | Agrupamento | logs.agrupar {id,por}; por=level ou source; retornar chave e contagem, ordenar por chave. |
| F05 | Erros | logs.erros {id}; retornar registros ERROR na ordem original e contagem; WARN não é erro. |
| F06 | Padrões | logs.padroes {id,texto}; contar substring sem distinção de caixa por source e retornar total de registros correspondentes (não número de ocorrências na mesma mensagem); texto não vazio. |
| F07 | Anomalias | logs.anomalias {id,janelaMinutos,limiar}; por source, considerar apenas ERROR em janelas UTC fixas alinhadas ao epoch; sinalizar contagem >= limiar; parâmetros inteiros positivos; ordenar por início e source. |
| F08 | Relatório e persistência | logs.relatorio {id}; total, contagens por nível (incluir zeros), por source e primeiro/último timestamp ou null; logs.exportar {id} retorna JSONL; persistência. |

Não inventar funcionalidades adicionais que elevem o custo ou alterem os critérios. Priorizar solução mínima, correta e modular. Limites de inteiros monetários/quantitativos devem evitar overflow (em TypeScript, validar inteiros seguros inclusive nos cálculos). Não utilizar dados reais de usuários.

## Esclarecimentos congelados

- Validação de argumentos (tipo errado, campo obrigatório ausente, valor fora da faixa) → `ENTRADA_INVALIDA`; booleanos nunca valem como número; inteiros devem ser inteiros seguros.
- Campos desconhecidos em `args` são ignorados e nunca persistidos (exceto onde a operação diz que são rejeitados).
- Falha de uma operação não altera nenhum dado. Listas ordenadas por ID usam a ordem de pontos de código Unicode.
- Campos de nome plural que representam itens (ex.: `colunas`, `itens`, `dependencias`, `motivos`) são listas; campos de contagem são inteiros e assim indicados.
- Nomes e textos obrigatórios: string que não fica vazia após `trim`; o valor é guardado como recebido.
- Registro: `{timestamp,level,source,message}`; `timestamp` exatamente `YYYY-MM-DDTHH:MM:SSZ`; `level` ∈ `DEBUG,INFO,WARN,ERROR` (maiúsculas); `source` e `message` strings não vazias. Campos extras são ignorados e não preservados.
- `logs.importar {id,jsonl}` → `{id, registros}` (`registros` = número inteiro de registros importados); linhas em branco são ignoradas; linha que não seja objeto JSON válido **ou** registro inválido → `ENTRADA_INVALIDA` sem criar dataset; ID repetido → `DUPLICADO`; texto vazio → dataset com 0 registros.
- `logs.validar {jsonl}` → `{valido,erros:[{linha,motivo}]}`; `linha` é o número físico 1-based (linhas em branco contam), um erro por linha inválida; `jsonl` não string → `ENTRADA_INVALIDA`.
- Registros devolvidos: `{indice,timestamp,level,source,message}`, `indice` 0-based na ordem de importação. `logs.filtrar`: `level` válido; `source` por igualdade; `de`/`ate` ISO válidos com intervalo `[de,ate)`; `texto` substring sem distinção de caixa em `message` (`""` casa tudo); filtros em AND; ordem de entrada.
- `logs.agrupar` → `[{chave,contagem}]` por chave; `logs.erros` → `{total,registros}`; `logs.padroes` → `{total, porSource:[{source,contagem}]}` (registros que casam, não ocorrências; `texto` string não vazia); dataset inexistente → `NAO_ENCONTRADO`.
- `logs.anomalias` → `[{source,inicio,fim,contagem}]` por `inicio` e `source`; janelas `[k·J, (k+1)·J)` em minutos desde o epoch UTC; `janelaMinutos` e `limiar` inteiros positivos; sinaliza contagem ≥ limiar.
- `logs.relatorio` → `{total, porNivel:{DEBUG,INFO,WARN,ERROR}, porSource:[{source,contagem}], primeiro, ultimo}` (menor e maior timestamp, ou `null`). `logs.exportar` → `{"jsonl": texto}`: cada registro em JSON compacto (sem espaços, caracteres não ASCII preservados), chaves na ordem `timestamp,level,source,message`, cada linha terminada em `\n`.
