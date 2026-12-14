"""Monitor de compactação (seção 16 do prompt mestre): consolida fontes, aderência ao tratamento e economia líquida.

Regras: o tratamento ATRIBUÍDO é separado da compactação que OCORREU; sem ocorrência não se alega efeito;
economia só é de ponta a ponta quando o limite de contabilização é o consumo completo (não o marginal).
"""
from __future__ import annotations

from . import indicators

NATIVE_MIN_WINDOW = 100_000   # --autocompact aceita 'auto' ou >= 100k (help 2.1.332, L02)


def consolidate(hook_events: list[dict], otel: list[dict] | None = None) -> list[dict]:
    """Pareia PreCompact/PostCompact do hook por ordem; anexa pre/post tokens do evento OTel quando disponível.
    Eventos de fontes diferentes descrevem a mesma compactação: não são somados."""
    pre = [h for h in hook_events if h.get("event") == "PreCompact"]
    post = [h for h in hook_events if h.get("event") == "PostCompact"]
    out = []
    for i, p in enumerate(pre):
        q = post[i] if i < len(post) else None
        o = (otel or [])[i] if otel and i < len(otel) else None
        out.append({"seq": i, "trigger": p.get("trigger"), "completed": q is not None,
                    "summary_chars": q.get("summary_chars") if q else None, "ts_pre": p.get("ts"), "ts_post": q.get("ts") if q else None,
                    "pre_tokens": o.get("pre_tokens") if o else None, "post_tokens": o.get("post_tokens") if o else None,
                    "sources": ["hook"] + (["otel"] if o else [])})
    return out


def adherence(assigned: str, events: list[dict], context_tokens_est: int | None, autocompact_window: int | None = None) -> dict:
    """Compara política atribuída e ocorrência. 'reason' explica a não ocorrência quando houver."""
    occurred = any(e["completed"] for e in events)
    reason = None
    if not occurred:
        window = autocompact_window or NATIVE_MIN_WINDOW
        if context_tokens_est is None:
            reason = "contexto efetivo desconhecido (sem telemetria)"
        elif context_tokens_est < window:
            reason = f"contexto estimado ({context_tokens_est}) abaixo da janela de autocompactação ({window}); efeito de C1 não demonstrado"
        else:
            reason = "compactação não observada apesar de contexto acima da janela; verificar hooks"
    expected = assigned in ("default", "early_structured")
    return {"assigned": assigned, "occurred": occurred, "count": sum(e["completed"] for e in events),
            "adherent": (occurred or assigned in ("none", "external_summary")) if expected or assigned == "none" else None,
            "reason_if_not": reason, "effect_demonstrable": occurred}


def compaction_economy(baseline_total: float | None, optimized_components: dict[str, float | None], boundary: str) -> dict:
    """EL = consumo baseline − consumo completo otimizado. boundary: 'end_to_end' | 'marginal'.
    Com limite marginal o resultado não autoriza alegação de economia de ponta a ponta (seção 16)."""
    el = indicators.net_economy(baseline_total, optimized_components)
    return {"boundary": boundary, "net_economy": el.value, "reason": el.reason,
            "end_to_end_claim_allowed": boundary == "end_to_end" and el.value is not None}
