"""CLI do MORSM-AI (seção 37).

Códigos de saída: 0 ok; 1 falha de verificação; 2 pré-requisito ausente
(dado, modelo congelado ou autorização) — o comando não simula o resultado.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = ROOT / "models" / "static"
AUTH_DIR = ROOT / "config" / "authorizations"
LEDGER = ROOT / "data" / "raw" / "budget_ledger.jsonl"

SAFE_CONFIG = {"mode": "safe", "x1_context_tokens": 6000, "x2_max_tool_calls": None, "c1_compaction": "default",
               "basis": "configuração conservadora (padrão do agente, contexto central); NÃO derivada de modelo"}


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def _pending(msg: str) -> int:
    _print({"status": "pending_prerequisite", "detail": msg})
    return 2


def cmd_doctor(_a) -> int:
    from . import evaluate, static
    checks = {}
    checks["python"] = sys.version.split()[0]
    node = shutil.which("node")
    checks["node"] = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip() if node else None
    checks["typescript_toolchain"] = (ROOT / "evaluator" / "toolchain" / "node_modules" / "typescript").exists()
    cl = shutil.which("claude")
    checks["claude_code"] = subprocess.run([cl, "--version"], capture_output=True, text=True).stdout.strip() if cl else None
    env = ROOT / "reports" / "environment" / "environment_report.json"
    if env.exists() and checks["claude_code"]:
        rec = json.loads(env.read_text(encoding="utf-8"))["claude_code"]["version"].get("stdout")
        checks["claude_version_matches_report"] = rec == checks["claude_code"]
    checks["tests_manifest"] = evaluate.verify_manifest()
    dk = shutil.which("docker")
    checks["docker_daemon"] = bool(dk) and subprocess.run([dk, "version", "--format", "{{.Server.Version}}"],
                                                          capture_output=True, text=True).returncode == 0
    checks["static_models"] = {p.name: static.verify(p) for p in sorted(STATIC_DIR.glob("*")) if p.is_dir()} \
        if STATIC_DIR.exists() else {}
    checks["real_isolation_available"] = checks["docker_daemon"]
    critical_ok = bool(checks["node"] and checks["typescript_toolchain"] and checks["claude_code"]
                       and checks["tests_manifest"]["ok"]
                       and all(v["ok"] for v in checks["static_models"].values()))
    _print({"ok": critical_ok, "checks": checks,
            "warnings": [] if checks["real_isolation_available"] else
            ["isolamento real indisponível (L06): permitido só piloto de calibração"]})
    return 0 if critical_ok else 1


def cmd_inspect(a) -> int:
    from .features import project_features
    _print(project_features(Path(a.path)))
    return 0


def cmd_plan(a) -> int:
    from . import plan
    rep = plan.write_cad(plan.make_cad(n_starts=a.starts))
    pilot = plan.pilot_plan()
    _print({"cad": {k: rep[k] for k in ("status", "chosen_criterion", "n_coefficients_without_blocks")},
            "cad_runs": rep["diagnostics_chosen"]["n_runs"], "pilot_trials": len(pilot),
            "files": ["experiment/design/cad_phase2.csv", "experiment/design/cad_phase2_diagnostics.json",
                      "experiment/design/pilot_plan.json"]})
    return 0


def cmd_validate(_a) -> int:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_benchmarks.py")]).returncode


def cmd_evaluate(a) -> int:
    from . import evaluate
    r = evaluate.evaluate_tree(a.project, Path(a.solution), retention=True, docs=True)
    r.pop("tests")
    _print(r)
    return 0


def _pilot_specs() -> list:
    from .runner import TrialSpec
    plan = json.loads((ROOT / "experiment" / "design" / "pilot_plan.json").read_text(encoding="utf-8"))
    return [TrialSpec(run_id=t["run_id"], slug=t["slug"], phase="pilot", method="PILOT", scenario_id="PILOT-C", execution_order=t["execution_order"],
                      x1_tokens=t["x1_tokens"], x2_max_turns=t["x2_max_turns"], c1_policy=t["c1_policy"], z1_tokens=t["z1_tokens"],
                      z2_pct=t["z2_pct"], data_kind="real") for t in plan["trials"]]

def cmd_experiment(a) -> int:
    from . import budget, runner
    if a.phase != "pilot":
        return _pending("só a fase 'pilot' está montada; a Fase 2 depende do protocolo revisado após o piloto")
    if not (ROOT / "experiment" / "design" / "pilot_plan.json").exists():
        return _pending("rode 'morsm plan' antes")
    auth = None
    if a.execute:
        f = AUTH_DIR / "pilot.json"
        if not f.exists():
            return _pending(f"execução real exige {f} com authorized=true criado pelo usuário")
        auth = budget.Authorization.load(f)
        led = budget.Ledger(LEDGER, auth)
        done = []
        for s in _pilot_specs():
            if a.trial and s.run_id not in a.trial:
                continue
            if led.done(s.run_id):
                st = led.status_of()
                if not (getattr(a, "rerun_blocked", False) and st.get(s.run_id) == "blocked"):
                    continue
                import dataclasses
                n = 1
                while led.done(f"{s.run_id}-R{n}") and st.get(f"{s.run_id}-R{n}") == "blocked":
                    n += 1
                if led.done(f"{s.run_id}-R{n}"):
                    continue
                s = dataclasses.replace(s, run_id=f"{s.run_id}-R{n}")   # nova tentativa vinculada à bloqueada
            try:
                led.check_can_start(s.run_id)
            except budget.BudgetError as e:
                _print({"mode": "execute", "stopped": str(e), "completed_now": done})
                return 0
            try:
                r = runner.run_trial(s, led, dry_run=False)   # isolamento de host: calibração (decisão do usuário, L06)
            except runner.ServiceLimitReached as e:
                _print({"mode": "execute", "stopped": str(e), "completed_now": done})
                return 3
            res = r["result"]
            done.append({"trial": s.run_id, "slug": s.slug, "status": r["status"], "result_dir": r["result_dir"],
                         "tokens_total": res["usage"]["tokens_total"], "tasks_correct": res["responses"]["tasks_correct"],
                         "quality_pct": res["responses"]["quality_pct"]})
        _print({"mode": "execute", "completed_now": done})
        return 0
    led = budget.Ledger(LEDGER, auth)
    out = []
    for s in _pilot_specs():
        try:
            r = runner.run_trial(s, led, dry_run=True)
            out.append({"trial": s.run_id, "slug": s.slug, "status": r["status"], "n_calls": len(r["commands"]), "workspace": r["workspace"]})
        except RuntimeError as e:
            out.append({"trial": s.run_id, "status": "skipped", "reason": str(e)})
    _print({"mode": "dry_run", "trials": out})
    return 0


def cmd_recommend(a) -> int:
    from .features import project_features
    w = project_features(Path(a.path))
    models = sorted(p for p in STATIC_DIR.glob("*") if p.is_dir()) if STATIC_DIR.exists() else []
    if not models:
        _print({"features": w, "recommendation": SAFE_CONFIG,
                "reason": "nenhum modelo Static congelado: sem base estatística para recomendar além do modo Safe"})
        return 0
    from . import static
    from .generalization import Domain
    m = static.load(models[-1])
    dom = Domain.from_dict(m["validity_region"]["domain"])
    vals = [w.get(n) for n in dom.names]
    chk = dom.check(vals, {"W7_language": w["W7_language"]})
    rec = m["reference_configurations"]["robust"] if chk["in_domain"] else SAFE_CONFIG
    _print({"features": w, "domain_check": chk, "model_version": models[-1].name, "recommendation": rec})
    return 0


def cmd_requires_data(name: str):
    def f(_a) -> int:
        return _pending(f"'{name}' exige dados reais da campanha de modelagem; nenhum ensaio real foi executado")
    return f


def cmd_report(a) -> int:
    import csv
    rows = list(csv.DictReader(open(ROOT / "EXPERIMENT_STATUS.csv", encoding="utf-8")))
    led = []
    if LEDGER.exists():
        led = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    out = {"experiment_status": rows, "ledger_entries": len(led),
           "real_trials_completed": sum(1 for e in led if e["kind"] == "trial_end")}
    if getattr(a, "export", False):
        from . import db, dbimport, results
        con = db.connect(a.db or ROOT / "data" / "experiments.db")
        out["imported"] = dbimport.import_results(con, results.RESULTS)
        dest = Path(a.out) if a.out else ROOT / "reports" / "data_export"
        out["exported_files"] = len(dbimport.export_tables(con, dest))
        (dest / "data_dictionary.md").write_text(dbimport.data_dictionary(con), encoding="utf-8", newline="\n")
        out["export_dir"] = str(dest)
    _print(out)
    return 0


def cmd_dashboard(_a) -> int:
    import importlib.util
    if importlib.util.find_spec("streamlit") is None:
        return _pending("streamlit não instalado (L12)")
    _print({"status": "ok", "run": f"{Path(sys.executable).parent / 'streamlit'} run {ROOT / 'dashboard' / 'app.py'}"})
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="morsm", description="MORSM-AI research laboratory")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(f=cmd_doctor)
    s = sub.add_parser("inspect")
    s.add_argument("path")
    s.set_defaults(f=cmd_inspect)
    s = sub.add_parser("plan")
    s.add_argument("--starts", type=int, default=8)
    s.set_defaults(f=cmd_plan)
    sub.add_parser("validate").set_defaults(f=cmd_validate)
    s = sub.add_parser("evaluate")
    s.add_argument("project")
    s.add_argument("solution")
    s.set_defaults(f=cmd_evaluate)
    s = sub.add_parser("experiment")
    s.add_argument("--phase", default="pilot")
    s.add_argument("--execute", action="store_true")
    s.add_argument("--trial", nargs="*", help="run_ids do plano a executar (padrão: ordem do plano)")
    s.add_argument("--rerun-blocked", action="store_true", help="repete com novo run_id (-R1, -R2...) ensaios bloqueados pelo limite de uso")
    s.set_defaults(f=cmd_experiment)
    s = sub.add_parser("resume")
    s.add_argument("--phase", default="pilot")
    s.add_argument("--execute", action="store_true")
    s.add_argument("--trial", nargs="*")
    s.set_defaults(f=cmd_experiment)
    s = sub.add_parser("recommend")
    s.add_argument("path")
    s.set_defaults(f=cmd_recommend)
    for name in ("analyze", "optimize", "freeze", "adapt", "run"):
        sub.add_parser(name).set_defaults(f=cmd_requires_data(name))
    s = sub.add_parser("report")
    s.add_argument("--export", action="store_true", help="importa results/ no SQLite e exporta CSV/JSON/XLSX + dicionário")
    s.add_argument("--db")
    s.add_argument("--out")
    s.set_defaults(f=cmd_report)
    sub.add_parser("dashboard").set_defaults(f=cmd_dashboard)
    a = p.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
