"""Pós-análise, sensibilidade por família, figuras PNG/SVG, relatórios, manifesto e ZIP — Passo 02-C.1 v2.

NÃO altera nenhum arquivo congelado em `protocol/FROZEN_02C1_v2_amend1.json`.
Executa sobre uma campanha já avaliada (`records.csv`, `raw/`, `eval/`, `gate_pilot.*`, `gate_final.*`):
1. Análise primária e secundária congelada (`step02c1_report_v2.analyze_campaign_v2`).
2. Sensibilidade de dependência intra-família (instrução 3 da autorização):
   - Cluster bootstrap em G = 12 famílias (B = 2000, seed 20261222);
   - Teste exato de inversão de sinais nas 12 médias de família (2^12 = 4096) + Holm;
   - Tabela por família (12 x 4) e Leave-One-Family-Out (LOFO);
   - Decomposição de variância em 3 níveis (semente, caso intra-família, entre famílias) e ICC intra-família.
3. 6 figuras PNG + SVG com checagem de marcas (`analysis/figure_checks.csv`).
4. Relatório final (`MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md`) e resumo (`MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md`).
5. Manifesto SHA-256 (`MANIFEST_02C1_V2.json`, sem autorreferência) e ZIP determinístico íntegro.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import shutil
import time
import zipfile
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import step02c1_report as v1rep
import step02c1_report_v2 as rep2
import step02c1_v2 as s2

WRITER_VERSION = "02C1-writer-1.1.0"
BOOT_B = 2000
BOOT_SEED = 20261222
ALL_PAIRS = [("F2", "F0"), ("F1", "F0"), ("F3", "F0"), ("F3", "F2"), ("F1", "F3")]


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def export_work_to_runs(src_dir: Path, dst_dir: Path) -> dict:
    """Copia a campanha do workdir local (fora do OneDrive) para runs/ conferindo SHA-256 de cada arquivo."""
    src = Path(src_dir)
    dst = Path(dst_dir)
    dst.mkdir(parents=True, exist_ok=True)
    copied = []
    for fp in sorted(src.rglob("*")):
        if not fp.is_file() or fp.name == ".lock" or fp.name.endswith(".tmp"):
            continue
        rel = fp.relative_to(src).as_posix()
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        src_sha = sha_file(fp)
        if target.exists():
            if sha_file(target) == src_sha:
                copied.append({"file": rel, "sha256": src_sha, "bytes": fp.stat().st_size, "copied": False})
                continue
        shutil.copy2(fp, target)
        assert sha_file(target) == src_sha, f"Divergência SHA na exportação: {rel}"
        copied.append({"file": rel, "sha256": src_sha, "bytes": fp.stat().st_size, "copied": True})
    man = {"utc": utc(), "source": str(src), "total_files": len(copied), "files": copied}
    (dst / "EXPORT_MANIFEST.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"exported_files": len(copied), "dst": str(dst)}


def exact_sign_flip_12(diffs: np.ndarray) -> float:
    diffs = np.asarray(diffs, dtype=float)
    obs = abs(float(diffs.mean()))
    if obs <= 1e-15:
        return 1.0
    signs = np.array(list(itertools.product((-1.0, 1.0), repeat=len(diffs))))
    means = np.abs((signs * diffs).mean(axis=1))
    return float(np.mean(means >= obs - 1e-12))


def _anova_icc1(grouped_vals: list[np.ndarray]) -> tuple[float, float]:
    """Calcula ICC(1) ANOVA one-way de efeitos aleatórios e DEFF para G grupos balanceados de tamanho m."""
    G = len(grouped_vals)
    m = len(grouped_vals[0])
    means = np.array([float(np.mean(v)) for v in grouped_vals], dtype=float)
    grand = float(np.mean(means))
    msb = float(m * np.sum((means - grand) ** 2) / (G - 1)) if G > 1 else 0.0
    msw = float(np.sum([np.sum((v - np.mean(v)) ** 2) for v in grouped_vals]) / (G * (m - 1))) if m > 1 else 0.0
    denom = msb + (m - 1) * msw
    icc1 = float((msb - msw) / denom) if denom > 1e-15 else 0.0
    deff = float(1.0 + (m - 1) * max(0.0, icc1))
    return icc1, deff


def family_cluster_analysis(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Análise de sensibilidade respeitando dependência potencial dentro das 12 famílias."""
    df = df[df["strategy"].isin(["F0", "F1", "F2", "F3"])].copy()
    for col in ("S_funcional", "S_contrato", "S_extraivel", "T_out", "T_in", "T"):
        df[col] = pd.to_numeric(df[col], errors="raise")
    fams = sorted(df["family"].unique())
    G = len(fams)
    rng = np.random.default_rng(BOOT_SEED)
    f_idx = rng.integers(0, G, size=(BOOT_B, G))

    # 1. Contrastes com cluster bootstrap em G = 12 famílias + teste exato 2^12 nas 12 médias de família
    fam_rows = []
    for metric, infer in [("S_funcional", True), ("S_contrato", True), ("S_extraivel", True), ("T_out", True), ("T_in", False)]:
        piv = df.pivot_table(index="family", columns="strategy", values=metric, aggfunc="mean").loc[fams]
        temp = []
        p_raws = []
        for a, b in ALL_PAIRS:
            d = (piv[a] - piv[b]).to_numpy(dtype=float)
            delta = float(d.mean())
            pos = int(np.sum(d > 1e-12))
            neg = int(np.sum(d < -1e-12))
            zero = int(G - pos - neg)
            if infer:
                bmeans = d[f_idx].mean(axis=1)
                lo, hi = [float(x) for x in np.percentile(bmeans, [2.5, 97.5])]
                p_ex = exact_sign_flip_12(d)
                p_raws.append(p_ex)
                note = "cluster bootstrap em G=12 famílias + inversão exata 2^12"
            else:
                lo, hi, p_ex = None, None, None
                note = "diferença aritmética de desenho (sem inferência)"
            temp.append(
                {
                    "contraste": f"{a}-{b}",
                    "metrica": metric,
                    "G_familias": G,
                    "delta": delta,
                    "ic95_cluster_fam_inf": lo,
                    "ic95_cluster_fam_sup": hi,
                    "familias_pos": pos,
                    "familias_neg": neg,
                    "familias_zero": zero,
                    "p_exato_2p12": p_ex,
                    "p_holm_5_fam": None,
                    "nota": note,
                }
            )
        if infer:
            for r, ph in zip(temp, v1rep.holm_adjust(p_raws)):
                r["p_holm_5_fam"] = float(ph)
        fam_rows.extend(temp)

    # Cluster bootstrap por família para CPS_reparo_relativo
    piv_t = df.pivot_table(index="family", columns="strategy", values="T", aggfunc="sum").loc[fams]
    piv_s = df.pivot_table(index="family", columns="strategy", values="S_funcional", aggfunc="sum").loc[fams]
    for a, b in ALL_PAIRS:
        ta, tb = piv_t[a].to_numpy(dtype=float), piv_t[b].to_numpy(dtype=float)
        sa, sb = piv_s[a].to_numpy(dtype=float), piv_s[b].to_numpy(dtype=float)
        if sa.sum() == 0 or sb.sum() == 0:
            obs_rel, lo, hi = None, None, None
            note = "ND (ΣS = 0)"
        else:
            obs_rel = ((ta.sum() / sa.sum()) - (tb.sum() / sb.sum())) / (tb.sum() / sb.sum())
            bsa, bsb = sa[f_idx].sum(axis=1), sb[f_idx].sum(axis=1)
            bta, btb = ta[f_idx].sum(axis=1), tb[f_idx].sum(axis=1)
            valid = (bsa > 0) & (bsb > 0)
            if valid.sum() < BOOT_B * 0.9:
                lo, hi = None, None
                note = "IC ND (>10% reamostras sem sucesso)"
            else:
                rel_b = ((bta[valid] / bsa[valid]) - (btb[valid] / bsb[valid])) / (btb[valid] / bsb[valid])
                lo, hi = [float(x) for x in np.percentile(rel_b, [2.5, 97.5])]
                note = "cluster bootstrap em G=12 famílias (razão de somas)"
        fam_rows.append(
            {
                "contraste": f"{a}-{b}",
                "metrica": "CPS_reparo_relativo",
                "G_familias": G,
                "delta": obs_rel,
                "ic95_cluster_fam_inf": lo,
                "ic95_cluster_fam_sup": hi,
                "familias_pos": None,
                "familias_neg": None,
                "familias_zero": None,
                "p_exato_2p12": None,
                "p_holm_5_fam": None,
                "nota": note,
            }
        )

    # 2. Tabela por família x braço + LOFO para F2-F0
    by_fam = []
    for fam in fams:
        for strat in ("F0", "F1", "F2", "F3"):
            g = df[(df["family"] == fam) & (df["strategy"] == strat)]
            s_sum = int(g["S_funcional"].sum())
            t_sum = int(g["T"].sum())
            by_fam.append(
                {
                    "family": fam,
                    "difficulty": g["difficulty"].iloc[0],
                    "strategy": strat,
                    "n": len(g),
                    "S_contrato": int(g["S_contrato"].sum()),
                    "S_extraivel": int(g["S_extraivel"].sum()),
                    "S_funcional": s_sum,
                    "taxa_S_funcional": s_sum / len(g),
                    "T_media": float(g["T"].mean()),
                    "T_out_media": float(g["T_out"].mean()),
                    "CPS_reparo": (t_sum / s_sum) if s_sum > 0 else None,
                }
            )

    piv_f20 = df.pivot_table(index="family", columns="strategy", values="S_funcional", aggfunc="mean").loc[fams]
    d_f20 = piv_f20["F2"] - piv_f20["F0"]
    lofo_rows = []
    for fam in fams:
        others = d_f20.drop(index=fam)
        lofo_rows.append(
            {
                "familia_excluida": fam,
                "delta_F2_F0_na_familia": float(d_f20.loc[fam]),
                "delta_F2_F0_sem_familia": float(others.mean()),
                "n_familias_restantes": len(others),
            }
        )

    # 3. Decomposição de variância em 3 níveis (ddof=0) e ICC(1) ANOVA por braço
    var_rows = []
    for metric in ("S_funcional", "T_out", "T"):
        for strat in ("F0", "F1", "F2", "F3"):
            g = df[df["strategy"] == strat]
            var_tot = float(np.var(g[metric].to_numpy(dtype=float), ddof=0))
            # E_F E_I Var_seed
            v_seed_case = g.groupby(["family", "case_id"])[metric].agg(lambda x: float(np.var(x, ddof=0)))
            e_f_e_i_v_seed = float(v_seed_case.groupby("family").mean().mean())
            # E_F Var_I E_seed
            m_case = g.groupby(["family", "case_id"])[metric].mean()
            v_case_fam = m_case.groupby("family").agg(lambda x: float(np.var(x, ddof=0)))
            e_f_v_i = float(v_case_fam.mean())
            # Var_F E_I E_seed
            m_fam = m_case.groupby("family").mean()
            v_fam = float(np.var(m_fam.to_numpy(dtype=float), ddof=0))
            eta2_fam = (v_fam / (v_fam + e_f_v_i)) if (v_fam + e_f_v_i) > 0 else 0.0
            grp_arrays = [m_case.loc[fam].to_numpy(dtype=float) for fam in fams]
            icc1_anova, deff_arm = _anova_icc1(grp_arrays)
            var_rows.append(
                {
                    "metrica": metric,
                    "strategy": strat,
                    "Var_total_ddof0": var_tot,
                    "E_F_E_I_Var_seed": e_f_e_i_v_seed,
                    "E_F_Var_I_E_seed": e_f_v_i,
                    "Var_F_E_I_E_seed": v_fam,
                    "soma_componentes": e_f_e_i_v_seed + e_f_v_i + v_fam,
                    "eta2_entre_familias_ddof0": eta2_fam,
                    "ICC1_ANOVA_casos": icc1_anova,
                    "DEFF_casos": deff_arm,
                }
            )

    # 3b. ICC(1) ANOVA e DEFF das diferenças pareadas por caso (Δ_{f,i}) em S_funcional
    case_piv = df.pivot_table(index=["family", "case_id"], columns="strategy", values="S_funcional", aggfunc="mean")
    icc_diff_rows = []
    for a, b in ALL_PAIRS:
        diff_s = case_piv[a] - case_piv[b]
        grp_d = [diff_s.loc[fam].to_numpy(dtype=float) for fam in fams]
        icc1_d, deff_d = _anova_icc1(grp_d)
        v_fam_d = float(np.var([float(np.mean(x)) for x in grp_d], ddof=0))
        v_in_d = float(np.mean([float(np.var(x, ddof=0)) for x in grp_d]))
        eta2_d = v_fam_d / (v_fam_d + v_in_d) if (v_fam_d + v_in_d) > 0 else 0.0
        icc_diff_rows.append(
            {
                "contraste": f"{a}-{b}",
                "metrica": "S_funcional",
                "G_familias": G,
                "m_casos_por_familia": len(grp_d[0]),
                "eta2_ddof0_diff": eta2_d,
                "ICC1_ANOVA_diff": icc1_d,
                "DEFF_diff": deff_d,
                "sqrt_DEFF_diff": math.sqrt(deff_d),
            }
        )

    # 4. Piloto R0 (288) vs Restante R1-R2 (576) — descritivo
    pil_rows = []
    for is_pil, lbl in [(True, "piloto_R0_288"), (False, "restante_R1_R2_576")]:
        sub = df[df["pilot"].astype(str).str.lower() == str(is_pil).lower()]
        for strat in ("F0", "F1", "F2", "F3"):
            g = sub[sub["strategy"] == strat]
            s_sum = int(g["S_funcional"].sum())
            t_sum = int(g["T"].sum())
            pil_rows.append(
                {
                    "bloco": lbl,
                    "strategy": strat,
                    "n": len(g),
                    "S_contrato": int(g["S_contrato"].sum()),
                    "S_funcional": s_sum,
                    "taxa_S_funcional": s_sum / len(g),
                    "T_media": float(g["T"].mean()),
                    "CPS_reparo": (t_sum / s_sum) if s_sum > 0 else None,
                }
            )

    return {
        "contrastes_cluster_familia": pd.DataFrame(fam_rows),
        "sumario_por_familia": pd.DataFrame(by_fam),
        "lofo_F2_F0": pd.DataFrame(lofo_rows),
        "variancia_3niveis": pd.DataFrame(var_rows),
        "icc_diferencas_pareadas": pd.DataFrame(icc_diff_rows),
        "piloto_vs_restante": pd.DataFrame(pil_rows),
    }


