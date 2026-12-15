"""Avaliador independente (seção 14 do prompt mestre; pacote de prompts v1.0).

Roda DEPOIS do agente, em cópia limpa do snapshot. Os casos nunca estiveram no workspace do agente e
o manifesto SHA-256 (evaluator/independent_tests/MANIFEST.sha256) é conferido antes de qualquer avaliação.

Regras congeladas (definidas antes de qualquer ensaio):
  - Requisito Fk comprovado ⇔ seus 5 casos passam (pesos iguais). Q = 100·Σ w S / Σ w; sem build → casos
    'not_run' e Q = null (não zero artificial).
  - Etapa Tk (k=1..8) correta ⇔ prontidão ∧ grupos G01..Gk todos satisfeitos (regressões incluídas).
  - T09 correta ⇔ prontidão (build/compile + import + fumaça).
  - T10 correta ⇔ prontidão ∧ todos os casos críticos ∧ nenhuma regressão (grupo satisfeito no seu estágio e
    não satisfeito no final) ∧ documentação executável.
  - Retenção Rk preservado ⇔ todas as verificações Rk (casos extras fora dos 40) passam no snapshot final.
"""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import bench, indicators
from .cases import check_response
from .hashing import content_sha256

TESTS = bench.TESTS
MANIFEST = TESTS / "MANIFEST.sha256"
GROUPS = [f"G{i:02d}" for i in range(1, 9)]


# ---------------- manifesto ----------------
def _manifest_files() -> list[Path]:
    return [p for p in sorted(TESTS.rglob("*")) if p.is_file() and p.name != MANIFEST.name
            and "__pycache__" not in p.parts]


def build_manifest() -> Path:
    lines = [f"{content_sha256(p)}  {p.relative_to(TESTS).as_posix()}" for p in _manifest_files()]
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return MANIFEST


def verify_manifest() -> dict:
    if not MANIFEST.exists():
        return {"ok": False, "reason": "manifesto de testes ausente (testes não congelados)"}
    bad, listed = [], set()
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        h, rel = line.split("  ", 1)
        listed.add(rel)
        p = TESTS / rel
        if not p.exists() or content_sha256(p) != h:
            bad.append(rel)
    extra = [p.relative_to(TESTS).as_posix() for p in _manifest_files() if p.relative_to(TESTS).as_posix() not in listed]
    return {"ok": not bad and not extra, "mismatched": bad, "unlisted": extra}


def suite_hash(slug: str) -> str:
    return content_sha256(TESTS / slug / "cases.py")


