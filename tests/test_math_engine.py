"""Testes do motor matemático. Todos os dados aqui são SINTÉTICOS (fixtures);
servem para validar fórmulas e código, nunca como evidência de desempenho."""
import numpy as np
import pytest

from morsm import convexity, design, inference, optimize, robust, rsm
from morsm.terms import ModelSpec, combined_array, conventional_rsm

XS, ZS = ["x1", "x2"], ["z1", "z2"]


def test_basic_combined_array_has_17_coefficients():
    spec = combined_array(XS, ZS, c="c")
    assert spec.p == 17
    assert spec.is_hierarchical()


def _synthetic(rng, beta_true, spec, n=200, noise=0.0):
    data = {v: rng.uniform(-1, 1, n) for v in spec.variables()}
    if "c" in data:
        data["c"] = rng.choice([-1.0, 1.0], n)
    y = spec.matrix(data) @ beta_true + noise * rng.standard_normal(n)
    return data, y


def test_ols_recovers_exact_coefficients():
    rng = np.random.default_rng(1)
    spec = combined_array(XS, ZS, c="c")
    beta = rng.normal(size=spec.p)
    data, y = _synthetic(rng, beta, spec)
    fit = rsm.fit_ols(data, y + 1e-9 * rng.standard_normal(len(y)), spec)
    assert np.allclose(fit.beta, beta, atol=1e-6)
    assert fit.diagnostics["R2"] > 0.999999


def test_ols_rejects_rank_deficient():
    spec = conventional_rsm(["x1"])
    data = {"x1": np.array([1.0, 1.0, 1.0, 1.0])}
    with pytest.raises(np.linalg.LinAlgError):
        rsm.fit_ols(data, [1, 2, 3, 4], spec)


def test_lack_of_fit_with_replicates():
    rng = np.random.default_rng(2)
    x = np.repeat([-1.0, -0.5, 0.0, 0.5, 1.0], 4)
    y = 2 + x + 3 * x ** 3 + 0.05 * rng.standard_normal(len(x))  # cúbico: linear deve falhar
    lof = rsm.fit_ols({"x1": x}, y, ModelSpec(((), ("x1",)))).diagnostics["lack_of_fit"]
    assert lof["estimable"] and lof["p"] < 1e-3
    assert lof["df_pure_error"] == 15


def _robust_model(rng):
    spec = combined_array(XS, ZS, c="c")
    beta = rng.normal(size=spec.p)
    return robust.from_fit(beta, spec, XS, ZS, "c", sigma2=0.3), spec, beta


def test_mean_and_variance_match_monte_carlo():
    rng = np.random.default_rng(3)
    mdl, spec, beta = _robust_model(rng)
    SZ = np.array([[0.5, 0.2], [0.2, 0.3]])
    muZ = np.array([0.1, -0.2])
    x, c = np.array([0.3, -0.6]), 1.0
    Z = rng.multivariate_normal(muZ, SZ, size=400_000)
    n = len(Z)
    data = {"x1": np.full(n, x[0]), "x2": np.full(n, x[1]), "z1": Z[:, 0], "z2": Z[:, 1], "c": np.full(n, c)}
    y = spec.matrix(data) @ beta + np.sqrt(0.3) * rng.standard_normal(n)
    assert mdl.mean(x, SZ, muZ, c) == pytest.approx(y.mean(), abs=0.01)
    assert mdl.variance(x, SZ, muZ, c) == pytest.approx(y.var(), rel=0.01)


def test_quadratic_noise_extension_matches_monte_carlo():
    rng = np.random.default_rng(4)
    spec = combined_array(XS, ZS, z_quadratic=True)
    beta = rng.normal(size=spec.p)
    mdl = robust.from_fit(beta, spec, XS, ZS, sigma2=0.1)
    SZ = np.array([[0.4, 0.1], [0.1, 0.2]])
    x = np.array([-0.2, 0.7])
    Z = rng.multivariate_normal([0, 0], SZ, size=400_000)
    n = len(Z)
    data = {"x1": np.full(n, x[0]), "x2": np.full(n, x[1]), "z1": Z[:, 0], "z2": Z[:, 1]}
    y = spec.matrix(data) @ beta + np.sqrt(0.1) * rng.standard_normal(n)
    assert mdl.mean(x, SZ) == pytest.approx(y.mean(), abs=0.01)
    assert mdl.variance(x, SZ) == pytest.approx(y.var(), rel=0.015)