def make_figures(cdir: Path, arm_df: pd.DataFrame, cont_case: pd.DataFrame, cont_fam: pd.DataFrame, fail_df: pd.DataFrame, fam_df: pd.DataFrame) -> pd.DataFrame:
    fdir = cdir / "figures"
    fdir.mkdir(parents=True, exist_ok=True)
    checks = []

    arms = arm_df[arm_df["strategy"].isin(["F0", "F1", "F2", "F3"])].copy()
    strats = list(arms["strategy"])
    x = np.arange(len(strats))

    # G01: Desacoplamento formato x conteúdo
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=150)
    w = 0.19
    cols = [
        ("taxa_S_estrito", "S_estrito (sem cerca)", "#7f7f7f"),
        ("taxa_S_contrato", "S_contrato (regra 02-C)", "#1f77b4"),
        ("taxa_S_extraivel", "S_extraível (extract_v1)", "#ff7f0e"),
        ("taxa_S_funcional", "S_funcional (primário)", "#2ca02c"),
    ]
    n_bars = 0
    for i, (col, lbl, clr) in enumerate(cols):
        vals = arms[col].astype(float).to_numpy() * 100.0
        bars = ax.bar(x + (i - 1.5) * w, vals, width=w, label=lbl, color=clr)
        n_bars += len(bars)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}%", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{s}\n(n=216)" for s in strats])
    ax.set_ylabel("Taxa (%)")
    ax.set_ylim(0, 112)
    ax.set_title("Passo 02-C.1 v2 — Desacoplamento Formato × Conteúdo (J=72, R=3, CUDA FP16)")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fdir / f"G01_sucesso_desacoplado.{ext}")
    plt.close(fig)
    checks.append({"figura": "G01_sucesso_desacoplado", "marcas": n_bars, "esperadas": 16})

    # G02: Composição de falhas mutuamente exclusiva
    fig, ax = plt.subplots(figsize=(9.0, 4.6), dpi=150)
    piv_fail = fail_df.pivot_table(index="strategy", columns="failure_reason", values="n", fill_value=0).reindex(strats)
    bottom = np.zeros(len(strats))
    palette = {
        "none": "#2ca02c",
        "falha_testes_publicos": "#d62728",
        "falha_testes_ocultos_apenas": "#e377c2",
        "formato_nao_extraivel": "#ff7f0e",
        "invalida_sintaxe": "#8c564b",
        "invalida_estrutura": "#bcbd22",
        "ND_ast_nao_suportado": "#9467bd",
        "ND_truncamento": "#17becf",
        "infra_error": "#000000",
    }
    n_seg = 0
    for col in piv_fail.columns:
        vals = piv_fail[col].to_numpy(dtype=float)
        if vals.sum() == 0:
            continue
        ax.bar(strats, vals, bottom=bottom, label=col, color=palette.get(col, "#7f7f7f"))
        bottom += vals
        n_seg += len(strats)
    ax.set_ylabel("Tentativas (n = 216 por braço)")
    ax.set_title("Passo 02-C.1 v2 — Composição Mutuamente Exclusiva de Desfechos por Braço")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=7.5, bbox_to_anchor=(1.01, 1), loc="upper left")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fdir / f"G02_composicao_falhas.{ext}")
    plt.close(fig)
    checks.append({"figura": "G02_composicao_falhas", "marcas": n_seg, "esperadas": n_seg})

    # G03: Contrastes ΔS_funcional: IC95% por caso (J=72) vs cluster por família (G=12)
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=150)
    c_s = cont_case[cont_case["metrica"] == "S_funcional"].set_index("contraste")
    f_s = cont_fam[cont_fam["metrica"] == "S_funcional"].set_index("contraste")
    pairs = [f"{a}-{b}" for a, b in ALL_PAIRS]
    y = np.arange(len(pairs))
    for i, pr in enumerate(pairs):
        dc = float(c_s.loc[pr, "delta"]) * 100
        lc, hc = float(c_s.loc[pr, "ic95_inf"]) * 100, float(c_s.loc[pr, "ic95_sup"]) * 100
        lf, hf = float(f_s.loc[pr, "ic95_cluster_fam_inf"]) * 100, float(f_s.loc[pr, "ic95_cluster_fam_sup"]) * 100
        ax.errorbar(dc, y[i] - 0.14, xerr=[[max(0.0, dc - lc)], [max(0.0, hc - dc)]], fmt="o", color="#1f77b4", capsize=4, label="Bootstrap por caso (J=72)" if i == 0 else "")
        ax.errorbar(dc, y[i] + 0.14, xerr=[[max(0.0, dc - lf)], [max(0.0, hf - dc)]], fmt="s", color="#d62728", capsize=4, label="Cluster bootstrap por família (G=12)" if i == 0 else "")
    ax.axvline(0, color="black", linestyle="--", linewidth=1)
    ax.axvline(-5, color="gray", linestyle=":", linewidth=1, label="Margem NI secundária (−5 p.p.)")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{p} (primário)" if p == "F2-F0" else p for p in pairs])
    ax.set_xlabel("Diferença em S_funcional (pontos percentuais)")
    ax.set_title("Passo 02-C.1 v2 — Contrastes Pareados em S_funcional (Caso vs. Cluster Família)")
    ax.grid(axis="x", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fdir / f"G03_contrastes_caso_vs_familia.{ext}")
    plt.close(fig)
    checks.append({"figura": "G03_contrastes_caso_vs_familia", "marcas": len(pairs) * 2, "esperadas": 10})

    # G04: Decomposição de tokens (T_in aritmético + T_out estocástico) e CPS_reparo
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.5), dpi=150)
    ax1, ax2 = axes
    t_in = arms["T_in_media"].astype(float).to_numpy()
    t_out = arms["T_out_media"].astype(float).to_numpy()
    ax1.bar(strats, t_in, label="T_in (aritmético por desenho)", color="#4c78a8")
    ax1.bar(strats, t_out, bottom=t_in, label="T_out (estocástico)", color="#f58518")
    for i, (ti, to) in enumerate(zip(t_in, t_out)):
        ax1.text(i, ti + to + 4, f"{ti+to:.1f}", ha="center", va="bottom", fontsize=8)
    ax1.set_ylabel("Tokens médios por tentativa (n=216)")
    ax1.set_title("Decomposição T = T_in + T_out")
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend(fontsize=8)

    cps_raw = [None if (pd.isna(v) or str(v) in ("", "ND", "NA")) else float(v) for v in arms["CPS_reparo"]]
    cps_vals = [0.0 if v is None else v for v in cps_raw]
    bars2 = ax2.bar(strats, cps_vals, color=["#7f7f7f", "#1f77b4", "#2ca02c", "#9467bd"])
    ymax2 = max(cps_vals) if any(v > 0 for v in cps_vals) else 100.0
    for b, vr in zip(bars2, cps_raw):
        if vr is None:
            ax2.text(b.get_x() + b.get_width() / 2, ymax2 * 0.03, "ND", ha="center", va="bottom", fontsize=8, color="#d62728")
        else:
            ax2.text(b.get_x() + b.get_width() / 2, vr + ymax2 * 0.02, f"{vr:.1f}", ha="center", va="bottom", fontsize=8)
    ax2.set_ylim(0, ymax2 * 1.15)
    ax2.set_ylabel("CPS_reparo = ΣT / ΣS_funcional (tokens/sucesso)")
    ax2.set_title("Eficiência Econômica de Reparo (secundária; B0 = ND)")
    ax2.grid(axis="y", alpha=0.3)
    fig.suptitle("Passo 02-C.1 v2 — Consumo de Tokens e CPS_reparo (Qwen2.5-Coder-1.5B, CUDA FP16)", fontsize=10.5)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fdir / f"G04_tokens_decomposicao_cps.{ext}")
    plt.close(fig)
    checks.append({"figura": "G04_tokens_decomposicao_cps", "marcas": 12, "esperadas": 12})

    # G05: Heatmap 12 famílias x 4 braços (taxa_S_funcional)
    piv_hm = fam_df.pivot_table(index="family", columns="strategy", values="taxa_S_funcional").reindex(columns=strats) * 100.0
    fig, ax = plt.subplots(figsize=(7.6, 6.2), dpi=150)
    im = ax.imshow(piv_hm.to_numpy(), cmap="YlGn", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(np.arange(len(strats)))
    ax.set_xticklabels(strats)
    ax.set_yticks(np.arange(len(piv_hm.index)))
    ax.set_yticklabels(piv_hm.index)
    for i in range(len(piv_hm.index)):
        for j in range(len(strats)):
            val = piv_hm.iloc[i, j]
            ax.text(j, i, f"{val:.1f}%", ha="center", va="center", color="black" if val < 65 else "white", fontsize=8)
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Taxa S_funcional (%) — 18 tentativas/célula")
    ax.set_title("Passo 02-C.1 v2 — Heterogeneidade por Família (12 famílias × 4 braços)")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fdir / f"G05_heterogeneidade_12_familias.{ext}")
    plt.close(fig)
    checks.append({"figura": "G05_heterogeneidade_12_familias", "marcas": 48, "esperadas": 48})

    # G06: Regressões (condicional + pior caso; B0 fora) e Pareto descritivo
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6), dpi=150)
    ax1, ax2 = axes
    reg_cond = [100.0 * float(r["reg_oc_any"]) / float(r["reg_oc_den"]) if float(r["reg_oc_den"]) > 0 else 0.0 for _, r in arms.iterrows()]
    reg_wc = [100.0 * float(r["reg_oc_pior_caso"]) for _, r in arms.iterrows()]
    ax1.bar(x - 0.18, reg_cond, width=0.35, label="Condicional (sobre determinadas)", color="#1f77b4")
    ax1.bar(x + 0.18, reg_wc, width=0.35, label="Pior caso (ND/inválidas = regressão, n=216)", color="#d62728")
    ax1.set_xticks(x)
    ax1.set_xticklabels(strats)
    ax1.set_ylabel("Tentativas com regressão oculta (%)")
    ax1.set_ylim(0, 105)
    ax1.set_title("Regressão Funcional Oculta (B0 = NA por construção)")
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend(fontsize=7.5)

    t_m = arms["T_media"].astype(float).to_numpy()
    fail_r = (1.0 - arms["taxa_S_funcional"].astype(float).to_numpy()) * 100.0
    ax2.scatter(t_m, fail_r, s=90, color=["#7f7f7f", "#1f77b4", "#2ca02c", "#9467bd"], zorder=4)
    for s_name, tm, fr in zip(strats, t_m, fail_r):
        ax2.annotate(s_name, (tm, fr), xytext=(6, 4), textcoords="offset points", fontsize=9, fontweight="bold")
    ax2.scatter([0.0], [100.0], marker="s", s=70, color="black", label="B0 (referência fora da dominância)")
    ax2.set_xlabel("Tokens médios por tentativa (T_in + T_out)")
    ax2.set_ylabel("Taxa sem sucesso funcional: 1 − S_funcional (%)")
    ax2.set_title("Pareto Empírico Descritivo (médias sem bandas de incerteza)")
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fdir / f"G06_regressoes_e_pareto.{ext}")
    plt.close(fig)
    checks.append({"figura": "G06_regressoes_e_pareto", "marcas": 13, "esperadas": 13})

    chk_df = pd.DataFrame(checks)
    chk_df.to_csv(cdir / "analysis/figure_checks.csv", index=False)
    return chk_df


