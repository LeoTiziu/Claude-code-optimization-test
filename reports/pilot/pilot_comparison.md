# Piloto — comparação descritiva (n = 1 por configuração; sem inferência)

| run_id | evaluator | project | x1 | x2_max_turns | z1 | z2_pct | tokens_total | tokens_uncached | cache_read | cache_creation | output | requests | first_request_cache_creation | tasks_correct | quality_pct | retention_pct | critical | elapsed_s | eta_per_million | max_turns_observed | per_task_sum_matches |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PILOT-01 | v2 | P03 | 2000 | 12 | 25000 | 25.0 | 4150140 | 189456 | 3960684 | 156462 | 32912 | 31 | 112750 | 10 | 100.0 | 100.0 | 5/5 | 256.4 | 2.41 | 13 | True |
| PILOT-05-R1 | v2 | P03 | None | None | 25000 | 25.0 | 4400399 | 144678 | 4255721 | 106451 | 38141 | 33 | 58011 | 10 | 100.0 | 100.0 | 5/5 | 270.7 | 2.273 | 12 | True |
| PILOT-REF-R1 | v2 | P03 | None | None | None | None | 4175621 | 112822 | 4062799 | 71684 | 41030 | 44 | 16217 | 10 | 100.0 | 100.0 | 5/5 | 291.4 | 2.395 | 14 | True |
