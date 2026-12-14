"""FASE 05: valida cada benchmark.

Para cada projeto com testes independentes:
  - a solução de referência deve passar em 100% dos testes e estar pronta para execução;
  - o estado inicial (starter) deve falhar (senão o benchmark não mede nada);
  - cada requisito deve ter testes; total de testes registrado.
Grava reports/validation/benchmark_validation.json. Código de saída 1 se algo falhar.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import evaluate  # noqa: E402
from morsm.runner import tree_sha256  # noqa: E402


def main() -> int:
    out, ok = {}, True
    for tdir in sorted(p for p in (ROOT / "evaluator" / "independent_tests").iterdir() if p.is_dir()):
        proj = tdir.name
        grp = "development" if (ROOT / "benchmarks" / "development" / proj).exists() else "holdout"
        starter = ROOT / "benchmarks" / grp / proj / "starter"
        ref = evaluate.evaluate(proj, ROOT / "evaluator" / "reference_solutions" / proj)
        st = evaluate.evaluate(proj, starter)
        req = json.loads((tdir / "requirements.json").read_text(encoding="utf-8"))
        missing_req = [k for k in req["weights"] if ref["requirement_satisfaction"].get(k) is None]
        r = {
            "group": grp, "n_tests": ref["n_tests"], "reference_Q": ref["Q"], "reference_counts": ref["counts"],
            "reference_run_ready": ref["run_ready"], "starter_Q": st["Q"], "starter_counts": st["counts"],
            "starter_run_ready": st["run_ready"], "requirements_without_tests": missing_req,
            "untagged_tests": ref["untagged_tests"], "starter_sha256": tree_sha256(starter),
            "critical_total": ref["critical_total"],
        }
        r["pass"] = (ref["Q"] == 100 and ref["run_ready"] and ref["counts"]["failed"] == 0
                     and ref["counts"]["error"] == 0 and not missing_req and not ref["untagged_tests"]
                     and (st["Q"] is None or st["Q"] < 50))
        if not r["pass"]:
            r["reference_failures"] = [t["test_id"] for t in ref["tests"] if t["status"] != "passed"]
            r["reference_check_output"] = ref["check_output_tail"]
        ok &= r["pass"]
        out[proj] = r
        print(f"{proj:16s} tests={r['n_tests']:3d} refQ={r['reference_Q']} starterQ={r['starter_Q']} "
              f"crit={r['critical_total']} {'PASS' if r['pass'] else 'FAIL'}")
    p = ROOT / "reports" / "validation" / "benchmark_validation.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"total tests: {sum(r['n_tests'] for r in out.values())}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
