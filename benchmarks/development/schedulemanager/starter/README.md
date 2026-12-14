# ScheduleManager

Aplicação CLI. Cada processo recebe uma solicitação JSON em stdin e responde com um objeto JSON em stdout.

- Execução: `node dist/cli.js --data PATH`
- Verificação: `npm run build` (gera `dist/cli.js`) e `npm test`
- Infraestrutura do CLI (`cli`, `errors`) já fornecida; implemente o domínio em `src/domain.ts`.

As regras de negócio chegam nas tarefas. Toda regra informada continua valendo nas tarefas seguintes.
