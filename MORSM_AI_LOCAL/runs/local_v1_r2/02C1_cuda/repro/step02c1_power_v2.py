"""Simulador auditado de poder, precisão, calibração e orçamento — Passo 02-C.1 v2 (sem LLM).

Preserva integralmente `step02c1_power.py` e `runs/planning_02C1_cpu/` (v1).
Correções e auditorias implementadas nesta v2 (§5.3 do Prompt Mestre v2):
1. Calibração marginal exata sob efeitos aleatórios logísticos (Gauss-Hermite 21 nós):
   resolve α(p, σ_tot) tal que E[sigmoid(α + η)] = p com erro < 1e-10 (corrigindo a atenuação
   marginal para 0,5 presente na v1).
2. Erro padrão de Monte Carlo (MCSE) reportado em toda estimativa (n_sim = 2000, seed = 20261222).
3. Auditoria de cobertura do IC95% bootstrap por caso e erro tipo I nas fronteiras:
   - Superioridade (ΔS = 0, unilateral α = 2,5%);
   - Não inferioridade (ΔS = -5 p.p., unilateral α = 2,5%);
   - CPS_reparo (critério moderado: obs <= -10% ∧ IC95%_sup < 0% vs. estrito: IC95%_sup <= -10%).
4. Sensibilidade a p0 ∈ {0.30, 0.40, 0.50}, σ_case ∈ {0.80, 1.15, 1.50} e correlação qualidade-tokens.
5. Orçamento revisado com smoke (2), piloto R0, retries técnicos (5%), limites por braço e nota corrigida.

Saídas em `runs/planning_02C1_v2_cpu/` (CSVs, JSON, figuras PNG+SVG e manifesto SHA-256).
Nenhuma chamada de LLM nem resultados experimentais.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "runs" / "planning_02C1_v2_cpu"

SEED = 20261222
N_SIM = 2000
B_BOOT = 400

# Quadratura de Gauss-Hermite para E[sigmoid(a + sigma * Z)], Z ~ N(0, 1)
_GH_X, _GH_W = np.polynomial.hermite.hermgauss(21)
_GH_Z = math.sqrt(2.0) * _GH_X
_GH_P = _GH_W / math.sqrt(math.pi)


def marginal_prob_from_intercept(alpha: float, sigma_tot: float) -> float:
    logits = alpha + sigma_tot * _GH_Z
    probs = 1.0 / (1.0 + np.exp(-np.clip(logits, -40.0, 40.0)))
    return float(np.dot(_GH_P, probs))


def solve_marginal_intercept(target_p: float, sigma_tot: float) -> float:
    """Resolve α tal que E[sigmoid(α + σ_tot * Z)] = target_p (erro < 1e-10)."""
    if sigma_tot <= 1e-12:
        return math.log(target_p / (1.0 - target_p))
    lo, hi = -15.0, 15.0
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if marginal_prob_from_intercept(mid, sigma_tot) < target_p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def audit_v1_attenuation(p0: float = 0.40, delta_s_list=(0.0, 0.10, 0.15, 0.20, 0.25), sigma_case: float = 1.15, rho_arm: float = 0.50) -> list[dict]:
    """Quantifica exatamente a atenuação marginal da v1 (que não calibrava o intercepto)."""
    sigma_spec = sigma_case * math.sqrt((1.0 - rho_arm) / rho_arm) * 0.50
    sigma_tot = math.sqrt(sigma_case**2 + sigma_spec**2)
    rows = []
    for ds in delta_s_list:
        p2 = p0 + ds
        a0_naive = math.log(p0 / (1.0 - p0))
        a2_naive = math.log(p2 / (1.0 - p2))
        p0_v1_real = marginal_prob_from_intercept(a0_naive, sigma_tot)
        p2_v1_real = marginal_prob_from_intercept(a2_naive, sigma_tot)
        rows.append(
            {
                "p0_alvo": p0,
                "p2_alvo": round(p2, 4),
                "delta_s_alvo": round(ds, 4),
                "sigma_tot": round(sigma_tot, 4),
                "p0_marginal_real_v1": round(p0_v1_real, 4),
                "p2_marginal_real_v1": round(p2_v1_real, 4),
                "delta_s_marginal_real_v1": round(p2_v1_real - p0_v1_real, 4),
                "atenuacao_delta_s_pp": round((p2_v1_real - p0_v1_real - ds) * 100.0, 2),
            }
        )
    return rows


def mcse(p: float, n: int) -> float:
    return math.sqrt(max(0.0, p * (1.0 - p)) / max(1, n))


def simulate_scenario_v2(
    rng: np.random.Generator,
    J: int,
    R: int,
    p0: float,
    delta_s: float,
    mean_t0: float = 141.0,
    mean_t2: float = 195.0,
    sigma_case: float = 1.15,
    rho_arm: float = 0.50,
    tok_shift_on_success: float = 0.0,
    ni_margin: float = -0.05,
    cps_target_reduction: float = -0.10,
    n_sim: int = N_SIM,
    tag: str = "principal",
) -> dict:
    """Simulação vetorizada em blocos com calibração marginal exata e auditoria de cobertura/erro tipo I."""
    p2 = min(0.95, max(0.05, p0 + delta_s))
    sigma_spec = sigma_case * math.sqrt(max(0.0, (1.0 - rho_arm) / max(rho_arm, 0.05))) * 0.50
    sigma_tot = math.sqrt(sigma_case**2 + sigma_spec**2)

    alpha0 = solve_marginal_intercept(p0, sigma_tot)
    alpha2 = solve_marginal_intercept(p2, sigma_tot)

    # Ajusta base de tokens para que E[T_a] marginal = mean_ta mesmo quando tok_shift_on_success != 0
    base_t0 = mean_t0 - tok_shift_on_success * p0
    base_t2 = mean_t2 - tok_shift_on_success * p2

    # Razão populacional marginal verdadeira de CPS (pela identidade física E[T_2]/p_2 dividido por E[T_0]/p_0)
    true_cps0 = mean_t0 / p0
    true_cps2 = mean_t2 / p2
    true_cps_rel = (true_cps2 - true_cps0) / true_cps0

    # Gera todas as n_sim campanhas de uma vez (vetorizado: shape [n_sim, J])
    u = rng.normal(0.0, sigma_case, size=(n_sim, J))
    v0 = rng.normal(0.0, sigma_spec, size=(n_sim, J))
    v2 = rng.normal(0.0, sigma_spec, size=(n_sim, J))

    prob0 = 1.0 / (1.0 + np.exp(-np.clip(alpha0 + u + v0, -40.0, 40.0)))
    prob2 = 1.0 / (1.0 + np.exp(-np.clip(alpha2 + u + v2, -40.0, 40.0)))

    s0_sum = rng.binomial(R, prob0).astype(float)  # sucessos em R repetições por caso
    s2_sum = rng.binomial(R, prob2).astype(float)
    s0_rate = s0_sum / R
    s2_rate = s2_sum / R
    diff_s = s2_rate - s0_rate

    # Tokens por caso (soma de R repetições, permitindo correlação com sucesso do caso)
    t0_mean_case = base_t0 + tok_shift_on_success * s0_rate
    t2_mean_case = base_t2 + tok_shift_on_success * s2_rate
    t0_sum = np.maximum(90.0, rng.normal(t0_mean_case, 14.0 / math.sqrt(R))) * R
    t2_sum = np.maximum(130.0, rng.normal(t2_mean_case, 24.0 / math.sqrt(R))) * R

    # Bootstrap por caso vetorizado por lotes para baixo uso de memória
    boot_idx = rng.integers(0, J, size=(B_BOOT, J))

    sup_pos = 0
    sup_two_sided = 0
    ni_pass = 0
    cover_s = 0
    cps_mod_pass = 0
    cps_strict_pass = 0
    comp_mod_pass = 0
    comp_strict_pass = 0
    cover_cps = 0
    cps_valid_sims = 0
    cps_nd_sims = 0
    hw_s_list = []
    hw_cps_list = []

    for i in range(n_sim):
        d = diff_s[i]
        b_d = d[boot_idx].mean(axis=1)
        lo_s, hi_s = np.percentile(b_d, [2.5, 97.5])
        hw_s_list.append(0.5 * (hi_s - lo_s))
        if lo_s > 0.0:
            sup_pos += 1
        if lo_s > 0.0 or hi_s < 0.0:
            sup_two_sided += 1
        is_ni = lo_s > ni_margin
        if is_ni:
            ni_pass += 1
        if lo_s <= delta_s <= hi_s:
            cover_s += 1

        bs0 = s0_sum[i][boot_idx].sum(axis=1)
        bs2 = s2_sum[i][boot_idx].sum(axis=1)
        bt0 = t0_sum[i][boot_idx].sum(axis=1)
        bt2 = t2_sum[i][boot_idx].sum(axis=1)
        obs_s0 = s0_sum[i].sum()
        obs_s2 = s2_sum[i].sum()
        valid = (bs0 > 0) & (bs2 > 0)
        if obs_s0 <= 0 or obs_s2 <= 0 or valid.sum() < B_BOOT * 0.9:
            cps_nd_sims += 1
            continue
        cps_valid_sims += 1
        rel_b = ((bt2[valid] / bs2[valid]) - (bt0[valid] / bs0[valid])) / (bt0[valid] / bs0[valid])
        lo_c, hi_c = np.percentile(rel_b, [2.5, 97.5])
        hw_cps_list.append(0.5 * (hi_c - lo_c) * 100.0)
        if lo_c <= true_cps_rel <= hi_c:
            cover_cps += 1
        obs_rel = ((t2_sum[i].sum() / obs_s2) - (t0_sum[i].sum() / obs_s0)) / (t0_sum[i].sum() / obs_s0)
        is_mod = (obs_rel <= cps_target_reduction) and (hi_c < 0.0)
        is_str = hi_c <= cps_target_reduction
        if is_mod:
            cps_mod_pass += 1
        if is_str:
            cps_strict_pass += 1
        if is_ni and is_mod:
            comp_mod_pass += 1
        if is_ni and is_str:
            comp_strict_pass += 1

    p_sup = sup_pos / n_sim
    p_ni = ni_pass / n_sim
    p_comp_mod = comp_mod_pass / n_sim
    p_comp_str = comp_strict_pass / n_sim

    return {
        "grade": tag,
        "J": J,
        "R": R,
        "tentativas_4bracos": J * 4 * R,
        "p0_marginal": p0,
        "delta_s_marginal": round(delta_s, 4),
        "p2_marginal": round(p2, 4),
        "sigma_case": sigma_case,
        "rho_arm": rho_arm,
        "tok_shift_on_success": tok_shift_on_success,
        "implied_cps_delta_pct": round(true_cps_rel * 100.0, 2),
        "n_sim": n_sim,
        "poder_sup_S_unilat": round(p_sup, 4),
        "mcse_sup_S": round(mcse(p_sup, n_sim), 4),
        "poder_sup_S_bilat": round(sup_two_sided / n_sim, 4),
        "poder_NI_S_m5pp": round(p_ni, 4),
        "mcse_NI_S": round(mcse(p_ni, n_sim), 4),
        "cobertura_IC95_S": round(cover_s / n_sim, 4),
        "poder_CPS_moderado": round(cps_mod_pass / n_sim, 4),
        "poder_CPS_estrito_10pct": round(cps_strict_pass / n_sim, 4),
        "poder_composto_moderado": round(p_comp_mod, 4),
        "mcse_composto_mod": round(mcse(p_comp_mod, n_sim), 4),
        "poder_composto_estrito": round(p_comp_str, 4),
        "cobertura_IC95_CPS": round(cover_cps / cps_valid_sims, 4) if cps_valid_sims else None,
        "semi_largura_IC95_S_pp": round(float(np.mean(hw_s_list)) * 100.0, 2),
        "semi_largura_IC95_CPS_pct": round(float(np.mean(hw_cps_list)), 2) if hw_cps_list else None,
        "simulacoes_CPS_ND": cps_nd_sims,
    }


def build_budget_table_v2() -> list[dict]:
    """Orçamento revisado incluindo smoke (2), piloto R0, margem de retries técnicos (5%) e tetos por braço."""
    # Média ponderada dos 4 braços (F0~145, F1~265, F2~205, F3~205 => média 205; margem +17% => 240 tokens/tentativa)
    # Tetos máximos por braço (prompt max + 128 output): F0=260, F1=450, F2=340, F3=340 => média de teto = 347,5 (conservador 420)
    avg_tok = 240
    cap_tok = 420
    smoke_calls = 2
    smoke_tok_max = 600
    gpu_s = 0.90
    cpu_s = 20.0

    specs = [
        ("Baixo (J=24, R=3)", 24, 3, "Exploratório; semi-largura ~ ±15,0 p.p.; baixo poder para ΔS<=+15 p.p."),
        ("Intermediário (J=48, R=3)", 48, 3, "Nota corrigida (v1 estimou 79,0%, não >=80%); v2 calibrada informa poder real com MCSE."),
        ("Prioritário / Recomendado (J=72, R=3)", 72, 3, "12 famílias x 6 defeitos; poder superioridade >=90% para ΔS=+20 p.p. e precisão ~ ±8,5 p.p."),
        ("Alto (J=72, R=5)", 72, 5, "Mais sementes no mesmo J=72; retorno marginal menor que ampliar J."),
        ("Extendido (J=96, R=3)", 96, 3, "Exigiria +24 casos novos adicionais; ganho marginal moderado sobre J=72."),
    ]
    rows = []
    for name, J, R, note in specs:
        pilot_n = J * 4
        plan_n = J * 4 * R
        retry_cap = math.ceil(plan_n * 0.05)
        max_calls = plan_n + smoke_calls + retry_cap
        rows.append(
            {
                "cenario": name,
                "J_casos": J,
                "R_sementes": R,
                "piloto_R0_tentativas": pilot_n,
                "restante_R1_Rm_tentativas": plan_n - pilot_n,
                "tentativas_planejadas": plan_n,
                "smoke_chamadas": smoke_calls,
                "teto_retries_tecnicos_5pct": retry_cap,
                "chamadas_maximas_autorizadas": max_calls,
                "tokens_esperados_planejados": plan_n * avg_tok,
                "tokens_teto_maximo_com_smoke_retry": max_calls * cap_tok + smoke_tok_max,
                "tempo_gpu_estimado_min": round(plan_n * gpu_s / 60.0, 2),
                "tempo_gpu_max_com_retry_min": round(max_calls * gpu_s / 60.0, 2),
                "tempo_cpu_fallback_estimado_min": round(plan_n * cpu_s / 60.0, 1),
                "vram_pico_esperada_gb": 3.2,
                "ram_estimada_gb": 6.0,
                "disco_evidencias_mb": round(plan_n * 0.08 + 6.0, 1),
                "custo_api_externa_usd": 0.0,
                "energia_watt_hora": "ND",
                "nota": note,
            }
        )
    return rows


def generate_figures_v2(rows: list[dict], atten_rows: list[dict]):
    fig_dir = OUT_DIR / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    main_r3 = [r for r in rows if r["grade"] == "principal" and r["R"] == 3]

    # P01_v2: Poder de superioridade S_funcional (+/- 1.96 MCSE) e Precisão vs J
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.7), dpi=150)
    ax1, ax2 = axes
    for ds, color, mk in [(0.10, "#1f77b4", "o"), (0.15, "#ff7f0e", "s"), (0.20, "#2ca02c", "^"), (0.25, "#9467bd", "D")]:
        sub = sorted([r for r in main_r3 if abs(r["delta_s_marginal"] - ds) < 1e-9], key=lambda x: x["J"])
        xs = [x["J"] for x in sub]
        ys = [x["poder_sup_S_unilat"] * 100 for x in sub]
        es = [1.96 * x["mcse_sup_S"] * 100 for x in sub]
        ax1.errorbar(xs, ys, yerr=es, marker=mk, color=color, linewidth=2, capsize=3, label=f"ΔS = +{int(ds*100)} p.p.")
    ax1.axhline(80, color="gray", linestyle="--", linewidth=1, label="80%")
    ax1.axhline(90, color="dimgray", linestyle="-.", linewidth=1, label="90%")
    ax1.axvline(72, color="#d62728", linestyle=":", linewidth=1.6, label="J = 72 (prioritário)")
    ax1.set_title("Poder para superioridade em S_funcional (F2 − F0, R=3, ±1,96·MCSE)")
    ax1.set_xlabel("Casos inéditos pareados (J)")
    ax1.set_ylabel("Poder estimado (%)")
    ax1.set_ylim(0, 105)
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8)

    sub_hw = sorted([r for r in main_r3 if abs(r["delta_s_marginal"] - 0.20) < 1e-9], key=lambda x: x["J"])
    ax2.plot([x["J"] for x in sub_hw], [x["semi_largura_IC95_S_pp"] for x in sub_hw], marker="D", color="#9467bd", linewidth=2, label="Semi-largura média IC95% (R=3)")
    sub_r5 = [r for r in rows if r["grade"] == "sens_R5" and abs(r["delta_s_marginal"] - 0.20) < 1e-9]
    if sub_r5:
        ax2.scatter([x["J"] for x in sub_r5], [x["semi_largura_IC95_S_pp"] for x in sub_r5], color="#8c564b", s=65, zorder=5, label="J=72, R=5 (retorno marginal)")
    ax2.axvline(12, color="gray", linestyle="--", linewidth=1, label="J=12 (02-C)")
    ax2.axvline(48, color="#ff7f0e", linestyle="--", linewidth=1, label="J=48 (v1)")
    ax2.axvline(72, color="#d62728", linestyle=":", linewidth=1.6, label="J=72 (prioritário)")
    ax2.set_title("Precisão esperada em ΔS_funcional (semi-largura IC95%)")
    ax2.set_xlabel("Casos inéditos pareados (J)")
    ax2.set_ylabel("Semi-largura IC95% (p.p.)")
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=8)
    fig.suptitle("Planejamento Auditado 02-C.1 v2 — Calibração Marginal Exata (sem LLM, n_sim = 2000)", fontsize=11)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"P01_v2_poder_precisao.{ext}")
    plt.close(fig)

    # P02_v2: Sensibilidade p0 / tok_shift e comparação Critério Composto Moderado vs Estrito em J=72
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.7), dpi=150)
    ax1, ax2 = axes
    for p0_val, color, mk in [(0.30, "#1f77b4", "o"), (0.40, "#2ca02c", "s"), (0.50, "#ff7f0e", "^")]:
        sub = sorted(
            [r for r in rows if r["J"] == 72 and r["R"] == 3 and abs(r["p0_marginal"] - p0_val) < 1e-9 and r["sigma_case"] == 1.15 and r["tok_shift_on_success"] == 0.0 and r["delta_s_marginal"] >= 0],
            key=lambda x: x["delta_s_marginal"],
        )
        if sub:
            ax1.plot([x["delta_s_marginal"] * 100 for x in sub], [x["poder_sup_S_unilat"] * 100 for x in sub], marker=mk, color=color, linewidth=2, label=f"p0 = {p0_val:.2f}")
    ax1.axhline(80, color="gray", linestyle="--", linewidth=1)
    ax1.axhline(90, color="dimgray", linestyle="-.", linewidth=1)
    ax1.set_title("Sensibilidade de poder a p0 (J=72, R=3, σ_case=1,15)")
    ax1.set_xlabel("ΔS_funcional verdadeiro (p.p.)")
    ax1.set_ylabel("Poder de superioridade (%)")
    ax1.set_ylim(0, 105)
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8)

    sub_comp = sorted([r for r in main_r3 if abs(r["delta_s_marginal"] - 0.25) < 1e-9], key=lambda x: x["J"])
    ax2.plot([x["J"] for x in sub_comp], [x["poder_sup_S_unilat"] * 100 for x in sub_comp], marker="o", color="#2ca02c", linewidth=2, label="Superioridade S_funcional (primário)")
    ax2.plot([x["J"] for x in sub_comp], [x["poder_composto_moderado"] * 100 for x in sub_comp], marker="s", color="#1f77b4", linewidth=2, label="Composto moderado (NI ∧ obs≤-10% ∧ IC_sup<0%)")
    ax2.plot([x["J"] for x in sub_comp], [x["poder_composto_estrito"] * 100 for x in sub_comp], marker="^", color="#d62728", linewidth=2, label="Composto estrito (NI ∧ IC_sup≤-10%)")
    ax2.axvline(72, color="#d62728", linestyle=":", linewidth=1.4)
    ax2.set_title("ΔS = +25 p.p. (CPS −14,9%): Superioridade S vs. Confirmação CPS")
    ax2.set_xlabel("Casos inéditos pareados (J)")
    ax2.set_ylabel("Poder estimado (%)")
    ax2.set_ylim(-2, 105)
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=7.5)
    fig.suptitle("Planejamento Auditado 02-C.1 v2 — Sensibilidade e Limite Estrutural do CPS (sem LLM)", fontsize=11)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"P02_v2_sensibilidade_p0_cps.{ext}")
    plt.close(fig)

    # P03_v2: Auditoria de Calibração (cobertura IC95% e erro tipo I nas fronteiras)
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.5), dpi=150)
    ax1, ax2 = axes
    sub_null = sorted([r for r in main_r3 if abs(r["delta_s_marginal"] - 0.0) < 1e-9], key=lambda x: x["J"])
    sub_ni_b = sorted([r for r in main_r3 if abs(r["delta_s_marginal"] + 0.05) < 1e-9], key=lambda x: x["J"])
    ax1.plot([x["J"] for x in sub_null], [x["cobertura_IC95_S"] * 100 for x in sub_null], marker="o", color="#1f77b4", linewidth=2, label="Cobertura IC95% ΔS (ΔS=0)")
    ax1.plot([x["J"] for x in sub_null], [x["cobertura_IC95_CPS"] * 100 for x in sub_null], marker="s", color="#ff7f0e", linewidth=2, label="Cobertura IC95% ΔCPS% (ΔS=0)")
    ax1.axhline(95, color="green", linestyle="--", linewidth=1, label="Nominal 95%")
    ax1.set_title("Cobertura empírica do IC95% bootstrap por caso")
    ax1.set_xlabel("Casos (J)")
    ax1.set_ylabel("Cobertura (%)")
    ax1.set_ylim(80, 100)
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8)

    ax2.plot([x["J"] for x in sub_null], [x["poder_sup_S_unilat"] * 100 for x in sub_null], marker="o", color="#d62728", linewidth=2, label="Erro Tipo I Superioridade (ΔS=0)")
    ax2.plot([x["J"] for x in sub_ni_b], [x["poder_NI_S_m5pp"] * 100 for x in sub_ni_b], marker="^", color="#9467bd", linewidth=2, label="Erro Tipo I NI (fronteira ΔS=−5 p.p.)")
    ax2.axhline(2.5, color="gray", linestyle="--", linewidth=1, label="Alvo unilateral 2,5%")
    ax2.set_title("Erro Tipo I unilateral nas fronteiras (alvo ≤ 2,5%)")
    ax2.set_xlabel("Casos (J)")
    ax2.set_ylabel("Taxa de rejeição falsa (%)")
    ax2.set_ylim(0, 10)
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=8)
    fig.suptitle("Auditoria do Simulador 02-C.1 v2 — Cobertura Bootstrap e Controle de Erro Tipo I", fontsize=11)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"P03_v2_calibracao_erro_tipo1.{ext}")
    plt.close(fig)


def main():
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    atten_rows = audit_v1_attenuation()
    rows = []

    # 1. Grade principal calibrada (p0=0.40, sigma_case=1.15, R=3) incluindo fronteiras -0.05 e 0.00
    for J in (12, 24, 48, 72, 96):
        for ds in (-0.05, 0.00, 0.10, 0.15, 0.20, 0.25):
            rows.append(simulate_scenario_v2(rng, J=J, R=3, p0=0.40, delta_s=ds, tag="principal"))

    # 2. Sensibilidade R=5 em J=72
    for ds in (0.10, 0.15, 0.20, 0.25):
        rows.append(simulate_scenario_v2(rng, J=72, R=5, p0=0.40, delta_s=ds, tag="sens_R5"))

    # 3. Sensibilidade a p0 ∈ {0.30, 0.50} em J=72, R=3
    for p0_val in (0.30, 0.50):
        for ds in (0.00, 0.10, 0.15, 0.20, 0.25):
            rows.append(simulate_scenario_v2(rng, J=72, R=3, p0=p0_val, delta_s=ds, tag=f"sens_p0_{int(p0_val*100)}"))

    # 4. Sensibilidade a heterogeneidade σ_case ∈ {0.80, 1.50} e correlação qualidade-tokens (-12 tok em sucesso) em J=72
    for sig in (0.80, 1.50):
        for ds in (0.15, 0.20):
            rows.append(simulate_scenario_v2(rng, J=72, R=3, p0=0.40, delta_s=ds, sigma_case=sig, tag=f"sens_sigma_{sig}"))
    for ds in (0.15, 0.20, 0.25):
        rows.append(simulate_scenario_v2(rng, J=72, R=3, p0=0.40, delta_s=ds, tok_shift_on_success=-12.0, tag="sens_tok_corr_m12"))

    # Gravar CSVs
    with (OUT_DIR / "power_precision_scenarios_v2.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    with (OUT_DIR / "audit_v1_attenuation.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(atten_rows[0].keys()))
        w.writeheader()
        w.writerows(atten_rows)

    budget_rows = build_budget_table_v2()
    with (OUT_DIR / "budget_scenarios_v2.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(budget_rows[0].keys()))
        w.writeheader()
        w.writerows(budget_rows)

    generate_figures_v2(rows, atten_rows)
    elapsed = round(time.perf_counter() - t0, 2)

    summary = {
        "protocol_target": "02C1-local-1.1.0",
        "seed": SEED,
        "n_sim": N_SIM,
        "b_boot": B_BOOT,
        "elapsed_seconds": elapsed,
        "audit_v1_attenuation": atten_rows,
        "physical_cost_identity_scenario": {
            "mean_t0": 141.0,
            "mean_t2": 195.0,
            "ratio_t2_t0": round(195.0 / 141.0, 4),
            "p0": 0.40,
            "breakeven_p2": round(0.40 * (195.0 / 141.0), 4),
            "p2_for_10pct_cps_reduction": round(0.40 * (195.0 / 141.0) / 0.90, 4),
            "delta_s_for_10pct_cps_reduction_pp": round((0.40 * (195.0 / 141.0) / 0.90 - 0.40) * 100.0, 2),
        },
        "recommended_design": {"J": 72, "R": 3, "strategies": 4, "total_attempts": 864, "pilot_R0": 288},
        "J72_R3_principal": [r for r in rows if r["grade"] == "principal" and r["J"] == 72 and r["R"] == 3],
        "J48_R3_principal": [r for r in rows if r["grade"] == "principal" and r["J"] == 48 and r["R"] == 3],
        "budget_scenarios_v2": budget_rows,
        "note": "Simulação determinística auditada de planejamento (sem LLM). Não constitui resultado experimental.",
    }
    (OUT_DIR / "power_precision_summary_v2.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    man = {}
    for p in sorted(OUT_DIR.rglob("*")):
        if p.is_file() and p.name != "PLANNING_MANIFEST_V2.json":
            rel = p.relative_to(OUT_DIR).as_posix()
            man[rel] = {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    (OUT_DIR / "PLANNING_MANIFEST_V2.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"POWER_V2_OK: {len(rows)} scenarios in {elapsed}s")
    print("=== AUDIT V1 ATTENUATION (p0=0.40) ===")
    for a in atten_rows:
        print(f"  target_ds={a['delta_s_alvo']:+.2f} -> real_v1_ds={a['delta_s_marginal_real_v1']:+.4f} (atten={a['atenuacao_delta_s_pp']:+.2f}pp)")
    print("=== J=72 R=3 PRINCIPAL (calibrated) ===")
    for r in summary["J72_R3_principal"]:
        print(
            f"  ds={r['delta_s_marginal']:+.2f} cps={r['implied_cps_delta_pct']:+.1f}% | "
            f"sup={r['poder_sup_S_unilat']:.3f}+/-{r['mcse_sup_S']:.3f} NI={r['poder_NI_S_m5pp']:.3f} "
            f"covS={r['cobertura_IC95_S']:.3f} comp_mod={r['poder_composto_moderado']:.3f} "
            f"comp_str={r['poder_composto_estrito']:.3f} hwS=+/-{r['semi_largura_IC95_S_pp']:.2f}pp hwCPS=+/-{r['semi_largura_IC95_CPS_pct']:.1f}%"
        )


if __name__ == "__main__":
    main()
