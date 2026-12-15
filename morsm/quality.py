"""Qualidade com suporte discreto e evento de sucesso (protocolo v1.1, seção 6; D28).

Q_req (histórico) = 100/8 * soma S_j, S_j = aprovação integral do requisito j: só assume 0, 12,5, ..., 100, de modo que
P(Q_req >= 95) = P(Q_req = 100). A restrição normal mu_Q - 1,645 sigma_Q >= 95 da simulação original (D23-D26) não representa
esse evento; aqui o evento é modelado diretamente.

Não estimável não vira número: sem falhas (ou sem sucessos) o ajuste logístico devolve status 'not_estimable' e nenhuma
probabilidade. Regularização não cria evidência de falhas inexistentes.
"""
from __future__ import annotations

from collections import defaultdict

import numpy as np
from scipy import stats

# Regra de sucesso do workload (provisória, congelar antes da fase confirmatória; D28)
WORKLOAD_SUCCESS_RULE = {
    "version": "WS-v1 (provisória)",
    "all_requirements_integral": True,     # Q_req = 100
    "all_critical_cases_pass": True,
    "full_execution_coverage": True,      # nenhum caso não executado
    "readiness_required": True,           # prontidão (build/importação) quando medida
    "note": "equivale a Q_req = 100 somente quando prontidão e cobertura completa também valem; reportar os dois eventos",
}


def quality_from_tests(rows: list[dict], readiness: int | bool | None = None, n_requirements: int = 8) -> dict:
    """Métricas de qualidade de um ensaio a partir de tests.csv (status passed/failed/error/not_run)."""
    acc = [r for r in rows if r.get("kind", "acceptance") == "acceptance"]
    ret = [r for r in rows if r.get("kind") == "retention"]
    if not acc:
        return {"status": "not_observed", "reason": "sem casos de aceitação registrados"}
    by_req = defaultdict(list)
    for r in acc:
        by_req[r["requirement"]].append(r["status"])
    reqs = sorted(by_req)
    s = {q: all(st == "passed" for st in by_req[q]) for q in reqs}
    planned = len(acc)
    executed = sum(r["status"] in ("passed", "failed", "error") for r in acc)
    passed = sum(r["status"] == "passed" for r in acc)
    crit = [r for r in acc if str(r.get("critical")) in ("True", "1", "true")]
    crit_pass = all(r["status"] == "passed" for r in crit) if crit else None
    q_req = 100.0 / n_requirements * sum(s.values()) if len(reqs) == n_requirements else None
    out = {
        "quality_requirement_pct": q_req,
        "requirements_passed": [q for q in reqs if s[q]], "requirements_failed": [q for q in reqs if not s[q]],
        "quality_case_pct_executed": 100.0 * passed / executed if executed else None,
        "quality_case_pct_operational": 100.0 * passed / planned,     # caso não executado conta como insucesso
        "execution_coverage": executed / planned,
        "cases_planned": planned, "cases_executed": executed, "cases_passed": passed, "cases_not_run": planned - executed,
        "critical_pass": crit_pass, "critical_planned": len(crit),
        "critical_passed": sum(r["status"] == "passed" for r in crit),
        "retention_pct": (100.0 * sum(r["status"] == "passed" for r in ret) / len(ret)) if ret else None,
        "readiness": None if readiness is None else bool(readiness),
    }
    out["event_qreq_100"] = None if q_req is None else q_req == 100.0
    out["workload_success"] = workload_success(out)
    return out


def workload_success(q: dict, rule: dict = WORKLOAD_SUCCESS_RULE) -> bool | None:
    """Evento binário de aceitação pela regra congelada. None se algum componente exigido não foi medido."""
    parts = []
    if rule["all_requirements_integral"]:
        parts.append(q.get("event_qreq_100"))
    if rule["all_critical_cases_pass"]:
        parts.append(q.get("critical_pass"))
    if rule["full_execution_coverage"]:
        cov = q.get("execution_coverage")
        parts.append(None if cov is None else cov == 1.0)
    if rule["readiness_required"]:
        parts.append(q.get("readiness"))
    if any(p is False for p in parts):
        return False
    if any(p is None for p in parts):
        return None
    return True