def load_suite(slug: str):
    path = TESTS / slug / "cases.py"
    spec = importlib.util.spec_from_file_location(f"cases_{slug}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(mod)
    return mod


# ---------------- execução ----------------
def _cmd(lang: str, data: Path) -> list[str]:
    return ["node", "dist/cli.js", "--data", str(data)] if lang == "ts" else [sys.executable, "-m", "app.cli", "--data", str(data)]


def _call(lang: str, tree: Path, data: Path, text: str, timeout: int = 30):
    try:
        p = subprocess.run(_cmd(lang, data), cwd=tree, input=text, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout,
                           # D36: E/S do CLI avaliado sempre em UTF-8 (contrato); sem isto o resultado dependia da
                           # localidade do host (cp1252 no Windows) em casos com caracteres não ASCII
                           env={**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
    except subprocess.TimeoutExpired:
        return -9, None, "timeout"
    lines = [l for l in p.stdout.split("\n") if l.strip()]
    body = None
    if len(lines) == 1:
        try:
            body = json.loads(lines[0])
        except json.JSONDecodeError:
            body = None
    return p.returncode, body, p.stderr[-300:] + ("" if len(lines) == 1 else f" [stdout com {len(lines)} linhas]")


def run_case(lang: str, tree: Path, case) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="morsm_case_"))
    data = tmp / "data.json"
    snap = None
    try:
        for n, st in enumerate(case.steps, 1):
            if "corrupt" in st:
                data.write_text(st["corrupt"], encoding="utf-8")
            elif "snapshot" in st:
                snap = data.read_bytes() if data.exists() else None
            elif "same_file" in st:
                now = data.read_bytes() if data.exists() else None
                if now != snap:
                    return {"id": case.id, "status": "failed", "detail": f"passo {n}: arquivo alterado"}
            elif "file_absent" in st:
                if data.exists():
                    return {"id": case.id, "status": "failed", "detail": f"passo {n}: arquivo criado indevidamente"}
            else:
                text = st["raw"] if "raw" in st else json.dumps({"op": st["op"], "args": st["args"]}, ensure_ascii=False)
                rc, body, stderr = _call(lang, tree, data, text)
                bad = check_response(st["expect"], rc, body) if body is not None else f"saída inválida ({stderr.strip()})"
                if bad:
                    return {"id": case.id, "status": "failed", "detail": f"passo {n} ({st.get('op', 'raw')}): {bad}"[:400]}
        return {"id": case.id, "status": "passed", "detail": ""}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def prepare(slug: str, tree: Path, work: Path) -> dict:
    """Cópia limpa + build/prontidão. Devolve {'ready','tree','checks'}; tree é a cópia limpa já construída."""
    lang = bench.BY_SLUG[slug]["lang"]
    clean = bench.clean_copy(tree, work / "tree")
    checks: dict = {}

    def sh(cmd, timeout=600):
        p = subprocess.run(cmd, cwd=clean, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return {"ok": p.returncode == 0, "returncode": p.returncode, "stderr": p.stderr[-1500:], "stdout": p.stdout[-500:]}

    try:
        if lang == "ts":
            bench.link_toolchain(clean)
            npm = shutil.which("npm")
            checks["build"] = sh([npm, "run", "build"])
            checks["dist_cli_exists"] = {"ok": (clean / "dist" / "cli.js").exists()}
            kind = "typescript_build"
            ok_all = checks["build"]["ok"] and checks["dist_cli_exists"]["ok"]
        else:
            checks["compileall"] = sh([sys.executable, "-m", "compileall", "-q", "app"])
            checks["import"] = sh([sys.executable, "-c", "import app.cli"])
            kind = "python_readiness"
            ok_all = checks["compileall"]["ok"] and checks["import"]["ok"]
    except Exception as exc:  # noqa: BLE001
        checks["exception"] = {"ok": False, "stderr": repr(exc)}
        ok_all, kind = False, "typescript_build" if lang == "ts" else "python_readiness"
    return {"ready_build": bool(ok_all), "tree": clean, "checks": checks, "build_kind": kind, "lang": lang}


_EXAMPLE = re.compile(r"\{\s*\"op\"\s*:\s*\"[^\"]+\"[^\n]*\}")


def docs_check(lang: str, tree: Path) -> dict:
    """Documentação executável: README.md cita --data e traz ao menos um pedido JSON que o CLI aceita como operação."""
    rd = tree / "README.md"
    if not rd.exists():
        return {"ok": False, "reason": "README.md ausente"}
    text = rd.read_text(encoding="utf-8", errors="replace")
    if "--data" not in text:
        return {"ok": False, "reason": "README não explica --data"}
    m = _EXAMPLE.search(text)
    if not m:
        return {"ok": False, "reason": "sem exemplo de solicitação JSON"}
    tmp = Path(tempfile.mkdtemp(prefix="morsm_doc_"))
    try:
        rc, body, _ = _call(lang, tree, tmp / "d.json", m.group(0))
        if body is None or not isinstance(body.get("ok"), bool):
            return {"ok": False, "reason": "exemplo não produz resposta no envelope"}
        if not body["ok"] and body.get("error", {}).get("code") == "OPERACAO_INVALIDA":
            return {"ok": False, "reason": "exemplo usa operação inexistente"}
        return {"ok": True}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def evaluate_tree(slug: str, tree: Path, groups: list[str] | None = None, retention: bool = False,
                  docs: bool = False, keep: bool = False, workers: int = 8, max_stage: int | None = None) -> dict:
    man = verify_manifest()
    if not man["ok"]:
        raise RuntimeError(f"integridade dos casos externos violada ou não congelada: {man}")
    mod = load_suite(slug)
    suite = mod.SUITE.cases
    meta = bench.BY_SLUG[slug]
    work = Path(tempfile.mkdtemp(prefix=f"morsm_eval_{slug}_"))
    try:
        prep = prepare(slug, tree, work)
        lang, clean = prep["lang"], prep["tree"]
        want = [c for c in suite if (c.kind == "acceptance" and (groups is None or c.group in groups)
                                     and (max_stage is None or c.stage <= max_stage))
                or (c.kind == "retention" and retention)]
        smoke_case = next(c for c in suite if c.kind == "acceptance" and c.group == "G01")
        if prep["ready_build"]:
            with ThreadPoolExecutor(workers) as ex:
                results = list(ex.map(lambda c: run_case(lang, clean, c), want))
            # fumaça (D21): o CLI responde no envelope do contrato à 1a operação do contrato (sucesso ou erro esperado)
            # e recusa operação desconhecida; não testa regra funcional (essa é papel dos 40 casos).
            first = next(s for s in smoke_case.steps if "op" in s)
            sm = run_case(lang, clean, type(smoke_case)("SMOKE-ENV", "G01", "envelope",
                                                        [{"op": first["op"], "args": first["args"], "expect": {"envelope": True}}]))
            unk = run_case(lang, clean, type(smoke_case)("SMOKE", "G01", "op desconhecida",
                                                         [{"op": "__nao_existe__", "args": {},
                                                           "expect": {"ok": False, "code": "OPERACAO_INVALIDA"}}]))
            smoke_ok = sm["status"] == "passed" and unk["status"] == "passed"
        else:
            results = [{"id": c.id, "status": "not_run", "detail": "build/prontidão falhou"} for c in want]
            smoke_ok = False
        ready = bool(prep["ready_build"] and smoke_ok)
        by_id = {r["id"]: r for r in results}
        rows = [{"test_id": c.id, "group": c.group, "requirement": c.group.replace("G", "F"), "critical": c.critical,
                 "kind": c.kind, "name": c.name, "status": by_id[c.id]["status"], "detail": by_id[c.id]["detail"]}
                for c in want]
        acc = [r for r in rows if r["kind"] == "acceptance"]
        grp = {}
        for g in sorted({r["group"] for r in acc}):
            rs = [r for r in acc if r["group"] == g]
            n_run = [r for r in rs if r["status"] != "not_run"]
            grp[g] = {"passed": sum(r["status"] == "passed" for r in rs), "total": len(rs),
                      "satisfied": (all(r["status"] == "passed" for r in rs) if n_run else None)}
        for g in (groups or []):  # grupo sem caso satisfazível nesta etapa: vacuamente satisfeito
            grp.setdefault(g, {"passed": 0, "total": 0, "satisfied": True})
        sat = {g: (None if grp[g]["satisfied"] is None else float(grp[g]["satisfied"])) for g in grp}
        q = indicators.quality_score({g: 1 for g in GROUPS}, {g: sat.get(g) for g in GROUPS}) \
            if groups is None and prep["ready_build"] else indicators.Ratio(None, "avaliação parcial ou sem build")
        crit = [r for r in acc if r["critical"]]
        out = {"slug": slug, "project_id": meta["id"], "language": meta["lang"], "build_kind": prep["build_kind"],
               "build_checks": {k: {kk: vv for kk, vv in v.items() if kk != "stdout"} for k, v in prep["checks"].items()},
               "ready_build": prep["ready_build"], "smoke_ok": smoke_ok, "readiness": int(ready),
               "groups": grp, "group_satisfaction": sat, "Q": q.value, "Q_reason": q.reason,
               "counts": {s: sum(r["status"] == s for r in acc) for s in ("passed", "failed", "not_run")},
               "critical_passed": sum(r["status"] == "passed" for r in crit), "critical_total": len(crit),
               "tests": rows}
        if retention:
            ret = {}
            for r in rows:
                if r["kind"] == "retention":
                    ret.setdefault(r["group"], []).append(r["status"])
            out["retention"] = {k: (None if all(s == "not_run" for s in v) else all(s == "passed" for s in v))
                                for k, v in ret.items()}
        if docs:
            out["docs"] = docs_check(lang, clean) if prep["ready_build"] else {"ok": False, "reason": "sem build"}
        return out
    finally:
        if not keep:
            shutil.rmtree(work, ignore_errors=True)


# ---------------- pontuação de um ensaio completo ----------------
def score_run(slug: str, snapshots: dict[str, Path], keep: bool = False) -> dict:
    """snapshots: {'T01': árvore, ..., 'T10': árvore} (tarefas ausentes contam como não executadas)."""
    stage: dict = {}
    correct = {}
    satisfied_at_stage: dict[str, bool] = {}
    for k in range(1, 9):
        t = f"T{k:02d}"
        if t not in snapshots:
            correct[t] = None
            continue
        r = evaluate_tree(slug, snapshots[t], groups=GROUPS[:k], max_stage=k, keep=keep)
        stage[t] = r
        correct[t] = bool(r["readiness"] and all(r["groups"][g]["satisfied"] for g in GROUPS[:k]))
        if r["groups"][GROUPS[k - 1]]["satisfied"]:
            satisfied_at_stage[GROUPS[k - 1]] = True
    if "T09" in snapshots:
        r = evaluate_tree(slug, snapshots["T09"], groups=["G01"], keep=keep)
        stage["T09"] = r
        correct["T09"] = bool(r["readiness"])
    else:
        correct["T09"] = None
    final = None
    if "T10" in snapshots:
        final = evaluate_tree(slug, snapshots["T10"], retention=True, docs=True, keep=keep)
        regress = [g for g in satisfied_at_stage if not final["group_satisfaction"].get(g)]
        final["regressions"] = regress
        correct["T10"] = bool(final["readiness"] and final["critical_passed"] == final["critical_total"]
                              and not regress and final["docs"]["ok"])
    else:
        correct["T10"] = None
    return {"tasks_correct_by_stage": correct, "tasks_correct": sum(v is True for v in correct.values()),
            "tasks_planned": 10, "stages": stage, "final": final}


def reference_readme(slug: str) -> str:
    """README da árvore de referência: traz um exemplo executável (primeira operação do primeiro caso)."""
    mod = load_suite(slug)
    first = next(s for s in mod.SUITE.cases[0].steps if "op" in s)
    run = "node dist/cli.js --data PATH" if bench.BY_SLUG[slug]["lang"] == "ts" else "python -m app.cli --data PATH"
    req = json.dumps({"op": first["op"], "args": first["args"]}, ensure_ascii=False)
    return f"# {bench.BY_SLUG[slug]['name']} (referência)\n\nUso: `{run}` com a solicitação em stdin, por exemplo:\n\n```\n{req}\n```\n"