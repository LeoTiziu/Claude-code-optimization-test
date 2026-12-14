# MORSM-AI — instruções operacionais

Laboratório de pesquisa. Especificação completa: `PROMPT MESTRE.md` (leia só a seção necessária).
Estado para retomar: `PROJECT_STATE.json`, `NEXT_ACTIONS.md`, `DECISIONS.md`, `reports/environment/limitations_register.md`.

- Python: `.venv\Scripts\python.exe`. Testes: `.venv\Scripts\python.exe -m pytest -q`.
- Validar benchmarks: `.venv\Scripts\python.exe scripts\validate_benchmarks.py`.
- CLI do projeto: `.venv\Scripts\python.exe -m morsm.cli <comando>`.
- Nunca chame a IA em ensaios sem `config/authorizations/<fase>.json` com `"authorized": true` criado pelo usuário. O executor é dry-run por padrão.
- Nunca leia `evaluator/reference_solutions` nem `evaluator/independent_tests` a partir de um ensaio. Alterou teste? Rode `build_manifest` só antes do congelamento e registre em DECISIONS.md.
- Dados: `data_class` sempre preenchido (real, simulated, pilot, modeling, internal/external_validation, adaptive_learning, fixture). Simulado nunca vira resultado.
- Grupo B (`benchmarks/holdout`) nunca entra no ajuste do Static.
- Modelo ajustado a dados reais passa pelo analisador estatístico (`analise_estatistica.py`) antes de otimizar ou escrever.
- Atualize PROGRESS.md, NEXT_ACTIONS.md e PROJECT_STATE.json ao fechar uma fase.

## Retomada automática (autorizada pelo usuário em 2026-12-14)

Ao iniciar ou ser reativado por rotina agendada: leia `PROJECT_STATE.json` e `NEXT_ACTIONS.md` e continue a próxima ação **local** pendente sem perguntar.
Limites: só trabalho local e determinístico; nunca chamar a IA em ensaios nem executar fase com agente real sem `config/authorizations/<fase>.json` com `"authorized": true` criado pelo usuário; não alterar autenticação; não inventar dados, referências ou números; pytest e `scripts/validate_benchmarks.py` com saída real antes de cada commit; ao fim de cada etapa atualizar PROGRESS.md/NEXT_ACTIONS.md/PROJECT_STATE.json e fazer commit + push (origin main) com a linha Co-Authored-By. Sem item local pendente: responder "sem pendências locais".
Rotina de sessão (CronCreate, só enquanto a sessão estiver aberta): hora cheia + 17 min; recriar se a sessão for reaberta.