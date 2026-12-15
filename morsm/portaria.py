"""Portaria de modelos por resposta e finalidade (protocolo v1.1, seção 14; D33).

Decide, com critérios fixados ANTES de ver os dados (CRITERIA, versão PORTARIA-v1), se um modelo ajustado é:
  fit_for_optimization  : pode alimentar a otimização (com as ressalvas listadas);
  fit_for_exploration   : descreve tendências, mas não pode escolher configuração;
  insufficient_evidence : não estimável ou sem validação possível.
Nunca promove um modelo por ausência de alternativa e não escolhe modelo só pelo R² de predição.

Validação por projeto excluído (leave-one-project-out): em cada dobra os blocos são recodificados com os projetos de
treino, a seleção de termos (se houver) roda DENTRO da dobra, e o projeto excluído é previsto sem efeito de bloco próprio
(média dos projetos de treino): o efeito fixo do projeto retido nunca é estimado com as respostas dele.

Dados reais (classe != simulated/fixture) exigem o relatório do analisador estatístico (`analise_estatistica.py`) com
uso compatível e sem ERRO não justificado; sem ele, o teto é fit_for_exploration.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

from . import quality
from .rsm import fit_ols
from .terms import ModelSpec, canonical

CRITERIA = {
    "version": "PORTARIA-v1 (provisória; congelar antes da campanha de modelagem)",
    "min_df_resid": 5,
    "min_groups_for_cv": 3,
    "continuous": {"lack_of_fit_alpha": 0.05, "max_cook": 1.0, "min_r2_cv": 0.5, "min_pi_coverage": 0.80,
                   "pi_nominal": 0.95, "max_abs_group_bias_over_rmse": 2.0, "shapiro_alpha": 0.01, "bp_alpha": 0.05,
                   "min_pure_error_df": 3, "min_rank_stability": 0.5},
    "binary": {"min_epv": 2.0, "min_brier_skill": 0.0, "max_abs_citl": 0.05, "calib_slope_range": [0.5, 2.0]},
    "analyzer_required_for": ["real", "pilot", "modeling", "internal_validation", "external_validation",
                              "development_confirmation", "external_static", "adaptive_prospective"],
}
PURPOSES = ("description", "prediction", "optimization", "confirmation")


# ---------------- blocos por dobra ----------------
def block_design(base: ModelSpec, pids, block_ids, block_x: tuple = ()) -> tuple[ModelSpec, dict]:
    """Spec com blocos em soma zero entre block_ids (+ bloco x variáveis em block_x) e colunas para os pids dados.
    Projeto fora de block_ids recebe 0 em todas as colunas de bloco (= média dos projetos de treino)."""
    ids = list(block_ids)
    cols = {}
    for b in ids[:-1]:
        cols[f"blk{b}"] = np.array([1.0 if p == b else (-1.0 if p == ids[-1] else 0.0) for p in pids])
    extra = [(f"blk{b}",) for b in ids[:-1]] + [canonical((x, f"blk{b}")) for x in block_x for b in ids[:-1]]
    return ModelSpec(tuple(base.terms) + tuple(extra)), cols


def _sub(data: dict, mask) -> dict:
    return {k: np.asarray(v)[mask] for k, v in data.items()}


def _analyzer_check(data_class: str, purpose: str, report: dict | None) -> dict:
    if data_class not in CRITERIA["analyzer_required_for"]:
        return {"required": False}
    if report is None:
        return {"required": True, "ok": False, "reason": "analisador estatístico obrigatório não executado para dado real"}
    uso_ok = purpose != "optimization" or report.get("uso") == "otimizacao"
    errs = int(report.get("n_erros", 0))
    just = bool(report.get("justificativa"))
    ok = uso_ok and (errs == 0 or just)
    return {"required": True, "ok": ok, "veredito": report.get("veredito"), "n_erros": errs, "justified": just,
            "reason": None if ok else ("uso do analisador diferente da finalidade" if not uso_ok else "ERRO do analisador sem justificativa")}


# ---------------- resposta contínua ----------------
def assess_continuous(data: dict, y, base: ModelSpec, pids, *, response: str, purpose: str, data_class: str,
                      transform: str = "none", block_x: tuple = (), select=None, analyzer_report: dict | None = None,
                      candidates: dict | None = None, target: str = "known_projects") -> dict:
    """data: variáveis sem colunas de bloco; base: termos sem bloco; pids: projeto de cada corrida.
    target: 'known_projects' (escolher X para os projetos do grupo A: vale a variação DENTRO do projeto excluído, com o nível
    removido) ou 'new_project' (projeto inédito: o nível também precisa ser previsto, sem efeito de bloco conhecido).
    select(data_with_blocks, y, spec) -> (fit, spec) opcional (seleção de termos), aplicada também dentro de cada dobra.
    candidates: dict de variáveis (sem bloco) para checar a estabilidade do ranking (argmin da média prevista) entre dobras."""
    if purpose not in PURPOSES:
        raise ValueError(purpose)
    C = CRITERIA["continuous"]
    y = np.asarray(y, float)
    pids = np.asarray(pids)
    groups = sorted(set(pids.tolist()))
    out = {"response": response, "purpose": purpose, "data_class": data_class, "transform": transform, "criteria": CRITERIA["version"],
           "n": len(y), "groups": groups, "errors": [], "warnings": [], "limitations": []}
    spec, bcols = block_design(base, pids, groups, block_x)
    full = data | bcols
    try:
        fit, spec_f = (select(full, y, spec) if select else (fit_ols(full, y, spec), spec))
    except (np.linalg.LinAlgError, ValueError) as e:
        return out | {"verdict": "insufficient_evidence", "reason": f"modelo não estimável: {e}"}
    d = fit.diagnostics
    out["fit"] = {"p": spec_f.p, "terms": spec_f.names, "df_resid": fit.df_resid, "R2": d["R2"], "R2_adj": d["R2_adj"],
                  "R2_pred_PRESS": d["R2_pred"], "sigma": d["sigma"], "coef": fit.coef_table()}
    if fit.df_resid < CRITERIA["min_df_resid"]:
        return out | {"verdict": "insufficient_evidence", "reason": f"g.l. residuais {fit.df_resid} < {CRITERIA['min_df_resid']}"}
    lof = d["lack_of_fit"]
    out["lack_of_fit"] = lof
    if lof and lof.get("estimable"):
        if lof["p"] < C["lack_of_fit_alpha"]:
            out["errors"].append(f"falta de ajuste significativa (p = {lof['p']:.3g})")
        if lof["df_pure_error"] < C["min_pure_error_df"]:
            out["warnings"].append(f"erro puro com só {lof['df_pure_error']} g.l.")
    else:
        out["warnings"].append("falta de ajuste não testável (sem réplicas suficientes)")
    if d["cooks_distance_max"] > C["max_cook"]:
        out["errors"].append(f"observação influente (Cook máx. {d['cooks_distance_max']:.2f})")
    elif d["influential_idx"]:
        out["warnings"].append(f"{len(d['influential_idx'])} observação(ões) com Cook > 4/n")
    if d["shapiro_p"] is not None and d["shapiro_p"] < C["shapiro_alpha"]:
        out["warnings"].append(f"resíduos não normais (Shapiro p = {d['shapiro_p']:.3g})")
    bp = d["breusch_pagan"]
    if bp and bp["p"] < C["bp_alpha"]:
        out["warnings"].append(f"heterocedasticidade (Breusch-Pagan p = {bp['p']:.3g}); considerar transformação ou pesos")
    # validação por projeto excluído
    cv = None
    if len(groups) >= CRITERIA["min_groups_for_cv"]:
        cv = _lopo_continuous(data, y, base, pids, groups, block_x, select, candidates, C["pi_nominal"])
        out["cv_leave_one_project_out"] = cv
        if cv.get("failed_folds"):
            out["errors"].append(f"dobras não estimáveis: {cv['failed_folds']}")
    else:
        out["limitations"].append("menos de 3 projetos: sem validação por projeto excluído")
    out["limitations"].append(f"validação com {len(groups)} projetos: estimativa de generalização instável; não representa população ampla")
    out["analyzer"] = _analyzer_check(data_class, purpose, analyzer_report)
    if target not in ("known_projects", "new_project"):
        raise ValueError(target)
    out["target"] = target
    r2k, covk = ("R2_cv_within_project", "pi_coverage_within_project") if target == "known_projects" else ("R2_cv", "pi_coverage")
    if cv is not None and target == "known_projects" and cv.get("R2_cv") is not None and cv["R2_cv"] < C["min_r2_cv"]:
        out["limitations"].append(f"nível de projeto inédito não previsível (R² por projeto excluído no nível = {cv['R2_cv']:.3f}): "
                                  "política para projeto novo exige W ou marginalização com incerteza entre projetos")
    # veredito
    if cv is None or cv.get(r2k) is None or cv[r2k] <= 0:
        verdict, reason = "insufficient_evidence", f"sem validação externa ao ajuste ou {r2k} <= 0"
    else:
        reasons = []
        if out["errors"]:
            reasons.append("erros: " + "; ".join(out["errors"]))
        if cv[r2k] < C["min_r2_cv"]:
            reasons.append(f"{r2k} = {cv[r2k]:.3f} < {C['min_r2_cv']}")
        if cv[covk] < C["min_pi_coverage"]:
            reasons.append(f"cobertura do intervalo de predição ({covk}) {cv[covk]:.2f} < {C['min_pi_coverage']}")
        if target == "new_project" and cv["max_abs_group_bias_over_rmse"] > C["max_abs_group_bias_over_rmse"]:
            reasons.append("viés sistemático em projeto excluído")
        if cv.get("rank_stability") is not None and cv["rank_stability"] < C["min_rank_stability"]:
            reasons.append(f"ranking instável entre dobras ({cv['rank_stability']:.2f})")
        if out["analyzer"].get("required") and not out["analyzer"]["ok"]:
            reasons.append(out["analyzer"]["reason"])
        if purpose == "optimization" and not reasons:
            verdict, reason = "fit_for_optimization", "todos os critérios PORTARIA-v1 atendidos (ver avisos e limitações)"
        elif purpose == "optimization":
            verdict, reason = "fit_for_exploration", "; ".join(reasons)
        else:
            verdict, reason = ("fit_for_exploration" if reasons else f"fit_for_{purpose}"), ("; ".join(reasons) or "critérios atendidos")
    return out | {"verdict": verdict, "reason": reason}


def _lopo_continuous(data, y, base, pids, groups, block_x, select, candidates, nominal):
    preds, half = np.full(len(y), np.nan), np.full(len(y), np.nan)
    per, failed, best = {}, [], []
    for g in groups:
        tr, te = pids != g, pids == g
        trg = [x for x in groups if x != g]
        spec, bc = block_design(base, pids[tr], trg, block_x)
        try:
            fit, sp = select(_sub(data, tr) | bc, y[tr], spec) if select else (fit_ols(_sub(data, tr) | bc, y[tr], spec), spec)
        except (np.linalg.LinAlgError, ValueError):
            failed.append(g)
            continue
        _, bte = block_design(base, pids[te], trg, block_x)
        Xte = sp.matrix(_sub(data, te) | bte)
        mu = Xte @ fit.beta
        var_mean = np.einsum("ij,jk,ik->i", Xte, fit.cov_beta, Xte)
        tq = stats.t.ppf(0.5 + nominal / 2, fit.df_resid)
        preds[te] = mu
        half[te] = tq * np.sqrt(fit.sigma2 + var_mean)
        e = y[te] - mu
        per[str(g)] = {"n": int(te.sum()), "RMSE": float(np.sqrt(np.mean(e ** 2))), "bias": float(np.mean(e)),
                       "mean_sq_std_err": float(np.mean(e ** 2 / (fit.sigma2 + var_mean)))}
        if candidates is not None:
            _, bz = block_design(base, ["__novo__"] * len(next(iter(candidates.values()))), trg, block_x)
            best.append(int(np.argmin(sp.matrix(candidates | bz) @ fit.beta)))
    ok = ~np.isnan(preds)
    if not ok.any():
        return {"R2_cv": None, "R2_cv_within_project": None, "failed_folds": failed}
    e = y[ok] - preds[ok]
    sst = float(np.sum((y[ok] - y[ok].mean()) ** 2))
    rmse = float(np.sqrt(np.mean(e ** 2)))
    # variação dentro do projeto (alvo: projetos conhecidos): remove o nível de cada projeto excluído dos dois lados
    yc, pc = y.copy(), preds.copy()
    for g in groups:
        m = (pids == g) & ok
        if m.any():
            yc[m] -= y[m].mean()
            pc[m] -= preds[m].mean()
    ec = yc[ok] - pc[ok]
    sstc = float(np.sum(yc[ok] ** 2))
    out = {"R2_cv": float(1 - np.sum(e ** 2) / sst) if sst > 0 else None, "RMSE_cv": rmse, "MAE_cv": float(np.mean(np.abs(e))),
           "R2_cv_within_project": float(1 - np.sum(ec ** 2) / sstc) if sstc > 0 else None,
           "RMSE_cv_within_project": float(np.sqrt(np.mean(ec ** 2))),
           "pi_coverage_within_project": float(np.mean(np.abs(ec) <= half[ok])),
           "pi_coverage": float(np.mean(np.abs(e) <= half[ok])), "pi_nominal": nominal, "per_project": per,
           "max_abs_group_bias_over_rmse": max(abs(v["bias"]) for v in per.values()) / rmse if rmse > 0 else 0.0,
           "variance_ratio_observed_over_predicted": float(np.mean([v["mean_sq_std_err"] for v in per.values()])),
           "failed_folds": failed,
           "selection_within_folds": select is not None, "held_out_block_effect": "nulo (média dos projetos de treino)"}
    if best:
        vals, counts = np.unique(best, return_counts=True)
        out["rank_stability"] = float(counts.max() / len(best))
        out["argmin_by_fold"] = best
    return out


# ---------------- resposta binária ----------------
def assess_binary(X_base: np.ndarray, names: list[str], y, pids, *, response: str, purpose: str, data_class: str,
                  ridge: float = 1.0, analyzer_report: dict | None = None) -> dict:
    """X_base com intercepto na coluna 0 e sem blocos; blocos em soma zero adicionados por dobra.
    Métricas no projeto excluído: Brier, log-loss, skill de Brier contra a taxa-base de treino, calibração-no-geral e inclinação."""
    if purpose not in PURPOSES:
        raise ValueError(purpose)
    B = CRITERIA["binary"]
    y = np.asarray(y, float)
    pids = np.asarray(pids)
    groups = sorted(set(pids.tolist()))
    out = {"response": response, "purpose": purpose, "data_class": data_class, "criteria": CRITERIA["version"], "n": len(y),
           "events": int(y.sum()), "non_events": int(len(y) - y.sum()), "groups": groups, "errors": [], "warnings": [], "limitations": []}

    def blk(p, ids):
        ids = list(ids)
        return np.column_stack([[1.0 if q == b else (-1.0 if q == ids[-1] else 0.0) for q in p] for b in ids[:-1]]) if len(ids) > 1 else np.empty((len(p), 0))

    f = quality.fit_logistic(np.hstack([X_base, blk(pids, groups)]), y, ridge=ridge)
    out["fit"] = {k: f[k] for k in ("status", "epv", "events_minority", "p", "reason")}
    if f["status"] == "not_estimable":
        return out | {"verdict": "insufficient_evidence", "reason": f["reason"]}
    if f["status"] == "separation":
        out["errors"].append("separação: coeficientes existem só pela penalidade")
    if f["epv"] < B["min_epv"]:
        out["errors"].append(f"eventos por parâmetro {f['epv']:.2f} < {B['min_epv']}")
    if len(groups) < CRITERIA["min_groups_for_cv"]:
        return out | {"verdict": "insufficient_evidence", "reason": "menos de 3 projetos: sem validação agrupada"}
    p_hat = np.full(len(y), np.nan)
    base_rate = np.full(len(y), np.nan)
    for g in groups:
        tr, te = pids != g, pids == g
        trg = [x for x in groups if x != g]
        ff = quality.fit_logistic(np.hstack([X_base[tr], blk(pids[tr], trg)]), y[tr], ridge=ridge)
        base_rate[te] = y[tr].mean()
        if ff["beta"] is None:
            p_hat[te] = y[tr].mean()
            out["warnings"].append(f"dobra {g}: modelo não estimável, previsão = taxa-base")
            continue
        Xte = np.hstack([X_base[te], np.zeros((int(te.sum()), len(trg) - 1))])
        p_hat[te] = quality.sigmoid(Xte @ ff["beta"])
    eps = 1e-12
    brier = float(np.mean((p_hat - y) ** 2))
    brier0 = float(np.mean((base_rate - y) ** 2))
    ll = float(-np.mean(y * np.log(p_hat + eps) + (1 - y) * np.log(1 - p_hat + eps)))
    citl = float(np.mean(p_hat) - np.mean(y))
    lg = np.log((p_hat + eps) / (1 - p_hat + eps))
    slope = None
    if np.std(lg) > 1e-9 and 0 < y.sum() < len(y):
        sf = quality.fit_logistic(np.column_stack([np.ones(len(y)), lg]), y, ridge=1e-6)
        slope = float(sf["beta"][1]) if sf["beta"] is not None and sf["status"] != "separation" else None
    out["cv_leave_one_project_out"] = {"brier": brier, "brier_base_rate": brier0, "brier_skill": (1 - brier / brier0) if brier0 > 0 else None,
                                       "log_loss": ll, "calibration_in_the_large": citl, "calibration_slope": slope,
                                       "held_out_block_effect": "nulo (média dos projetos de treino)"}
    out["analyzer"] = _analyzer_check(data_class, purpose, analyzer_report)
    out["limitations"].append(f"validação com {len(groups)} projetos; calibração com poucos eventos é instável")
    cv = out["cv_leave_one_project_out"]
    reasons = list(out["errors"])
    if cv["brier_skill"] is None or cv["brier_skill"] <= B["min_brier_skill"]:
        reasons.append("sem ganho sobre a taxa-base no projeto excluído")
    if abs(citl) > B["max_abs_citl"]:
        reasons.append(f"calibração-no-geral {citl:+.3f}")
    if slope is None or not (B["calib_slope_range"][0] <= slope <= B["calib_slope_range"][1]):
        reasons.append("inclinação de calibração fora da faixa ou não estimável")
    if out["analyzer"].get("required") and not out["analyzer"]["ok"]:
        reasons.append(out["analyzer"]["reason"])
    if purpose == "optimization" and not reasons:
        verdict, reason = "fit_for_optimization", "critérios PORTARIA-v1 atendidos"
    else:
        verdict, reason = ("fit_for_exploration" if reasons else f"fit_for_{purpose}"), ("; ".join(reasons) or "critérios atendidos")
    return out | {"verdict": verdict, "reason": reason}
