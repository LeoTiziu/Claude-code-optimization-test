# Protocolo MORSM-AI v1.1 (RASCUNHO, não congelado)

Estado em 2026-12-15. Congela com hash e data somente depois que o usuário aprovar as decisões confirmatórias marcadas **[usuário]**. Decisões técnicas: D27–D31 em `DECISIONS.md`.

## 1. Unidade experimental e dados

- Ensaio = um workload (T01–T10) de um projeto do grupo A, numa configuração (X1, X2, c) e num cenário de ruído (Z1, Z2). Um workload reduzido é outra unidade; seus tokens não se somam aos de workloads completos.
- Classes: `real`, `pilot`, `simulation`, `fixture`, `development_confirmation`, `external_static`, `adaptive_prospective`. Simulado nunca vira resultado empírico.
- Toda tentativa entra no custo operacional (falhas, truncamentos, bloqueios); comparações de pares exigem o mesmo workload concluído nas duas condições.

## 2. Respostas

| Resposta | Definição | Papel |
|---|---|---|
| Y1 `tokens_processed` | soma por requisição única de entrada + criação de cache + leitura de cache + saída (D01/D16) | primária histórica |
| `tokens_without_cache_read`, componentes, `tokens_output` | D27 | secundárias, reportadas em paralelo |
| `api_cost_equivalent_usd_{5m,1h}`, `tokens_equivalent_input_{5m,1h}` | preço de lista congelado (D27); limites por TTL | secundária; não mede a assinatura |
| Q_req | 100/8 · Σ S_j | histórica |
| S (sucesso) | WS-v1: Q_req = 100, críticos, cobertura completa, prontidão (D28) | restrição principal **[usuário: congelar regra]** |
| Q_case, cobertura, retenção, prontidão | D28 | diagnósticas |
| η, CTC | com todas as tentativas; razão indefinida declarada | produtividade |

## 3. Fatores e ruídos

- X1 ∈ {1000, 2000, 3000} tokens estimados; X2 ∈ {6, …, 18} turnos inteiros (`--max-turns`; contagem realizada é diagnóstica); c ∈ {padrão, antecipada} **somente se o B4 mostrar tratamentos distintos**; caso contrário o DOE é refeito sem c.
- Ruídos: parametrização A (Z1, Z2) ou B (Z_rel, Z_irr) **[usuário: escolher após o minipiloto]**; distribuição de referência por cenários explícitos e pesos (leve, uniforme, intenso; ρ) **[usuário: perfil do Static, congelar antes do grupo B]**.

## 4. Modelos

- ln(Y1) com blocos fixos e bloco × X2 (D24); momentos na escala original por retransformação lognormal e lei da variância total; V_T,total é a dispersão da formulação principal (D29).
- Sucesso: logística ridge com diagnóstico de estimabilidade; sem falhas ⇒ `not_estimable` e a qualidade fica como restrição de confirmação, não como superfície preditiva (D28).
- Portaria por resposta e finalidade (`fit_for_exploration`, `fit_for_optimization`, `insufficient_evidence`), com validação por projeto excluído e o analisador estatístico obrigatório para dados reais.

## 5. Otimização e risco

- Domínio executável enumerado; escolha por J = μ_T + λ √V_T,total (λ = 1 na simulação; **[usuário: λ ou ε-restrito como regra principal]**).
- Restrição L_{1−δ}[p_s] ≥ p_min com p_min = 0,95 e 1 − δ = 0,95 como metas **candidatas**. A simulação v1.1 (D30) mostrou que, com 64 (+24) corridas e a fronteira perto de 0,95, só a confirmação independente ou a abstenção controlam soluções falsas, com disponibilidade de 6,6–15,6 %. **[usuário: aceitar abstenção, ampliar informação perto da fronteira, ou rever p_min — antes de dados confirmatórios]**.
- Sem candidato viável: `no_validated_candidate`, mantém-se o baseline.

## 6. Confirmação e não inferioridade

- Corridas novas no grupo A sob regra pré-registrada (na simulação: 24 corridas, 0 falhas; P(aceitar | p = 0,95) ≈ 0,29). Isso não demonstra p ≥ 0,95: 24/24 dá limite inferior exato de 0,883; seriam necessários 59/59 para 0,95 sob Bernoulli iid.
- Não inferioridade da qualidade média: H0: D ≤ −Δ, Δ = 2 p.p. candidata **[usuário: justificar e congelar Δ]**; pergunta distinta da meta de confiabilidade.

## 7. Pré-requisitos ainda abertos

- Isolamento (L06) não aprovado; campanha confirmatória suspensa.
- Teto de qualidade (L23) e erro puro de 3 g.l. (L22): o DOE é revisto depois do minipiloto.
- Nenhuma autorização de orçamento vigente cobre o minipiloto (saldo 618.379 tokens).
