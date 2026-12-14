"""Superfícies robustas derivadas de um modelo de arranjo combinado (seções 21-27).

Modelo (variáveis codificadas):
    Y(x,z,c) = b0 + b'x + x'Bx + g'z + x'Dz + tau c + c u'x + c v'z + z'Cz + e
Para c fixo, escrevemos Y = m(x) + a(x)'z + z'Cz + e com
    m(x) = b0 + tau c + (b + c u)'x + x'Bx
    a(x) = g + c v + D'x
Média:      mu(x)  = m(x) + a(x)'muZ + tr(C SZ) + muZ'C muZ
Variância (Z gaussiano):
            Var(x) = a~'SZ a~ + 2 tr(C SZ C SZ) + s2,  a~ = a(x) + 2 C muZ
Quadrática em x (C = 0, muZ = 0):
            Var(x) = theta0 + d'x + x'Dv x,  theta0 = g'SZ g + s2,
            d = 2 D SZ g,  Dv = D SZ D'
Hessianas: H_mu = 2B ; H_var = 2 D SZ D' (PSD quando SZ é PSD).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .terms import ModelSpec, canonical


@dataclass
class RobustModel:
    xs: list[str]
    zs: list[str]
    c: str | None
    b0: float
    b: np.ndarray        # (kx,)
    B: np.ndarray        # (kx,kx) simétrica
    g: np.ndarray        # (kz,)  gamma
    D: np.ndarray        # (kx,kz) Delta
    tau: float
    u: np.ndarray        # (kx,)
    v: np.ndarray        # (kz,)
    C: np.ndarray        # (kz,kz) simétrica
    sigma2: float
    unmodeled_terms: list[str]

    # ----- componentes para um nível de c -----
    def _b_eff(self, c: float) -> np.ndarray:
        return self.b + c * self.u

    def _g_eff(self, c: float) -> np.ndarray:
        return self.g + c * self.v

    def m(self, x, c: float = 0.0) -> float:
        x = np.asarray(x, float)
        return float(self.b0 + self.tau * c + self._b_eff(c) @ x + x @ self.B @ x)

    def a(self, x, c: float = 0.0) -> np.ndarray:
        """Gradiente em z (sensibilidade aos ruídos) com C = 0: grad_z Y = g + c v + D'x."""
        return self._g_eff(c) + self.D.T @ np.asarray(x, float)

    def mean(self, x, SZ, muZ=None, c: float = 0.0) -> float:
        muZ = np.zeros(len(self.zs)) if muZ is None else np.asarray(muZ, float)
        SZ = np.asarray(SZ, float)
        return float(self.m(x, c) + self.a(x, c) @ muZ + np.trace(self.C @ SZ) + muZ @ self.C @ muZ)

    def variance(self, x, SZ, muZ=None, c: float = 0.0, residual: bool = True,
                 sigma2_fn=None) -> float:
        """Variância total condicional a x. sigma2_fn(x) permite resíduo heterocedástico (seção 23)."""
        muZ = np.zeros(len(self.zs)) if muZ is None else np.asarray(muZ, float)
        SZ = np.asarray(SZ, float)
        at = self.a(x, c) + 2 * self.C @ muZ
        v = at @ SZ @ at + 2 * np.trace(self.C @ SZ @ self.C @ SZ)
        if residual:
            v += sigma2_fn(np.asarray(x, float)) if sigma2_fn is not None else self.sigma2
        return float(v)

    # ----- formas quadráticas e Hessianas -----
    def mean_quadratic(self, c: float = 0.0, muZ=None):
        """mu(x) = k0 + k'x + x'Bx (C=0)."""
        muZ = np.zeros(len(self.zs)) if muZ is None else np.asarray(muZ, float)
        k0 = self.b0 + self.tau * c + self._g_eff(c) @ muZ
        k = self._b_eff(c) + self.D @ muZ
        return float(k0), k, self.B.copy()

    def variance_quadratic(self, SZ, c: float = 0.0, residual: bool = True):
        """Var(x) = theta0 + d'x + x'Dv x, válido com C = 0 e muZ = 0."""
        if np.any(self.C != 0):
            raise ValueError("forma quadrática da variância exige C = 0 (ruídos lineares)")
        SZ = np.asarray(SZ, float)
        g = self._g_eff(c)
        theta0 = g @ SZ @ g + (self.sigma2 if residual else 0.0)
        d = 2 * self.D @ SZ @ g
        Dv = self.D @ SZ @ self.D.T
        return float(theta0), d, Dv

    def hessian_mean(self) -> np.ndarray:
        return 2 * self.B

    def hessian_variance(self, SZ) -> np.ndarray:
        return 2 * self.D @ np.asarray(SZ, float) @ self.D.T

    def stationary_point_mean(self, c: float = 0.0, muZ=None):
        _, k, B = self.mean_quadratic(c, muZ)
        if abs(np.linalg.det(B)) < 1e-12:
            return None
        return -0.5 * np.linalg.solve(B, k)

    # ----- sensibilidade e decomposição (seção 27) -----
    def variance_decomposition(self, x, SZ, c: float = 0.0) -> dict:
        """Contribuição de cada ruído. Para SZ diagonal: V_k = a_k^2 Var(Z_k).
        Com covariâncias, os termos cruzados 2 a_i a_j S_ij ficam em 'covariance_terms'."""
        SZ = np.asarray(SZ, float)
        a = self.a(x, c)
        own = {z: float(a[k] ** 2 * SZ[k, k]) for k, z in enumerate(self.zs)}
        cross = float(a @ SZ @ a - sum(own.values()))
        total = self.variance(x, SZ, c=c)
        share = {z: 100 * v / total for z, v in own.items()} if total > 0 else {z: np.nan for z in own}
        return {"gradient_z": dict(zip(self.zs, a.tolist())), "V_k": own, "covariance_terms": cross,
                "residual": self.sigma2, "total": total, "P_k_percent": share,
                "residual_percent": 100 * self.sigma2 / total if total > 0 else np.nan}


