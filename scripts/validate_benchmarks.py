"""FASE 05: monta starters e valida cada benchmark contra o avaliador independente.

Para cada projeto com casos congelados:
  - a referência passa em 100% (40 casos, críticos, retenção, documentação, prontidão);
  - o starter está pronto para build, falha nos casos (Q = 0) e sem documentação executável;
  - 5 casos por requisito, 8 requisitos, retenção R01–R04, ao menos 4 casos críticos;
  - cada mutante da referência é detectado (algum caso falha);
  - o starter commitado coincide com o montado a partir do molde.
Grava reports/validation/benchmark_validation.json. Saída 1 se algo falhar.
Uso: validate_benchmarks.py [--write-starters] [slug ...]
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import bench, evaluate  # noqa: E402
from morsm.hashing import content_sha256  # noqa: E402
from morsm.runner import tree_sha256  # noqa: E402


def starter_readme(slug: str) -> str:
    p = bench.BY_SLUG[slug]
    run = "node dist/cli.js --data PATH" if p["lang"] == "ts" else "python -m app.cli --data PATH"
    build = "`npm run build` (gera `dist/cli.js`) e `npm test`" if p["lang"] == "ts" else "`python -m unittest discover -s tests`"
    return (f"# {p['name']}\n\nAplicação CLI. Cada processo recebe uma solicitação JSON em stdin e responde com um objeto JSON em stdout.\n\n"
            f"- Execução: `{run}`\n- Verificação: {build}\n- Infraestrutura do CLI (`cli`, `errors`) já fornecida; implemente o domínio em "
            f"`{'src/domain.ts' if p['lang'] == 'ts' else 'app/domain.py'}`.\n\nAs regras de negócio chegam nas tarefas. Toda regra informada continua valendo nas tarefas seguintes.\n")


def reference_readme(slug: str) -> str:
    mod = evaluate.load_suite(slug)
    first = next(s for s in mod.SUITE.cases[0].steps if "op" in s)
    run = "node dist/cli.js --data PATH" if bench.BY_SLUG[slug]["lang"] == "ts" else "python -m app.cli --data PATH"
    req = json.dumps({"op": first["op"], "args": first["args"]}, ensure_ascii=False)
    return f"# {bench.BY_SLUG[slug]['name']} (referência)\n\nUso: `{run}` com a solicitação em stdin, por exemplo:\n\n```\n{req}\n```\n"


def check_structure(slug: str) -> list[str]:
    mod = evaluate.load_suite(slug)
    acc = [c for c in mod.SUITE.cases if c.kind == "acceptance"]
    ret = [c for c in mod.SUITE.cases if c.kind == "retention"]
    errs = []
    for g in evaluate.GROUPS:
        if sum(c.group == g for c in acc) != 5:
            errs.append(f"{g}: não tem 5 casos")
    if len(acc) != 40:
        errs.append(f"{len(acc)} casos de aceitação (esperado 40)")
    if sum(c.critical for c in acc) < 4:
        errs.append("menos de 4 casos críticos")
    if {c.group for c in ret} != {"R01", "R02", "R03", "R04"}:
        errs.append("retenção R01–R04 incompleta")
    late = [c.id for c in acc if c.stage > int(c.group[1:])]
    if late and bench.BY_SLUG[slug]["group"] == "A":
        errs.append(f"casos que usam operação de etapa posterior ao seu grupo: {late}")
    return errs


def main(argv: list[str]) -> int:
    write = "--write-starters" in argv
    slugs = [a for a in argv if not a.startswith("--")] or sorted(
        p.name for p in evaluate.TESTS.iterdir() if p.is_dir() and (p / "cases.py").exists())
    out, ok = {}, True
    for slug in slugs:
        tmp = Path(tempfile.mkdtemp(prefix=f"morsm_val_{slug}_"))
        try:
            r = {"errors": check_structure(slug)}
            starter = tmp / "starter"
            bench.assemble(slug, starter, None, starter_readme(slug))
            committed = bench.starter_dir(slug)
            if write:
                if committed.exists():
                    shutil.rmtree(committed)
                shutil.copytree(starter, committed)
            r["starter_matches_template"] = committed.exists() and tree_sha256(committed) == tree_sha256(starter)
            ref = bench.assemble(slug, tmp / "ref", bench.reference_domain(slug), reference_readme(slug))
            fr = evaluate.evaluate_tree(slug, ref, retention=True, docs=True)
            st = evaluate.evaluate_tree(slug, starter, docs=True)
            r.update({
                "group": bench.BY_SLUG[slug]["group"], "n_acceptance": sum(fr["counts"].values()),
                "critical_total": fr["critical_total"], "reference_Q": fr["Q"], "reference_ready": fr["readiness"],
                "reference_counts": fr["counts"], "reference_retention": fr["retention"], "reference_docs": fr["docs"]["ok"],
                "starter_ready_build": st["ready_build"], "starter_Q": st["Q"], "starter_counts": st["counts"],
                "starter_docs": st["docs"]["ok"], "suite_sha256": evaluate.suite_hash(slug),
                "starter_tree_sha256": tree_sha256(starter),
            })
            r["reference_failures"] = [(t["test_id"], t["detail"]) for t in fr["tests"] if t["status"] != "passed"]
            mods = evaluate.load_suite(slug).MUTANTS
            killed = []
            for i, (rel, old, new) in enumerate(mods):
                mt = tmp / f"mut{i}"
                shutil.copytree(ref, mt)
                f = mt / rel
                text = f.read_text(encoding="utf-8")
                if text.count(old) != 1:
                    killed.append({"mutant": i, "killed": None, "reason": f"trecho aparece {text.count(old)}x"})
                    continue
                f.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
                mr = evaluate.evaluate_tree(slug, mt, retention=True)
                failed = [t["test_id"] for t in mr["tests"] if t["status"] == "failed"]
                killed.append({"mutant": i, "killed": bool(failed) or not mr["ready_build"], "failed": failed[:5]})
            r["mutants"] = killed
            r["pass"] = (not r["errors"] and r["starter_matches_template"] and fr["Q"] == 100 and fr["readiness"] == 1
                         and fr["counts"]["failed"] == 0 and fr["critical_passed"] == fr["critical_total"]
                         and all(fr["retention"].values()) and len(fr["retention"]) == 4 and fr["docs"]["ok"]
                         and st["ready_build"] and (st["Q"] or 0) == 0 and not st["docs"]["ok"]
                         and all(k["killed"] for k in killed) and len(killed) >= 2)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        ok &= r["pass"]
        out[slug] = r
        print(f"{slug:16s} n={r['n_acceptance']} crit={r['critical_total']} refQ={r['reference_Q']} starterQ={r['starter_Q']} "
              f"ret={all(r['reference_retention'].values())} mutants_killed={sum(bool(k['killed']) for k in r['mutants'])}/{len(r['mutants'])} "
              f"{'PASS' if r['pass'] else 'FAIL'}")
        if not r["pass"]:
            print("   ", {k: r[k] for k in ("errors", "starter_matches_template", "reference_failures", "reference_docs", "starter_docs", "mutants")})
    p = ROOT / "reports" / "validation" / "benchmark_validation.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    if len(slugs) == len(list(evaluate.TESTS.glob("*/cases.py"))):
        p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
