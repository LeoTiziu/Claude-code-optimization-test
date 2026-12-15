"""Geração do plano experimental (FASE 10): piloto e arranjo combinado da Fase 2.

Saídas em experiment/design/: matriz codificada e em unidades naturais (CSV),
ordem aleatorizada por bloco, diagnósticos e comparação de critérios (JSON).
Nada aqui executa ensaios.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import yaml

from . import design
from .terms import combined_array

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiment" / "design"
PROJECTS_A = ["stockmanager", "schedulemanager", "dataanalyzer", "routeoptimizer"]
XS, ZS, C = ["x1", "x2"], ["z1", "z2"], "c"
SLUG2PID = {"stockmanager": "P01", "schedulemanager": "P02", "dataanalyzer": "P03", "routeoptimizer": "P04"}
BLOCK_IDS = [SLUG2PID[s] for s in PROJECTS_A]       # efeitos de bloco fixos, soma zero: o último = -(soma dos demais)
Y1_TRANSFORM = "log"                                 # D24: Y1 (tokens) modelado em ln; efeitos multiplicativos (L21)


def block_columns(pids) -> dict[str, np.ndarray]:
    """Colunas de bloco em soma zero (k-1), nomeadas blk<projeto>."""
    pids = list(pids)
    return {f"blk{b}": np.array([1.0 if p == b else (-1.0 if p == BLOCK_IDS[-1] else 0.0) for p in pids]) for b in BLOCK_IDS[:-1]}


def analysis_spec(block_x2: bool = False) -> "ModelSpec":
    """Modelo de análise do arranjo combinado: 17 coeficientes + 3 de bloco [+ 3 de bloco x X2 (D24, só para Y1)].
    Bloco x X2: o efeito de X2 escala com o número de requisições de cada projeto (L21)."""
    blk = [f"blk{b}" for b in BLOCK_IDS[:-1]]
    return combined_array(XS, ZS, c=C, extra=[(b,) for b in blk] + ([("x2", b) for b in blk] if block_x2 else []))


# níveis com que o piloto foi planejado e executado (níveis provisórios de 2026-12-14); registro histórico
PILOT_LEVELS = {"x1_low": 2000, "x2_center": 12, "z1_center": 25000, "z2_center": 0.25}


def _levels() -> dict:
    f = yaml.safe_load((ROOT / "config" / "factors.yaml").read_text(encoding="utf-8"))
    n = yaml.safe_load((ROOT / "config" / "noise.yaml").read_text(encoding="utf-8"))
    q = f["quantitative"]
    z = n["campaign"]
    return {
        "x1": [q["X1"]["levels"][k] for k in ("low", "center", "high")],
        "x2": [q["X2"]["levels"][k] for k in ("low", "center", "high")],
        "z1": [z["Z1"]["levels"][k] for k in ("-1", "0", "+1")],
        "z2": [z["Z2"]["levels"][k] for k in ("-1", "0", "+1")],
        "c": f["categorical"]["C1"]["campaign_levels"],
    }


def decode(row: dict, lv: dict) -> dict:
    idx = {-1: 0, 0: 1, 1: 2}
    out = {k: lv[k][idx[int(round(row[k]))]] for k in ("x1", "x2", "z1", "z2")}
    out["c"] = lv["c"][0] if row["c"] < 0 else lv["c"][1]
    return out


def make_cad(n_main: int = 56, n_rep: int = 8, seed: int = 20261214, n_starts: int = 8) -> dict:
    spec = combined_array(XS, ZS, c=C)
    cand = {"x1": [-1, 0, 1], "x2": [-1, 0, 1], "z1": [-1, 0, 1], "z2": [-1, 0, 1], "c": [-1, 1]}
    per = n_main // len(PROJECTS_A)
    blocks = [p for p in PROJECTS_A for _ in range(per)]
    interest = [t for t in spec.terms if len(t) == 2 and t[0] != t[1] and any(v in ZS for v in t)]
    omitted = [("z1", "z1"), ("z2", "z2"), ("z1", "z2"), ("x1", "x2", "z1")]
    results = {}
    for kind in ("D", "Ds", "I"):
        d = design.optimal_design(spec, cand, blocks, kind=kind, interest_terms=interest if kind == "Ds" else (),
                                  n_starts=n_starts, max_iter=30, seed=seed)
        pts, blk, rep_idx = design.add_replicates(d["points"], d["blocks"], n_rep, seed=seed)
        diag = design.diagnostics(spec, d["names"], pts, blk, omitted=omitted)
        results[kind] = {"design": d, "points": pts, "blocks": blk, "replicated_from": rep_idx, "diag": diag}
    # Regra pré-especificada (D19, substitui D09): só são aceitáveis delineamentos de posto completo cuja variância de predição
    # máxima na grade de X (Z=0, c=0) é <= 2x a menor entre os candidatos; entre os aceitáveis, vence o maior critério Ds
    # (interações controle x ruído, seção 17). Evita um delineamento que estima bem Delta mas prevê mal o centro da região.
    interest_idx = [spec.terms.index(t) for t in [tuple(x.split(":")) for x in [":".join(t) for t in interest]]]
    grid = [[a, b, 0, 0, 0] for a in (-1, -0.5, 0, 0.5, 1) for b in (-1, -0.5, 0, 0.5, 1)]
    for k, v in results.items():
        X = design.model_matrix(spec, list(cand), v["points"], v["blocks"])
        Minv = np.linalg.inv(X.T @ X) if v["diag"]["full_rank"] else None
        pvs = [float(np.concatenate([spec.matrix(np.array([g]), list(cand))[0], np.zeros(X.shape[1] - spec.p)]) @ Minv @
                     np.concatenate([spec.matrix(np.array([g]), list(cand))[0], np.zeros(X.shape[1] - spec.p)])) * len(X) for g in grid] if Minv is not None else [np.inf]
        v["diag"]["pv_grid_max"], v["diag"]["pv_grid_mean"] = float(max(pvs)), float(np.mean(pvs))
        v["diag"]["pv_center"] = float(pvs[12]) if Minv is not None else None
        v["diag"]["ds_value"] = float(design.criterion(X, "Ds", interest_idx)) if Minv is not None else None
    best_pv = min(v["diag"]["pv_grid_max"] for v in results.values())
    ok_c = [k for k, v in results.items() if v["diag"]["full_rank"] and v["diag"]["pv_grid_max"] <= 2 * best_pv]
    chosen = max(ok_c, key=lambda k: results[k]["diag"]["ds_value"])
    return {"spec": spec, "names": results[chosen]["design"]["names"], "chosen": chosen, "results": results,
            "seed": seed, "interest_terms": [":".join(t) for t in interest]}


def write_cad(cad: dict) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    lv = _levels()
    r = cad["results"][cad["chosen"]]
    names, pts, blk = cad["names"], r["points"], r["blocks"]
    order = design.randomize(len(pts), blk, seed=cad["seed"])
    n_orig = len(pts) - len(r["replicated_from"])
    rows = []
    for run, i in enumerate(order, 1):
        coded = dict(zip(names, pts[i].tolist()))
        rows.append({"run_order": run, "design_index": i, "block_project": blk[i],
                     "replicate_of": r["replicated_from"][i - n_orig] if i >= n_orig else "",
                     **{f"{k}_coded": v for k, v in coded.items()},
                     **{f"{k}_natural": v for k, v in decode(coded, lv).items()}})
    with open(OUT / "cad_phase2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    comp = {k: {kk: v["diag"][kk] for kk in ("n_runs", "n_params", "rank", "df_resid", "distinct_points",
                                               "df_pure_error_treatment", "condition_number", "D_efficiency",
                                               "prediction_variance_at_design", "pv_grid_max", "pv_grid_mean", "pv_center", "ds_value")}
            | {"max_VIF": max(v["diag"]["VIF"].values()), "alias_max_abs": v["diag"].get("alias", {}).get("max_abs")}
            for k, v in cad["results"].items()}
    d = {k: pts[:, j] for j, k in enumerate(names)} | block_columns([SLUG2PID[b] for b in blk])
    sp = analysis_spec(block_x2=True)
    Xa = sp.matrix(d)
    from .rsm import vif
    y1_model = {"transform": Y1_TRANSFORM, "decision": "D24", "terms": sp.names, "n_params": sp.p,
                "rank": int(np.linalg.matrix_rank(Xa)), "df_resid": int(len(Xa) - np.linalg.matrix_rank(Xa)),
                "condition_number": float(np.linalg.cond(Xa)), "max_VIF": float(max(vif(Xa, sp.names).values())),
                "note": "estimabilidade do modelo de Y1 (ln, blocos e bloco x X2) no CAD já escolhido; o delineamento não muda"}
    report = {"status": "PLANNED (not executed)", "data_class": "design", "seed": cad["seed"], "analysis_model_Y1": y1_model,
              "model_terms": cad["spec"].names, "n_coefficients_without_blocks": cad["spec"].p,
              "block_effects": "fixos, soma zero (3 colunas para 4 projetos)",
              "chosen_criterion": cad["chosen"], "interest_terms_Ds": cad["interest_terms"],
              "selection_rule": "D19: variância de predição máxima na grade de X <= 2x a menor entre candidatos; vence o maior Ds",
              "criteria_comparison": comp, "diagnostics_chosen": r["diag"], "levels": lv,
              "caveats": ["Níveis provisórios: recalibrar após o piloto.",
                          "C1 'early_structured' exige autocompact >= 100k (L02); com Z1 <= 45k a compactação pode não ocorrer em nenhum braço.",
                          "Isolamento real (Docker/usuário dedicado) é pré-requisito da execução (L06)."]}
    (OUT / "cad_phase2_diagnostics.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, default=float),
                                                     encoding="utf-8", newline="\n")
    return report


def pilot_plan() -> list[dict]:
    """8 ensaios: 2 por projeto do grupo A; convencional (M0) x candidata de baixo consumo; ruído no centro.
    Ordem aleatória fixada por semente. Não é evidência confirmatória."""
    rng = np.random.default_rng(20261214)
    lv = PILOT_LEVELS   # níveis do piloto já executado: congelados, não seguem a recalibração dos YAML (D23)
    conv = {"config": "M0_conventional", "x1_tokens": None, "x2_max_turns": None, "c1_policy": "default",
            "note": "Claude Code padrão: sem contexto adicional e sem limite de turnos"}
    low = {"config": "candidate_low", "x1_tokens": lv["x1_low"], "x2_max_turns": lv["x2_center"], "c1_policy": "default",
           "note": "X1 baixo, X2 central; compactação padrão (early_structured inviável sem contexto longo, L02)"}
    trials = []
    for p in PROJECTS_A:
        for cfg in rng.permutation([conv, low]).tolist():
            trials.append({"slug": p, **cfg, "z1_tokens": lv["z1_center"], "z2_pct": lv["z2_center"] * 100})
    order = rng.permutation(len(trials))
    out = [{"run_id": f"PILOT-{k + 1:02d}", "execution_order": k + 1, **trials[i]} for k, i in enumerate(order)]
    # sonda de referência (L05/L13): sem pacote de contexto, para medir o contexto-base da 1a requisição
    out.append({"run_id": "PILOT-REF", "execution_order": len(out) + 1, "slug": "dataanalyzer", "config": "reference_no_pack",
                "x1_tokens": None, "x2_max_turns": None, "c1_policy": "default", "z1_tokens": None, "z2_pct": None,
                "note": "sem CLAUDE.md de pacote; mede o contexto-base (prompt do sistema, ferramentas, configuração global)"})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pilot_plan.json").write_text(json.dumps({"status": "PLANNED (not executed)", "data_class": "pilot", "trials": out}, indent=2,
                                                    ensure_ascii=False), encoding="utf-8", newline="\n")
    return out