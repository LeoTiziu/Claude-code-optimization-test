"""Testes do protocolo v1.1 (D27-D30): custo equivalente, qualidade discreta, momentos na escala original, simulação L20."""
from __future__ import annotations

import numpy as np
import pytest

from morsm import costs, db, moments, quality, robust, simv11
from morsm.convexity import classify

PR = costs.load_prices()


# ---------------- custo equivalente (D27) ----------------
def _ev(i=10, cc=1000, cr=100000, o=500, model="claude-sonnet-5-5", rid="r1", side=False):
    return {"request_id": rid, "model": model, "sidechain": side, "input_tokens": i, "cache_creation_input_tokens": cc,
            "cache_read_input_tokens": cr, "output_tokens": o}


def test_request_cost_matches_price_table():
    p = PR["models"]["claude-sonnet-5-5"]
    e = _ev()
    exp5 = (10 * p["input"] + 1000 * p["cache_write_5m"] + 100000 * p["cache_read"] + 500 * p["output"]) / 1e6
    assert costs.request_cost_usd(e, PR, "5m") == pytest.approx(exp5)
    assert costs.request_cost_usd(e, PR, "1h") > costs.request_cost_usd(e, PR, "5m")


def test_missing_component_and_unknown_model_are_none_not_zero():
    e = _ev()
    e["output_tokens"] = None
    assert costs.request_cost_usd(e, PR, "5m") is None
    assert costs.request_cost_usd(_ev(model="modelo-x"), PR, "5m") is None
    m = costs.run_metrics([_ev(), e], tasks_correct=3)
    assert m["tokens_processed"] is None and m["api_cost_equivalent_usd_5m"] is None


def test_run_metrics_synthetic_and_equivalent_tokens():
    evs = [_ev(rid="a"), _ev(rid="b", side=True), _ev(0, 0, 0, 0, model="<synthetic>", rid="s")]
    m = costs.run_metrics(evs, tasks_correct=2)
    assert m["requests_unique"] == 2 and m["synthetic_events"] == 1 and m["sidechain_requests"] == 1
    assert m["tokens_processed"] == 2 * (10 + 1000 + 100000 + 500)
    assert m["tokens_without_cache_read"] == 2 * (10 + 1000 + 500)
    assert m["tokens_equivalent_input_5m"] == pytest.approx(m["api_cost_equivalent_usd_5m"] / 2.0 * 1e6)
    assert m["plan_usage_observed"] is None
    assert costs.run_metrics(evs, tasks_correct=0)["tokens_per_correct_task"] is None


def test_efficiency_undefined_and_missing():
    assert costs.efficiency([100, 200], [0, 0])["ctc"] is None
    assert costs.efficiency([100, None], [1, 1])["eta_per_million"] is None
    e = costs.efficiency([1_000_000, 1_000_000], [10, 0])     # tentativa falha entra no denominador
    assert e["eta_per_million"] == pytest.approx(5.0)


# ---------------- qualidade (D28) ----------------
def _rows(fail_req=None, not_run=0):
    rows = []
    for j in range(1, 9):
        for k in range(5):
            st = "passed"
            if fail_req == f"F0{j}" and k == 0:
                st = "failed"
            rows.append({"requirement": f"F0{j}", "critical": str(k == 0), "kind": "acceptance", "status": st})
    for r in rows[:not_run]:
        r["status"] = "not_run"
    return rows


def test_qreq_support_and_event():
    q = quality.quality_from_tests(_rows(), readiness=1)
    assert q["quality_requirement_pct"] == 100.0 and q["event_qreq_100"] and q["workload_success"] is True
    q = quality.quality_from_tests(_rows("F03"), readiness=1)
    assert q["quality_requirement_pct"] == 87.5 and not q["event_qreq_100"]
    assert q["quality_case_pct_executed"] == pytest.approx(97.5)          # resolução de 2,5 p.p.
    assert q["critical_pass"] is False and q["workload_success"] is False


def test_not_run_cases_separated_and_readiness_unknown():
    q = quality.quality_from_tests(_rows(not_run=2), readiness=None)
    assert q["cases_not_run"] == 2 and q["execution_coverage"] == pytest.approx(38 / 40)
    assert q["quality_case_pct_executed"] == 100.0 and q["quality_case_pct_operational"] == pytest.approx(95.0)
    assert q["workload_success"] is False                                  # cobertura incompleta
    q = quality.quality_from_tests(_rows(), readiness=None)
    assert q["workload_success"] is None                                   # componente não medido não vira aprovação


