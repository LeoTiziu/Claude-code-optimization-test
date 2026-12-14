"""Indicadores de eficiência (seção 13) e análise econômica (seção 43).

Razão com denominador zero ou ausente devolve Ratio(value=None, reason=...),
nunca 0 nem infinito artificial. Dados ausentes nunca viram zero.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Ratio:
    value: float | None
    reason: str = ""

    def __float__(self):
        return float("nan") if self.value is None else self.value


def _missing(*vals) -> bool:
    return any(v is None or (isinstance(v, float) and np.isnan(v)) for v in vals)


def _div(num, den, what: str) -> Ratio:
    if _missing(num, den):
        return Ratio(None, f"{what}: dado ausente")
    if den == 0:
        return Ratio(None, f"{what}: denominador zero")
    return Ratio(float(num) / float(den))


def eta(correct_tasks, total_tokens) -> Ratio:
    """ETA = tarefas corretas / tokens totais x 1e6."""
    r = _div(correct_tasks, total_tokens, "ETA")
    return r if r.value is None else Ratio(r.value * 1e6)


def ctc(total_tokens, correct_tasks) -> Ratio:
    """CTC = tokens totais (inclui tarefas que falharam) / tarefas corretas."""
    return _div(total_tokens, correct_tasks, "CTC")


def economy_pct(t_opt, t_base) -> Ratio:
    r = _div(t_opt, t_base, "EC")
    return r if r.value is None else Ratio((1 - r.value) * 100)


def variance_reduction_pct(var_opt, var_base) -> Ratio:
    r = _div(var_opt, var_base, "RV")
    return r if r.value is None else Ratio((1 - r.value) * 100)


def productivity_gain_pct(eta_opt, eta_base) -> Ratio:
    r = _div(eta_opt, eta_base, "GP")
    return r if r.value is None else Ratio((r.value - 1) * 100)


def retention_pct(preserved, evaluated) -> Ratio:
    r = _div(preserved, evaluated, "TRI")
    return r if r.value is None else Ratio(r.value * 100)


def net_economy(baseline_total, optimized_components: dict[str, float | None]) -> Ratio:
    """EL = consumo baseline - consumo completo do sistema otimizado.

    optimized_components deve listar componentes DISJUNTOS (execução, compactação
    quando não incluída no total da sessão, recuperação, skill, middleware...).
    Componente None torna o resultado ausente: não se completa com zero.
    """
    if _missing(baseline_total, *optimized_components.values()):
        miss = [k for k, v in optimized_components.items() if _missing(v)]
        return Ratio(None, f"EL: componente ausente {miss}")
    return Ratio(float(baseline_total) - float(sum(optimized_components.values())))


def break_even(investment, saving_per_task) -> Ratio:
    """N* = T_investimento / E, só para E > 0."""
    if _missing(investment, saving_per_task):
        return Ratio(None, "N*: dado ausente")
    if saving_per_task <= 0:
        return Ratio(None, "N*: sem economia positiva por tarefa; ponto de equilíbrio inexistente")
    return Ratio(float(investment) / float(saving_per_task))


def quality_score(weights: dict[str, float], satisfaction: dict[str, float | None]) -> Ratio:
    """Q = 100 sum(w_j S_j)/sum(w_j). S_j em [0,1] por requisito (testes agrupados por requisito).
    Requisito com S_j None (não executado) torna Q ausente: não executado != reprovado."""
    miss = [k for k in weights if satisfaction.get(k) is None]
    if miss:
        return Ratio(None, f"Q: requisitos sem avaliação {miss}")
    W = sum(weights.values())
    if W == 0:
        return Ratio(None, "Q: pesos somam zero")
    return Ratio(100 * sum(weights[k] * float(satisfaction[k]) for k in weights) / W)
