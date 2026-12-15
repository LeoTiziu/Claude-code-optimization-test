# Adendo versionado do Passo 01-B ao parecer 01-B (`01B-addendum-1.0.0`)

Escopo: **somente leitura** da evidência preservada; nenhuma inferência nova do modelo; o relatório aprovado e os arquivos brutos **não** foram alterados. Fonte do parecer: `MORSM_AI_PARECER_01B_AUTORIZACAO_02.md` §1. Complementa, sem substituir, o relatório de 01-B.

- Campanha lida: `local_v1_r2/01B_cuda`; relatório de 01-B (hash preservado) SHA-256 `a9d4a70f5b924d5e4a80da5b50ed38d84b1b5c8dd06b6eaad038db735ebeb616`; `simulation_raw.csv` SHA-256 `aee06af7db59f4df3748db8c0e2e7795fa2995dab14f3c317ff5c2220bd034f4`; `analysis/generations.csv` SHA-256 `6314c94e521dab1a82f73f53efed33bc9ea0dabe8ef59a24ccbb64a4087d4b92`.

- Regra de empate declarada **antes** de calcular: método co-vencedor se RMSE ≤ mínimo + max(1e-09, 1e-06·mínimo). Vitória exclusiva = um único co-vencedor.

## 1. Empates de RMSE e co-vencedores

A contagem publicada usa `idxmin`, que em empate escolhe o **primeiro método em ordem alfabética** (`dirichlet_half` < `miller_madow` < `plugin`); portanto a contagem publicada **não** é uma medida de superioridade. Contagem publicada reproduzida desta campanha:

| metric | plugin | miller_madow | dirichlet_half |
| --- | --- | --- | --- |
| H0 | 0 | 35 | 25 |
| Hcond | 2 | 46 | 12 |
| MI | 27 | 23 | 10 |

Vitórias exclusivas e participações como co-vencedor (por métrica; 60 cenários = 5 N × 4 K × 3 estruturas, cada métrica):

| metric | scenarios | plugin_exclusive | plugin_cowinner | miller_madow_exclusive | miller_madow_cowinner | dirichlet_half_exclusive | dirichlet_half_cowinner | ties_gt1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H0 | 60 | 0 | 12 | 35 | 35 | 13 | 25 | 12 |
| Hcond | 60 | 2 | 22 | 26 | 46 | 12 | 12 | 20 |
| MI | 60 | 27 | 27 | 23 | 23 | 10 | 10 | 0 |

Onde ocorrem os empates (estrutura × métrica × conjunto de co-vencedores):

| structure | metric | cowinners | scenarios |
| --- | --- | --- | --- |
| periodic | H0 | plugin;dirichlet_half | 12 |
| periodic | Hcond | plugin;miller_madow | 20 |

Leitura: os empates concentram-se nas sequências periódicas, nas quais a fase aleatória não altera a distribuição de contagens (ou o altera de modo idêntico entre métodos); ali a variabilidade entre réplicas é nula ou quase nula e dois ou mais estimadores atingem o mesmo erro. Isso é consequência da construção sintética, não evidência sobre linguagem. Nenhuma contagem aqui indica estimador universal; o desempenho depende de N, K e estrutura (decisão D16/parecer §1 e §2). Tabela completa por cenário: `addenda/rmse_cowinners.csv`.

### 1.1 Campanha 1.0.0 (a avaliada pelo parecer), `local_v1/01B_cuda`

`simulation_raw.csv` da 1.0.0 SHA-256 `aee06af7db59f4df3748db8c0e2e7795fa2995dab14f3c317ff5c2220bd034f4`: **byte a byte idêntico** ao da 1.1.0 (mesmo gerador com semente por sequência, D12; as mudanças da 1.1.0 afetaram a análise, não a simulação); portanto as contagens abaixo são as mesmas. Contagem publicada 1.0.0 (reproduz 25/35/0, 12/46/2 e 10/23/27 do parecer):

| metric | plugin | miller_madow | dirichlet_half |
| --- | --- | --- | --- |
| H0 | 0 | 35 | 25 |
| Hcond | 2 | 46 | 12 |
| MI | 27 | 23 | 10 |

Vitórias exclusivas e co-vencedores 1.0.0:

