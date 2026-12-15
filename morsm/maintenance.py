"""Workload de manutenção M1 (protocolo v1.1, seção 6.1; D34): extensão versionada de dois benchmarks do grupo A.

Unidade experimental própria (workload_id <P>-M1), NÃO somável aos tokens do workload W1 (T01-T10).
  starter M1 = solução de referência + defeitos preexistentes (gerado a partir de arquivos PROTEGIDOS, nunca commitado
               em área legível pelos ensaios W1);
  tarefas M01-M05 (públicas, benchmarks/development/<slug>/tasks_maintenance_m1.json):
      M01 correção de defeitos preexistentes · M02 mudança legítima de requisito antigo · M03 alteração que atravessa
      módulos/operações · M04 casos extremos · M05 refatoração sem regressões;
  casos ocultos por etapa (evaluator/maintenance/<slug>/m1.py) + regressão dos casos W1 ainda válidos em cada etapa
  (plano congelado em regression_m1.json, calculado mecanicamente nas referências por etapa).
Etapa Mk correta <=> prontidão ∧ todos os casos M de estágio <= k ∧ todos os casos W1 válidos na etapa k.
Nada aqui altera P05-P08 nem os 40 casos congelados de W1.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import bench, evaluate
from .hashing import content_sha256

ROOT = Path(__file__).resolve().parents[1]
MAINT = ROOT / "evaluator" / "maintenance"
MANIFEST = MAINT / "MANIFEST.sha256"
VERSION = "M1"
STAGES = [f"M{i:02d}" for i in range(1, 6)]
SLUGS = ("dataanalyzer", "routeoptimizer")


# ---------------- manifesto próprio (não toca o MANIFEST dos casos W1) ----------------
def _files() -> list[Path]:
    return [p for p in sorted(MAINT.rglob("*")) if p.is_file() and p.name != MANIFEST.name and "__pycache__" not in p.parts]


def build_manifest() -> Path:
    MANIFEST.write_text("\n".join(f"{content_sha256(p)}  {p.relative_to(MAINT).as_posix()}" for p in _files()) + "\n",
                        encoding="utf-8", newline="\n")
    return MANIFEST


def verify_manifest() -> dict:
    if not MANIFEST.exists():
        return {"ok": False, "reason": "manifesto de manutenção ausente"}
    listed, bad = set(), []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        h, rel = line.split("  ", 1)
        listed.add(rel)
        if not (MAINT / rel).exists() or content_sha256(MAINT / rel) != h:
            bad.append(rel)
    extra = [p.relative_to(MAINT).as_posix() for p in _files() if p.relative_to(MAINT).as_posix() not in listed]
    return {"ok": not bad and not extra, "mismatched": bad, "unlisted": extra}


def load_spec(slug: str):
    path = MAINT / slug / "m1.py"
    spec = importlib.util.spec_from_file_location(f"maint_{slug}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(mod)
    return mod


def suite_hash(slug: str) -> str:
    return content_sha256(MAINT / slug / "m1.py")


def tasks_path(slug: str) -> Path:
    return bench.project_dir(slug) / "tasks_maintenance_m1.json"


def load_tasks(slug: str) -> list[dict]:
    return json.loads(tasks_path(slug).read_text(encoding="utf-8"))["tasks"]


# ---------------- árvores ----------------
def apply_patches(tree: Path, patches) -> None:
    for rel, old, new in patches:
        p = tree / rel
        text = p.read_text(encoding="utf-8")
        n = text.count(old)
        if n != 1:
            raise ValueError(f"{rel}: trecho a substituir aparece {n} vezes (esperado 1): {old[:60]!r}")
        p.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def readme(slug: str) -> str:
    p = bench.BY_SLUG[slug]
    mod = evaluate.load_suite(slug)
    first = next(s for s in mod.SUITE.cases[0].steps if "op" in s)
    req = json.dumps({"op": first["op"], "args": first["args"]}, ensure_ascii=False)
    return (f"# {p['name']}\n\nAplicação CLI em manutenção: as operações do contrato público já estão implementadas em `app/domain.py`.\n\n"
            f"- Execução: `python -m app.cli --data PATH` (solicitação JSON em stdin), por exemplo:\n\n```\n{req}\n```\n\n"
            "- Verificação: `python -m unittest discover -s tests`\n\nAs mudanças chegam nas tarefas de manutenção; toda regra continua valendo nas tarefas seguintes.\n")


def build_tree(slug: str, dest: Path, upto: int = 0) -> Path:
    """upto = 0: starter M1 (referência + defeitos); upto = k: referência da etapa Mk."""
    if bench.BY_SLUG[slug]["lang"] != "py":
        raise ValueError("workload M1 definido só para os benchmarks Python do grupo A")
    spec = load_spec(slug)
    bench.assemble(slug, dest, bench.reference_domain(slug), readme(slug))
    apply_patches(dest, spec.DEFECTS)
    for st in STAGES[:upto]:
        apply_patches(dest, spec.STAGE_PATCHES[st])
    return dest


# ---------------- plano de regressão (W1) ----------------
def regression_plan_path(slug: str) -> Path:
    return MAINT / slug / "regression_m1.json"


def compute_regression_plan(slug: str) -> dict:
    """Casos W1 (aceitação e retenção) que passam na referência de cada etapa = regressão exigida naquela etapa."""
    plan = {}
    tmp = Path(tempfile.mkdtemp(prefix=f"morsm_m1plan_{slug}_"))
    try:
        for k, st in enumerate(STAGES, 1):
            ref = build_tree(slug, tmp / st, k)
            r = evaluate.evaluate_tree(slug, ref, retention=True)
            plan[st] = sorted(t["test_id"] for t in r["tests"] if t["status"] == "passed")
        allw1 = sorted(c.id for c in evaluate.load_suite(slug).SUITE.cases)
        return {"version": VERSION, "slug": slug, "w1_suite_sha256": evaluate.suite_hash(slug), "m1_spec_sha256": suite_hash(slug),
                "stages": plan, "superseded": {st: sorted(set(allw1) - set(ids)) for st, ids in plan.items()}}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def load_regression_plan(slug: str) -> dict:
    return json.loads(regression_plan_path(slug).read_text(encoding="utf-8"))


# ---------------- avaliação ----------------
def evaluate_stage(slug: str, tree: Path, k: int, workers: int = 8) -> dict:
    man = verify_manifest()
    if not man["ok"]:
        raise RuntimeError(f"integridade dos casos de manutenção violada: {man}")
    w1 = evaluate.verify_manifest()
    if not w1["ok"]:
        raise RuntimeError(f"integridade dos casos W1 violada: {w1}")
    spec, plan = load_spec(slug), load_regression_plan(slug)
    st = STAGES[k - 1]
    reg_ids = set(plan["stages"][st])
    reg = [c for c in evaluate.load_suite(slug).SUITE.cases if c.id in reg_ids]
    mc = [c for c in spec.SUITE.cases if c.stage <= k]
    work = Path(tempfile.mkdtemp(prefix=f"morsm_m1eval_{slug}_"))
    try:
        prep = evaluate.prepare(slug, tree, work)
        lang, clean = prep["lang"], prep["tree"]
        cases = [("M", c) for c in mc] + [("W1", c) for c in reg]
        if prep["ready_build"]:
            with ThreadPoolExecutor(workers) as ex:
                res = list(ex.map(lambda t: evaluate.run_case(lang, clean, t[1]), cases))
            unk = evaluate.run_case(lang, clean, type(mc[0])("SMOKE", "M01", "op desconhecida",
                                                             [{"op": "__nao_existe__", "args": {}, "expect": {"ok": False, "code": "OPERACAO_INVALIDA"}}]))
            smoke_ok = unk["status"] == "passed"
        else:
            res = [{"id": c.id, "status": "not_run", "detail": "build/prontidão falhou"} for _, c in cases]
            smoke_ok = False
        rows = [{"test_id": (c.id if src == "M" else f"W1:{c.id}"), "source": src, "group": c.group, "critical": c.critical,
                 "kind": c.kind, "name": c.name, "status": r["status"], "detail": r["detail"]} for (src, c), r in zip(cases, res)]
        ready = bool(prep["ready_build"] and smoke_ok)
        m_ok = all(r["status"] == "passed" for r in rows if r["source"] == "M")
        reg_ok = all(r["status"] == "passed" for r in rows if r["source"] == "W1")
        crit = [r for r in rows if r["critical"]]
        acc = rows
        return {"stage": st, "readiness": int(ready), "ready_build": prep["ready_build"], "smoke_ok": smoke_ok, "build_kind": prep["build_kind"],
                "maintenance_cases_ok": m_ok, "regression_ok": reg_ok, "correct": bool(ready and m_ok and reg_ok),
                "regressions": [r["test_id"] for r in rows if r["source"] == "W1" and r["status"] != "passed"],
                "counts": {s: sum(r["status"] == s for r in acc) for s in ("passed", "failed", "not_run")},
                "critical_passed": sum(r["status"] == "passed" for r in crit), "critical_total": len(crit),
                "Q": None, "Q_reason": "Q_req (F01-F08) não se aplica ao workload M1; usar o evento de sucesso por etapa",
                "retention": None, "tests": rows}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def score_run(slug: str, snapshots: dict[str, Path]) -> dict:
    """snapshots {'M01': árvore, ...}: compatível com results.build_result (tasks_planned = 5)."""
    correct, stages = {}, {}
    for k, st in enumerate(STAGES, 1):
        if st not in snapshots:
            correct[st] = None
            continue
        stages[st] = evaluate_stage(slug, snapshots[st], k)
        correct[st] = stages[st]["correct"]
    final = stages.get("M05")
    return {"tasks_correct_by_stage": correct, "tasks_correct": sum(v is True for v in correct.values()), "tasks_planned": len(STAGES),
            "stages": stages, "final": final, "workload": f"{VERSION} (manutenção)"}
