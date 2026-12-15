# Protocolo local — Passo 01-B (versão `01B-local-1.1.0`)

Autorização: `decisions/01.md` (inclui o parecer `MORSM_AI_PARECER_01_AUTORIZACAO_01B.md` e a confirmação humana). Campanha: `runs/local_v1_r2/01B_<perfil>`; a campanha 1.0.0 (`runs/local_v1/01B_cuda`, anterior ao parecer) é preservada e não combinada. Congelado em `protocol/FROZEN_01B.json`; `run.py 01B` recusa executar se algum hash de `*.py` ou `data/*.json` diferir.

## Parte A — sintética (sem modelo)
- 60 condições: N ∈ {30, 120, 500, 2000, 10000} × K ∈ {2, 4, 8, 32} × {IID uniforme, periódico de fase uniforme, Markov simétrico estacionário (P_ii = 0,7; P_ij = 0,3/(K − 1))}; 100 réplicas = 6000 sequências; semente por sequência `default_rng([20261216, condição, réplica])`.
- Estimadores (MAT-03.1): plug-in; Miller–Madow com K_obs de cada entropia e o mesmo N − 1 dos pares; Dirichlet ½ no suporte conhecido (prior marginal para H0; prior nas K² células do joint, marginais derivadas do joint suavizado; entropia da média posterior, não média posterior da entropia). 54 000 estimativas.
- Verdades: H0 = log2 K; Hcond = log2 K (IID), 0 (periódico), H(linha) (Markov); MI = log2 K − Hcond.
- Métricas (MAT-03.3): viés, Var_pop (divisor R), MSE = viés² + Var_pop, RMSE, MCSE = s_(R−1)/√R, fração fora de [0, log2 K] (tolerância 1e−10, sem truncar), K_obs, ocupação de pares, contextos singleton, N/K² (diagnóstico).
- Permutações (MAT-03.4): Hcond plug-in dos 48 textos originais, 1000 permutações cada, alternativa inferior definida a priori, p = (1 + #{W_b ≤ W})/(B + 1), Bonferroni (m = 48) e Holm pré-especificados; semente 20261216, fluxo único na ordem do corpus.

## Parte B — inferência real
- Corpus congelado `data/corpus_01B.json`: 48 originais + 4 F01C + 32 fatoriais (F02, F03, F07, F08 × idioma × estilo × algarismos/palavras).
- Geração gulosa, cap 48 tokens, EOS 151645/151643, IDs não mapeados suprimidos, `use_model_defaults=False`. Auditoria por token: scores processados = logits crus nos IDs mapeados (|Δ| ≤ 1e−3), −∞ nos não mapeados, token emitido = argmax mascarado; falha bloqueia.
- Teacher forcing das 84 referências com as verificações do Passo 01 (log-softmax ≤ 1e−3 bits; causalidade ≤ 1e−2).
- Avaliação (`evaluators.py`, sem executar código): formato, semântica, sucesso estrito, sucesso pós-normalização (só remoção de bloco cercado integral), ND. F01 ambígua sem semântica; F01 e F11 fora do denominador; truncamento nunca é sucesso.
- Fatorial 2³ por família: EN/PT, concise/detailed, digits/words codificados −1/+1 nessa ordem; efeito = 2·média(Ȳ_c·s); resumo entre 4 famílias (média, DP, mín., máx.).
- Reconciliação: CE e tokens dos 24 casos comuns com `runs/local_v1/01_<perfil>` (Passo 01 preservado).

## Saídas
`runs/local_v1_r2/01B_<perfil>/` (versão 1.1.0; a 1.0.0 está em `runs/local_v1/01B_cuda/`): plano, perfil, hashes, `tokenization.*`, `simulation_raw.csv`, `simulation_summary.csv`, `permutations.csv`, `raw/`, `attempts/`, `analysis/`, `figures/`, relatório final, `REPORT_FOR_REVIEW.md`, ZIP determinístico.

## Acréscimos da versão 1.1.0 (parecer do Passo 01; análise e validação, sem mudança de plano)
- Auditoria do corpus (§3.3): contagens 48/4/32; fatorial balanceado em F02, F03, F07, F08; alvo constante por família; equivalência algarismos ↔ palavras por substituição exata de numerais (dicionário declarado). Revisão de conteúdo por família declarada antes da campanha: F01 ambígua; F01C explícita; F02 contrato de saída sem prova de mudança de estado; F10 mista (concise condicional sem premissa, detailed com premissa); F11 confirmação sem retenção.
- Denominador primário inalterado (corpus congelado). **Sensibilidade pré-especificada**: desfechos sem F10 concise (2 textos). Nenhum caso removido do conjunto primário.
- Primeira posição (§3.6): S_first, S_rest, CE_rest (ND quando o alvo tem 1 token), H_first, p_max e margem na 1ª posição, participação da 1ª posição na surpresa.
- MAT-06.2: p_demonstrado = c/n, intervalo lógico [c/n, (c+d)/n] e p_cond = c/(c+e). MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid (intent órfão = invalid).
- Contrastes pareados: direção a − b explícita; teste de sinais bilateral exato sobre as diferenças por família (exploratório); percentuais suprimidos para CE, surpresa, entropia e taxas; δ de Cliff não usado (não preserva pareamento).
- Retomada das ressalvas do Passo 01 como reanálise somente leitura de `runs/local_v1/01_<perfil>` (razão de totais, overhead, participação da 1ª posição, testes de sinais com direção PT − EN e concise − detailed). O Passo 01 não é repetido.
- Reconciliação: fonte fixa `runs/local_v1/01_<perfil>`, independente do ID desta campanha.

## Divergências em relação ao histórico do Colab
- Simulação com semente por sequência (realizações diferentes; comparação distribucional).
- Holm acrescentado a Bonferroni; codificação do fatorial declarada (EN, concise, digits = −1). O histórico não documenta a codificação do idioma; seus efeitos de idioma têm sinal oposto e mesma magnitude.
- Geração gulosa com `use_model_defaults=False` e auditoria por token (sem equivalente documentado no histórico).
- GPU local RTX 5070 Laptop FP16 em vez de Tesla T4.