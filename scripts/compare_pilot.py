"""Comparação descritiva dos ensaios válidos do piloto (sem inferência: n = 1 por configuração).

Lê results/*/pilot/*/result.json com status 'completed' e data_kind 'real'; ignora 'blocked'.
Saídas: reports/pilot/pilot_comparison.{csv,md} e tokens por tarefa (soma conferida com o total).
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "pilot"


def load():
    runs = []
    for p in sorted((ROOT / "results").glob("*/pilot/*/result.json")):
        v2 = p.parent / "result_v2.json"   # avaliador v2 (D21) quando disponível
        r = json.loads((v2 if v2.exists() else p).read_text(encoding="utf-8"))
        if r["status"] != "completed" or r["data_kind"] != "real":
            continue
        d = p.parent
        ev = sorted((json.loads(l) for l in open(d / "telemetry.jsonl", encoding="utf-8")), key=lambda x: x["timestamp"] or "")
        tasks = list(csv.DictReader(open(d / "tasks.csv", encoding="utf-8")))
        runs.append((r, ev, tasks))
    return runs


def main() -> int:
    runs = load()
    if not runs:
        print("nenhum ensaio válido")
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for r, ev, tasks in runs:
        u, q, fp = r["usage"], r["responses"], r["factors_planned"]
        per = [int(t["tokens_total"]) if t.get("tokens_total") not in (None, "") else None for t in tasks]
        rows.append({
            "run_id": r["run_id"], "evaluator": "v2" if any(n.startswith("reavaliado com avaliador v2") for n in r["notes"]) else "v1", "project": r["project_id"], "x1": fp["x1_context_tokens"], "x2_max_turns": fp["x2_max_turns"],
            "z1": fp["z1_history_tokens"], "z2_pct": fp["z2_irrelevant_pct"],
            "tokens_total": u["tokens_total"], "tokens_uncached": u["tokens_total"] - u["tokens_cache_read"],
            "cache_read": u["tokens_cache_read"], "cache_creation": u["tokens_cache_creation"], "output": u["tokens_output"],
            "requests": len(ev), "first_request_cache_creation": ev[0]["cache_creation_input_tokens"] if ev else None,
            "tasks_correct": q["tasks_correct"], "quality_pct": q["quality_pct"], "retention_pct": q["retention_pct"],
            "critical": f"{q['critical_tests_passed']}/{q['critical_tests_planned']}", "elapsed_s": round(q["elapsed_seconds"], 1),
            "eta_per_million": round(q["eta_per_million"], 3) if q["eta_per_million"] else None,
            "max_turns_observed": max((int(t["num_turns"]) for t in tasks if t.get("num_turns")), default=None),
            "per_task_sum_matches": (None not in per and sum(per) == u["tokens_total"]),
            "per_task_tokens": " ".join(str(x) for x in per),
        })
    with open(OUT / "pilot_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    keys = [k for k in rows[0] if k != "per_task_tokens"]
    md = ["# Piloto — comparação descritiva (n = 1 por configuração; sem inferência)", "", "| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    md += ["| " + " | ".join(str(r[k]) for k in keys) + " |" for r in rows]
    (OUT / "pilot_comparison.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        print({k: r[k] for k in keys})
    return 0


if __name__ == "__main__":
    sys.exit(main())
