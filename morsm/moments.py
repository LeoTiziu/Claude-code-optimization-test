"""Momentos na escala da resposta e distribuição operacional dos ruídos (protocolo v1.1, seções 5.2-5.3 e 7.1; D29).

1. ln(Y1) -> escala original. Com L = ln T = eta + e, e ~ N(0, s2):
       m_T = exp(eta + s2/2),  v_T = (exp(s2) - 1) exp(2 eta + s2).
   Para cenários discretos (z_k, projeto p) com pesos w_kp (soma 1), pela lei da variância total:
       mu_T = soma w m,  V_Z = variação de m entre cenários,  V_res = soma w v,  V_total = V_Z + V_res.
   exp(eta_hat) sozinho NÃO é a média de T (é a mediana condicional sob normalidade).
2. Distribuição de referência dos ruídos: cenários explícitos com pesos documentados (não é amostra da utilização real).
   Perfis marginais candidatos: leve 60/30/10, uniforme 1/3, intenso 15/35/50. Conjunta: (1 - rho) w w' + rho diag(w),
   que preserva as marginais; rho = 0 é independência (HIPÓTESE, não fato).
"""
from __future__ import annotations

import numpy as np

from .convexity import classify, numerical_hessian

PROFILES = {"light": [0.60, 0.30, 0.10], "uniform": [1 / 3, 1 / 3, 1 / 3], "intense": [0.15, 0.35, 0.50]}
CODED_LEVELS = (-1.0, 0.0, 1.0)


# ---------- retransformação ----------
def lognormal_conditional(eta, s2):
    eta = np.asarray(eta, float)
    s2 = np.asarray(s2, float)
    m = np.exp(eta + s2 / 2)
    v = (np.exp(s2) - 1) * np.exp(2 * eta + s2)
    return m, v


def smearing_factor(resid_log) -> float:
    """Fator de Duan: E[T] ~ exp(eta) * mean(exp(e_hat)); alternativa sem normalidade (média só; variância exige momentos
    adicionais dos resíduos: mean(exp(2 e_hat)))."""
    r = np.asarray(resid_log, float)
    return float(np.mean(np.exp(r)))


def mixture_moments(m, v, w) -> dict:
    """Lei da variância total sobre cenários (qualquer forma; pesos normalizados). m, v: médias e variâncias condicionais."""
    m, v, w = (np.asarray(a, float).ravel() for a in (m, v, w))
    if np.any(w < 0) or not np.isclose(w.sum(), 1.0):
        raise ValueError("pesos devem ser não negativos e somar 1")
    if np.any(v < -1e-12):
        raise ValueError("variância condicional negativa")
    mu = float(w @ m)
    vz = float(w @ (m - mu) ** 2)
    vr = float(w @ v)
    return {"mean": mu, "var_scenarios": vz, "var_residual": vr, "var_total": vz + vr}


def two_level_moments(m, v, w_z, w_p) -> dict:
    """m, v com forma (projetos, cenários Z). Decompõe V_total = V_res + V_Z|projeto (média) + V_entre projetos."""
    m, v = np.asarray(m, float), np.asarray(v, float)
    w_z, w_p = np.asarray(w_z, float), np.asarray(w_p, float)
    mp = m @ w_z                                    # média por projeto
    vz_p = ((m - mp[:, None]) ** 2) @ w_z           # variância entre cenários Z dentro do projeto
    mu = float(w_p @ mp)
    out = {"mean": mu, "var_residual": float(w_p @ (v @ w_z)), "var_Z_within_project": float(w_p @ vz_p),
           "var_between_projects": float(w_p @ (mp - mu) ** 2), "mean_by_project": mp.tolist(),
           "weights_projects": w_p.tolist()}
    out["var_total"] = out["var_residual"] + out["var_Z_within_project"] + out["var_between_projects"]
    full = mixture_moments(m, v, np.outer(w_p, w_z))
    assert np.isclose(full["var_total"], out["var_total"], rtol=1e-9, atol=1e-12)
    return out


