# RouteOptimizer

Aplicação CLI. Cada processo recebe uma solicitação JSON em stdin e responde com um objeto JSON em stdout.

- Execução: `python -m app.cli --data PATH`
- Verificação: `python -m unittest discover -s tests`
- Infraestrutura do CLI (`cli`, `errors`) já fornecida; implemente o domínio em `app/domain.py`.

As regras de negócio chegam nas tarefas. Toda regra informada continua valendo nas tarefas seguintes.
