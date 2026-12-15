"""Portaria de modelos (D33), workload de manutenção M1 (D34) e isolamento Docker (D35)."""
from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
import pytest

from morsm import budget, isolation, maintenance as mt, portaria, runner
from morsm.terms import ModelSpec

ROOT = Path(__file__).resolve().parents[1]


# ---------------- portaria ----------------
def _synthetic(rng, n_per=16, level_sd=1.0, noise=0.05):
    pids = np.repeat(["P01", "P02", "P03", "P04"], n_per)
    x = rng.uniform(-1, 1, len(pids))
    lv = dict(zip(["P01", "P02", "P03", "P04"], rng.normal(0, level_sd, 4)))
    y = 1 + 0.8 * x - 0.5 * x ** 2 + np.array([lv[p] for p in pids]) + noise * rng.standard_normal(len(pids))
    return {"x": x}, y, pids


BASE = ModelSpec(((), ("x",), ("x", "x")))


def test_block_design_held_out_project_has_zero_block_columns():
    spec, cols = portaria.block_design(BASE, ["P01", "P02", "P09"], ["P01", "P02", "P03"], block_x=("x",))
    assert spec.p == 3 + 2 + 2
    assert cols["blkP01"].tolist() == [1, 0, 0] and cols["blkP02"].tolist() == [0, 1, 0]


def test_continuous_known_projects_vs_new_project():
    d, y, pids = _synthetic(np.random.default_rng(1))
    known = portaria.assess_continuous(d, y, BASE, pids, response="y", purpose="optimization", data_class="simulated")
    new = portaria.assess_continuous(d, y, BASE, pids, response="y", purpose="optimization", data_class="simulated", target="new_project")
    assert known["verdict"] == "fit_for_optimization"
    assert known["cv_leave_one_project_out"]["R2_cv_within_project"] > 0.9
    assert new["verdict"] != "fit_for_optimization"                      # nível de projeto inédito imprevisível
    assert any("projeto inédito" in l for l in known["limitations"])


def test_real_data_without_analyzer_is_capped_at_exploration():
    d, y, pids = _synthetic(np.random.default_rng(2))
    r = portaria.assess_continuous(d, y, BASE, pids, response="y", purpose="optimization", data_class="real")
    assert r["verdict"] == "fit_for_exploration" and "analisador" in r["reason"]
    ok_rep = {"uso": "otimizacao", "n_erros": 0, "veredito": "APTO"}
    r2 = portaria.assess_continuous(d, y, BASE, pids, response="y", purpose="optimization", data_class="real", analyzer_report=ok_rep)
    assert r2["verdict"] == "fit_for_optimization"
    bad_rep = {"uso": "otimizacao", "n_erros": 2, "veredito": "INAPTO"}
    r3 = portaria.assess_continuous(d, y, BASE, pids, response="y", purpose="optimization", data_class="real", analyzer_report=bad_rep)
    assert r3["verdict"] == "fit_for_exploration"


def test_not_estimable_and_constant_binary():
    d = {"x": np.array([0.0, 1.0, 0.0, 1.0])}
    r = portaria.assess_continuous(d, np.array([1.0, 2.0, 1.1, 2.1]), BASE, ["P01", "P01", "P02", "P02"], response="y",
                                   purpose="optimization", data_class="simulated")
    assert r["verdict"] == "insufficient_evidence"
    X = np.column_stack([np.ones(8), np.linspace(-1, 1, 8)])
    b = portaria.assess_binary(X, ["1", "x"], np.ones(8), ["P01", "P02", "P03", "P04"] * 2, response="s", purpose="optimization", data_class="pilot")
    assert b["verdict"] == "insufficient_evidence"


# ---------------- manutenção M1 ----------------
def test_maintenance_manifest_and_public_tasks_do_not_leak():
    assert mt.verify_manifest()["ok"]
    for slug in mt.SLUGS:
        tasks = mt.load_tasks(slug)
        assert [t["id"] for t in tasks] == mt.STAGES
        text = " ".join(t["request"] for t in tasks)
        assert "m1.py" not in text and "maintenance" not in text and "independent_tests" not in text


def test_maintenance_starter_has_defects_and_final_reference_is_correct(tmp_path):
    st = mt.build_tree("dataanalyzer", tmp_path / "s", 0)
    ref = mt.build_tree("dataanalyzer", tmp_path / "r", 5)
    assert (st / "app" / "domain.py").read_text(encoding="utf-8") != (ref / "app" / "domain.py").read_text(encoding="utf-8")
    assert mt.evaluate_stage("dataanalyzer", ref, 5)["correct"]
    r1 = mt.evaluate_stage("dataanalyzer", st, 1)
    assert not r1["correct"] and r1["readiness"] == 1


