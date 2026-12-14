# MORSM-AI — instruções para agentes (Codex e outros)

Mesmas regras de `CLAUDE.md`. Resumo:

1. Especificação: `PROMPT MESTRE.md`. Estado: `PROJECT_STATE.json`, `NEXT_ACTIONS.md`.
2. Testes: `python -m pytest -q` no venv `.venv`.
3. Sem chamadas experimentais à IA sem autorização de orçamento em `config/authorizations/`.
4. Não ler nem alterar `evaluator/reference_solutions` e `evaluator/independent_tests` durante ensaios.
5. Separar dados reais, simulados, piloto, modelagem e validação (`data_class`).
6. Grupo B (holdout) nunca ajusta o modelo Static.

7. Retomada automática: veja a seção homônima em CLAUDE.md (mesmos limites).
