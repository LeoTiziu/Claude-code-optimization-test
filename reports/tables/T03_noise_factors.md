<!-- {"table": "T03_noise_factors", "generator": "scripts/make_static_artifacts.py", "inputs_sha256_prefix": "a378c2d1338577a4", "inputs": ["config\\noise.yaml"], "data_kind": "design/config (sem resultados experimentais)"} -->
| Code | Factor | -1 | 0 | +1 | Unit | Mechanism |
|---|---|---|---|---|---|---|
| Z1 | Histórico inicial acumulado | 5000 | 25000 | 45000 | tokens (estimados) | reconstructed_history |
| Z2 | Proporção de contexto irrelevante | 0.0 | 0.25 | 0.5 | fração do histórico | parágrafos de outro domínio no histórico, com Z1 fixo |