@pytest.mark.parametrize("n,exp", [(8, 0.6877), (24, 0.8827), (59, 0.9505)])
def test_clopper_pearson_all_success(n, exp):
    lb = quality.clopper_pearson_lower(n, n, 0.95)
    assert lb == pytest.approx(0.05 ** (1 / n), rel=1e-9)
    assert lb == pytest.approx(exp, abs=5e-5)


def test_runs_needed_for_95():
    assert quality.runs_needed_all_success(0.95, 0.95) == 59


def test_qreq_moments_with_dependence_against_monte_carlo():
    rng = np.random.default_rng(1)
    a, tau, n = 2.0, 1.0, 400_000
    u = tau * rng.standard_normal(n)
    S = rng.random((n, 8)) < quality.sigmoid(a + u)[:, None]
    p = S.mean(axis=0)
    cov = np.cov(S.T.astype(float), bias=True)
    m = quality.qreq_moments(p, cov)
    Q = 12.5 * S.sum(axis=1)
    assert m["mean"] == pytest.approx(Q.mean(), rel=1e-9)
    assert m["var"] == pytest.approx(Q.var(), rel=1e-6)
    assert quality.qreq_moments(p)["var"] < m["var"]                       # independência subestima


def test_logistic_not_estimable_and_separation():
    X = np.column_stack([np.ones(20), np.linspace(-1, 1, 20)])
    assert quality.fit_logistic(X, np.ones(20))["status"] == "not_estimable"
    y = (X[:, 1] > 0).astype(float)
    assert quality.fit_logistic(X, y)["status"] == "separation"
    rng = np.random.default_rng(0)
    Xb = np.column_stack([np.ones(400), rng.standard_normal(400)])
    yb = (rng.random(400) < quality.sigmoid(0.3 + 1.0 * Xb[:, 1])).astype(float)
    f = quality.fit_logistic(Xb, yb, ridge=1e-6)
    assert f["status"] == "ok" and f["beta"][1] == pytest.approx(1.0, abs=0.35)


# ---------------- momentos (D29) ----------------
def test_lognormal_moments_against_monte_carlo():
    rng = np.random.default_rng(2)
    eta, s2 = 1.3, 0.04
    T = np.exp(eta + np.sqrt(s2) * rng.standard_normal(2_000_000))
    m, v = moments.lognormal_conditional(eta, s2)
    assert m == pytest.approx(T.mean(), rel=2e-3) and v == pytest.approx(T.var(), rel=1e-2)
    assert m > np.exp(eta)                                                   # exp(eta) não é a média


def test_total_variance_two_levels_and_mc():
    rng = np.random.default_rng(3)
    eta = rng.normal(1, 0.3, size=(4, 9))
    s2 = np.full_like(eta, 0.01)
    m, v = moments.lognormal_conditional(eta, s2)
    wz = moments.joint_weights("intense", 0.5).ravel()
    wp = np.full(4, 0.25)
    tl = moments.two_level_moments(m, v, wz, wp)
    n = 2_000_000
    pi = rng.choice(4, n, p=wp)
    zi = rng.choice(9, n, p=wz)
    T = np.exp(eta[pi, zi] + 0.1 * rng.standard_normal(n))
    assert tl["mean"] == pytest.approx(T.mean(), rel=2e-3)
    assert tl["var_total"] == pytest.approx(T.var(), rel=1e-2)
    assert min(tl["var_residual"], tl["var_Z_within_project"], tl["var_between_projects"]) >= 0


def test_joint_weights_preserve_marginals():
    for prof in moments.PROFILES:
        for rho in (0.0, 0.3, 1.0):
            J = moments.joint_weights(prof, rho)
            assert J.sum() == pytest.approx(1)
            assert np.allclose(J.sum(axis=1), moments.PROFILES[prof]) and np.allclose(J.sum(axis=0), moments.PROFILES[prof])
    rep = moments.noise_profiles_report([5000, 15000, 25000], [0, 0.25, 0.5])
    c = rep["uniform|rho=0.0"]["coded_Z1_Z2"]["corr"]
    assert abs(c[0][1]) < 1e-12                                              # independência por construção
    # Z_rel e Z_irr: correlação quase nula, mas suporte NÃO retangular (9 pontos, marginais com mais de 3 valores cada):
    # correlação ~0 não implica independência (seção 5.2)
    sc = rep["uniform|rho=0.0"]["scenarios"]
    rel, irr = {r["z_rel_tokens"] for r in sc}, {r["z_irr_tokens"] for r in sc}
    assert len({(r["z_rel_tokens"], r["z_irr_tokens"]) for r in sc}) == 9 < len(rel) * len(irr)


