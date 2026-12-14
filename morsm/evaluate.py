"""Avaliador independente (seção 14).

Roda DEPOIS que o agente terminou, em cópia separada do workspace. Os testes
externos nunca estiveram no workspace do agente. Antes de usar os testes,
confere o manifesto SHA-256 congelado (evaluator/independent_tests/MANIFEST.sha256).

Nomes de teste carregam o requisito: TypeScript "[R3][C] ..."; Python
"test_R3_C_..." (C = crítico). Testes não executados ficam 'not_run', nunca 'failed'.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from . import indicators
from .hashing import content_sha256

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "evaluator" / "independent_tests"
TOOLCHAIN = ROOT / "evaluator" / "toolchain"
MANIFEST = TESTS / "MANIFEST.sha256"
REQ_RE = re.compile(r"\[(R\d+)\](\[C\])?|test_(R\d+)_(C_)?", re.I)


def _sha(p: Path) -> str:
    return content_sha256(p)


def build_manifest() -> Path:
    lines = [f"{_sha(p)}  {p.relative_to(TESTS).as_posix()}"
             for p in sorted(TESTS.rglob("*")) if p.is_file() and p.name != MANIFEST.name and "__pycache__" not in p.parts]
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return MANIFEST


def verify_manifest() -> dict:
    if not MANIFEST.exists():
        return {"ok": False, "reason": "manifesto de testes ausente (testes não congelados)"}
    bad = []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        h, rel = line.split("  ", 1)
        p = TESTS / rel
        if not p.exists() or _sha(p) != h:
            bad.append(rel)
    return {"ok": not bad, "mismatched": bad}


def _ignore(_d, names):
    return [n for n in names if n in {"node_modules", ".git", "__pycache__", ".pytest_cache", "tests_external"}]


def _tag(name: str) -> tuple[str | None, bool]:
    m = REQ_RE.search(name)
    if not m:
        return None, False
    return (m.group(1) or m.group(3)).upper(), bool(m.group(2) or m.group(4))


def _junit(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for tc in ET.parse(path).getroot().iter("testcase"):
        status = "passed"
        if tc.find("failure") is not None:
            status = "failed"
        elif tc.find("error") is not None:
            status = "error"
        elif tc.find("skipped") is not None:
            status = "not_run"
        req, crit = _tag(tc.get("name", ""))
        out.append({"test_id": tc.get("name"), "requirement": req, "critical": crit, "status": status})
    return out


def _run(cmd, cwd, timeout=600) -> dict:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout)
        return {"ok": p.returncode == 0, "returncode": p.returncode, "out": (p.stdout + p.stderr)[-4000:]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "returncode": None, "out": "timeout"}


TSCONFIG = {"compilerOptions": {"target": "es2022", "module": "nodenext", "moduleResolution": "nodenext",
                                "strict": True, "noEmit": True, "allowImportingTsExtensions": True,
                                "erasableSyntaxOnly": True, "skipLibCheck": True, "types": ["node"],
                                "typeRoots": []},
            "include": ["src/**/*.ts"]}


def evaluate(project: str, solution_dir: Path, keep: bool = False) -> dict:
    man = verify_manifest()
    if not man["ok"]:
        raise RuntimeError(f"integridade dos testes externos violada ou não congelada: {man}")
    req = json.loads((TESTS / project / "requirements.json").read_text(encoding="utf-8"))
    work = Path(tempfile.mkdtemp(prefix=f"morsm_eval_{project}_"))
    try:
        shutil.copytree(solution_dir, work / "sol", ignore=_ignore)
        sol = work / "sol"
        shutil.copytree(TESTS / project, sol / "tests_external")
        xml = work / "junit.xml"
        checks: dict = {}
        if req["language"] == "typescript":
            cfg = dict(TSCONFIG)
            cfg["compilerOptions"] = {**TSCONFIG["compilerOptions"],
                                      "typeRoots": [str(TOOLCHAIN / "node_modules" / "@types")]}
            (sol / "tsconfig.eval.json").write_text(json.dumps(cfg), encoding="utf-8")
            tsc = TOOLCHAIN / "node_modules" / "typescript" / "bin" / "tsc"
            checks["typecheck"] = _run(["node", str(tsc), "-p", "tsconfig.eval.json"], sol)
            checks["import"] = _run(["node", "-e", f"import('./{req['entry']}').then(()=>0)"], sol)
            tests = sorted(str(p.relative_to(sol)) for p in (sol / "tests_external").glob("*.test.ts"))
            checks["tests"] = _run(["node", "--test", "--test-reporter=junit",
                                    f"--test-reporter-destination={xml}", *tests], sol)
        else:
            mod = req["entry"].removesuffix(".py").replace("/", ".")
            checks["syntax"] = _run([sys.executable, "-m", "py_compile", req["entry"]], sol)
            checks["import"] = _run([sys.executable, "-c", f"import {mod}"], sol)
            checks["tests"] = _run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                    f"--junitxml={xml}", "tests_external"], sol)
        results = _junit(xml)
        by_req: dict[str, list[str]] = {}
        for r in results:
            if r["requirement"]:
                by_req.setdefault(r["requirement"], []).append(r["status"])
        sat = {}
        for k in req["weights"]:
            st = [s for s in by_req.get(k, []) if s != "not_run"]
            sat[k] = (sum(s == "passed" for s in st) / len(st)) if st else None
        q = indicators.quality_score(req["weights"], sat)
        crit = [r for r in results if r["critical"]]
        run_ready = checks.get("import", {}).get("ok", False) and checks.get("typecheck", checks.get("syntax", {})).get("ok", False)
        return {
            "project": project, "language": req["language"], "spec_version": req["spec_version"],
            "tests_manifest_ok": True, "run_ready": bool(run_ready),
            "checks": {k: {"ok": v["ok"], "returncode": v["returncode"]} for k, v in checks.items()},
            "check_output_tail": {k: v["out"][-1500:] for k, v in checks.items() if not v["ok"]},
            "n_tests": len(results),
            "counts": {s: sum(r["status"] == s for r in results) for s in ("passed", "failed", "error", "not_run")},
            "requirement_satisfaction": sat, "Q": q.value, "Q_reason": q.reason,
            "critical_passed": sum(r["status"] == "passed" for r in crit), "critical_total": len(crit),
            "untagged_tests": [r["test_id"] for r in results if not r["requirement"]],
            "tests": results,
        }
    finally:
        if not keep:
            shutil.rmtree(work, ignore_errors=True)
