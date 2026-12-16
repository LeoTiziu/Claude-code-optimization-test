"""Análise determinística de poder, precisão e orçamento para o Passo 02-C.1 (sem LLM).

Simula o desenho pareado blocado por caso sob cenários conservadores de tamanho de efeito,
heterogeneidade entre casos/famílias e correlação intra-caso entre braços, calibrando:
1. Precisão (semi-largura esperada do IC95% bootstrap/pareado em ΔS_funcional) vs. J casos.
2. Poder estatístico para o contraste primário F2 − F0 em:
   - Diferença de sucesso funcional ΔS_funcional ∈ {0, +0.10, +0.15, +0.20};
   - Não inferioridade de qualidade (IC95%_inf(ΔS_funcional) > -0.05) combinada com
     redução economicamente relevante de CPS_reparo (ΔCPS/CPS_F0 <= -0.10 e <= -0.15).
3. Cenários de orçamento (Baixo J=24, Médio/Recomendado J=48, Alto J=72) em GPU CUDA FP16 e CPU FP32.

Gera CSVs, JSON resumo e figuras PNG+SVG de planejamento em runs/planning_02C1_cpu/.
Nenhuma chamada de modelo nem dados gerados por IA.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "runs" / "planning_02C1_cpu"

SEED = 20261221
N_SIM = 1000
B_BOOT = 400  # bootstrap interno por simulação (determinístico e rápido)


def simulate_paired_scenario(
    rng: np.random.Generator,
    J: int,
    R: int,
    p0: float,
    delta_s: float,
    mean_t0: float = 141.0,
    mean_t2: float = 195.0,
    sigma_case_logit: float = 1.15,
    rho_arm: float = 0.50,
    ni_margin: float = -0.05,
    cps_target_reduction: float = -0.10,
    n_sim: int = N_SIM,
) -> dict:
    """Simula n_sim campanhas pareadas por caso (J casos, R sementes/caso) respeitando a
    identidade física de custo: CPS_F2 / CPS_F0 = (T_F2 / T_F0) / (S_F2 / S_F0).

    Com T_F0 ~ 141 e T_F2 ~ 195 (acréscimo real ~ +54 tokens do diagnóstico compacto),
    o ponto de equilíbrio (CPS_F2 = CPS_F0) exige p2 / p0 ≈ 1,383.
    """
    p2 = min(0.95, max(0.05, p0 + delta_s))
    logit0 = math.log(p0 / (1.0 - p0))
    logit2 = math.log(p2 / (1.0 - p2))

    # Variância do efeito específico braço x caso (calibra heterogeneidade realista)
    sigma_spec = sigma_case_logit * math.sqrt(max(0.0, (1.0 - rho_arm) / max(rho_arm, 0.05))) * 0.50

    implied_cps_ratio = (mean_t2 / p2) / (mean_t0 / p0)

    reject_sup = 0
    pass_ni = 0
    pass_cps_10 = 0
    pass_composite = 0
    half_widths_s = []
    half_widths_cps_pct = []
    cps_nd_count = 0

    boot_idx = rng.integers(0, J, size=(B_BOOT, J))

    for _ in range(n_sim):
        u = rng.normal(0.0, sigma_case_logit, size=J)
        v0 = rng.normal(0.0, sigma_spec, size=J)
        v2 = rng.normal(0.0, sigma_spec, size=J)

        prob0 = 1.0 / (1.0 + np.exp(-(logit0 + u + v0)))
        prob2 = 1.0 / (1.0 + np.exp(-(logit2 + u + v2)))

        # R repetições binomiais por caso
        s0_case = rng.binomial(R, prob0) / R
        s2_case = rng.binomial(R, prob2) / R
        diff_s = s2_case - s0_case

        # Tokens por caso (soma de R repetições)
        t0_case = np.maximum(90.0, rng.normal(mean_t0, 14.0, size=J)) * R
        t2_case = np.maximum(130.0, rng.normal(mean_t2, 24.0, size=J)) * R
        s0_sum_case = s0_case * R
        s2_sum_case = s2_case * R

        # Bootstrap pareado por caso
        b_diff_s = diff_s[boot_idx].mean(axis=1)
        lo_s, hi_s = np.percentile(b_diff_s, [2.5, 97.5])
        half_widths_s.append(0.5 * (hi_s - lo_s))

        if lo_s > 0.0:
            reject_sup += 1
        is_ni = lo_s > ni_margin
        if is_ni:
            pass_ni += 1

        # Razão de somas para CPS em cada reamostra bootstrap
        b_s0 = s0_sum_case[boot_idx].sum(axis=1)
        b_s2 = s2_sum_case[boot_idx].sum(axis=1)
        b_t0 = t0_case[boot_idx].sum(axis=1)
        b_t2 = t2_case[boot_idx].sum(axis=1)

        valid = (b_s0 > 0) & (b_s2 > 0)
        if valid.sum() < B_BOOT * 0.9:
            cps_nd_count += 1
            continue
        cps0_b = b_t0[valid] / b_s0[valid]
        cps2_b = b_t2[valid] / b_s2[valid]
        rel_cps_b = (cps2_b - cps0_b) / cps0_b
        lo_c, hi_c = np.percentile(rel_cps_b, [2.5, 97.5])
        half_widths_cps_pct.append(0.5 * (hi_c - lo_c) * 100.0)

        # Critério econômico conservador: estimativa pontual <= -10% e IC95%_sup < 0%
        obs_s0 = s0_sum_case.sum()
        obs_s2 = s2_sum_case.sum()
        if obs_s0 > 0 and obs_s2 > 0:
            obs_rel = ((t2_case.sum() / obs_s2) - (t0_case.sum() / obs_s0)) / (t0_case.sum() / obs_s0)
            is_cps_ok = (hi_c < 0.0) and (obs_rel <= cps_target_reduction)
            if is_cps_ok:
                pass_cps_10 += 1
            if is_ni and is_cps_ok:
                pass_composite += 1

    return {
        "J": J,
        "R": R,
        "tentativas_4bracos": J * 4 * R,
        "p0": p0,
        "delta_s": delta_s,
        "p2": round(p2, 4),
        "mean_t0": mean_t0,
        "mean_t2": mean_t2,
        "implied_cps_ratio": round(implied_cps_ratio, 4),
        "implied_cps_delta_pct": round((implied_cps_ratio - 1.0) * 100.0, 2),
        "sigma_case_logit": sigma_case_logit,
        "rho_arm": rho_arm,
        "n_sim": n_sim,
        "poder_superioridade_S": round(reject_sup / n_sim, 4),
        "poder_nao_inferioridade_S_m5pp": round(pass_ni / n_sim, 4),
        "poder_reducao_CPS_10pct": round(pass_cps_10 / n_sim, 4),
        "poder_objetivo_composto": round(pass_composite / n_sim, 4),
        "semi_largura_IC95_S_pp": round(float(np.mean(half_widths_s)) * 100.0, 2),
        "semi_largura_IC95_CPS_pct": round(float(np.mean(half_widths_cps_pct)), 2) if half_widths_cps_pct else None,
        "simulacoes_CPS_ND": cps_nd_count,
    }


def build_budget_table() -> list[dict]:
    """Orçamento realista calibrado nos tempos e tokens observados no 02-C local (RTX 5070 Laptop)."""
    # Referência empírica 02-C CUDA: média 198,35 tokens/tentativa (T_in+T_out entre F0..F3), 0,69 s/tentativa GPU.
    # Margem de segurança +25% em tokens (famílias novas ligeiramente maiores) e +30% em latência.
    # Fallback CPU FP32 estimado conservadoramente em ~18-25x o tempo GPU (ND exato até smoke CPU dedicado).
    avg_tokens = 240
    max_tokens_cap = 450  # teto superior conservador (prompt máx ~320 + max_new_tokens 128)
    gpu_sec_per_trial = 0.90
    cpu_sec_per_trial_est = 20.0

    scenarios = [
        ("Baixo", 24, 3, 96, "Mínimo exploratório; semi-largura IC95%(ΔS) ~ ±16–18 p.p."),
        ("Médio (Recomendado)", 48, 3, 192, "Equilíbrio custo/precisão: semi-largura ~ ±11–13 p.p., poder >= 80% para ΔS=+20 p.p. e NI sob ΔS>=+10 p.p."),
        ("Alto (J=72, R=3)", 72, 3, 288, "Alta precisão (~ ±9–10 p.p.), exige +24 casos novos adicionais."),
        ("Alto (J=48, R=5)", 48, 5, 192, "Mais sementes no mesmo J=48; ganho marginal menor em precisão entre casos."),
    ]
    rows = []
    for name, J, R, pilot_n, note in scenarios:
        total_n = J * 4 * R
        rows.append({
            "cenario": name,
            "J_casos": J,
            "R_sementes": R,
            "bracos": 4,
            "piloto_R0_tentativas": pilot_n,
            "tentativas_totais": total_n,
            "tokens_esperados_total": total_n * avg_tokens,
            "tokens_teto_maximo": total_n * max_tokens_cap,
            "tempo_gpu_estimado_min": round(total_n * gpu_sec_per_trial / 60.0, 2),
            "tempo_cpu_fallback_estimado_min": round(total_n * cpu_sec_per_trial_est / 60.0, 1),
            "vram_pico_esperada_gb": 3.2,
            "ram_estimada_gb": 6.0,
            "disco_evidencias_mb": round(total_n * 0.08 + 5.0, 1),
            "custo_api_externa_usd": 0.0,
            "nota": note,
        })
    return rows


def generate_figures(sim_rows: list[dict]):
    fig_dir = OUT_DIR / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    # P01: Poder de superioridade em S e semi-largura IC95% vs J (R=3)
    r3 = [r for r in sim_rows if r["R"] == 3]

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=150)
    ax1, ax2 = axes
    for ds, color, marker in [(0.10, "#1f77b4", "o"), (0.15, "#ff7f0e", "s"), (0.20, "#2ca02c", "^"), (0.25, "#9467bd", "D")]:
        sub = sorted([r for r in r3 if abs(r["delta_s"] - ds) < 1e-9], key=lambda x: x["J"])
        ax1.plot([x["J"] for x in sub], [x["poder_superioridade_S"] * 100 for x in sub], marker=marker, color=color, linewidth=2, label=f"ΔS = +{int(ds*100)} p.p.")
    ax1.axhline(80, color="gray", linestyle="--", linewidth=1, label="Referência 80%")
    ax1.axvline(48, color="#d62728", linestyle=":", linewidth=1.4, label="J = 48 (recomendado)")
    ax1.set_title("Poder para superioridade em S_funcional (F2 − F0, R = 3)")
    ax1.set_xlabel("Número de casos pareados (J)")
    ax1.set_ylabel("Poder estimado (%)")
    ax1.set_ylim(0, 105)
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8)

    sub_hw = sorted([r for r in r3 if abs(r["delta_s"] - 0.15) < 1e-9], key=lambda x: x["J"])
    ax2.plot([x["J"] for x in sub_hw], [x["semi_largura_IC95_S_pp"] for x in sub_hw], marker="D", color="#9467bd", linewidth=2, label="Semi-largura média IC95% (R=3)")
    sub_r5 = sorted([r for r in sim_rows if r["R"] == 5 and abs(r["delta_s"] - 0.15) < 1e-9], key=lambda x: x["J"])
    if sub_r5:
        ax2.scatter([x["J"] for x in sub_r5], [x["semi_largura_IC95_S_pp"] for x in sub_r5], color="#8c564b", s=55, zorder=5, label="J=48, R=5 (retorno marginal)")
    ax2.axvline(12, color="gray", linestyle="--", linewidth=1, label="J = 12 (02-C histórico)")
    ax2.axvline(48, color="#d62728", linestyle=":", linewidth=1.4, label="J = 48 (recomendado)")
    ax2.set_title("Precisão esperada em ΔS_funcional (semi-largura IC95%)")
    ax2.set_xlabel("Número de casos pareados (J)")
    ax2.set_ylabel("Semi-largura do IC95% (p.p.)")
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=8)

    fig.suptitle("Planejamento 02-C.1 — Simulação Determinística de Poder e Precisão (sem LLM, n_sim = 1000)", fontsize=11)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"P01_poder_precisao_02C1.{ext}")
    plt.close(fig)

    # P02: Poder de Não Inferioridade (ΔS > -5 p.p.) e Objetivo Composto (NI + CPS <= -10%) vs J
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=150)
    ax1, ax2 = axes
    for ds, color, marker in [(0.00, "#7f7f7f", "x"), (0.10, "#1f77b4", "o"), (0.15, "#ff7f0e", "s"), (0.20, "#2ca02c", "^"), (0.25, "#9467bd", "D")]:
        sub = sorted([r for r in r3 if abs(r["delta_s"] - ds) < 1e-9], key=lambda x: x["J"])
        if sub:
            cps_d = sub[0]["implied_cps_delta_pct"]
            ax1.plot([x["J"] for x in sub], [x["poder_nao_inferioridade_S_m5pp"] * 100 for x in sub], marker=marker, color=color, linewidth=2, label=f"ΔS={ds*100:+.0f} p.p.")
            ax2.plot([x["J"] for x in sub], [x["poder_objetivo_composto"] * 100 for x in sub], marker=marker, color=color, linewidth=2, label=f"ΔS={ds*100:+.0f} p.p. (CPS {cps_d:+.1f}%)")
    for ax in (ax1, ax2):
        ax.axhline(80, color="gray", linestyle="--", linewidth=1)
        ax.axvline(48, color="#d62728", linestyle=":", linewidth=1.4, label="J = 48 (recomendado)")
        ax.set_xlabel("Número de casos pareados (J)")
        ax.set_ylim(-2, 105)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=7.8)
    ax1.set_title("Poder para Não Inferioridade: IC95%_inf(ΔS) > −5 p.p.")
    ax1.set_ylabel("Poder estimado (%)")
    ax2.set_title("Objetivo composto: NI ∧ redução CPS ≥ 10% (T_F0=141, T_F2=195)")
    ax2.set_ylabel("Probabilidade de aprovação composta (%)")
    fig.suptitle("Planejamento 02-C.1 — Identidade Física de Custo por Sucesso (p0 = 0,40; break-even ΔS ≈ +15,3 p.p.)", fontsize=10.5)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"P02_poder_cps_ni_02C1.{ext}")
    plt.close(fig)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    sim_rows = []
    # Grade física realista (p0 = 0,40; T_F0 = 141; T_F2 = 195 -> break-even ΔS = +15,3 p.p.)
    grid_ds = [0.00, 0.10, 0.15, 0.20, 0.25]
    for J in (12, 24, 36, 48, 64, 72):
        for ds in grid_ds:
            sim_rows.append(simulate_paired_scenario(rng, J=J, R=3, p0=0.40, delta_s=ds))

    # Sensibilidade R=5 em J=48
    for ds in (0.10, 0.15, 0.20, 0.25):
        sim_rows.append(simulate_paired_scenario(rng, J=48, R=5, p0=0.40, delta_s=ds))

    # Gravar CSVs
    sim_csv = OUT_DIR / "power_precision_scenarios.csv"
    with sim_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sim_rows[0].keys()))
        w.writeheader()
        w.writerows(sim_rows)

    budget_rows = build_budget_table()
    bud_csv = OUT_DIR / "budget_scenarios.csv"
    with bud_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(budget_rows[0].keys()))
        w.writeheader()
        w.writerows(budget_rows)

    generate_figures(sim_rows)

    summary = {
        "protocol_target": "02C1-local-1.0.0",
        "seed": SEED,
        "n_sim": N_SIM,
        "b_boot": B_BOOT,
        "physical_cost_identity": {
            "mean_t0": 141.0,
            "mean_t2": 195.0,
            "token_ratio_t2_t0": round(195.0 / 141.0, 4),
            "p0_baseline": 0.40,
            "breakeven_p2": round(0.40 * (195.0 / 141.0), 4),
            "breakeven_delta_s_pp": round((0.40 * (195.0 / 141.0) - 0.40) * 100.0, 2),
        },
        "recommended_design": {"J": 48, "R": 3, "strategies": 4, "total_attempts": 576, "pilot_R0": 192},
        "recommended_metrics": [r for r in sim_rows if r["J"] == 48 and r["R"] == 3],
        "budget_scenarios": budget_rows,
        "note": "Simulação determinística de planejamento (sem LLM). Não constitui resultado experimental.",
    }
    sum_json = OUT_DIR / "power_precision_summary.json"
    sum_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Manifesto dos artefatos de planejamento
    man = {}
    for p in sorted(OUT_DIR.rglob("*")):
        if p.is_file() and p.name != "PLANNING_MANIFEST.json":
            rel = p.relative_to(OUT_DIR).as_posix()
            man[rel] = {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    (OUT_DIR / "PLANNING_MANIFEST.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("POWER_SIM_OK:", len(sim_rows), "scenarios; figures generated in", OUT_DIR / "figures")
    for r in summary["recommended_metrics"]:
        print(
            f"  J=48 R=3 ds={r['delta_s']:+.2f} implied_cps={r['implied_cps_delta_pct']:+.1f}% | "
            f"pow_sup={r['poder_superioridade_S']:.3f} pow_NI={r['poder_nao_inferioridade_S_m5pp']:.3f} "
            f"pow_comp={r['poder_objetivo_composto']:.3f} hw_S=+/-{r['semi_largura_IC95_S_pp']:.1f}pp hw_CPS=+/-{r['semi_largura_IC95_CPS_pct']:.1f}%"
        )


if __name__ == "__main__":
    main()
