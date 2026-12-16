"""Analisador estatístico pré-registrado do Passo 02-C.1 (`02C1-analysis-1.0.0`, sem LLM).

Implementa rigorosamente o plano estatístico do PROTOCOL_02C1.md:
- Separação simultânea: S_contrato, S_estrito, S_extraivel, S_funcional, S_funcional_entre_extraiveis.
- CPS_reparo calculado EXCLUSIVAMENTE como razão de somas (ΣT / ΣS_funcional); ND se ΣS_funcional = 0.
- Decomposição explícita T = T_in (determinístico, sem teste inferencial) + T_out (estocástico).
- Contrastes pareados por caso (unidade = caso, J = 48):
    * Contraste primário pré-especificado: F2 − F0
    * Contrastes secundários: F1 − F0, F3 − F0, F3 − F2, F1 − F3
- Bootstrap pareado por caso (B = 2000, semente 20261221) preservando braços e sementes do caso.
- Ajuste de Holm aplicado somente sobre a família pré-especificada de contrastes (nunca sobre ΔT_in).
- Regra explícita de objetivo composto (não inferioridade ΔS_funcional > -5 p.p. ∧ redução de CPS_reparo ≥ 10%
  com IC95%_sup(ΔCPS%) < 0%), com estado INCONCLUSIVO explícito.
- B0 tratado como NA para regressão funcional por construção.
- Sem FutureWarning do pandas (resolução de H07 na versão prospectiva).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ANALYSIS_VERSION = "02C1-analysis-1.0.0"
BOOT_B = 2000
BOOT_SEED = 20261221
NI_MARGIN_S = -0.05
CPS_REDUCTION_TARGET = -0.10
PRIMARY_PAIR = ("F2", "F0")
ALL_PAIRS = [("F2", "F0"), ("F1", "F0"), ("F3", "F0"), ("F3", "F2"), ("F1", "F3")]


def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pvals[idx])
        running = max(running, val)
        adj[idx] = running
    return adj


def sign_flip_pvalue(diffs: np.ndarray, n_perm: int = 10000, seed: int = BOOT_SEED) -> float:
    """Teste pareado de inversão de sinais das diferenças por caso (exato se J<=14, Monte Carlo se J>14)."""
    diffs = np.asarray(diffs, dtype=float)
    j = len(diffs)
    obs = abs(float(diffs.mean()))
    if obs <= 1e-15:
        return 1.0
    if j <= 14:
        import itertools
        signs = np.array(list(itertools.product((-1.0, 1.0), repeat=j)))
        means = np.abs((signs * diffs).mean(axis=1))
        return float(np.mean(means >= obs - 1e-12))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(n_perm, j))
    means = np.abs((signs * diffs).mean(axis=1))
    return float((np.sum(means >= obs - 1e-12) + 1) / (n_perm + 1))


def summarize_by_arm(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    # Linha de referência B0 (código inicial sem retentativa — regressão NA por construção)
    n_cases = int(df["case_id"].nunique())
    n_per_arm = int(len(df) // max(1, df["strategy"].nunique()))
    rows.append(
        {
            "strategy": "B0",
            "n": n_per_arm,
            "J_casos": n_cases,
            "S_contrato": 0,
            "taxa_S_contrato": 0.0,
            "S_estrito": 0,
            "taxa_S_estrito": 0.0,
            "S_extraivel": n_per_arm,
            "taxa_S_extraivel": 1.0,
            "S_funcional": 0,
            "taxa_S_funcional": 0.0,
            "taxa_S_funcional_entre_extraiveis": 0.0,
            "T_in_media": 0.0,
            "T_out_media": 0.0,
            "T_media": 0.0,
            "T_soma": 0,
            "CPS_reparo": None,  # ND
            "CPS_reparo_nota": "ND (0 sucessos; baseline sem retentativa)",
            "reg_oc_any": None,
            "reg_oc_den": None,
            "reg_oc_pior_caso": None,
            "reg_nota": "NA por construção (código inicial)",
        }
    )

    for strat in ("F0", "F1", "F2", "F3"):
        g = df[df["strategy"] == strat]
        if g.empty:
            continue
        n = len(g)
        s_cont = int(g["S_contrato"].astype(int).sum())
        s_est = int(g["S_estrito"].astype(int).sum())
        s_ext = int(g["S_extraivel"].astype(int).sum())
        s_func = int(g["S_funcional"].astype(int).sum())
        t_sum = int(g["T"].astype(int).sum())
        cps = (t_sum / s_func) if s_func > 0 else None

        det_mask = g["determined"].astype(str).str.lower() == "true"
        det = g[det_mask]
        und = n - len(det)
        reg_oc_any = int((det["reg_conf_any"].astype(str).str.lower() == "true").sum())
        reg_oc_den = int(len(det))
        reg_oc_wc = (reg_oc_any + und) / n

        rows.append(
            {
                "strategy": strat,
                "n": n,
                "J_casos": int(g["case_id"].nunique()),
                "S_contrato": s_cont,
                "taxa_S_contrato": s_cont / n,
                "S_estrito": s_est,
                "taxa_S_estrito": s_est / n,
                "S_extraivel": s_ext,
                "taxa_S_extraivel": s_ext / n,
                "S_funcional": s_func,
                "taxa_S_funcional": s_func / n,
                "taxa_S_funcional_entre_extraiveis": (s_func / s_ext) if s_ext > 0 else None,
                "T_in_media": float(g["T_in"].astype(float).mean()),
                "T_out_media": float(g["T_out"].astype(float).mean()),
                "T_media": float(g["T"].astype(float).mean()),
                "T_soma": t_sum,
                "CPS_reparo": cps,
                "CPS_reparo_nota": "razão de somas ΣT/ΣS_funcional" if cps is not None else "ND (ΣS_funcional = 0)",
                "reg_oc_any": reg_oc_any,
                "reg_oc_den": reg_oc_den,
                "reg_oc_pior_caso": reg_oc_wc,
                "reg_nota": "condicionado a determinadas; pior caso conta ND/inválidas como regressão",
            }
        )
    return pd.DataFrame(rows)


def compute_paired_contrasts(df: pd.DataFrame, boot_b: int = BOOT_B, seed: int = BOOT_SEED) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Calcula contrastes pareados por caso com separação estrita de T_in (sem teste) vs T_out/S/CPS."""
    cases = sorted(df["case_id"].unique())
    J = len(cases)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, J, size=(boot_b, J))

    metrics_spec = [
        ("S_funcional", True, "primaria"),
        ("S_contrato", True, "secundaria"),
        ("S_extraivel", True, "secundaria"),
        ("T_in", False, "aritmetica_desenho_sem_teste"),
        ("T_out", True, "estocastica_secundaria"),
        ("T", False, "soma_dominada_por_T_in_sem_teste_substantivo"),
    ]

    all_rows = []
    for metric, run_inference, role in metrics_spec:
        piv = df.pivot_table(index="case_id", columns="strategy", values=metric, aggfunc="mean").loc[cases]
        temp_rows = []
        p_raws = []
        for a, b in ALL_PAIRS:
            diffs = (piv[a] - piv[b]).to_numpy(dtype=float)
            delta = float(diffs.mean())
            pos = int(np.sum(diffs > 1e-12))
            neg = int(np.sum(diffs < -1e-12))
            zero = int(J - pos - neg)
            non_zero = pos + neg

            if run_inference:
                bmeans = diffs[idx].mean(axis=1)
                lo, hi = np.percentile(bmeans, [2.5, 97.5])
                p_val = sign_flip_pvalue(diffs, seed=seed)
                p_raws.append(p_val)
                note = "IC degenerado (<= 3 casos não nulos): ler só contagens" if non_zero <= 3 else ""
            else:
                lo, hi, p_val = None, None, None
                note = "Diferença determinada pelo desenho do prompt (sem inferência estocástica)"

            temp_rows.append(
                {
                    "contraste": f"{a}-{b}",
                    "papel_contraste": "primario" if (a, b) == PRIMARY_PAIR else "secundario",
                    "metrica": metric,
                    "papel_metrica": role,
                    "J_casos": J,
                    "delta": delta,
                    "ic95_inf": None if lo is None else float(lo),
                    "ic95_sup": None if hi is None else float(hi),
                    "casos_pos": pos,
                    "casos_neg": neg,
                    "casos_zero": zero,
                    "p_pareado": p_val,
                    "p_holm_5": None,
                    "nota": note,
                }
            )
        if run_inference:
            holms = holm_adjust(p_raws)
            for r, ph in zip(temp_rows, holms):
                r["p_holm_5"] = float(ph)
        all_rows.extend(temp_rows)

    # Contraste de razão de somas CPS_reparo para cada par (bootstrap por caso preservando pareamento)
    piv_t_sum = df.pivot_table(index="case_id", columns="strategy", values="T", aggfunc="sum").loc[cases]
    piv_s_sum = df.pivot_table(index="case_id", columns="strategy", values="S_funcional", aggfunc="sum").loc[cases]

    cps_rows = []
    primary_decision: dict[str, Any] = {}
    for a, b in ALL_PAIRS:
        ta, tb = piv_t_sum[a].to_numpy(dtype=float), piv_t_sum[b].to_numpy(dtype=float)
        sa, sb = piv_s_sum[a].to_numpy(dtype=float), piv_s_sum[b].to_numpy(dtype=float)
        sa_tot, sb_tot = float(sa.sum()), float(sb.sum())
        if sa_tot == 0 or sb_tot == 0:
            obs_diff, obs_rel, lo_rel, hi_rel = None, None, None, None
            note = "ND (soma de sucessos igual a zero em pelo menos um braço)"
        else:
            cps_a = float(ta.sum()) / sa_tot
            cps_b = float(tb.sum()) / sb_tot
            obs_diff = cps_a - cps_b
            obs_rel = (cps_a - cps_b) / cps_b
            bsa = sa[idx].sum(axis=1)
            bsb = sb[idx].sum(axis=1)
            bta = ta[idx].sum(axis=1)
            btb = tb[idx].sum(axis=1)
            valid = (bsa > 0) & (bsb > 0)
            if valid.sum() < boot_b * 0.9:
                lo_rel, hi_rel = None, None
                note = f"IC ND (>10% reamostras bootstrap sem sucessos: {boot_b - int(valid.sum())}/{boot_b})"
            else:
                rel_b = ((bta[valid] / bsa[valid]) - (btb[valid] / bsb[valid])) / (btb[valid] / bsb[valid])
                lo_rel, hi_rel = [float(x) for x in np.percentile(rel_b, [2.5, 97.5])]
                note = "razão de somas pareada por caso (bootstrap percentílico)"

        row = {
            "contraste": f"{a}-{b}",
            "papel_contraste": "primario" if (a, b) == PRIMARY_PAIR else "secundario",
            "metrica": "CPS_reparo_relativo",
            "papel_metrica": "economica_primaria" if (a, b) == PRIMARY_PAIR else "economica_secundaria",
            "J_casos": J,
            "delta": obs_rel,
            "ic95_inf": lo_rel,
            "ic95_sup": hi_rel,
            "casos_pos": None,
            "casos_neg": None,
            "casos_zero": None,
            "p_pareado": None,
            "p_holm_5": None,
            "nota": note,
        }
        cps_rows.append(row)

        if (a, b) == PRIMARY_PAIR:
            s_prim = next(r for r in all_rows if r["contraste"] == "F2-F0" and r["metrica"] == "S_funcional")
            ni_pass = bool(s_prim["ic95_inf"] is not None and s_prim["ic95_inf"] > NI_MARGIN_S)
            cps_pass = bool(obs_rel is not None and hi_rel is not None and obs_rel <= CPS_REDUCTION_TARGET and hi_rel < 0.0)
            cps_worse = bool(obs_rel is not None and lo_rel is not None and lo_rel > 0.0)
            if ni_pass and cps_pass:
                verdict = "APROVADO_EFICIENCIA_COM_NAO_INFERIORIDADE"
            elif (s_prim["ic95_sup"] is not None and s_prim["ic95_sup"] < NI_MARGIN_S) or cps_worse:
                verdict = "REJEITADO_PIOR_QUALIDADE_OU_CUSTO"
            else:
                verdict = "INCONCLUSIVO"
            primary_decision = {
                "contraste_primario": "F2-F0",
                "delta_S_funcional": s_prim["delta"],
                "ic95_S_funcional": [s_prim["ic95_inf"], s_prim["ic95_sup"]],
                "margem_NI_S": NI_MARGIN_S,
                "criterio_NI_atendido": ni_pass,
                "delta_CPS_relativo": obs_rel,
                "delta_CPS_absoluto": obs_diff,
                "ic95_CPS_relativo": [lo_rel, hi_rel],
                "alvo_reducao_CPS": CPS_REDUCTION_TARGET,
                "criterio_CPS_atendido": cps_pass,
                "veredito_primario": verdict,
            }

    all_rows.extend(cps_rows)
    return pd.DataFrame(all_rows), primary_decision


