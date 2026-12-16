# Revisão humana cega — Passo 02-B (oráculos F08/F01C/F10 e ND)

Revisor: pessoa independente do autor do avaliador e dos oráculos. **Não abra `CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv` antes de terminar.**

Para cada linha de `REVISAO_CEGA_02B.csv`, compare a `saida_original` com o `gabarito` e com o `formato_exigido` e preencha, sem consultar o tratamento:

- `formato_conforme`: `sim` se a saída é exatamente no formato exigido (sem texto extra, sem cercas de Markdown); `não` caso contrário; `ND` se a saída foi cortada (`terminou_com_EOS` = False).
- `semantica`: `correta` se o conteúdo é a resposta do gabarito (para F08, matematicamente igual a sqrt(V), mesmo que escrito de outra forma); `incorreta`; `ND` se não dá para decidir (truncada, ambígua).
- `equivalente_nao_conforme`: `sim` quando o conteúdo está certo mas o formato não é o exigido (ex.: F08 escrito como `2*sqrt(3)` em vez de `sqrt(12)`).
- `observacao`: livre.

Não altere nenhuma outra coluna. As classificações automáticas anteriores não serão sobrescritas: o resultado entra num adendo próprio, lado a lado com elas, e as divergências serão discutidas item a item.
