"""Planejamento experimental: arranjo combinado ótimo, blocos, réplicas e diagnósticos.

O algoritmo é uma troca ponto a ponto (Fedorov simplificado) sobre um conjunto
candidato finito: cada corrida tem bloco (projeto) fixo e o tratamento é trocado
pelo candidato que mais melhora o critério. Critérios: D, Ds (subconjunto de
interesse, p.ex. interações controle x ruído) e I (variância média de predição).
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Sequence

import numpy as np

from .terms import ModelSpec, Term


@dataclass
class Factor:
    name: str
    low: float
    center: float
    high: float
    kind: str = "quantitative"  # quantitative | categorical | discrete

    def code(self, v):
        return (np.asarray(v, float) - self.center) / ((self.high - self.low) / 2)

    def decode(self, c):
        return self.center + np.asarray(c, float) * (self.high - self.low) / 2


def candidate_set(levels: dict[str, Sequence[float]]) -> tuple[list[str], np.ndarray]:
    names = list(levels)
    return names, np.array(list(product(*[levels[n] for n in names])), float)


def _block_columns(blocks: np.ndarray) -> tuple[list[Term], np.ndarray]:
    """Efeitos de bloco fixos por codificação de soma zero (k-1 colunas)."""
    ub = list(dict.fromkeys(blocks.tolist()))
    if len(ub) < 2:
        return [], np.empty((len(blocks), 0))
    cols = np.zeros((len(blocks), len(ub) - 1))
    for j, b in enumerate(ub[:-1]):
        cols[blocks == b, j] = 1.0
        cols[blocks == ub[-1], j] = -1.0
    return [(f"block[{b}]",) for b in ub[:-1]], cols


def model_matrix(spec: ModelSpec, names: list[str], pts: np.ndarray, blocks=None) -> np.ndarray:
    X = spec.matrix(pts, names)
    if blocks is not None:
        _, bc = _block_columns(np.asarray(blocks))
        X = np.hstack([X, bc])
    return X


def _logdet(M: np.ndarray) -> float:
    s, ld = np.linalg.slogdet(M)
    return ld if s > 0 else -np.inf


def criterion(X: np.ndarray, kind: str = "D", interest: Sequence[int] | None = None,
              moments: np.ndarray | None = None) -> float:
    """Maior é melhor. D: log|X'X|. Ds: log|X'X| - log|X2'X2| (X2 = nuisance).
    I: -tr(M^-1 W) com W a matriz de momentos da região."""
    M = X.T @ X
    if kind == "D":
        return _logdet(M)
    if kind == "Ds":
        if interest is None:
            raise ValueError("Ds exige índices das colunas de interesse")
        nuis = [j for j in range(X.shape[1]) if j not in set(interest)]
        Mn = X[:, nuis].T @ X[:, nuis]
        ld, ldn = _logdet(M), _logdet(Mn)
        # submatriz principal de M definida positiva é definida positiva: ldn = -inf
        # (ou ld = -inf) significa M singular; sem esta guarda a diferença vira +inf.
        if not np.isfinite(ld) or not np.isfinite(ldn) or np.linalg.cond(M) > 1e12:
            return -np.inf
        return ld - ldn
    if kind == "I":
        if moments is None:
            raise ValueError("I exige matriz de momentos")
        try:
            return -float(np.trace(np.linalg.solve(M, moments)))
        except np.linalg.LinAlgError:
            return -np.inf
    raise ValueError(kind)


def optimal_design(spec: ModelSpec, levels: dict[str, Sequence[float]], blocks: Sequence[str],
                   kind: str = "D", interest_terms: Sequence[Term] = (), n_starts: int = 10,
                   max_iter: int = 50, seed: int = 0) -> dict:
    """Escolhe um tratamento do conjunto candidato para cada corrida (bloco fixo)."""
    names, cand = candidate_set(levels)
    blocks = np.asarray(blocks)
    n = len(blocks)
    rng = np.random.default_rng(seed)
    interest = [spec.terms.index(t) for t in interest_terms] if interest_terms else None
    Fc = spec.matrix(cand, names)
    moments = Fc.T @ Fc / len(cand) if kind == "I" else None
    if moments is not None:
        nb = model_matrix(spec, names, cand[:n], blocks).shape[1] - spec.p
        W = np.zeros((spec.p + nb, spec.p + nb))
        W[:spec.p, :spec.p] = moments
        moments = W
    best = None
    for _ in range(n_starts):
        idx = rng.integers(0, len(cand), size=n)
        X = model_matrix(spec, names, cand[idx], blocks)
        val = criterion(X, kind, interest, moments)
        for _it in range(max_iter):
            improved = False
            for i in rng.permutation(n):
                cur = idx[i]
                bestj, bestv = cur, val
                for j in range(len(cand)):
                    if j == cur:
                        continue
                    idx[i] = j
                    X[i, :spec.p] = Fc[j]
                    v = criterion(X, kind, interest, moments)
                    if v > bestv + 1e-10:
                        bestj, bestv = j, v
                idx[i] = bestj
                X[i, :spec.p] = Fc[bestj]
                if bestj != cur:
                    improved, val = True, bestv
            if not improved:
                break
        if best is None or val > best[1]:
            best = (idx.copy(), val)
    idx, val = best
    return {"names": names, "points": cand[idx], "blocks": blocks.tolist(), "criterion": kind,
            "value": float(val), "candidates": len(cand)}


def add_replicates(points: np.ndarray, blocks: Sequence[str], n_rep: int, seed: int = 0):
    """Duplica n_rep pontos para estimar erro puro, distribuídos igualmente entre
    blocos (n_rep múltiplo do número de blocos). Em cada bloco escolhe pontos
    espalhados (maximin em relação às réplicas já escolhidas) e coloca a cópia no
    bloco seguinte, para que a réplica não compartilhe o bloco do original."""
    rng = np.random.default_rng(seed)
    blocks = list(blocks)
    uniq_b = list(dict.fromkeys(blocks))
    if n_rep % len(uniq_b):
        raise ValueError("n_rep deve ser múltiplo do número de blocos")
    per = n_rep // len(uniq_b)
    chosen: list[int] = []
    for b in uniq_b:
        idx = [i for i, bb in enumerate(blocks) if bb == b]
        for _ in range(per):
            cand = [i for i in idx if i not in chosen]
            if not chosen:
                chosen.append(int(rng.choice(cand)))
                continue
            d = np.min(np.linalg.norm(points[cand][:, None, :] - points[chosen][None, :, :], axis=2), axis=1)
            chosen.append(int(cand[int(np.argmax(d))]))
    new_pts = points[chosen]
    new_b = [uniq_b[(uniq_b.index(blocks[i]) + 1) % len(uniq_b)] for i in chosen]
    return np.vstack([points, new_pts]), blocks + new_b, chosen


def randomize(n: int, blocks: Sequence[str], seed: int) -> list[int]:
    """Ordem de execução aleatória dentro de cada bloco; blocos em ordem aleatória."""
    rng = np.random.default_rng(seed)
    blocks = np.asarray(blocks)
    order = []
    for b in rng.permutation(list(dict.fromkeys(blocks.tolist()))):
        idx = np.where(blocks == b)[0]
        order += rng.permutation(idx).tolist()
    return order


def alias_matrix(spec: ModelSpec, omitted: Sequence[Term], names: list[str], pts: np.ndarray) -> dict:
    X1 = spec.matrix(pts, names)
    X2 = ModelSpec(tuple(omitted)).matrix(pts, names)
    A = np.linalg.solve(X1.T @ X1, X1.T @ X2)
    return {"rows": spec.names, "cols": ModelSpec(tuple(omitted)).names, "A": A.tolist(),
            "max_abs": float(np.abs(A).max()) if A.size else 0.0}


def diagnostics(spec: ModelSpec, names: list[str], pts: np.ndarray, blocks=None,
                omitted: Sequence[Term] = ()) -> dict:
    from .rsm import vif
    X = model_matrix(spec, names, pts, blocks)
    n, p = X.shape
    M = X.T @ X
    rank = int(np.linalg.matrix_rank(X))
    keys = {tuple(np.round(r, 10)) for r in pts}
    out = {
        "n_runs": n, "n_params": p, "rank": rank, "full_rank": rank == p,
        "df_resid": n - p,
        "distinct_points": len(keys),
        "df_pure_error_treatment": n - len(keys),
        "condition_number": float(np.linalg.cond(X)),
        "D_efficiency": float(np.exp(_logdet(M) / p) / n) if rank == p else 0.0,
        "VIF": vif(X, spec.names + [f"block{j}" for j in range(p - spec.p)]),
    }
    if rank == p:
        Minv = np.linalg.inv(M)
        out["coef_variance_factor"] = dict(zip(spec.names, np.diag(Minv)[:spec.p].tolist()))
        pv = np.einsum("ij,jk,ik->i", X, Minv, X)
        out["prediction_variance_at_design"] = {"min": float(pv.min()), "mean": float(pv.mean()),
                                                "max": float(pv.max())}
        if omitted:
            out["alias"] = alias_matrix(spec, omitted, names, pts)
    return out
