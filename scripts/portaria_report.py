"""Aplica a portaria de modelos (D33) aos dados disponÃ­veis, sem chamar a IA.

1. Piloto real (data_class pilot): ln(Y1) e sucesso com o modelo de anÃ¡lise do CAD.
2. Uma rÃ©plica SIMULADA do CAD (cenÃ¡rio S1 da simulaÃ§Ã£o v1.1, semente fixa): ln(T) e sucesso, finalidade otimizaÃ§Ã£o.
SaÃ­da: reports/protocol_v1_1/portaria_report.md e portaria_report.json.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import optsim, plan, portaria, simv11  # noqa: E402
from morsm.terms import combined_array  # noqa: E402

OUT = ROOT / "reports" / "protocol_v1_1"
BASE = combined_array(plan.XS, plan.ZS, c=plan.C)


def pilot_data():
    rows = list(csv.DictReader(open(ROOT / "reports" / "pilot" / "pilot_comparison.csv", encoding="utf-8")))
    rows = [r for r in rows if r["z1"]]                       # exclui a sonda de referÃªncia sem pacote
    lv = plan._levels()
    code = lambda v, levels: (float(v) - levels[1]) / ((levels[2] - levels[0]) / 2)
    d = {"x1": np.array([code(r["x1"] or 0, lv["x1"]) for r in rows]),
         "x2": np.array([code(r["x2_max_turns"] or lv["x2"][2], lv["x2"]) for r in rows]),
         "z1": np.array([code(r["z1"], lv["z1"]) for r in rows]), "z2": np.array([code(float(r["z2_pct"]) / 100, lv["z2"]) for r in rows]),
         "c": -np.ones(len(rows))}
    return rows, d


def main() -> int:
    res = {}
    rows, d = pilot_data()
    y = np.log([float(r["tokens_total"]) for r in rows])
    pids = [r["project"] for r in rows]
    res["pilot_lnY1"] = portaria.assess_continuous(d, y, BASE, pids, response="ln(Y1)", purpose="optimization", data_class="pilot",
                                                   transform="log", block_x=("x2",))
    succ = np.array([1.0 if float(r["quality_pct"]) == 100 else 0.0 for r in rows])
    X = np.column_stack([np.ones(len(rows)), d["x1"], d["x2"]])
    res["pilot_success"] = portaria.assess_binary(X, ["1", "x1", "x2"], succ, pids, response="sucesso (Q_req = 100)",
                                                  purpose="optimization", data_class="pilot")
    # rÃ©plica simulada (S1)
    world = simv11.World(simv11.SCENARIOS["S1"])
    cad = optsim.load_cad()
    sim = world.draw(cad, np.random.default_rng(20261216))
    ds = {k: np.array([r[k] for r in cad], float) for k in ("x1", "x2", "z1", "z2", "c")}
    pid_s = [r["pid"] for r in cad]
    cand = {"x1": world.D[:, 0], "x2": world.D[:, 1], "z1": 0 * world.D[:, 0], "z2": 0 * world.D[:, 0], "c": world.D[:, 2]}
    res["sim_lnT_full"] = portaria.assess_continuous(ds, np.log(sim["T"]), BASE, pid_s, response="ln(T) simulado", purpose="optimization",
                                                     data_class="simulated", transform="log", block_x=("x2",), candidates=cand)
    res["sim_lnT_reduced"] = portaria.assess_continuous(ds, np.log(sim["T"]), BASE, pid_s, response="ln(T) simulado, modelo reduzido",
                                                        purpose="optimization", data_class="simulated", transform="log", block_x=("x2",),
                                                        select=optsim.reduce_fit, candidates=cand)
    res["sim_lnT_new_project"] = portaria.assess_continuous(ds, np.log(sim["T"]), BASE, pid_s, response="ln(T) simulado, alvo projeto inÃ©dito",
                                                            purpose="optimization", data_class="simulated", transform="log", block_x=("x2",),
                                                            candidates=cand, target="new_project")
    Xq = simv11.q_matrix(ds["x1"], ds["x2"], ds["z1"], ds["z2"], ds["c"], pid_s)[:, :8]
    res["sim_success"] = portaria.assess_binary(Xq, list(simv11.Q_TERMS[:8]), sim["success"], pid_s, response="sucesso simulado",
                                                purpose="optimization", data_class="simulated")
    (OUT / "portaria_report.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8", newline="\n")
    L = ["# Portaria de modelos (D33): aplicaÃ§Ã£o aos dados disponÃ­veis", "",
         f"CritÃ©rios: {portaria.CRITERIA['version']} (`morsm/portaria.py`, fixados antes desta aplicaÃ§Ã£o).", "",
         "| Caso | Classe | Resposta | Finalidade | Veredito | Motivo |", "|---|---|---|---|---|---|"]
    for k, r in res.items():
        L.append(f"| {k} | {r['data_class']} | {r['response']} | {r['purpose']} | **{r['verdict']}** | {r['reason']} |")
    L += ["", "## Detalhes da validaÃ§Ã£o por projeto excluÃ­do", ""]
    for k, r in res.items():
        cv = r.get("cv_leave_one_project_out")
        if not cv:
            continue
        keys = ("R2_cv", "R2_cv_within_project", "RMSE_cv", "pi_coverage", "pi_coverage_within_project", "max_abs_group_bias_over_rmse", "variance_ratio_observed_over_predicted", "rank_stability",
                "brier", "brier_base_rate", "brier_skill", "log_loss", "calibration_in_the_large", "calibration_slope")
        L.append(f"- {k}: " + ", ".join(f"{x} = {cv[x]:.4g}" for x in keys if isinstance(cv.get(x), (int, float))))
        if r.get("warnings"):
            L.append(f"  - avisos: {'; '.join(r['warnings'])}")
    L += ["", "## Leitura", "",
          "- Piloto real: 8 ensaios em 2 configuraÃ§Ãµes por projeto nÃ£o estimam o modelo do arranjo combinado, e o sucesso Ã© constante (8/8): "
          "nenhum modelo real pode ir para a otimizaÃ§Ã£o. Ã‰ o resultado esperado e fica registrado.",
          "- RÃ©plica simulada: mostra o funcionamento da portaria; nÃ£o Ã© resultado empÃ­rico. Com dados reais, o relatÃ³rio do analisador estatÃ­stico "
          "(`analise_estatistica.py --uso otimizacao`) Ã© exigido e entra no veredito."]
    (OUT / "portaria_report.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    for k, r in res.items():
        print(k, r["verdict"], "|", r["reason"][:160])
    return 0


if __name__ == "__main__":
    sys.exit(main())
