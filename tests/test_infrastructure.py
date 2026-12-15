"""Telemetria, orçamento, banco, hash, executor (dry-run e fixture), resultados e avaliador. Fixtures sintéticas."""
import json
import shutil
from pathlib import Path

import pytest

from morsm import bench, budget, db, evaluate, results, runner, telemetry

ROOT = Path(__file__).resolve().parents[1]


# ---------- telemetria ----------
def _assistant(rid, mid, inp, cc, cr, out, side=False):
    return json.dumps({"type": "assistant", "requestId": rid, "sessionId": "s1", "isSidechain": side, "timestamp": "t",
                       "message": {"id": mid, "model": "m", "usage": {"input_tokens": inp, "cache_creation_input_tokens": cc,
                                                                        "cache_read_input_tokens": cr, "output_tokens": out}}})


def test_transcript_dedup_by_request(tmp_path):
    lines = [_assistant("r1", "m1", 2, 100, 1000, 50)] * 3 + [_assistant("r2", "m2", 1, 0, 1100, 20, side=True), '{"type":"user"}', "not json"]
    p = tmp_path / "t.jsonl"
    p.write_text("\n".join(lines), encoding="utf-8")
    ev, rep = telemetry.parse_transcript(p)
    agg = telemetry.aggregate(ev)
    assert agg["n_requests"] == 2 and rep["duplicates"] == 2 and rep["bad_json"] == 1
    assert agg["Y1_total"] == 2 + 100 + 1000 + 50 + 1 + 0 + 1100 + 20
    assert agg["Y1_uncached"] == 2 + 100 + 50 + 1 + 0 + 20 and agg["sidechain_requests"] == 1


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
    base = [attr("request_id", "r1"), attr("input_tokens", 2), attr("output_tokens", 50), attr("cache_read_tokens", 1000), attr("cache_creation_tokens", 100)]
    payload = {"resourceLogs": [{"resource": {"attributes": []}, "scopeLogs": [{"logRecords": [
        {"attributes": [attr("event.name", "api_request")] + base}, {"attributes": [attr("event.name", "api_request")] + base},
        {"attributes": [attr("event.name", "compaction"), attr("trigger", "auto"), attr("pre_tokens", 150000), attr("post_tokens", 20000)]}]}]}]}
    recs = telemetry.parse_otlp_logs(payload)
    ev = telemetry.otel_request_events(recs)
    assert len(ev) == 1 and ev[0].total == 1152 and telemetry.otel_compactions(recs)[0]["pre_tokens"] == 150000
    a = telemetry.aggregate(ev)
    assert telemetry.reconcile(a, a)["ok"] and not telemetry.reconcile(a, dict(a, output_tokens=80))["ok"]


# ---------- orçamento e banco ----------
def test_budget_requires_authorization_and_limits(tmp_path):
    with pytest.raises(budget.BudgetError):
        budget.Ledger(tmp_path / "l.jsonl", None).check_can_start("t1")
    a = tmp_path / "a.json"
    a.write_text(json.dumps({"authorized": True, "phase": "pilot", "max_trials": 1, "max_total_tokens": 1000, "max_tokens_per_trial": 600,
                             "max_wall_minutes_per_trial": 1, "authorized_by": "fixture", "authorized_utc": "x"}), encoding="utf-8")
    led = budget.Ledger(tmp_path / "l.jsonl", budget.Authorization.load(a))
    led.check_can_start("t1")
    led.record("trial_end", "t1", y1_total=500)
    with pytest.raises(budget.BudgetError):
        led.check_can_start("t2")
    led2 = budget.Ledger(tmp_path / "l2.jsonl", budget.Authorization.load(a))
    led2.record("trial_end", "t0", y1_total=None)
    with pytest.raises(budget.BudgetError):
        led2.check_can_start("t1")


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
        con.execute("INSERT INTO trials (trial_id,experiment_id,workload_id,x_planned_json,status,data_class) VALUES ('t','e','w','{}','excluded','pilot')")
    with pytest.raises(Exception):
        con.execute("INSERT INTO token_events (source,request_id,trial_id) VALUES ('x','r','nope')")