| metric | scenarios | plugin_exclusive | plugin_cowinner | miller_madow_exclusive | miller_madow_cowinner | dirichlet_half_exclusive | dirichlet_half_cowinner | ties_gt1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H0 | 60 | 0 | 12 | 35 | 35 | 13 | 25 | 12 |
| Hcond | 60 | 2 | 22 | 26 | 46 | 12 | 12 | 20 |
| MI | 60 | 27 | 27 | 23 | 23 | 10 | 10 | 0 |

## 2. Valores fora de faixa e MI negativa (preservados, sem truncamento)

Estimativas fora de [0, log2 K] e valores negativos são reportados como produzidos; o Miller–Madow pode ultrapassar log2 K (H0) e gerar MI negativa por somar correções diferentes às três entropias; **nenhum valor foi truncado retroativamente**.

| method | metric | n | below_zero | above_log2K | min_value | max_over_log2K |
| --- | --- | --- | --- | --- | --- | --- |
| dirichlet_half | H0 | 6000 | 0 | 0 | 0.597598 | 1 |
| dirichlet_half | Hcond | 6000 | 0 | 0 | 0.0014729 | 1 |
| dirichlet_half | MI | 6000 | 0 | 0 | 4.44618e-10 | 0.998527 |
| miller_madow | H0 | 6000 | 0 | 3458 | 0.590554 | 1.12084 |
| miller_madow | Hcond | 6000 | 0 | 758 | 0 | 1.09986 |
| miller_madow | MI | 6000 | 799 | 2000 | -0.159877 | 1.11089 |
| plugin | H0 | 6000 | 0 | 0 | 0.56651 | 1 |
| plugin | Hcond | 6000 | 0 | 0 | 0 | 1 |
| plugin | MI | 6000 | 0 | 0 | 4.41396e-10 | 1 |

## 3. O que o estimador Dirichlet ½ calcula

O pipeline reporta **H(p̃)**, a entropia da distribuição posterior **média** p̃_i = (n_i + ½)/(n + K/2) (marginal) ou (n_ij + ½)/(n_pares + K²/2) (conjunta). Isto **não** é a esperança posterior da entropia E[H(p) | dados] com p ~ Dirichlet(n_i + ½): por convexidade, E[H(p)] ≠ H(E[p]). Fórmula fechada (nats): E[H] = ψ(A+1) − Σ_i (α_i/A) ψ(α_i+1), com α_i = n_i + ½ e A = Σα_i; verificada por Monte Carlo (400 000 sorteios; diferença em erros-padrão na última coluna).

| counts | plugin_H | H_of_posterior_mean | posterior_expectation_of_H_closed_form | posterior_expectation_monte_carlo | mc_se | diff_closed_vs_mc_in_se |
| --- | --- | --- | --- | --- | --- | --- |
| [3, 0] | 0 | 0.543564 | 0.413035 | 0.413335 | 0.000508468 | -0.588632 |
| [5, 1, 0, 0] | 0.650022 | 1.32446 | 1.1132 | 1.11363 | 0.000547917 | -0.781432 |
| [10, 0, 0, 0, 0, 0, 0, 0] | 0 | 1.51312 | 1.25016 | 1.24968 | 0.000630986 | 0.758532 |
| [2, 2] | 1 | 1 | 0.869889 | 0.869782 | 0.000243643 | 0.437741 |

Os números do 01-B referem-se a H(p̃). Trocar por E[H | dados] seria outro estimador e exigiria outro protocolo.

## 4. Verdades periódica e Markov: processo estacionário, fase e inicialização

- **IID:** símbolos uniformes independentes; verdade H0 = Hcond = log2 K.
- **Periódico:** x_t = (t + φ) mod K, com fase φ uniforme em {0, …, K−1} sorteada **por sequência**; o processo é estacionário por mistura de fases; verdade Hcond = 0 e MI = log2 K. O sorteio da fase não altera Hcond (cada contexto tem um único sucessor), por isso vários estimadores empatam.
- **Markov:** cadeia simétrica com P(ficar) = 0,7 e P(ir a cada outro estado) = 0,3/(K−1); estado inicial uniforme (= distribuição estacionária); verdade Hcond = −0,7 log2 0,7 − 0,3 log2(0,3/(K−1)) e H0 = log2 K. As verdades referem-se ao processo estacionário; a amostra finita começa no estado sorteado e não há *burn-in*.

