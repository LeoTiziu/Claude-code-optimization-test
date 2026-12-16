"""Passo 02-C.1 — Validação prospectiva de normalização segura e feedback compacto (`02C1-local-1.0.0`).

Comandos:
  materials   valida/deriva os materiais fisicamente separados de data/corpus_02C1.json
  freeze      executa pytest (sem LLM) e grava protocol/FROZEN_02C1.json com todos os hashes
  smoke       EXIGE decisions/02C1.md (gate humano aprovado) — NÃO é dado científico
  generate    EXIGE decisions/02C1.md — lê SOMENTE data/corpus_02C1_generation.json; GPU preferencial
              com fallback explícito para CPU em processo novo e pasta separada (02C1_cpu)
  evaluate    CPU, sem torch — lê SOMENTE data/corpus_02C1_evaluation.json e raw/*.json
  gate        verifica integridade operacional (--pilot ou campanha completa)

Nenhum código candidato é executado no host (AST restrita via step02c1_eval.py).
Nenhuma inferência de LLM é disparada sem autorização humana registrada em decisions/02C1.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from analysis_core import truncation_expected
from step02c1_eval import EVALUATOR_VERSION, EXTRACTOR_VERSION, FAILURE_REASONS, evaluate_attempt_02c1

PROTOCOL_VERSION = "02C1-local-1.0.0"
ANALYSIS_VERSION = "02C1-analysis-1.0.0"

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PROT = ROOT / "protocol"
DECISIONS = ROOT / "decisions"

SRC_FILE = DATA / "corpus_02C1.json"
GEN_FILE = DATA / "corpus_02C1_generation.json"
EVAL_FILE = DATA / "corpus_02C1_evaluation.json"
DEV_FILE = DATA / "corpus_02C1_dev.json"
FROZEN_FILE = PROT / "FROZEN_02C1.json"
AUTH_FILE = DECISIONS / "02C1.md"

STRATEGIES = ["F0", "F1", "F2", "F3"]
REPS = 3
CAP = 128
TEMP = 0.3
TOP_P = 1.0
TOP_K = 0
ORDER_SEED = 20261221
DIAG_SEP = "\nPublic test diagnostic:\n"

FROZEN_FILES = [
    "build_corpus_02c1.py",
    "step02c1_eval.py",
    "step02c1.py",
    "step02c1_report.py",
    "step02c1_power.py",
    "evaluators.py",
    "analysis_core.py",
    "engine.py",
    "PROTOCOL_02C1.md",
    "data/corpus_02C1.json",
    "data/corpus_02C1_generation.json",
    "data/corpus_02C1_evaluation.json",
    "data/corpus_02C1_dev.json",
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
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    data = json.dumps(v, ensure_ascii=False, allow_nan=False, indent=1)
    for i in range(10):
        try:
            tmp.write_text(data, encoding="utf-8")
            os.replace(tmp, p)
            return
        except PermissionError:
            if i == 9:
                raise
            time.sleep(0.2 * (2 ** min(i, 4)))


def seed_of(case_id: str, rep: int) -> int:
    return int(hashlib.sha256((f"20261221|{case_id}|{rep}").encode("utf-8")).hexdigest()[:8], 16)


def generation_material(path: Path = GEN_FILE) -> dict[str, dict]:
    """Lê exclusivamente o material de geração e bloqueia se houver qualquer campo de teste oculto."""
    g = jload(path)
    allowed_keys = {"case_id", "family", "split", "difficulty", "defect_type", "source", "requirement", "initial", "public"}
    out = {}
    for c in g:
        if set(c.keys()) != allowed_keys or set(c["public"].keys()) != {"details"}:
            raise ValueError(f"Material de geração inválido ou contaminado em {c.get('case_id')}")
        if "confirmation" in c or "confirmation_tests" in c or "hidden" in json.dumps(c).lower():
            raise ValueError(f"Possível vazamento de teste oculto no material de geração: {c.get('case_id')}")
        out[c["case_id"]] = c
    return out


def feedback_02c1(case: dict, strategy: str) -> str:
    """Mantém exatamente a semântica congelada F0–F3 do 02-C (F2 e F3 carregam campos idênticos)."""
    if strategy == "F0":
        return ""
    details = case["public"]["details"]
    passed = sum(1 for d in details if d["passed"])
    total = len(details)
    if strategy == "F1":
        payload = {"passed": passed, "total": total, "tests": details}
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    first_fail = next((d for d in details if not d["passed"]), None)
    if first_fail is None:
        raise ValueError(f"Caso {case['case_id']} sem falha pública no diagnóstico")
    if strategy == "F2":
        obs = f"actual={first_fail['actual']}" if "actual" in first_fail else f"error={first_fail['error']}"
        return (
            f"passed={passed}/{total}; first_failure: "
            f"input={json.dumps(first_fail['input'], separators=(',', ':'))}, "
            f"expected={json.dumps(first_fail['expected'], separators=(',', ':'))}, "
            f"{obs}, passed=false"
        )
    if strategy == "F3":
        payload = {
            "passed": passed,
            "total": total,
            "first_failure": {
                "input": first_fail["input"],
                "expected": first_fail["expected"],
                **({"actual": first_fail["actual"]} if "actual" in first_fail else {"error": first_fail["error"]}),
                "passed": False,
            },
        }
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    raise KeyError(f"Estratégia desconhecida: {strategy}")


def repair_prompt_02c1(case: dict, strategy: str) -> tuple[str, str]:
    """Prompt comum idêntico entre braços; apenas o bloco de diagnóstico varia."""
    base = (
        f"Task: {case['requirement']}\n"
        f"Return only the corrected Python function `def solve(xs):` with a single `return` statement.\n"
        f"Initial buggy implementation:\n{case['initial']}"
    )
    diag = feedback_02c1(case, strategy)
    if strategy == "F0":
        return base, ""
    return f"{base}{DIAG_SEP}{diag}", diag


def build_plan(gen: dict[str, dict], reps: int = REPS) -> list[dict]:
    """Plano pareado e aleatorizado com semente congelada (piloto R0 separado do bloco R1..R{reps-1})."""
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
                        "phase": "repair_02c1",
                        "rep": rep,
                        "seed": seed_of(c["case_id"], rep),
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


def require_human_authorization(frozen_sha: str | None = None) -> None:
    """Gate programático estrito: impede qualquer smoke/inferência sem decisions/02C1.md."""
    if not AUTH_FILE.exists():
        raise RuntimeError(
            "BLOQUEADO (STOP): autorização humana `decisions/02C1.md` ausente. "
            "Nenhuma inferência de LLM ou smoke com modelo é permitida antes de aprovação do Gate 02-C.1."
        )
    txt = AUTH_FILE.read_text(encoding="utf-8")
    low = txt.lower()
    if "autoriz" not in low or "02-c.1" not in low and "02c1" not in low:
        raise RuntimeError("BLOQUEADO: `decisions/02C1.md` não contém declaração explícita de autorização do 02-C.1.")
    if frozen_sha and frozen_sha not in txt:
        raise RuntimeError(f"BLOQUEADO: `decisions/02C1.md` não referencia o SHA-256 congelado atual `{frozen_sha}`.")


def frozen_hashes() -> dict[str, str]:
    return {p: sha(ROOT / p) for p in FROZEN_FILES}


def check_frozen() -> dict:
    if not FROZEN_FILE.exists():
        raise RuntimeError("Protocolo 02-C.1 não congelado: executar `step02c1.py freeze`.")
    fz = jload(FROZEN_FILE)
    cur = frozen_hashes()
    diff = sorted(k for k in set(cur) | set(fz["source_hashes"]) if cur.get(k) != fz["source_hashes"].get(k))
    if diff:
        raise RuntimeError(f"Código/dados diferem de FROZEN_02C1.json: {diff}")
    if fz["pytest"]["exit_code"] != 0:
        raise RuntimeError("Congelamento 02-C.1 com testes falhando.")
    return fz


def evaluate_folder(campaign_dir: Path, eval_file: Path = EVAL_FILE) -> dict:
    """Avalia `raw/*.json` em processo separado sem torch e grava `eval/*.json` + `records.csv`."""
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
        ev_payload = {"run_id": d["run_id"], "case_id": cid, "eval_seconds": ev_sec, **ev}
        atomic(ev_dir / rf.name, ev_payload)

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
                "feedback_tokens_standalone": d.get("feedback_tokens_standalone", 0),
                "marginal_input_tokens": d.get("marginal_input_tokens", 0),
                "gen_seconds": d.get("gen_seconds", 0.0),
                "eval_seconds": ev_sec,
                "eos": bool(d["eos"]),
                "truncated": bool(d["truncated"]),
                "stop_reason": d.get("stop_reason", ""),
                "H_raw_first": d.get("H_raw_first", ""),
                "H_policy_first": d.get("H_policy_first", ""),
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


def run_operational_gate(campaign_dir: Path, pilot_only: bool = False, gen_file: Path = GEN_FILE, eval_file: Path = EVAL_FILE) -> tuple[list[dict], bool]:
    """Verifica integridade operacional da campanha 02-C.1 (P01–P16, sem exigir ganho do feedback)."""
    cdir = Path(campaign_dir)
    gen = generation_material(gen_file)
    ev_cases = {c["case_id"]: c for c in jload(eval_file)}
    full_plan = build_plan(gen)
    target_plan = [r for r in full_plan if r["pilot"]] if pilot_only else full_plan
    expected_ids = {r["run_id"] for r in target_plan}

    raw_files = sorted((cdir / "raw").glob("*.json"))
    raws = {jload(p)["run_id"]: jload(p) for p in raw_files}
    evals = {jload(p)["run_id"]: jload(p) for p in sorted((cdir / "eval").glob("*.json"))}

    checks = []

    def add(cid: str, desc: str, ok: bool, detail: str):
        checks.append({"id": cid, "condicao": desc, "estado": "OK" if ok else "FALHA", "detalhe": detail})

    found_ids = set(raws.keys())
    if pilot_only:
        sub_raws = {k: v for k, v in raws.items() if k in expected_ids}
    else:
        sub_raws = raws

    add("G01", "Cardinalidade e unicidade de run_id", set(sub_raws.keys()) == expected_ids, f"esperado={len(expected_ids)} encontrado={len(sub_raws)}")

    tok_bad = []
    eos_bad = []
    prof_set = set()
    leak_bad = []
    eval_bad = []

    for row in target_plan:
        rid = row["run_id"]
        d = sub_raws.get(rid)
        if not d:
            continue
        t_in, t_out, t_tot = d["prompt_tokens"], d["output_tokens"], d["total_tokens"]
        if t_in != len(d["input_ids"]) or t_out != len(d["output_ids"]) or t_tot != t_in + t_out:
            tok_bad.append(rid)
        exp_trunc = truncation_expected(bool(d["eos"]), t_out, int(d["cap"]))
        if bool(d["truncated"]) != exp_trunc:
            eos_bad.append(rid)
        prof_set.add((d.get("device"), d.get("dtype")))
        # Checar ausência de entradas ocultas no prompt
        hid_strs = {json.dumps(t["input"], separators=(",", ":")) for t in ev_cases[row["case_id"]]["confirmation_tests"]}
        pub_strs = {json.dumps(t["input"], separators=(",", ":")) for t in ev_cases[row["case_id"]]["public_tests"]}
        for h_in in hid_strs - pub_strs:
            if h_in in d.get("prompt_text", ""):
                leak_bad.append(rid)
                break
        if rid not in evals or evals[rid].get("failure_reason") not in FAILURE_REASONS:
            eval_bad.append(rid)

    add("G02", "Contabilidade de tokens T = T_in + T_out e |ids|", not tok_bad, f"erros={len(tok_bad)}")
    add("G03", "Regra de EOS e truncamento = analysis_core.truncation_expected", not eos_bad, f"erros={len(eos_bad)}")
    add("G04", "Perfil único de hardware/dtype (sem mistura GPU/CPU)", len(prof_set) == 1, f"perfis={sorted(prof_set)}")
    add("G05", "Zero vazamento de testes ocultos nos prompts", not leak_bad, f"vazamentos={len(leak_bad)}")
    add("G06", "Avaliação 02C1-eval-1.0.0 completa e taxonomia válida", not eval_bad, f"erros={len(eval_bad)}")

    # Pareamento completo caso x rep com 4 braços
    pair_ok = True
    by_cr = {}
    for row in target_plan:
        if row["run_id"] in sub_raws:
            by_cr.setdefault((row["case_id"], row["rep"]), set()).add(row["strategy"])
    expected_cr = len({(r["case_id"], r["rep"]) for r in target_plan})
    pair_ok = len(by_cr) == expected_cr and all(v == set(STRATEGIES) for v in by_cr.values())
    add("G07", "Pareamento completo (cada caso x semente com F0–F3)", pair_ok, f"blocos_completos={sum(v==set(STRATEGIES) for v in by_cr.values())}/{expected_cr}")

    all_ok = all(c["estado"] == "OK" for c in checks)
    return checks, all_ok


def cmd_freeze(_args) -> int:
    """Executa suítes sem LLM e grava protocol/FROZEN_02C1.json."""
    suites = ["tests_local.py", "tests/test_step02c1.py"]
    cmd = [sys.executable, "-m", "pytest", "-q", *suites]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    log_path = PROT / "pytest_02C1.log"
    log_path.write_text(res.stdout + "\n" + res.stderr, encoding="utf-8")
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr)
        raise SystemExit(f"pytest falhou com código {res.returncode}; congelamento abortado.")
    summary_line = [ln.strip() for ln in res.stdout.splitlines() if "passed" in ln][-1]
    gen = generation_material(GEN_FILE)
    full_plan = build_plan(gen)
    pilot_n = sum(1 for r in full_plan if r["pilot"])
    env_p = PROT / "ENVIRONMENT.json"
    frozen = {
        "protocol_version": PROTOCOL_VERSION,
        "evaluator_version": EVALUATOR_VERSION,
        "extractor_version": EXTRACTOR_VERSION,
        "analysis_version": ANALYSIS_VERSION,
        "stage": "02C.1",
        "frozen_utc": utc(),
        "status": "CONGELADO_AGUARDANDO_GATE_HUMANO",
        "source_hashes": frozen_hashes(),
        "docs": {
            "decisions/02C.md": sha(DECISIONS / "02C.md"),
            "MORSM_AI_ERRATA_02C_v1_0.md": sha(ROOT / "MORSM_AI_ERRATA_02C_v1_0.md"),
            "MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md": sha(ROOT / "MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md"),
            "MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C_rev1.md": sha(ROOT / "MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C_rev1.md"),
            "CLAUDE.md": sha(ROOT / "CLAUDE.md"),
            "tests/test_step02c1.py": sha(ROOT / "tests/test_step02c1.py"),
        },
        "pytest": {
            "exit_code": res.returncode,
            "summary": summary_line,
            "log": "protocol/pytest_02C1.log",
            "suites": suites,
        },
        "design": {
            "J_cases": len(gen),
            "families": 8,
            "cases_per_family": 6,
            "strategies": STRATEGIES,
            "primary_contrast": "F2-F0",
            "reps": REPS,
            "plan_size": len(full_plan),
            "pilot_size": pilot_n,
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
    print("FROZEN_02C1 OK:", sha(FROZEN_FILE), "|", summary_line)
    return 0


def cmd_generate_or_smoke(_args) -> int:
    fz = check_frozen()
    require_human_authorization(frozen_sha=sha(FROZEN_FILE))
    raise SystemExit("Execução de inferência só deve ser invocada explicitamente após aprovação registrada em decisions/02C1.md.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Executor e governança do Passo 02-C.1")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("freeze")
    sub.add_parser("smoke")
    sub.add_parser("generate")
    evp = sub.add_parser("evaluate")
    evp.add_argument("campaign_dir")
    gp = sub.add_parser("gate")
    gp.add_argument("campaign_dir")
    gp.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    if args.cmd == "freeze":
        return cmd_freeze(args)
    if args.cmd in ("smoke", "generate"):
        return cmd_generate_or_smoke(args)
    if args.cmd == "evaluate":
        print(json.dumps(evaluate_folder(Path(args.campaign_dir)), indent=2))
        return 0
    if args.cmd == "gate":
        checks, ok = run_operational_gate(Path(args.campaign_dir), pilot_only=args.pilot)
        print(json.dumps({"ok": ok, "checks": checks}, indent=2, ensure_ascii=False))
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
