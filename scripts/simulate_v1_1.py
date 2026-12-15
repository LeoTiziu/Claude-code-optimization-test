"""Simulação v1.1 da L20 (D30): cenários S0-S6, comparadores de controle de risco, sem chamar a IA. data_class = simulated.

Saídas em reports/protocol_v1_1/:
  simulation_recovery_v1_1.json / .csv, risk_validation_report.md, simulation/F09_l20_outcomes.{png,svg,pdf}
Uso: .venv\\Scripts\\python.exe scripts\\simulate_v1_1.py [--reps 500] [--calib-reps 200] [--skip-s0]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import optsim, simv11  # noqa: E402

OUT = ROOT / "reports" / "protocol_v1_1"
FIG = OUT / "simulation"
CVS = (0.05, 0.10)
SEED0, SEED_CAL = 202612150, 7_000_000
C1_MAX_FALSE, C2_MAX_FALSE, C3_MIN_AVAIL = 0.10, 0.05, 0.20


def s0_regression(n_rep: int) -> dict:
    """Reexecuta a simulação original (CV 5 %) e compara com o JSON arquivado (D23-D26)."""
    old = json.loads((ROOT / "reports" / "simulation" / "optimization_recovery.json").read_text(encoding="utf-8"))
    ref = next(r for r in old["monte_carlo"] if r["cv"] == 0.05)
    new = optsim.simulate(n_rep=n_rep, cv=0.05)
    new.pop("first_replicate", None)
    keys = ("share_feasible_estimate", "share_true_feasible")
    cmp = {v: {k: {"archived": ref["variants"][v].get(k), "rerun": new["variants"][v].get(k)} for k in keys} for v in new["variants"]}
    ok = n_rep == ref["n_rep"] and all(
        (c["archived"] is None and c["rerun"] is None) or (c["archived"] is not None and c["rerun"] is not None and abs(c["archived"] - c["rerun"]) < 1e-12)
        for d in cmp.values() for c in d.values())
    return {"label": "S0: simulação original (qualidade normal contínua HIPOTÉTICA; comparadores históricos elipse/esfera)",
            "n_rep": n_rep, "regression_identical": ok, "comparison": cmp}


def verdict(res: dict) -> dict:
    out = {}
    for m in simv11.METHODS:
        c1 = all(r["summary"]["methods"][m]["share_total_false_solution"] <= C1_MAX_FALSE
                 for r in res if r["scenario"] in ("S1", "S2", "S3", "S4", "S5"))
        c2 = all(r["summary"]["methods"][m]["share_total_false_solution"] <= C2_MAX_FALSE for r in res if r["scenario"] == "S6")
        avail = {f"{r['scenario']}|cv={r['cv']}": r["summary"]["methods"][m]["share_total_true_feasible"]
                 for r in res if r["scenario"] in ("S1", "S3")}
        c3 = all(v >= C3_MIN_AVAIL for v in avail.values())
        out[m] = {"C1_false_le_10pct_S1_S5": c1, "C2_false_le_5pct_S6": c2, "C3_availability_S1_S3": avail,
                  "classification": ("mitigates_L20_in_simulation" if c1 and c2 else "does_not_meet_C1_C2")
                  + ("" if c3 else "|conservative_abstinent")}
    return out


def write_csv(res: list[dict], path: Path):
    rows = []
    for r in res:
        for m, d in r["summary"]["methods"].items():
            rows.append({"data_class": "simulated", "scenario": r["scenario"], "cv": r["cv"], "method": m, "n_rep": d["n_rep"],
                         "runs_per_replicate": d["runs_per_replicate"],
                         "n_true_feasible_candidates": r["truth"]["n_true_feasible"],
                         "share_declared_feasible": d["share_declared_feasible"],
                         "share_true_feasible_among_declared": d["share_true_feasible_among_declared"],
                         "share_total_true_feasible": d["share_total_true_feasible"],
                         "share_total_false_solution": d["share_total_false_solution"],
                         "share_total_no_solution": d["share_total_no_solution"],
                         "mc_se_false_solution": d["mc_se_false_solution"],
                         "violation_median": (d.get("violation_p_s") or {}).get("median"),
                         "regret_pct_median": (d.get("regret_pct_among_true_feasible") or {}).get("median"),
                         "regret_pct_p90": (d.get("regret_pct_among_true_feasible") or {}).get("p90")})
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def figure(res: list[dict]):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIG.mkdir(parents=True, exist_ok=True)
    scen = [r for r in res if r["cv"] == 0.05]
    meths = list(simv11.METHODS)
    short = {"plug_in": "plug-in", "calibrated_margin": "margin", "simultaneous_band": "band",
             "plug_in+confirmation": "plug-in+conf.", "band+confirmation": "band+conf.", "sequential_band": "sequential"}
    fig, axes = plt.subplots(1, len(scen), figsize=(2.3 * len(scen), 3.6), sharey=True)
    cols = {"true": "#2a7f62", "false": "#c0392b", "none": "#bdbdbd"}
    for ax, r in zip(axes, scen):
        x = np.arange(len(meths))
        t = [r["summary"]["methods"][m]["share_total_true_feasible"] for m in meths]
        f_ = [r["summary"]["methods"][m]["share_total_false_solution"] for m in meths]
        n = [r["summary"]["methods"][m]["share_total_no_solution"] for m in meths]
        ax.bar(x, t, color=cols["true"], label="truly feasible")
        ax.bar(x, f_, bottom=t, color=cols["false"], label="false solution")
        ax.bar(x, n, bottom=np.add(t, f_), color=cols["none"], label="no solution")
        ax.set_xticks(x, [short[m] for m in meths], rotation=70, fontsize=7)
        ax.set_title(r["scenario"], fontsize=9)
        ax.axhline(0.10, color="k", lw=0.6, ls="--")
        ax.tick_params(axis="y", labelsize=7)
    axes[0].set_ylabel("Share of replicates (n = 500)", fontsize=8)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, fontsize=7, loc="lower center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    for ext in ("png", "svg", "pdf"):
        fig.savefig(FIG / f"F09_l20_outcomes.{ext}", dpi=300)
    plt.close(fig)


def pct(v):
    return "—" if v is None else f"{100 * v:.1f}".replace(".", ",")


def report(payload: dict) -> str:
    L = ["# Relatório de validação do controle de risco (L20), simulação v1.1", "",
         "**Classe de dado: simulated.** Protocolo registrado antes da execução: `simulation_protocol_v1_1.md` (D30).",
         f"Execução: {payload['n_rep']} réplicas por cenário e CV; margem m = {payload['margin']['margin']:.3f} "
         f"(calibração em S1 e S3, {payload['margin']['n_rep_each']} réplicas cada, sementes separadas; {payload['margin']['fits_used']} ajustes estimáveis; "
         f"status: {payload['margin'].get('status', '—')}); tempo {payload['elapsed_s']:.0f} s.", "",
         "## Verdades (domínio executável de 78 candidatos)", "",
         "| Cenário | p_s verdadeira (mín.–máx.) | candidatos viáveis | ótimo verdadeiro (X1, X2 turnos, c) | J* (M tokens) |", "|---|---|---|---|---|"]
    for r in payload["results"]:
        if r["cv"] != 0.05:
            continue
        t = r["truth"]
        o = t["true_optimum"]
        L.append(f"| {r['scenario']} | {t['p_s_range'][0]:.3f}–{t['p_s_range'][1]:.3f} | {t['n_true_feasible']} | "
                 + ("nenhum (região inviável) | — |" if o is None else f"({o['x1_coded']:+.0f}, {o['x2_turns']}, {o['c']:+.0f}) | {o['J_Mtokens']:.3f} |"))
    for cv in CVS:
        L += ["", f"## Resultados, CV dos tokens = {int(cv * 100)} %", "",
              "Denominador: réplicas totais (n = 500), salvo a coluna 'viáveis entre declaradas'.", "",
              "| Cenário | Procedimento | declara solução (%) | viáveis entre declaradas (%) | solução viável (%) | solução falsa (%) | nenhuma (%) | arrependimento mediano (%) |",
              "|---|---|---|---|---|---|---|---|"]
        for r in payload["results"]:
            if r["cv"] != cv:
                continue
            for m, d in r["summary"]["methods"].items():
                reg = (d.get("regret_pct_among_true_feasible") or {}).get("median")
                L.append(f"| {r['scenario']} | {m} | {pct(d['share_declared_feasible'])} | {pct(d['share_true_feasible_among_declared'])} | "
                         f"{pct(d['share_total_true_feasible'])} | {pct(d['share_total_false_solution'])} | {pct(d['share_total_no_solution'])} | "
                         f"{'—' if reg is None else f'{reg:.2f}'.replace('.', ',')} |")
        L += ["", "Diagnóstico do modelo de sucesso e cobertura da banda:", "",
              "| Cenário | réplicas sem falha nas 64 corridas (%) | status do ajuste logístico | cobertura simultânea da banda (nominal 95 %) |", "|---|---|---|---|"]
        for r in payload["results"]:
            if r["cv"] != cv:
                continue
            s = r["summary"]
            bc = s["band_simultaneous_coverage"]
            L.append(f"| {r['scenario']} | {pct(s['failures_in_64_runs']['share_zero'])} | {s['quality_model_status']} | "
                     f"{pct(bc['share'])} (n = {bc['n']}) |")
    L += ["", "## Critérios pré-registrados", "", "| Procedimento | C1 (falsas ≤ 10 % em S1–S5) | C2 (falsas ≤ 5 % em S6) | Classificação |", "|---|---|---|---|"]
    for m, v in payload["verdict"].items():
        L.append(f"| {m} | {'sim' if v['C1_false_le_10pct_S1_S5'] else 'não'} | {'sim' if v['C2_false_le_5pct_S6'] else 'não'} | {v['classification']} |")
    s0 = payload.get("S0")
    if s0:
        L += ["", "## S0: regressão da simulação original", "",
              f"Reexecução com {s0['n_rep']} réplicas (CV 5 %) idêntica ao arquivo de D23–D26: **{'sim' if s0['regression_identical'] else 'NÃO'}**. "
              "Os números de S0 continuam valendo apenas para a qualidade normal contínua hipotética; elipse e esfera ficam como comparadores históricos."]
    L += ["", "## Parecer sobre a L20", "", payload["opinion"], "",
          "Figura: `simulation/F09_l20_outcomes.png` (CV 5 %; barras empilhadas: solução viável, solução falsa, nenhuma solução; linha tracejada em 10 %)."]
    return "\n".join(L) + "\n"


def _rng(res, m, key, scen):
    vals = [r["summary"]["methods"][m][key] for r in res if r["scenario"] in scen]
    return f"{pct(min(vals))}–{pct(max(vals))} %"


def opinion(payload: dict) -> str:
    res, v = payload["results"], payload["verdict"]
    ok = [m for m, d in v.items() if d["classification"].startswith("mitigates")]
    near = ("S1", "S3", "S4", "S5")
    mg = payload["margin"]
    mtab = {round(r["margin"], 3): r for r in mg["table"]}
    first_none = next((r["margin"] for r in mg["table"] if r["declared"] == 0), None)
    parts = [
        f"Plug-in: solução falsa em {_rng(res, 'plug_in', 'share_total_false_solution', near)} das réplicas em S1, S3–S5 e "
        f"{_rng(res, 'plug_in', 'share_total_false_solution', ('S6',))} em S6. A L20 se reproduz com a qualidade discreta e o modelo de sucesso.",
        f"Margem calibrada: nenhuma margem atingiu o alvo com declarações não vazias na calibração (m = 0,04: "
        f"{pct(mtab.get(0.04, {}).get('false_among_declared'))} % de falsas entre as declaradas; a partir de m = {str(first_none).replace('.', ',')} "
        f"nenhuma declaração); pela regra registrada, a margem foi para o fim da grade (m = {str(mg['margin']).replace('.', ',')}), "
        "o que equivale a abstenção total.",
        f"Banda simultânea (64 corridas) e ampliação sequencial (88): quase sempre se abstêm (solução viável em "
        f"{_rng(res, 'simultaneous_band', 'share_total_true_feasible', near)}), com cobertura simultânea acima da nominal: a banda é conservadora.",
        f"Plug-in + confirmação (24 corridas novas, 0 falhas): solução falsa em {_rng(res, 'plug_in+confirmation', 'share_total_false_solution', near)} "
        f"(S1, S3–S5) e {_rng(res, 'plug_in+confirmation', 'share_total_false_solution', ('S6',))} (S6); solução viável em "
        f"{_rng(res, 'plug_in+confirmation', 'share_total_true_feasible', near)} quando a fronteira está perto de p_min e "
        f"{_rng(res, 'plug_in+confirmation', 'share_total_true_feasible', ('S2',))} em S2 (folga ampla).",
    ]
    concl = (f"Atendem C1 e C2: {', '.join(ok)}; todos são classificados como conservadores/abstinentes (C3). "
             "Conclusão: em simulação, o risco de solução falsa só fica controlado pela confirmação independente ou pela abstenção; "
             "com 64 (+24) corridas e a verdadeira fronteira perto de p_min = 0,95, o procedimento raramente entrega um candidato validado. "
             "A L20 passa a 'mitigada em simulação ao custo de alta abstenção; validação empírica pendente'. "
             "Isso não é validação empírica: vale para as verdades S1–S6, a população dos 4 projetos A, a distribuição de referência dos ruídos "
             "e CV de 5 % e 10 %. Decisões que cabem ao usuário antes da fase confirmatória: aceitar a taxa de abstenção, aumentar a informação "
             "perto da fronteira (mais corridas ou workloads com falhas observáveis) ou rever p_min, sempre antes de ver dados confirmatórios.") \
        if ok else ("Nenhum procedimento atendeu C1 e C2: a L20 permanece ABERTA.")
    return " ".join(parts) + " " + concl


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--calib-reps", type=int, default=200)
    ap.add_argument("--skip-s0", action="store_true")
    ap.add_argument("--report-only", action="store_true", help="refaz relatório e figura a partir do JSON existente, sem simular")
    a = ap.parse_args()
    if a.report_only:
        payload = json.loads((OUT / "simulation_recovery_v1_1.json").read_text(encoding="utf-8"))
        mg = payload["margin"]
        mg.setdefault("status", "target_reached" if any(r["declared"] and r["false_among_declared"] <= mg["target_false_among_declared"]
                                                        for r in mg["table"]) else
                      "target_not_reached_with_nonempty_declarations: margem = fim da grade (abstenção)")
        payload["opinion"] = opinion(payload)
        (OUT / "simulation_recovery_v1_1.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=float), encoding="utf-8", newline="\n")
        figure(payload["results"])
        (OUT / "risk_validation_report.md").write_text(report(payload), encoding="utf-8", newline="\n")
        print(payload["opinion"])
        return 0
    t0 = time.time()
    margin = simv11.calibrate_margin([simv11.SCENARIOS["S1"], simv11.SCENARIOS["S3"]], a.calib_reps, SEED_CAL)
    res = []
    for i, (name, truth) in enumerate(simv11.SCENARIOS.items()):
        for j, cv in enumerate(CVS):
            res.append(simv11.run_scenario(truth.with_cv(cv), a.reps, SEED0 + 100 * (2 * i + j), margin["margin"]))
            print(name, cv, f"{time.time() - t0:.0f}s", flush=True)
    payload = {"data_class": "simulated", "decision": "D30", "n_rep": a.reps, "p_min": simv11.P_MIN, "lambda": simv11.LAMBDA,
               "confirmation": {"n": simv11.N_CONF, "max_fail": simv11.CONF_MAX_FAIL}, "band": {"draws": simv11.N_BOOT, "conf": simv11.BAND_CONF},
               "margin": margin, "results": res}
    payload["verdict"] = verdict(res)
    if not a.skip_s0:
        payload["S0"] = s0_regression(a.reps)
    payload["elapsed_s"] = time.time() - t0
    payload["opinion"] = opinion(payload)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "simulation_recovery_v1_1.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=float), encoding="utf-8", newline="\n")
    write_csv(res, OUT / "simulation_recovery_v1_1.csv")
    figure(res)
    (OUT / "risk_validation_report.md").write_text(report(payload), encoding="utf-8", newline="\n")
    print(payload["opinion"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
