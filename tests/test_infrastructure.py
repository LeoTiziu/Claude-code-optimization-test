"""Telemetria, executor (dry-run), orçamento, banco e avaliador. Fixtures sintéticas."""
import json
import shutil
from pathlib import Path

import pytest

from morsm import budget, db, evaluate, runner, telemetry

ROOT = Path(__file__).resolve().parents[1]


def _assistant(rid, mid, inp, cc, cr, out, side=False):
    return json.dumps({"type": "assistant", "requestId": rid, "sessionId": "s1", "isSidechain": side,
                       "timestamp": "t", "message": {"id": mid, "model": "m",
                                                     "usage": {"input_tokens": inp, "cache_creation_input_tokens": cc,
                                                               "cache_read_input_tokens": cr, "output_tokens": out}}})


def test_transcript_dedup_by_request(tmp_path):
    lines = [_assistant("r1", "m1", 2, 100, 1000, 50)] * 3 + [_assistant("r2", "m2", 1, 0, 1100, 20, side=True),
                                                              '{"type":"user"}', "not json"]
    p = tmp_path / "t.jsonl"
    p.write_text("\n".join(lines), encoding="utf-8")
    ev, rep = telemetry.parse_transcript(p)
    agg = telemetry.aggregate(ev)
    assert agg["n_requests"] == 2 and rep["duplicates"] == 2 and rep["bad_json"] == 1
    assert agg["Y1_total"] == 2 + 100 + 1000 + 50 + 1 + 0 + 1100 + 20
    assert agg["Y1_uncached"] == 2 + 100 + 50 + 1 + 0 + 20
    assert agg["sidechain_requests"] == 1


def test_missing_usage_field_is_not_zero(tmp_path):
    rec = json.loads(_assistant("r1", "m1", 1, 1, 1, 1))
    del rec["message"]["usage"]["cache_read_input_tokens"]
    p = tmp_path / "t.jsonl"
    p.write_text(json.dumps(rec), encoding="utf-8")
    agg = telemetry.aggregate(telemetry.parse_transcript(p)[0])
    assert agg["complete"] is False and agg["Y1_total"] is None


def test_otlp_parsing_and_reconciliation():
    def attr(k, v):
        return {"key": k, "value": {"intValue": str(v)} if isinstance(v, int) else {"stringValue": v}}
    payload = {"resourceLogs": [{"resource": {"attributes": []}, "scopeLogs": [{"logRecords": [
        {"attributes": [attr("event.name", "api_request"), attr("request_id", "r1"), attr("input_tokens", 2),
                        attr("output_tokens", 50), attr("cache_read_tokens", 1000), attr("cache_creation_tokens", 100)]},
        {"attributes": [attr("event.name", "api_request"), attr("request_id", "r1"), attr("input_tokens", 2),
                        attr("output_tokens", 50), attr("cache_read_tokens", 1000), attr("cache_creation_tokens", 100)]},
        {"attributes": [attr("event.name", "compaction"), attr("trigger", "auto"), attr("pre_tokens", 150000),
                        attr("post_tokens", 20000)]}]}]}]}
    recs = telemetry.parse_otlp_logs(payload)
    ev = telemetry.otel_request_events(recs)
    assert len(ev) == 1 and ev[0].total == 1152
    comp = telemetry.otel_compactions(recs)
    assert comp[0]["pre_tokens"] == 150000
    a = telemetry.aggregate(ev)
    r = telemetry.reconcile(a, a)
    assert r["ok"]
    b = dict(a, output_tokens=80)
    assert not telemetry.reconcile(a, b)["ok"]


def _spec(tid="T-test"):
    return runner.TrialSpec(trial_id=tid, project="stockmanager", group="development",
                            tasks=[{"id": "T01", "prompt": "a"}, {"id": "T02", "prompt": "b"}],
                            x={"context_budget_tokens": 2000, "max_tool_calls": 12}, z={"z1": 5000, "z2": 0.0},
                            compaction="default", data_class="fixture")


def test_dry_run_builds_resume_chain_and_isolated_workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    starter = ROOT / "benchmarks" / "development" / "stockmanager" / "starter"
    led = budget.Ledger(tmp_path / "ledger.jsonl", None)
    r = runner.run_trial(_spec(), starter, runner.tree_sha256(starter), led, dry_run=True)
    assert r["status"] == "dry_run"
    c0, c1 = r["commands"]
    assert "--session-id" in c0 and "--resume" in c1
    assert c0[c0.index("--session-id") + 1] == c1[c1.index("--resume") + 1]
    assert "--strict-mcp-config" in c0 and "--setting-sources" in c0
    with pytest.raises(RuntimeError):  # nunca reutilizar workspace
        runner.run_trial(_spec(), starter, None, led, dry_run=True)


