"""Teste de recuperação da otimização robusta com respostas SIMULADAS (data_class = 'simulated'; D23).

Pergunta: com o CAD de 64 corridas e os níveis recalibrados, o ajuste do arranjo combinado + superfícies robustas
+ otimização por grade recuperam o ótimo de uma verdade conhecida? Nada aqui vira resultado experimental.

Verdade dos tokens (Y1), ancorada no piloto (n = 1 por configuração, sem inferência):
    Y1 = R_p * r(x2) * (A_p + gamma * (S_X1 + S_Z1))
  gamma : tokens observados no contexto por token estimado do pacote (chars/4), da 1a requisição do piloto;
  R_p   : requisições do ensaio convencional do projeto p (sem limite de turnos);
  A_p   : contexto médio por requisição sem o pacote = Y1_conv / R_conv - gamma * S_conv;
  r(x2) : fator de requisições; r(0) = razão média baixo/convencional do piloto (X2 = 12);
          r(+1) = 1 (HIPÓTESE: 18 turnos ~ sem limite); linear em x2 (HIPÓTESE; X2 = 6 não foi observado).
  Z2, C1 sem efeito em Y1 (HIPÓTESE: o piloto não variou Z2 e não houve compactação).
Verdade da qualidade (Q, %): inteiramente HIPOTÉTICA (o piloto deu Q = 100 em todos os ensaios), escolhida só para
criar um compromisso tokens x qualidade em X2 e uma interação controle x ruído (X2 x Z2).
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
from scipy import stats

from . import plan, robust
from .rsm import fit_ols
from .terms import ModelSpec, combined_array

ROOT = Path(__file__).resolve().parents[1]
PILOT_CSV = ROOT / "reports" / "pilot" / "pilot_comparison.csv"
CAD_CSV = ROOT / "experiment" / "design" / "cad_phase2.csv"
SLUG2PID = plan.SLUG2PID
SZ = np.diag([2 / 3, 2 / 3])                        # níveis -1/0/+1 equiprováveis (referência do DOE, seção 22)

ASSUMPTIONS = {
    "r_x2_high": 1.0,
    "q_truth": {"b0": 97.0, "x2": 5.0, "x2:x2": -2.5, "z2": -1.5, "x2:z2": 1.0, "sd": 2.0},
    "z2_effect_on_tokens": 0.0, "c_effect": 0.0,
    "residual_cv_tokens": [0.05, 0.10],
    "y1_models": "linear_17: 17 coeficientes + blocos em Y1; log_blockx2 (D24): ln(Y1) + blocos + bloco x X2, média e variância por Z na escala original pela média dos projetos de exp(eta + s2/2); Q sempre no modelo de 17 + blocos",
    "objective": "min mu_Y1 + lambda * sigma_Z(Y1), lambda = 1 (sigma só do ruído Z)",
    "constraint": "P(Q >= 95) >= 0.95 sob normalidade (resíduo incluído)",
    "noise_distribution": "Z1, Z2 independentes, níveis -1/0/+1 equiprováveis (distribuição operacional ainda pendente)",
}
LAMBDA, QMIN, ALPHA_Q = 1.0, 95.0, 0.05
Z95 = 1.6448536269514722


def _result_json(run_id: str) -> dict:
    hits = list((ROOT / "results").glob(f"P0*/pilot/{run_id}/result.json"))
    return json.loads(hits[0].read_text(encoding="utf-8"))


def pilot_anchors() -> dict:
    """Âncoras do modelo de custo, calculadas dos ensaios concluídos do piloto (sem números digitados à mão)."""
    rows = [r for r in csv.DictReader(open(PILOT_CSV, encoding="utf-8"))]
    obs = {r["run_id"]: _result_json(r["run_id"])["factors_observed"] for r in rows}
    num = lambda v: None if v in ("", "None", None) else float(v)
    none = lambda v: v in ("", "None")
    conv = {r["project"]: r for r in rows if none(r["x1"]) and not none(r["z1"])}
    low = {r["project"]: r for r in rows if not none(r["x1"])}
    ref = next(r for r in rows if none(r["z1"]))
    pairs = []
    # pacote Z inteiro: ensaio convencional do P03 contra a referência sem pacote (mesmo projeto e mesma 1a mensagem)
    pz = conv[ref["project"]]
    pairs.append({"what": f"Z ({pz['run_id']} - {ref['run_id']})", "observed": num(pz["first_request_cache_creation"]) - num(ref["first_request_cache_creation"]),
                  "estimated": obs[pz["run_id"]]["z1_history_tokens"]})
    # bloco X1: baixo contra convencional do mesmo projeto; PILOT-01 excluído (1o ensaio da sessão, cache inicial atípico)
    for p, r in sorted(low.items()):
        if p in conv and r["run_id"] != "PILOT-01" and num(r["first_request_cache_creation"]):
            pairs.append({"what": f"X1 ({r['run_id']} - {conv[p]['run_id']})",
                          "observed": num(r["first_request_cache_creation"]) - num(conv[p]["first_request_cache_creation"]),
                          "estimated": obs[r["run_id"]]["x1_context_tokens"]})
    for q in pairs:
        q["ratio"] = q["observed"] / q["estimated"]
    gamma = float(np.mean([q["ratio"] for q in pairs]))
    rpairs = [{"project": p, "low": low[p]["run_id"], "conv": conv[p]["run_id"], "ratio": num(low[p]["requests"]) / num(conv[p]["requests"])}
              for p in sorted(low) if p in conv and num(low[p]["requests"])]
    projects = {}
    for p, r in sorted(conv.items()):
        R, y = num(r["requests"]), num(r["tokens_total"])
        S = obs[r["run_id"]]["z1_history_tokens"]
        projects[p] = {"run_id": r["run_id"], "R": R, "Y1_conv": y, "S_conv": S, "A": y / R - gamma * S}
    return {"data_class": "pilot (n = 1 por configuração)", "gamma": gamma, "gamma_pairs": pairs,
            "r_x2_center": float(np.mean([q["ratio"] for q in rpairs])), "r_pairs": rpairs, "projects": projects}


def _nat(levels: list[float], coded):
    lo, ce, hi = levels
    coded = np.asarray(coded, float)
    return np.where(coded < 0, ce + (ce - lo) * coded, ce + (hi - ce) * coded)


def r_of_x2(x2, anc: dict):
    rc = anc["r_x2_center"]
    return rc + (ASSUMPTIONS["r_x2_high"] - rc) * np.asarray(x2, float)


def y1_true(anc: dict, lv: dict, pid: str, x1, x2, z1):
    p = anc["projects"][pid]
    S = _nat(lv["x1"], x1) + _nat(lv["z1"], z1)
    return p["R"] * r_of_x2(x2, anc) * (p["A"] + anc["gamma"] * S)


def q_true(x2, z2):
    t = ASSUMPTIONS["q_truth"]
    x2, z2 = np.asarray(x2, float), np.asarray(z2, float)
    return t["b0"] + t["x2"] * x2 + t["x2:x2"] * x2 ** 2 + t["z2"] * z2 + t["x2:z2"] * x2 * z2


def load_cad() -> list[dict]:
    return [{"x1": float(r["x1_coded"]), "x2": float(r["x2_coded"]), "z1": float(r["z1_coded"]), "z2": float(r["z2_coded"]),
             "c": float(r["c_coded"]), "pid": SLUG2PID[r["block_project"]]} for r in csv.DictReader(open(CAD_CSV, encoding="utf-8"))]


def campaign_cost(anc: dict, lv: dict, cad: list[dict] | None = None) -> dict:
    cad = cad or load_cad()
    y = np.array([y1_true(anc, lv, r["pid"], r["x1"], r["x2"], r["z1"]) for r in cad])
    return {"total": float(y.sum()), "mean": float(y.mean()), "max": float(y.max()), "min": float(y.min()), "n_runs": len(y)}


# ---------- superfícies robustas vetorizadas na grade ----------
def grid(n: int = 41) -> np.ndarray:
    g = np.linspace(-1, 1, n)
    return np.array([[a, b] for a in g for b in g])


def _surf(m: robust.RobustModel, X: np.ndarray, c: float):
    mu = m.b0 + m.tau * c + X @ (m.b + c * m.u) + np.einsum("ni,ij,nj->n", X, m.B, X)
    A = (m.g + c * m.v)[None, :] + X @ m.D
    var_z = np.einsum("ni,ij,nj->n", A, SZ, A) + 2 * np.trace(m.C @ SZ @ m.C @ SZ)
    return mu, var_z


def true_surfaces(anc: dict, lv: dict, X: np.ndarray, c: float):
    """Média e variância (por Z) da verdade, sobre a população dos 4 projetos (média dos blocos). Y1 é linear em Z1."""
    pids = sorted(anc["projects"])
    y0 = np.mean([y1_true(anc, lv, p, X[:, 0], X[:, 1], 0.0) for p in pids], axis=0)
    a1 = np.mean([y1_true(anc, lv, p, X[:, 0], X[:, 1], 1.0) for p in pids], axis=0) - y0
    muY, varY = y0, a1 ** 2 * SZ[0, 0]
    t = ASSUMPTIONS["q_truth"]
    muQ = q_true(X[:, 1], 0.0)
    aq = t["z2"] + t["x2:z2"] * X[:, 1]
    varQ = aq ** 2 * SZ[1, 1] + t["sd"] ** 2
    return muY, varY, muQ, varQ


def choose(muY, varY, muQ, varQ, region=None):
    """Mínimo de mu + lambda sigma sujeito a muQ - z95 sigmaQ >= QMIN [e x na região]. Devolve índice e valores (None se inviável)."""
    J = muY + LAMBDA * np.sqrt(np.maximum(varY, 0))
    g = QMIN - (muQ - Z95 * np.sqrt(np.maximum(varQ, 0)))
    ok = (g <= 0) if region is None else (g <= 0) & region
    if not ok.any():
        return None, J, g
    k = int(np.flatnonzero(ok)[np.argmin(J[ok])])
    return k, J, g


Y1_MODELS = ("linear_17", "log_blockx2")
Q_STRATEGIES = ("plug_in", "with_parameter_uncertainty", "reduced_models", "bonferroni_ellipse")
ELLIPSE_ALPHA, ELLIPSE_M = 0.05, 2   # confiança conjunta de 95 % nas duas respostas (Y1 e Q): 97,5 % em cada (Bonferroni)
VARIANTS = tuple(f"{m}|{q}" for m in Y1_MODELS for q in Q_STRATEGIES)
ZGRID = [(a, b) for a in (-1.0, 0.0, 1.0) for b in (-1.0, 0.0, 1.0)]   # Z1, Z2 equiprováveis: SZ = diag(2/3, 2/3)


def _data(cad: list[dict]) -> dict:
    d = {k: np.array([r[k] for r in cad]) for k in ("x1", "x2", "z1", "z2", "c")}
    return d | plan.block_columns([r["pid"] for r in cad])


def _grid_mats(spec: ModelSpec, X: np.ndarray) -> dict:
    """Matrizes do modelo na grade para cada (c, z, projeto): população = média dos 4 projetos na escala original."""
    n, out = len(X), {}
    for c in (-1.0, 1.0):
        for j, (z1, z2) in enumerate(ZGRID):
            for p in plan.BLOCK_IDS:
                d = {"x1": X[:, 0], "x2": X[:, 1], "z1": np.full(n, z1), "z2": np.full(n, z2), "c": np.full(n, c)}
                out[c, j, p] = spec.matrix(d | plan.block_columns([p] * n))
    return out


def log_surfaces(beta, sigma2: float, cols, mats: dict, c: float):
    """Média e variância por Z de Ybar(x, z) = média dos projetos de exp(eta + s2/2), Z na grade equiprovável."""
    Y = np.array([np.mean([np.exp(mats[c, j, p][:, cols] @ beta + sigma2 / 2) for p in plan.BLOCK_IDS], axis=0)
                  for j in range(len(ZGRID))])
    return Y.mean(axis=0), Y.var(axis=0)


def ellipse_radius(p: int, df: int, alpha: float = ELLIPSE_ALPHA, m: int = ELLIPSE_M) -> float:
    """Raio da elipse (elipsoide) de confiança dos coeficientes, (b - beta)' (X'X) (b - beta) <= p s2 F(1 - alpha/m; p, df):
    o pior caso de x'beta no elipsoide é x'b -/+ k ep(x'b), com k = sqrt(p F). Bonferroni: alpha/m por resposta."""
    return float(np.sqrt(p * stats.f.ppf(1 - alpha / m, p, df)))


def log_surfaces_upper(beta, cov, sigma2: float, cols, mats: dict, c: float, k: float):
    """Como log_surfaces, com eta no limite superior da elipse de confiança em cada ponto (limite conservador)."""
    out = []
    for j in range(len(ZGRID)):
        acc = []
        for p in plan.BLOCK_IDS:
            M = mats[c, j, p][:, cols]
            se = np.sqrt(np.einsum("ni,ij,nj->n", M, cov, M))
            acc.append(np.exp(M @ beta + k * se + sigma2 / 2))
        out.append(np.mean(acc, axis=0))
    Y = np.array(out)
    return Y.mean(axis=0), Y.var(axis=0)


def ellipse_runs_needed(n_grid: int = 41, max_reps: int = 40) -> dict:
    """Quantas réplicas do CAD tornariam viável a restrição de Q com a elipse de Bonferroni, sob a verdade hipotética de Q
    (sigma conhecido): menor m com max_x [LB_verdade(x) - k(m) sigma sqrt(x'(X'X)^-1 x / m)] >= QMIN."""
    cad = load_cad()
    sp = plan.analysis_spec(block_x2=False)
    Xd = sp.matrix(_data(cad))
    XtXi = np.linalg.inv(Xd.T @ Xd)
    X = grid(n_grid)
    t = ASSUMPTIONS["q_truth"]
    s = t["sd"]
    aq = t["z2"] + t["x2:z2"] * X[:, 1]
    lbt = q_true(X[:, 1], 0.0) - Z95 * np.sqrt(aq ** 2 * SZ[1, 1] + s ** 2)
    se0 = {c: s * np.sqrt(np.einsum("ni,ij,nj->n", G, XtXi, G)) for c in (-1.0, 1.0)
           for G in [sp.matrix({"x1": X[:, 0], "x2": X[:, 1], "z1": 0 * X[:, 0], "z2": 0 * X[:, 0], "c": c + 0 * X[:, 0]}
                               | {k: 0 * X[:, 0] for k in plan.block_columns([])})]}
    for m in range(1, max_reps + 1):
        k = ellipse_radius(sp.p, len(Xd) * m - sp.p)
        for c in (-1.0, 1.0):
            ok = lbt - k * se0[c] / np.sqrt(m) >= QMIN
            if ok.any():
                i = int(np.flatnonzero(ok)[np.argmax((lbt - k * se0[c] / np.sqrt(m))[ok])])
                return {"cad_replicates": m, "runs": len(Xd) * m, "k": k, "first_feasible_x": X[i].tolist(),
                        "true_best_lower_bound": float(lbt.max()), "assumption": "sigma de Q conhecido = verdade hipotética"}
    return {"cad_replicates": None, "runs": None, "true_best_lower_bound": float(lbt.max())}


def simulate(n_rep: int = 500, cv: float = 0.05, seed: int = 20261215, n_grid: int = 41, lv: dict | None = None,
             anc: dict | None = None, keep_first: bool = False, rho: float | None = None,
             y1_models: tuple = Y1_MODELS) -> dict:
    """rho: restrição esférica x'x <= rho^2 (D25), imposta igualmente à verdade e à estimativa; None = quadrado do CAD."""
    variants = [f"{m}|{q}" for m in y1_models for q in Q_STRATEGIES]
    anc = anc or pilot_anchors()
    lv = lv or plan._levels()
    cad = load_cad()
    data = _data(cad)
    spec_lin, spec_log = plan.analysis_spec(block_x2=False), plan.analysis_spec(block_x2=True)
    X = grid(n_grid)
    mats = _grid_mats(spec_log, X)
    col_of = {t: i for i, t in enumerate(spec_log.terms)}
    y_mean = np.array([y1_true(anc, lv, r["pid"], r["x1"], r["x2"], r["z1"]) for r in cad]) / 1e6   # milhões de tokens
    q_mean = q_true(data["x2"], data["z2"])
    # verdade: ótimo na mesma grade, para os dois níveis de c (c sem efeito na verdade)
    tsurf = {c: true_surfaces(anc, lv, X, c) for c in (-1.0, 1.0)}
    tsurf = {c: (s[0] / 1e6, s[1] / 1e12, s[2], s[3]) for c, s in tsurf.items()}
    region = None if rho is None else (X ** 2).sum(axis=1) <= rho ** 2 + 1e-12
    tcube = {c: choose(*s) for c, s in tsurf.items()}
    Jcube = min(tcube[c][1][tcube[c][0]] for c in tcube if tcube[c][0] is not None)
    tchoice = {c: choose(*s, region=region) for c, s in tsurf.items()}
    Jstar = min(tchoice[c][1][tchoice[c][0]] for c in tchoice if tchoice[c][0] is not None)
    cstar = min((c for c in tchoice if tchoice[c][0] is not None), key=lambda c: tchoice[c][1][tchoice[c][0]])
    xstar = X[tchoice[cstar][0]]
    true_coef = population_coefficients(anc, lv)
    # ajustes sem ruído no CAD: viés de especificação separado do ruído
    nf = fit_ols(data, y_mean, spec_lin)
    nf_log = fit_ols(data, np.log(y_mean), spec_log)
    zero = {k: 0 * X[:, 0] for k in plan.block_columns([])}
    Xg = {c: spec_lin.matrix({"x1": X[:, 0], "x2": X[:, 1], "z1": 0 * X[:, 0], "z2": 0 * X[:, 0], "c": c + 0 * X[:, 0]} | zero)
          for c in (-1.0, 1.0)}
    rng = np.random.default_rng(seed)
    reps, first = {v: [] for v in variants}, None
    coefs_rep = []
    for _ in range(n_rep):
        y = y_mean * (1 + cv * rng.standard_normal(len(y_mean)))
        q = q_mean + ASSUMPTIONS["q_truth"]["sd"] * rng.standard_normal(len(q_mean))
        fq = fit_ols(data, q, spec_lin)
        fqr, sq = reduce_fit(data, q, spec_lin)
        mq = {"full": robust.from_fit(fq.beta, spec_lin, plan.XS, plan.ZS, plan.C, fq.sigma2),
              "reduced": robust.from_fit(fqr.beta, sq, plan.XS, plan.ZS, plan.C, fqr.sigma2)}
        fy = fit_ols(data, y, spec_lin)
        coefs_rep.append(fy.coef())
        fyr, syr = reduce_fit(data, y, spec_lin)
        fl = fit_ols(data, np.log(y), spec_log)
        flr, slr = reduce_fit(data, np.log(y), spec_log)
        ysurf = {}   # (modelo de Y1, completo/reduzido, c) -> (média, variância por Z) na grade, M tokens
        for c in (-1.0, 1.0):
            for tag, f, sp in (("full", fy, spec_lin), ("reduced", fyr, syr)):
                ysurf["linear_17", tag, c] = _surf(robust.from_fit(f.beta, sp, plan.XS, plan.ZS, plan.C, f.sigma2), X, c)
            for tag, f, sp in (("full", fl, spec_log), ("reduced", flr, slr)):
                ysurf["log_blockx2", tag, c] = log_surfaces(f.beta, f.sigma2, [col_of[t] for t in sp.terms], mats, c)
        # elipse de confiança de Bonferroni (95 % conjunto): pior caso de Q (limite inferior) e de Y1 (limite superior)
        kq, ky_lin, ky_log = (ellipse_radius(f.spec.p, f.df_resid) for f in (fq, fy, fl))
        for c in (-1.0, 1.0):
            seq = np.sqrt(np.einsum("ni,ij,nj->n", Xg[c], fq.cov_beta, Xg[c]))
            ysurf["qlow", c] = kq * seq
            muY, vY = ysurf["linear_17", "full", c]
            ysurf["linear_17", "ellipse", c] = (muY + ky_lin * np.sqrt(np.einsum("ni,ij,nj->n", Xg[c], fy.cov_beta, Xg[c])), vY)
            ysurf["log_blockx2", "ellipse", c] = log_surfaces_upper(fl.beta, fl.cov_beta, fl.sigma2, list(range(spec_log.p)), mats, c, ky_log)
        r2 = {"linear_17": fy.diagnostics["R2_pred"], "log_blockx2": fl.diagnostics["R2_pred"]}
        for var in variants:
            ym, qs = var.split("|")
            tag = {"reduced_models": "reduced", "bonferroni_ellipse": "ellipse"}.get(qs, "full")
            qtag = "reduced" if tag == "reduced" else "full"
            best, qbound = None, -np.inf
            for c in (-1.0, 1.0):
                muY, vY = ysurf[ym, tag, c]
                muQ, vQ = _surf(mq[qtag], X, c)
                vQ = vQ + mq[qtag].sigma2
                if qs == "bonferroni_ellipse":
                    muQ = muQ - ysurf["qlow", c]
                if qs == "with_parameter_uncertainty":   # margem: variância do estimador da média de Q na grade
                    vQ = vQ + np.einsum("ni,ij,nj->n", Xg[c], fq.cov_beta, Xg[c])
                lb = muQ - Z95 * np.sqrt(np.maximum(vQ, 0))
                qbound = max(qbound, float(lb.max() if region is None else lb[region].max()))
                k, J, _ = choose(muY, vY, muQ, vQ, region=region)
                if k is not None and (best is None or J[k] < best[2]):
                    best = (c, k, J[k])
            if best is None:
                reps[var].append({"feasible_estimate": False, "best_Q_lower_bound": qbound})
                continue
            c, k, Jhat = best
            _, Jt, gt = tchoice[c]
            mqt, vqt = tsurf[c][2][k], tsurf[c][3][k]
            reps[var].append({"feasible_estimate": True, "x1": float(X[k, 0]), "x2": float(X[k, 1]), "c": c,
                              "regret_pct": float(100 * (Jt[k] - Jstar) / Jstar), "regret_vs_cube_pct": float(100 * (Jt[k] - Jcube) / Jcube), "true_feasible": bool(gt[k] <= 1e-9),
                              "true_P_Q_ge_qmin": float(stats.norm.sf((QMIN - mqt) / np.sqrt(vqt))),
                              "J_pred_error_pct": float(100 * (Jhat - Jt[k]) / Jt[k]), "best_Q_lower_bound": qbound,
                              "R2_pred_Y1": r2[ym], "R2_pred_Q": fq.diagnostics["R2_pred"]})
        if keep_first and first is None:
            first = {**{k2: v.tolist() for k2, v in data.items()}, "pid": [r["pid"] for r in cad], "Y1_Mtokens": y.tolist(), "Q": q.tolist()}
    terms = ["x1", "x2", "z1", "z2", "x1:x2", "x2:z1", "x1:z1", "x2^2", "c"]
    coefs = {t: {"true_population": true_coef[t], "noise_free_fit_on_CAD": nf.coef()[t],
                 "mean": float(np.mean([r[t] for r in coefs_rep])), "sd": float(np.std([r[t] for r in coefs_rep], ddof=1))} for t in terms}
    return {
        "data_class": "simulated", "cv": cv, "rho": rho, "true_optimum_cube_J_Mtokens": float(Jcube), "n_rep": n_rep, "seed": seed, "grid": n_grid,
        "true_optimum": {"x1": float(xstar[0]), "x2": float(xstar[1]), "c": cstar, "J_Mtokens": float(Jstar),
                         "x1_natural": float(_nat(lv["x1"], xstar[0])), "x2_natural": float(_nat(lv["x2"], xstar[1])),
                         "true_P_Q_ge_qmin": float(stats.norm.sf((QMIN - tsurf[cstar][2][tchoice[cstar][0]]) / np.sqrt(tsurf[cstar][3][tchoice[cstar][0]])))},
        "noise_free_fit_R2": {"linear_17": nf.diagnostics["R2"], "log_blockx2": nf_log.diagnostics["R2"]},
        "variants": {v: _summary(r, n_rep) for v, r in reps.items()},
        "coefficients_Y1_Mtokens_linear_17": coefs,
        "first_replicate": first,
    }


def reduce_fit(data, y, spec: ModelSpec, alpha: float = 0.05):
    """Eliminação regressiva hierárquica: retira o termo de maior p (> alpha) que não está contido em termo restante
    de ordem maior; intercepto e blocos ficam sempre. Devolve o ajuste e a especificação reduzida."""
    terms = list(spec.terms)
    while True:
        sp = ModelSpec(tuple(terms))
        f = fit_ols(data, y, sp)
        p = {t: r["p"] for t, r in zip(sp.terms, f.coef_table())}
        cand = [t for t in terms if t and not t[0].startswith("blk")
                and not any(len(o) > len(t) and set(t) <= set(o) for o in terms)]
        worst = max(cand, key=lambda t: p[t], default=None)
        if worst is None or p[worst] <= alpha:
            return f, sp
        terms.remove(worst)


def _summary(reps: list[dict], n_rep: int) -> dict:
    ok = [r for r in reps if r["feasible_estimate"]]
    lbq = np.array([r["best_Q_lower_bound"] for r in reps])
    best_lb = {"median": float(np.median(lbq)), "p10": float(np.quantile(lbq, 0.1)), "p90": float(np.quantile(lbq, 0.9))}
    if not ok:
        return {"share_feasible_estimate": 0.0, "best_Q_lower_bound": best_lb}
    feas = [r for r in ok if r["true_feasible"]]
    reg = np.array([r["regret_pct"] for r in feas])
    p = np.array([r["true_P_Q_ge_qmin"] for r in ok])
    return {"share_feasible_estimate": len(ok) / n_rep, "best_Q_lower_bound": best_lb,
            "share_true_feasible": len(feas) / len(ok),
            "true_P_Q_ge_qmin": {"median": float(np.median(p)), "p10": float(np.quantile(p, 0.1)), "min": float(p.min())},
            "regret_vs_cube_pct_among_true_feasible": ({"median": float(np.median([r["regret_vs_cube_pct"] for r in feas])),
                                                        "p90": float(np.quantile([r["regret_vs_cube_pct"] for r in feas], 0.9))} if feas else None),
            "regret_pct_among_true_feasible": ({"median": float(np.median(reg)), "p90": float(np.quantile(reg, 0.9)),
                                                "share_below_2pct": float(np.mean(reg < 2.0))} if len(reg) else None),
            "x2_chosen": {"median": float(np.median([r["x2"] for r in ok])), "p10": float(np.quantile([r["x2"] for r in ok], 0.1)),
                          "p90": float(np.quantile([r["x2"] for r in ok], 0.9))},
            "x1_chosen_median": float(np.median([r["x1"] for r in ok])),
            "J_pred_error_pct": {"median": float(np.median([r["J_pred_error_pct"] for r in ok])),
                                 "p10": float(np.quantile([r["J_pred_error_pct"] for r in ok], 0.1)),
                                 "p90": float(np.quantile([r["J_pred_error_pct"] for r in ok], 0.9))},
            "chosen_c_share_plus1": float(np.mean([r["c"] == 1.0 for r in ok])),
            "R2_pred": {"Y1_mean": float(np.mean([r["R2_pred_Y1"] for r in ok])), "Q_mean": float(np.mean([r["R2_pred_Q"] for r in ok]))}}


def population_coefficients(anc: dict, lv: dict) -> dict:
    """Coeficientes verdadeiros da média populacional (4 projetos) de Y1, em milhões de tokens: ajuste exato no fatorial 3^5
    (a média populacional da verdade está no espaço do modelo: só tem x1, x2, z1, x1x2 e x2z1)."""
    pts = np.array(np.meshgrid(*[[-1.0, 0.0, 1.0]] * 4, [-1.0, 1.0], indexing="ij")).reshape(5, -1).T
    d = dict(zip(["x1", "x2", "z1", "z2", "c"], pts.T))
    y = np.mean([y1_true(anc, lv, p, d["x1"], d["x2"], d["z1"]) for p in sorted(anc["projects"])], axis=0) / 1e6
    spec = combined_array(plan.XS, plan.ZS, c=plan.C)
    beta = np.linalg.lstsq(spec.matrix(d), y, rcond=None)[0]
    return dict(zip(spec.names, beta.tolist()))