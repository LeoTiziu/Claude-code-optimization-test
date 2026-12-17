"""Analisador estatístico revisado do Passo 02-C.1 v2 (`02C1-analysis-1.1.0`, sem LLM).

Preserva integralmente `step02c1_report.py` (v1).
Alinhamento com MORSM-AI v2 (§5.2 e §4.3):
- Objetivo primário: SUPERIORIDADE FUNCIONAL de F2 versus F0 (`ΔS_funcional > 0`), avaliada por
  contraste pareado por caso (J = 72), bootstrap percentílico por caso (B = 2000, seed 20261222)
  e teste pareado de inversão de sinais (10.000 permutações), com controle de Holm nos 5 contrastes.
- Desfechos secundários: F1/F3, S_contrato, S_estrito, S_extraivel, não inferioridade secundária
  (δ_NI = -5 p.p., sem declarar equivalência pela ausência de significância), regressões (condicional +
  pior caso; B0 = NA por construção), T_in (aritmético, sem p-valor), T_out (estocástico), CPS_reparo
  (razão de somas com IC95% bootstrap, ND se ΣS=0; meta -10% apenas referência prospectiva, não gate).
- Proxies descritivos determinísticos de redundância (Fase 1, estritamente exploratórios):
  `out_trigram_repeat_ratio`, `out_prose_char_ratio`, `fb_overhead_ratio` — gravados em tabela
  separada, sem alterar o objetivo primário e sem constituir RI_validada.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import step02c1_report as v1rep
from step02c1_eval import extract_controlled_v1

ANALYSIS_VERSION = "02C1-analysis-1.1.0"
BOOT_B = 2000
BOOT_SEED = 20261222
NI_MARGIN_SECONDARY = -0.05
CPS_REFERENCE_TARGET = -0.10
PRIMARY_PAIR = ("F2", "F0")
ALL_PAIRS = [("F2", "F0"), ("F1", "F0"), ("F3", "F0"), ("F3", "F2"), ("F1", "F3")]


def compute_lexical_trigram_repeat_ratio(text: str) -> float:
    """Proxy descritivo determinístico: fração de 3-gramas lexicais repetidos (0 se < 3 palavras)."""
    toks = re.findall(r"[A-Za-z0-9_]+", text.lower())
    if len(toks) < 3:
        return 0.0
    grams = [tuple(toks[i : i + 3]) for i in range(len(toks) - 2)]
    return float((len(grams) - len(set(grams))) / len(grams))


def compute_redundancy_proxies(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula proxies descritivos determinísticos (Fase 1 — estritamente exploratórios, não RI_validada)."""
    per_row = []
    for _, r in df.iterrows():
        resp = str(r.get("response", ""))
        eos = str(r.get("eos", "True")).lower() == "true"
        ext = extract_controlled_v1(resp, eos=eos)
        tri = compute_lexical_trigram_repeat_ratio(resp)
        if ext["extractable"] and len(resp.strip()) > 0:
            code_len = len(ext["code"])
            prose_ratio = max(0.0, (len(resp.strip()) - code_len) / len(resp.strip()))
        else:
            prose_ratio = np.nan
        f0_in = float(r.get("f0_prompt_tokens", r["T_in"]))
        t_in = float(r["T_in"])
        fb_ov = (t_in - f0_in) / f0_in if f0_in > 0 else np.nan
        per_row.append(
            {
                "strategy": r["strategy"],
                "out_trigram_repeat_ratio": tri,
                "out_prose_char_ratio": prose_ratio,
                "fb_overhead_ratio": fb_ov,
            }
        )
    pdf = pd.DataFrame(per_row)
    summary = []
    for strat in ("F0", "F1", "F2", "F3"):
        g = pdf[pdf["strategy"] == strat]
        if g.empty:
            continue
        prose_valid = g["out_prose_char_ratio"].dropna()
        summary.append(
            {
                "strategy": strat,
                "n": len(g),
                "out_trigram_repeat_media": float(g["out_trigram_repeat_ratio"].mean()),
                "out_prose_char_ratio_media": float(prose_valid.mean()) if len(prose_valid) else None,
                "n_extraiveis_prose": int(len(prose_valid)),
                "fb_overhead_ratio_media": float(g["fb_overhead_ratio"].mean()),
                "classe_epistemica": "proxy_descritivo_exploratorio_NAO_RI_validada",
            }
        )
    return pd.DataFrame(summary)