# ---------- inferência binomial ----------
def clopper_pearson_lower(k: int, n: int, conf: float = 0.95) -> float:
    """Limite inferior exato unilateral para p com k sucessos em n ensaios Bernoulli iid (k = n => (1-conf)^(1/n))."""
    if n <= 0:
        raise ValueError("n deve ser positivo")
    if k == 0:
        return 0.0
    return float(stats.beta.ppf(1 - conf, k, n - k + 1))


def clopper_pearson_upper(k: int, n: int, conf: float = 0.95) -> float:
    if k == n:
        return 1.0
    return float(stats.beta.ppf(conf, k + 1, n - k))


def runs_needed_all_success(p_min: float, conf: float = 0.95) -> int:
    """Menor n tal que n sucessos em n dão limite inferior exato >= p_min: n >= ln(1-conf)/ln(p_min)."""
    return int(np.ceil(np.log(1 - conf) / np.log(p_min)))


# ---------- momentos de Q_req por requisitos ----------
def qreq_moments(p, cov=None, n_requirements: int | None = None) -> dict:
    """E[Q_req] = (100/J) soma p_j; Var = (100/J)^2 [soma p_j(1-p_j) + 2 soma_{i<j} Cov(S_i,S_j)].
    cov: matriz J x J de covariâncias de S (diagonal ignorada e recalculada como p(1-p)). None => independência declarada."""
    p = np.asarray(p, float)
    J = n_requirements or len(p)
    k = 100.0 / J
    var_ind = float(np.sum(p * (1 - p)))
    cross = 0.0
    if cov is not None:
        C = np.asarray(cov, float)
        cross = float(C.sum() - np.trace(C))     # = 2 soma_{i<j} Cov
    return {"mean": k * float(p.sum()), "var": k * k * (var_ind + cross), "assumption": "independência" if cov is None else "covariância fornecida"}


# ---------- regressão logística regularizada com diagnóstico de estimabilidade ----------
def fit_logistic(X: np.ndarray, y: np.ndarray, ridge: float = 1.0, penalize_intercept: bool = False,
                 max_iter: int = 100, tol: float = 1e-8) -> dict:
    """IRLS com penalidade ridge (lambda * ||beta||^2 / 2, intercepto livre). Devolve status:
      not_estimable   : y constante (sem falhas ou sem sucessos) -> sem coeficientes;
      separation      : o ajuste sem penalidade diverge (|beta| > 15 em escala logit) -> coeficientes só com ridge, sinalizados;
      low_information : eventos por parâmetro < 1;
      ok.
    cov = inversa da Hessiana penalizada (aproximação de Wald; subestima a incerteza com poucos eventos)."""
    X, y = np.asarray(X, float), np.asarray(y, float)
    n, p = X.shape
    events = int(min(y.sum(), n - y.sum()))
    base = {"n": n, "p": p, "events_minority": events, "epv": events / p, "ridge": ridge}
    if events == 0:
        return base | {"status": "not_estimable", "reason": "resposta constante: sem falhas ou sem sucessos", "beta": None, "cov": None}
    P = np.eye(p) * ridge
    if not penalize_intercept:
        P[0, 0] = 0.0

    def irls(Pm):
        b = np.zeros(p)
        for _ in range(max_iter):
            eta = np.clip(X @ b, -30, 30)
            mu = 1 / (1 + np.exp(-eta))
            W = mu * (1 - mu)
            H = X.T @ (X * W[:, None]) + Pm
            g = X.T @ (y - mu) - Pm @ b
            try:
                step = np.linalg.solve(H, g)
            except np.linalg.LinAlgError:
                return b, H, False
            b = b + step
            if np.max(np.abs(step)) < tol:
                return b, H, True
        return b, H, False

    b0, _, _ = irls(np.eye(p) * 1e-8)
    separated = bool(np.max(np.abs(b0)) > 15)
    b, H, conv = irls(P)
    status = "separation" if separated else ("low_information" if base["epv"] < 1 else "ok")
    return base | {"status": status, "converged": conv, "beta": b, "cov": np.linalg.inv(H),
                   "reason": {"separation": "separação (quase) completa: coeficientes só existem pela penalidade",
                              "low_information": "menos de 1 evento minoritário por parâmetro"}.get(status)}


def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))