def _toy(rng, kx=2, kz=2):
    B = rng.normal(size=(kx, kx))
    return robust.RobustModel(["x1", "x2"], ["z1", "z2"], "c", 1.0, rng.normal(size=kx), (B + B.T) / 2, rng.normal(size=kz),
                              rng.normal(size=(kx, kz)), 0.3, rng.normal(size=kx), rng.normal(size=kz), np.zeros((kz, kz)), 0.5, [])


def test_variance_matrix_equals_expansion_and_psd_hessian():
    rng = np.random.default_rng(4)
    m = _toy(rng)
    A = rng.normal(size=(2, 2))
    SZ = A @ A.T
    for c in (-1.0, 1.0):
        th0, d, Dv = m.variance_quadratic(SZ, c)
        for _ in range(5):
            x = rng.uniform(-1, 1, 2)
            assert m.variance(x, SZ, c=c) == pytest.approx(th0 + d @ x + x @ Dv @ x, rel=1e-10)
        H = moments.hessian_audit(lambda x: m.variance(x, SZ, c=c), rng.uniform(-1, 1, (4, 2)),
                                  analytic=lambda x: m.hessian_variance(SZ))
        assert H["all_convex"] and max(p["rel_diff_vs_analytic"] for p in H["points"]) < 1e-5
    assert classify(m.hessian_variance(SZ))["class"] in ("convex", "strictly_convex")


def test_lognormal_mean_hessian_is_not_the_regression_hessian():
    """A média de T = exp(eta + s2/2) com eta quadrática convexa é convexa (composição), mas com eta côncava pode ser
    indefinida: a convexidade na escala ln não se transfere automaticamente (seção 7.3)."""
    f = lambda x: float(np.exp(1 - 0.8 * x[0] ** 2 + 2.0 * x[0] + 0.02))
    H = moments.hessian_audit(f, [[1.0], [-1.0]])
    assert H["classes"] != ["strictly_concave"] and not H["all_convex"]


# ---------------- simulação v1.1 (D30) ----------------
def test_domain_is_executable():
    D = simv11.domain()
    assert len(D) == 78
    turns = 12 + 6 * D[:, 1]
    assert np.allclose(turns, np.round(turns)) and turns.min() == 6 and turns.max() == 18
    assert set(np.unique(D[:, 2])) == {-1.0, 1.0}


def test_true_success_probability_by_quadrature_matches_mc():
    w = simv11.World(simv11.SCENARIOS["S1"])
    p_gh = float(w.p_success(0.0, 0.5, 1.0, 1.0, "P01"))
    rng = np.random.default_rng(5)
    rows = [{"x1": 0.0, "x2": 0.5, "z1": 0.0, "z2": 1.0, "c": 1.0, "pid": "P01"}] * 200_000
    s = w.draw(rows, rng)
    assert 0 < p_gh < 1 and p_gh == pytest.approx(s["success"].mean(), abs=4e-3)
    assert set(np.unique(s["Q_req"])) <= {12.5 * k for k in range(9)}


def test_s6_has_no_feasible_point_and_shares_add_up():
    r = simv11.run_scenario(simv11.SCENARIOS["S6"], n_rep=4, seed=11, margin=0.02)
    assert r["truth"]["n_true_feasible"] == 0 and r["truth"]["true_optimum"] is None
    for d in r["summary"]["methods"].values():
        tot = d["share_total_true_feasible"] + d["share_total_false_solution"] + d["share_total_no_solution"]
        assert tot == pytest.approx(1.0) and d["share_total_true_feasible"] == 0


def test_no_failures_means_abstention_for_model_based_methods():
    r = simv11.run_scenario(simv11.SCENARIOS["S2"].with_cv(0.05), n_rep=6, seed=3, margin=0.02)
    st = r["summary"]["quality_model_status"]
    n_ne = st.get("not_estimable", 0)
    for m in ("plug_in", "calibrated_margin", "simultaneous_band"):
        assert r["summary"]["methods"][m]["share_total_no_solution"] >= n_ne / 6 - 1e-12


# ---------------- banco (migração versionada) ----------------
def test_db_migration_adds_tables_without_renaming(tmp_path):
    con = db.connect(tmp_path / "x.sqlite")
    assert con.execute("PRAGMA user_version").fetchone()[0] == len(db.MIGRATIONS)
    tabs = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"token_metrics", "quality_v11", "costs", "quality"} <= tabs
    cols = [r[1] for r in con.execute("PRAGMA table_info(costs)")]
    assert "y1_total" in cols
    con.close()
    con = db.connect(tmp_path / "x.sqlite")                                  # idempotente
    assert con.execute("PRAGMA user_version").fetchone()[0] == len(db.MIGRATIONS)
