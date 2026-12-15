# Auditoria do avaliador e da qualidade (protocolo v1.1, seção 6; D28)

Todos os snapshots dos ensaios concluídos foram reavaliados com o avaliador v2 congelado (`scripts/rescore_pilot.py`, sem IA); os resultados v1 ficam preservados em `result.json`/`tests.csv` e os v2 em `result_v2.json`/`tests_v2.csv`.

| Ensaio | Aval. | Q_req (%) | Q_case executados (%) | Q_case operacional (%) | Cobertura | Críticos | Retenção (%) | Prontidão | Q_req = 100 | Sucesso (WS-v1) | Requisitos reprovados |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PILOT-03 | v1 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-03 | v2 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-08 | v1 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-08 | v2 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-06 | v1 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-06 | v2 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-07 | v1 | — | — | — | — | None | — | None | None | None | — |
| PILOT-01 | v1 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-01 | v2 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-05 | v1 | — | — | — | — | None | — | None | None | None | — |
| PILOT-05-R1 | v1 | 87,5 | 95,0 | 95,0 | 1,000 | True | 100,0 | False | False | False | F01 |
| PILOT-05-R1 | v2 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-REF | v1 | — | — | — | — | None | — | None | None | None | — |
| PILOT-REF-R1 | v1 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-REF-R1 | v2 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-02 | v1 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-02 | v2 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-04 | v1 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |
| PILOT-04 | v2 | 100,0 | 100,0 | 100,0 | 1,000 | True | 100,0 | True | True | True | — |

## Achados

- Com o avaliador v2, 8 de 8 ensaios concluídos atingem o evento de sucesso (Q_req = 100, críticos, cobertura e prontidão).
- PILOT-05-R1: o v1 registrou Q_req = 87,5 (F01 reprovado por ambiguidade de contrato, falso negativo corrigido em D21); o v1 é preservado e a correção não foi feita para favorecer tratamento: a mesma regra v2 foi aplicada a todos os snapshots.
- PILOT-07 (interrompido em T01), PILOT-05 e PILOT-REF (bloqueios de assinatura) não têm snapshot final avaliável: qualidade `not_observed`, não imputada como aprovação.
- Efeito teto: zero falhas nos ensaios concluídos ⇒ a regressão logística do sucesso é `not_estimable` com estes dados. Para referência apenas, 8/8 sucessos dariam limite exato inferior unilateral de 95 % de 0,6877 SE os ensaios fossem Bernoulli iid, o que não são (projetos, configurações e avaliadores diferentes): não é estimativa de confiabilidade.
- Q_case tem resolução de 2,5 p.p. com 40 casos; casos não executados são contados à parte (cobertura) e só a versão operacional os trata como insucesso.
- Os workloads atuais não produzem falhas observáveis: a seção 6.1 (extensões de manutenção em dois benchmarks A, níveis restritivos de turnos no minipiloto) é pré-requisito para modelar o sucesso. Não foi feita nenhuma alteração em P05–P08.
