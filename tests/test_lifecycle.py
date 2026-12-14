"""Static, Adaptive, domínio de validade e indicadores (dados sintéticos)."""
import numpy as np
import pytest

from morsm import adaptive, generalization, indicators, static


def _model(holdout=False):
    return {"responses": ["T", "Q"], "variables": {"x": ["x1", "x2"]}, "transformations": {"T": "log"},
            "noise_distribution": {"type": "reference"}, "validity_region": {}, "decision_criteria": {},
            "constraints": {}, "risk_limits": {}, "reference_configurations": {},
            "data_provenance": {"groups": ["A"], "contains_holdout": holdout}}


def test_static_freeze_verify_and_tamper(tmp_path):
    v = static.freeze(_model(), [{"term": "Intercept", "estimate": 1.0}], "# card", {"margin": 2}, tmp_path, "v1")
    assert static.verify(v)["ok"]
    assert static.load(v)["status"] == "FROZEN"
    with pytest.raises(static.FrozenError):
        static.freeze(_model(), [], "", {}, tmp_path, "v1")
    (v / "static_model_card.md").write_text("alterado", encoding="utf-8")
    assert not static.verify(v)["ok"]
    with pytest.raises(static.FrozenError):
        static.load(v)


def test_static_refuses_holdout_data(tmp_path):
    with pytest.raises(static.FrozenError):
        static.freeze(_model(holdout=True), [], "", {}, tmp_path, "v1")


def test_prequential_order_is_enforced(tmp_path):
    log = adaptive.PrequentialLog(tmp_path / "preq.jsonl")
    with pytest.raises(adaptive.ProtocolError):
        log.observe("t1", {"T": 10})
    log.predict("t1", "v1", {"T": 100.0}, {"T": 10.0})
    assert not log.can_update_with(["t1"])
    r = log.observe("t1", {"T": 120.0})
    assert r["error"]["T"] == 20 and r["z"]["T"] == 2
    assert log.can_update_with(["t1"])
    with pytest.raises(adaptive.ProtocolError):
        log.predict("t1", "v1", {"T": 1.0})
    # reabrir o log preserva o estado
    log2 = adaptive.PrequentialLog(tmp_path / "preq.jsonl")
    assert log2.can_update_with(["t1"])
    assert log2.errors("T").tolist() == [20.0]


def test_ewma_and_cusum_detect_shift():
    rng = np.random.default_rng(0)
    x = np.r_[rng.normal(0, 1, 50), rng.normal(2.5, 1, 30)]
    assert any(i >= 50 for i in adaptive.ewma(x, sigma=1.0)["alarms"])
    assert any(i >= 50 for i in adaptive.cusum(x)["alarms"])


def test_registry_champion_challenger_and_rollback(tmp_path):
    reg = adaptive.Registry(tmp_path / "adaptive" / "registry.json", static_dir=tmp_path / "static")
    reg.register("a0", {}, None)
    reg.register("a1", {}, "a0", cost_tokens=1000)
    crit = {"rmse_T_rel_improvement": 0.05, "max_quality_drop": 0.0}
    assert not reg.challenge("a1", {"rmse_T": 100, "mean_Q": 90}, {"rmse_T": 99, "mean_Q": 90}, crit)["promoted"]
    assert reg.challenge("a1", {"rmse_T": 100, "mean_Q": 90}, {"rmse_T": 80, "mean_Q": 90}, crit)["promoted"]
    assert reg.champion == "a1"
    assert reg.rollback() == "a0" and reg.champion == "a0"
    with pytest.raises(adaptive.ProtocolError):
        adaptive.Registry(tmp_path / "static" / "x.json", static_dir=tmp_path / "static")


def test_rls_converges():
    rng = np.random.default_rng(1)
    beta_true = np.array([1.0, -2.0, 0.5])
    b, P = np.zeros(3), np.eye(3) * 1e3
    for _ in range(300):
        x = rng.normal(size=3)
        b, P = adaptive.recursive_least_squares(b, P, x, x @ beta_true + 0.01 * rng.normal())
    assert np.allclose(b, beta_true, atol=0.01)


def test_domain_flags_extrapolation():
    rng = np.random.default_rng(2)
    W = rng.normal([500, 10], [100, 2], size=(40, 2))
    dom = generalization.fit_domain(W, ["loc", "files"], categories={"lang": ["ts", "py"]})
    assert dom.check([500, 10], {"lang": "ts"})["in_domain"]
    far = dom.check([5000, 60], {"lang": "rust"})
    assert not far["in_domain"] and far["recommended_mode"] == "safe" and len(far["reasons"]) == 3
    assert generalization.Domain.from_dict(dom.to_dict()).mahalanobis([500, 10]) == pytest.approx(dom.mahalanobis([500, 10]))


def test_indicators_handle_zero_and_missing():
    assert indicators.eta(5, 1_000_000).value == 5
    assert indicators.ctc(1000, 0).value is None
    assert indicators.ctc(1000, None).value is None
    assert indicators.economy_pct(75, 100).value == pytest.approx(25)
    assert indicators.variance_reduction_pct(70, 100).value == pytest.approx(30)
    assert indicators.productivity_gain_pct(1.2, 1.0).value == pytest.approx(20)
    assert indicators.retention_pct(19, 20).value == pytest.approx(95)
    assert indicators.net_economy(1000, {"exec": 600, "skill": 50}).value == 350
    assert indicators.net_economy(1000, {"exec": 600, "skill": None}).value is None
    assert indicators.break_even(1e6, 0).value is None
    assert indicators.break_even(1e6, 500).value == 2000
    assert indicators.quality_score({"r1": 2, "r2": 1}, {"r1": 1.0, "r2": 0.0}).value == pytest.approx(200 / 3)
    assert indicators.quality_score({"r1": 1}, {"r1": None}).value is None
