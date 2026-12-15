"""Otimização multiobjetivo robusta (seção 28).

Convenção: todos os objetivos são de MINIMIZAÇÃO (qualidade entra como -muQ).
Ordem recomendada pelo protocolo: enumeração/grade e epsilon-restrito primeiro;
NSGA-II só como comparador, quando os métodos simples não bastam.
"""
from __future__ import annotations

from itertools import product
from typing import Callable, Sequence

import numpy as np
from scipy import optimize as sopt
from scipy import stats

Objective = Callable[[np.ndarray], float]


def pareto_mask(F: np.ndarray) -> np.ndarray:
    """True para pontos não dominados (minimização)."""
    F = np.asarray(F, float)
    n = len(F)
    keep = np.ones(n, bool)
    for i in range(n):
        if not keep[i]:
            continue
        dom = np.all(F <= F[i], axis=1) & np.any(F < F[i], axis=1)
        if dom.any():
            keep[i] = False
    return keep


def grid(bounds: Sequence[tuple[float, float]], n: int = 21) -> np.ndarray:
    axes = [np.linspace(lo, hi, n) for lo, hi in bounds]
    return np.array(list(product(*axes)))


def evaluate(objs: Sequence[Objective], X: np.ndarray) -> np.ndarray:
    return np.array([[f(x) for f in objs] for x in X])


def feasible(X: np.ndarray, constraints: Sequence[Callable[[np.ndarray], float]]) -> np.ndarray:
    """Restrição g(x) <= 0 é satisfeita."""
    if not constraints:
        return np.ones(len(X), bool)
    return np.array([all(g(x) <= 1e-12 for g in constraints) for x in X])


def enumerate_front(objs, X, constraints=()) -> dict:
    ok = feasible(X, constraints)
    Xf = X[ok]
    F = evaluate(objs, Xf)
    m = pareto_mask(F) if len(F) else np.array([], bool)
    return {"X": Xf[m], "F": F[m], "n_evaluated": len(X), "n_feasible": int(ok.sum())}


# ---------- desirability (Derringer & Suich) ----------
def d_smaller(y, target, upper, s=1.0):
    if y <= target:
        return 1.0
    if y >= upper:
        return 0.0
    return ((upper - y) / (upper - target)) ** s


def d_larger(y, lower, target, s=1.0):
    if y >= target:
        return 1.0
    if y <= lower:
        return 0.0
    return ((y - lower) / (target - lower)) ** s


def d_target(y, lower, target, upper, s1=1.0, s2=1.0):
    if y < lower or y > upper:
        return 0.0
    if y <= target:
        return ((y - lower) / (target - lower)) ** s1 if target > lower else 1.0
    return ((upper - y) / (upper - target)) ** s2 if upper > target else 1.0


def overall_desirability(ds: Sequence[float], weights: Sequence[float] | None = None) -> float:
    ds = np.asarray(ds, float)
    w = np.ones(len(ds)) if weights is None else np.asarray(weights, float)
    if np.any(ds <= 0):
        return 0.0
    return float(np.exp(np.sum(w * np.log(ds)) / w.sum()))


def maximize_desirability(D: Callable[[np.ndarray], float], bounds, n_grid: int = 21, polish: bool = True):
    X = grid(bounds, n_grid)
    vals = np.array([D(x) for x in X])
    i = int(np.argmax(vals))
    x0, best = X[i], vals[i]
    if polish and best > 0:
        r = sopt.minimize(lambda x: -D(x), x0, bounds=bounds, method="L-BFGS-B")
        if r.success and -r.fun > best:
            x0, best = r.x, -r.fun
    return {"x": np.asarray(x0).tolist(), "D": float(best)}


# ---------- epsilon-restrito ----------
def epsilon_constraint(objs, primary: int, eps: Sequence[float | None], bounds,
                       constraints=(), n_starts: int = 20, seed: int = 0) -> dict:
    """min f_primary s.a. f_j <= eps_j (j != primary, eps_j None = livre) e g(x) <= 0."""
    rng = np.random.default_rng(seed)
    cons = [{"type": "ineq", "fun": (lambda x, j=j, e=e: e - objs[j](x))}
            for j, e in enumerate(eps) if e is not None and j != primary]
    cons += [{"type": "ineq", "fun": (lambda x, g=g: -g(x))} for g in constraints]
    lo = np.array([b[0] for b in bounds])
    hi = np.array([b[1] for b in bounds])
    best = None
    for _ in range(n_starts):
        x0 = lo + rng.random(len(lo)) * (hi - lo)
        r = sopt.minimize(objs[primary], x0, bounds=bounds, constraints=cons, method="SLSQP")
        if not r.success:
            continue
        if all(c["fun"](r.x) >= -1e-7 for c in cons) and (best is None or r.fun < best.fun):
            best = r
    if best is None:
        return {"feasible": False}
    return {"feasible": True, "x": best.x.tolist(), "F": [float(f(best.x)) for f in objs]}