## 5. Decomposição da surpresa: primeira posição × restante (84 referências)

S_seq = S_first + S_rest; CE_rest = S_rest/(L − 1) **apenas para L > 1** (ND para L = 1). S_first e CE usam o gabarito e **não** são características operacionais (parecer §1). Associação por construção: CE = S_seq/L contém S_first; não é descoberta causal.

Por família:

| family | textos | L_medio | soma_S_seq | soma_S_first | soma_S_rest | participacao_1a_posicao | textos_L_maior_1 | CE_medio | CE_rest_medio_L_maior_1 | CE_rest_ND |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F01 | 4 | 3 | 103.645 | 103.533 | 0.112736 | 0.998912 | 4 | 8.63712 | 0.014092 | 0 |
| F01C | 4 | 3 | 26.7875 | 26.7736 | 0.0139174 | 0.99948 | 4 | 2.23229 | 0.00173967 | 0 |
| F02 | 12 | 3 | 0.514727 | 0.500109 | 0.0146186 | 0.971599 | 12 | 0.014298 | 0.000609109 | 0 |
| F03 | 12 | 2 | 5.55164 | 5.55054 | 0.00110491 | 0.999801 | 12 | 0.231318 | 9.20759e-05 | 0 |
| F04 | 4 | 7 | 15.012 | 13.6307 | 1.38131 | 0.907986 | 4 | 0.536142 | 0.0575545 | 0 |
| F05 | 4 | 3 | 6.97109 | 6.96845 | 0.00264529 | 0.999621 | 4 | 0.580924 | 0.000330662 | 0 |
| F06 | 4 | 5 | 37.8548 | 33.0721 | 4.78267 | 0.873657 | 4 | 1.89274 | 0.298917 | 0 |
| F07 | 12 | 1 | 50.0617 | 50.0617 | ND | 1 | 0 | 4.17181 | ND | 12 |
| F08 | 12 | 4 | 91.4278 | 58.4076 | 33.0202 | 0.638839 | 12 | 1.90475 | 0.917226 | 0 |
| F09 | 4 | 1 | 26.0715 | 26.0715 | ND | 1 | 0 | 6.51789 | ND | 4 |
| F10 | 4 | 1 | 10.6166 | 10.6166 | ND | 1 | 0 | 2.65415 | ND | 4 |
| F11 | 4 | 4 | 2.12973 | 1.88759 | 0.242142 | 0.886304 | 4 | 0.133108 | 0.0201785 | 0 |
| F12 | 4 | 1 | 69.985 | 69.985 | ND | 1 | 0 | 17.4962 | ND | 4 |

Por comprimento do alvo (tokens):

| len_class | textos | L_medio | soma_S_seq | soma_S_first | soma_S_rest | participacao_1a_posicao | textos_L_maior_1 | CE_medio | CE_rest_medio_L_maior_1 | CE_rest_ND |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L=1 | 24 | 1 | 156.735 | 156.735 | ND | 1 | 0 | 6.53062 | ND | 24 |
| L=2–3 | 36 | 2.66667 | 143.47 | 143.325 | 0.145022 | 0.998989 | 36 | 1.35413 | 0.00202954 | 0 |
| L=4–5 | 20 | 4.2 | 131.412 | 93.3673 | 38.045 | 0.710492 | 20 | 1.54802 | 0.614155 | 0 |
| L≥6 | 4 | 7 | 15.012 | 13.6307 | 1.38131 | 0.907986 | 4 | 0.536142 | 0.0575545 | 0 |

Totais: ΣS_first/ΣS_seq = 0.9114 (84 referências); restrito a L > 1: 0.8635. (Parecer, a partir de valores arredondados da tabela: 91,14 % e 86,35 %.)

## 6. Nenhuma nova inferência

Os testes de permutação (5/48 com p nominal ≤ 0,05; 0/48 após Bonferroni/Holm) **não** são reinterpretados: o teste é condicional ao histograma com suporte muito esparso e não demonstra ausência de estrutura. H0, Hcond e MI permanecem diagnósticos exploratórios, não objetivos de minimização.
