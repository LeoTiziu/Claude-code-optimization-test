<!-- {"table": "T02_controllable_factors", "generator": "scripts/make_static_artifacts.py", "inputs_sha256_prefix": "e903a403ad9a0ba7", "inputs": ["config\\factors.yaml"], "data_kind": "design/config (sem resultados experimentais)"} -->
| Code | Factor | Low / levels | Center | High | Controllability | Unit |
|---|---|---|---|---|---|---|
| X1 | Orçamento de contexto adicional | 1000 | 2000 | 3000 | approximate | tokens (estimados; observado = tokens de cache da 1a requisição) |
| X2 | Limite de iterações | 6 | 12 | 18 | approximate | turnos agênticos por tarefa (--max-turns; documentado, a confirmar no piloto, L14) |
| X3 | Tamanho-alvo do prompt | 150 | 450 | 750 | direct | tokens |
| X4 | Tamanho-alvo da resposta final | 100 | 300 | 500 | approximate | tokens |
| X5 | Tarefas agrupadas por solicitação | 1 | 2 | 3 | discrete | tarefas |
| X6 | Limiar de compactação | 100000 | auto | auto | approximate | tokens da janela de autocompactação |
| C1 | Política de compactação | default, early_structured, none, external_summary |  |  | categorical |  |
| C2 | Esforço de raciocínio | low, medium, high |  |  | categorical |  |
| C3 | Estrutura do prompt | free, structured |  |  | categorical |  |
| C4 | Modelo de IA | sonnet |  |  | categorical |  |
| C5 | Uso de skills | on, off |  |  | categorical |  |
| C6 | Uso de subagentes | on, off |  |  | categorical |  |
| C7 | Estratégia de seleção de arquivos | agent, middleware_list |  |  | categorical |  |
| C8 | Estratégia de verificação | none, tests, typecheck_and_tests |  |  | categorical |  |
