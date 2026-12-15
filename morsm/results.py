"""Resultados de um ensaio no contrato do pacote (result.schema.json) e exportação plana (experiments.csv).

Regras: métrica indisponível = null + motivo em missing_reasons (nunca zero); dado simulado só em phase
'local_fixture'; além do schema, validamos relações entre campos (testes, tarefas, tokens).
"""
from __future__ import annotations

import csv
import difflib
import json
from pathlib import Path

import jsonschema

from . import indicators

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "MORSM-AI_prompts_experimentais" / "result.schema.json"
RESULTS = ROOT / "results"

FLAT_COLUMNS = ("schema_version,run_id,project_id,group,phase,method,scenario_id,replicate,workload_id,execution_order,status,agent_version,"
                "model_id,static_model_hash,adaptive_model_version,starter_hash,workload_hash,test_suite_hash,x1_target,x1_observed,x2_target,"
                "x2_observed,c1_assigned,c1_observed,z1_target,z1_observed,z2_target,z2_observed,compaction_count,compaction_occurred,"
                "tokens_input_uncached,tokens_output,tokens_cache_read,tokens_cache_creation,tokens_total,tokens_marginal,tokens_compaction,"
                "tokens_skill,quality_pct,tasks_planned,tasks_correct,retention_pct,rework_count,readiness,tests_planned,tests_executed,"
                "tests_passed,tests_failed,tests_not_run,critical_tests_passed,critical_tests_planned,elapsed_seconds,cost_usd,cost_kind,"
                "eta_per_million,missing_reason,raw_path").split(",")


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate_result(res: dict) -> list[str]:
    """Erros de schema e de consistência entre campos; lista vazia = válido."""
    errs = [f"schema: {'/'.join(map(str, e.absolute_path))}: {e.message}"
            for e in jsonschema.Draft202012Validator(load_schema()).iter_errors(res)]
    if errs:
        return errs
    r, u = res["responses"], res["usage"]
    if res["data_kind"] == "simulated" and res["phase"] != "local_fixture":
        errs.append("dado simulado fora de phase=local_fixture")
    if res["phase"] == "local_fixture" and res["data_kind"] != "simulated":
        errs.append("local_fixture deve ser data_kind=simulated")
    if None not in (r["tests_executed"], r["tests_passed"], r["tests_failed"]) and r["tests_executed"] != r["tests_passed"] + r["tests_failed"]:
        errs.append("tests_executed != passed + failed")
    if None not in (r["tests_planned"], r["tests_executed"], r["tests_not_run"]) and r["tests_planned"] != r["tests_executed"] + r["tests_not_run"]:
        errs.append("tests_planned != executed + not_run")
    if None not in (r["tasks_correct"], r["tasks_planned"]) and r["tasks_correct"] > r["tasks_planned"]:
        errs.append("tasks_correct > tasks_planned")
    if None not in (r["critical_tests_passed"], r["critical_tests_planned"]) and r["critical_tests_passed"] > r["critical_tests_planned"]:
        errs.append("critical_tests_passed > critical_tests_planned")
    comps = [u["tokens_input_uncached"], u["tokens_output"], u["tokens_cache_read"], u["tokens_cache_creation"]]
    if u["coverage"] == "complete":
        if None in comps or u["tokens_total"] is None:
            errs.append("coverage=complete com componente de tokens ausente")
        elif u["tokens_total"] != sum(comps):
            errs.append("tokens_total != soma dos componentes (possível dupla contagem)")
    if r["tests_executed"] == 0 and r["quality_pct"] is not None:
        errs.append("quality_pct definido sem nenhum teste executado")
    descriptive = {"source", "definition", "coverage", "scope", "build_kind", "cost_kind"}
    for blk in ("usage", "responses"):
        for k, v in res[blk].items():
            if v is None and k not in descriptive and k not in res["missing_reasons"]:
                errs.append(f"campo nulo sem motivo em missing_reasons: {blk}.{k}")
    return errs


