# Protocolo da simulação v1.1 (L20): registrado antes da execução

- Data: 2026-12-15. Decisão: D30. Código: `morsm/simv11.py`, `scripts/simulate_v1_1.py`.
- Classe de dado: `simulated`. Nenhum número desta simulação é resultado empírico, e nenhum vai para o artigo como evidência sobre o Claude Code.
- Os arquivos e resultados originais D23–D26 (`reports/simulation/`) ficam preservados como cenário histórico S0.

## Pergunta

Com o CAD de 64 corridas, quais procedimentos de controle de risco devolvem uma configuração executável que de fato satisfaz a restrição de sucesso p_s(X, c) ≥ p_min, e com que frequência eles se abstêm ou devolvem uma solução falsa?

## Verdades geradoras

| Cenário | Verdade | Parâmetros (ver `simv11.SCENARIOS`) |
|---|---|---|
| S0 | Simulação original (D23–D26), qualidade normal contínua hipotética; reexecutada como teste de regressão | `optsim.simulate`, semente 20261215 |
| S1 | Tokens lognormais ancorados no piloto; 8 requisitos com efeito latente de sessão (τ = 0,8) | logit base 5,2 |
| S2 | Qualidade perto do teto, falhas raras (≈ 0,4 falha esperada em 64 corridas) | logit base 7,6 |
| S3 | Fronteira informativa, interação X2 × Z2 | logit base 4,6, efeito de X2 1,8 |
| S4 | c com efeito (tokens −6 % entre níveis, qualidade +), heterocedasticidade em X2, ruídos correlacionados (perfil intenso, ρ = 0,5) | |
| S5 | Misspecificação: projeto × X1 e x1:z2 nos tokens, projeto × X2 na qualidade (todos fora dos modelos de análise) | |
| S6 | Região inviável: p_s < 0,95 em todo o domínio (máx. ≈ 0,91) | logit base 4,3 |

Tokens: média condicional ancorada em `optsim.y1_true` (piloto, n = 1 por configuração) vezes efeitos multiplicativos; resíduo lognormal com CV de 5 % e 10 % (hipóteses históricas; os pilotos sem replicação não estimam o CV).
Qualidade: Q_req gerado pelos 8 requisitos; sucesso S = {Q_req = 100}. A probabilidade verdadeira p_s é calculada por quadratura de Gauss–Hermite (40 nós), independente do ajuste.

## Domínio e alvo

- Domínio executável: X1 ∈ {1000, 2000, 3000} tokens estimados, X2 ∈ {6, 7, …, 18} turnos inteiros, c ∈ {padrão, antecipada}: 78 candidatos enumerados. O ótimo verdadeiro é calculado no mesmo domínio.
- População-alvo: os 4 projetos do grupo A com pesos iguais × distribuição de referência dos ruídos (uniforme e independente, exceto S4). Uma política para projeto inédito exigiria W ou incerteza adicional entre projetos; isso não é avaliado aqui.
- Objetivo (regra pré-especificada): minimizar J = μ_T + 1 · √V_T,total, com μ_T e V_T,total na escala original (milhões de tokens), V_T,total = resíduo + cenários Z + entre projetos.
- Restrição: L[p_s(X, c)] ≥ p_min = 0,95 (meta candidata, não aprovada).

## Procedimentos comparados

1. `plug_in`: p̂_s ≥ p_min (logística ridge do sucesso, λ = 1, intercepto livre).
2. `calibrated_margin`: p̂_s − m ≥ p_min; m calibrado em S1 e S3 com sementes separadas (alvo: ≤ 10 % de soluções falsas entre as declaradas).
3. `simultaneous_band`: limite inferior simultâneo de 95 % no domínio por bootstrap paramétrico (300 draws de N(β̂, Ĉov), máximo studentizado).
4. `plug_in+confirmation`: candidato do plug-in (ou, sem modelo estimável, o de menor J estimado) testado em 24 corridas novas; aceito somente com 0 falhas.
5. `band+confirmation`: idem com o candidato da banda.
6. `sequential_band`: mesmo orçamento (64 + 24): 24 corridas nos 4 candidatos de menor J perto da fronteira, reajuste e banda. Exploratório: os mesmos dados exploram e decidem.

Modelo de sucesso sem falhas (ou sem sucessos) nas corridas ⇒ `not_estimable` ⇒ os procedimentos 1–3 se abstêm.
Elipse de Bonferroni e esfera aparecem só no S0, como comparadores históricos.

## Critérios de desempenho (fixados antes da execução)

- C1: nos cenários com região viável não vazia (S1–S5), um procedimento só é descrito como "mitiga a L20 em simulação" se a fração de réplicas com solução falsa for ≤ 10 % em todos eles, com CV de 5 % e de 10 %.
- C2: no S6, a fração de soluções falsas deve ser ≤ 5 %.
- C3: a disponibilidade (fração de réplicas que devolvem solução verdadeiramente viável) é sempre reportada; abaixo de 20 % no S1 ou no S3 o procedimento é classificado como `conservador/abstinente`.
- Os denominadores são explícitos (réplicas totais e soluções declaradas), com erro-padrão de Monte Carlo √(p(1 − p)/n).
- Nenhum critério será relaxado depois de ver os resultados. Atender C1–C2 em simulação não valida a política empiricamente.

## Réplicas e sementes

- 500 réplicas por cenário e CV; sementes de avaliação 202612150 + 100·i; calibração da margem com 200 réplicas por cenário, semente 7_000_000.
- Erro-padrão de Monte Carlo de uma fração de 10 % com n = 500: ≈ 1,3 p.p.

## Operação da confirmação (pré-registrada)

Regra "24 corridas, 0 falhas": P(aceitar | p = 0,99) = 0,99²⁴ ≈ 0,79; P(aceitar | p = 0,95) ≈ 0,29; P(aceitar | p = 0,90) ≈ 0,08. Com 24 sucessos em 24, o limite exato inferior unilateral de 95 % é 0,05^(1/24) ≈ 0,883: a confirmação reduz o risco de solução falsa, mas não demonstra p ≥ 0,95.
