"""Executor experimental (seções 15-18, 49).

Um ensaio = uma execução independente de um workload padronizado sob uma
configuração atribuída. Fluxo:
  1. copia o estado inicial congelado para um workspace NOVO fora do repositório;
  2. confere o SHA-256 do estado inicial;
  3. grava settings do ensaio (hooks de telemetria, limites) fora do workspace;
  4. envia as tarefas em sequência: a 1a com --session-id, as demais com --resume
     (o histórico acumula de fato, permitindo compactação);
  5. coleta telemetria do transcript (dedup por requestId) e do log de hooks;
  6. só então o avaliador copia os testes externos para uma cópia separada e roda.
Por padrão tudo é dry-run: os comandos são montados e gravados, nada é chamado.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import budget as bmod
from . import telemetry
from .hashing import content_sha256

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "telemetry" / "hooks" / "morsm_hook.py"
PROTECTED = [ROOT / "evaluator", ROOT / "models", ROOT / "data", ROOT / "benchmarks" / "holdout"]


@dataclass
class TrialSpec:
    trial_id: str
    project: str
    group: str                      # development | holdout
    tasks: list[dict]               # [{"id","prompt"}...] já com contexto montado
    x: dict                         # valores planejados (unidades naturais)
    z: dict
    compaction: str                 # default | early_structured | none | external_summary
    model: str = "sonnet"
    effort: str | None = None
    allowed_tools: list[str] = field(default_factory=lambda: ["Read", "Edit", "Write", "Glob", "Grep",
                                                              "Bash(npm *)", "Bash(npx tsc*)", "Bash(node *)",
                                                              "Bash(python *)", "Bash(pytest*)"])
    data_class: str = "pilot"


def tree_sha256(path: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(Path(path).rglob("*")):
        if p.is_file() and "node_modules" not in p.parts and ".git" not in p.parts:
            h.update(p.relative_to(path).as_posix().encode())
            h.update(bytes.fromhex(content_sha256(p)))
    return h.hexdigest()


def workspace_root() -> Path:
    return Path(os.environ.get("MORSM_WORKSPACES", Path.home() / ".morsm_runs"))


def _inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def prepare_workspace(spec: TrialSpec, starter: Path, expected_sha: str | None) -> Path:
    ws = workspace_root() / spec.trial_id / "workspace"
    if _inside(ws, ROOT):
        raise RuntimeError("workspace do agente não pode ficar dentro do repositório do laboratório")
    if ws.exists():
        raise RuntimeError(f"workspace já existe: {ws} (nunca reutilizar estado de ensaio anterior)")
    sha = tree_sha256(starter)
    if expected_sha and sha != expected_sha:
        raise RuntimeError(f"estado inicial alterado: {sha} != {expected_sha}")
    shutil.copytree(starter, ws)
    return ws


def trial_settings(spec: TrialSpec, meta_dir: Path) -> Path:
    py = sys.executable.replace("\\", "/")
    cmd = f'"{py}" "{HOOK.as_posix()}"'
    hook = [{"hooks": [{"type": "command", "command": cmd}]}]
    events = ["PreToolUse", "PostToolUse", "PreCompact", "PostCompact", "SessionStart", "SessionEnd", "Stop"]
    settings = {"hooks": {e: hook for e in events},
                "permissions": {"deny": [f"Read({p.as_posix()}/**)" for p in PROTECTED]}}
    p = meta_dir / "settings.json"
    p.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    return p


def autocompact_arg(policy: str, threshold_tokens: int | None) -> list[str]:
    """--autocompact aceita 'auto' ou um valor >= 100k (help da CLI 2.1.332)."""
    if policy == "default":
        return []
    if policy == "early_structured":
        if threshold_tokens is None or threshold_tokens < 100_000:
            raise ValueError("CLI só aceita janela de autocompact >= 100k tokens")
        return ["--autocompact", str(threshold_tokens)]
    if policy in ("none", "external_summary"):
        # Não há opção documentada que desligue a autocompactação por sessão nesta
        # versão; 'none' só é viável se o contexto ficar abaixo da janela padrão.
        return []
    raise ValueError(policy)


def build_commands(spec: TrialSpec, settings: Path, session_id: str) -> list[list[str]]:
    cmds = []
    for i, t in enumerate(spec.tasks):
        c = ["claude", "-p", t["prompt"], "--output-format", "json", "--model", spec.model,
             "--setting-sources", "project,local", "--strict-mcp-config", "--settings", str(settings),
             "--permission-mode", "acceptEdits", "--allowed-tools", *spec.allowed_tools]
        if spec.effort:
            c += ["--effort", spec.effort]
        c += autocompact_arg(spec.compaction, spec.x.get("compact_threshold_tokens"))
        c += ["--session-id", session_id] if i == 0 else ["--resume", session_id]
        cmds.append(c)
    return cmds


def find_transcript(session_id: str) -> Path | None:
    base = Path.home() / ".claude" / "projects"
    hits = list(base.glob(f"*/{session_id}.jsonl"))
    return hits[0] if len(hits) == 1 else None


def run_trial(spec: TrialSpec, starter: Path, expected_sha: str | None, ledger: bmod.Ledger,
              dry_run: bool = True) -> dict:
    meta = workspace_root() / spec.trial_id / "meta"
    session_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"morsm:{spec.trial_id}"))
    if not dry_run:
        ledger.check_can_start(spec.trial_id)
    ws = prepare_workspace(spec, starter, expected_sha)
    meta.mkdir(parents=True, exist_ok=True)
    settings = trial_settings(spec, meta)
    cmds = build_commands(spec, settings, session_id)
    plan = {"spec": asdict(spec), "workspace": str(ws), "session_id": session_id,
            "commands": [[a if len(a) < 200 else a[:200] + "...<truncated>" for a in c] for c in cmds]}
    (meta / "plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    if dry_run:
        ledger.record("dry_run", spec.trial_id, n_commands=len(cmds))
        return {"status": "dry_run", **plan}

    env = {**os.environ, "MORSM_TRIAL_LOG": str(meta / "hooks.jsonl"),
           "MORSM_PROTECTED_PATHS": os.pathsep.join(str(p) for p in PROTECTED)}
    if spec.x.get("max_tool_calls"):
        env["MORSM_MAX_TOOL_CALLS"] = str(int(spec.x["max_tool_calls"]))
    ledger.record("trial_start", spec.trial_id, session_id=session_id)
    t0, results = time.time(), []
    limit_s = ledger.auth.max_wall_minutes_per_trial * 60
    status = "completed"
    for i, c in enumerate(cmds):
        remaining = limit_s - (time.time() - t0)
        if remaining <= 0:
            status = "aborted_time"
            break
        try:
            p = subprocess.run(c, cwd=ws, env=env, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=remaining)
        except subprocess.TimeoutExpired:
            status = "aborted_time"
            break
        (meta / f"task_{i:02d}.json").write_text(p.stdout, encoding="utf-8")
        results.append({"task": spec.tasks[i]["id"], "returncode": p.returncode, "stderr": p.stderr[-2000:]})
        if p.returncode != 0:
            status = "failed"
            break
    tr = find_transcript(session_id)
    agg = None
    if tr is not None:
        events, q = telemetry.parse_transcript(tr)
        agg = telemetry.aggregate(events) | {"parse_report": q, "transcript": str(tr)}
    (meta / "telemetry.json").write_text(json.dumps(agg, indent=2), encoding="utf-8")
    y1 = agg["Y1_total"] if agg else None
    ledger.record("trial_end", spec.trial_id, status=status, y1_total=y1, duration_s=time.time() - t0)
    if y1 is None:
        raise bmod.BudgetError("telemetria ausente: campanha interrompida (seção 49)")
    if y1 > ledger.auth.max_tokens_per_trial:
        ledger.record("alert", spec.trial_id, reason="consumo acima do limite por ensaio")
    return {"status": status, "tasks": results, "telemetry": agg, "workspace": str(ws)}
