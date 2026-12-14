"""Não inferioridade (seção 30) com a unidade de análise correta.

As diferenças são pareadas por workload e agregadas por workload antes da
inferência; o bootstrap reamostra workloads (clusters), nunca testes ou
chamadas da mesma sessão.
"""
from __future__ import annotations

import numpy as np
from scipy import stats


def cluster_means(values, clusters) -> tuple[np.ndarray, list]:
    values = np.asarray(values, float)
    clusters = np.asarray(clusters)
    keys = list(dict.fromkeys(clusters.tolist()))
    return np.array([values[clusters == k].mean() for k in keys]), keys


def non_inferiority(q_opt, q_base, clusters, margin: float, alpha: float = 0.05,
                    n_boot: int = 10000, seed: int = 0) -> dict:
    """H0: D <= -margin vs H1: D > -margin, D = Q_opt - Q_base (pareados por workload).

    Conclusão 'non_inferior' só se o limite inferior unilateral (1-alpha) > -margin
    nos dois procedimentos (t e bootstrap por cluster). Caso contrário,
    'inconclusive' ou 'inferior'. Nunca usa p > 0,05 como prova de equivalência.
    """
    d = np.asarray(q_opt, float) - np.asarray(q_base, float)
    dm, keys = cluster_means(d, clusters)
    k = len(dm)
    if k < 2:
        return {"conclusion": "inconclusive", "reason": "menos de 2 workloads independentes", "n_clusters": k}
    mean, se = dm.mean(), dm.std(ddof=1) / np.sqrt(k)
    lo_t = mean - stats.t.ppf(1 - alpha, k - 1) * se if se > 0 else mean
    rng = np.random.default_rng(seed)
    boots = dm[rng.integers(0, k, size=(n_boot, k))].mean(axis=1)
    lo_b = float(np.quantile(boots, alpha))
    hi_t = mean + stats.t.ppf(1 - alpha, k - 1) * se if se > 0 else mean
    if lo_t > -margin and lo_b > -margin:
        concl = "non_inferior"
    elif hi_t < -margin:
        concl = "inferior"
    else:
        concl = "inconclusive"
    p = float(stats.t.sf((mean + margin) / se, k - 1)) if se > 0 else (0.0 if mean > -margin else 1.0)
    return {"conclusion": concl, "n_clusters": k, "mean_diff": float(mean), "se": float(se),
            "lower_t": float(lo_t), "lower_bootstrap": lo_b, "margin": margin, "alpha": alpha,
            "p_one_sided": p}


def holm(pvals) -> list[float]:
    """Correção de Holm-Bonferroni (multiplicidade)."""
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, (m - r) * p[i])
        adj[i] = min(1.0, run)
    return adj.tolist()
