"""Teste de recuperação da otimização (D23): âncoras do piloto, níveis recalibrados e simulação rotulada."""
import numpy as np

from morsm import optsim, plan


def test_anchors_come_from_pilot_and_are_consistent():
    a = optsim.pilot_anchors()
    assert len(a["gamma_pairs"]) == 3 and all(1.6 < p["ratio"] < 1.7 for p in a["gamma_pairs"])
    assert 0.85 < a["r_x2_center"] < 0.95 and set(a["projects"]) == {"P01", "P02", "P03", "P04"}
    assert all(80_000 < p["A"] < 120_000 for p in a["projects"].values())


def test_cost_model_reproduces_conventional_pilot_runs():
    a = optsim.pilot_anchors()
    for pid, p in a["projects"].items():
        lv = {"x1": [0, 0, 0], "z1": [p["S_conv"]] * 3}
        y = optsim.y1_true(a, lv, pid, 0.0, 1.0, 0.0)   # x2 = +1: r = 1 (sem limite); X1 = 0; Z1 = pacote do ensaio
        assert abs(float(y) - p["Y1_conv"]) < 1e-6 * p["Y1_conv"]


def test_recalibrated_levels_do_not_rewrite_the_executed_pilot_plan():
    lv = plan._levels()
    assert lv["x1"] == [1000, 2000, 3000] and lv["z1"] == [5000, 15000, 25000]
    trials = plan.pilot_plan()
    low = [t for t in trials if t["config"] == "candidate_low"]
    assert all(t["x1_tokens"] == 2000 and t["x2_max_turns"] == 12 for t in low)
    assert all(t["z1_tokens"] == 25000 for t in trials if t["z1_tokens"] is not None)


def test_population_truth_lies_in_model_space():
    c = optsim.population_coefficients(optsim.pilot_anchors(), plan._levels())
    for t in ("x1:z1", "x1^2", "x2^2", "z2", "c", "x2:z2"):
        assert abs(c[t]) < 1e-9
    assert c["x2:z1"] > 0 and c["z1"] > 0 and c["x1"] > 0


def test_simulation_is_labeled_and_reproducible():
    r1 = optsim.simulate(n_rep=4, cv=0.05, seed=3, n_grid=21)
    r2 = optsim.simulate(n_rep=4, cv=0.05, seed=3, n_grid=21)
    assert r1["data_class"] == "simulated" and r1["variants"] == r2["variants"]
    assert r1["true_optimum"]["x1"] == -1.0 and set(r1["variants"]) == set(optsim.VARIANTS)
    assert np.isclose(r1["true_optimum"]["J_Mtokens"], r2["true_optimum"]["J_Mtokens"])
