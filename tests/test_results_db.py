import json
from pathlib import Path

import pytest

from morsm import bench, compaction, db, dbimport, evaluate, long_context, results, runner

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def results_dir(tmp_path_factory):
    base = tmp_path_factory.mktemp("res")
    ws = base / "ws"
    import os
    os.environ["MORSM_WORKSPACES"] = str(ws)
    tree = bench.assemble("stockmanager", base / "tree", bench.reference_domain("stockmanager"), evaluate.reference_readme("stockmanager"))
    spec = runner.TrialSpec(run_id="FX-db", slug="stockmanager", phase="local_fixture", data_kind="simulated")
    runner.run_trial(spec, None, dry_run=False, fixture_tree=tree, results_root=base / "results")
    return base / "results"


def test_import_is_idempotent_and_keeps_fixture_class(tmp_path, results_dir):
    con = db.connect(tmp_path / "x.db")
    n1 = dbimport.import_results(con, results_dir)
    n2 = dbimport.import_results(con, results_dir)
    assert n1["runs"] == 1 and n1["tests"] == 40 and n2["tests"] == 0
    assert con.execute("SELECT data_class, status FROM trials").fetchall() == [("fixture", "completed")]
    assert con.execute("SELECT q_score, tasks_correct FROM quality").fetchone() == (100.0, 10)
    assert con.execute("SELECT y1_total FROM costs").fetchone() == (None,)   # nunca zero
    assert con.execute("SELECT COUNT(*) FROM tasks").fetchone() == (10,)


def test_export_and_dictionary(tmp_path, results_dir):
    con = db.connect(tmp_path / "x.db")
    dbimport.import_results(con, results_dir)
    files = dbimport.export_tables(con, tmp_path / "out")
    assert (tmp_path / "out" / "experiments.xlsx").exists() and (tmp_path / "out" / "trials.csv").exists() and len(files) > 20
    md = dbimport.data_dictionary(con)
    assert "## trials" in md and "data_class" in md and "FK" in md


def test_compaction_consolidation_and_adherence():
    hooks = [{"event": "PreCompact", "trigger": "auto", "ts": "t1"}, {"event": "PostCompact", "trigger": "auto", "summary_chars": 900, "ts": "t2"}]
    ev = compaction.consolidate(hooks, [{"pre_tokens": 150000, "post_tokens": 20000}])
    assert ev[0]["completed"] and ev[0]["pre_tokens"] == 150000 and ev[0]["sources"] == ["hook", "otel"]
    assert compaction.adherence("default", ev, 160000)["effect_demonstrable"] is True
    none = compaction.adherence("early_structured", [], 60000)
    assert none["occurred"] is False and "abaixo da janela" in none["reason_if_not"] and none["effect_demonstrable"] is False
    assert compaction.adherence("default", [], None)["reason_if_not"].startswith("contexto efetivo desconhecido")


def test_compaction_economy_requires_end_to_end_boundary():
    assert compaction.compaction_economy(1000, {"exec": 600, "compact": 50}, "end_to_end")["end_to_end_claim_allowed"] is True
    m = compaction.compaction_economy(1000, {"exec": 600}, "marginal")
    assert m["net_economy"] == 400 and m["end_to_end_claim_allowed"] is False
    assert compaction.compaction_economy(1000, {"exec": 600, "compact": None}, "end_to_end")["net_economy"] is None


def test_long_context_tasks_are_extra_and_unique():
    t = long_context.extension_tasks()
    assert [x["id"] for x in t] == ["T11", "T12", "T13", "T14", "T15"]
    assert len({x["request"] for x in t}) == len(t) and not any(x["in_productivity_denominator"] for x in t)