def test_hash_is_stable_across_line_endings(tmp_path):
    from morsm.hashing import content_sha256
    a, b, c = tmp_path / "a.txt", tmp_path / "b.txt", tmp_path / "c.bin"
    a.write_bytes(b"x\ny\n")
    b.write_bytes(b"x\r\ny\r\n")
    c.write_bytes(b"\x00\r\n")
    assert content_sha256(a) == content_sha256(b) and content_sha256(c) != content_sha256(a)
    assert evaluate.verify_manifest()["ok"]


# ---------- executor ----------
def _spec(run_id="T-test", slug="stockmanager", **kw):
    base = dict(run_id=run_id, slug=slug, phase="pilot", x1_tokens=2000, x2_max_turns=12, z1_tokens=5000, z2_pct=25.0)
    base.update(kw)
    return runner.TrialSpec(**base)


def test_dry_run_builds_chain_flags_and_isolated_workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    r = runner.run_trial(_spec(), None, dry_run=True)
    assert r["status"] == "dry_run" and len(r["commands"]) == 10
    c0, c1 = r["commands"][0], r["commands"][1]
    assert "--session-id" in c0 and "--resume" in c1 and c0[c0.index("--session-id") + 1] == c1[c1.index("--resume") + 1]
    assert "--strict-mcp-config" in c0 and "--setting-sources" in c0 and c0[c0.index("--max-turns") + 1] == "12"
    ws = Path(r["workspace"])
    assert (ws / "CLAUDE.md").exists() and (ws / "node_modules").exists() and not (ws / "evaluator").exists()
    with pytest.raises(RuntimeError):
        runner.run_trial(_spec(), None, dry_run=True)   # nunca reutilizar workspace


def test_task_messages_carry_only_current_task_and_contract(tmp_path):
    tasks = runner.load_tasks("stockmanager")["tasks"]
    m1, m2, m10 = (runner.task_message("stockmanager", t, i == 0) for i, t in enumerate(tasks) if t["id"] in ("T01", "T02", "T10"))
    assert "Esclarecimentos congelados" in m1 and "## Tarefa T01" in m1
    assert "Esclarecimentos congelados" not in m2 and "F02" in m2 and "F03 " not in m2.split("Requisito vigente")[1][:80]
    for m in (m1, m2, m10):
        assert "cases.py" not in m and "oráculo" not in m.lower() and "independent_tests" not in m


def test_workspace_inside_repo_is_refused(monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(ROOT / "runs" / "workspaces"))
    with pytest.raises(RuntimeError):
        runner.prepare_workspace(_spec("T-in"), bench.starter_dir("stockmanager"))