def failure_composition(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["strategy", "failure_reason"], dropna=False)
        .size()
        .reset_index(name="n")
        .sort_values(["strategy", "n"], ascending=[True, False])
        .reset_index(drop=True)
    )


def analyze_campaign(campaign_dir: Path) -> dict[str, Any]:
    """Executa toda a análise pré-registrada sobre `records.csv` e grava CSVs/JSON em `analysis/`."""
    cdir = Path(campaign_dir)
    adir = cdir / "analysis"
    adir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(cdir / "records.csv", keep_default_na=False)

    arm_df = summarize_by_arm(df)
    cont_df, prim_dec = compute_paired_contrasts(df)
    fail_df = failure_composition(df)

    arm_df.to_csv(adir / "sumario_braco.csv", index=False)
    cont_df.to_csv(adir / "contrastes_pareados.csv", index=False)
    fail_df.to_csv(adir / "composicao_falhas.csv", index=False)
    (adir / "decisao_primaria.json").write_text(json.dumps(prim_dec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "analysis_version": ANALYSIS_VERSION,
        "n_records": len(df),
        "primary_decision": prim_dec,
        "outputs": [
            "analysis/sumario_braco.csv",
            "analysis/contrastes_pareados.csv",
            "analysis/composicao_falhas.csv",
            "analysis/decisao_primaria.json",
        ],
    }
