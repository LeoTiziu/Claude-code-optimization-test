"""Teste da otimização robusta com respostas SIMULADAS no CAD de 64 corridas (D23). Não chama a IA; nada vira resultado.

Saídas:
  reports/simulation/optimization_recovery.json  (âncoras do piloto, custo previsto da campanha, Monte Carlo)
  reports/simulation/optimization_recovery.md
  data/simulated/opt_test_rep0.csv                (1a réplica simulada, para o analisador estatístico)
Uso: .venv\\Scripts\\python.exe scripts\\simulate_optimization.py [--reps 500]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import optsim, plan  # noqa: E402

OUT = ROOT / "reports" / "simulation"
SIM = ROOT / "data" / "simulated"
RHOS = (None, 1.0, 1.1, 1.2)   # None = quadrado do CAD; 1.1 ~ raio do ótimo verdadeiro (sqrt(1,2025))
OLD_LEVELS = {"x1": [2000, 6000, 10000], "z1": [5000, 25000, 45000]}   # níveis provisórios de 2026-12-14 (antes do D23)


def _f(v, nd=2):
    return f"{v:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=500)
    a = ap.parse_args()
    anc = optsim.pilot_anchors()
    lv_new = plan._levels()
    lv_old = {**lv_new, **OLD_LEVELS}
    cost = {"new_levels": optsim.campaign_cost(anc, lv_new), "old_levels": optsim.campaign_cost(anc, lv_old)}
    runs = [optsim.simulate(n_rep=a.reps, cv=cv, keep_first=(cv == optsim.ASSUMPTIONS["residual_cv_tokens"][0]))
            for cv in optsim.ASSUMPTIONS["residual_cv_tokens"]]
    # D25: restrição esférica x'x <= rho^2 (avaliada como remédio para L20), modelo de Y1 adotado (D24), CV 5 %
    sphere = [optsim.simulate(n_rep=a.reps, cv=0.05, rho=rho, y1_models=("log_blockx2",)) for rho in RHOS]
    for s in sphere:
        s.pop("first_replicate")
    first = runs[0].pop("first_replicate")
    for r in runs[1:]:
        r.pop("first_replicate")
    rep = {"data_class": "simulated", "decision": "D23", "levels": {"new": lv_new, "old": lv_old},
           "pilot_anchors": anc, "assumptions": optsim.ASSUMPTIONS, "predicted_campaign_cost_tokens": cost,
           "monte_carlo": runs, "sphere_constraint_scan": sphere,
           "bonferroni_ellipse": {"alpha_joint": optsim.ELLIPSE_ALPHA, "responses": optsim.ELLIPSE_M,
                                  "k_Q": optsim.ellipse_radius(20, 44), "k_Y1_log": optsim.ellipse_radius(23, 41),
                                  "best_Q_lower_bound": [(r["cv"], r["variants"]["log_blockx2|bonferroni_ellipse"]["best_Q_lower_bound"]) for r in runs],
                                  "share_no_feasible_point": {f"cv={r['cv']}|{v}": 1 - s["share_feasible_estimate"]
                                                              for r in runs for v, s in r["variants"].items() if v.endswith("bonferroni_ellipse")},
                                  "runs_needed": optsim.ellipse_runs_needed()},
           "caveat": "Verdade de Y1 extrapolada de 8 ensaios (n = 1 por configuração); verdade de Q hipotética. "
                     "Testa o encadeamento ajuste -> superfícies robustas -> otimização, não o efeito real dos fatores."}
    OUT.mkdir(parents=True, exist_ok=True)
    SIM.mkdir(parents=True, exist_ok=True)
    (OUT / "optimization_recovery.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False, default=float), encoding="utf-8", newline="\n")
    cols = ["x1", "x2", "z1", "z2", "c"] + list(plan.block_columns([])) + ["pid", "Y1_Mtokens", "Q"]
    with open(SIM / "opt_test_rep0.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols + ["data_class"])
        for i in range(len(first["x1"])):
            w.writerow([first[k][i] for k in cols] + ["simulated"])
    (OUT / "optimization_recovery.md").write_text(_md(rep), encoding="utf-8", newline="\n")
    print(json.dumps({"campaign_cost_M": {k: round(v["total"] / 1e6, 1) for k, v in cost.items()},
                      "true_optimum": runs[0]["true_optimum"],
                      "share_true_feasible": {f"cv={r['cv']}": {v: round(s["share_true_feasible"], 3) for v, s in r["variants"].items()} for r in runs}},
                     indent=2, ensure_ascii=False, default=float))
    return 0


def _feas(s: dict) -> str:
    """Viabilidade verdadeira entre as réplicas com ponto viável estimado; avisa quando nem todas tiveram ponto viável."""
    out = f"{_f(100 * s['share_true_feasible'], 0)} %"
    if s["share_feasible_estimate"] < 1:
        out += f" (só {_f(100 * s['share_feasible_estimate'], 1)} % das réplicas tiveram ponto viável estimado)"
    return out


def _md(rep: dict) -> str:
    anc, cost, runs = rep["pilot_anchors"], rep["predicted_campaign_cost_tokens"], rep["monte_carlo"]
    lv = rep["levels"]
    L = ["# Teste da otimização robusta com respostas simuladas (D23)", "",
         "**Dados simulados (data_class = simulated). Nada aqui é resultado experimental.** "
         "A verdade dos tokens foi extrapolada de 8 ensaios do piloto (n = 1 por configuração) e a verdade da qualidade é hipotética.", "",
         "## Níveis recalibrados", "",
         "| Fator | Antes (2026-12-14) | Agora (D23) |", "|---|---|---|",
         f"| X1 (tokens estimados) | {' / '.join(map(str, lv['old']['x1']))} | {' / '.join(map(str, lv['new']['x1']))} |",
         f"| Z1 (tokens estimados) | {' / '.join(map(str, lv['old']['z1']))} | {' / '.join(map(str, lv['new']['z1']))} |",
         f"| X2 (turnos) | {' / '.join(map(str, lv['new']['x2']))} | sem mudança |",
         f"| Z2 (fração irrelevante) | {' / '.join(map(str, lv['new']['z2']))} | sem mudança |", "",
         "O delineamento codificado (64 corridas, critério D, D19) não muda; só a tradução para unidades naturais.", "",
         "## Âncoras do piloto", "",
         f"- gamma = {_f(anc['gamma'], 3)} tokens no contexto por token estimado do pacote (pares: "
         + "; ".join(f"{p['what']} = {_f(p['ratio'], 3)}" for p in anc["gamma_pairs"]) + ").",
         f"- r(X2 = 12) = {_f(anc['r_x2_center'], 3)} requisições relativas ao convencional (pares: "
         + "; ".join(f"{p['project']} {_f(p['ratio'], 3)}" for p in anc["r_pairs"]) + ").",
         "- Por projeto (ensaio convencional): " + "; ".join(f"{p} R = {int(v['R'])}, A = {_f(v['A'] / 1e3, 1)} mil tokens/requisição"
                                                       for p, v in anc["projects"].items()) + ".", "",
         "## Custo previsto da campanha de modelagem (64 corridas)", "",
         "| Níveis | Total (M tokens) | Média por corrida (M) | Máximo por corrida (M) |", "|---|---|---|---|"]
    for k, lab in (("old_levels", "antes"), ("new_levels", "D23")):
        c = cost[k]
        L.append(f"| {lab} | {_f(c['total'] / 1e6, 1)} | {_f(c['mean'] / 1e6, 2)} | {_f(c['max'] / 1e6, 2)} |")
    L += ["", "Extrapolação do modelo de custo, não medição. A redução dos níveis encolhe o pacote, mas o contexto-base por "
          "requisição (A, ~92–108 mil tokens) domina o consumo.", "",
          "## Monte Carlo", "",
          f"Ótimo verdadeiro (grade 41 x 41, c = ±1): x1 = {_f(runs[0]['true_optimum']['x1'])} "
          f"({int(runs[0]['true_optimum']['x1_natural'])} tokens), x2 = {_f(runs[0]['true_optimum']['x2'])} "
          f"({_f(runs[0]['true_optimum']['x2_natural'], 1)} turnos), J = {_f(runs[0]['true_optimum']['J_Mtokens'])} M tokens.", "",
          "Modelos de Y1: **linear 17** = 17 coeficientes + blocos (antes); **ln + bloco × X2** = ln(Y1) + blocos + bloco × X2 (D24), "
          "com média e variância por Z calculadas na escala original pela média dos projetos. Q fica no modelo de 17 coeficientes + blocos.", "",
          "| CV do resíduo de Y1 | Modelo de Y1 | Estratégia para Q | Ótimo estimado viável na verdade | P(Q ≥ 95) verdadeira, mediana (p10) | Arrependimento entre os viáveis, mediana (p90) | Erro de previsão de J no ponto escolhido, mediana (p10; p90) | x2 escolhido, mediana | x1 escolhido, mediana | R² de predição de Y1 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    ymod = {"linear_17": "linear 17", "log_blockx2": "ln + bloco × X2"}
    names = {"plug_in": "plug-in", "with_parameter_uncertainty": "margem de incerteza dos coeficientes", "reduced_models": "modelos reduzidos",
             "bonferroni_ellipse": "elipse de Bonferroni 95 % (Y1 e Q)"}
    for r in runs:
        for v, s in r["variants"].items():
            ym, qs = v.split("|")
            if "share_true_feasible" not in s:
                L.append(f"| {_f(100 * r['cv'], 0)} % | {ymod[ym]} | {names[qs]} | sem ponto viável em "
                         f"{_f(100 * (1 - s['share_feasible_estimate']), 0)} % das réplicas | — | — | — | — | — | — |")
                continue
            rg, je = s["regret_pct_among_true_feasible"], s["J_pred_error_pct"]
            L.append(f"| {_f(100 * r['cv'], 0)} % | {ymod[ym]} | {names[qs]} | {_feas(s)} | "
                     f"{_f(s['true_P_Q_ge_qmin']['median'], 3)} ({_f(s['true_P_Q_ge_qmin']['p10'], 3)}) | "
                     f"{(_f(rg['median'], 1) + ' % (' + _f(rg['p90'], 1) + ' %)') if rg else '—'} | "
                     f"{_f(je['median'], 1)} % ({_f(je['p10'], 1)} %; {_f(je['p90'], 1)} %) | "
                     f"{_f(s['x2_chosen']['median'])} | {_f(s['x1_chosen_median'])} | {_f(s['R2_pred']['Y1_mean'], 3)} |")
    nf = runs[0]["noise_free_fit_R2"]
    L += ["", f"{runs[0]['n_rep']} réplicas por linha; semente {runs[0]['seed']}. R² de predição médio de Q: "
          + "; ".join(f"CV {_f(100 * r['cv'], 0)} %: {_f(r['variants']['linear_17|plug_in']['R2_pred']['Q_mean'], 3)}" for r in runs)
          + f". R² do ajuste sem ruído no CAD: linear 17 = {_f(nf['linear_17'], 4)}; ln + bloco × X2 = {_f(nf['log_blockx2'], 4)}.", "",
          "## Coeficientes de Y1 no modelo linear 17 (M tokens por unidade codificada, CV 5 %)", "",
          "| Termo | Verdadeiro (média dos projetos) | Ajuste sem ruído no CAD | Média estimada | DP |", "|---|---|---|---|---|"]
    for t, c in runs[0]["coefficients_Y1_Mtokens_linear_17"].items():
        L.append(f"| {t} | {_f(c['true_population'], 3)} | {_f(c['noise_free_fit_on_CAD'], 3)} | {_f(c['mean'], 3)} | {_f(c['sd'], 3)} |")
    L += ["", "A diferença entre a coluna verdadeira e o ajuste sem ruído é viés de especificação: o efeito de X2 e dos pacotes "
          "escala com o número de requisições de cada projeto (interações bloco x fator), termos fora do modelo de 17 coeficientes. "
          "O modelo ln + bloco × X2 (D24) representa esse efeito multiplicativo.", "",
          "## Restrição esférica x'x ≤ ρ² (D25)", "",
          "Mesma restrição imposta à verdade e à estimativa; modelo de Y1 ln + bloco × X2; CV 5 %. "
          "O arrependimento é medido contra o ótimo verdadeiro no quadrado do CAD (o que a restrição custa ou ganha).", "",
          "| ρ | Ótimo verdadeiro na região (x1; x2; J, M tokens) | Estratégia para Q | Ótimo estimado viável na verdade | P(Q ≥ 95) verdadeira, mediana (p10) | Arrependimento vs quadrado entre os viáveis, mediana (p90) | x1 escolhido, mediana |",
          "|---|---|---|---|---|---|---|"]
    for s in rep["sphere_constraint_scan"]:
        t = s["true_optimum"]
        for v, st in s["variants"].items():
            if "share_true_feasible" not in st:
                continue   # elipse de Bonferroni: sem ponto viável (seção própria)
            rc = st["regret_vs_cube_pct_among_true_feasible"]
            L.append(f"| {'quadrado' if s['rho'] is None else _f(s['rho'], 1)} | {_f(t['x1'])}; {_f(t['x2'])}; {_f(t['J_Mtokens'], 3)} | "
                     f"{names[v.split('|')[1]]} | {_feas(st)} | "
                     f"{_f(st['true_P_Q_ge_qmin']['median'], 3)} ({_f(st['true_P_Q_ge_qmin']['p10'], 3)}) | "
                     f"{(_f(rc['median'], 1) + ' % (' + _f(rc['p90'], 1) + ' %)') if rc else '—'} | {_f(st['x1_chosen_median'])} |")
    L += ["", "A violação da restrição de qualidade (L20) acontece ao longo de x2, na fronteira de Q, dentro da esfera; a esfera só "
          "corta o canto de x1. Por isso a restrição esférica não corrige L20 e, com ρ = 1, ainda exclui o ótimo verdadeiro.", ""]
    el, need = rep["bonferroni_ellipse"], rep["bonferroni_ellipse"]["runs_needed"]
    L += ["## Elipse de confiança de Bonferroni de 95 % (D26)", "",
          "Confiança conjunta de 95 % nas duas respostas (Y1 e Q), 97,5 % em cada (Bonferroni). Em cada resposta, o pior caso "
          "dentro do elipsoide de confiança dos coeficientes, (b − β)ᵀ(XᵀX)(b − β) ≤ p s² F(0,975; p, gl), é x'b ∓ k·ep(x'b) com "
          "k = √(p F): limite inferior de μQ na restrição de qualidade e limite superior de Y1 no objetivo "
          "(no modelo ln, limite superior de η em cada ponto, conservador).", "",
          f"- Raio com 64 corridas: k = {_f(el['k_Q'], 2)} para Q (p = 20, gl = 44) e k = {_f(el['k_Y1_log'], 2)} para ln(Y1) (p = 23, gl = 41).",
          f"- Resultado (500 réplicas por CV, os dois modelos de Y1): {_f(100 * max(el['share_no_feasible_point'].values()), 0)} % das réplicas "
          f"não têm nenhum ponto viável; nas demais ({_f(100 * (1 - max(el['share_no_feasible_point'].values())), 0)} %), o ponto escolhido "
          "é viável na verdade, mas mais caro (tabela do Monte Carlo). Melhor limite inferior de Q "
          "alcançável na grade (μQ no pior caso − z₀,₉₅ σQ), mediana (p10; p90): "
          + "; ".join(f"CV {_f(100 * c, 0)} %: {_f(b['median'], 1)} ({_f(b['p10'], 1)}; {_f(b['p90'], 1)})" for c, b in el["best_Q_lower_bound"])
          + f". Na verdade (hipotética), o melhor valor possível é {_f(need['true_best_lower_bound'], 2)}: sobra só "
          f"{_f(need['true_best_lower_bound'] - 95, 2)} ponto para a incerteza dos coeficientes.",
          (f"- Seriam necessárias {need['cad_replicates']} réplicas do CAD ({need['runs']} corridas; k = {_f(need['k'], 2)}) para que "
           f"algum ponto ficasse viável, e só perto de x2 = {_f(need['first_feasible_x'][1], 2)} (σ de Q conhecido, igual à verdade hipotética)."
           if need["runs"] else "- Nem 40 réplicas do CAD tornariam a restrição viável."),
          "", "A elipse garante a restrição para todos os coeficientes compatíveis com os dados, mas com 20 coeficientes o elipsoide é "
          "largo demais para o orçamento de 64 corridas: com o CAD atual, a regra quase nunca tem ponto viável.", ""]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())