def analyze_campaign_v2(campaign_dir: Path, boot_b: int = BOOT_B, seed: int = BOOT_SEED) -> dict[str, Any]:
    cdir = Path(campaign_dir)
    adir = cdir / "analysis"
    adir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(cdir / "records.csv", keep_default_na=False)

    arm_df = v1rep.summarize_by_arm(df)
    cont_df, _ = v1rep.compute_paired_contrasts(df, boot_b=boot_b, seed=seed)
    fail_df = v1rep.failure_composition(df)
    prox_df = compute_redundancy_proxies(df)

    # Decisão primária revisada (MORSM-AI v2): SUPERIORIDADE FUNCIONAL de F2 vs F0
    s_prim = cont_df[(cont_df["contraste"] == "F2-F0") & (cont_df["metrica"] == "S_funcional")].iloc[0]
    cps_sec = cont_df[(cont_df["contraste"] == "F2-F0") & (cont_df["metrica"] == "CPS_reparo_relativo")].iloc[0]

    lo_s = None if pd.isna(s_prim["ic95_inf"]) else float(s_prim["ic95_inf"])
    hi_s = None if pd.isna(s_prim["ic95_sup"]) else float(s_prim["ic95_sup"])
    p_s = None if pd.isna(s_prim["p_pareado"]) else float(s_prim["p_pareado"])
    p_holm_s = None if pd.isna(s_prim["p_holm_5"]) else float(s_prim["p_holm_5"])

    sup_pass = bool(lo_s is not None and lo_s > 0.0 and p_s is not None and p_s < 0.05)
    inf_fail = bool(hi_s is not None and hi_s < 0.0)
    ni_sec_pass = bool(lo_s is not None and lo_s > NI_MARGIN_SECONDARY)

    if sup_pass:
        verdict = "SUPERIORIDADE_FUNCIONAL_DETECTADA_F2_VS_F0"
    elif inf_fail:
        verdict = "INFERIORIDADE_FUNCIONAL_F2_VS_F0"
    else:
        verdict = "INCONCLUSIVO_EM_SUPERIORIDADE_FUNCIONAL"

    decision_v2 = {
        "analysis_version": ANALYSIS_VERSION,
        "objetivo_primario": "superioridade_funcional_F2_vs_F0 (delta_S_funcional > 0)",
        "contraste_primario": "F2-F0",
        "J_casos": int(s_prim["J_casos"]),
        "delta_S_funcional": float(s_prim["delta"]),
        "ic95_S_funcional": [lo_s, hi_s],
        "p_pareado_S_funcional": p_s,
        "p_holm_5_S_funcional": p_holm_s,
        "superioridade_funcional_atendida": sup_pass,
        "veredito_primario": verdict,
        "analises_secundarias": {
            "nao_inferioridade_m5pp_secundaria": ni_sec_pass,
            "nota_NI": "Análise secundária; ausência de rejeição não prova equivalência.",
            "delta_CPS_reparo_relativo": None if pd.isna(cps_sec["delta"]) else float(cps_sec["delta"]),
            "ic95_CPS_reparo_relativo": [
                None if pd.isna(cps_sec["ic95_inf"]) else float(cps_sec["ic95_inf"]),
                None if pd.isna(cps_sec["ic95_sup"]) else float(cps_sec["ic95_sup"]),
            ],
            "meta_CPS_10pct_papel": "Referência econômica prospectiva (não gate confirmatório do 02-C.1).",
        },
    }

    arm_df.to_csv(adir / "sumario_braco.csv", index=False)
    cont_df.to_csv(adir / "contrastes_pareados.csv", index=False)
    fail_df.to_csv(adir / "composicao_falhas.csv", index=False)
    prox_df.to_csv(adir / "redundancia_proxies_exploratorios.csv", index=False)
    (adir / "decisao_primaria_v2.json").write_text(json.dumps(decision_v2, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "analysis_version": ANALYSIS_VERSION,
        "n_records": len(df),
        "primary_decision": decision_v2,
        "outputs": [
            "analysis/sumario_braco.csv",
            "analysis/contrastes_pareados.csv",
            "analysis/composicao_falhas.csv",
            "analysis/redundancia_proxies_exploratorios.csv",
            "analysis/decisao_primaria_v2.json",
        ],
    }
