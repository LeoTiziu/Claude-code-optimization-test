# Portaria de modelos (D33): aplicaÃ§Ã£o aos dados disponÃ­veis

CritÃ©rios: PORTARIA-v1 (provisória; congelar antes da campanha de modelagem) (`morsm/portaria.py`, fixados antes desta aplicaÃ§Ã£o).

| Caso | Classe | Resposta | Finalidade | Veredito | Motivo |
|---|---|---|---|---|---|
| pilot_lnY1 | pilot | ln(Y1) | optimization | **insufficient_evidence** | modelo não estimável: matriz de regressão sem posto completo (7 < 23): termos não estimáveis |
| pilot_success | pilot | sucesso (Q_req = 100) | optimization | **insufficient_evidence** | resposta constante: sem falhas ou sem sucessos |
| sim_lnT_full | simulated | ln(T) simulado | optimization | **fit_for_optimization** | todos os critérios PORTARIA-v1 atendidos (ver avisos e limitações) |
| sim_lnT_reduced | simulated | ln(T) simulado, modelo reduzido | optimization | **fit_for_optimization** | todos os critérios PORTARIA-v1 atendidos (ver avisos e limitações) |
| sim_lnT_new_project | simulated | ln(T) simulado, alvo projeto inÃ©dito | optimization | **insufficient_evidence** | sem validação externa ao ajuste ou R2_cv <= 0 |
| sim_success | simulated | sucesso simulado | optimization | **fit_for_exploration** | eventos por parâmetro 0.36 < 2.0; sem ganho sobre a taxa-base no projeto excluído; inclinação de calibração fora da faixa ou não estimável |

## Detalhes da validaÃ§Ã£o por projeto excluÃ­do

- sim_lnT_full: R2_cv = -0.368, R2_cv_within_project = 0.8893, RMSE_cv = 0.4185, pi_coverage = 0.3281, pi_coverage_within_project = 0.9844, max_abs_group_bias_over_rmse = 1.374, variance_ratio_observed_over_predicted = 42.18, rank_stability = 1
  - avisos: 6 observação(ões) com Cook > 4/n
- sim_lnT_reduced: R2_cv = -0.3596, R2_cv_within_project = 0.8992, RMSE_cv = 0.4172, pi_coverage = 0.25, pi_coverage_within_project = 0.9375, max_abs_group_bias_over_rmse = 1.376, variance_ratio_observed_over_predicted = 67.32, rank_stability = 0.75
  - avisos: 3 observação(ões) com Cook > 4/n
- sim_lnT_new_project: R2_cv = -0.368, R2_cv_within_project = 0.8893, RMSE_cv = 0.4185, pi_coverage = 0.3281, pi_coverage_within_project = 0.9844, max_abs_group_bias_over_rmse = 1.374, variance_ratio_observed_over_predicted = 42.18, rank_stability = 1
  - avisos: 6 observação(ões) com Cook > 4/n
- sim_success: brier = 0.06603, brier_base_rate = 0.06011, brier_skill = -0.09841, log_loss = 0.3108, calibration_in_the_large = 0.005294, calibration_slope = -0.7327

## Leitura

- Piloto real: 8 ensaios em 2 configuraÃ§Ãµes por projeto nÃ£o estimam o modelo do arranjo combinado, e o sucesso Ã© constante (8/8): nenhum modelo real pode ir para a otimizaÃ§Ã£o. Ã‰ o resultado esperado e fica registrado.
- RÃ©plica simulada: mostra o funcionamento da portaria; nÃ£o Ã© resultado empÃ­rico. Com dados reais, o relatÃ³rio do analisador estatÃ­stico (`analise_estatistica.py --uso otimizacao`) Ã© exigido e entra no veredito.