def epsilon_front(objs, primary, other: int, bounds, n_eps: int = 15, constraints=(), seed: int = 0):
    """Fronteira bi-objetivo varrendo eps do objetivo `other` entre seus extremos."""
    X = grid(bounds, 15)
    fo = np.array([objs[other](x) for x in X])
    out = []
    for e in np.linspace(fo.min(), fo.max(), n_eps):
        eps = [None] * len(objs)
        eps[other] = float(e)
        r = epsilon_constraint(objs, primary, eps, bounds, constraints, seed=seed)
        if r["feasible"]:
            out.append(r)
    return out


# ---------- formulações robustas escalares ----------
def mean_plus_lambda_sigma(mu: Objective, var: Objective, lam: float) -> Objective:
    return lambda x: mu(x) + lam * np.sqrt(max(var(x), 0.0))


def chance_constraint_normal(muQ: Objective, varQ: Objective, qmin: float, alpha: float):
    """P(Q >= qmin) >= 1-alpha sob normalidade: muQ - z_{1-a} sigmaQ >= qmin.
    Devolve g(x) <= 0. A hipótese de normalidade deve ser verificada nos resíduos;
    para Q limitada em [0,100] use modelo adequado antes de aplicar."""
    z = stats.norm.ppf(1 - alpha)
    return lambda x: qmin - (muQ(x) - z * np.sqrt(max(varQ(x), 0.0)))


def ball_constraint(rho: float):
    """Região esférica em unidades codificadas: x'x <= rho^2, como g(x) <= 0. Só com justificativa (seção 26 do
    prompt mestre: a região de busca padrão é a do delineamento; aqui, D25)."""
    return lambda x: float(np.dot(np.asarray(x, float), np.asarray(x, float)) - rho ** 2)


def empirical_cvar(samples, alpha: float = 0.9) -> float:
    s = np.sort(np.asarray(samples, float))
    k = int(np.ceil(alpha * len(s)))
    return float(s[k - 1:].mean()) if len(s) else float("nan")


# ---------- NSGA-II (comparador) e hipervolume ----------
def nsga2(objs, bounds, constraints=(), pop: int = 60, gens: int = 80, seed: int = 0) -> dict:
    from pymoo.algorithms.moo.nsga2 import NSGA2
    from pymoo.core.problem import ElementwiseProblem
    from pymoo.optimize import minimize as pmin

    lo = np.array([b[0] for b in bounds], float)
    hi = np.array([b[1] for b in bounds], float)

    class P(ElementwiseProblem):
        def __init__(self):
            super().__init__(n_var=len(lo), n_obj=len(objs), n_ieq_constr=len(constraints), xl=lo, xu=hi)

        def _evaluate(self, x, out, *a, **k):
            out["F"] = [f(x) for f in objs]
            if constraints:
                out["G"] = [g(x) for g in constraints]

    res = pmin(P(), NSGA2(pop_size=pop), ("n_gen", gens), seed=seed, verbose=False)
    if res.X is None:
        return {"X": np.empty((0, len(lo))), "F": np.empty((0, len(objs)))}
    return {"X": np.atleast_2d(res.X), "F": np.atleast_2d(res.F)}


def hypervolume(F: np.ndarray, ref: Sequence[float]) -> float:
    from pymoo.indicators.hv import HV
    F = np.atleast_2d(np.asarray(F, float))
    if F.size == 0:
        return 0.0
    return float(HV(ref_point=np.asarray(ref, float))(F))


def discrete_enumeration(objs, levels: dict[str, Sequence[float]], constraints=()) -> dict:
    """Para fatores operacionais discretos (ex.: X2 inteiro, C1 categórico)."""
    names = list(levels)
    X = np.array(list(product(*[levels[n] for n in names])), float)
    r = enumerate_front(objs, X, constraints)
    r["names"] = names
    return r