def test_changed_initial_state_is_refused(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    with pytest.raises(RuntimeError):
        runner.prepare_workspace(_spec("T-sha"), bench.starter_dir("stockmanager"), "0" * 64)


def test_real_run_requires_authorization_and_real_data(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    with pytest.raises(budget.BudgetError):
        runner.run_trial(_spec("T-a"), budget.Ledger(tmp_path / "l.jsonl", None), dry_run=False)
    with pytest.raises(ValueError):
        runner.run_trial(_spec("T-b", data_kind="simulated"), None, dry_run=False)


def test_autocompact_respects_cli_minimum():
    with pytest.raises(ValueError):
        runner.autocompact_arg("early_structured", 50_000)
    assert runner.autocompact_arg("early_structured", 120_000) == ["--autocompact", "120000"]


# ---------- resultados e avaliador (fixture, sem IA) ----------
def _fixture_run(tmp_path, monkeypatch, slug, tree, run_id):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    spec = runner.TrialSpec(run_id=run_id, slug=slug, phase="local_fixture", data_kind="simulated", x1_tokens=None, z1_tokens=None)
    return runner.run_trial(spec, None, dry_run=False, fixture_tree=tree, results_root=tmp_path / "results")


@pytest.fixture(scope="module")
def ref_tree(tmp_path_factory):
    d = tmp_path_factory.mktemp("ref")
    return bench.assemble("stockmanager", d / "t", bench.reference_domain("stockmanager"), evaluate.reference_readme("stockmanager"))


def test_fixture_run_with_reference_is_valid_and_labeled_simulated(tmp_path, monkeypatch, ref_tree):
    r = _fixture_run(tmp_path, monkeypatch, "stockmanager", ref_tree, "FX-ref")
    res = r["result"]
    assert results.validate_result(res) == []
    assert res["data_kind"] == "simulated" and res["phase"] == "local_fixture"
    assert res["responses"]["tasks_correct"] == 10 and res["responses"]["quality_pct"] == 100 and res["responses"]["retention_pct"] == 100
    assert res["responses"]["tests_planned"] == 40 and res["responses"]["critical_tests_passed"] == res["responses"]["critical_tests_planned"]
    assert res["usage"]["tokens_total"] is None and res["usage"]["coverage"] == "unavailable"   # sem telemetria: nulo, nunca zero
    assert "tokens_total" in res["missing_reasons"] and res["responses"]["eta_per_million"] is None
    d = Path(r["result_dir"])
    for name in ("run_manifest.json", "usage.json", "tasks.csv", "tests.csv", "build.json", "compactions.jsonl", "result.json", "summary.md", "patch.diff", "telemetry.jsonl"):
        assert (d / name).exists(), name
    csv_rows = (tmp_path / "results" / "P01" / "experiments.csv").read_text(encoding="utf-8").strip().split("\n")
    assert len(csv_rows) == 2 and csv_rows[0].split(",") == results.FLAT_COLUMNS
    with pytest.raises(RuntimeError):
        _fixture_run(tmp_path, monkeypatch, "stockmanager", ref_tree, "FX-ref")   # nunca sobrescrever


def test_fixture_run_with_starter_scores_zero_not_null(tmp_path, monkeypatch):
    r = _fixture_run(tmp_path, monkeypatch, "stockmanager", bench.starter_dir("stockmanager"), "FX-start")
    res = r["result"]
    assert results.validate_result(res) == []
    assert res["responses"]["tasks_correct"] <= 1 and res["responses"]["quality_pct"] == 0
    assert res["responses"]["readiness"] == 1   # fumaça v2 (D21): só envelope; o starter responde OPERACAO_INVALIDA no envelope


def test_stage_scoring_counts_only_satisfiable_cases(ref_tree, tmp_path):
    snaps = {f"T{k:02d}": ref_tree for k in range(1, 11)}
    sc = evaluate.score_run("stockmanager", snaps)
    assert sc["tasks_correct"] == 10 and sc["final"]["regressions"] == []


def test_result_validation_catches_inconsistencies(tmp_path, monkeypatch, ref_tree):
    res = _fixture_run(tmp_path, monkeypatch, "stockmanager", ref_tree, "FX-v")["result"]
    bad = json.loads(json.dumps(res))
    bad["responses"]["tests_passed"] += 1
    assert any("tests_executed" in e for e in results.validate_result(bad))
    bad = json.loads(json.dumps(res))
    bad["data_kind"] = "real"
    assert any("local_fixture" in e for e in results.validate_result(bad))
    bad = json.loads(json.dumps(res))
    bad["usage"].update(coverage="complete", tokens_input_uncached=1, tokens_output=1, tokens_cache_read=1, tokens_cache_creation=1, tokens_total=9)
    assert any("dupla contagem" in e for e in results.validate_result(bad))
    bad = json.loads(json.dumps(res))
    bad["missing_reasons"].pop("tokens_total")
    assert any("sem motivo" in e for e in results.validate_result(bad))


def test_evaluator_requires_frozen_manifest(monkeypatch, tmp_path):
    monkeypatch.setattr(evaluate, "MANIFEST", tmp_path / "none.sha256")
    with pytest.raises(RuntimeError):
        evaluate.evaluate_tree("stockmanager", bench.starter_dir("stockmanager"))


def test_every_project_has_contract_tasks_starter_and_reserved_group_b():
    for slug, p in bench.BY_SLUG.items():
        d = bench.project_dir(slug)
        assert (d / "contract_public.md").exists() and (d / "tasks.json").exists() and (d / "starter").exists()
        assert len(runner.load_tasks(slug)["tasks"]) == 10
        assert (d.parent.name == "holdout") == (p["group"] == "B")


def test_long_context_scenario_adds_extension_without_changing_denominator(tmp_path, monkeypatch, ref_tree):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    dr = runner.run_trial(_spec("T-long", long_context=True), None, dry_run=True)
    assert len(dr["commands"]) == 15 and "--resume" in dr["commands"][14]
    spec = runner.TrialSpec(run_id="FX-long", slug="stockmanager", phase="local_fixture", data_kind="simulated", long_context=True)
    r = runner.run_trial(spec, None, dry_run=False, fixture_tree=ref_tree, results_root=tmp_path / "results")
    res = r["result"]
    assert results.validate_result(res) == []
    assert res["responses"]["tasks_planned"] == 10 and res["responses"]["tasks_correct"] == 10
    assert res["factors_planned"]["long_context_extension"] is True
    assert any("extensão de contexto longo até T15" in n and "regressões vs T10=[]" in n for n in res["notes"])
    build = json.loads((Path(r["result_dir"]) / "build.json").read_text(encoding="utf-8"))
    assert build["extension"]["snapshot"] == "T15" and build["extension"]["Q"] == 100

def test_each_request_is_assigned_to_exactly_one_task():
    import datetime as dt
    t0 = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    starts = [t0, t0 + dt.timedelta(seconds=10), t0 + dt.timedelta(seconds=20)]
    ev = [t0 + dt.timedelta(seconds=s) for s in (1, 9.999, 10, 10.5, 25)] + [t0 - dt.timedelta(seconds=1), None]
    assert runner.assign_to_tasks(ev, starts) == [0, 0, 1, 1, 2, None, None]

def test_usage_limit_is_detected_and_blocked_trials_do_not_use_a_slot(tmp_path):
    assert runner.usage_limited({"is_error": True, "result": "You've hit your 5-hour limit · resets 12:30am"})
    assert not runner.usage_limited({"is_error": True, "result": "Error: tests failed"})
    assert not runner.usage_limited({"is_error": False, "result": "usage limit discussed in README"})
    a = tmp_path / "a.json"
    a.write_text(json.dumps({"authorized": True, "phase": "pilot", "max_trials": 2, "max_total_tokens": 10**7, "max_tokens_per_trial": 10**6,
                             "max_wall_minutes_per_trial": 1, "authorized_by": "fixture", "authorized_utc": "x"}), encoding="utf-8")
    led = budget.Ledger(tmp_path / "l.jsonl", budget.Authorization.load(a))
    led.record("trial_end", "t1", status="completed", y1_total=100)
    led.record("trial_end", "t2", status="failed", y1_total=50)
    led.record("reclassify", "t2", status="blocked", reason="limite de uso")
    c = led.consumed()
    assert c["trials"] == 1 and c["blocked"] == 1 and c["tokens"] == 150
    led.check_can_start("t3")          # vaga liberada pelo bloqueado
    with pytest.raises(budget.BudgetError):
        led.check_can_start("t2")      # run_id bloqueado nunca é reutilizado

def _fake_cli(monkeypatch, tmp_path, outputs, y1_line_tokens):
    """Simula a CLI sem IA: cada chamada 'claude -p' devolve o próximo JSON de 'outputs'; o resto do subprocess é real."""
    import subprocess as sp
    real, calls = sp.run, []

    def fake(cmd, *a, **kw):
        if cmd and cmd[0] == "claude":
            if "--version" in cmd:
                return sp.CompletedProcess(cmd, 0, "fake-cli", "")
            o = outputs[min(len(calls), len(outputs) - 1)]
            calls.append(cmd)
            return sp.CompletedProcess(cmd, o.get("rc", 0), json.dumps(o["out"]), "")
        return real(cmd, *a, **kw)
    monkeypatch.setattr(runner.subprocess, "run", fake)
    tr = tmp_path / "transcript.jsonl"
    rec = json.loads(_assistant("r1", "m1", y1_line_tokens, 0, 0, 0))
    rec["timestamp"] = "2999-01-01T00:00:00Z"   # depois do início de qualquer tarefa: atribuído à última iniciada
    tr.write_text(json.dumps(rec) + "\n", encoding="utf-8")
    monkeypatch.setattr(runner, "find_transcript", lambda sid: tr)
    return calls


def _auth(tmp_path, **kw):
    d = {"authorized": True, "phase": "pilot", "max_trials": 5, "max_total_tokens": 10**7, "max_tokens_per_trial": 10**6,
         "max_wall_minutes_per_trial": 30, "authorized_by": "fixture", "authorized_utc": "x", **kw}
    a = tmp_path / "auth.json"
    a.write_text(json.dumps(d), encoding="utf-8")
    return budget.Authorization.load(a)


def test_max_turns_truncates_task_and_trial_continues(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    ok = {"out": {"type": "result", "subtype": "success", "is_error": False, "num_turns": 3}}
    hit = {"rc": 1, "out": {"type": "result", "subtype": "error_max_turns", "is_error": True, "num_turns": 13}}
    calls = _fake_cli(monkeypatch, tmp_path, [hit] + [ok] * 9, 100)
    led = budget.Ledger(tmp_path / "l.jsonl", _auth(tmp_path))
    r = runner.run_trial(_spec("T-trunc"), led, dry_run=False, results_root=tmp_path / "results")
    assert len(calls) == 10 and r["status"] == "completed"           # L19: segue até T10
    rows = (Path(r["result_dir"]) / "tasks.csv").read_text(encoding="utf-8").splitlines()
    assert "truncated" in rows[0] and len(rows) == 11
    assert any("truncadas no --max-turns" in n and "T01" in n for n in r["result"]["notes"])
    assert led.status_of()["T-trunc"] == "completed"
    fail = {"rc": 1, "out": {"type": "result", "subtype": "error_during_execution", "is_error": True}}
    calls = _fake_cli(monkeypatch, tmp_path, [fail], 100)
    r = runner.run_trial(_spec("T-fail"), led, dry_run=False, results_root=tmp_path / "results")
    assert len(calls) == 1 and r["status"] == "failed"               # outro erro continua encerrando o ensaio


def test_per_project_cap_stops_trial_between_tasks(tmp_path, monkeypatch):
    monkeypatch.setenv("MORSM_WORKSPACES", str(tmp_path / "runs"))
    auth = _auth(tmp_path, max_tokens_per_trial_by_project={"P01": 1000})
    assert auth.cap_for("P01") == 1000 and auth.cap_for("P02") == 10**6
    ok = {"out": {"type": "result", "subtype": "success", "is_error": False, "num_turns": 3}}
    calls = _fake_cli(monkeypatch, tmp_path, [ok], 1500)
    led = budget.Ledger(tmp_path / "l.jsonl", auth)
    r = runner.run_trial(_spec("T-cap"), led, dry_run=False, results_root=tmp_path / "results")
    assert len(calls) == 1 and r["status"] == "partial"              # L18: corte após T01, não ao fim do ensaio
    assert any("teto por ensaio após T01" in n for n in r["result"]["notes"])
    alerts = [x for x in led.entries() if x["kind"] == "alert"]
    assert alerts[0]["after_task"] == "T01" and alerts[0]["cap"] == 1000 and alerts[0]["y1_so_far"] == 1500


def test_one_of_and_envelope_expectations():
    from morsm.cases import ONE_OF, check_response, match
    assert match(ONE_OF(["a", "b"], 2), 2) and match(ONE_OF(["a", "b"], 2), ["a", "b"]) and not match(ONE_OF(["a", "b"], 2), 3)
    env = {"envelope": True}
    assert check_response(env, 0, {"ok": True, "data": 1}) is None
    assert check_response(env, 1, {"ok": False, "error": {"code": "OPERACAO_INVALIDA", "message": "x"}}) is None
    assert check_response(env, 0, {"ok": False, "error": {"code": "X"}}) is not None
    assert check_response(env, 0, {"data": 1}) is not None