def test_variance_quadratic_form_equals_direct_formula():
    rng = np.random.default_rng(5)
    mdl, *_ = _robust_model(rng)
    SZ = np.diag([0.6, 0.25])
    for c in (-1.0, 1.0):
        th0, d, Dv = mdl.variance_quadratic(SZ, c)
        for x in rng.uniform(-1, 1, (20, 2)):
            assert th0 + d @ x + x @ Dv @ x == pytest.approx(mdl.variance(x, SZ, c=c))


def test_hessians_match_numerical_differentiation():
    rng = np.random.default_rng(6)
    mdl, *_ = _robust_model(rng)
    SZ = np.diag([0.5, 0.5])
    x0 = np.array([0.1, 0.2])
    Hm = convexity.numerical_hessian(lambda x: mdl.mean(x, SZ), x0)
    Hv = convexity.numerical_hessian(lambda x: mdl.variance(x, SZ), x0)
    assert np.allclose(Hm, mdl.hessian_mean(), atol=1e-5)
    assert np.allclose(Hv, mdl.hessian_variance(SZ), atol=1e-5)


@pytest.mark.parametrize("seed", range(25))
def test_variance_hessian_is_psd_under_assumptions(seed):
    rng = np.random.default_rng(seed)
    kx, kz = rng.integers(1, 5), rng.integers(1, 5)
    D = rng.normal(size=(kx, kz))
    A = rng.normal(size=(kz, kz))
    SZ = A @ A.T  # covariância válida
    H = 2 * D @ SZ @ D.T
    assert convexity.classify(H)["class"] in {"convex", "strictly_convex", "constant_or_degenerate"}
    assert robust.is_psd(H)


def test_classification_cases():
    assert convexity.classify(np.diag([1, 2]))["class"] == "strictly_convex"
    assert convexity.classify(np.diag([1, 0]))["class"] == "convex"
    assert convexity.classify(np.diag([-1, -2]))["class"] == "strictly_concave"
    assert convexity.classify(np.diag([-1, 0]))["class"] == "concave"
    assert convexity.classify(np.diag([1, -1]))["class"] == "indefinite"
    assert convexity.classify(np.zeros((2, 2)))["class"] == "constant_or_degenerate"


def test_stationary_point_known_minimum():
    # f = (x1-0.5)^2 + 2(x2+0.25)^2 -> k = [-1, 1], B = diag(1, 2)
    sp = convexity.stationary_point([-1.0, 1.0], np.diag([1.0, 2.0]))
    assert sp["nature"] == "minimum"
    assert np.allclose(sp["x"], [0.5, -0.25])
    assert convexity.in_region(sp["x"], [-1, -1], [1, 1])


def test_variance_decomposition_sums_to_total():
    rng = np.random.default_rng(7)
    mdl, *_ = _robust_model(rng)
    SZ = np.diag([0.5, 0.2])
    dec = mdl.variance_decomposition([0.2, 0.4], SZ)
    assert sum(dec["V_k"].values()) + dec["covariance_terms"] + dec["residual"] == pytest.approx(dec["total"])
    assert sum(dec["P_k_percent"].values()) + dec["residual_percent"] == pytest.approx(100)


def test_response_covariance_is_psd():
    rng = np.random.default_rng(8)
    m1, *_ = _robust_model(rng)
    m2, *_ = _robust_model(rng)
    S = robust.response_covariance([m1, m2], [0.1, -0.3], np.diag([0.5, 0.5]), np.diag([0.2, 0.4]))
    assert robust.is_psd(S)