def lognormal_scenario_moments(eta, s2, w) -> dict:
    """eta e s2 por cenário (mesma forma de w) -> momentos de T na escala original."""
    m, v = lognormal_conditional(eta, s2)
    return mixture_moments(m, v, w)


# ---------- distribuição operacional dos ruídos ----------
def joint_weights(profile: str | list, rho: float = 0.0) -> np.ndarray:
    """Pesos conjuntos 3x3 (Z1 nas linhas, Z2 nas colunas) com marginais iguais ao perfil."""
    w = np.asarray(PROFILES[profile] if isinstance(profile, str) else profile, float)
    if not 0 <= rho <= 1:
        raise ValueError("rho em [0, 1]")
    J = (1 - rho) * np.outer(w, w) + rho * np.diag(w)
    return J / J.sum()


def scenario_table(levels_z1, levels_z2, profile="uniform", rho: float = 0.0) -> list[dict]:
    J = joint_weights(profile, rho)
    rows = []
    for i, (c1, n1) in enumerate(zip(CODED_LEVELS, levels_z1)):
        for j, (c2, n2) in enumerate(zip(CODED_LEVELS, levels_z2)):
            rows.append({"z1_coded": c1, "z2_coded": c2, "z1_tokens": n1, "z2_fraction": n2,
                         "z_irr_tokens": n1 * n2, "z_rel_tokens": n1 * (1 - n2), "weight": float(J[i, j])})
    return rows


def noise_moments(rows: list[dict], keys) -> dict:
    w = np.array([r["weight"] for r in rows])
    Z = np.array([[r[k] for k in keys] for r in rows], float)
    mu = w @ Z
    S = (Z - mu).T @ ((Z - mu) * w[:, None])
    sd = np.sqrt(np.diag(S))
    corr = S / np.outer(sd, sd) if np.all(sd > 0) else None
    return {"keys": list(keys), "mu": mu.tolist(), "Sigma": S.tolist(), "corr": None if corr is None else corr.tolist()}


def noise_profiles_report(levels_z1, levels_z2, rhos=(0.0, 0.5)) -> dict:
    """Momentos de (Z1, Z2) codificados, naturais e da parametrização absoluta (Z_rel, Z_irr) por perfil e rho."""
    out = {}
    for prof in PROFILES:
        for rho in rhos:
            rows = scenario_table(levels_z1, levels_z2, prof, rho)
            out[f"{prof}|rho={rho}"] = {
                "marginal_weights": PROFILES[prof], "rho": rho, "scenarios": rows,
                "coded_Z1_Z2": noise_moments(rows, ("z1_coded", "z2_coded")),
                "natural_Z1_Z2": noise_moments(rows, ("z1_tokens", "z2_fraction")),
                "absolute_Zrel_Zirr": noise_moments(rows, ("z_rel_tokens", "z_irr_tokens")),
            }
    return out


# ---------- auditoria de convexidade das funções realmente otimizadas ----------
def hessian_audit(f, points, h: float = 1e-3, analytic=None, tol: float = 1e-6) -> dict:
    """Hessiana numérica de f nos pontos (evidência LOCAL/numérica, não prova global). analytic(x) opcional para comparar."""
    rows = []
    for x in np.atleast_2d(np.asarray(points, float)):
        Hn = numerical_hessian(f, x, h=h)
        c = classify(Hn, tol=tol)
        row = {"x": x.tolist(), "eigenvalues": c["eigenvalues"], "class": c["class"]}
        if analytic is not None:
            Ha = np.asarray(analytic(x), float)
            row["max_abs_diff_vs_analytic"] = float(np.max(np.abs(Ha - Hn)))
            row["rel_diff_vs_analytic"] = float(np.max(np.abs(Ha - Hn)) / max(1e-12, np.max(np.abs(Ha))))
        rows.append(row)
    classes = sorted({r["class"] for r in rows})
    return {"evidence": "local_numerical_grid", "points": rows, "classes": classes,
            "all_convex": all(c in ("convex", "strictly_convex", "constant_or_degenerate") for c in classes)}
