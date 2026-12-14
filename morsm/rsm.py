"""Ajuste por mínimos quadrados com diagnósticos de RSM.

Entrega coeficientes, erros-padrão, IC, ANOVA do modelo, testes t parciais,
R², R² ajustado, PRESS e R² de predição, RMSE, MAE, VIF, falta de ajuste com
erro puro (quando há réplicas), Breusch-Pagan, alavancagem e distância de Cook.

Não decide nada sozinho: o relatório de adequação deve passar pelo analisador
estatístico do projeto antes de qualquer otimização com dados reais.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import stats

from .terms import ModelSpec


@dataclass
class FitResult:
    spec: ModelSpec
    beta: np.ndarray
    cov_beta: np.ndarray
    sigma2: float
    n: int
    df_resid: int
    fitted: np.ndarray
    resid: np.ndarray
    leverage: np.ndarray
    y: np.ndarray
    X: np.ndarray
    diagnostics: dict = field(default_factory=dict)

    @property
    def se(self) -> np.ndarray:
        return np.sqrt(np.diag(self.cov_beta))

    def coef(self) -> dict[str, float]:
        return dict(zip(self.spec.names, self.beta.tolist()))

    def conf_int(self, alpha: float = 0.05) -> np.ndarray:
        t = stats.t.ppf(1 - alpha / 2, self.df_resid)
        return np.column_stack([self.beta - t * self.se, self.beta + t * self.se])

    def predict(self, data, columns=None, se: bool = False):
        Xn = self.spec.matrix(data, columns)
        mu = Xn @ self.beta
        if not se:
            return mu
        s = np.sqrt(np.einsum("ij,jk,ik->i", Xn, self.cov_beta, Xn))
        return mu, s

    def coef_table(self, alpha: float = 0.05) -> list[dict]:
        ci = self.conf_int(alpha)
        tval = self.beta / self.se
        p = 2 * stats.t.sf(np.abs(tval), self.df_resid)
        return [{"term": n, "estimate": float(b), "se": float(s), "t": float(tv), "p": float(pv),
                 "ci_low": float(lo), "ci_high": float(hi)}
                for n, b, s, tv, pv, (lo, hi) in zip(self.spec.names, self.beta, self.se, tval, p, ci)]


def fit_ols(data, y, spec: ModelSpec, columns=None, weights=None) -> FitResult:
    X = spec.matrix(data, columns)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    if n != len(y):
        raise ValueError("número de linhas difere do tamanho de y")
    rank = np.linalg.matrix_rank(X)
    if rank < p:
        raise np.linalg.LinAlgError(f"matriz de regressão sem posto completo ({rank} < {p}): termos não estimáveis")
    if n <= p:
        raise ValueError(f"sem graus de liberdade residuais (n={n}, p={p})")
    w = np.ones(n) if weights is None else np.asarray(weights, dtype=float)
    sw = np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    Q, R = np.linalg.qr(Xw)
    beta = np.linalg.solve(R, Q.T @ yw)
    fitted = X @ beta
    resid = y - fitted
    df_resid = n - p
    sse = float(np.sum(w * resid ** 2))
    sigma2 = sse / df_resid
    Rinv = np.linalg.inv(R)
    xtx_inv = Rinv @ Rinv.T
    cov = sigma2 * xtx_inv
    lev = np.sum(Q ** 2, axis=1)
    res = FitResult(spec, beta, cov, sigma2, n, df_resid, fitted, resid, lev, y, X)
    res.diagnostics = diagnostics(res, w)
    return res


def vif(X: np.ndarray, names: list[str]) -> dict[str, float]:
    """VIF de cada coluna não constante (regressão contra as demais com intercepto)."""
    out = {}
    const = np.all(np.isclose(X, X[0:1, :]), axis=0)
    idx = [j for j in range(X.shape[1]) if not const[j]]
    for j in idx:
        others = [k for k in idx if k != j]
        A = np.column_stack([np.ones(X.shape[0]), X[:, others]]) if others else np.ones((X.shape[0], 1))
        coef, *_ = np.linalg.lstsq(A, X[:, j], rcond=None)
        r = X[:, j] - A @ coef
        tss = np.sum((X[:, j] - X[:, j].mean()) ** 2)
        r2 = 1 - np.sum(r ** 2) / tss if tss > 0 else np.nan
        out[names[j]] = float(np.inf if r2 >= 1 - 1e-12 else 1 / (1 - r2))
    return out


def lack_of_fit(X: np.ndarray, y: np.ndarray, resid: np.ndarray, p: int) -> dict | None:
    """Falta de ajuste: separa SSE em erro puro (réplicas) e falta de ajuste."""
    keys = [tuple(np.round(r, 10)) for r in X]
    groups: dict[tuple, list[int]] = {}
    for i, k in enumerate(keys):
        groups.setdefault(k, []).append(i)
    m = len(groups)
    n = len(y)
    ss_pe = sum(float(np.sum((y[g] - y[g].mean()) ** 2)) for g in groups.values())
    df_pe = n - m
    sse = float(np.sum(resid ** 2))
    ss_lof = sse - ss_pe
    df_lof = m - p
    if df_pe <= 0:
        return {"estimable": False, "reason": "sem réplicas: erro puro não estimável", "distinct_points": m}
    if df_lof <= 0:
        return {"estimable": False, "reason": "pontos distintos <= parâmetros", "df_pure_error": df_pe,
                "ss_pure_error": ss_pe, "distinct_points": m}
    F = (ss_lof / df_lof) / (ss_pe / df_pe) if ss_pe > 0 else np.inf
    return {"estimable": True, "ss_lof": ss_lof, "df_lof": df_lof, "ss_pure_error": ss_pe,
            "df_pure_error": df_pe, "F": float(F), "p": float(stats.f.sf(F, df_lof, df_pe)),
            "distinct_points": m}


def breusch_pagan(X: np.ndarray, resid: np.ndarray) -> dict:
    """Teste de Breusch-Pagan (versão de Koenker, n·R² da regressão de e² em X)."""
    e2 = resid ** 2
    coef, *_ = np.linalg.lstsq(X, e2, rcond=None)
    fit = X @ coef
    r2 = 1 - np.sum((e2 - fit) ** 2) / np.sum((e2 - e2.mean()) ** 2)
    df = X.shape[1] - 1
    lm = len(e2) * r2
    return {"LM": float(lm), "df": int(df), "p": float(stats.chi2.sf(lm, df))}


def diagnostics(r: FitResult, w: np.ndarray) -> dict:
    y, n, p = r.y, r.n, r.spec.p
    ybar = np.average(y, weights=w)
    sst = float(np.sum(w * (y - ybar) ** 2))
    sse = float(np.sum(w * r.resid ** 2))
    ssr = sst - sse
    r2 = 1 - sse / sst if sst > 0 else np.nan
    adj = 1 - (1 - r2) * (n - 1) / r.df_resid if sst > 0 else np.nan
    h = np.clip(r.leverage, 0, 1 - 1e-12)
    press_res = r.resid / (1 - h)
    press = float(np.sum(w * press_res ** 2))
    r2_pred = 1 - press / sst if sst > 0 else np.nan
    df_model = p - 1
    F = (ssr / df_model) / r.sigma2 if df_model > 0 and r.sigma2 > 0 else np.nan
    stud = r.resid / np.sqrt(r.sigma2 * (1 - h))
    cook = stud ** 2 * h / (p * (1 - h))
    out = {
        "n": n, "p": p, "df_resid": r.df_resid,
        "R2": float(r2), "R2_adj": float(adj), "PRESS": press, "R2_pred": float(r2_pred),
        "RMSE": float(np.sqrt(np.mean(r.resid ** 2))), "MAE": float(np.mean(np.abs(r.resid))),
        "sigma": float(np.sqrt(r.sigma2)),
        "anova": {"SS_model": ssr, "df_model": df_model, "SS_resid": sse, "df_resid": r.df_resid,
                  "F": float(F), "p": float(stats.f.sf(F, df_model, r.df_resid)) if np.isfinite(F) else np.nan},
        "condition_number": float(np.linalg.cond(r.X)),
        "VIF": vif(r.X, r.spec.names),
        "lack_of_fit": lack_of_fit(r.X, y, r.resid, p),
        "breusch_pagan": breusch_pagan(r.X, r.resid) if p > 1 else None,
        "max_leverage": float(h.max()),
        "high_leverage_idx": np.where(h > 2 * p / n)[0].tolist(),
        "cooks_distance_max": float(cook.max()),
        "influential_idx": np.where(cook > 4 / n)[0].tolist(),
        "studentized_resid": stud.tolist(),
        "shapiro_p": float(stats.shapiro(r.resid).pvalue) if 3 <= n <= 5000 else None,
    }
    return out


def cross_validate_groups(data, y, spec: ModelSpec, groups, columns=None) -> dict:
    """Validação cruzada por grupo (ex.: leave-one-project-out), reajuste completo em cada dobra."""
    y = np.asarray(y, dtype=float)
    groups = np.asarray(groups)
    cols = data if columns is None else None
    preds = np.full(len(y), np.nan)
    per_group = {}
    for g in np.unique(groups):
        tr, te = groups != g, groups == g
        sub = _subset(data, tr, columns)
        fit = fit_ols(sub, y[tr], spec, columns)
        preds[te] = fit.predict(_subset(data, te, columns), columns)
        e = y[te] - preds[te]
        per_group[str(g)] = {"n": int(te.sum()), "RMSE": float(np.sqrt(np.mean(e ** 2))),
                             "MAE": float(np.mean(np.abs(e))), "bias": float(np.mean(e))}
    e = y - preds
    sst = float(np.sum((y - y.mean()) ** 2))
    _ = cols
    return {"R2_cv": float(1 - np.sum(e ** 2) / sst), "RMSE_cv": float(np.sqrt(np.mean(e ** 2))),
            "per_group": per_group, "predictions": preds.tolist()}


def _subset(data, mask, columns):
    if hasattr(data, "loc"):
        return data.loc[mask]
    if isinstance(data, np.ndarray):
        return data[mask]
    return {k: np.asarray(v)[mask] for k, v in data.items()}