def test_m1_workload_runs_end_to_end_in_fixture_mode(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    ref = mt.build_tree("routeoptimizer", tmp_path / "ref", 5)
    spec = runner.TrialSpec(run_id="M1-FIX", slug="routeoptimizer", phase="local_fixture", data_kind="simulated", workload="M1")
    r = runner.run_trial(spec, None, dry_run=False, fixture_tree=ref, results_root=tmp_path / "results")
    res = r["result"]
    # a mesma árvore final em todas as etapas: M02-M05 corretas; M01 falha porque a regressão da etapa M01 ainda exige k <= 5
    # (G07-04) e a árvore final já aceita k = 6 -- comportamento de etapa futura conta como regressão na etapa anterior
    assert res["workload_id"] == "P04-M1" and res["responses"]["tasks_planned"] == 5 and res["responses"]["tasks_correct"] == 4
    import csv
    rows = {x["task_id"]: x["correct"] for x in csv.DictReader(open(Path(r["result_dir"]) / "tasks.csv", encoding="utf-8"))}
    assert rows == {"M01": "False", "M02": "True", "M03": "True", "M04": "True", "M05": "True"}
    assert res["responses"]["quality_pct"] is None and "quality_pct" in res["missing_reasons"]


def test_m1_dry_run_and_invalid_combinations(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    dr = runner.run_trial(runner.TrialSpec(run_id="M1-DRY", slug="dataanalyzer", workload="M1"), None, dry_run=True)
    assert dr["status"] == "dry_run" and len(dr["commands"]) == 5 and dr["commands"][1][2].startswith("## Tarefa M02")
    with pytest.raises(ValueError):
        runner.run_trial(runner.TrialSpec(run_id="M1-LC", slug="dataanalyzer", workload="M1", long_context=True), None, dry_run=True)
    with pytest.raises(ValueError):
        mt.build_tree("stockmanager", tmp_path / "ts", 0)                 # M1 só nos benchmarks Python


# ---------------- isolamento Docker ----------------
def test_docker_plan_mounts_and_env_are_minimal(tmp_path):
    plan = isolation.DockerPlan(tmp_path / "ws", tmp_path / "meta")
    args = plan.docker_args()
    targets = [m[1] for m in plan.mounts()]
    assert targets == ["/workspace", "/home/agent", "/morsm_meta", "/morsm/morsm_hook.py", "/morsm/settings.json"]
    assert all(str(ROOT) not in m[0] or m[0] == str(isolation.HOOK) for m in plan.mounts())   # do repositório, só o hook
    for flag in ("--read-only", "--cap-drop", "no-new-privileges", "--pids-limit"):
        assert flag in args
    assert set(plan.env()) <= set(isolation.ENV_ALLOWLIST)
    sources = {Path(m[0]).resolve() for m in plan.mounts()}
    assert Path.home().resolve() not in sources and (Path.home() / ".claude").resolve() not in sources
    w = isolation.wrap(["claude", "-p", "x", "--settings", "C:/host/settings.json"], plan)
    assert w[0] == "docker" and w[w.index("--settings") + 1] == "/morsm/settings.json"


def test_real_docker_run_requires_declared_credentials(tmp_path, monkeypatch):
    with pytest.raises(RuntimeError):
        isolation.check_real_run_allowed(None)
    with pytest.raises(RuntimeError):
        isolation.check_real_run_allowed({"mode": "docker"})
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    auth = budget.Authorization("pilot", 1, 10**8, 10**7, 60, "teste", "2026-12-15", None, {"mode": "docker"})
    with pytest.raises(RuntimeError):
        runner.run_trial(runner.TrialSpec(run_id="D-1", slug="dataanalyzer", isolation="docker"), budget.Ledger(tmp_path / "l.jsonl", auth), dry_run=False)


def test_docker_dry_run_wraps_every_command(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    dr = runner.run_trial(runner.TrialSpec(run_id="D-DRY", slug="dataanalyzer", isolation="docker"), None, dry_run=True)
    assert all(c[0] == "docker" and isolation.AGENT_IMAGE in c for c in dr["commands"])
    assert (tmp_path / "runs" / "D-DRY" / "meta" / "settings_container.json").exists()


@pytest.mark.skipif(not isolation.docker_available() or shutil.which("docker") is None, reason="Docker indisponível")
def test_negative_probe_sees_no_protected_content(tmp_path):
    import subprocess
    if subprocess.run(["docker", "image", "inspect", isolation.PROBE_IMAGE], capture_output=True).returncode != 0:
        pytest.skip("imagem da sonda ausente (rode scripts/isolation_check.py)")
    ws = mt.build_tree("dataanalyzer", tmp_path / "w" / "workspace", 0)
    secret = (ROOT / "evaluator" / "independent_tests" / "dataanalyzer" / "cases.py")
    from morsm.hashing import content_sha256
    r = isolation.negative_probe(ws, tmp_path / "w" / "meta", [content_sha256(secret)], tmp_path / "w" / "probe")
    assert r["ok"], r.get("checks")
