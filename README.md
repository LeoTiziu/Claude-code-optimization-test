# MORSM-AI

**Multi-Objective Robust Response Surface Methodology for AI coding agents.**
Laboratório experimental para escolher configurações operacionais de agentes de
programação (Claude Code; Codex como adaptador futuro) que reduzam o consumo
médio de tokens e sua variabilidade sem perder qualidade funcional, usando
arranjos combinados (controle × ruído), superfícies de média e variância e
otimização multiobjetivo robusta.

> Estado: **Fase 0 (infraestrutura), 8 benchmarks validados**. Nenhum experimento com IA foi executado.
> Não há resultados empíricos neste repositório. Ver `PROGRESS.md`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `morsm/` | motor matemático e infraestrutura (Python) |
| `benchmarks/development/` | projetos do grupo A (modelagem): contrato público, tarefas T01–T10, starter |
| `benchmarks/holdout/` | grupo B (validação externa): preparado; resultados reservados ao processo de ajuste |
| `evaluator/` | casos independentes congelados (SHA-256), referências protegidas, toolchain TS |
| `telemetry/hooks/` | hook de ensaio (telemetria, limite de chamadas, caminhos protegidos) |
| `scripts/` | inspeção do ambiente, validação de benchmarks |
| `MORSM-AI_prompts_experimentais/` | pacote normativo v1.0 (8 prompts, schema de resultados) — protegido dos ensaios |
| `results/` | resultados por ensaio no schema do pacote (vazio até haver ensaios) |
| `reports/` | relatórios gerados (ambiente, validação) |
| `tests/` | testes do próprio framework |

## Módulos do motor (`morsm/`)

- `terms`, `rsm`: modelos polinomiais, OLS, ANOVA, R², R² de predição (PRESS), VIF, falta de ajuste, Breusch-Pagan, Cook, validação cruzada por projeto.
- `robust`: média, variância (incl. ruído quadrático e média de ruído não nula), forma quadrática da variância, Hessianas, decomposição da variância, covariância multivariada.
- `convexity`: classificação por autovalores, ponto estacionário, Hessiana numérica.
- `design`: arranjo combinado D/Ds/I-ótimo com blocos, réplicas, aleatorização, aliasing e diagnósticos.
- `optimize`: Pareto, desirability, ε-restrito, μ+λσ, restrição probabilística, CVaR, NSGA-II (pymoo), hipervolume.
- `inference`: não inferioridade com bootstrap por workload; Holm.
- `generalization`: domínio de validade (limites, categorias, Mahalanobis com Ledoit-Wolf).
- `static`, `adaptive`: congelamento com SHA-256; prequential, EWMA, CUSUM, RLS, champion-challenger, rollback.
- `telemetry`, `runner`, `budget`, `db`, `evaluate`: coleta deduplicada, executor dry-run, orçamento autorizado, SQLite, avaliador independente.

## Uso

```powershell
python -m venv --system-site-packages .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
cd evaluator\toolchain; npm ci; cd ..\..
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\validate_benchmarks.py
```

## Integridade científica

Dados simulados existem só em testes (`data_class = fixture/simulated`). Nenhum
número deste repositório é resultado experimental até que `EXPERIMENT_STATUS.csv`
registre ensaios reais concluídos.
