"""Testes da CLI: comandos sem dados devem recusar (código 2), nunca simular."""
import json
from pathlib import Path

from morsm import cli, features

ROOT = Path(__file__).resolve().parents[1]


def test_commands_requiring_data_refuse(capsys):
    for name in ("analyze", "optimize", "freeze", "adapt", "run"):
        assert cli.main([name]) == 2
        assert json.loads(capsys.readouterr().out)["status"] == "pending_prerequisite"


def test_recommend_without_static_model_is_safe_mode(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "STATIC_DIR", tmp_path / "none")
    assert cli.main(["recommend", str(ROOT / "benchmarks" / "development" / "stockmanager" / "starter")]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["recommendation"]["mode"] == "safe" and "NÃO derivada" in out["recommendation"]["basis"]


def test_experiment_execute_without_authorization_refuses(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "AUTH_DIR", tmp_path / "auth")
    assert cli.main(["experiment", "--phase", "pilot", "--execute"]) == 2


def test_experiment_dry_run(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    monkeypatch.setattr(cli, "LEDGER", tmp_path / "ledger.jsonl")
    assert cli.main(["experiment", "--phase", "pilot"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["mode"] == "dry_run" and len(out["trials"]) == 8
    assert all(t["status"] == "dry_run" and t["n_calls"] == 10 for t in out["trials"])


def test_features_on_reference_projects():
    f = features.project_features(ROOT / "benchmarks" / "development" / "routeoptimizer" / "starter")
    assert f["W7_language"] == "python" and f["W1_loc"] > 30 and f["W2_files"] >= 4 and f["W9_has_initial_tests"] is True


def test_committed_cad_follows_selection_rule_d19():
    d = json.loads((ROOT / "experiment" / "design" / "cad_phase2_diagnostics.json").read_text(encoding="utf-8"))
    comp = d["criteria_comparison"]
    best = min(v["pv_grid_max"] for v in comp.values())
    assert comp[d["chosen_criterion"]]["pv_grid_max"] <= 2 * best
    assert d["diagnostics_chosen"]["full_rank"] and d["diagnostics_chosen"]["df_pure_error_treatment"] >= 8