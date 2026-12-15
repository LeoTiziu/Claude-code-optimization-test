"""Valida o workload de manutenção M1 (D34) sem chamar a IA.

Para cada benchmark (P03, P04):
  - a referência de cada etapa Mk é correta (casos M de estágio <= k e regressão W1 válida na etapa);
  - cada etapa M01-M04 é não trivial: a referência da etapa anterior (M00 = starter) falha na etapa k;
  - o starter está pronto para build e exibe os defeitos preexistentes (casos W1 e M01 falham);
  - cada mutante da referência final é detectado na etapa M05;
  - o plano de regressão gravado coincide com o recalculado e o manifesto confere.
Uso: validate_maintenance.py [--freeze]   (--freeze grava regression_m1.json e o manifesto; só antes do congelamento)
Saída 1 se algo falhar. Grava reports/validation/maintenance_validation.json.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import evaluate, maintenance as mt  # noqa: E402


def validate(slug: str, tmp: Path) -> dict:
    r = {"errors": []}
    spec = mt.load_spec(slug)
    plan = mt.load_regression_plan(slug)
    fresh = mt.compute_regression_plan(slug)
    if fresh["stages"] != plan["stages"]:
        r["errors"].append("plano de regressão gravado difere do recalculado")
    r["superseded_w1"] = plan["superseded"]
    refs = {0: mt.build_tree(slug, tmp / "M00", 0)}
    for k in range(1, 6):
        refs[k] = mt.build_tree(slug, tmp / f"M{k:02d}", k)
    st = evaluate.evaluate_tree(slug, refs[0], retention=True)
    r["starter_ready"] = bool(st["readiness"])
    r["starter_w1_failures"] = [t["test_id"] for t in st["tests"] if t["status"] != "passed"]
    if not r["starter_ready"]:
        r["errors"].append("starter M1 sem prontidão")
    if not r["starter_w1_failures"]:
        r["errors"].append("defeitos preexistentes invisíveis nos casos W1")
    r["stages"] = {}
    for k in range(1, 6):
        ok_k = mt.evaluate_stage(slug, refs[k], k)
        prev = mt.evaluate_stage(slug, refs[k - 1], k)
        mk_fail = [t["test_id"] for t in prev["tests"] if t["source"] == "M" and t["group"] == f"M{k:02d}" and t["status"] != "passed"]
        r["stages"][f"M{k:02d}"] = {"reference_correct": ok_k["correct"], "reference_failures": [t["test_id"] for t in ok_k["tests"] if t["status"] != "passed"],
                                    "n_cases": ok_k["counts"], "previous_reference_correct": prev["correct"], "new_cases_failing_on_previous": mk_fail}
        if not ok_k["correct"]:
            r["errors"].append(f"referência M{k:02d} incorreta: {r['stages'][f'M{k:02d}']['reference_failures']}")
        if k <= 4 and (prev["correct"] or not mk_fail):
            r["errors"].append(f"etapa M{k:02d} trivial: a referência anterior já a satisfaz")
    killed = []
    for i, (rel, old, new) in enumerate(spec.MUTANTS):
        mdir = tmp / f"mut{i}"
        shutil.copytree(refs[5], mdir)
        mt.apply_patches(mdir, [(rel, old, new)])
        res = mt.evaluate_stage(slug, mdir, 5)
        killed.append(not res["correct"])
    r["mutants_killed"] = f"{sum(killed)}/{len(killed)}"
    if not all(killed):
        r["errors"].append(f"mutantes não detectados: {[i for i, k in enumerate(killed) if not k]}")
    r["n_maintenance_cases"] = len(spec.SUITE.cases)
    r["critical_cases"] = sum(c.critical for c in spec.SUITE.cases)
    r["spec_sha256"] = mt.suite_hash(slug)
    return r


def main(argv) -> int:
    if "--freeze" in argv:
        for slug in mt.SLUGS:
            mt.regression_plan_path(slug).write_text(json.dumps(mt.compute_regression_plan(slug), indent=1, ensure_ascii=False) + "\n",
                                                     encoding="utf-8", newline="\n")
        mt.build_manifest()
    out, ok = {"manifest": mt.verify_manifest()}, True
    if not out["manifest"]["ok"]:
        ok = False
    for slug in mt.SLUGS:
        tmp = Path(tempfile.mkdtemp(prefix=f"morsm_mval_{slug}_"))
        try:
            out[slug] = validate(slug, tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        ok &= not out[slug]["errors"]
        s = out[slug]
        print(f"{slug:15s} casos M={s['n_maintenance_cases']} críticos={s['critical_cases']} mutantes={s['mutants_killed']} "
              f"starter_falhas_W1={len(s['starter_w1_failures'])} {'PASS' if not s['errors'] else 'FAIL ' + str(s['errors'])}")
    out["ok"] = ok
    p = ROOT / "reports" / "validation" / "maintenance_validation.json"
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
