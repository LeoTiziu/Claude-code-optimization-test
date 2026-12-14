# Decisões metodológicas e de engenharia

Formato: ID · data · decisão · motivo · status (provisória/congelada). Decisões
provisórias devem ser congeladas antes da campanha confirmatória.

- **D01** · 2026-12-14 · Métrica primária **Y1 = Σ por requisição única da API (input + cache_creation_input + cache_read_input + output)**, incluindo subagentes; secundárias Y1_uncached (sem leitura de cache) e output. · Única métrica que cobre todo o processamento; a leitura de cache domina o total (nesta sessão: 130 273 de 134 846 tokens numa requisição), por isso Y1_uncached é reportada junto. · **provisória** (decidir com o usuário qual vai para a hipótese principal).
- **D02** · 2026-12-14 · Fonte primária de tokens = transcript JSONL, deduplicado por `requestId`. OTel e JSON de resultado só reconciliam. · Campos confirmados localmente; JSON de resultado não documentado (L09). · provisória.
- **D03** · 2026-12-14 · Tarefas de um workload = chamadas `claude -p` encadeadas (`--session-id`, depois `--resume`). · Histórico acumula de fato; permite compactação e medir retenção. · provisória.
- **D04** · 2026-12-14 · X2 operacionalizado como limite de chamadas de ferramenta por hook (L01). · `--max-turns` não confirmado. · provisória.
- **D05** · 2026-12-14 · Requisitos revelados ao longo das tarefas (não no starter); testes finais cobrem todos. · Mede retenção (Y4) com testes de requisitos antigos. · congelada para StockManager v1.0.
- **D06** · 2026-12-14 · Q agrupado por requisito com pesos iguais (1) e requisitos críticos marcados; teste não executado ≠ reprovado. · Seção 14. · provisória (pesos congelam com os testes).
- **D07** · 2026-12-14 · Projetos do grupo B (holdout) só serão construídos depois de congelar o protocolo de modelagem; nunca entram no ajuste do Static (`static.freeze` recusa `contains_holdout`). · Evita contaminação e prioriza o caminho crítico até o piloto. · provisória.
- **D09** · 2026-12-14 · CAD da Fase 2 escolhido pelo critério **Ds** (interesse: interações X×Z e c×Z), regra pré-especificada em `morsm/plan.py`. Contrapartida registrada: alias máximo 2,49 com termos omitidos (Z², Z1·Z2, X1·X2·Z1), contra 1,0 no D-ótimo; o piloto deve checar curvatura em Z. · Seção 17 prioriza controle × ruído. · provisória (revisar após piloto).
- **D10** · 2026-12-14 · `tasks.json` + `requirements.json` + testes congelados são a especificação normativa de cada benchmark; `spec.md` (só StockManager) é resumo para leitura humana. · Evita duas fontes divergentes. · congelada.
- **D08** · 2026-12-14 · Workspaces dos ensaios fora do repositório (`~/.morsm_runs` ou `MORSM_WORKSPACES`); `runner.prepare_workspace` recusa caminho dentro do repositório. · Pasta separada não basta (seção 14), mas evita leitura acidental; isolamento real exigido antes da Fase 2 (L06). · congelada.
