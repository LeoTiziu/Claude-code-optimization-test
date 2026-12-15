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
    assert out["mode"] == "dry_run" and len(out["trials"]) == 9   # 8 do plano + PILOT-REF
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

def test_report_export(capsys, tmp_path):
    assert cli.main(["report", "--export", "--db", str(tmp_path / "x.db"), "--out", str(tmp_path / "out")]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["exported_files"] > 20 and (tmp_path / "out" / "data_dictionary.md").exists()


def test_adapters_do_not_presume_codex_flags():
    from morsm import adapters
    c = adapters.get("claude_code")
    assert c.factor_mapping()["X2"].startswith("--max-turns") and c.factor_mapping()["C1"].startswith("--autocompact")
    cx = adapters.get("codex")
    assert all(v is None for v in cx.factor_mapping().values())
    import pytest
    with pytest.raises(adapters.AdapterUnavailable):
        cx.build_commands(None, [], None, "s")