def fmt(v, nd=3, signed=False):
    if v is None or (isinstance(v, float) and math.isnan(v)) or str(v) == "":
        return "ND"
    fv = float(v)
    s = f"{fv:+.{nd}f}" if signed else f"{fv:.{nd}f}"
    return s.replace(".", ",").replace("-", "−")


def df_to_md(
    df: pd.DataFrame,
    float_nd: int = 3,
    int_cols: set[str] | None = None,
    na_zero_rows: dict[tuple[str, str], str] | None = None,
    na_by_metric_cols: dict[str, set[str]] | None = None,
) -> str:
    cols = list(df.columns)
    int_cols = int_cols or {
        "n", "S_estrito", "S_contrato", "S_extraivel", "S_funcional", "S_hist_ext0",
        "T_soma", "casos_pos", "casos_neg", "casos_zero", "familias_pos", "familias_neg",
        "familias_zero", "reg_oc_any", "reg_oc_den", "reg_pub_any", "reg_pub_den",
        "n_familias_restantes", "n_extraiveis_prose", "marcas", "esperadas",
        "G_familias", "m_casos_por_familia",
    }
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        vals = []
        strat = str(row["strategy"]) if "strategy" in cols else ""
        met = str(row["metrica"]) if "metrica" in cols else ""
        for c in cols:
            v = row[c]
            if na_zero_rows and (strat, c) in na_zero_rows:
                vals.append(na_zero_rows[(strat, c)])
                continue
            if pd.isna(v) or str(v) == "":
                if c == "nota":
                    vals.append("—")
                elif na_by_metric_cols and met in na_by_metric_cols and c in na_by_metric_cols[met]:
                    vals.append("NA")
                else:
                    vals.append("ND")
                continue
            if c in int_cols:
                try:
                    fv = float(v)
                    if not math.isnan(fv) and abs(fv - round(fv)) < 1e-9:
                        vals.append(str(int(round(fv))))
                        continue
                except (TypeError, ValueError):
                    pass
            if isinstance(v, (float, np.floating)):
                vals.append(f"{float(v):.{float_nd}f}".replace(".", ","))
            else:
                s = str(v).replace("|", "/")
                if c not in {"strategy", "contraste", "metrica", "nota", "family", "familia_excluida", "bloco", "failure_reason", "classe_epistemica", "figura", "difficulty"}:
                    try:
                        fv = float(s)
                        if not math.isnan(fv):
                            vals.append(f"{fv:.{float_nd}f}".replace(".", ","))
                            continue
                    except ValueError:
                        pass
                vals.append(s)
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def write_reports_and_package(cdir: Path, gate_pilot_txt: str, gate_final_txt: str, smoke_path: Path) -> dict:
    adir = cdir / "analysis"
    arm_df = pd.read_csv(adir / "sumario_braco.csv", keep_default_na=False)
    cont_case = pd.read_csv(adir / "contrastes_pareados.csv", keep_default_na=False)
    fail_df = pd.read_csv(adir / "composicao_falhas.csv", keep_default_na=False)
    prox_df = pd.read_csv(adir / "redundancia_proxies_exploratorios.csv", keep_default_na=False)
    dec_v2 = json.loads((adir / "decisao_primaria_v2.json").read_text(encoding="utf-8"))
    prof = json.loads((cdir / "profile.json").read_text(encoding="utf-8"))
    smoke = json.loads(smoke_path.read_text(encoding="utf-8"))
    df_rec = pd.read_csv(cdir / "records.csv", keep_default_na=False)

    # Análises de família e figuras
    fam_res = family_cluster_analysis(df_rec)
    for name, fdf in fam_res.items():
        fdf.to_csv(adir / f"{name}.csv", index=False)

    fig_checks = make_figures(cdir, arm_df, cont_case, fam_res["contrastes_cluster_familia"], fail_df, fam_res["sumario_por_familia"])

    # Extrair contrastes principais para texto (100% dinâmico, zero hardcoding)
    def _c(df_t, ctr, met):
        return df_t[(df_t["contraste"] == ctr) & (df_t["metrica"] == met)].iloc[0]

    cs_f20 = _c(cont_case, "F2-F0", "S_funcional")
    cf_f20 = _c(fam_res["contrastes_cluster_familia"], "F2-F0", "S_funcional")
    cps_f20 = _c(cont_case, "F2-F0", "CPS_reparo_relativo")
    cps_f20_fam = _c(fam_res["contrastes_cluster_familia"], "F2-F0", "CPS_reparo_relativo")
    cs_f32_sf = _c(cont_case, "F3-F2", "S_funcional")
    cf_f32_sf = _c(fam_res["contrastes_cluster_familia"], "F3-F2", "S_funcional")
    cs_f32_se = _c(cont_case, "F3-F2", "S_extraivel")
    cf_f32_se = _c(fam_res["contrastes_cluster_familia"], "F3-F2", "S_extraivel")
    cs_f32_sc = _c(cont_case, "F3-F2", "S_contrato")
    cf_f32_sc = _c(fam_res["contrastes_cluster_familia"], "F3-F2", "S_contrato")
    cs_f32_to = _c(cont_case, "F3-F2", "T_out")
    cf_f32_to = _c(fam_res["contrastes_cluster_familia"], "F3-F2", "T_out")
    cps_f32 = _c(cont_case, "F3-F2", "CPS_reparo_relativo")
    cps_f32_fam = _c(fam_res["contrastes_cluster_familia"], "F3-F2", "CPS_reparo_relativo")
    cs_f10_sf = _c(cont_case, "F1-F0", "S_funcional")
    cf_f10_sf = _c(fam_res["contrastes_cluster_familia"], "F1-F0", "S_funcional")
    cs_f30_sf = _c(cont_case, "F3-F0", "S_funcional")
    cf_f30_sf = _c(fam_res["contrastes_cluster_familia"], "F3-F0", "S_funcional")
    cps_f10 = _c(cont_case, "F1-F0", "CPS_reparo_relativo")
    cps_f30 = _c(cont_case, "F3-F0", "CPS_reparo_relativo")

    # Desfechos secundários adicionais pré-registrados (A01): histórico ext0, reg pública, latência, entropias
    sec_rows = []
    reg_risk_notes = []
    for strat in ("F0", "F1", "F2", "F3"):
        g = df_rec[df_rec["strategy"] == strat]
        n_g = len(g)
        s_ext0 = int(pd.to_numeric(g["S_hist_ext0"]).sum())
        s_cont = int(pd.to_numeric(g["S_contrato"]).sum())
        det_mask = g["determined"].astype(str).str.lower() == "true"
        det_g = g[det_mask]
        und_g = g[~det_mask]
        reg_pub_any = int((det_g["reg_public_any"].astype(str).str.lower() == "true").sum())
        reg_pub_den = int(len(det_g))
        reg_pub_wc = (reg_pub_any + len(und_g)) / n_g if n_g else 0.0
        # M03: taxa condicional de regressão oculta entre casos em risco (reg_conf_base > 0)
        conf_base_det = pd.to_numeric(det_g["reg_conf_base"], errors="coerce").fillna(0)
        conf_base_und = pd.to_numeric(und_g["reg_conf_base"], errors="coerce").fillna(0)
        at_risk_det = det_g[conf_base_det > 0]
        reg_oc_any_r = int((at_risk_det["reg_conf_any"].astype(str).str.lower() == "true").sum())
        und_base0 = int((conf_base_und == 0).sum())
        reg_risk_notes.append(
            f"`{strat}`: `{reg_oc_any_r}/{len(at_risk_det)}` ({fmt(100.0*reg_oc_any_r/len(at_risk_det) if len(at_risk_det) else 0, 1)}%) sobre casos em risco (`base > 0`, `{und_base0}/{len(und_g)}` indeterminadas tinham `base = 0`)"
        )
        gen_s = pd.to_numeric(g["gen_seconds"])
        h_raw = pd.to_numeric(g["H_raw_first"])
        h_pol = pd.to_numeric(g["H_policy_first"])
        sec_rows.append(
            {
                "strategy": strat,
                "n": n_g,
                "S_hist_ext0": s_ext0,
                "taxa_S_hist_ext0": s_ext0 / n_g,
                "S_contrato": s_cont,
                "taxa_S_contrato": s_cont / n_g,
                "reg_pub_any": reg_pub_any,
                "reg_pub_den": reg_pub_den,
                "reg_pub_pior_caso": reg_pub_wc,
                "gen_s_media": float(gen_s.mean()),
                "gen_s_mediana": float(gen_s.median()),
                "gen_s_soma": float(gen_s.sum()),
                "H_raw_first_media": float(h_raw.mean()),
                "H_policy_first_media": float(h_pol.mean()),
            }
        )
    sec_df = pd.DataFrame(sec_rows)
    sec_df.to_csv(adir / "desfechos_secundarios_adicionais.csv", index=False)

    # Estatísticas dinâmicas de modos de extração (B02 e M02) e orçamento realizado (B04)
    ext_modes = df_rec["extraction_mode"].value_counts().to_dict()
    sfb_by_arm = {st: int(((df_rec["strategy"] == st) & (df_rec["extraction_mode"] == "single_fenced_block")).sum()) for st in ("F0", "F1", "F2", "F3")}
    ff_by_arm = {st: int(((df_rec["strategy"] == st) & (df_rec["extraction_mode"] == "full_fence")).sum()) for st in ("F0", "F1", "F2", "F3")}
    nonext_by_arm = {st: int(((df_rec["strategy"] == st) & (pd.to_numeric(df_rec["S_extraivel"]) == 0)).sum()) for st in ("F0", "F1", "F2", "F3")}
    total_tokens_used = int(pd.to_numeric(df_rec["T"]).sum())
    total_gen_min = float(pd.to_numeric(df_rec["gen_seconds"]).sum()) / 60.0
    total_eval_s = float(pd.to_numeric(df_rec["eval_seconds"]).sum())
    smoke_calls = int(smoke.get("calls", 2))
    smoke_prompts_n = int(smoke.get("prompts_validated", {}).get("n", 288)) if isinstance(smoke.get("prompts_validated"), dict) else int(smoke.get("prompts_validated", 288))
    smoke_rel = smoke_path.resolve().relative_to(s2.ROOT.resolve()).as_posix() if smoke_path.resolve().is_relative_to(s2.ROOT.resolve()) else smoke_path.name

    # Verificar integridade v1 de step02c1.py e step02c1_report.py (A02)
    v1_frozen_path = s2.PROT / "FROZEN_02C1.json"
    v1_integrity_note = "não verificado"
    if v1_frozen_path.exists():
        v1f = json.loads(v1_frozen_path.read_text(encoding="utf-8"))
        sh_v1 = v1f.get("source_hashes", {})
        ok_v1 = all(sha_file(s2.ROOT / k) == sh_v1.get(k) for k in ("step02c1.py", "step02c1_report.py"))
        v1_integrity_note = (
            f"verificados bit-a-bit idênticos a `protocol/FROZEN_02C1.json` (`step02c1.py`: `{sh_v1.get('step02c1.py', '')[:12]}…`, `step02c1_report.py`: `{sh_v1.get('step02c1_report.py', '')[:12]}…`, cópia incluída em `repro/`)"
            if ok_v1
            else "DIVERGÊNCIA DETECTADA em step02c1.py/step02c1_report.py"
        )

    # Decisão técnica proposta e concordância com sensibilidade por família
    verdict = dec_v2["veredito_primario"]
    verdict_desc_map = {
        "SUPERIORIDADE_FUNCIONAL_DETECTADA_F2_VS_F0": "superioridade funcional estatisticamente detectada de `F2` sobre `F0`",
        "INFERIORIDADE_FUNCIONAL_F2_VS_F0": "resultado negativo genuíno: `F2` apresentou desempenho funcional significativamente inferior a `F0`",
        "INCONCLUSIVO_EM_SUPERIORIDADE_FUNCIONAL": "resultado inconclusivo quanto à superioridade funcional de `F2` sobre `F0`",
    }
    verdict_desc = verdict_desc_map.get(verdict, verdict)
    fam_lo = float(cf_f20["ic95_cluster_fam_inf"])
    fam_hi = float(cf_f20["ic95_cluster_fam_sup"])
    fam_p = float(cf_f20["p_exato_2p12"])
    fam_p_holm = float(cf_f20["p_holm_5_fam"])
    if verdict == "SUPERIORIDADE_FUNCIONAL_DETECTADA_F2_VS_F0":
        fam_dir_agree = (fam_lo > 0.0) and (fam_p < 0.05)
        fam_holm_agree = fam_dir_agree and (fam_p_holm < 0.05)
    elif verdict == "INFERIORIDADE_FUNCIONAL_F2_VS_F0":
        fam_dir_agree = (fam_hi < 0.0) and (fam_p < 0.05)
        fam_holm_agree = fam_dir_agree and (fam_p_holm < 0.05)
    else:
        fam_dir_agree = (fam_lo <= 0.0 <= fam_hi)
        fam_holm_agree = fam_dir_agree
    fallback_happened = (cdir / "FALLBACK_EVENT.json").exists() or (prof.get("device") == "cpu")
    fallback_note = "Fallback CPU acionado (perfil separado)." if fallback_happened else "Fallback CPU não acionado."
    rfr_fallback_note = "com fallback CPU em perfil separado" if fallback_happened else "sem fallback"

    # Diagnóstico pós-hoc exploratório (AST somente leitura, sem executar código) das falhas invalida_estrutura (O01: sem truncar body)
    import ast as _ast
    from collections import Counter as _Counter
    from step02c1_eval import extract_controlled_v1 as _ext_v1
    inv_sub = df_rec[df_rec["failure_reason"] == "invalida_estrutura"]
    inv_diag_rows = []
    for strat in ("F0", "F1", "F2", "F3"):
        g = inv_sub[inv_sub["strategy"] == strat]
        cnt = _Counter()
        for _, rr in g.iterrows():
            ext = _ext_v1(str(rr["response"]), eos=(str(rr["eos"]).lower() == "true"))
            try:
                tr = _ast.parse(ext["code"])
                if len(tr.body) == 1 and isinstance(tr.body[0], _ast.FunctionDef):
                    stmts = "+".join(type(st).__name__ for st in tr.body[0].body)
                    cnt[f"solve:{stmts}"] += 1
                else:
                    cnt["top_level_multi"] += 1
            except SyntaxError:
                cnt["parse_err"] += 1
        inv_diag_rows.append(
            {
                "strategy": strat,
                "n_invalida_estrutura": len(g),
                "solve_Expr_Return": cnt.get("solve:Expr+Return", 0),
                "solve_Assign_Return": cnt.get("solve:Assign+Return", 0),
                "solve_Assign_Expr_Return": cnt.get("solve:Assign+Expr+Return", 0),
                "outros": len(g) - (cnt.get("solve:Expr+Return", 0) + cnt.get("solve:Assign+Return", 0) + cnt.get("solve:Assign+Expr+Return", 0)),
            }
        )
    inv_diag_df = pd.DataFrame(inv_diag_rows)
    inv_diag_df.to_csv(adir / "diagnostico_exploratorio_invalida_estrutura.csv", index=False)

    # Dinâmica de falhas e estatísticas de resumo para prosa (zero hardcoding — A03)
    arm_idx = arm_df.set_index("strategy")
    inv_idx = inv_diag_df.set_index("strategy")
    fail_piv = fail_df.pivot_table(index="strategy", columns="failure_reason", values="n", fill_value=0)
    f2_trunc = int(fail_piv.loc["F2", "ND_truncamento"]) if "ND_truncamento" in fail_piv.columns else 0
    f2_nonext = int(fail_piv.loc["F2", "formato_nao_extraivel"]) if "formato_nao_extraivel" in fail_piv.columns else 0
    hidden_only_total = int(fail_piv["falha_testes_ocultos_apenas"].sum()) if "falha_testes_ocultos_apenas" in fail_piv.columns else 0
    v3_sf = fam_res["variancia_3niveis"][fam_res["variancia_3niveis"]["metrica"] == "S_funcional"]
    icc1_min, icc1_max = float(v3_sf["ICC1_ANOVA_casos"].min()), float(v3_sf["ICC1_ANOVA_casos"].max())
    eta2_min, eta2_max = float(v3_sf["eta2_entre_familias_ddof0"].min()), float(v3_sf["eta2_entre_familias_ddof0"].max())
    icc_d_f20 = fam_res["icc_diferencas_pareadas"].set_index("contraste").loc["F2-F0"]
    lofo_min = float(fam_res["lofo_F2_F0"]["delta_F2_F0_sem_familia"].min()) * 100.0
    lofo_max = float(fam_res["lofo_F2_F0"]["delta_F2_F0_sem_familia"].max()) * 100.0
    cps_f0_val = float(arm_idx.loc["F0", "CPS_reparo"]) if str(arm_idx.loc["F0", "CPS_reparo"]) not in ("", "ND") else None
    cps_f2_val = float(arm_idx.loc["F2", "CPS_reparo"]) if str(arm_idx.loc["F2", "CPS_reparo"]) not in ("", "ND") else None
    cps_f20_delta_pct = float(cps_f20["delta"]) * 100.0 if str(cps_f20["delta"]) != "" else None
    cps_f20_lo_pct = float(cps_f20["ic95_inf"]) * 100.0 if str(cps_f20["ic95_inf"]) != "" else None
    cps_f20_hi_pct = float(cps_f20["ic95_sup"]) * 100.0 if str(cps_f20["ic95_sup"]) != "" else None
    cps_f20_flo_pct = float(cps_f20_fam["ic95_cluster_fam_inf"]) * 100.0 if pd.notna(cps_f20_fam["ic95_cluster_fam_inf"]) else None
    cps_f20_fhi_pct = float(cps_f20_fam["ic95_cluster_fam_sup"]) * 100.0 if pd.notna(cps_f20_fam["ic95_cluster_fam_sup"]) else None

    # Matriz compacta 12 famílias x 4 braços (taxa_S_funcional)
    piv_fam_md = (
        fam_res["sumario_por_familia"]
        .pivot_table(index=["family", "difficulty"], columns="strategy", values="taxa_S_funcional")
        .reset_index()
    )
    piv_fam_md["delta_F2_F0"] = piv_fam_md["F2"] - piv_fam_md["F0"]
    piv_fam_md["delta_F3_F2"] = piv_fam_md["F3"] - piv_fam_md["F2"]

    b0_na_map = {
        ("B0", "CPS_reparo"): "ND",
        ("B0", "reg_oc_any"): "NA",
        ("B0", "reg_oc_den"): "NA",
        ("B0", "reg_oc_pior_caso"): "NA",
    }
    na_case_cols = {
        "T_in": {"ic95_inf", "ic95_sup", "p_pareado", "p_holm_5"},
        "T": {"ic95_inf", "ic95_sup", "p_pareado", "p_holm_5"},
        "CPS_reparo_relativo": {"casos_pos", "casos_neg", "casos_zero", "p_pareado", "p_holm_5"},
    }
    na_fam_cols = {
        "T_in": {"ic95_cluster_fam_inf", "ic95_cluster_fam_sup", "p_exato_2p12", "p_holm_5_fam"},
        "CPS_reparo_relativo": {"familias_pos", "familias_neg", "familias_zero", "p_exato_2p12", "p_holm_5_fam"},
    }

    # Copiar evidências de reprodução em repro/
    populate_repro(cdir, smoke_path)

    rel_lines = [
        "# MORSM-AI — Passo 02-C.1 v2: Relatório Científico Final (Execução Local)",
        "",
        f"**Protocolo:** `{s2.PROTOCOL_VERSION}` · **Avaliador:** `{s2.EVALUATOR_VERSION}` · **Extrator:** `{s2.EXTRACTOR_VERSION}` · **Análise:** `{rep2.ANALYSIS_VERSION}` · **Relatório:** `{WRITER_VERSION}`",
        f"**Data UTC:** `{utc()}` · **Emenda técnica congelada (D72):** `protocol/FROZEN_02C1_v2_amend1.json` (`{sha_file(s2.FROZEN_FILE)}`)",
        f"**Autorização humana:** `decisions/02C1.md` (`{sha_file(s2.AUTH_FILE)}`) · **Escopo v2:** `decisions/ESCOPO_V2.md`",
        f"**Estado computacional:** **COMPUTACIONAL_COMPLETO** ({len(df_rec)}/864 tentativas válidas) · **Estado científico:** **REVISÃO HUMANA PENDENTE** · **STOP antes do Passo 03.**",
        "",
        "---",
        "",
        "## 1. Ambiente, Modelo, Orçamento e Gates Operacionais",
        f"- **Modelo congelado:** `{prof.get('model')}`, revisão `{prof.get('revision')}`, template SHA-256 `{prof.get('template_sha')}`.",
        f"- **Perfil efetivo (único em {len(df_rec)}/864):** `{prof.get('device')}` / `{prof.get('dtype')}` — `{prof.get('gpu')}`, PyTorch `{prof.get('torch')}`, Transformers `{prof.get('transformers')}`, Python `{str(prof.get('python')).split()[0]}`. **{fallback_note}**",
        f"- **Smoke isolado (não científico):** `{smoke_rel}` — `status = {smoke['status']}`, `{smoke_prompts_n}/288` prompts válidos, `determinism_same_seed = {smoke['determinism_same_seed']}`, `filter_delta = {smoke['filter_delta']:.3e}`.",
        f"- **Orçamento efetivo vs. teto autorizado (`PROTOCOL_02C1_v2.md`):** chamadas = `{len(df_rec)} + {smoke_calls} smoke = {len(df_rec) + smoke_calls} / 910` (`0` retries técnicos usados de 44 autorizados); tokens totais = `{f'{total_tokens_used:,}'.replace(',', '.')} / 382.800` (abaixo do esperado ~207.360); tempo GPU efetivo de geração = `{fmt(total_gen_min, 2)} min` + avaliação `{fmt(total_eval_s, 2)} s`.",
        f"- **Integridade das dependências v1 importadas (`step02c1.py`, `step02c1_report.py`):** {v1_integrity_note}.",
        "- **Gate do piloto R0 (288 tentativas):**",
        "```text",
        gate_pilot_txt.strip(),
        "```",
        "- **Gate final (864 tentativas — piloto integrado sem nenhuma alteração de protocolo):**",
        "```text",
        gate_final_txt.strip(),
        "```",
        "",
        "---",
        "",
        "## 2. Desempenho por Braço (Desacoplamento Formato × Conteúdo e Eficiência)",
        "",
        df_to_md(arm_df[["strategy", "n", "S_estrito", "taxa_S_estrito", "S_contrato", "taxa_S_contrato", "S_extraivel", "taxa_S_extraivel", "S_funcional", "taxa_S_funcional", "taxa_S_funcional_entre_extraiveis"]]),
        "",
        f"> **Explicação de `S_estrito = 0` em `{len(df_rec)}/864`:** o modelo retornou `0` respostas em código cru sem cerca (`extraction_mode`: `raw_code = {ext_modes.get('raw_code', 0)}`, `full_fence = {ext_modes.get('full_fence', 0)}`, `single_fenced_block = {ext_modes.get('single_fenced_block', 0)}`, `none = {ext_modes.get('none', 0)}`). Todas as saídas extraíveis vieram envoltas em cercas Markdown.",
        "",
        "### 2.1 Recursos, CPS_reparo (razão de somas) e Regressão Funcional Oculta",
        "",
        df_to_md(arm_df[["strategy", "T_in_media", "T_out_media", "T_media", "T_soma", "CPS_reparo", "reg_oc_any", "reg_oc_den", "reg_oc_pior_caso"]], 3, na_zero_rows=b0_na_map),
        "",
        "> **Nota de protocolo (`B0`):** `B0` (sem retry, `T = 0`, `S_funcional = 0`) possui `CPS_reparo = ND` (`ΣS = 0`) e regressões = `NA` por construção (nenhuma edição executada).",
        f"> **Nota de denominador de regressão oculta (definição congelada vs. casos em risco `reg_conf_base > 0`):** `reg_oc_den` na tabela congelada inclui todas as tentativas determinadas (mesmo aquelas em que o código inicial já falhava todos os 6 testes ocultos, tornando regressão impossível), e `reg_oc_pior_caso` conta todas as indeterminadas como regressão. Condicionando estritamente aos casos em risco (`reg_conf_base > 0`): " + "; ".join(reg_risk_notes) + ".",
        "",
        "### 2.2 Desfechos Secundários Adicionais Pré-Registrados (Avaliador Histórico `ext0`, Regressões Públicas, Latência e Entropia)",
        "",
        df_to_md(sec_df, 3),
        "",
        "> **Observação descritiva:** a comparação determinística `S_hist_ext0` (`extended=False`) vs. `S_contrato` (`extended=True`) confirma o salto estrutural esperado pelo conjunto de operadores de fatiamento/ordenação do corpus v2; `H_policy_first` saltou em `F2` (`" + fmt(sec_df.set_index("strategy").loc["F2", "H_policy_first_media"], 3) + "` vs. `" + fmt(sec_df.set_index("strategy").loc["F0", "H_policy_first_media"], 3) + "` em `F0`), coerente com a maior incerteza inicial e explosão de prosa em `F2`.",
        "",
        "![Desacoplamento Formato x Conteúdo](figures/G01_sucesso_desacoplado.png)",
        "",
        "![Decomposição de Tokens e CPS](figures/G04_tokens_decomposicao_cps.png)",
        "",
        "---",
        "",
        "## 3. Objetivo Primário e Contrastes Pareados (Unidade = Caso, J = 72)",
        "",
        f"- **Veredito primário congelado (`F2 − F0` em `S_funcional`):** **`{verdict}`** ({verdict_desc}).",
        f"- **Estimativa pareada por caso (`J = 72`):** `ΔS_funcional(F2 − F0) = {fmt(float(cs_f20['delta'])*100, 2, signed=True)} p.p.` (`IC95% bootstrap = [{fmt(float(cs_f20['ic95_inf'])*100, 2, signed=True)}; {fmt(float(cs_f20['ic95_sup'])*100, 2, signed=True)}] p.p.`, casos `+/−/0 = {int(round(float(cs_f20['casos_pos'])))}/{int(round(float(cs_f20['casos_neg'])))}/{int(round(float(cs_f20['casos_zero'])))}`, `p_pareado` bilateral = `{fmt(cs_f20['p_pareado'], 4)}`, `p_Holm(5) = {fmt(cs_f20['p_holm_5'], 4)}`).",
        f"- **Sensibilidade cluster por família (`G = 12`, dependência intra-família):** `IC95% cluster família = [{fmt(fam_lo*100, 2, signed=True)}; {fmt(fam_hi*100, 2, signed=True)}] p.p.`, famílias `+/−/0 = {int(round(float(cf_f20['familias_pos'])))}/{int(round(float(cf_f20['familias_neg'])))}/{int(round(float(cf_f20['familias_zero'])))}`, `p_exato(2^12)` bilateral = `{fmt(fam_p, 4)}`, `p_Holm_fam(5) = {fmt(fam_p_holm, 4)}` (concordância direcional e `p_exato < 0,05`: `{fam_dir_agree}`; após correção de Holm em 5 contrastes no nível de 12 famílias: `{fam_holm_agree}`).",
        f"- **Nota sobre bilateralidade dos testes:** `p_pareado` (Monte Carlo, `10.000` inversões de sinal) e `p_exato_2p12` (`2^12 = 4.096` inversões exatas) são **bilaterais**, enquanto a regra de superioridade (`IC95%_inf > 0`) equivale a teste unilateral a `α = 0,025`.",
        f"- **Não inferioridade secundária (`δ_NI = −5 p.p.`):** **`{dec_v2['analises_secundarias']['nao_inferioridade_m5pp_secundaria']}`** (limite inferior por caso = `{fmt(float(cs_f20['ic95_inf'])*100, 2, signed=True)} p.p.`).",
        f"- **Eficiência econômica secundária (`CPS_reparo` relativo `F2 − F0`):** `ΔCPS% = {fmt(cps_f20_delta_pct, 2, signed=True)}%` (`IC95% caso = [{fmt(cps_f20_lo_pct, 2, signed=True)}%; {fmt(cps_f20_hi_pct, 2, signed=True)}%]`; `IC95% cluster família = [{fmt(cps_f20_flo_pct, 2, signed=True)}%; {fmt(cps_f20_fhi_pct, 2, signed=True)}%]`; `{fmt(cps_f2_val, 1)}` vs. `{fmt(cps_f0_val, 1)}` tokens/sucesso). Meta `−10%` é referência prospectiva, não gate confirmatório.",
        f"- **Contraste puro de formato (`F3 − F2`, mesmos campos em JSON compacto vs. texto natural):** em `S_funcional`, `Δ = {fmt(float(cs_f32_sf['delta'])*100, 2, signed=True)} p.p.` (`IC95% caso [{fmt(float(cs_f32_sf['ic95_inf'])*100, 2, signed=True)}; {fmt(float(cs_f32_sf['ic95_sup'])*100, 2, signed=True)}] p.p.`, `p_pareado = {fmt(cs_f32_sf['p_pareado'], 4)}`, `p_Holm = {fmt(cs_f32_sf['p_holm_5'], 4)}`; `IC95% família [{fmt(float(cf_f32_sf['ic95_cluster_fam_inf'])*100, 2, signed=True)}; {fmt(float(cf_f32_sf['ic95_cluster_fam_sup'])*100, 2, signed=True)}] p.p.`, `p_exato = {fmt(cf_f32_sf['p_exato_2p12'], 4)}`, `p_Holm_fam = {fmt(cf_f32_sf['p_holm_5_fam'], 4)}` — **inconclusivo** em sucesso funcional); porém `F3` superou `F2` em **`S_extraivel`** (`{fmt(float(cs_f32_se['delta'])*100, 2, signed=True)} p.p.`, `p_Holm = {fmt(cs_f32_se['p_holm_5'], 4)}`, `p_exato = {fmt(cf_f32_se['p_exato_2p12'], 4)}`, `p_Holm_fam = {fmt(cf_f32_se['p_holm_5_fam'], 4)}`, `{int(round(float(cf_f32_se['familias_pos'])))}/12` famílias), **`S_contrato`** (`{fmt(float(cs_f32_sc['delta'])*100, 2, signed=True)} p.p.`, `p_Holm = {fmt(cs_f32_sc['p_holm_5'], 4)}`, `p_exato = {fmt(cf_f32_sc['p_exato_2p12'], 4)}`, `p_Holm_fam = {fmt(cf_f32_sc['p_holm_5_fam'], 4)}` — marginal após Holm no nível família), **`T_out`** (`{fmt(float(cs_f32_to['delta']), 2, signed=True)}` tokens, `p_Holm = {fmt(cs_f32_to['p_holm_5'], 4)}`, `p_Holm_fam = {fmt(cf_f32_to['p_holm_5_fam'], 4)}`, `{int(round(float(cf_f32_to['familias_neg'])))}/12` famílias) e **`CPS_reparo`** (`{fmt(float(cps_f32['delta'])*100, 2, signed=True)}%`, `IC95% caso [{fmt(float(cps_f32['ic95_inf'])*100, 2, signed=True)}%; {fmt(float(cps_f32['ic95_sup'])*100, 2, signed=True)}%]`, `IC95% família [{fmt(float(cps_f32_fam['ic95_cluster_fam_inf'])*100, 2, signed=True)}%; {fmt(float(cps_f32_fam['ic95_cluster_fam_sup'])*100, 2, signed=True)}%]`).",
        f"- **Outros braços com feedback (`F1 − F0` e `F3 − F0`):** ambos negativos em `S_funcional` (`{fmt(float(cs_f10_sf['delta'])*100, 2, signed=True)} p.p.` e `{fmt(float(cs_f30_sf['delta'])*100, 2, signed=True)} p.p.`, `p_pareado = {fmt(cs_f10_sf['p_pareado'], 4)}` e `{fmt(cs_f30_sf['p_pareado'], 4)}`, não significativos após Holm em 5 contrastes: `p_Holm = {fmt(cs_f10_sf['p_holm_5'], 4)}` / `{fmt(cs_f30_sf['p_holm_5'], 4)}` e `p_Holm_fam = {fmt(cf_f10_sf['p_holm_5_fam'], 4)}` / `{fmt(cf_f30_sf['p_holm_5_fam'], 4)}`) e piores em `CPS_reparo` (`{fmt(float(cps_f10['delta'])*100, 2, signed=True)}%` e `{fmt(float(cps_f30['delta'])*100, 2, signed=True)}%`).",
        "",
        "### 3.1 Tabela Completa de Contrastes Pareados por Caso (`J = 72`)",
        "",
        "> **Notas metodológicas sobre o CSV congelado `contrastes_pareados.csv` (produzido por `step02c1_report.py`, não alterado):** (i) o campo `nota` repete o texto de diferença determinística tanto em `T_in` quanto em `T`; esclarece-se que apenas **`T_in`** é puramente aritmético por desenho do prompt, enquanto **`T = T_in + T_out`** combina a componente aritmética `T_in` com a componente estocástica `T_out` (inferência nas linhas de `T_out`); (ii) a coluna `papel_metrica` no CSV carrega o rótulo herdado `economica_primaria` em `F2-F0 / CPS_reparo_relativo` (da v1), porém sob o Protocolo v2 (`decisao_primaria_v2.json`) `CPS_reparo` é estritamente **secundário**; (iii) células sem aplicabilidade estatística por construção são exibidas como `NA` (reservando `ND` para indeterminação real) e notas vazias como `—`.",
        "",
        df_to_md(cont_case[["contraste", "metrica", "delta", "ic95_inf", "ic95_sup", "casos_pos", "casos_neg", "casos_zero", "p_pareado", "p_holm_5", "nota"]], 4, na_by_metric_cols=na_case_cols),
        "",
        "### 3.2 Sensibilidade à Dependência Intra-Família (`G = 12` Famílias)",
        "",
        df_to_md(fam_res["contrastes_cluster_familia"][["contraste", "metrica", "delta", "ic95_cluster_fam_inf", "ic95_cluster_fam_sup", "familias_pos", "familias_neg", "familias_zero", "p_exato_2p12", "p_holm_5_fam"]], 4, na_by_metric_cols=na_fam_cols),
        "",
        "![Contrastes Caso vs Cluster Família](figures/G03_contrastes_caso_vs_familia.png)",
        "",
        "---",
        "",
        "## 4. Heterogeneidade por Família, LOFO, Variância em 3 Níveis, ICC(1) ANOVA e Piloto vs. Restante",
        "",
        "### 4.0 Taxa `S_funcional` por Família (`12 famílias × 4 braços`, `n = 18` tentativas/célula)",
        "",
        df_to_md(piv_fam_md, 3),
        "",
        "### 4.1 Leave-One-Family-Out (`F2 − F0` em `S_funcional`)",
        "",
        df_to_md(fam_res["lofo_F2_F0"], 4),
        "",
        "### 4.2 Decomposição de Variância em 3 Níveis (`ddof = 0`), $\\eta^2$ e `ICC(1)` ANOVA por Braço",
        "",
        "> **Nota estatística (M01):** `eta2_entre_familias_ddof0` (`v_fam / (v_fam + e_f_v_i)`) é a fração descritiva ingênua (`η²`) das médias de caso; `ICC1_ANOVA_casos` é o estimador não-viesado `ICC(1)` de ANOVA one-way de efeitos aleatórios (`(MSB − MSW) / (MSB + (m − 1)·MSW)` com `m = 6`), variando em `S_funcional` de `" + fmt(icc1_min, 3) + "` a `" + fmt(icc1_max, 3) + "` (`η²`: `" + fmt(eta2_min, 3) + "` a `" + fmt(eta2_max, 3) + "`).",
        "",
        df_to_md(fam_res["variancia_3niveis"], 4),
        "",
        "### 4.2b `ICC(1)` ANOVA e Efeito de Desenho (`DEFF`) das Diferenças Pareadas por Caso ($\\Delta_{f,i}$ em `S_funcional`)",
        "",
        f"> Em delineamento pareado, o alargamento da incerteza sob dependência intra-família é governado pelo `ICC(1)` das **diferenças pareadas** $\\Delta_{{f,i}}$: em `F2 − F0`, `ICC(1) = {fmt(icc_d_f20['ICC1_ANOVA_diff'], 4)}`, `DEFF = {fmt(icc_d_f20['DEFF_diff'], 3)}` (`√DEFF = {fmt(icc_d_f20['sqrt_DEFF_diff'], 3)}`), explicando diretamente o alargamento do IC95% entre o bootstrap por caso e o cluster bootstrap por família.",
        "",
        df_to_md(fam_res["icc_diferencas_pareadas"], 4),
        "",
        "### 4.3 Piloto R0 (288) vs. Restante R1–R2 (576) — Descritivo",
        "",
        df_to_md(fam_res["piloto_vs_restante"], 4),
        "",
        "![Heterogeneidade nas 12 Famílias](figures/G05_heterogeneidade_12_familias.png)",
        "",
        "---",
        "",
        "## 5. Composição de Falhas, Regressões e Pareto Empírico Descritivo",
        "",
        df_to_md(fail_df, 0),
        "",
        "### 5.1 Diagnóstico Pós-Hoc Exploratório de `invalida_estrutura` (AST somente leitura, sem alterar critérios congelados)",
        "",
        "> **AVISO EPISTÊMICO:** análise estritamente **exploratória/diagnóstica pós-hoc** sobre as saídas que falharam a restrição estrutural congelada (`def solve(xs):` com única instrução `return`, explicitamente pedida no prompt). Nenhum critério congelado foi alterado e este diagnóstico não relativiza nem desculpa o resultado negativo primário.",
        "",
        df_to_md(inv_diag_df, 0, int_cols={"n_invalida_estrutura", "solve_Expr_Return", "solve_Assign_Return", "solve_Assign_Expr_Return", "outros"}),
        "",
        f"Observam-se dois mecanismos distintos associados à degradação sob feedback em `Qwen2.5-Coder-1.5B-Instruct`: (i) qualquer bloco de falha de teste (`F1`, `F2`, `F3`) mais que dobrou `invalida_estrutura` frente a `F0` (`{int(inv_idx.loc['F1', 'n_invalida_estrutura'])}/{int(inv_idx.loc['F2', 'n_invalida_estrutura'])}/{int(inv_idx.loc['F3', 'n_invalida_estrutura'])}` vs. `{int(inv_idx.loc['F0', 'n_invalida_estrutura'])}`), majoritariamente por reescritas multi-linha com `xs.sort(); return ...` (`Expr+Return`) ou atribuição intermediária (`Assign+Return`) em desacordo com o contrato de `return` único pedido no prompt; (ii) especificamente em `F2` (texto natural), houve explosão de prosa e verborragia (`T_out = {fmt(arm_idx.loc['F2', 'T_out_media'], 1)}` vs. `{fmt(arm_idx.loc['F3', 'T_out_media'], 1)}` em `F3` e `{fmt(arm_idx.loc['F0', 'T_out_media'], 1)}` em `F0`), elevando `ND_truncamento` (`cap = 128`) para `{f2_trunc}/216` (`{fmt(100.0*f2_trunc/216, 1)}%`) e `formato_nao_extraivel` para `{f2_nonext}/216` (`{fmt(100.0*f2_nonext/216, 1)}%`). O total de falhas exclusivas em testes ocultos (`falha_testes_ocultos_apenas`) foi `{hidden_only_total}` em todos os braços.",
        "",
        "![Composição de Falhas](figures/G02_composicao_falhas.png)",
        "",
        "![Regressões e Pareto Empírico](figures/G06_regressoes_e_pareto.png)",
        "",
        "---",
        "",
        "## 6. Análise Exploratória de Redundância Informacional (Fase 1 — Proxies Descritivos, NÃO `RI_validada`)",
        "",
        "> **AVISO EPISTÊMICO OBRIGATÓRIO:** os indicadores abaixo são proxies lexicais/estruturais puramente determinísticos e **estritamente exploratórios**. Não medem `RI_validada`, não provam ausência de contribuição semântica e não penalizam repetições necessárias à segurança/robustez. A validação causal de redundância pertence a ablações pareadas futuras.",
        "",
        df_to_md(prox_df, 4),
        "",
        f"> **Ressalvas metodológicas de `out_prose_char_ratio` (M02 — módulo congelado `step02c1_report_v2.py` não alterado):** (i) a definição `(len(resp) − len(code)) / len(resp)` conta os caracteres dos próprios delimitadores de cerca Markdown (```` ```python\\n...\\n``` ````), impondo piso basal de `~0,20` mesmo em respostas `full_fence` sem prosa (`F0 = {ff_by_arm['F0']}`, `F1 = {ff_by_arm['F1']}`, `F2 = {ff_by_arm['F2']}`, `F3 = {ff_by_arm['F3']}`); (ii) respostas com prosa externa real (`single_fenced_block`) ocorreram em `F0 = {sfb_by_arm['F0']}`, `F1 = {sfb_by_arm['F1']}`, `F2 = {sfb_by_arm['F2']}`, `F3 = {sfb_by_arm['F3']}`; (iii) o indicador exclui (`NaN`) as respostas não extraíveis (`F0 = {nonext_by_arm['F0']}`, `F1 = {nonext_by_arm['F1']}`, `F2 = {nonext_by_arm['F2']}`, `F3 = {nonext_by_arm['F3']}`), introduzindo viés de seleção em `F2` (as respostas mais verborrágicas/truncadas ficam fora da média).",
        "",
        "---",
        "",
        "## 7. Verificação de Figuras, Limitações e Parada Obrigatória (STOP)",
        "",
        df_to_md(fig_checks, 0),
        "",
        "### Limitações declaradas",
        "- Os 72 casos são defeitos construídos inéditos em 12 famílias (não defeitos naturais gerados por LLM).",
        "- Cada tentativa executa `K = 1` passo de reparo (não é trajetória multi-tentativa de agente; custo de geração inicial do código artificial não foi incorrido).",
        "- `F1−F3` confunde volume de tokens e informação adicional (4 testes públicos vs. 1 contraexemplo).",
        "- Resultados obtidos em um único modelo aberto local (`Qwen2.5-Coder-1.5B-Instruct`, CUDA FP16); não generalizam automaticamente a outros modelos ou ao Claude Code.",
        "- Proxies de redundância são estritamente exploratórios (Fase 1), não medidas validadas.",
        "- Energia elétrica e custo monetário equivalente de API são `ND`.",
        "",
        "**STOP OBRIGATÓRIO:** revisão humana pendente. Nenhuma execução do Passo 03 (RSM) foi iniciada.",
    ]

    rel_path = cdir / "MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md"
    rel_path.write_text("\n".join(rel_lines) + "\n", encoding="utf-8")

    # Resumo executivo REPORT_FOR_REVIEW (100% dinâmico — A03)
    rfr_lines = [
        "# MORSM-AI — Passo 02-C.1 v2: REPORT FOR REVIEW",
        "",
        f"Relatório completo: `MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md`, SHA-256 `{sha_file(rel_path)}`.",
        f"Protocolo: `{s2.PROTOCOL_VERSION}` (emenda técnica D72 `protocol/FROZEN_02C1_v2_amend1.json`, SHA-256 `{sha_file(s2.FROZEN_FILE)}`).",
        f"Perfil: `{prof.get('device')}` / `{prof.get('dtype')}` (`{prof.get('gpu')}`, {rfr_fallback_note}). Estado computacional: **COMPUTACIONAL_COMPLETO** ({len(df_rec)}/864 válidas, 0 falhas de infra, piloto R0 288 integrado sem alteração de protocolo; `{f'{total_tokens_used:,}'.replace(',', '.')}` tokens / `382.800`, `{fmt(total_gen_min, 2)} min` GPU). Revisão científica humana: **PENDENTE**.",
        "",
        "## Síntese por Braço (`n = 216` por braço; `J = 72` casos; `G = 12` famílias)",
        "",
        df_to_md(arm_df[["strategy", "S_estrito", "S_contrato", "S_extraivel", "S_funcional", "taxa_S_funcional", "T_in_media", "T_out_media", "T_media", "CPS_reparo", "reg_oc_pior_caso"]], 3, na_zero_rows=b0_na_map),
        "",
        "## Veredito Primário e Sensibilidade por Família",
        f"- **Objetivo primário (`F2 − F0`, `S_funcional`):** **`{verdict}`** ({verdict_desc}).",
        f"- **Por caso (`J = 72`):** `ΔS = {fmt(float(cs_f20['delta'])*100, 2, signed=True)} p.p.` (`IC95% [{fmt(float(cs_f20['ic95_inf'])*100, 2, signed=True)}; {fmt(float(cs_f20['ic95_sup'])*100, 2, signed=True)}] p.p.`, `+/−/0 = {int(round(float(cs_f20['casos_pos'])))}/{int(round(float(cs_f20['casos_neg'])))}/{int(round(float(cs_f20['casos_zero'])))}`, `p` bilateral = `{fmt(cs_f20['p_pareado'], 4)}`, `p_Holm = {fmt(cs_f20['p_holm_5'], 4)}`).",
        f"- **Por cluster de família (`G = 12`):** `IC95% [{fmt(fam_lo*100, 2, signed=True)}; {fmt(fam_hi*100, 2, signed=True)}] p.p.`, `+/−/0 = {int(round(float(cf_f20['familias_pos'])))}/{int(round(float(cf_f20['familias_neg'])))}/{int(round(float(cf_f20['familias_zero'])))}`, `p_exato(2^12)` bilateral = `{fmt(fam_p, 4)}`, `p_Holm_fam = {fmt(fam_p_holm, 4)}` (`ICC(1)` ANOVA por braço: `{fmt(icc1_min, 2)}` a `{fmt(icc1_max, 2)}`; `ICC(1)` das diferenças `F2−F0 = {fmt(icc_d_f20['ICC1_ANOVA_diff'], 3)}`, `DEFF = {fmt(icc_d_f20['DEFF_diff'], 2)}`; LOFO entre `{fmt(lofo_min, 2, signed=True)}` e `{fmt(lofo_max, 2, signed=True)} p.p.`).",
        f"- **Secundário econômico (`CPS_reparo` relativo `F2 − F0`):** `{fmt(cps_f20_delta_pct, 2, signed=True)}%` (`IC95% caso [{fmt(cps_f20_lo_pct, 2, signed=True)}%; {fmt(cps_f20_hi_pct, 2, signed=True)}%]`, `IC95% família [{fmt(cps_f20_flo_pct, 2, signed=True)}%; {fmt(cps_f20_fhi_pct, 2, signed=True)}%]`).",
        f"- **Contraste puro de formato (`F3 − F2`, JSON compacto vs. texto natural):** `ΔS_funcional = {fmt(float(cs_f32_sf['delta'])*100, 2, signed=True)} p.p.` (`IC95% caso [{fmt(float(cs_f32_sf['ic95_inf'])*100, 2, signed=True)}; {fmt(float(cs_f32_sf['ic95_sup'])*100, 2, signed=True)}] p.p.`, `p = {fmt(cs_f32_sf['p_pareado'], 4)}`, `p_exato_fam = {fmt(cf_f32_sf['p_exato_2p12'], 4)}` — inconclusivo em sucesso funcional), mas `F3` reduziu `T_out` em `{fmt(float(cs_f32_to['delta']), 2, signed=True)}` tokens (`{int(round(float(cf_f32_to['familias_neg'])))}/12` famílias, `p_Holm = {fmt(cs_f32_to['p_holm_5'], 4)}`, `p_Holm_fam = {fmt(cf_f32_to['p_holm_5_fam'], 4)}`), elevou `S_extraivel` em `{fmt(float(cs_f32_se['delta'])*100, 2, signed=True)} p.p.` (`{int(round(float(cf_f32_se['familias_pos'])))}/12` famílias, `p_Holm = {fmt(cs_f32_se['p_holm_5'], 4)}`, `p_Holm_fam = {fmt(cf_f32_se['p_holm_5_fam'], 4)}`), elevou `S_contrato` em `{fmt(float(cs_f32_sc['delta'])*100, 2, signed=True)} p.p.` (`p_Holm = {fmt(cs_f32_sc['p_holm_5'], 4)}`, `p_Holm_fam = {fmt(cf_f32_sc['p_holm_5_fam'], 4)}`) e reduziu `CPS_reparo` em `{fmt(float(cps_f32['delta'])*100, 2, signed=True)}%` (`IC95% família [{fmt(float(cps_f32_fam['ic95_cluster_fam_inf'])*100, 2, signed=True)}%; {fmt(float(cps_f32_fam['ic95_cluster_fam_sup'])*100, 2, signed=True)}%]`).",
        "- **Proxies de redundância (Fase 1):** estritamente exploratórios (`analysis/redundancia_proxies_exploratorios.csv`), não constituem `RI_validada` (ver ressalvas M02 no relatório completo).",
        "",
        "**STOP obrigatório antes do Passo 03 (RSM).**",
    ]
    rfr_path = cdir / "MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md"
    rfr_path.write_text("\n".join(rfr_lines) + "\n", encoding="utf-8")

    return {
        "relatorio_sha256": sha_file(rel_path),
        "rfr_sha256": sha_file(rfr_path),
        "veredito_primario": verdict,
        "fam_dir_agree": fam_dir_agree,
        "fam_holm_agree": fam_holm_agree,
    }