def test_workspace_inside_repo_is_refused(monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(ROOT / "runs" / "workspaces"))
    starter = ROOT / "benchmarks" / "development" / "stockmanager" / "starter"
    with pytest.raises(RuntimeError):
        runner.prepare_workspace(_spec("T-in"), starter, None)


def test_changed_initial_state_is_refused(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    starter = ROOT / "benchmarks" / "development" / "stockmanager" / "starter"
    with pytest.raises(RuntimeError):
        runner.prepare_workspace(_spec("T-sha"), starter, "0" * 64)


def test_autocompact_respects_cli_minimum():
    with pytest.raises(ValueError):
        runner.autocompact_arg("early_structured", 50_000)
    assert runner.autocompact_arg("early_structured", 120_000) == ["--autocompact", "120000"]


def test_budget_requires_authorization_and_limits(tmp_path):
    led = budget.Ledger(tmp_path / "l.jsonl", None)
    with pytest.raises(budget.BudgetError):
        led.check_can_start("t1")
    a = tmp_path / "a.json"
    a.write_text(json.dumps({"authorized": True, "phase": "pilot", "max_trials": 1, "max_total_tokens": 1000,
                             "max_tokens_per_trial": 600, "max_wall_minutes_per_trial": 1,
                             "authorized_by": "fixture", "authorized_utc": "x"}), encoding="utf-8")
    led = budget.Ledger(tmp_path / "l.jsonl", budget.Authorization.load(a))
    led.check_can_start("t1")
    led.record("trial_end", "t1", y1_total=500)
    with pytest.raises(budget.BudgetError):
        led.check_can_start("t2")  # limite de ensaios
    led2 = budget.Ledger(tmp_path / "l2.jsonl", budget.Authorization.load(a))
    led2.record("trial_end", "t0", y1_total=None)
    with pytest.raises(budget.BudgetError):
        led2.check_can_start("t1")  # falha de telemetria interrompe


def test_unauthorized_file_is_rejected(tmp_path):
    a = tmp_path / "a.json"
    a.write_text(json.dumps({"authorized": False}), encoding="utf-8")
    with pytest.raises(budget.BudgetError):
        budget.Authorization.load(a)


def test_db_schema_enforces_classes_and_exclusion_reason(tmp_path):
    con = db.connect(tmp_path / "x.db")
    con.execute("INSERT INTO projects VALUES ('p','typescript','development',NULL,NULL,NULL,NULL)")
    con.execute("INSERT INTO workloads VALUES ('w','p',NULL,NULL,NULL)")
    con.execute("INSERT INTO experiments VALUES ('e','pilot','0.1','pilot',NULL,NULL)")
    with pytest.raises(Exception):
        con.execute("INSERT INTO experiments VALUES ('e2','pilot','0.1','made_up',NULL,NULL)")
    with pytest.raises(Exception):
        con.execute("INSERT INTO trials (trial_id,experiment_id,workload_id,x_planned_json,status,data_class) "
                    "VALUES ('t','e','w','{}','excluded','pilot')")
    with pytest.raises(Exception):
        con.execute("INSERT INTO token_events (source,request_id,trial_id) VALUES ('x','r','nope')")


def test_hash_is_stable_across_line_endings(tmp_path):
    from morsm.hashing import content_sha256
    a, b, c = tmp_path / "a.txt", tmp_path / "b.txt", tmp_path / "c.bin"
    a.write_bytes(b"x\ny\n")
    b.write_bytes(b"x\r\ny\r\n")
    c.write_bytes(b"\x00\r\n")
    assert content_sha256(a) == content_sha256(b)
    assert content_sha256(c) != content_sha256(tmp_path / "a.txt")
    assert evaluate.verify_manifest()["ok"]


def test_evaluator_detects_broken_rule(tmp_path):
    """Mutante: remover a proteção contra saldo negativo deve derrubar R5 (crítico)."""
    ref = ROOT / "evaluator" / "reference_solutions" / "stockmanager"
    sol = tmp_path / "sol"
    shutil.copytree(ref, sol)
    f = sol / "src" / "stock.ts"
    src = f.read_text(encoding="utf-8")
    mutated = src.replace('if (q > p.quantity) throw new StockError("INSUFFICIENT_STOCK");', "")
    assert mutated != src
    f.write_text(mutated, encoding="utf-8")
    r = evaluate.evaluate("stockmanager", sol)
    assert r["requirement_satisfaction"]["R5"] < 1 and r["Q"] < 100
    assert r["critical_passed"] < r["critical_total"]
