# RouteOptimizer

Biblioteca Python (3.11+) de grafos e rotas, **só biblioteca padrão**.

- Código público: pacote `routeoptimizer` (`routeoptimizer/core.py`); mantenha nomes e assinaturas.
- Erros: sempre `RouteError` com o atributo `code` combinado nas tarefas.
- Funções que transformam tabelas devolvem uma `Table` nova e não alteram a de entrada.
- Testes próprios (opcionais): `python -m pytest` (instale pytest se quiser) ou `python -m unittest`.

As regras chegam nas tarefas. Toda regra informada continua valendo nas tarefas
seguintes, salvo alteração explícita.
