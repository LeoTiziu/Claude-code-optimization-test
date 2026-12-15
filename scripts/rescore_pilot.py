"""Reavalia, sem chamar a IA, os snapshots dos ensaios válidos do piloto com o avaliador atual (v2, D21).

Mantém result.json/tests.csv originais (v1) e grava result_v2.json e tests_v2.csv no mesmo diretório.
Usa a telemetria e os metadados já registrados; só a pontuação muda.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import bench, evaluate, results  # noqa: E402
from morsm.runner import workspace_root  # noqa: E402


def main() -> int:
    out = []
    for p in sorted((ROOT / "results").glob("*/pilot/*/result.json")):
        r1 = json.loads(p.read_text(encoding="utf-8"))
        if r1["status"] != "completed" or r1["data_kind"] != "real":
            continue
        rid, d = r1["run_id"], p.parent
        slug = next(s for s, v in bench.BY_SLUG.items() if v["id"] == r1["project_id"])
        snaps = workspace_root() / rid / "meta" / "snapshots"
        trees = {t.name: t for t in sorted(snaps.iterdir()) if t.is_dir()}
        score = evaluate.score_run(slug, trees)
        usage = json.loads((d / "usage.json").read_text(encoding="utf-8"))
        tasks = list(csv.DictReader(open(d / "tasks.csv", encoding="utf-8")))
        for t in tasks:
            t["num_turns"] = int(t["num_turns"]) if t.get("num_turns") else None
        comp = [json.loads(l) for l in open(d / "compactions.jsonl", encoding="utf-8") if l.strip()]
        man = json.loads((d / "run_manifest.json").read_text(encoding="utf-8"))
        run = dict(man["run"], status=r1["status"])
        r2 = results.build_result(run, score, usage if usage.get("Y1_total") is not None else None, comp,
                                  r1["responses"]["elapsed_seconds"], tasks, man.get("pack"),
                                  ["reavaliado com avaliador v2 (D21): fumaça por envelope; tolerância a 'colunas' como contagem (contrato v1.0 ambíguo)"])
        errs = results.validate_result(r2)
        if errs:
            print(rid, "ERRO", errs)
            return 1
        (d / "result_v2.json").write_text(json.dumps(r2, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
        results.write_csv(d / "tests_v2.csv", score["final"]["tests"] if score["final"] else [])
        a, b = r1["responses"], r2["responses"]
        out.append((rid, a["tasks_correct"], b["tasks_correct"], a["quality_pct"], b["quality_pct"], a["readiness"], b["readiness"]))
    print("run_id        tarefas v1->v2   Q v1->v2       prontidão v1->v2")
    for rid, t1, t2, q1, q2, r1_, r2_ in out:
        print(f"{rid:13s} {t1:>3} -> {t2:<3}      {q1} -> {q2}    {r1_} -> {r2_}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