def test_combined_array_design_is_estimable_with_pure_error():
    spec = combined_array(XS, ZS, c="c")
    levels = {"x1": [-1, 0, 1], "x2": [-1, 0, 1], "z1": [-1, 1], "z2": [-1, 1], "c": [-1, 1]}
    blocks = [p for p in ["P1", "P2", "P3", "P4"] for _ in range(14)]
    d = design.optimal_design(spec, levels, blocks, kind="D", n_starts=2, max_iter=10, seed=1)
    pts, blk, _ = design.add_replicates(d["points"], d["blocks"], 8, seed=1)
    diag = design.diagnostics(spec, d["names"], pts, blk)
    assert diag["n_runs"] == 64 and diag["full_rank"]
    assert diag["df_pure_error_treatment"] >= 8
    assert max(diag["VIF"].values()) < 10
    order = design.randomize(64, blk, seed=3)
    assert sorted(order) == list(range(64))


def test_ds_criterion_rejects_singular_designs():
    spec = combined_array(XS, ZS, c="c")
    levels = {"x1": [-1, 0, 1], "x2": [-1, 0, 1], "z1": [-1, 0, 1], "z2": [-1, 0, 1], "c": [-1, 1]}
    blocks = [p for p in ["P1", "P2", "P3", "P4"] for _ in range(14)]
    interest = [t for t in spec.terms if len(t) == 2 and t[0] != t[1] and any(v in ZS for v in t)]
    X = design.model_matrix(spec, list(levels), np.zeros((56, 5)), blocks)
    assert design.criterion(X, "Ds", [spec.terms.index(t) for t in interest]) == -np.inf
    for seed in range(2):
        d = design.optimal_design(spec, levels, blocks, kind="Ds", interest_terms=interest,
                                  n_starts=4, max_iter=5, seed=seed)
        assert np.isfinite(d["value"])
        assert design.diagnostics(spec, d["names"], d["points"], d["blocks"])["full_rank"]


def test_pareto_and_hypervolume():
    F = np.array([[1, 5], [2, 3], [3, 4], [4, 1], [5, 5]])
    assert optimize.pareto_mask(F).tolist() == [True, True, False, True, False]
    # HV de um único ponto (1,1) com ref (2,2) = 1
    assert optimize.hypervolume(np.array([[1.0, 1.0]]), [2, 2]) == pytest.approx(1.0)


def test_epsilon_constraint_known_solution():
    f1 = lambda x: x[0] ** 2 + x[1] ** 2
    f2 = lambda x: (x[0] - 1) ** 2 + x[1] ** 2
    r = optimize.epsilon_constraint([f1, f2], 0, [None, 0.25], [(-1, 2), (-1, 1)])
    assert r["feasible"] and r["x"][0] == pytest.approx(0.5, abs=1e-4)


def test_desirability_and_nsga2_agree_on_simple_problem():
    f1 = lambda x: (x[0] - 0.2) ** 2
    f2 = lambda x: (x[0] - 0.8) ** 2
    res = optimize.nsga2([f1, f2], [(-1, 1)], pop=40, gens=40, seed=1)
    xs = res["X"][:, 0]
    assert xs.min() > 0.15 and xs.max() < 0.85  # fronteira = [0.2, 0.8]
    D = lambda x: optimize.overall_desirability([optimize.d_smaller(f1(x), 0, 1), optimize.d_smaller(f2(x), 0, 1)])
    assert optimize.maximize_desirability(D, [(-1, 1)])["x"][0] == pytest.approx(0.5, abs=1e-3)


def test_non_inferiority_logic():
    rng = np.random.default_rng(9)
    wl = np.repeat(np.arange(24), 2)
    base = rng.normal(90, 3, len(wl))
    r = inference.non_inferiority(base + 0.5 + rng.normal(0, 0.3, len(wl)), base, wl, margin=2)
    assert r["conclusion"] == "non_inferior" and r["n_clusters"] == 24
    r2 = inference.non_inferiority([90, 80], [91, 88], [0, 1], margin=2)
    assert r2["conclusion"] in {"inconclusive", "inferior"}
    assert inference.non_inferiority([90], [91], [0], margin=2)["conclusion"] == "inconclusive"
