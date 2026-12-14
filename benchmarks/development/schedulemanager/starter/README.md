# ScheduleManager

Biblioteca TypeScript de agendamentos, sem dependências de execução.

- Código público: `src/schedule.ts` (mantenha as assinaturas exportadas).
- Só sintaxe TypeScript apagável: sem `enum`, `namespace` nem propriedades de parâmetro no construtor.
- Testes próprios (opcionais): `node --test` executa arquivos `*.test.ts` diretamente (Node 22.6+).
- Verificação de tipos: `npx tsc --noEmit` (requer `npm install`).

As regras de negócio chegam nas tarefas. Toda regra informada continua valendo
nas tarefas seguintes, salvo alteração explícita.