def _get(coef: dict, t) -> float:
    return float(coef.get(t, 0.0))


def from_fit(beta, spec: ModelSpec, xs, zs, c: str | None = None, sigma2: float = 0.0) -> RobustModel:
    """Extrai b, B, g, D, tau, u, v, C dos coeficientes estimados."""
    coef = {t: float(b) for t, b in zip(spec.terms, np.asarray(beta, float))}
    kx, kz = len(xs), len(zs)
    used = set()

    def take(t):
        t = canonical(t) if len(t) > 1 else tuple(t)
        if t in coef:
            used.add(t)
        return _get(coef, t)

    b0 = take(())
    b = np.array([take((x,)) for x in xs])
    B = np.zeros((kx, kx))
    for i, xi in enumerate(xs):
        B[i, i] = take((xi, xi))
        for j in range(i + 1, kx):
            B[i, j] = B[j, i] = take((xi, xs[j])) / 2
    g = np.array([take((z,)) for z in zs])
    D = np.array([[take((x, z)) for z in zs] for x in xs]).reshape(kx, kz)
    C = np.zeros((kz, kz))
    for i, zi in enumerate(zs):
        C[i, i] = take((zi, zi))
        for j in range(i + 1, kz):
            C[i, j] = C[j, i] = take((zi, zs[j])) / 2
    if c is not None:
        tau = take((c,))
        u = np.array([take((c, x)) for x in xs])
        v = np.array([take((c, z)) for z in zs])
    else:
        tau, u, v = 0.0, np.zeros(kx), np.zeros(kz)
    unmodeled = [n for t, n in zip(spec.terms, spec.names) if t not in used]
    return RobustModel(list(xs), list(zs), c, b0, b, B, g, D, tau, u, v, C, float(sigma2), unmodeled)


def sample_beta(beta, cov, n: int, rng: np.random.Generator) -> np.ndarray:
    """Amostras de beta ~ N(beta_hat, cov) para propagar incerteza dos coeficientes."""
    return rng.multivariate_normal(np.asarray(beta, float), np.asarray(cov, float), size=n, method="eigh")


def surface_interval(fun, beta, cov, n: int = 2000, alpha: float = 0.05, seed: int = 0):
    """Intervalo por simulação paramétrica de uma função escalar dos coeficientes."""
    rng = np.random.default_rng(seed)
    draws = np.array([fun(bk) for bk in sample_beta(beta, cov, n, rng)])
    return float(np.quantile(draws, alpha / 2)), float(np.quantile(draws, 1 - alpha / 2))


# ----- multivariado (seção 25) -----
def response_covariance(models: list[RobustModel], x, SZ, resid_cov, c: float = 0.0) -> np.ndarray:
    """Sigma_Y(x) = G(x) SZ G(x)' + Sigma_e, com G(x) empilhando a_r(x)' (ruídos lineares)."""
    G = np.vstack([mdl.a(x, c) for mdl in models])
    return G @ np.asarray(SZ, float) @ G.T + np.asarray(resid_cov, float)


def is_psd(M, tol: float = 1e-10) -> bool:
    M = np.asarray(M, float)
    if not np.allclose(M, M.T, atol=1e-9):
        return False
    return bool(np.linalg.eigvalsh(M).min() >= -tol * max(1.0, np.abs(M).max()))


def doe_noise_covariance(levels: dict[str, list[float]]) -> np.ndarray:
    """SZ implícito em níveis equiprováveis e independentes (só referência; ver seção 22)."""
    return np.diag([np.var(np.asarray(v, float)) for v in levels.values()])
