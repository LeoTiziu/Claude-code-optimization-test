"""Análise de convexidade de formas quadráticas (seção 26)."""
from __future__ import annotations

import numpy as np


def classify(H, tol: float = 1e-9) -> dict:
    """Classifica uma Hessiana simétrica pelos autovalores.

    tol é relativo à maior magnitude de autovalor, para não chamar de
    'estritamente convexa' uma matriz com autovalor numericamente nulo.
    """
    H = np.asarray(H, float)
    if H.shape[0] != H.shape[1]:
        raise ValueError("Hessiana deve ser quadrada")
    Hs = (H + H.T) / 2
    w, V = np.linalg.eigh(Hs)
    scale = max(1.0, float(np.abs(w).max()))
    eps = tol * scale
    pos, neg = w > eps, w < -eps
    zero = ~(pos | neg)
    if zero.all():
        cls = "constant_or_degenerate"
    elif pos.all():
        cls = "strictly_convex"
    elif neg.all():
        cls = "strictly_concave"
    elif not neg.any():
        cls = "convex"
    elif not pos.any():
        cls = "concave"
    else:
        cls = "indefinite"
    nz = np.abs(w[~zero])
    return {
        "class": cls,
        "eigenvalues": w.tolist(),
        "eigenvectors": V.tolist(),
        "rank": int((~zero).sum()),
        "determinant": float(np.linalg.det(Hs)),
        "condition_number": float(nz.max() / nz.min()) if nz.size else float("inf"),
        "symmetric_input": bool(np.allclose(H, H.T, atol=1e-9)),
    }


def stationary_point(k, B) -> dict:
    """x* = -(1/2) B^{-1} k para f(x) = k0 + k'x + x'Bx; natureza via autovalores de 2B."""
    B = np.asarray(B, float)
    k = np.asarray(k, float)
    info = classify(2 * B)
    if info["rank"] < B.shape[0]:
        return {"exists": False, "reason": "B singular: crista ou superfície degenerada", "hessian": info}
    xs = -0.5 * np.linalg.solve(B, k)
    nature = {"strictly_convex": "minimum", "strictly_concave": "maximum", "indefinite": "saddle"}.get(
        info["class"], "degenerate")
    return {"exists": True, "x": xs.tolist(), "nature": nature, "hessian": info}


def in_region(x, lower, upper, tol: float = 1e-9) -> bool:
    x = np.asarray(x, float)
    return bool(np.all(x >= np.asarray(lower) - tol) and np.all(x <= np.asarray(upper) + tol))


def numerical_hessian(f, x, h: float = 1e-4) -> np.ndarray:
    """Diferenças centrais; usado nos testes para conferir as Hessianas analíticas."""
    x = np.asarray(x, float)
    n = len(x)
    H = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            ei, ej = np.eye(n)[i] * h, np.eye(n)[j] * h
            H[i, j] = (f(x + ei + ej) - f(x + ei - ej) - f(x - ei + ej) + f(x - ei - ej)) / (4 * h * h)
    return (H + H.T) / 2
