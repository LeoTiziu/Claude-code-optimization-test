"""Estudo de simulação v1.1 para a L20 (protocolo v1.1, seção 9; D30). data_class = 'simulated': nada aqui é resultado empírico.

Diferenças em relação à simulação original (optsim, D23-D26, preservada como cenário histórico S0):
  * domínio EXECUTÁVEL: X1 nos níveis do DOE {1000, 2000, 3000}, X2 inteiro em 6..18 turnos, c em {padrão, antecipada}
    (78 candidatos enumerados; o ótimo verdadeiro é calculado no mesmo domínio, não em 14,7 turnos);
  * qualidade gerada por 8 requisitos com efeito latente de sessão (requisitos dependentes); sucesso = Q_req = 100;
    p_s verdadeira por quadratura de Gauss-Hermite, independente do ajuste;
  * tokens lognormais ancorados no piloto (optsim.y1_true) com efeitos multiplicativos; média e variância TOTAL na escala
    original (cenários Z x projetos x resíduo), não só sigma_Z;
  * restrição de sucesso L_{1-delta}[p_s] >= p_min, com comparadores plug-in, margem calibrada em sementes separadas,
    banda simultânea por bootstrap paramétrico, e confirmação independente (24 corridas, regra pré-registrada);
  * modelo de sucesso não estimável (sem falhas) => abstenção registrada, nunca probabilidade inventada.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

from . import moments, optsim, plan, quality
from .rsm import fit_ols

P_MIN = 0.95
LAMBDA = 1.0                         # J = mu_T + lambda * sqrt(V_T,total)  (regra de escolha pré-especificada)
N_CONF, CONF_MAX_FAIL = 24, 0        # confirmação: 24 corridas novas, aceita só com 0 falhas (pré-registrado)
N_BOOT, BAND_CONF = 300, 0.95
GH_T, GH_W = np.polynomial.hermite.hermgauss(40)
PIDS = list(plan.BLOCK_IDS)
X1_LEVELS = (-1.0, 0.0, 1.0)
X2_TURNS = np.arange(6, 19)
C_LEVELS = (-1.0, 1.0)


def domain() -> np.ndarray:
    """Candidatos executáveis (x1, x2, c) codificados; x2 = (turnos - 12) / 6."""
    return np.array([[a, (t - 12) / 6, c] for c in C_LEVELS for a in X1_LEVELS for t in X2_TURNS], float)


@dataclass(frozen=True)
class Truth:
    name: str
    description: str
    cv: float = 0.05
    hetero_x2: float = 0.0              # s(x2) = s0 * (1 + h * x2)
    tok_c: float = 0.0                  # efeito log de c (codificado +-1)
    tok_z2: float = 0.0                 # efeito log de z2
    tok_proj_x1: tuple = (0.0, 0.0, 0.0, 0.0)   # interação projeto x X1 (fora do modelo de análise)
    tok_x1z2: float = 0.0               # termo omitido x1:z2 (fora do modelo)
    q_a: tuple = (5.5,) * 8             # logit base por requisito
    q_x2: float = 1.0
    q_x2sq: float = -0.4
    q_z2: float = -0.4
    q_x2z2: float = 0.3
    q_x1: float = 0.15
    q_c: float = 0.0
    q_proj: tuple = (0.0, 0.0, 0.0, 0.0)
    q_proj_x2: tuple = (0.0, 0.0, 0.0, 0.0)   # projeto x X2 na qualidade (fora do modelo logístico)
    tau: float = 0.8                    # DP do efeito latente de sessão (dependência entre requisitos)
    profile: str = "uniform"
    rho: float = 0.0

    def with_cv(self, cv):
        return replace(self, cv=cv)


SCENARIOS = {
    "S1": Truth("S1", "tokens lognormais; 8 requisitos dependentes (sessão); falhas moderadas", q_a=(5.2,) * 8),
    "S2": Truth("S2", "qualidade próxima ao teto, falhas raras", q_a=(7.6,) * 8, q_x2=0.5, q_x2sq=-0.2, q_z2=-0.2, q_x2z2=0.1, tau=0.6),
    "S3": Truth("S3", "fronteira de qualidade informativa e interação controle x ruído", q_a=(4.6,) * 8, q_x2=1.8, q_x2sq=-0.6,
                q_z2=-0.7, q_x2z2=0.6),
    "S4": Truth("S4", "compactação com efeito (tokens -6 %, qualidade +), heterocedasticidade em X2, ruídos correlacionados (perfil intenso)",
                q_a=(5.2,) * 8, tok_c=-0.03, tok_z2=0.02, hetero_x2=0.5, q_c=0.25, profile="intense", rho=0.5),
    "S5": Truth("S5", "misspecificação: projeto x X1 nos tokens, x1:z2 omitido, projeto x X2 na qualidade", q_a=(5.2,) * 8,
                tok_proj_x1=(0.06, -0.04, 0.03, -0.05), tok_x1z2=0.03, q_proj=(0.4, -0.5, 0.3, -0.2), q_proj_x2=(0.5, -0.4, 0.2, -0.3)),
    "S6": Truth("S6", "região inviável: p_s < 0,95 em todo o domínio", q_a=(4.3,) * 8, q_x2=0.6, q_x2sq=-0.3),
}


# ---------- verdade ----------
class World:
    """Superfícies verdadeiras no domínio e gerador de dados de um cenário."""

    def __init__(self, truth: Truth, anc: dict | None = None, lv: dict | None = None):
        self.t = truth
        self.anc = anc or optsim.pilot_anchors()
        self.lv = lv or plan._levels()
        self.D = domain()
        self.Wz = moments.joint_weights(truth.profile, truth.rho).ravel()          # 9 cenários (z1 linhas, z2 colunas)
        self.Zk = np.array([[a, b] for a in moments.CODED_LEVELS for b in moments.CODED_LEVELS])
        self.wp = np.full(len(PIDS), 1 / len(PIDS))

    # tokens
    def log_extra(self, x1, x2, z1, z2, c, pid):
        t = self.t
        pi = PIDS.index(pid)
        return t.tok_c * c + t.tok_z2 * z2 + t.tok_proj_x1[pi] * x1 + t.tok_x1z2 * x1 * z2

    def s2(self, x2):
        s0 = np.sqrt(np.log(1 + self.t.cv ** 2))
        return (s0 * (1 + self.t.hetero_x2 * np.asarray(x2, float))) ** 2

    def token_mean(self, x1, x2, z1, z2, c, pid):
        return optsim.y1_true(self.anc, self.lv, pid, x1, x2, z1) / 1e6 * np.exp(self.log_extra(x1, x2, z1, z2, c, pid))

    # qualidade
    def q_lin(self, x1, x2, z2, c, pid):
        t = self.t
        pi = PIDS.index(pid)
        return (t.q_x2 * x2 + t.q_x2sq * x2 ** 2 + t.q_z2 * z2 + t.q_x2z2 * x2 * z2 + t.q_x1 * x1 + t.q_c * c
                + t.q_proj[pi] + t.q_proj_x2[pi] * x2)

    def p_success(self, x1, x2, z2, c, pid):
        """P(todos os 8 requisitos | X, Z, c, projeto), integrando o efeito de sessão por Gauss-Hermite."""
        q = np.asarray(self.q_lin(x1, x2, z2, c, pid), float)[..., None]
        u = np.sqrt(2) * self.t.tau * GH_T
        logp = sum(np.log(quality.sigmoid(a + q + u)) for a in self.t.q_a)
        return np.exp(logp) @ (GH_W / np.sqrt(np.pi))

    def surfaces(self) -> dict:
        """mu_T, V_T,total (M tokens) e p_s verdadeiros em cada candidato, população = 4 projetos (pesos iguais) x Z."""
        D = self.D
        mu, vt, ps = [], [], []
        for x1, x2, c in D:
            m = np.array([[self.token_mean(x1, x2, z1, z2, c, p) for z1, z2 in self.Zk] for p in PIDS])
            v = m ** 2 * (np.exp(self.s2(x2)) - 1)
            mm = moments.two_level_moments(m, v, self.Wz, self.wp)
            mu.append(mm["mean"])
            vt.append(mm["var_total"])
            pss = np.array([[self.p_success(x1, x2, z2, c, p) for _, z2 in self.Zk] for p in PIDS])
            ps.append(float(self.wp @ pss @ self.Wz))
        mu, vt, ps = map(np.array, (mu, vt, ps))
        J = mu + LAMBDA * np.sqrt(vt)
        feas = ps >= P_MIN
        k = int(np.flatnonzero(feas)[np.argmin(J[feas])]) if feas.any() else None
        return {"mu": mu, "var": vt, "p_s": ps, "J": J, "feasible": feas, "k_star": k,
                "J_star": float(J[k]) if k is not None else None}

    def draw(self, rows: list[dict], rng) -> dict:
        """Tokens (M) e resultado por requisito para corridas (x1, x2, z1, z2, c, pid)."""
        n = len(rows)
        x1, x2, z1, z2, c = (np.array([r[k] for r in rows], float) for k in ("x1", "x2", "z1", "z2", "c"))
        pid = [r["pid"] for r in rows]
        m = np.array([self.token_mean(x1[i], x2[i], z1[i], z2[i], c[i], pid[i]) for i in range(n)])
        s2 = self.s2(x2)
        T = m * np.exp(np.sqrt(s2) * rng.standard_normal(n) - s2 / 2)
        q = np.array([self.q_lin(x1[i], x2[i], z2[i], c[i], pid[i]) for i in range(n)])
        u = self.t.tau * rng.standard_normal(n)
        S = np.column_stack([rng.random(n) < quality.sigmoid(a + q + u) for a in self.t.q_a])
        return {"T": T, "S_req": S, "success": S.all(axis=1).astype(float), "Q_req": 12.5 * S.sum(axis=1)}

    def confirmation_rows(self, cand, n: int, rng) -> list[dict]:
        """n corridas novas no candidato: projetos em rodízio, Z sorteado da distribuição operacional."""
        idx = rng.choice(len(self.Zk), size=n, p=self.Wz)
        return [{"x1": cand[0], "x2": cand[1], "z1": self.Zk[j][0], "z2": self.Zk[j][1], "c": cand[2], "pid": PIDS[i % len(PIDS)]}
                for i, j in enumerate(idx)]


# ---------- estimação ----------
Q_TERMS = ("1", "x1", "x2", "x2^2", "z1", "z2", "x2:z2", "c") + tuple(f"blk{b}" for b in PIDS[:-1])


def q_matrix(x1, x2, z1, z2, c, pids) -> np.ndarray:
    blk = plan.block_columns(pids)
    n = len(pids)
    cols = [np.ones(n), x1, x2, x2 ** 2, z1, z2, x2 * z2, c] + [blk[f"blk{b}"] for b in PIDS[:-1]]
    return np.column_stack([np.broadcast_to(np.asarray(v, float), (n,)) for v in cols])


class Estimator:
    """Ajuste por réplica: ln(T) com blocos e bloco x X2 (D24) e logística ridge do sucesso. Predição no domínio inteiro."""

    def __init__(self, world: World):
        self.w = world
        self.spec = plan.analysis_spec(block_x2=True)
        D, Zk = world.D, world.Zk
        self.nD, self.nZ, self.nP = len(D), len(Zk), len(PIDS)
        g = np.array([(d, k, p) for d in range(self.nD) for k in range(self.nZ) for p in range(self.nP)])
        self.g = g
        cols = {"x1": D[g[:, 0], 0], "x2": D[g[:, 0], 1], "z1": Zk[g[:, 1], 0], "z2": Zk[g[:, 1], 1], "c": D[g[:, 0], 2]}
        pids = [PIDS[p] for p in g[:, 2]]
        self.Mt = self.spec.matrix(cols | plan.block_columns(pids))
        self.Mq = q_matrix(cols["x1"], cols["x2"], cols["z1"], cols["z2"], cols["c"], pids)
        self.x2g = cols["x2"]
        self.wgt = (world.Wz[g[:, 1]] * world.wp[g[:, 2]])

    def fit(self, rows: list[dict], y: dict) -> dict:
        data = {k: np.array([r[k] for r in rows], float) for k in ("x1", "x2", "z1", "z2", "c")}
        pids = [r["pid"] for r in rows]
        data |= plan.block_columns(pids)
        ft = fit_ols(data, np.log(y["T"]), self.spec)
        fq = quality.fit_logistic(q_matrix(data["x1"], data["x2"], data["z1"], data["z2"], data["c"], pids), y["success"])
        return {"tok": ft, "q": fq}

    def token_surfaces(self, ft) -> tuple[np.ndarray, np.ndarray]:
        eta = self.Mt @ ft.beta
        m, v = moments.lognormal_conditional(eta, ft.sigma2)
        m = m.reshape(self.nD, self.nZ, self.nP).transpose(0, 2, 1)
        v = v.reshape(self.nD, self.nZ, self.nP).transpose(0, 2, 1)
        mu = np.einsum("dpk,k,p->d", m, self.w.Wz, self.w.wp)
        vres = np.einsum("dpk,k,p->d", v, self.w.Wz, self.w.wp)
        vsc = np.einsum("dpk,k,p->d", (m - mu[:, None, None]) ** 2, self.w.Wz, self.w.wp)
        return mu, vres + vsc

    def p_hat(self, beta) -> np.ndarray:
        """p_s estimada por candidato; beta pode ser (p,) ou (B, p)."""
        b = np.atleast_2d(beta)
        P = quality.sigmoid(self.Mq @ b.T)                           # (nG, B)
        out = (P * self.wgt[:, None]).reshape(self.nD, self.nZ * self.nP, -1).sum(axis=1)
        return out[:, 0] if np.ndim(beta) == 1 else out.T


def _choose(J, L, p_min=P_MIN):
    ok = L >= p_min
    return int(np.flatnonzero(ok)[np.argmin(J[ok])]) if ok.any() else None


def band_lower(est: Estimator, fq: dict, rng, n_boot: int = N_BOOT, conf: float = BAND_CONF):
    """Banda inferior simultânea no domínio por bootstrap paramétrico (beta* ~ N(beta_hat, cov)) e máximo studentizado."""
    ph = est.p_hat(fq["beta"])
    B = rng.multivariate_normal(fq["beta"], fq["cov"], size=n_boot, method="eigh")
    Pb = est.p_hat(B)
    sd = Pb.std(axis=0, ddof=1) + 1e-12
    tmax = np.max((ph - Pb) / sd, axis=1)
    q = float(np.quantile(tmax, conf))
    return ph - q * sd, q


def confirm(world: World, cand, rng, n: int = N_CONF, max_fail: int = CONF_MAX_FAIL) -> dict:
    rows = world.confirmation_rows(cand, n, rng)
    s = world.draw(rows, rng)["success"]
    k = int(s.sum())
    return {"accepted": (n - k) <= max_fail, "successes": k, "n": n,
            "cp_lower_95": quality.clopper_pearson_lower(k, n, 0.95)}


METHODS = ("plug_in", "calibrated_margin", "simultaneous_band", "plug_in+confirmation", "band+confirmation", "sequential_band")


def one_replicate(world: World, est: Estimator, truth_s: dict, cad: list[dict], rng, margin: float) -> dict:
    y = world.draw(cad, rng)
    f = est.fit(cad, y)
    mu, vt = est.token_surfaces(f["tok"])
    J = mu + LAMBDA * np.sqrt(vt)
    fq = f["q"]
    out = {"q_status": fq["status"], "failures": int(len(cad) - y["success"].sum())}
    estimable = fq["beta"] is not None and fq["status"] != "not_estimable"
    picks: dict[str, int | None] = {}
    L_band = None
    if estimable:
        ph = est.p_hat(fq["beta"])
        picks["plug_in"] = _choose(J, ph)
        picks["calibrated_margin"] = _choose(J, ph - margin)
        L_band, qband = band_lower(est, fq, rng)
        picks["simultaneous_band"] = _choose(J, L_band)
        out["band_q"] = qband
        out["band_sim_coverage"] = bool(np.all(L_band <= truth_s["p_s"] + 1e-12))
    else:
        ph = None
        for m in ("plug_in", "calibrated_margin", "simultaneous_band"):
            picks[m] = None
    # confirmação independente: candidato do plug-in (ou, sem modelo estimável, o de menor J estimado)
    for name, base in (("plug_in+confirmation", "plug_in"), ("band+confirmation", "simultaneous_band")):
        cand = picks[base] if estimable else int(np.argmin(J))
        if cand is None:
            picks[name] = None
            continue
        cres = confirm(world, world.D[cand], rng)
        picks[name] = cand if cres["accepted"] else None
        out[f"{name}|confirmation"] = cres
    # ampliação sequencial (mesmo orçamento de 88 corridas): 24 corridas perto da fronteira, reajuste, banda
    if estimable:
        near = np.argsort(np.where(ph >= P_MIN - 0.05, J, np.inf))[:4]
        near = [int(k) for k in near if np.isfinite(J[k])] or [int(np.argmin(J))]
    else:
        near = [int(k) for k in np.argsort(J)[:4]]
    extra = []
    for j, k in enumerate(near):
        extra += world.confirmation_rows(world.D[k], N_CONF // len(near), rng)
    y2 = world.draw(extra, rng)
    yy = {"T": np.concatenate([y["T"], y2["T"]]), "success": np.concatenate([y["success"], y2["success"]])}
    f2 = est.fit(cad + extra, yy)
    if f2["q"]["beta"] is not None and f2["q"]["status"] != "not_estimable":
        mu2, vt2 = est.token_surfaces(f2["tok"])
        L2, _ = band_lower(est, f2["q"], rng)
        picks["sequential_band"] = _choose(mu2 + LAMBDA * np.sqrt(vt2), L2)
    else:
        picks["sequential_band"] = None
    out["picks"] = picks
    for m, k in picks.items():
        if k is None:
            continue
        out[f"{m}|err"] = {"mu_rel": float((mu[k] - truth_s["mu"][k]) / truth_s["mu"][k]),
                           "var_rel": float((vt[k] - truth_s["var"][k]) / truth_s["var"][k]),
                           "p_abs": None if ph is None else float(ph[k] - truth_s["p_s"][k])}
        if m == "simultaneous_band" and L_band is not None:
            out[f"{m}|pointwise_cover"] = bool(L_band[k] <= truth_s["p_s"][k] + 1e-12)
    return out


def summarize(reps: list[dict], truth_s: dict, n_runs: dict) -> dict:
    n = len(reps)
    res = {}
    for m in METHODS:
        ks = [r["picks"][m] for r in reps]
        ret = [k for k in ks if k is not None]
        tf = [k for k in ret if truth_s["feasible"][k]]
        ff = [k for k in ret if not truth_s["feasible"][k]]
        se = lambda p: float(np.sqrt(p * (1 - p) / n))
        d = {"n_rep": n, "runs_per_replicate": n_runs[m],
             "share_declared_feasible": len(ret) / n,
             "share_true_feasible_among_declared": (len(tf) / len(ret)) if ret else None,
             "share_total_true_feasible": len(tf) / n, "share_total_false_solution": len(ff) / n,
             "share_total_no_solution": (n - len(ret)) / n,
             "mc_se_false_solution": se(len(ff) / n), "mc_se_true_feasible": se(len(tf) / n)}
        if ff:
            viol = P_MIN - truth_s["p_s"][ff]
            d["violation_p_s"] = {"median": float(np.median(viol)), "max": float(viol.max())}
        if tf and truth_s["J_star"] is not None:
            reg = 100 * (truth_s["J"][tf] - truth_s["J_star"]) / truth_s["J_star"]
            d["regret_pct_among_true_feasible"] = {"median": float(np.median(reg)), "p90": float(np.quantile(reg, 0.9))}
        errs = [r[f"{m}|err"] for r in reps if f"{m}|err" in r]
        if errs:
            d["prediction_error_at_choice"] = {
                "mu_rel_median": float(np.median([e["mu_rel"] for e in errs])),
                "var_rel_median": float(np.median([e["var_rel"] for e in errs])),
                "p_abs_median": (float(np.median([e["p_abs"] for e in errs if e["p_abs"] is not None]))
                                 if any(e["p_abs"] is not None for e in errs) else None)}
        res[m] = d
    cov = [r["band_sim_coverage"] for r in reps if "band_sim_coverage" in r]
    pw = [r["simultaneous_band|pointwise_cover"] for r in reps if "simultaneous_band|pointwise_cover" in r]
    st = {}
    for r in reps:
        st[r["q_status"]] = st.get(r["q_status"], 0) + 1
    return {"methods": res, "quality_model_status": st,
            "band_simultaneous_coverage": {"share": float(np.mean(cov)) if cov else None, "n": len(cov), "nominal": BAND_CONF},
            "band_pointwise_coverage_at_choice": {"share": float(np.mean(pw)) if pw else None, "n": len(pw)},
            "failures_in_64_runs": {"median": float(np.median([r["failures"] for r in reps])),
                                    "share_zero": float(np.mean([r["failures"] == 0 for r in reps]))}}


def truth_summary(world: World, ts: dict) -> dict:
    D = world.D
    k = ts["k_star"]
    return {"description": world.t.description, "parameters": world.t.__dict__,
            "p_s_range": [float(ts["p_s"].min()), float(ts["p_s"].max())],
            "n_candidates": len(D), "n_true_feasible": int(ts["feasible"].sum()),
            "true_optimum": None if k is None else {"x1_coded": float(D[k, 0]), "x2_turns": int(round(12 + 6 * D[k, 1])),
                                                    "c": float(D[k, 2]), "J_Mtokens": ts["J_star"], "p_s": float(ts["p_s"][k]),
                                                    "mu_Mtokens": float(ts["mu"][k]), "sd_total_Mtokens": float(np.sqrt(ts["var"][k]))}}


def run_scenario(truth: Truth, n_rep: int, seed: int, margin: float, cad: list[dict] | None = None) -> dict:
    cad = cad or optsim.load_cad()
    world = World(truth)
    est = Estimator(world)
    ts = world.surfaces()
    rng = np.random.default_rng(seed)
    reps = [one_replicate(world, est, ts, cad, rng, margin) for _ in range(n_rep)]
    n_runs = {m: len(cad) + (N_CONF if ("confirmation" in m or m == "sequential_band") else 0) for m in METHODS}
    return {"scenario": truth.name, "cv": truth.cv, "seed": seed, "truth": truth_summary(world, ts),
            "summary": summarize(reps, ts, n_runs)}


def calibrate_margin(truths: list[Truth], n_rep: int, seed: int, grid=None, target_false: float = 0.10) -> dict:
    """Menor margem m tal que a fração de soluções falsas ENTRE as declaradas (plug-in com margem) <= alvo, nos cenários e
    sementes de calibração (separados da avaliação final)."""
    grid = np.round(np.arange(0, 0.201, 0.005), 3) if grid is None else grid
    cad = optsim.load_cad()
    rec = []
    for i, t in enumerate(truths):
        world = World(t)
        est = Estimator(world)
        ts = world.surfaces()
        rng = np.random.default_rng(seed + 1000 * i)
        for _ in range(n_rep):
            y = world.draw(cad, rng)
            f = est.fit(cad, y)
            if f["q"]["beta"] is None or f["q"]["status"] == "not_estimable":
                continue
            mu, vt = est.token_surfaces(f["tok"])
            J = mu + LAMBDA * np.sqrt(vt)
            ph = est.p_hat(f["q"]["beta"])
            rec.append([(lambda k: None if k is None else bool(ts["feasible"][k]))(_choose(J, ph - m)) for m in grid])
    table = []
    chosen = None
    for j, m in enumerate(grid):
        col = [r[j] for r in rec if r[j] is not None]
        false = (sum(not v for v in col) / len(col)) if col else 0.0
        table.append({"margin": float(m), "declared": len(col), "false_among_declared": false})
        if chosen is None and col and false <= target_false:
            chosen = float(m)
    return {"margin": chosen if chosen is not None else float(grid[-1]), "target_false_among_declared": target_false,
            "status": "target_reached" if chosen is not None else "target_not_reached_with_nonempty_declarations: margem = fim da grade (abstenção)",
            "calibration_scenarios": [t.name for t in truths], "n_rep_each": n_rep, "seed": seed, "fits_used": len(rec), "table": table}