def build_result(run: dict, score: dict, usage: dict | None, compactions: list[dict], elapsed: float, tasks_meta: list[dict],
                 pack_manifest: dict | None, extra_notes: list[str]) -> dict:
    """run: metadados (ids, fatores planejados, método...). score: evaluate.score_run. usage: telemetry.aggregate."""
    final = score.get("final")
    miss: dict[str, str] = {}
    acc = final["counts"] if final else None
    planned = sum(acc.values()) if acc else None
    q = final["Q"] if final else None
    if final is None:
        miss["quality_pct"] = "sem snapshot T10"
    elif q is None:
        miss["quality_pct"] = final.get("Q_reason") or "sem build: casos não executados"
    ret = final.get("retention") if final else None
    ret_eval = [v for v in (ret or {}).values() if v is not None]
    retention = 100 * sum(ret_eval) / len(ret_eval) if ret_eval else None
    if retention is None:
        miss["retention_pct"] = "retenção não avaliada (sem build ou sem snapshot final)"
    tokens = {k: (usage or {}).get(k) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")}
    total = (usage or {}).get("Y1_total")
    usage_block = {
        "tokens_input_uncached": tokens["input_tokens"], "tokens_output": tokens["output_tokens"],
        "tokens_cache_read": tokens["cache_read_input_tokens"], "tokens_cache_creation": tokens["cache_creation_input_tokens"],
        "tokens_total": total, "tokens_marginal": None, "tokens_compaction": None, "tokens_skill": None, "tokens_final_response": None,
        "source": "claude_code_transcript_dedup_by_requestId" if usage else None,
        "definition": "Y1 = soma por requisição única da API (input + cache_creation + cache_read + output), incluindo subagentes" if usage else None,
        "coverage": ("complete" if usage and usage.get("complete") else "partial" if usage else "unavailable"),
        "scope": "end_to_end" if usage else None,
    }
    if not usage:
        for k in ("tokens_input_uncached", "tokens_output", "tokens_cache_read", "tokens_cache_creation", "tokens_total"):
            miss[k] = "telemetria indisponível (execução sem agente real)"
    miss.update({"tokens_marginal": "exige checkpoint inicial definido no protocolo", "tokens_compaction": "evento de compactação sem consumo observável",
                 "tokens_skill": "skill não usada neste ensaio", "tokens_final_response": "não extraído do transcript nesta versão"})
    eta = indicators.eta(score["tasks_correct"], total) if total else indicators.Ratio(None, "tokens ausentes")
    ctc = indicators.ctc(total, score["tasks_correct"]) if total else indicators.Ratio(None, "tokens ausentes")
    if eta.value is None:
        miss["eta_per_million"] = eta.reason
    if ctc.value is None:
        miss["ctc"] = ctc.reason
    miss["rework_count"] = "evento de retrabalho a definir no piloto"
    miss["cost_usd"] = "assinatura Pro: sem custo por token; custo equivalente não estimado"
    comp_count = len([c for c in compactions if c.get("event") == "PostCompact"]) if compactions is not None else None
    ok_run = run["status"] == "completed"
    x2_obs = max((t.get("num_turns") for t in tasks_meta if t.get("num_turns") is not None), default=None)
    if x2_obs is None:
        miss["x2_observed"] = "num_turns não disponível no resultado da CLI"
    res = {
        "schema_version": "1.0", "run_id": run["run_id"], "project_id": run["project_id"], "group": run["group"], "phase": run["phase"],
        "data_kind": run["data_kind"], "method": run["method"], "scenario_id": run["scenario_id"], "workload_id": run["workload_id"],
        "replicate": run["replicate"], "execution_order": run.get("execution_order"), "status": run["status"],
        "agent_version": run.get("agent_version"), "model_id": run.get("model_id"), "static_model_hash": run.get("static_model_hash"),
        "adaptive_model_version": run.get("adaptive_model_version"), "starter_hash": run.get("starter_hash"),
        "workload_hash": run.get("workload_hash"), "test_suite_hash": run.get("test_suite_hash"),
        "factors_planned": run["factors_planned"],
        "factors_observed": {"x1_context_tokens": pack_manifest["x1"]["est_tokens"] if pack_manifest else None,
                             "x2_max_turns": x2_obs, "c1_compaction_policy": run["factors_planned"]["c1_compaction_policy"],
                             "z1_history_tokens": pack_manifest["z1"]["est_tokens"] if pack_manifest else None,
                             "z2_irrelevant_pct": pack_manifest["z2"]["observed_pct"] if pack_manifest else None,
                             "history_kind": "reconstructed" if pack_manifest else None,
                             "compaction_occurred": (comp_count > 0) if comp_count is not None else None, "compaction_count": comp_count},
        "project_features": run.get("project_features", {}),
        "usage": usage_block,
        "responses": {
            "quality_pct": q, "retention_pct": retention, "tasks_planned": score.get("tasks_planned", 10), "tasks_correct": score["tasks_correct"], "rework_count": None,
            "readiness": final["readiness"] if final else None, "build_kind": final["build_kind"] if final else None,
            "tests_planned": planned, "tests_executed": (acc["passed"] + acc["failed"]) if acc else None, "tests_passed": acc["passed"] if acc else None,
            "tests_failed": acc["failed"] if acc else None, "tests_not_run": acc["not_run"] if acc else None,
            "critical_tests_passed": final["critical_passed"] if final else None, "critical_tests_planned": final["critical_total"] if final else None,
            "elapsed_seconds": elapsed, "cost_usd": None, "cost_kind": "unavailable", "eta_per_million": eta.value, "ctc": ctc.value,
        },
        "missing_reasons": miss, "raw_path": run.get("raw_path"),
        "notes": extra_notes + (["x1_context_tokens observado = estimativa chars/4 do bloco X1; efetivo a medir pelo cache da 1a requisição"] if pack_manifest else []),
        "timestamp_utc": run.get("timestamp_utc"),
    }
    if not ok_run:
        res["notes"].append(f"status={run['status']}")
    # motivo só para campo realmente nulo; campo nulo sem motivo específico recebe o motivo genérico
    res["missing_reasons"] = {k: v for k, v in miss.items() if _is_null(res, k)}
    for blk in ("usage", "responses"):
        for k, v in res[blk].items():
            if v is None and k not in ("source", "definition", "coverage", "scope", "build_kind", "cost_kind") and k not in res["missing_reasons"]:
                res["missing_reasons"][k] = "não medido ou não aplicável neste ensaio"
    return res


def _is_null(res: dict, key: str) -> bool:
    for blk in ("usage", "responses", "factors_observed"):
        if key in res[blk]:
            return res[blk][key] is None
    return True


def flat_row(res: dict, tasks_correct_ctx: dict | None = None) -> dict:
    u, r, fp, fo = res["usage"], res["responses"], res["factors_planned"], res["factors_observed"]
    row = {
        "schema_version": res["schema_version"], "run_id": res["run_id"], "project_id": res["project_id"], "group": res["group"], "phase": res["phase"],
        "method": res["method"], "scenario_id": res["scenario_id"], "replicate": res["replicate"], "workload_id": res["workload_id"],
        "execution_order": res["execution_order"], "status": res["status"], "agent_version": res["agent_version"], "model_id": res["model_id"],
        "static_model_hash": res["static_model_hash"], "adaptive_model_version": res["adaptive_model_version"], "starter_hash": res["starter_hash"],
        "workload_hash": res["workload_hash"], "test_suite_hash": res["test_suite_hash"],
        "x1_target": fp["x1_context_tokens"], "x1_observed": fo["x1_context_tokens"], "x2_target": fp["x2_max_turns"], "x2_observed": fo["x2_max_turns"],
        "c1_assigned": fp["c1_compaction_policy"], "c1_observed": fo["c1_compaction_policy"], "z1_target": fp["z1_history_tokens"],
        "z1_observed": fo["z1_history_tokens"], "z2_target": fp["z2_irrelevant_pct"], "z2_observed": fo["z2_irrelevant_pct"],
        "compaction_count": fo["compaction_count"], "compaction_occurred": fo["compaction_occurred"],
        "missing_reason": json.dumps(res["missing_reasons"], ensure_ascii=False), "raw_path": res["raw_path"],
    }
    for k in ("tokens_input_uncached", "tokens_output", "tokens_cache_read", "tokens_cache_creation", "tokens_total", "tokens_marginal", "tokens_compaction", "tokens_skill"):
        row[k] = u[k]
    for k in ("quality_pct", "tasks_planned", "tasks_correct", "retention_pct", "rework_count", "readiness", "tests_planned", "tests_executed", "tests_passed",
              "tests_failed", "tests_not_run", "critical_tests_passed", "critical_tests_planned", "elapsed_seconds", "cost_usd", "cost_kind", "eta_per_million"):
        row[k] = r[k]
    return {c: ("" if row.get(c) is None else row.get(c)) for c in FLAT_COLUMNS}


def export_experiments_csv(project_id: str, root: Path = RESULTS) -> Path:
    rows = []
    for p in sorted((root / project_id).glob("*/*/result.json")):
        rows.append(flat_row(json.loads(p.read_text(encoding="utf-8"))))
    out = root / project_id / "experiments.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FLAT_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return out


def make_patch(starter: Path, final: Path, ignore=("node_modules", "dist", ".git", "__pycache__", "CLAUDE.md")) -> str:
    def files(root: Path):
        return {p.relative_to(root).as_posix(): p for p in root.rglob("*")
                if p.is_file() and not (set(p.relative_to(root).parts) & set(ignore))}
    a, b = files(starter), files(final)
    out = []
    for rel in sorted(set(a) | set(b)):
        ta = a[rel].read_text(encoding="utf-8", errors="replace").splitlines(True) if rel in a else []
        tb = b[rel].read_text(encoding="utf-8", errors="replace").splitlines(True) if rel in b else []
        out += difflib.unified_diff(ta, tb, f"a/{rel}", f"b/{rel}")
    return "".join(out)


def write_csv(path: Path, rows: list[dict]) -> None:
    cols = list(dict.fromkeys(k for r in rows for k in r)) if rows else ["empty"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
