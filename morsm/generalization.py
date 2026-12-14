"""Domínio de validade e detecção de extrapolação (seção 34).

Nenhum destes testes garante validade: são sinais de alerta. Fora do domínio a
política é conservadora (modo Safe).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Domain:
    names: list[str]
    mean: np.ndarray
    cov_inv: np.ndarray
    lower: np.ndarray
    upper: np.ndarray
    threshold: float
    categories: dict[str, list[str]] = field(default_factory=dict)
    shrinkage: float = 0.0

    def mahalanobis(self, w) -> float:
        d = np.asarray(w, float) - self.mean
        return float(np.sqrt(max(d @ self.cov_inv @ d, 0.0)))

    def check(self, w, cats: dict[str, str] | None = None) -> dict:
        w = np.asarray(w, float)
        out_bounds = [n for n, v, lo, hi in zip(self.names, w, self.lower, self.upper) if v < lo or v > hi]
        unknown = [k for k, v in (cats or {}).items() if k in self.categories and v not in self.categories[k]]
        dm = self.mahalanobis(w)
        reasons = []
        if out_bounds:
            reasons.append(f"fora dos limites: {out_bounds}")
        if unknown:
            reasons.append(f"categoria desconhecida: {unknown}")
        if dm > self.threshold:
            reasons.append(f"Mahalanobis {dm:.2f} > {self.threshold:.2f}")
        return {"in_domain": not reasons, "mahalanobis": dm, "threshold": self.threshold,
                "reasons": reasons, "recommended_mode": "static_or_adaptive" if not reasons else "safe"}

    def to_dict(self) -> dict:
        return {"names": self.names, "mean": self.mean.tolist(), "cov_inv": self.cov_inv.tolist(),
                "lower": self.lower.tolist(), "upper": self.upper.tolist(), "threshold": self.threshold,
                "categories": self.categories, "shrinkage": self.shrinkage}

    @classmethod
    def from_dict(cls, d: dict) -> "Domain":
        return cls(d["names"], np.array(d["mean"]), np.array(d["cov_inv"]), np.array(d["lower"]),
                   np.array(d["upper"]), d["threshold"], d.get("categories", {}), d.get("shrinkage", 0.0))


def fit_domain(W, names, categories=None, quantile: float = 0.95, margin: float = 0.0) -> Domain:
    """Covariância com encolhimento de Ledoit-Wolf (estável com poucos projetos);
    limiar calibrado pelo quantil das distâncias leave-one-out nos dados de desenvolvimento."""
    from sklearn.covariance import LedoitWolf

    W = np.atleast_2d(np.asarray(W, float))
    n = len(W)
    if n < 3:
        raise ValueError("domínio exige ao menos 3 observações de desenvolvimento")
    lw = LedoitWolf().fit(W)
    cov_inv = np.linalg.pinv(lw.covariance_)
    loo = []
    for i in range(n):
        rest = np.delete(W, i, axis=0)
        m = rest.mean(axis=0)
        ci = np.linalg.pinv(LedoitWolf().fit(rest).covariance_)
        d = W[i] - m
        loo.append(np.sqrt(max(d @ ci @ d, 0.0)))
    span = W.max(axis=0) - W.min(axis=0)
    return Domain(list(names), W.mean(axis=0), cov_inv, W.min(axis=0) - margin * span,
                  W.max(axis=0) + margin * span, float(np.quantile(loo, quantile)),
                  categories or {}, float(lw.shrinkage_))
