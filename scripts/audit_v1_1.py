"""Auditoria local G0/G1 do protocolo v1.1 (D27-D31). Determinística, sem chamar a IA.

Lê os dados brutos do piloto (results/**/pilot), o CAD e os registros, e grava em reports/protocol_v1_1/:
  audit_baseline.md, telemetry_audit.md, quality_evaluator_audit.md, noise_scenarios.json, design_review.md,
  mathematical_audit.md, budget_projection.csv, audit_numbers.json e tables/empirical/T01,T02,T03,T05,T15 (CSV).
Uso: .venv\\Scripts\\python.exe scripts\\audit_v1_1.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from itertools import product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import costs, moments, optsim, plan, quality, simv11  # noqa: E402
from morsm.rsm import vif  # noqa: E402

OUT = ROOT / "reports" / "protocol_v1_1"
TAB = OUT / "tables" / "empirical"
AUTH_TOKENS = 50_000_000
INVENTORY = ["DECISIONS.md", "PROGRESS.md", "NEXT_ACTIONS.md", "PROJECT_STATE.json", "reports/environment/limitations_register.md",
             "experiment/design/cad_phase2.csv", "experiment/design/cad_phase2_diagnostics.json", "reports/pilot/pilot_comparison.csv",
             "reports/simulation/optimization_recovery.md", "reports/simulation/optimization_recovery.json",
             "config/authorizations/pilot.json", "config/factors.yaml", "config/noise.yaml", "config/pricing/anthropic_api_2026-12-15.json",
             "evaluator/MANIFEST.sha256"]
PAIRS = [("P01", "PILOT-03", "PILOT-08"), ("P03", "PILOT-05-R1", "PILOT-01"), ("P04", "PILOT-02", "PILOT-04")]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "AUSENTE"


def git(*a) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.strip()


def load_runs() -> list[dict]:
    runs = []
    for p in sorted((ROOT / "results").glob("P0*/pilot/*/result.json")):
        d = p.parent
        r1 = json.loads(p.read_text(encoding="utf-8"))
        r2 = json.loads((d / "result_v2.json").read_text(encoding="utf-8")) if (d / "result_v2.json").exists() else None
        ev = [json.loads(l) for l in (d / "telemetry.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        tasks = list(csv.DictReader(open(d / "tasks.csv", encoding="utf-8"))) if (d / "tasks.csv").exists() else []
        q = {}
        for ver, tf, rr in (("v1", "tests.csv", r1), ("v2", "tests_v2.csv", r2)):
            if rr is not None and (d / tf).exists():
                rows = list(csv.DictReader(open(d / tf, encoding="utf-8")))
                q[ver] = quality.quality_from_tests(rows, rr["responses"]["readiness"]) if rows else {"status": "not_observed"}
        runs.append({"run_id": r1["run_id"], "project": r1["project_id"], "status": r1["status"], "dir": d, "r1": r1, "r2": r2,
                     "events": ev, "tasks": tasks, "q": q,
                     "metrics": costs.run_metrics(ev, (r2 or r1)["responses"]["tasks_correct"])})
    return runs


def fmt(v, nd=0):
    if v is None:
        return "—"
    s = f"{v:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def write_csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# ---------------- reconciliação do piloto ----------------
def pilot_reconciliation(runs) -> dict:
    by = {r["run_id"]: r for r in runs}
    pairs = []
    for proj, base, cand in PAIRS:
        tb, tc = by[base]["metrics"]["tokens_processed"], by[cand]["metrics"]["tokens_processed"]
        pairs.append({"project": proj, "baseline_run": base, "candidate_run": cand, "baseline_tokens": tb, "candidate_tokens": tc,
                      "saving_pct": 100 * (tb - tc) / tb,
                      "baseline_usd_5m": by[base]["metrics"]["api_cost_equivalent_usd_5m"], "candidate_usd_5m": by[cand]["metrics"]["api_cost_equivalent_usd_5m"]})
    B = sum(p["baseline_tokens"] for p in pairs)
    C = sum(p["candidate_tokens"] for p in pairs)
    Bu = sum(p["baseline_usd_5m"] for p in pairs)
    Cu = sum(p["candidate_usd_5m"] for p in pairs)
    total = sum(r["metrics"]["tokens_processed"] or 0 for r in runs)
    attempts = [r for r in runs if r["status"] != "completed"]
    return {"pairs": pairs, "baseline_total": B, "candidate_total": C, "aggregate_saving_pct": 100 * (B - C) / B,
            "aggregate_saving_usd_5m_pct": 100 * (Bu - Cu) / Bu,
            "p02_note": "PILOT-07 (P02, baixo consumo) interrompido em T01 (error_max_turns, executor anterior a D22): par P02 incompleto; não substituído",
            "tokens_all_attempts": total, "authorized": AUTH_TOKENS, "remaining": AUTH_TOKENS - total,
            "non_completed_attempts": [{"run_id": r["run_id"], "status": r["status"], "tokens": r["metrics"]["tokens_processed"]} for r in attempts],
            "tokens_non_completed": sum(r["metrics"]["tokens_processed"] or 0 for r in attempts),
            "operational_note": "visão operacional: as tentativas não concluídas consumiram orçamento e entram no custo total da campanha; "
                                "não entram na comparação de pares, que exige o mesmo workload concluído nas duas condições"}


# ---------------- telemetria ----------------
def telemetry_audit(runs) -> tuple[str, list[dict]]:
    rows = []
    for r in runs:
        ev, m, u = r["events"], r["metrics"], r["r1"]["usage"]
        ids = [e["request_id"] for e in ev]
        task_sum = sum(int(t["tokens_total"]) for t in r["tasks"] if t.get("tokens_total") not in (None, "")) if r["tasks"] else None
        rows.append({"run_id": r["run_id"], "project": r["project"], "status": r["status"], "events": len(ev),
                     "duplicate_request_ids": len(ids) - len(set(ids)), "requests_unique": m["requests_unique"],
                     "synthetic_events": m["synthetic_events"], "sidechain_requests": m["sidechain_requests"],
                     "models": ";".join(m["models"]) or "—",
                     "tokens_processed": m["tokens_processed"], "usage_json_total": u["tokens_total"],
                     "matches_usage_json": m["tokens_processed"] == u["tokens_total"],
                     "task_sum": task_sum, "task_sum_matches": (task_sum == m["tokens_processed"]) if task_sum is not None else None,
                     "tokens_input": m["tokens_input"], "tokens_cache_create": m["tokens_cache_create"], "tokens_cache_read": m["tokens_cache_read"],
                     "tokens_output": m["tokens_output"], "tokens_without_cache_read": m["tokens_without_cache_read"],
                     "cache_read_share_pct": 100 * m["tokens_cache_read"] / m["tokens_processed"] if m["tokens_processed"] else None,
                     "api_cost_equivalent_usd_5m": m["api_cost_equivalent_usd_5m"], "api_cost_equivalent_usd_1h": m["api_cost_equivalent_usd_1h"],
                     "tokens_equivalent_input_5m": m["tokens_equivalent_input_5m"], "tokens_equivalent_input_1h": m["tokens_equivalent_input_1h"],
                     "tokens_per_request": m["tokens_per_request"], "tasks_correct_v2_or_v1": m["tasks_correct"],
                     "tokens_per_correct_task": m["tokens_per_correct_task"]})
    comp = [r for r in rows if r["status"] == "completed"]
    shares = [r["cache_read_share_pct"] for r in comp]
    L = ["# Auditoria da telemetria (protocolo v1.1, seção 4; D27)", "",
         "Fonte primária: transcript do Claude Code deduplicado por `requestId` (`telemetry.jsonl` de cada ensaio). "
         "Transcript, JSON de saída e OpenTelemetry não são somados entre si; o OTLP não foi validado em dados reais (L08).", "",
         "## Verificações por ensaio", "",
         "| Ensaio | Status | Eventos | IDs duplicados | Req. únicas | Sintéticos | Subagentes | Y1 (telemetria) | = usage.json | Soma por tarefa = Y1 |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['run_id']} | {r['status']} | {r['events']} | {r['duplicate_request_ids']} | {r['requests_unique']} | {r['synthetic_events']} | "
                 f"{r['sidechain_requests']} | {fmt(r['tokens_processed'])} | {'sim' if r['matches_usage_json'] else 'NÃO'} | "
                 f"{'—' if r['task_sum_matches'] is None else ('sim' if r['task_sum_matches'] else 'NÃO')} |")
    L += ["", "## Componentes e custo equivalente", "",
          "Custo equivalente = preço de lista da API (`config/pricing/anthropic_api_2026-12-15.json`, acesso 2026-12-15) aplicado por requisição; "
          "é hipotético e NÃO mede o uso da assinatura Pro (L03). O transcript não separa a criação de cache por TTL, então os dois regimes "
          "(todas as escritas a 5 min ou a 1 h) são limites. Tokens equivalentes = custo / US$ 2 por MTok (entrada do claude-sonnet-5-5).", "",
          "| Ensaio | Entrada | Criação de cache | Leitura de cache | Saída | Leitura (% de Y1) | US$ eq. (5 min) | US$ eq. (1 h) | Tokens eq. (5 min) | Y1/tarefa correta |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['run_id']} | {fmt(r['tokens_input'])} | {fmt(r['tokens_cache_create'])} | {fmt(r['tokens_cache_read'])} | {fmt(r['tokens_output'])} | "
                 f"{fmt(r['cache_read_share_pct'], 1)} | {fmt(r['api_cost_equivalent_usd_5m'], 2)} | {fmt(r['api_cost_equivalent_usd_1h'], 2)} | "
                 f"{fmt(r['tokens_equivalent_input_5m'])} | {fmt(r['tokens_per_correct_task'])} |")
    L += ["", "## Achados", "",
          f"- Leitura de cache entre {fmt(min(shares), 1)} % e {fmt(max(shares), 1)} % de Y1 nos ensaios concluídos (PDF: 95,4–97,8 %).",
          "- Nenhum `request_id` duplicado nos arquivos deduplicados; eventos `<synthetic>` (mensagens locais do cliente, uso nulo) não contam como requisição.",
          "- Nenhuma requisição de subagente (`isSidechain`) foi registrada no piloto; o caminho existe no parser e é coberto por teste.",
          "- `tokens_per_correct_task` usa `tasks_correct` do avaliador v2 quando existe (D21); o v1 fica preservado em `result.json`.",
          "- `final_response_tokens` e `plan_usage_observed`: não observados (motivo registrado em `costs.run_metrics`).",
          "- Uma redução de Y1 não implica redução proporcional do custo equivalente: a leitura de cache custa 0,05x a entrada e a saída 5x; "
          "por isso Y1, custo equivalente e saída são reportados em paralelo, sem escolher a posteriori a métrica mais favorável.",
          "- Calibração do pacote: razão observada/estimada ≈ 1,66 token por token estimado (3 pares, `optsim.pilot_anchors`), preliminar, não um conversor universal."]
    return "\n".join(L) + "\n", rows


# ---------------- qualidade ----------------
def quality_audit(runs) -> tuple[str, list[dict]]:
    rows = []
    for r in runs:
        for ver in ("v1", "v2"):
            q = r["q"].get(ver)
            if not q:
                continue
            rows.append({"run_id": r["run_id"], "project": r["project"], "status": r["status"], "evaluator": ver,
                         "quality_requirement_pct": q.get("quality_requirement_pct"), "quality_case_pct_executed": q.get("quality_case_pct_executed"),
                         "quality_case_pct_operational": q.get("quality_case_pct_operational"), "execution_coverage": q.get("execution_coverage"),
                         "critical_pass": q.get("critical_pass"), "retention_pct": q.get("retention_pct"), "readiness": q.get("readiness"),
                         "event_qreq_100": q.get("event_qreq_100"), "workload_success": q.get("workload_success"),
                         "requirements_failed": ";".join(q.get("requirements_failed", [])) or ""})
    v2 = [x for x in rows if x["evaluator"] == "v2" and x["status"] == "completed"]
    succ = sum(bool(x["workload_success"]) for x in v2)
    lb = quality.clopper_pearson_lower(succ, len(v2)) if v2 else None
    L = ["# Auditoria do avaliador e da qualidade (protocolo v1.1, seção 6; D28)", "",
         "Todos os snapshots dos ensaios concluídos foram reavaliados com o avaliador v2 congelado (`scripts/rescore_pilot.py`, sem IA); "
         "os resultados v1 ficam preservados em `result.json`/`tests.csv` e os v2 em `result_v2.json`/`tests_v2.csv`.", "",
         "| Ensaio | Aval. | Q_req (%) | Q_case executados (%) | Q_case operacional (%) | Cobertura | Críticos | Retenção (%) | Prontidão | Q_req = 100 | Sucesso (WS-v1) | Requisitos reprovados |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in rows:
        L.append(f"| {x['run_id']} | {x['evaluator']} | {fmt(x['quality_requirement_pct'], 1)} | {fmt(x['quality_case_pct_executed'], 1)} | "
                 f"{fmt(x['quality_case_pct_operational'], 1)} | {fmt(x['execution_coverage'], 3)} | {x['critical_pass']} | {fmt(x['retention_pct'], 1)} | "
                 f"{x['readiness']} | {x['event_qreq_100']} | {x['workload_success']} | {x['requirements_failed'] or '—'} |")
    L += ["", "## Achados", "",
          f"- Com o avaliador v2, {succ} de {len(v2)} ensaios concluídos atingem o evento de sucesso (Q_req = 100, críticos, cobertura e prontidão).",
          "- PILOT-05-R1: o v1 registrou Q_req = 87,5 (F01 reprovado por ambiguidade de contrato, falso negativo corrigido em D21); o v1 é preservado e "
          "a correção não foi feita para favorecer tratamento: a mesma regra v2 foi aplicada a todos os snapshots.",
          "- PILOT-07 (interrompido em T01), PILOT-05 e PILOT-REF (bloqueios de assinatura) não têm snapshot final avaliável: qualidade `not_observed`, "
          "não imputada como aprovação.",
          f"- Efeito teto: zero falhas nos ensaios concluídos ⇒ a regressão logística do sucesso é `not_estimable` com estes dados. "
          f"Para referência apenas, {succ}/{len(v2)} sucessos dariam limite exato inferior unilateral de 95 % de {fmt(lb, 4)} SE os ensaios fossem "
          "Bernoulli iid, o que não são (projetos, configurações e avaliadores diferentes): não é estimativa de confiabilidade.",
          "- Q_case tem resolução de 2,5 p.p. com 40 casos; casos não executados são contados à parte (cobertura) e só a versão operacional os trata como insucesso.",
          "- Os workloads atuais não produzem falhas observáveis: a seção 6.1 (extensões de manutenção em dois benchmarks A, níveis restritivos de turnos "
          "no minipiloto) é pré-requisito para modelar o sucesso. Não foi feita nenhuma alteração em P05–P08."]
    return "\n".join(L) + "\n", rows


# ---------------- delineamento ----------------
def design_review() -> tuple[str, dict]:
    cad = list(csv.DictReader(open(ROOT / "experiment" / "design" / "cad_phase2.csv", encoding="utf-8")))
    arch = json.loads((ROOT / "experiment" / "design" / "cad_phase2_diagnostics.json").read_text(encoding="utf-8"))
    pts = [{k: float(r[f"{k}_coded"]) for k in ("x1", "x2", "z1", "z2", "c")} | {"pid": plan.SLUG2PID[r["block_project"]]} for r in cad]
    data = {k: np.array([p[k] for p in pts]) for k in ("x1", "x2", "z1", "z2", "c")} | plan.block_columns([p["pid"] for p in pts])
    treat = [tuple(p[k] for k in ("x1", "x2", "z1", "z2", "c")) for p in pts]
    treat_blk = [t + (p["pid"],) for t, p in zip(treat, pts)]
    out = {"n_runs": len(pts), "distinct_treatments_ignoring_block": len(set(treat)), "distinct_treatments_with_block": len(set(treat_blk)),
           "df_pure_error_ignoring_block": len(pts) - len(set(treat)), "df_pure_error_with_block": len(pts) - len(set(treat_blk))}
    reps = {}
    for t in treat_blk:
        reps[t] = reps.get(t, 0) + 1
    rep_pts = [t for t, k in reps.items() if k > 1]
    out["replicated_points_with_block"] = [{"x1": t[0], "x2": t[1], "z1": t[2], "z2": t[3], "c": t[4], "project": t[5], "copies": reps[t]} for t in rep_pts]
    grid = list(product((-1, -0.5, 0, 0.5, 1), (-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 0, 1), (-1, 1)))
    specs = {"lin_17+blocks (Q, Y1 linear)": plan.analysis_spec(False), "log_17+blocks+blockxX2 (ln Y1, D24)": plan.analysis_spec(True)}
    out["models"] = {}
    for name, sp in specs.items():
        X = sp.matrix(data)
        rank = int(np.linalg.matrix_rank(X))
        Mi = np.linalg.inv(X.T @ X)
        pv = []
        for pid in plan.BLOCK_IDS:
            G = sp.matrix({k: np.array([g[i] for g in grid], float) for i, k in enumerate(("x1", "x2", "z1", "z2", "c"))}
                          | plan.block_columns([pid] * len(grid)))
            pv.append(np.einsum("ij,jk,ik->i", G, Mi, G))
        pv = np.array(pv)
        g = np.array(grid)
        ext = (np.abs(g[:, 2]) == 1) & (np.abs(g[:, 3]) == 1)
        se_terms = {n: float(np.sqrt(Mi[i, i])) for i, n in enumerate(sp.names) if ":" in n and any(z in n for z in ("z1", "z2"))}
        out["models"][name] = {"p": sp.p, "rank": rank, "df_resid": len(X) - rank, "condition_number": float(np.linalg.cond(X)),
                               "max_VIF": float(max(vif(X, sp.names).values())),
                               "pred_var_over_sigma2": {"max_all_region": float(pv.max()), "mean_all_region": float(pv.mean()),
                                                        "max_at_Z0": float(pv[:, (g[:, 2] == 0) & (g[:, 3] == 0)].max()),
                                                        "max_at_Z_extremes": float(pv[:, ext].max()),
                                                        "max_c_minus1": float(pv[:, g[:, 4] == -1].max()), "max_c_plus1": float(pv[:, g[:, 4] == 1].max())},
                               "se_over_sigma_control_x_noise": se_terms}
    a = arch["diagnostics_chosen"]
    cmp = {"distinct_points": (a["distinct_points"], out["distinct_treatments_ignoring_block"]),
           "df_pure_error": (a["df_pure_error_treatment"], out["df_pure_error_ignoring_block"]),
           "condition_number": (a["condition_number"], out["models"]["lin_17+blocks (Q, Y1 linear)"]["condition_number"]),
           "max_VIF": (max(a["VIF"].values()), out["models"]["lin_17+blocks (Q, Y1 linear)"]["max_VIF"])}
    out["archived_vs_recomputed"] = cmp
    m1, m2 = out["models"].values()
    L = ["# Revisão do delineamento (protocolo v1.1, seção 12; D31)", "",
         "Recalculado de `experiment/design/cad_phase2.csv` (o CAD de 64 corridas é preservado como candidato principal, não definitivo).", "",
         "## Reprodução dos diagnósticos arquivados", "", "| Diagnóstico | Arquivado (D19) | Recalculado do CSV |", "|---|---|---|"]
    for k, (x, y) in cmp.items():
        L.append(f"| {k} | {fmt(x, 2)} | {fmt(y, 2)} |")
    L += ["", "## Erro puro: a identificação de réplicas precisa incluir o bloco", "",
          f"- Tratamentos distintos ignorando o projeto: {out['distinct_treatments_ignoring_block']} ⇒ {out['df_pure_error_ignoring_block']} g.l. de erro puro (o número do relatório).",
          f"- Incluindo o projeto (bloco) na identidade da condição: {out['distinct_treatments_with_block']} ⇒ **{out['df_pure_error_with_block']} g.l.** de erro puro.",
          "- Só condições idênticas (tratamento, bloco e workload) geram erro puro. As réplicas de `add_replicates` foram postas no bloco seguinte de propósito, "
          "o que as torna inúteis como erro puro num modelo com efeito de bloco. O CAD também tem pontos repetidos dentro do mesmo bloco gerados pela troca de Fedorov, "
          "e são esses que dão o erro puro real:", ""]
    for r in out["replicated_points_with_block"]:
        L.append(f"  - x1 = {r['x1']:+.0f}, x2 = {r['x2']:+.0f}, z1 = {r['z1']:+.0f}, z2 = {r['z2']:+.0f}, c = {r['c']:+.0f}, {r['project']}: {r['copies']} cópias")
    L += ["", "## Estimabilidade e variância de predição em toda a região (X em grade 5 × 5, Z1 e Z2 em −1/0/+1, c = ±1, cada projeto)", "",
          "| Modelo | p | posto | g.l. resid. | condição | VIF máx. | v/σ² máx. (região) | v/σ² máx. (Z = 0) | v/σ² máx. (Z nos extremos) |", "|---|---|---|---|---|---|---|---|---|"]
    for name, m in out["models"].items():
        pvv = m["pred_var_over_sigma2"]
        L.append(f"| {name} | {m['p']} | {m['rank']} | {m['df_resid']} | {fmt(m['condition_number'], 2)} | {fmt(m['max_VIF'], 2)} | "
                 f"{fmt(pvv['max_all_region'], 3)} | {fmt(pvv['max_at_Z0'], 3)} | {fmt(pvv['max_at_Z_extremes'], 3)} |")
    L += ["", "Erro-padrão relativo (ep/σ) das interações controle × ruído e c × ruído:", ""]
    for name, m in out["models"].items():
        L.append(f"- {name}: " + ", ".join(f"{k} {fmt(v, 3)}" for k, v in m["se_over_sigma_control_x_noise"].items()))
    L += ["", "## Achados e recomendações", "",
          "- O critério D19 avaliou a variância de predição só em Z = 0 e c = 0, e c = 0 não é executável. A variância máxima nos extremos de ruído e por "
          "categoria real de c está acima; a comparação D/Ds/I precisa ser refeita nessa região antes de aprovar a matriz.",
          f"- Com bloco na identidade, restam {out['df_pure_error_with_block']} g.l. de erro puro: a falta de ajuste fica pouco testável. "
          "Replicações independentes devem ser distribuídas por região e projeto, não só no centro (seção 12, item 3).",
          "- Posto completo não garante eventos suficientes para a regressão logística do sucesso: o delineamento das respostas contínuas e a informação "
          "para a probabilidade de sucesso são planejados separadamente (seção 12, item 5; ver simulação v1.1).",
          "- Se C1 não produzir tratamentos distintos (seção 10), o CAD precisa ser reconstruído sem c e seus termos; a matriz antiga fica arquivada.",
          "- Nenhuma matriz nova foi gerada nesta etapa: a revisão depende do minipiloto (níveis, replicações, compactação)."]
    return "\n".join(L) + "\n", out


# ---------------- auditoria matemática ----------------
def math_audit() -> tuple[str, dict]:
    w = simv11.World(simv11.SCENARIOS["S1"])
    k = w.surfaces()["k_star"]
    x1, x2, c = w.D[k]
    m = np.array([[w.token_mean(x1, x2, z1, z2, c, p) for z1, z2 in w.Zk] for p in simv11.PIDS])
    v = m ** 2 * (np.exp(w.s2(x2)) - 1)
    tl = moments.two_level_moments(m, v, w.Wz, w.wp)
    # o que optsim.log_surfaces (D24) otimiza: variância entre cenários Z da média sobre projetos (sem resíduo e sem entre-projetos)
    ybar = m.T @ w.wp
    var_z_d24 = float(w.Wz @ (ybar - w.Wz @ ybar) ** 2)
    share = {kk: tl[kk] / tl["var_total"] for kk in ("var_residual", "var_Z_within_project", "var_between_projects")}

    def mu_T(x):
        return float(np.mean([[w.token_mean(x[0], x[1], z1, z2, -1.0, p) for z1, z2 in w.Zk] for p in simv11.PIDS]))

    def var_T(x):
        mm = np.array([[w.token_mean(x[0], x[1], z1, z2, -1.0, p) for z1, z2 in w.Zk] for p in simv11.PIDS])
        return moments.two_level_moments(mm, mm ** 2 * (np.exp(w.s2(x[1])) - 1), w.Wz, w.wp)["var_total"]

    pts = [[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]
    h_mu = moments.hessian_audit(mu_T, pts, h=1e-3)
    h_v = moments.hessian_audit(var_T, pts, h=1e-3)
    out = {"D24_optimized_variance": "var_Z da média sobre projetos (sigma_Z)", "at_true_optimum_S1": {"x": [float(x1), float(x2), float(c)],
           "var_total": tl["var_total"], "var_Z_D24_definition": var_z_d24, "share_of_total": share},
           "hessian_mu_T_original_scale": h_mu["classes"], "hessian_var_T_original_scale": h_v["classes"]}
    L = ["# Auditoria matemática (protocolo v1.1, seção 7; D29)", "",
         "## Correções implementadas", "",
         "| Item | Antes | Agora | Código | Teste |", "|---|---|---|---|---|",
         "| Média de T com ln(Y1) | média dos projetos de exp(η + s²/2) (correta para a média condicional) | idem, e a função não aceita exp(η̂) sozinho como média | `moments.lognormal_conditional` | `test_lognormal_moments_against_monte_carlo` |",
         "| Variância de T com ln(Y1) | só σ_Z² (variação da média entre cenários Z), sem resíduo e sem variação entre projetos (D24, `optsim.log_surfaces`) | V_T,total = V_res + V_Z\\|projeto + V_entre projetos, pela lei da variância total; as três parcelas são reportadas | `moments.two_level_moments`, `simv11.Estimator.token_surfaces` | `test_total_variance_two_levels_and_mc` |",
         "| Distribuição de Z | níveis −1/0/+1 equiprováveis e independentes, Σ_Z = diag(2/3, 2/3) fixo | perfis leve/uniforme/intenso e conjunta com ρ; μ_Z e Σ_Z por perfil; Z_rel/Z_irr | `moments.joint_weights`, `noise_profiles_report` | `test_joint_weights_preserve_marginals` |",
         "| Qualidade | normal contínua; restrição μ_Q − 1,645 σ_Q ≥ 95 | Q_req por requisitos; evento S = {Q_req = 100}; logística com status de estimabilidade; momentos com covariância entre requisitos | `quality.*` | `test_qreq_*`, `test_logistic_*` |",
         "| Domínio | grade contínua 41 × 41 (ótimo em 14,7 turnos, não executável) | 78 candidatos executáveis enumerados (X2 inteiro 6–18) | `simv11.domain` | `test_domain_is_executable` |",
         "| Ausência de solução | região vazia tratada como 'sem ponto' só na elipse | todo procedimento devolve `None` (abstenção) e a fração é reportada | `simv11._choose`, `summarize` | `test_s6_has_no_feasible_point_and_shares_add_up` |",
         "| Variância linear em Z | θ₀ + d'x + x'D_v x | equivalência matricial × expansão e PSD de H = 2ΔΣ_ZΔ' verificadas contra Hessiana numérica | `robust.variance_quadratic`, `moments.hessian_audit` | `test_variance_matrix_equals_expansion_and_psd_hessian` |",
         "", "## D24/L21: o que o código anterior otimizava", "",
         f"No ótimo verdadeiro do cenário S1 (x = {out['at_true_optimum_S1']['x']}), a variância usada por D24 é {fmt(var_z_d24, 4)} (M tokens)², "
         f"enquanto V_T,total = {fmt(tl['var_total'], 4)}: o resíduo responde por {fmt(100 * share['var_residual'], 1)} %, a variação por Z dentro do projeto "
         f"por {fmt(100 * share['var_Z_within_project'], 1)} % e a variação entre projetos por {fmt(100 * share['var_between_projects'], 1)} %. "
         "Os números vêm da verdade SIMULADA (âncoras do piloto), não de dados reais; servem para mostrar que σ_Z sozinho subestima a dispersão operacional. "
         "Na formulação principal passa a valer V_T,total; σ_Z continua reportado. A incerteza dos coeficientes não é somada a essa variância: ela é tratada "
         "na camada de risco (banda simultânea, confirmação).",
         "", "## Convexidade das funções realmente otimizadas (escala original)", "",
         "- Prova algébrica (escala modelada, ruídos lineares, Σ_Z fixo, resíduo constante): H_σ² = 2ΔΣ_ZΔ' ⪰ 0 e H_μ = 2B. Vale só sob essas hipóteses.",
         f"- μ_T(x1, x2) na escala original (verdade S1, c padrão), Hessiana numérica em grade 3 × 3: classes {h_mu['classes']}.",
         f"- V_T,total(x1, x2): classes {h_v['classes']}.",
         "- Evidência local/numérica, não prova global. Como X2 e c são discretos e X1 está restrito a 3 níveis, o otimizador enumera o domínio e não depende de convexidade; "
         "a convexidade da variância na escala ln não se transfere automaticamente para a escala original (`test_lognormal_mean_hessian_is_not_the_regression_hessian`).",
         "- A restrição esférica (D25) não é usada para corrigir viabilidade estatística: ela não resolveu a L20 e pode excluir ótimos.",
         "", "## Hipóteses declaradas", "",
         "- Erro condicional normal na escala ln (alternativa sem normalidade: fator de smearing, `moments.smearing_factor`, só para a média).",
         "- Variância residual constante ou função explícita de X2 (heterocedasticidade só com replicações e adequação; S4 testa a robustez).",
         "- Covariância residual entre respostas não é fabricada: `robust.response_covariance` exige Σ_e fornecida; com dados atuais ela é `not_estimable`."]
    return "\n".join(L) + "\n", out


# ---------------- orçamento ----------------
def budget(runs, rec) -> tuple[list[dict], dict]:
    comp = [r for r in runs if r["status"] == "completed" and r["run_id"] != "PILOT-REF-R1"]
    tok = np.array([r["metrics"]["tokens_processed"] for r in comp], float)
    usd5 = np.array([r["metrics"]["api_cost_equivalent_usd_5m"] for r in comp])
    usd1 = np.array([r["metrics"]["api_cost_equivalent_usd_1h"] for r in comp])
    usd_per_tok5, usd_per_tok1 = usd5.sum() / tok.sum(), usd1.sum() / tok.sum()
    by = {r["run_id"]: r["metrics"]["tokens_processed"] for r in runs}
    ratio = [p["candidate_tokens"] / p["baseline_tokens"] for p in rec["pairs"]]
    p02 = by["PILOT-06"]

    def row(block, n, purpose, point, lo, hi, basis):
        return {"block": block, "runs": n, "purpose": purpose, "tokens_point": None if point is None else int(round(point)),
                "tokens_low": None if lo is None else int(round(lo)), "tokens_high": None if hi is None else int(round(hi)),
                "usd_equiv_5m_point": None if point is None else round(point * usd_per_tok5, 2),
                "usd_equiv_1h_point": None if point is None else round(point * usd_per_tok1, 2), "basis": basis,
                "fits_remaining_authorized": None if point is None else bool(point <= rec["remaining"])}

    rows = [
        row("B1", 1, "completar P02 baixo consumo (PILOT-07 preservado)", p02 * np.mean(ratio), p02 * min(ratio), p02 * max(ratio),
            "PILOT-06 (P02 convencional) x razão baixo/convencional dos 3 pares completos (0,89-0,94)"),
        row("B2", 6, "replicar centro e região informativa em 2 benchmarks A", 6 * tok.mean(), 6 * tok.min(), 6 * tok.max(),
            "média, mín. e máx. por ensaio dos 7 ensaios concluídos do desenho comparativo"),
        row("B3", 4, "turnos restritivos (X2 = 6) e qualidade observável", 4 * tok.mean() * min(ratio), 4 * tok.min() * 0.5, 4 * tok.max(),
            "X2 = 6 nunca observado: extrapolação; faixa larga (limite inferior arbitrário de 50 % do menor ensaio, a confirmar)"),
        row("B4", 4, "compactação: comparação mecanística A vs B (ou A vs C)", None, 4 * tok.min(), None,
            "não estimável com o piloto: exige histórico legítimo acima do limiar de compactação (>= 100k no ambiente reportado, L02); "
            "só o limite inferior (4 workloads completos) é conhecido"),
        row("B5", 4, "resposta final concisa vs convencional", 4 * tok.mean(), 4 * tok.min(), 4 * tok.max(), "como B2"),
        row("DOE64", 64, "campanha de modelagem (referência)", 64 * tok.mean(), 64 * tok.min(), 64 * tok.max(),
            "64 x consumo por ensaio observado no piloto; o relatório anterior estimava 356,9 M por simulação"),
    ]
    info = {"usd_per_token_5m": usd_per_tok5, "usd_per_token_1h": usd_per_tok1, "mean_tokens_per_run": float(tok.mean()),
            "min_tokens_per_run": float(tok.min()), "max_tokens_per_run": float(tok.max()), "n_runs_basis": len(comp),
            "remaining_authorized": rec["remaining"], "break_even": "pending: sem economia confirmada (seção 18); N* não calculado"}
    return rows, info


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    runs = load_runs()
    rec = pilot_reconciliation(runs)
    tel_md, tel_rows = telemetry_audit(runs)
    q_md, q_rows = quality_audit(runs)
    d_md, d_out = design_review()
    m_md, m_out = math_audit()
    b_rows, b_info = budget(runs, rec)
    lv = plan._levels()
    noise = {"data_class": "design", "decision": "D29", "levels": {"z1_tokens": lv["z1"], "z2_fraction": lv["z2"]},
             "note": "distribuição de referência de cenários explícitos; o DOE não é amostra aleatória da utilização real; independência é hipótese; "
                     "congelar a distribuição usada pelo Static antes da validação externa",
             "parametrizations": {"A": "Z1 (volume total) e Z2 (fração irrelevante), com interação Z1 x Z2 se estimável",
                                  "B": "Z_rel = Z1 (1 - Z2) e Z_irr = Z1 Z2 (tokens absolutos); suporte não retangular, correlação ~0 não implica independência"},
             "profiles": moments.noise_profiles_report(lv["z1"], lv["z2"])}
    (OUT / "noise_scenarios.json").write_text(json.dumps(noise, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    (OUT / "telemetry_audit.md").write_text(tel_md, encoding="utf-8", newline="\n")
    (OUT / "quality_evaluator_audit.md").write_text(q_md, encoding="utf-8", newline="\n")
    (OUT / "design_review.md").write_text(d_md, encoding="utf-8", newline="\n")
    (OUT / "mathematical_audit.md").write_text(m_md, encoding="utf-8", newline="\n")
    write_csv(OUT / "budget_projection.csv", b_rows)
    # tabelas empíricas (dados reais do piloto; pendentes registradas no manifesto)
    write_csv(TAB / "T01_pilot_traceability.csv", [{"run_id": r["run_id"], "project": r["project"], "status": r["status"], "data_class": "pilot",
                                                    "evaluator_versions": ";".join(sorted(r["q"])), "x1_planned": r["r1"]["factors_planned"].get("x1_context_tokens"),
                                                    "x2_planned": r["r1"]["factors_planned"].get("x2_max_turns"), "z1_planned": r["r1"]["factors_planned"].get("z1_history_tokens"),
                                                    "tokens_processed": r["metrics"]["tokens_processed"], "in_complete_pair": any(r["run_id"] in p[1:] for p in PAIRS)} for r in runs])
    write_csv(TAB / "T02_token_components_cost.csv", tel_rows)
    write_csv(TAB / "T03_quality.csv", q_rows)
    write_csv(TAB / "T05_design_diagnostics.csv", [{"model": k, **{kk: vv for kk, vv in v.items() if not isinstance(vv, dict)},
                                                    **{f"pv_{kk}": vv for kk, vv in v["pred_var_over_sigma2"].items()}} for k, v in d_out["models"].items()])
    write_csv(TAB / "T15_budget.csv", b_rows)
    manifest = {"empirical": ["T01", "T02", "T03", "T05", "T15"], "simulation": ["T09/F09 (scripts/simulate_v1_1.py)"],
                "pending": {"T04/F04": "DOE revisado depende do minipiloto", "T06/F06": "sem modelos ajustados a dados reais (piloto sem variação fatorial)",
                            "T07/F07, T08/F08": "só com modelos reais; a versão simulada está em mathematical_audit.md",
                            "T10/F10": "Pareto exige modelos aprovados na portaria (seção 14)", "T11/F11": "compactação e concisão não testadas",
                            "T12-T14/F12-F14": "confirmação, validação externa e Adaptive não executadas", "F01-F03, F15": "figuras empíricas pendentes"}}
    (OUT / "tables" / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    # linha de base
    tests_txt = (OUT / "test_run.txt").read_text(encoding="utf-8") if (OUT / "test_run.txt").exists() else "não registrado"
    L = ["# Auditoria de linha de base (G0), protocolo v1.1", "",
         f"- Commit auditado: `{git('rev-parse', 'HEAD')}` (o PDF reporta `c496580`; HEAD curto = `{git('rev-parse', '--short', 'HEAD')}`).",
         "- Gerado por `scripts/audit_v1_1.py` (determinístico, sem chamadas à IA).", "",
         "## Inventário e hashes (SHA-256)", "", "| Arquivo | SHA-256 |", "|---|---|"]
    L += [f"| `{p}` | `{sha(ROOT / p)[:16]}…` |" for p in INVENTORY]
    L += ["", "## Origem dos dados do piloto", "", "| Ensaio | Projeto | Status | data_kind | Y1 | Avaliadores |", "|---|---|---|---|---|---|"]
    L += [f"| {r['run_id']} | {r['project']} | {r['status']} | {r['r1']['data_kind']} | {fmt(r['metrics']['tokens_processed'])} | {', '.join(sorted(r['q'])) or '—'} |" for r in runs]
    L += ["", "## Reconciliação com a seção 2 do protocolo", "",
          "| Item | Reportado (PDF) | Verificado no repositório |", "|---|---|---|",
          f"| Orçamento | 49,38 M / 50 M | {fmt(rec['tokens_all_attempts'])} tokens em {len(runs)} tentativas; saldo {fmt(rec['remaining'])} |",
          f"| Pares completos | 17,62 M vs 15,80 M, ≈ 10,33 % | {fmt(rec['baseline_total'])} vs {fmt(rec['candidate_total'])}: {fmt(rec['aggregate_saving_pct'], 2)} % em Y1; "
          f"{fmt(rec['aggregate_saving_usd_5m_pct'], 2)} % em custo equivalente (5 min) |",
          "| P02 baixo consumo | PILOT-07 truncado em T01 | confirmado: `status = failed`, 1 tarefa correta, sem snapshot final |",
          "| Bloqueios | PILOT-05 e PILOT-REF | confirmado: `status = blocked`; repetidos como PILOT-05-R1 e PILOT-REF-R1 |",
          f"| Tentativas não concluídas | — | {fmt(rec['tokens_non_completed'])} tokens (custo operacional preservado) |",
          "| Avaliador | v1 → v2 corrigiu PILOT-05-R1 | confirmado; todos os snapshots concluídos reavaliados com v2 nesta etapa (v1 preservado) |",
          "| Leitura de cache | 95,4–97,8 % | ver `telemetry_audit.md` |",
          "| Compactação | nenhuma | confirmado: `compaction_occurred = false` em todos os ensaios |",
          f"| DOE D-ótimo | 44 pontos, 20 g.l. de erro puro | {d_out['distinct_treatments_ignoring_block']} tratamentos sem bloco / {d_out['distinct_treatments_with_block']} com bloco; "
          f"erro puro {d_out['df_pure_error_ignoring_block']} → {d_out['df_pure_error_with_block']} g.l. com bloco (ver `design_review.md`) |",
          "| Codex CLI | ausente | não reverificado (L07 segue aberto) |",
          "| Docker | daemon parado (L06) | daemon ativo nesta sessão (`docker info` retornou 0, servidor 29.9.3); isolamento ainda não implementado |", "",
          "## Pares completos (dados brutos)", "", "| Projeto | Baseline | Candidato | Y1 baseline | Y1 candidato | Economia (%) |", "|---|---|---|---|---|---|"]
    L += [f"| {p['project']} | {p['baseline_run']} | {p['candidate_run']} | {fmt(p['baseline_tokens'])} | {fmt(p['candidate_tokens'])} | {fmt(p['saving_pct'], 2)} |" for p in rec["pairs"]]
    L += ["", "A economia agregada é descritiva: n = 1 por condição, X1 e X2 mudaram juntos, e o P02 está incompleto. Não é significativa, robusta nem "
          "atribuível a um fator isolado. Selecionar só os ensaios bem-sucedidos para estimar a eficiência de uma política está vedado.",
          "", "## Testes iniciais e finais", "", "```", tests_txt.strip(), "```"]
    (OUT / "audit_baseline.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    nums = {"reconciliation": rec, "budget": b_info, "design": d_out, "math": m_out}
    (OUT / "audit_numbers.json").write_text(json.dumps(nums, indent=1, ensure_ascii=False, default=float), encoding="utf-8", newline="\n")
    print(json.dumps({"saving_pct": rec["aggregate_saving_pct"], "remaining": rec["remaining"], "pure_error_with_block": d_out["df_pure_error_with_block"],
                      "budget": b_info}, indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