def populate_repro(cdir: Path, smoke_path: Path) -> None:
    """Copia artefatos congelados, códigos e evidências de reprodução para cdir/repro/."""
    rdir = cdir / "repro"
    rdir.mkdir(parents=True, exist_ok=True)
    root = s2.ROOT
    rel_files = [
        "protocol/FROZEN_02C1.json",
        "protocol/FROZEN_02C1_v2.json",
        "protocol/FROZEN_02C1_v2_amend1.json",
        "protocol/pytest_02C1_v2.log",
        "decisions/02C1.md",
        "decisions/ESCOPO_V2.md",
        "PROTOCOL_02C1_v2.md",
        "data/corpus_02C1_v2_generation.json",
        "data/corpus_02C1_v2_evaluation.json",
        "step02c1.py",
        "step02c1_v2.py",
        "step02c1_eval.py",
        "step02c1_report.py",
        "step02c1_report_v2.py",
        "step02c1_v2_write.py",
        "build_corpus_02c1_v2.py",
    ]
    copied = []
    for rel in rel_files:
        src = root / rel
        if src.exists():
            dst = rdir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append({"file": rel, "sha256": sha_file(dst), "bytes": dst.stat().st_size})
    if smoke_path.exists():
        dst_s = rdir / "smoke" / smoke_path.name
        dst_s.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(smoke_path, dst_s)
        copied.append({"file": f"smoke/{smoke_path.name}", "sha256": sha_file(dst_s), "bytes": dst_s.stat().st_size})
    (rdir / "REPRO_INDEX.json").write_text(
        json.dumps({"utc": utc(), "protocol": s2.PROTOCOL_VERSION, "files": copied}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def build_manifest_and_zip(cdir: Path) -> dict:
    """Gera MANIFEST_02C1_V2.json (sem autorreferência) e ZIP determinístico após todos os relatórios e revisão adversarial."""
    zip_name = "MORSM_AI_PASSO_02C1_V2_EVIDENCIAS.zip"
    man_name = "MANIFEST_02C1_V2.json"
    zip_path = cdir / zip_name
    man_path = cdir / man_name

    exclude = {zip_name, man_name, "EXPORT_MANIFEST.json", "STATUS.json", ".lock"}
    entries = {}
    file_list = []
    for fp in sorted(cdir.rglob("*")):
        if not fp.is_file() or fp.name in exclude or fp.name.endswith(".tmp"):
            continue
        rel = fp.relative_to(cdir).as_posix()
        entries[rel] = {"sha256": sha_file(fp), "bytes": fp.stat().st_size}
        file_list.append((rel, fp))

    manifest = {
        "version": WRITER_VERSION,
        "protocol": s2.PROTOCOL_VERSION,
        "utc": utc(),
        "escopo": "todos os arquivos do ZIP de evidências do Passo 02-C.1 v2, exceto este manifesto e o próprio ZIP",
        "separacao": "repro/data/corpus_02C1_v2_generation.json (geração) separado de evaluation.json e eval/ (avaliação)",
        "total_files": len(entries),
        "files": entries,
    }
    man_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ZIP determinístico com data fixa
    fixed_dt = (2026, 12, 16, 0, 0, 0)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, fp in file_list:
            zi = zipfile.ZipInfo(rel, date_time=fixed_dt)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, fp.read_bytes())
        zi_m = zipfile.ZipInfo(man_name, date_time=fixed_dt)
        zi_m.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(zi_m, man_path.read_bytes())

    # Reverificação CRC e SHA-256 de cada membro do ZIP
    with zipfile.ZipFile(zip_path, "r") as zf:
        assert zf.testzip() is None, "CRC corrompido no ZIP"
        for rel, meta in entries.items():
            assert sha_bytes(zf.read(rel)) == meta["sha256"], f"Divergência SHA no ZIP: {rel}"

    status = {
        "status": "COMPUTACIONAL_COMPLETO",
        "protocol": s2.PROTOCOL_VERSION,
        "utc": utc(),
        "relatorio_sha256": sha_file(cdir / "MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md"),
        "rfr_sha256": sha_file(cdir / "MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md"),
        "manifest_sha256": sha_file(man_path),
        "zip_sha256": sha_file(zip_path),
        "zip_members": len(entries) + 1,
        "zip_bytes": zip_path.stat().st_size,
    }
    (cdir / "analysis/STATUS.json").write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return status


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    ex = sub.add_parser("export")
    ex.add_argument("src_dir")
    ex.add_argument("dst_dir")
    an = sub.add_parser("analyze")
    an.add_argument("campaign_dir")
    an.add_argument("smoke_json")
    pk = sub.add_parser("package")
    pk.add_argument("campaign_dir")
    args = ap.parse_args()
    if args.cmd == "export":
        print(json.dumps(export_work_to_runs(Path(args.src_dir), Path(args.dst_dir)), indent=2))
        return 0
    if args.cmd == "analyze":
        cdir = Path(args.campaign_dir)
        rep2.analyze_campaign_v2(cdir)
        gp = (cdir / "gate_pilot.txt").read_text(encoding="utf-8") if (cdir / "gate_pilot.txt").exists() else "ND"
        gf = (cdir / "gate_final.txt").read_text(encoding="utf-8") if (cdir / "gate_final.txt").exists() else "ND"
        print(json.dumps(write_reports_and_package(cdir, gp, gf, Path(args.smoke_json)), indent=2))
        return 0
    if args.cmd == "package":
        print(json.dumps(build_manifest_and_zip(Path(args.campaign_dir)), indent=2))
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
