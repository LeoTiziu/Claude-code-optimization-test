# PILOT-06 — P02 (pilot, dados real)

- status: completed · tarefas corretas: 10/10 · qualidade: 100.0 · prontidão: 1 · retenção: 100.0
- testes: 40 aprovados, 0 reprovados, 0 não executados de 40; críticos 5/5
- tokens totais: 10010125 (cobertura complete); tempo: 556.9 s
- por etapa: {'T01': True, 'T02': True, 'T03': True, 'T04': True, 'T05': True, 'T06': True, 'T07': True, 'T08': True, 'T09': True, 'T10': True}

Motivos de dados ausentes:
- tokens_marginal: exige checkpoint inicial definido no protocolo
- tokens_compaction: evento de compactação sem consumo observável
- tokens_skill: skill não usada neste ensaio
- tokens_final_response: não extraído do transcript nesta versão
- rework_count: evento de retrabalho a definir no piloto
- cost_usd: assinatura Pro: sem custo por token; custo equivalente não estimado

Notas:
- x1_context_tokens observado = estimativa chars/4 do bloco X1; efetivo a medir pelo cache da 1a requisição
