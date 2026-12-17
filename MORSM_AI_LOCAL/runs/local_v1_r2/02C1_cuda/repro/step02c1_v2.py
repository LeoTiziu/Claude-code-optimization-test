"""Passo 02-C.1 v2 — Executor completo, fallback GPU->CPU, avaliação isolada e gates (`02C1-local-1.1.0`).

Preserva integralmente `step02c1.py` (v1, J=48) e todos os arquivos congelados anteriores.
Novidades desta v1.1.0:
- Corpus ampliado genuíno: J = 72 casos inéditos (12 famílias x 6 defeitos) + 12 dev separados.
- Loop completo de inferência conectado a `engine.Backend` (injetável para mocks sem LLM em testes).
- Lock local por campanha, intents em `attempts/`, escrita atômica, cópia `repro/`, teto de retries técnicos (5%).
- Fallback explícito CUDA -> CPU FP32 em processo/pasta separada (`02C1_cpu`), preservando parcial + traceback.
- Travamento programático estrito: recusa qualquer smoke/inferência real sem `decisions/02C1.md` com o SHA-256
  exato de `protocol/FROZEN_02C1_v2.json`.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import random
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Callable

from analysis_core import truncation_expected
from engine import BackendUnavailable
import step02c1 as v1
from step02c1_eval import EVALUATOR_VERSION, EXTRACTOR_VERSION, FAILURE_REASONS, evaluate_attempt_02c1

PROTOCOL_VERSION = "02C1-local-1.1.0"
ANALYSIS_VERSION = "02C1-analysis-1.1.0"

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PROT = ROOT / "protocol"
DECISIONS = ROOT / "decisions"

SRC_FILE = DATA / "corpus_02C1_v2.json"
GEN_FILE = DATA / "corpus_02C1_v2_generation.json"
EVAL_FILE = DATA / "corpus_02C1_v2_evaluation.json"
DEV_FILE = DATA / "corpus_02C1_v2_dev.json"
FROZEN_FILE = PROT / "FROZEN_02C1_v2_amend1.json"
ORIGINAL_FROZEN_FILE = PROT / "FROZEN_02C1_v2.json"
AUTH_FILE = DECISIONS / "02C1.md"

STRATEGIES = ["F0", "F1", "F2", "F3"]
REPS = 3
CAP = 128
TEMP = 0.3
TOP_P = 1.0
TOP_K = 0
ORDER_SEED = 20261222
MAX_RETRY_FRACTION = 0.05
MAX_RETRIES_PER_RUN = 2

FROZEN_FILES_V2 = [
    "build_corpus_02c1.py",
    "build_corpus_02c1_v2.py",
    "step02c1_eval.py",
    "step02c1_v2.py",
    "step02c1_report_v2.py",
    "step02c1_power_v2.py",
    "evaluators.py",
    "analysis_core.py",
    "engine.py",
    "PROTOCOL_02C1_v2.md",
    "data/corpus_02C1_v2.json",
    "data/corpus_02C1_v2_generation.json",
    "data/corpus_02C1_v2_evaluation.json",
    "data/corpus_02C1_v2_dev.json",
]


def jload(p: Path) -> Any:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sha_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def atomic(p: Path, v: Any) -> None:
    v1.atomic(p, v)


def seed_of_v2(case_id: str, rep: int) -> int:
    return int(hashlib.sha256(f"20261222|{case_id}|{rep}".encode("utf-8")).hexdigest()[:8], 16)


def generation_material_v2(path: Path = GEN_FILE) -> dict[str, dict]:
    return v1.generation_material(path)


def build_plan_v2(gen: dict[str, dict], reps: int = REPS) -> list[dict]:
    cases = list(gen.values())
    rows = []
    for rep in range(reps):
        for c in cases:
            for s in STRATEGIES:
                rows.append(
                    {
                        "run_id": f"{c['case_id']}_{s}_R{rep}",
                        "case_id": c["case_id"],
                        "family": c["family"],
                        "difficulty": c["difficulty"],
                        "defect_type": c["defect_type"],
                        "strategy": s,
                        "phase": "repair_02c1_v2",
                        "rep": rep,
                        "seed": seed_of_v2(c["case_id"], rep),
                        "cap": CAP,
                        "pilot": rep == 0,
                        "temperature": TEMP,
                        "top_p": TOP_P,
                        "top_k": TOP_K,
                    }
                )
    rng = random.Random(ORDER_SEED)
    pilot_rows = [r for r in rows if r["pilot"]]
    rest_rows = [r for r in rows if not r["pilot"]]
    rng.shuffle(pilot_rows)
    rng.shuffle(rest_rows)
    return pilot_rows + rest_rows


def frozen_hashes_v2() -> dict[str, str]:
    return {p: sha(ROOT / p) for p in FROZEN_FILES_V2}


def check_frozen_v2() -> dict:
    if not FROZEN_FILE.exists():
        raise RuntimeError("Protocolo 02-C.1 v2 não congelado: executar `step02c1_v2.py freeze`.")
    fz = jload(FROZEN_FILE)
    cur = frozen_hashes_v2()
    diff = sorted(k for k in set(cur) | set(fz["source_hashes"]) if cur.get(k) != fz["source_hashes"].get(k))
    if diff:
        raise RuntimeError(f"Código/dados diferem de FROZEN_02C1_v2.json: {diff}")
    if fz["pytest"]["exit_code"] != 0:
        raise RuntimeError("Congelamento 02-C.1 v2 com testes falhando.")
    return fz


def require_human_authorization_v2(frozen_sha: str | None = None) -> None:
    if not AUTH_FILE.exists():
        raise RuntimeError(
            "BLOQUEADO (STOP): autorização humana `decisions/02C1.md` ausente. "
            "Nenhuma inferência ou smoke com modelo real é permitida antes da aprovação do Gate 02-C.1 v2."
        )
    txt = AUTH_FILE.read_text(encoding="utf-8")
    low = txt.lower()
    if "autoriz" not in low or ("02-c.1" not in low and "02c1" not in low):
        raise RuntimeError("BLOQUEADO: `decisions/02C1.md` não contém autorização explícita para 02-C.1.")
    if frozen_sha and frozen_sha not in txt:
        raise RuntimeError(
            f"BLOQUEADO: `decisions/02C1.md` não referencia o SHA-256 congelado atual de FROZEN_02C1_v2.json (`{frozen_sha}`)."
        )


def acquire_lock(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    lock = folder / ".lock"
    if lock.exists():
        raise RuntimeError(f"Lock ativo em {lock}: outro processo em execução ou recuperação explícita necessária.")
    lock.write_text(json.dumps({"pid": os.getpid(), "utc": utc()}), encoding="utf-8")
    return lock


def release_lock(lock: Path) -> None:
    if lock.exists():
        lock.unlink()


def snapshot_repro_v2(folder: Path) -> None:
    repro = Path(folder) / "repro"
    extra = []
    if ORIGINAL_FROZEN_FILE.exists():
        extra.append("protocol/FROZEN_02C1_v2.json")
    if FROZEN_FILE.exists():
        extra.append(f"protocol/{FROZEN_FILE.name}")
    files = FROZEN_FILES_V2 + extra
    for rel in files:
        src = ROOT / rel
        if not src.exists():
            continue
        dst = repro / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            if sha(dst) != sha(src):
                raise RuntimeError(f"Divergência de repro/ em {rel}: protocolo alterado sob mesmo run-id")
        else:
            shutil.copy2(src, dst)


def _real_backend_factory(device: str):
    from engine import Backend
    return Backend(device=device, local_only=True)


def run_smoke_02c1(
    smoke_dir: Path,
    device: str = "cuda",
    backend_factory: Callable[[str], Any] | None = None,
    gen_file: Path = GEN_FILE,
) -> dict:
    """Smoke isolado fora do corpus científico (2 chamadas determinísticas com mesma semente).
    Exige decisions/02C1.md quando usando backend real (backend_factory is None)."""
    if backend_factory is None:
        check_frozen_v2()
        require_human_authorization_v2(frozen_sha=sha(FROZEN_FILE))
        backend_factory = _real_backend_factory

    sdir = Path(smoke_dir)
    sdir.mkdir(parents=True, exist_ok=True)
    backend = backend_factory(device)
    gen = generation_material_v2(gen_file)

    # Valida tokenização de todos os prompts do material de geração (sem inferência neles)
    tok_lens = []
    for c in gen.values():
        for strat in STRATEGIES:
            p_txt, _ = v1.repair_prompt_02c1(c, strat)
            tok_lens.append(len(backend.prefix(p_txt)))

    smoke_prompt = "Write a Python function `def f(x):` returning `x + 1`."
    g1 = backend.generate(smoke_prompt, seed=7, cap=32, T=TEMP, p=TOP_P, k=TOP_K)
    g2 = backend.generate(smoke_prompt, seed=7, cap=32, T=TEMP, p=TOP_P, k=TOP_K)
    payload = {
        "kind": "SMOKE 02-C.1 v2 — NOT SCIENTIFIC EVIDENCE",
        "protocol_version": PROTOCOL_VERSION,
        "utc": utc(),
        "device": device,
        "profile": getattr(backend, "profile", {"device": device}),
        "prompts_validated": {"n": len(tok_lens), "tokens_min": min(tok_lens), "tokens_max": max(tok_lens)},
        "calls": 2,
        "determinism_same_seed": g1["output_ids"] == g2["output_ids"],
        "sample_total_tokens": g1["total_tokens"],
        "filter_delta": g1.get("filter_delta", 0.0),
        "status": "ok",
    }
    atomic(sdir / "smoke.json", payload)
    return payload


def run_generate_02c1(
    campaign_dir: Path,
    device: str = "cuda",
    pilot_only: bool = False,
    gen_file: Path = GEN_FILE,
    backend_factory: Callable[[str], Any] | None = None,
    max_retries_total: int | None = None,
) -> dict:
    """Executor atômico com checkpoint, intents, controle de retries e isolamento de material de avaliação.
    Exige decisions/02C1.md + FROZEN_02C1_v2.json quando backend_factory is None."""
    is_real = backend_factory is None
    if is_real:
        check_frozen_v2()
        require_human_authorization_v2(frozen_sha=sha(FROZEN_FILE))
        backend_factory = _real_backend_factory

    cdir = Path(campaign_dir)
    raw_dir = cdir / "raw"
    att_dir = cdir / "attempts"
    raw_dir.mkdir(parents=True, exist_ok=True)
    att_dir.mkdir(parents=True, exist_ok=True)

    lock = acquire_lock(cdir)
    try:
        if is_real:
            snapshot_repro_v2(cdir)
        gen = generation_material_v2(gen_file)
        full_plan = build_plan_v2(gen)
        target = [r for r in full_plan if r["pilot"]] if pilot_only else full_plan
        atomic(cdir / "plan.json", full_plan)

        if max_retries_total is None:
            max_retries_total = max(1, math.ceil(len(full_plan) * MAX_RETRY_FRACTION))

        backend = backend_factory(device)
        profile = dict(getattr(backend, "profile", {"device": device, "dtype": "unknown"}))
        profile["protocol_version"] = PROTOCOL_VERSION
        atomic(cdir / "profile.json", profile)

        # Pré-calcula tokens do prompt F0 por caso (para marginal_input_tokens exato)
        f0_tokens = {}
        for cid, c in gen.items():
            p0_txt, _ = v1.repair_prompt_02c1(c, "F0")
            f0_tokens[cid] = len(backend.prefix(p0_txt))

        completed = 0
        skipped_existing = 0
        retries_used = 0
        failed_runs = []

        for row in target:
            rid = row["run_id"]
            out_path = raw_dir / f"{rid}.json"
            if out_path.exists():
                skipped_existing += 1
                continue

            c = gen[row["case_id"]]
            prompt_txt, diag_txt = v1.repair_prompt_02c1(c, row["strategy"])
            fb_tok = len(backend.tok.encode(diag_txt, add_special_tokens=False)) if diag_txt else 0

            success_gen = False
            for attempt_num in range(1, MAX_RETRIES_PER_RUN + 2):
                intent_path = att_dir / f"{rid}.attempt{attempt_num}.json"
                atomic(
                    intent_path,
                    {
                        "run_id": rid,
                        "attempt": attempt_num,
                        "started_utc": utc(),
                        "status": "started",
                        "device": device,
                    },
                )
                try:
                    g = backend.generate(prompt_txt, seed=row["seed"], cap=row["cap"], T=row["temperature"], p=row["top_p"], k=row["top_k"])
                    rec = {
                        **row,
                        "attempt": attempt_num,
                        "completed_utc": utc(),
                        "device": profile.get("device", device),
                        "dtype": profile.get("dtype", "torch.float16" if device == "cuda" else "torch.float32"),
                        "prompt_text": prompt_txt,
                        "prompt_sha256": sha_text(prompt_txt),
                        "feedback_tokens_standalone": fb_tok,
                        "f0_prompt_tokens": f0_tokens[row["case_id"]],
                        "marginal_input_tokens": int(g["prompt_tokens"]) - int(f0_tokens[row["case_id"]]),
                        "response": g["response"],
                        "input_ids": g["input_ids"],
                        "output_ids": g["output_ids"],
                        "prompt_tokens": g["prompt_tokens"],
                        "output_tokens": g["output_tokens"],
                        "output_content_tokens": g.get("output_content_tokens", g["output_tokens"] - int(g["eos"])),
                        "total_tokens": g["total_tokens"],
                        "eos": bool(g["eos"]),
                        "truncated": bool(truncation_expected(bool(g["eos"]), int(g["output_tokens"]), int(row["cap"]))),
                        "stop_reason": g["stop_reason"],
                        "gen_seconds": float(g["seconds"]),
                        "H_raw_first": g.get("H_raw_first"),
                        "H_policy_first": g.get("H_policy_first"),
                        "H_raw_mean": g.get("H_raw_mean"),
                        "H_policy_mean": g.get("H_policy_mean"),
                        "filter_delta": g.get("filter_delta", 0.0),
                        "tie_variants": g.get("tie_variants", 0),
                    }
                    atomic(out_path, rec)
                    atomic(
                        intent_path,
                        {
                            "run_id": rid,
                            "attempt": attempt_num,
                            "completed_utc": utc(),
                            "status": "completed",
                            "device": device,
                        },
                    )
                    completed += 1
                    success_gen = True
                    break
                except BackendUnavailable:
                    atomic(
                        intent_path,
                        {
                            "run_id": rid,
                            "attempt": attempt_num,
                            "failed_utc": utc(),
                            "status": "backend_unavailable",
                            "traceback": traceback.format_exc(),
                        },
                    )
                    raise
                except Exception:
                    atomic(
                        intent_path,
                        {
                            "run_id": rid,
                            "attempt": attempt_num,
                            "failed_utc": utc(),
                            "status": "failed_technical",
                            "traceback": traceback.format_exc(),
                        },
                    )
                    if retries_used < max_retries_total and attempt_num <= MAX_RETRIES_PER_RUN:
                        retries_used += 1
                        continue
                    failed_runs.append(rid)
                    break
            if not success_gen and rid not in failed_runs:
                failed_runs.append(rid)

        return {
            "protocol_version": PROTOCOL_VERSION,
            "campaign_dir": str(cdir),
            "device": device,
            "pilot_only": pilot_only,
            "target_count": len(target),
            "completed_now": completed,
            "skipped_existing": skipped_existing,
            "retries_used": retries_used,
            "max_retries_total": max_retries_total,
            "failed_runs": failed_runs,
        }
    finally:
        release_lock(lock)


def execute_with_fallback(
    base_run_dir: Path,
    device: str = "auto",
    pilot_only: bool = False,
    gen_file: Path = GEN_FILE,
    backend_factory: Callable[[str], Any] | None = None,
) -> dict:
    """Prefere CUDA FP16; em BackendUnavailable genuíno sob device='auto', preserva parcial + traceback
    e reinicia integralmente em pasta separada `02C1_cpu` (exigindo smoke CPU dedicado), sem misturar perfis."""
    base = Path(base_run_dir)
    if device == "cpu":
        cpu_dir = base / "02C1_cpu"
        smoke_cpu = run_smoke_02c1(cpu_dir / "smoke_cpu", device="cpu", backend_factory=backend_factory, gen_file=gen_file)
        res = run_generate_02c1(cpu_dir, device="cpu", pilot_only=pilot_only, gen_file=gen_file, backend_factory=backend_factory)
        return {"fallback_triggered": False, "active_profile": "cpu", "smoke": smoke_cpu, "result": res}

    cuda_dir = base / "02C1_cuda"
    try:
        res = run_generate_02c1(cuda_dir, device="cuda", pilot_only=pilot_only, gen_file=gen_file, backend_factory=backend_factory)
        return {"fallback_triggered": False, "active_profile": "cuda", "result": res}
    except BackendUnavailable as exc:
        if device != "auto":
            raise
        fb_event = {
            "event": "GPU_TO_CPU_FALLBACK",
            "utc": utc(),
            "reason": str(exc),
            "traceback": traceback.format_exc(),
            "preserved_partial_cuda_dir": str(cuda_dir),
            "partial_cuda_records": len(list((cuda_dir / "raw").glob("*.json"))) if (cuda_dir / "raw").exists() else 0,
            "note": "Campanha parcial GPU preservada; execução CPU iniciada integralmente em pasta separada sem mistura de perfis.",
        }
        atomic(cuda_dir / "FALLBACK_EVENT.json", fb_event)
        cpu_dir = base / "02C1_cpu"
        smoke_cpu = run_smoke_02c1(cpu_dir / "smoke_cpu", device="cpu", backend_factory=backend_factory, gen_file=gen_file)
        res_cpu = run_generate_02c1(cpu_dir, device="cpu", pilot_only=pilot_only, gen_file=gen_file, backend_factory=backend_factory)
        return {
            "fallback_triggered": True,
            "fallback_event": fb_event,
            "active_profile": "cpu",
            "smoke_cpu": smoke_cpu,
            "result": res_cpu,
        }


def evaluate_folder_v2(campaign_dir: Path, eval_file: Path = EVAL_FILE) -> dict:
    """Avalia raw/*.json em processo separado sem torch e grava eval/*.json + records.csv (incluindo texto resposta)."""
    cdir = Path(campaign_dir)
    ev_cases = {c["case_id"]: c for c in jload(eval_file)}
    raw_dir = cdir / "raw"
    ev_dir = cdir / "eval"
    ev_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for rf in sorted(raw_dir.glob("*.json")):
        d = jload(rf)
        cid = d["case_id"]
        ecase = ev_cases[cid]
        t0 = time.perf_counter()
        ev = evaluate_attempt_02c1(
            response=d.get("response", ""),
            eos=bool(d.get("eos", False)),
            eval_case=ecase,
            infra_error=d.get("infra_error"),
        )
        ev_sec = time.perf_counter() - t0
        atomic(ev_dir / rf.name, {"run_id": d["run_id"], "case_id": cid, "eval_seconds": ev_sec, **ev})
        rows.append(
            {
                "run_id": d["run_id"],
                "case_id": cid,
                "family": d["family"],
                "difficulty": ecase["difficulty"],
                "defect_type": ecase["defect_type"],
                "strategy": d["strategy"],
                "rep": d["rep"],
                "seed": d["seed"],
                "pilot": d["pilot"],
                "device": d.get("device", ""),
                "dtype": d.get("dtype", ""),
                "T_in": d["prompt_tokens"],
                "T_out": d["output_tokens"],
                "T": d["total_tokens"],
                "f0_prompt_tokens": d.get("f0_prompt_tokens", d["prompt_tokens"]),
                "feedback_tokens_standalone": d.get("feedback_tokens_standalone", 0),
                "marginal_input_tokens": d.get("marginal_input_tokens", 0),
                "gen_seconds": d.get("gen_seconds", 0.0),
                "eval_seconds": ev_sec,
                "eos": bool(d["eos"]),
                "truncated": bool(d["truncated"]),
                "stop_reason": d.get("stop_reason", ""),
                "H_raw_first": "" if d.get("H_raw_first") is None else d["H_raw_first"],
                "H_policy_first": "" if d.get("H_policy_first") is None else d["H_policy_first"],
                "S_contrato": ev["S_contrato"],
                "S_estrito": ev["S_estrito"],
                "S_extraivel": ev["S_extraivel"],
                "S_funcional": ev["S_funcional"],
                "S_hist_ext0": ev["historical_comparison"]["S_hist_ext0"],
                "S_hist_ext1": ev["historical_comparison"]["S_hist_ext1"],
                "extraction_mode": ev["extraction_mode"],
                "determined": ev["determined"],
                "syntax_ok": ev["syntax_ok"],
                "structure_ok": ev["structure_ok"],
                "supported": ev["supported"],
                "failure_reason": ev["failure_reason"],
                "public_passed": "" if ev["public_passed"] is None else ev["public_passed"],
                "public_total": ev["public_total"],
                "confirmation_passed": "" if ev["confirmation_passed"] is None else ev["confirmation_passed"],
                "confirmation_total": ev["confirmation_total"],
                "reg_public_count": "" if ev["reg_public"]["count"] is None else ev["reg_public"]["count"],
                "reg_public_any": "" if ev["reg_public"]["any"] is None else ev["reg_public"]["any"],
                "reg_public_base": ev["reg_public"]["base"],
                "reg_conf_count": "" if ev["reg_conf"]["count"] is None else ev["reg_conf"]["count"],
                "reg_conf_any": "" if ev["reg_conf"]["any"] is None else ev["reg_conf"]["any"],
                "reg_conf_base": ev["reg_conf"]["base"],
                "response_chars": len(d.get("response", "")),
                "response": d.get("response", ""),
                "evaluator_version": EVALUATOR_VERSION,
                "extractor_version": EXTRACTOR_VERSION,
            }
        )
    rec_csv = cdir / "records.csv"
    if rows:
        with rec_csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    return {"evaluated": len(rows), "records_csv": str(rec_csv)}


def run_operational_gate_v2(
    campaign_dir: Path,
    pilot_only: bool = False,
    gen_file: Path = GEN_FILE,
    eval_file: Path = EVAL_FILE,
) -> tuple[list[dict], bool]:
    """Gate operacional G01–G08 para 02-C.1 v2 (verifica integridade sem exigir ganho do feedback)."""
    cdir = Path(campaign_dir)
    gen = generation_material_v2(gen_file)
    ev_cases = {c["case_id"]: c for c in jload(eval_file)}
    full_plan = build_plan_v2(gen)
    target_plan = [r for r in full_plan if r["pilot"]] if pilot_only else full_plan
    expected_ids = {r["run_id"] for r in target_plan}

    raws = {jload(p)["run_id"]: jload(p) for p in sorted((cdir / "raw").glob("*.json"))}
    evals = {jload(p)["run_id"]: jload(p) for p in sorted((cdir / "eval").glob("*.json"))}
    sub_raws = {k: v for k, v in raws.items() if k in expected_ids} if pilot_only else raws

    checks = []

    def add(cid: str, desc: str, ok: bool, detail: str):
        checks.append({"id": cid, "condicao": desc, "estado": "OK" if ok else "FALHA", "detalhe": detail})

    add("G01", "Cardinalidade e unicidade de run_id", set(sub_raws.keys()) == expected_ids, f"esperado={len(expected_ids)} encontrado={len(sub_raws)}")

    tok_bad, eos_bad, leak_bad, eval_bad = [], [], [], []
    prof_set = set()
    for row in target_plan:
        rid = row["run_id"]
        d = sub_raws.get(rid)
        if not d:
            continue
        t_in, t_out, t_tot = d["prompt_tokens"], d["output_tokens"], d["total_tokens"]
        if t_in != len(d["input_ids"]) or t_out != len(d["output_ids"]) or t_tot != t_in + t_out:
            tok_bad.append(rid)
        if bool(d["truncated"]) != truncation_expected(bool(d["eos"]), t_out, int(d["cap"])):
            eos_bad.append(rid)
        prof_set.add((d.get("device"), d.get("dtype")))
        hid_strs = {json.dumps(t["input"], separators=(",", ":")) for t in ev_cases[row["case_id"]]["confirmation_tests"]}
        pub_strs = {json.dumps(t["input"], separators=(",", ":")) for t in ev_cases[row["case_id"]]["public_tests"]}
        for h_in in hid_strs - pub_strs:
            if h_in in d.get("prompt_text", ""):
                leak_bad.append(rid)
                break
        if rid not in evals or evals[rid].get("failure_reason") not in FAILURE_REASONS:
            eval_bad.append(rid)

    add("G02", "Contabilidade de tokens T = T_in + T_out e |ids|", not tok_bad, f"erros={len(tok_bad)}")
    add("G03", "Regra EOS/truncamento = analysis_core.truncation_expected", not eos_bad, f"erros={len(eos_bad)}")
    add("G04", "Perfil único de hardware/dtype (sem mistura GPU/CPU)", len(prof_set) == 1, f"perfis={sorted(prof_set)}")
    add("G05", "Zero vazamento de testes ocultos nos prompts", not leak_bad, f"vazamentos={len(leak_bad)}")
    add("G06", "Avaliação 02C1-eval-1.0.0 completa e taxonomia válida", not eval_bad, f"erros={len(eval_bad)}")

    by_cr: dict[tuple[str, int], set[str]] = {}
    for row in target_plan:
        if row["run_id"] in sub_raws:
            by_cr.setdefault((row["case_id"], row["rep"]), set()).add(row["strategy"])
    exp_cr = len({(r["case_id"], r["rep"]) for r in target_plan})
    pair_ok = len(by_cr) == exp_cr and all(v == set(STRATEGIES) for v in by_cr.values())
    add("G07", "Pareamento completo (cada caso x semente com F0–F3)", pair_ok, f"blocos={sum(v==set(STRATEGIES) for v in by_cr.values())}/{exp_cr}")

    # G08: Nenhuma intenção órfã em attempts/
    orphans = []
    att_dir = cdir / "attempts"
    if att_dir.exists():
        for ap in sorted(att_dir.glob("*.json")):
            ad = jload(ap)
            if ad.get("status") == "started":
                orphans.append(ap.name)
    add("G08", "Sem intenções órfãs em attempts/", not orphans, f"orfas={len(orphans)}")

    return checks, all(c["estado"] == "OK" for c in checks)


def cmd_freeze_v2(_args) -> int:
    suites = ["tests_local.py", "tests/test_step02c1.py", "tests/test_step02c1_v2.py"]
    cmd = [sys.executable, "-m", "pytest", "-q", *suites]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    log_path = PROT / "pytest_02C1_v2.log"
    log_path.write_text(res.stdout + "\n" + res.stderr, encoding="utf-8")
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr)
        raise SystemExit(f"pytest falhou com código {res.returncode}; congelamento v2 abortado.")
    summary_line = [ln.strip() for ln in res.stdout.splitlines() if "passed" in ln][-1]
    gen = generation_material_v2(GEN_FILE)
    full_plan = build_plan_v2(gen)
    pilot_n = sum(1 for r in full_plan if r["pilot"])
    env_p = PROT / "ENVIRONMENT.json"
    frozen = {
        "protocol_version": PROTOCOL_VERSION,
        "evaluator_version": EVALUATOR_VERSION,
        "extractor_version": EXTRACTOR_VERSION,
        "analysis_version": ANALYSIS_VERSION,
        "stage": "02C.1",
        "supersedes_frozen": "protocol/FROZEN_02C1_v2.json (preservado — emenda técnica D72: local_only=True)",
        "frozen_utc": utc(),
        "status": "CONGELADO_AGUARDANDO_GATE_HUMANO",
        "source_hashes": frozen_hashes_v2(),
        "docs": {
            "decisions/02C.md": sha(DECISIONS / "02C.md"),
            "decisions/ESCOPO_V2.md": sha(DECISIONS / "ESCOPO_V2.md"),
            "MORSM_AI_ERRATA_02C_v1_0.md": sha(ROOT / "MORSM_AI_ERRATA_02C_v1_0.md"),
            "MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md": sha(ROOT / "MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md"),
            "MORSM_AI_REFERENCIAL_MATEMATICO_v2_0_ADENDO_ESCOPO.md": sha(ROOT / "MORSM_AI_REFERENCIAL_MATEMATICO_v2_0_ADENDO_ESCOPO.md"),
            "MATRIZ_RASTREABILIDADE_V2.csv": sha(ROOT / "MATRIZ_RASTREABILIDADE_V2.csv"),
            "CLAUDE.md": sha(ROOT / "CLAUDE.md"),
            "tests/test_step02c1_v2.py": sha(ROOT / "tests/test_step02c1_v2.py"),
        },
        "pytest": {
            "exit_code": res.returncode,
            "summary": summary_line,
            "log": "protocol/pytest_02C1_v2.log",
            "suites": suites,
        },
        "design": {
            "J_cases": len(gen),
            "families": 12,
            "cases_per_family": 6,
            "strategies": STRATEGIES,
            "primary_objective": "superioridade_funcional_F2_vs_F0",
            "primary_contrast": "F2-F0",
            "reps": REPS,
            "plan_size": len(full_plan),
            "pilot_size": pilot_n,
            "max_retries_total": math.ceil(len(full_plan) * MAX_RETRY_FRACTION),
            "smoke_calls": 2,
            "temperature": TEMP,
            "top_p": TOP_P,
            "top_k": TOP_K,
            "cap": CAP,
            "order_seed": ORDER_SEED,
        },
        "environment_sha256": sha(env_p) if env_p.exists() else None,
        "human_gate_required_before_inference": "decisions/02C1.md",
    }
    FROZEN_FILE.write_text(json.dumps(frozen, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("FROZEN_02C1_V2 OK:", sha(FROZEN_FILE), "|", summary_line)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Executor completo e governança do Passo 02-C.1 v2")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("freeze")
    sp = sub.add_parser("smoke")
    sp.add_argument("smoke_dir")
    sp.add_argument("--device", default="cuda")
    gp = sub.add_parser("generate")
    gp.add_argument("base_run_dir")
    gp.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    gp.add_argument("--pilot", action="store_true")
    ep = sub.add_parser("evaluate")
    ep.add_argument("campaign_dir")
    gtp = sub.add_parser("gate")
    gtp.add_argument("campaign_dir")
    gtp.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    if args.cmd == "freeze":
        return cmd_freeze_v2(args)
    if args.cmd == "smoke":
        print(json.dumps(run_smoke_02c1(Path(args.smoke_dir), device=args.device), indent=2))
        return 0
    if args.cmd == "generate":
        print(json.dumps(execute_with_fallback(Path(args.base_run_dir), device=args.device, pilot_only=args.pilot), indent=2))
        return 0
    if args.cmd == "evaluate":
        print(json.dumps(evaluate_folder_v2(Path(args.campaign_dir)), indent=2))
        return 0
    if args.cmd == "gate":
        checks, ok = run_operational_gate_v2(Path(args.campaign_dir), pilot_only=args.pilot)
        print(json.dumps({"ok": ok, "checks": checks}, indent=2, ensure_ascii=False))
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
