# Protocolo local — Passo 01-B (versão `01B-local-1.0.0`)

Autorização: `decisions/01.md`. Congelado em `protocol/FROZEN_01B.json`; `run.py 01B` recusa executar se algum hash de `*.py` ou `data/*.json` diferir.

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
- Reconciliação: CE e tokens dos 24 casos comuns com `runs/<id>/01_<perfil>`.

## Saídas
`runs/local_v1/01B_<perfil>/`: plano, perfil, hashes, `tokenization.*`, `simulation_raw.csv`, `simulation_summary.csv`, `permutations.csv`, `raw/`, `attempts/`, `analysis/`, `figures/`, relatório final, `REPORT_FOR_REVIEW.md`, ZIP determinístico.
