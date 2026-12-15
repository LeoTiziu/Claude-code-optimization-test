"""Executor experimental (seções 15-18 e 49 do prompt mestre; seções 7 e 9 dos prompts de benchmark).

Um ensaio = uma execução independente do workload T01–T10 de um projeto sob uma configuração atribuída.
  1. cópia NOVA do starter fora do repositório (hash conferido); TypeScript recebe o toolchain fixado;
  2. pacote de contexto (X1/Z1/Z2) entregue como CLAUDE.md do workspace (memória de projeto, carregada ao iniciar);
  3. T01 com --session-id e as demais com --resume (o histórico acumula); --max-turns = X2 por tarefa;
  4. após cada tarefa: snapshot do workspace (o avaliador só roda DEPOIS, em cópia limpa, com os casos congelados);
  5. telemetria do transcript deduplicado, hooks, avaliação por estágio, result.json validado contra o schema.
Tudo é dry-run por padrão. Modo fixture (fixture_tree) não chama a IA: gera resultados rotulados 'simulated'.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import bench, budget as bmod, context_pack, evaluate, features, isolation, long_context, maintenance, results, telemetry
from .hashing import content_sha256

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "telemetry" / "hooks" / "morsm_hook.py"
PROTECTED = [ROOT / "evaluator", ROOT / "models", ROOT / "data", ROOT / "results", ROOT / "benchmarks" / "holdout",
             ROOT / "MORSM-AI_prompts_experimentais", ROOT / "experiment"]
ALLOWED_TOOLS = ["Read", "Edit", "Write", "Glob", "Grep", "Bash(npm *)", "Bash(npx tsc*)", "Bash(node *)", "Bash(python *)", "Bash(python -m *)"]
REPLY_STYLE = "Responda com: status, arquivos alterados, verificações realizadas e pendências."


@dataclass
class TrialSpec:
    run_id: str
    slug: str
    phase: str = "pilot"                 # pilot | modeling | static_validation | adaptive_validation | transfer | local_fixture
    method: str = "PILOT"
    scenario_id: str = "S0"
    replicate: int = 1
    execution_order: int | None = None
    data_kind: str = "real"              # real | simulated
    x1_tokens: int | None = None         # X1: contexto adicional relevante (tokens estimados)
    x2_max_turns: int | None = None      # X2: --max-turns por tarefa (unidade: turnos agênticos; a confirmar no piloto)
    c1_policy: str = "default"           # C1: default | early_structured | none | external_summary
    z1_tokens: int | None = None         # Z1: histórico reconstruído (tokens estimados)
    z2_pct: float | None = None          # Z2: % irrelevante do histórico
    model: str = "sonnet"
    effort: str | None = None
    seed: int = 20261214
    autocompact_tokens: int | None = None
    long_context: bool = False           # cenário de contexto longo: + T11–T15 de manutenção (fora do denominador de Y3)
    workload: str = "W1"                 # W1 (T01–T10, desenvolvimento) | M1 (M01–M05, manutenção; D34): unidades distintas
    isolation: str = "host"              # host (calibração exploratória) | docker (D35; exigido na campanha confirmatória)


def tree_sha256(path: Path) -> str:
    h = __import__("hashlib").sha256()
    for p in sorted(Path(path).rglob("*")):
        if p.is_file() and not (set(p.relative_to(path).parts) & {"node_modules", ".git", "dist", "__pycache__", "CLAUDE.md"}):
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


def prepare_workspace(spec: TrialSpec, starter: Path, expected_sha: str | None = None) -> Path:
    ws = workspace_root() / spec.run_id / "workspace"
    if _inside(ws, ROOT):
        raise RuntimeError("workspace do agente não pode ficar dentro do repositório do laboratório")
    if ws.exists():
        raise RuntimeError(f"workspace já existe: {ws} (nunca reutilizar estado de ensaio anterior)")
    sha = tree_sha256(starter)
    if expected_sha and sha != expected_sha:
        raise RuntimeError(f"estado inicial alterado: {sha} != {expected_sha}")
    shutil.copytree(starter, ws, ignore=bench.IGNORE)
    if bench.BY_SLUG[spec.slug]["lang"] == "ts":
        bench.link_toolchain(ws)
    return ws


def trial_settings(meta_dir: Path) -> Path:
    py = sys.executable.replace("\\", "/")
    cmd = f'"{py}" "{HOOK.as_posix()}"'
    hook = [{"hooks": [{"type": "command", "command": cmd}]}]
    events = ["PreToolUse", "PostToolUse", "PreCompact", "PostCompact", "SessionStart", "SessionEnd", "Stop"]
    settings = {"hooks": {e: hook for e in events}, "permissions": {"deny": [f"Read({p.as_posix()}/**)" for p in PROTECTED]}}
    p = meta_dir / "settings.json"
    p.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    return p


def load_tasks(slug: str) -> dict:
    return json.loads((bench.project_dir(slug) / "tasks.json").read_text(encoding="utf-8"))


def task_message(slug: str, task: dict, first: bool) -> str:
    """Só a tarefa vigente e o contrato necessário (seção 4 dos prompts): contrato completo em T01;
    nas demais, a linha do requisito vigente."""
    parts = []
    if first:
        parts.append((bench.project_dir(slug) / "contract_public.md").read_text(encoding="utf-8"))
    parts.append(f"## Tarefa {task['id']}\n\n{task['request']}")
    if not first and task.get("contract_row"):
        parts.append(f"Requisito vigente do contrato público (o contrato completo foi enviado na primeira mensagem desta sessão):\n\n{task['contract_row']}")
    parts.append(REPLY_STYLE)
    return "\n\n".join(parts)


def autocompact_arg(policy: str, threshold_tokens: int | None) -> list[str]:
    """--autocompact aceita 'auto' ou um valor >= 100k (help da CLI 2.1.332)."""
    if policy == "default":
        return []
    if policy == "early_structured":
        if threshold_tokens is None or threshold_tokens < 100_000:
            raise ValueError("CLI só aceita janela de autocompact >= 100k tokens")
        return ["--autocompact", str(threshold_tokens)]
    if policy in ("none", "external_summary"):
        return []   # sem opção documentada de desligar por sessão nesta versão (L02)
    raise ValueError(policy)


def build_commands(spec: TrialSpec, tasks: list[dict], settings: Path, session_id: str) -> list[list[str]]:
    cmds = []
    for i, t in enumerate(tasks):
        c = ["claude", "-p", task_message(spec.slug, t, i == 0), "--output-format", "json", "--model", spec.model,
             "--setting-sources", "project,local", "--strict-mcp-config", "--settings", str(settings),
             "--permission-mode", "acceptEdits", "--allowed-tools", *ALLOWED_TOOLS]
        if spec.effort:
            c += ["--effort", spec.effort]
        if spec.x2_max_turns:
            c += ["--max-turns", str(spec.x2_max_turns)]
        c += autocompact_arg(spec.c1_policy, spec.autocompact_tokens)
        c += ["--session-id", session_id] if i == 0 else ["--resume", session_id]
        cmds.append(c)
    return cmds


def find_transcript(session_id: str, home: Path | None = None) -> Path | None:
    hits = list(((home or Path.home()) / ".claude" / "projects").glob(f"*/{session_id}.jsonl"))
    return hits[0] if len(hits) == 1 else None


def _ts(s: str | None):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None
    except ValueError:
        return None


USAGE_LIMIT = re.compile(r"hit your .{0,40}limit|usage limit|out of usage credits|rate limit", re.I)


class ServiceLimitReached(bmod.BudgetError):
    """Limite de uso do serviço atingido: a campanha para (seção 49); o ensaio fica 'blocked'."""


def usage_limited(out: dict) -> bool:
    return bool(out.get("is_error")) and bool(USAGE_LIMIT.search(str(out.get("result", ""))))


def max_turns_hit(out: dict) -> bool:
    """A CLI parou a tarefa no --max-turns (X2): tarefa truncada, não falha do ensaio (L19)."""
    return out.get("subtype") == "error_max_turns"


def tokens_so_far(session_id: str, home: Path | None = None) -> int | None:
    """Y1 acumulado da sessão até agora (transcript deduplicado); None se a telemetria não estiver disponível."""
    tr = find_transcript(session_id, home) if home else find_transcript(session_id)
    if tr is None:
        return None
    events, _ = telemetry.parse_transcript(tr)
    return telemetry.aggregate(events).get("Y1_total")


def assign_to_tasks(event_times: list, starts: list) -> list[int | None]:
    """Índice da tarefa de cada evento: a última iniciada antes (ou no instante) do evento. Cada evento entra em
    exatamente uma tarefa; evento anterior à primeira tarefa fica sem tarefa (None). As chamadas são sequenciais."""
    out = []
    for t in event_times:
        k = None
        if t is not None:
            for i, s in enumerate(starts):
                if s <= t:
                    k = i
        out.append(k)
    return out


def _snapshot(ws: Path, dest: Path) -> None:
    shutil.copytree(ws, dest, ignore=bench.IGNORE)


def _task_json(path: Path) -> dict:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def run_trial(spec: TrialSpec, ledger: bmod.Ledger | None = None, dry_run: bool = True, fixture_tree: Path | None = None,
              results_root: Path | None = None, keep_workspace: bool = True) -> dict:
    meta_info = bench.BY_SLUG[spec.slug]
    if spec.workload not in ("W1", "M1"):
        raise ValueError(f"workload desconhecido: {spec.workload}")
    maint = spec.workload == "M1"
    if maint and spec.long_context:
        raise ValueError("workload M1 não combina com a extensão de contexto longo")
    # M1: starter = referência + defeitos preexistentes, montado FORA do repositório a partir de arquivos protegidos
    starter = maintenance.build_tree(spec.slug, Path(tempfile.mkdtemp(prefix="morsm_m1_starter_")) / "starter", 0) if maint \
        else bench.starter_dir(spec.slug)
    fixture = fixture_tree is not None
    if fixture and (spec.data_kind != "simulated" or spec.phase != "local_fixture"):
        raise ValueError("modo fixture exige data_kind=simulated e phase=local_fixture")
    if not fixture and spec.data_kind != "real":
        raise ValueError("execução com agente real exige data_kind=real")
    tasks = maintenance.load_tasks(spec.slug) if maint else \
        load_tasks(spec.slug)["tasks"] + (long_context.extension_tasks() if spec.long_context else [])
    session_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"morsm:{spec.run_id}"))
    root = results_root or results.RESULTS
    rdir = root / meta_info["id"] / spec.phase / spec.run_id
    if rdir.exists() and not dry_run:
        raise RuntimeError(f"resultado já existe: {rdir} (nunca sobrescrever ensaios)")
    if not dry_run and not fixture:
        if ledger is None:
            raise bmod.BudgetError("execução real exige ledger com autorização")
        ledger.check_can_start(spec.run_id, meta_info["id"])
        if spec.isolation == "docker":
            isolation.check_real_run_allowed(ledger.auth.isolation)
    if spec.isolation not in ("host", "docker"):
        raise ValueError(f"isolamento desconhecido: {spec.isolation}")

    ws = prepare_workspace(spec, starter)
    meta = workspace_root() / spec.run_id / "meta"
    meta.mkdir(parents=True, exist_ok=True)
    pack_text, pack_man = "", None
    if spec.x1_tokens is not None or spec.z1_tokens is not None:
        pack_text, pack_man = context_pack.build_pack(spec.slug, spec.x1_tokens or 0, spec.z1_tokens or 0, spec.z2_pct or 0, spec.seed)
        if pack_text:
            (ws / "CLAUDE.md").write_text(pack_text, encoding="utf-8", newline="\n")
        context_pack.save_pack(pack_text, pack_man, meta)
    settings = trial_settings(meta)
    cmds = build_commands(spec, tasks, settings, session_id)
    dplan = None
    if spec.isolation == "docker":   # D35: só o workspace e o meta do ensaio são montados; ambiente explícito
        icfg = (ledger.auth.isolation if ledger is not None and ledger.auth is not None else None) or {}
        dplan = isolation.DockerPlan(ws, meta, image=icfg.get("image", isolation.AGENT_IMAGE),
                                     credentials=[tuple(c) for c in icfg.get("credentials", [])])
        dplan.prepare(isolation.container_settings())
        cmds = [isolation.wrap(c, dplan) for c in cmds]
    agent_home = dplan.agent_home if dplan else None
    plan = {"spec": asdict(spec), "workspace": str(ws), "session_id": session_id, "pack": pack_man and {k: pack_man[k] for k in ("sha256", "est_tokens_total", "n_entries")},
            "commands": [[(a if len(a) < 160 else a[:160] + "...<truncado>") for a in c] for c in cmds]}
    (meta / "plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    if dry_run:
        if ledger is not None:
            ledger.record("dry_run", spec.run_id, n_commands=len(cmds))
        if maint:
            shutil.rmtree(starter.parent, ignore_errors=True)
        return {"status": "dry_run", **plan}

    snaps = meta / "snapshots"
    env = {**os.environ, "MORSM_TRIAL_LOG": str(meta / "hooks.jsonl"), "MORSM_PROTECTED_PATHS": os.pathsep.join(str(p) for p in PROTECTED)}
    t0 = time.time()
    status, task_rows, windows, stop_notes = "completed", [], {}, []
    cap = None if fixture else ledger.auth.cap_for(meta_info["id"])
    if not fixture:
        ledger.record("trial_start", spec.run_id, session_id=session_id)
    snap_trees: dict[str, Path] = {}
    for i, t in enumerate(tasks):
        tid = t["id"]
        start = dt.datetime.now(dt.timezone.utc)
        if fixture:
            _snapshot(fixture_tree, snaps / tid)
            rc, out = 0, {}
        else:
            remaining = ledger.auth.max_wall_minutes_per_trial * 60 - (time.time() - t0)
            if remaining <= 0:
                status = "partial"
                break
            try:
                p = subprocess.run(cmds[i], cwd=ws, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=remaining)
            except subprocess.TimeoutExpired:
                status = "partial"
                break
            (meta / f"task_{tid}.json").write_text(p.stdout, encoding="utf-8")
            rc, out = p.returncode, _task_json(meta / f"task_{tid}.json")
            _snapshot(ws, snaps / tid)
        end = dt.datetime.now(dt.timezone.utc)
        windows[tid] = (start, end)
        snap_trees[tid] = snaps / tid
        truncated = max_turns_hit(out)
        task_rows.append({"task_id": tid, "returncode": rc, "num_turns": out.get("num_turns"), "is_error": out.get("is_error"),
                          "truncated": truncated,
                          "duration_ms": out.get("duration_ms"), "start_utc": start.isoformat(timespec="microseconds"), "end_utc": end.isoformat(timespec="microseconds")})
        if usage_limited(out):
            status = "blocked"   # limite de uso do serviço: critério de parada da campanha (seção 49), não falha do agente
            break
        if rc != 0 and not truncated:   # tarefa truncada no --max-turns segue para a próxima (L19); o avaliador julga o snapshot
            status = "failed"
            break
        if cap is not None and i + 1 < len(tasks):   # teto por ensaio aplicado entre tarefas (L18)
            y_now = tokens_so_far(session_id, agent_home) if agent_home else tokens_so_far(session_id)
            if y_now is not None and y_now >= cap:
                status = "partial"
                stop_notes.append(f"interrompido pelo teto por ensaio após {tid}: Y1 acumulado {y_now} >= {cap}")
                ledger.record("alert", spec.run_id, reason="teto por ensaio atingido; ensaio interrompido", after_task=tid, y1_so_far=y_now, cap=cap)
                break
    elapsed = time.time() - t0

    usage = events = None
    tr = None if fixture else (find_transcript(session_id, agent_home) if agent_home else find_transcript(session_id))
    if tr is not None:
        events, quality = telemetry.parse_transcript(tr)
        usage = telemetry.aggregate(events)
    hooks = []
    hl = (dplan.container_meta if dplan else meta) / "hooks.jsonl"
    if hl.exists():
        hooks = [json.loads(l) for l in hl.read_text(encoding="utf-8").splitlines() if l.strip()]
    compactions = [h for h in hooks if h.get("event") in ("PreCompact", "PostCompact")] if not fixture else []

    score = maintenance.score_run(spec.slug, snap_trees) if maint else evaluate.score_run(spec.slug, snap_trees)
    ext = None
    ext_ids = [t["id"] for t in tasks if t.get("in_productivity_denominator") is False and t["id"] in snap_trees]
    if ext_ids:   # snapshot final da extensão: regressão em relação ao T10 (Y3 continua com denominador 10)
        e = evaluate.evaluate_tree(spec.slug, snap_trees[ext_ids[-1]], retention=True)
        base = (score["final"] or {}).get("group_satisfaction", {})
        ext = {"snapshot": ext_ids[-1], "Q": e["Q"], "readiness": e["readiness"], "retention": e["retention"],
               "regressions_vs_T10": [g for g, s in base.items() if s and not e["group_satisfaction"].get(g)]}
    final_tree = snap_trees.get("M05" if maint else "T10") or (list(snap_trees.values())[-1] if snap_trees else starter)
    pf = features.project_features(starter)
    run = {"run_id": spec.run_id, "project_id": meta_info["id"], "group": meta_info["group"], "phase": spec.phase, "data_kind": spec.data_kind,
           "method": spec.method, "scenario_id": spec.scenario_id, "workload_id": f"{meta_info['id']}-{spec.workload}", "replicate": spec.replicate,
           "execution_order": spec.execution_order, "status": status,
           "agent_version": None if fixture else (f"{dplan.image} (contêiner)" if dplan else
                                                  (subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip() or None)),
           "model_id": None if fixture else spec.model, "static_model_hash": None, "adaptive_model_version": None,
           "starter_hash": tree_sha256(starter),
           "workload_hash": content_sha256(maintenance.tasks_path(spec.slug) if maint else bench.project_dir(spec.slug) / "tasks.json"),
           "test_suite_hash": maintenance.suite_hash(spec.slug) if maint else evaluate.suite_hash(spec.slug),
           "factors_planned": {"x1_context_tokens": spec.x1_tokens, "x2_max_turns": spec.x2_max_turns, "c1_compaction_policy": spec.c1_policy,
                               "z1_history_tokens": spec.z1_tokens, "z2_irrelevant_pct": spec.z2_pct,
                               "long_context_extension": spec.long_context},
           "project_features": pf, "raw_path": str(rdir.relative_to(root.parent)) if _inside(rdir, root.parent) else str(rdir),
           "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    notes = (["execução sem agente: snapshots de árvore fixture"] if fixture else []) + stop_notes
    trunc = [r["task_id"] for r in task_rows if r["truncated"]]
    if trunc:
        notes.append(f"tarefas truncadas no --max-turns (X2={spec.x2_max_turns}): {', '.join(trunc)}")
    if ext:
        notes.append(f"extensão de contexto longo até {ext['snapshot']}: Q={ext['Q']}, regressões vs T10={ext['regressions_vs_T10']}")
    # tokens por tarefa: cada requisição entra em exatamente uma tarefa (L17); a soma tem de bater com o total
    starts = [windows[r["task_id"]][0] for r in task_rows]
    owner = assign_to_tasks([_ts(x.timestamp) for x in (events or [])], starts)
    for i, row in enumerate(task_rows):
        evs = [x for x, k in zip(events or [], owner) if k == i]
        row["tokens_total"] = (sum(x.total for x in evs) if evs and all(x.total is not None for x in evs) else None)
        row["n_requests"] = len(evs)
    if events and usage and usage.get("Y1_total") is not None:
        per = [r["tokens_total"] for r in task_rows]
        if None in per or None in owner or sum(per) != usage["Y1_total"]:
            for r in task_rows:
                r["tokens_total"] = None
            notes.append("tokens por tarefa anulados: atribuição não fecha com o total deduplicado")
    for row in task_rows:
        s, e = windows[row["task_id"]]
        row["tool_calls"] = sum(1 for h in hooks if h.get("event") == "PreToolUse" and h.get("allowed") and (_ts(h.get("ts")) or s) >= s and (_ts(h.get("ts")) or e) <= e)
        row["correct"] = score["tasks_correct_by_stage"].get(row["task_id"])
    res = results.build_result(run, score, usage, compactions, elapsed, task_rows, pack_man, notes)
    errs = results.validate_result(res)
    if errs:
        raise RuntimeError(f"result.json inválido: {errs}")

    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    (rdir / "run_manifest.json").write_text(json.dumps({"spec": asdict(spec), "run": run, "session_id": session_id, "pack": pack_man,
                                                         "commands_sha256": content_sha256(meta / "plan.json")}, indent=2, ensure_ascii=False, default=str), encoding="utf-8", newline="\n")
    (rdir / "telemetry.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in telemetry.to_rows(events or [])), encoding="utf-8", newline="\n")
    (rdir / "usage.json").write_text(json.dumps(usage or {"coverage": "unavailable"}, indent=2), encoding="utf-8", newline="\n")
    (rdir / "compactions.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in compactions), encoding="utf-8", newline="\n")
    results.write_csv(rdir / "tasks.csv", task_rows)
    results.write_csv(rdir / "tests.csv", (score["final"]["tests"] if score["final"] else []))
    (rdir / "build.json").write_text(json.dumps({"final": score["final"] and {k: score["final"].get(k) for k in ("build_kind", "ready_build", "smoke_ok", "readiness", "build_checks", "docs")},
                                                 "stages": {k: {"readiness": v["readiness"], "build_checks": v.get("build_checks")} for k, v in score["stages"].items()}, "extension": ext,
                                                 "workload": spec.workload}, indent=2, ensure_ascii=False),
                                     encoding="utf-8", newline="\n")
    (rdir / "patch.diff").write_text(results.make_patch(starter, final_tree), encoding="utf-8", newline="\n")
    (rdir / "summary.md").write_text(_summary(res, score), encoding="utf-8", newline="\n")
    results.export_experiments_csv(meta_info["id"], root)
    if not fixture:
        y1 = res["usage"]["tokens_total"]
        ledger.record("trial_end", spec.run_id, status=status, y1_total=y1, duration_s=elapsed)
        if status == "blocked":
            raise ServiceLimitReached(f"{spec.run_id}: limite de uso do serviço atingido; campanha interrompida (resultado em {rdir})")
        if y1 is None:
            raise bmod.BudgetError("telemetria ausente: campanha interrompida (seção 49)")
        if y1 > cap:   # a última tarefa pode ultrapassar o teto: o corte só acontece entre tarefas
            ledger.record("alert", spec.run_id, reason="consumo acima do limite por ensaio", y1_total=y1, cap=cap)
    if not keep_workspace:
        shutil.rmtree(workspace_root() / spec.run_id, ignore_errors=True)
    if maint:
        shutil.rmtree(starter.parent, ignore_errors=True)
    return {"status": status, "result": res, "result_dir": str(rdir)}


def _summary(res: dict, score: dict) -> str:
    r, u = res["responses"], res["usage"]
    lines = [f"# {res['run_id']} — {res['project_id']} ({res['phase']}, dados {res['data_kind']})", "",
             f"- status: {res['status']} · tarefas corretas: {r['tasks_correct']}/{r['tasks_planned']} · qualidade: {r['quality_pct']} · prontidão: {r['readiness']} · retenção: {r['retention_pct']}",
             f"- testes: {r['tests_passed']} aprovados, {r['tests_failed']} reprovados, {r['tests_not_run']} não executados de {r['tests_planned']}; críticos {r['critical_tests_passed']}/{r['critical_tests_planned']}",
             f"- tokens totais: {u['tokens_total']} (cobertura {u['coverage']}); tempo: {r['elapsed_seconds']:.1f} s",
             f"- por etapa: {score['tasks_correct_by_stage']}", "", "Motivos de dados ausentes:"]
    lines += [f"- {k}: {v}" for k, v in res["missing_reasons"].items()]
    lines += ["", "Notas:"] + [f"- {n}" for n in res["notes"]]
    return "\n".join(lines) + "\n"
