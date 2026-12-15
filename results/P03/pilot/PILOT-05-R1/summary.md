# PILOT-05-R1 — P03 (pilot, dados real)

- status: completed · tarefas corretas: 0/10 · qualidade: 87.5 · prontidão: 0 · retenção: 100.0
- testes: 38 aprovados, 2 reprovados, 0 não executados de 40; críticos 5/5
- tokens totais: 4400399 (cobertura complete); tempo: 270.7 s
- por etapa: {'T01': False, 'T02': False, 'T03': False, 'T04': False, 'T05': False, 'T06': False, 'T07': False, 'T08': False, 'T09': False, 'T10': False}

Motivos de dados ausentes:
- tokens_marginal: exige checkpoint inicial definido no protocolo
- tokens_compaction: evento de compactação sem consumo observável
- tokens_skill: skill não usada neste ensaio
- tokens_final_response: não extraído do transcript nesta versão
- ctc: CTC: denominador zero
- rework_count: evento de retrabalho a definir no piloto
- cost_usd: assinatura Pro: sem custo por token; custo equivalente não estimado

Notas:
- x1_context_tokens observado = estimativa chars/4 do bloco X1; efetivo a medir pelo cache da 1a requisição
