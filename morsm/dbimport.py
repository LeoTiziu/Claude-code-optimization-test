"""Importa results/**/result.json (+ telemetry, tests, compactions) no SQLite e exporta tabelas (seção 38 do prompt mestre).

Idempotente (INSERT OR IGNORE por chave). Separa a classe de dado: simulado nunca vira 'real'.
Parquet não é gerado (pyarrow ausente, L12); CSV, JSON e XLSX sim.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path

from . import bench, costs, db, quality, results

PHASE_CLASS = {"pilot": "pilot", "modeling": "modeling", "static_validation": "external_validation",
               "adaptive_validation": "adaptive_learning", "transfer": "real", "local_fixture": "fixture"}
STATUS = {"completed": "completed", "failed": "failed", "partial": "aborted", "blocked": "aborted", "not_started": "planned"}


def import_results(con: sqlite3.Connection, root: Path = results.RESULTS) -> dict:
    n = {"runs": 0, "token_events": 0, "tests": 0, "compactions": 0}
    for p in sorted(root.glob("*/*/*/result.json")):
        res = json.loads(p.read_text(encoding="utf-8"))
        d = p.parent
        slug = next(s for s, v in bench.BY_SLUG.items() if v["id"] == res["project_id"])
        pg = "development" if res["group"] == "A" else "holdout"
        con.execute("INSERT OR IGNORE INTO projects (project_id, language, grp, initial_commit_sha256, loc, files) VALUES (?,?,?,?,?,?)",
                    (res["project_id"], bench.BY_SLUG[slug]["lang"], pg, res["starter_hash"], res["project_features"].get("W1_loc"), res["project_features"].get("W2_files")))
        con.execute("INSERT OR IGNORE INTO workloads (workload_id, project_id, n_tasks, spec_sha256) VALUES (?,?,?,?)",
                    (res["workload_id"], res["project_id"], 10, res["workload_hash"]))
        for t in json.loads((bench.project_dir(slug) / "tasks.json").read_text(encoding="utf-8"))["tasks"]:
            con.execute("INSERT OR IGNORE INTO tasks (task_id, workload_id, seq, kind, critical) VALUES (?,?,?,?,?)",
                        (f"{res['workload_id']}-{t['id']}", res["workload_id"], int(t["id"][1:]), None, 0))
        dclass = "fixture" if res["data_kind"] == "simulated" else PHASE_CLASS[res["phase"]]
        con.execute("INSERT OR IGNORE INTO experiments (experiment_id, phase, protocol_version, data_class) VALUES (?,?,?,?)",
                    (f"{res['phase']}:{res['project_id']}", res["phase"], "v0", dclass))
        fp, fo = res["factors_planned"], res["factors_observed"]
        con.execute("INSERT OR IGNORE INTO trials (trial_id, experiment_id, workload_id, scenario_id, run_order, method, x_planned_json, x_observed_json, "
                    "compaction_assigned, compaction_occurred, status, agent_version, model, started_utc, data_class) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (res["run_id"], f"{res['phase']}:{res['project_id']}", res["workload_id"], None, res["execution_order"], res["method"],
                     json.dumps(fp), json.dumps(fo), fp["c1_compaction_policy"], None if fo["compaction_occurred"] is None else int(fo["compaction_occurred"]),
                     STATUS[res["status"]], res["agent_version"], res["model_id"], res["timestamp_utc"], dclass))
        r, u = res["responses"], res["usage"]
        con.execute("INSERT OR IGNORE INTO quality VALUES (?,?,?,?,?,?,?,?)",
                    (res["run_id"], r["quality_pct"], r["tasks_correct"], r["tasks_planned"], r["rework_count"], r["readiness"], r["critical_tests_passed"], r["critical_tests_planned"]))
        con.execute("INSERT OR IGNORE INTO costs VALUES (?,?,?,?,?,?)",
                    (res["run_id"], u["tokens_total"], (u["tokens_total"] - u["tokens_cache_read"]) if u["tokens_total"] is not None and u["tokens_cache_read"] is not None else None,
                     r["cost_usd"], r["cost_kind"], r["elapsed_seconds"]))
        tel = d / "telemetry.jsonl"
        events = [json.loads(l) for l in tel.read_text(encoding="utf-8").splitlines() if l.strip()] if tel.exists() else []
        if events:   # protocolo v1.1 (D27): indicadores paralelos; Y1 histórico intocado
            tm = costs.run_metrics(events, r["tasks_correct"])
            con.execute("INSERT OR IGNORE INTO token_metrics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (res["run_id"], tm["tokens_processed"], tm["tokens_without_cache_read"], tm["tokens_input"], tm["tokens_cache_create"],
                         tm["tokens_cache_read"], tm["tokens_output"], tm["tokens_equivalent_input_5m"], tm["tokens_equivalent_input_1h"],
                         tm["api_cost_equivalent_usd_5m"], tm["api_cost_equivalent_usd_1h"], tm["pricing"]["table"], tm["plan_usage_observed"],
                         tm["requests_unique"], tm["tokens_per_request"], tm["tasks_correct"], tm["tokens_per_correct_task"],
                         tm["final_response_tokens"], "v1"))
        for ver, tfile, rfile in (("v1", "tests.csv", "result.json"), ("v2", "tests_v2.csv", "result_v2.json")):
            if (d / tfile).exists() and (d / rfile).exists():
                rows = list(csv.DictReader(open(d / tfile, encoding="utf-8")))
                rd = json.loads((d / rfile).read_text(encoding="utf-8"))["responses"]["readiness"]
                qq = quality.quality_from_tests(rows, rd)
                if qq.get("status") == "not_observed":
                    continue
                b = lambda v: None if v is None else int(v)
                con.execute("INSERT OR IGNORE INTO quality_v11 VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                            (res["run_id"], ver, qq["quality_requirement_pct"], qq["quality_case_pct_executed"], qq["quality_case_pct_operational"],
                             qq["execution_coverage"], b(qq["critical_pass"]), b(qq["workload_success"]), quality.WORKLOAD_SUCCESS_RULE["version"],
                             qq["retention_pct"], b(qq["readiness"])))
        if tel.exists():
            for line in tel.read_text(encoding="utf-8").splitlines():
                e = json.loads(line)
                cur = con.execute("INSERT OR IGNORE INTO token_events VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                                  (e["source"], e["request_id"], res["run_id"], e["session_id"], e["model"], e["timestamp"], int(e["sidechain"]),
                                   e["input_tokens"], e["cache_creation_input_tokens"], e["cache_read_input_tokens"], e["output_tokens"]))
                n["token_events"] += cur.rowcount
        tests = d / "tests.csv"
        if tests.exists():
            for row in csv.DictReader(open(tests, encoding="utf-8")):
                if row.get("kind") == "acceptance":
                    cur = con.execute("INSERT OR IGNORE INTO test_results VALUES (?,?,?,?,?)",
                                      (res["run_id"], row["test_id"], row["requirement"], int(row["critical"] == "True"), row["status"]))
                    n["tests"] += cur.rowcount
        comp = d / "compactions.jsonl"
        if comp.exists():
            for i, line in enumerate(l for l in comp.read_text(encoding="utf-8").splitlines() if l.strip()):
                c = json.loads(line)
                cur = con.execute("INSERT OR IGNORE INTO compactions (trial_id, seq, trigger, summary_chars, source) VALUES (?,?,?,?,?)",
                                  (res["run_id"], i, c.get("trigger"), c.get("summary_chars"), "hook"))
                n["compactions"] += cur.rowcount
        n["runs"] += 1
    con.commit()
    return n


def export_tables(con: sqlite3.Connection, out: Path) -> list[Path]:
    """CSV, JSON e XLSX de todas as tabelas."""
    import openpyxl
    out.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    files = []
    for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        cur = con.execute(f"SELECT * FROM {t}")
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        with open(out / f"{t}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(cols)
            w.writerows(rows)
        (out / f"{t}.json").write_text(json.dumps([dict(zip(cols, r)) for r in rows], ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        ws = wb.create_sheet(t[:31])
        ws.append(cols)
        for r in rows:
            ws.append(list(r))
        files += [out / f"{t}.csv", out / f"{t}.json"]
    wb.save(out / "experiments.xlsx")
    return files + [out / "experiments.xlsx"]


def data_dictionary(con: sqlite3.Connection) -> str:
    lines = ["# Dicionário de dados (gerado de `morsm/db.py`)", "",
             "Classes de dado (`data_class`): " + ", ".join(db.DATA_CLASSES) + ".", ""]
    for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        lines += [f"## {t}", "", "| coluna | tipo | obrigatória | chave |", "|---|---|---|---|"]
        for _, name, typ, notnull, _, pk in con.execute(f"PRAGMA table_info({t})"):
            lines.append(f"| {name} | {typ or '—'} | {'sim' if notnull else 'não'} | {'PK' if pk else ''} |")
        fks = list(con.execute(f"PRAGMA foreign_key_list({t})"))
        if fks:
            lines.append("")
            lines += [f"- FK `{f[3]}` → `{f[2]}`" for f in fks]
        lines.append("")
    return "\n".join(lines)
