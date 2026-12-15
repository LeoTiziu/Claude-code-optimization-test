# Auditoria matemática (protocolo v1.1, seção 7; D29)

## Correções implementadas

| Item | Antes | Agora | Código | Teste |
|---|---|---|---|---|
| Média de T com ln(Y1) | média dos projetos de exp(η + s²/2) (correta para a média condicional) | idem, e a função não aceita exp(η̂) sozinho como média | `moments.lognormal_conditional` | `test_lognormal_moments_against_monte_carlo` |
| Variância de T com ln(Y1) | só σ_Z² (variação da média entre cenários Z), sem resíduo e sem variação entre projetos (D24, `optsim.log_surfaces`) | V_T,total = V_res + V_Z\|projeto + V_entre projetos, pela lei da variância total; as três parcelas são reportadas | `moments.two_level_moments`, `simv11.Estimator.token_surfaces` | `test_total_variance_two_levels_and_mc` |
| Distribuição de Z | níveis −1/0/+1 equiprováveis e independentes, Σ_Z = diag(2/3, 2/3) fixo | perfis leve/uniforme/intenso e conjunta com ρ; μ_Z e Σ_Z por perfil; Z_rel/Z_irr | `moments.joint_weights`, `noise_profiles_report` | `test_joint_weights_preserve_marginals` |
| Qualidade | normal contínua; restrição μ_Q − 1,645 σ_Q ≥ 95 | Q_req por requisitos; evento S = {Q_req = 100}; logística com status de estimabilidade; momentos com covariância entre requisitos | `quality.*` | `test_qreq_*`, `test_logistic_*` |
| Domínio | grade contínua 41 × 41 (ótimo em 14,7 turnos, não executável) | 78 candidatos executáveis enumerados (X2 inteiro 6–18) | `simv11.domain` | `test_domain_is_executable` |
| Ausência de solução | região vazia tratada como 'sem ponto' só na elipse | todo procedimento devolve `None` (abstenção) e a fração é reportada | `simv11._choose`, `summarize` | `test_s6_has_no_feasible_point_and_shares_add_up` |
| Variância linear em Z | θ₀ + d'x + x'D_v x | equivalência matricial × expansão e PSD de H = 2ΔΣ_ZΔ' verificadas contra Hessiana numérica | `robust.variance_quadratic`, `moments.hessian_audit` | `test_variance_matrix_equals_expansion_and_psd_hessian` |

## D24/L21: o que o código anterior otimizava

No ótimo verdadeiro do cenário S1 (x = [1.0, 0.16666666666666666, -1.0]), a variância usada por D24 é 0,3527 (M tokens)², enquanto V_T,total = 3,4527: o resíduo responde por 2,7 %, a variação por Z dentro do projeto por 10,9 % e a variação entre projetos por 86,4 %. Os números vêm da verdade SIMULADA (âncoras do piloto), não de dados reais; servem para mostrar que σ_Z sozinho subestima a dispersão operacional. Na formulação principal passa a valer V_T,total; σ_Z continua reportado. A incerteza dos coeficientes não é somada a essa variância: ela é tratada na camada de risco (banda simultânea, confirmação).

## Convexidade das funções realmente otimizadas (escala original)

- Prova algébrica (escala modelada, ruídos lineares, Σ_Z fixo, resíduo constante): H_σ² = 2ΔΣ_ZΔ' ⪰ 0 e H_μ = 2B. Vale só sob essas hipóteses.
- μ_T(x1, x2) na escala original (verdade S1, c padrão), Hessiana numérica em grade 3 × 3: classes ['indefinite'].
- V_T,total(x1, x2): classes ['indefinite'].
- Evidência local/numérica, não prova global. Como X2 e c são discretos e X1 está restrito a 3 níveis, o otimizador enumera o domínio e não depende de convexidade; a convexidade da variância na escala ln não se transfere automaticamente para a escala original (`test_lognormal_mean_hessian_is_not_the_regression_hessian`).
- A restrição esférica (D25) não é usada para corrigir viabilidade estatística: ela não resolveu a L20 e pode excluir ótimos.

## Hipóteses declaradas

- Erro condicional normal na escala ln (alternativa sem normalidade: fator de smearing, `moments.smearing_factor`, só para a média).
- Variância residual constante ou função explícita de X2 (heterocedasticidade só com replicações e adequação; S4 testa a robustez).
- Covariância residual entre respostas não é fabricada: `robust.response_covariance` exige Σ_e fornecida; com dados atuais ela é `not_estimable`.
