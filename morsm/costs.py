"""Indicadores de consumo paralelos a Y1 (protocolo v1.1, seção 4; D27).

Y1 (tokens processados, com cache) continua a métrica primária histórica e não é renomeada. Aqui se acrescentam:
componentes separados, tokens sem leitura de cache, custo equivalente de API (hipotético, preço de lista congelado em
config/pricing) e tokens equivalentes de entrada. Nada aqui mede o uso da assinatura (L03): `plan_usage_observed` é
sempre None até existir uma fonte verificável.

Custo por requisição e categoria em USD antes de agregar; tokens equivalentes = custo / preço de entrada de referência.
Componente ausente => resultado None (dado ausente não é zero).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
PRICES = ROOT / "config" / "pricing" / "anthropic_api_2026-12-15.json"
COMPONENTS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
SYNTHETIC_MODELS = ("<synthetic>",)   # mensagens locais do cliente, sem requisição à API (uso nulo)
TTLS = ("5m", "1h")


def load_prices(path: Path = PRICES) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def request_cost_usd(ev: dict, prices: dict, ttl: str) -> float | None:
    """Custo de lista de uma requisição única. None se faltar componente ou o modelo não estiver na tabela."""
    if ttl not in TTLS:
        raise ValueError(ttl)
    vals = [ev.get(k) for k in COMPONENTS]
    if any(v is None for v in vals):
        return None
    if ev.get("model") in SYNTHETIC_MODELS:
        return 0.0 if sum(vals) == 0 else None
    p = prices["models"].get(ev.get("model"))
    if p is None:
        return None
    t_in, t_cc, t_cr, t_out = vals
    return (t_in * p["input"] + t_cc * p[f"cache_write_{ttl}"] + t_cr * p["cache_read"] + t_out * p["output"]) / 1e6


def _sum(events, key):
    vals = [e.get(key) for e in events]
    return None if any(v is None for v in vals) else int(sum(vals))


def run_metrics(events: Iterable[dict], tasks_correct: int | None = None, prices: dict | None = None,
                ref_model: str = "claude-sonnet-5-5") -> dict:
    """Indicadores de um ensaio a partir dos eventos únicos por requisição (telemetry.jsonl)."""
    events = list(events)
    prices = prices or load_prices()
    real = [e for e in events if e.get("model") not in SYNTHETIC_MODELS]
    comp = {k: _sum(events, k) for k in COMPONENTS}
    complete = all(v is not None for v in comp.values())
    y1 = sum(comp.values()) if complete else None
    out = {
        "tokens_processed": y1,
        "tokens_without_cache_read": (comp["input_tokens"] + comp["cache_creation_input_tokens"] + comp["output_tokens"]) if complete else None,
        "tokens_input": comp["input_tokens"], "tokens_cache_create": comp["cache_creation_input_tokens"],
        "tokens_cache_read": comp["cache_read_input_tokens"], "tokens_output": comp["output_tokens"],
        "requests_unique": len(real), "synthetic_events": len(events) - len(real),
        "sidechain_requests": sum(bool(e.get("sidechain")) for e in real),
        "models": sorted({e.get("model") for e in real if e.get("model")}),
        "plan_usage_observed": None,
        "final_response_tokens": None,
        "missing": {"plan_usage_observed": "assinatura Pro sem métrica de uso verificável por ensaio (L03)",
                    "final_response_tokens": "resposta final visível não extraída do transcript nesta versão"},
    }
    out["tokens_per_request"] = (y1 / len(real)) if (y1 is not None and real) else None
    out["tasks_correct"] = tasks_correct
    out["tokens_per_correct_task"] = (y1 / tasks_correct) if (y1 is not None and tasks_correct) else None
    if y1 is not None and tasks_correct == 0:
        out["missing"]["tokens_per_correct_task"] = "indefinido: nenhuma tarefa correta (denominador zero)"
    p_ref = prices["models"][ref_model]["input"]
    for ttl in TTLS:
        costs = [request_cost_usd(e, prices, ttl) for e in events]
        usd = None if any(c is None for c in costs) else float(sum(costs))
        out[f"api_cost_equivalent_usd_{ttl}"] = usd
        out[f"tokens_equivalent_input_{ttl}"] = None if usd is None else usd / p_ref * 1e6
    out["pricing"] = {"table": str(PRICES.relative_to(ROOT)), "accessed": prices["accessed"], "url": prices["source_url"],
                      "reference_input_model": ref_model, "kind": "custo hipotético de API; não é faturamento da assinatura"}
    return out


def efficiency(tokens: list[int | None], correct: list[int | None]) -> dict:
    """eta = 1e6 * sum(N_corretas) / sum(T); CTC = sum(T) / sum(N_corretas). Ensaios com dado ausente não são imputados:
    se algum T ou N faltar, o agregado é None e o motivo é registrado."""
    if any(t is None for t in tokens) or any(c is None for c in correct):
        return {"eta_per_million": None, "ctc": None, "reason": "dado ausente em pelo menos um ensaio (não imputado como zero)"}
    T, N = sum(tokens), sum(correct)
    return {"eta_per_million": (1e6 * N / T) if T > 0 else None,
            "ctc": (T / N) if N > 0 else None,
            "reason": None if (T > 0 and N > 0) else "denominador zero: razão indefinida",
            "tokens": T, "tasks_correct": N}
