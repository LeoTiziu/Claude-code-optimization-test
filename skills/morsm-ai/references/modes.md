# Modos e parâmetros (carregar sob demanda)

## Parâmetros que a skill NÃO controla

Modelo (`--model`), esforço (`--effort`), janela de autocompactação
(`--autocompact`), hooks e configurações são definidos **antes** da sessão, pelo
middleware (`morsm.runner`). Dentro da sessão a skill só orienta comportamento.

## Parâmetros da recomendação

- `x1_context_tokens`: volume de contexto adicional que o middleware anexa (estimado).
- `x2_max_tool_calls`: limite de chamadas de ferramenta imposto por hook; `null` = sem limite.
- `c1_compaction`: `default` ou `early_structured` (exige janela >= 100k tokens na CLI atual).

## Medição do consumo da própria skill

O texto desta skill entra no contexto quando ela é carregada. Para medir, compare
os tokens de criação de cache da primeira requisição de sessões com e sem a skill
(transcript, `morsm.telemetry.parse_transcript`). Não estimar por contagem de caracteres
quando o dado do transcript estiver disponível.

## Fora do domínio

`recommend` usa limites, categorias conhecidas e distância de Mahalanobis do
modelo congelado. Fora do domínio: modo Safe, sem redução agressiva de recursos.
