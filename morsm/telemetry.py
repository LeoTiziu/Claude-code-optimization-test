"""Coleta e reconciliação de tokens (seção 15).

Fontes (nunca somadas entre si; só reconciliadas):
  transcript  JSONL de sessão do Claude Code. Cada resposta da API aparece em
              várias linhas (uma por bloco de conteúdo) com o MESMO `usage`;
              deduplicamos por requestId (fallback message.id). Campos
              observados localmente em 2026-12-14 (CLI 2.1.332):
              input_tokens, cache_creation_input_tokens,
              cache_read_input_tokens, output_tokens.
  otel        eventos OTLP/HTTP JSON (claude_code.api_request,
              claude_code.compaction), documentados em
              code.claude.com/docs/en/monitoring-usage. O nome do atributo que
              carrega o nome do evento não está na documentação lida e será
              confirmado no piloto; o parser aceita 'event.name' ou o corpo.
  hooks       JSONL escrito por telemetry/hooks/morsm_hook.py.

Definição formal da métrica primária (provisória, congelar antes da campanha):
  Y1 = soma, sobre requisições únicas da API do ensaio (inclui subagentes),
       de input + cache_creation_input + cache_read_input + output tokens.
Métricas secundárias: Y1_uncached = input + cache_creation + output;
  Y1_output = output; custo equivalente calculado à parte (assinatura Pro não
  é cobrada por token; ver limitations_register.md L03).
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

USAGE_FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


@dataclass(frozen=True)
class RequestEvent:
    source: str
    request_id: str
    session_id: str | None
    model: str | None
    timestamp: str | None
    sidechain: bool
    input_tokens: int | None
    cache_creation_input_tokens: int | None
    cache_read_input_tokens: int | None
    output_tokens: int | None

    @property
    def total(self) -> int | None:
        vals = [self.input_tokens, self.cache_creation_input_tokens, self.cache_read_input_tokens, self.output_tokens]
        return None if any(v is None for v in vals) else sum(vals)


class TelemetryError(RuntimeError):
    pass


def parse_transcript(path: Path) -> tuple[list[RequestEvent], dict]:
    """Lê um transcript e devolve eventos únicos por requisição + relatório de qualidade."""
    seen: dict[str, RequestEvent] = {}
    report = {"lines": 0, "bad_json": 0, "assistant_lines": 0, "duplicates": 0, "conflicting_duplicates": 0,
              "missing_usage": 0}
    with open(path, encoding="utf-8") as f:
        for line in f:
            report["lines"] += 1
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                report["bad_json"] += 1
                continue
            if d.get("type") != "assistant":
                continue
            report["assistant_lines"] += 1
            m = d.get("message") or {}
            u = m.get("usage")
            if not isinstance(u, dict):
                report["missing_usage"] += 1
                continue
            rid = d.get("requestId") or m.get("id")
            if rid is None:
                report["missing_usage"] += 1
                continue
            ev = RequestEvent("transcript", rid, d.get("sessionId"), m.get("model"), d.get("timestamp"),
                              bool(d.get("isSidechain")), *[_int(u.get(k)) for k in USAGE_FIELDS])
            if rid in seen:
                report["duplicates"] += 1
                if _usage(seen[rid]) != _usage(ev):
                    report["conflicting_duplicates"] += 1
                    # mantém o maior output (mensagem final do streaming), registra conflito
                    if (ev.output_tokens or 0) > (seen[rid].output_tokens or 0):
                        seen[rid] = ev
                continue
            seen[rid] = ev
    return list(seen.values()), report


def _int(v):
    return int(v) if isinstance(v, (int, float)) else None


def _usage(e: RequestEvent):
    return tuple(getattr(e, k) for k in USAGE_FIELDS)


def aggregate(events: Iterable[RequestEvent]) -> dict:
    events = list(events)
    out = {"n_requests": len(events), "complete": True}
    for k in USAGE_FIELDS:
        vals = [getattr(e, k) for e in events]
        if any(v is None for v in vals):
            out["complete"] = False
            out[k] = None
        else:
            out[k] = sum(vals)
    if out["complete"]:
        out["Y1_total"] = sum(out[k] for k in USAGE_FIELDS)
        out["Y1_uncached"] = out["input_tokens"] + out["cache_creation_input_tokens"] + out["output_tokens"]
    else:
        out["Y1_total"] = out["Y1_uncached"] = None
    out["sidechain_requests"] = sum(e.sidechain for e in events)
    out["models"] = sorted({e.model for e in events if e.model})
    return out


# ---------------- OTLP / HTTP JSON ----------------
def _attr_value(v: dict):
    for k in ("stringValue", "intValue", "doubleValue", "boolValue"):
        if k in v:
            return int(v[k]) if k == "intValue" else v[k]
    return None


def parse_otlp_logs(payload: dict) -> list[dict]:
    """Achata resourceLogs -> scopeLogs -> logRecords (formato OTLP/JSON padrão)."""
    out = []
    for rl in payload.get("resourceLogs", []):
        res = {a["key"]: _attr_value(a["value"]) for a in rl.get("resource", {}).get("attributes", [])}
        for sl in rl.get("scopeLogs", []):
            for rec in sl.get("logRecords", []):
                attrs = {a["key"]: _attr_value(a["value"]) for a in rec.get("attributes", [])}
                body = rec.get("body", {})
                name = attrs.get("event.name") or (_attr_value(body) if isinstance(body, dict) else None)
                if isinstance(name, str) and not name.startswith("claude_code."):
                    name = "claude_code." + name
                out.append({"event": name, "attrs": attrs, "resource": res,
                            "time_unix_nano": rec.get("timeUnixNano")})
    return out


def otel_request_events(records: list[dict]) -> list[RequestEvent]:
    seen = {}
    for r in records:
        if r["event"] != "claude_code.api_request":
            continue
        a = r["attrs"]
        rid = a.get("request_id") or a.get("client_request_id")
        if rid is None or rid in seen:
            continue
        seen[rid] = RequestEvent("otel", rid, a.get("session.id"), a.get("model"), str(r.get("time_unix_nano")),
                                 False, _int(_num(a.get("input_tokens"))), _int(_num(a.get("cache_creation_tokens"))),
                                 _int(_num(a.get("cache_read_tokens"))), _int(_num(a.get("output_tokens"))))
    return list(seen.values())


def otel_compactions(records: list[dict]) -> list[dict]:
    return [{"trigger": r["attrs"].get("trigger"), "success": r["attrs"].get("success"),
             "pre_tokens": _num(r["attrs"].get("pre_tokens")), "post_tokens": _num(r["attrs"].get("post_tokens")),
             "duration_ms": _num(r["attrs"].get("duration_ms"))}
            for r in records if r["event"] == "claude_code.compaction"]


def _num(v):
    if isinstance(v, str):
        try:
            return float(v) if "." in v else int(v)
        except ValueError:
            return None
    return v


def reconcile(a: dict, b: dict, rel_tol: float = 0.01) -> dict:
    """Compara agregados de duas fontes campo a campo; não soma."""
    rows = {}
    ok = True
    for k in USAGE_FIELDS + ("n_requests",):
        va, vb = a.get(k), b.get(k)
        if va is None or vb is None:
            rows[k] = {"a": va, "b": vb, "status": "missing"}
            ok = False
            continue
        diff = abs(va - vb) / max(1, max(va, vb))
        st = "match" if diff <= rel_tol else "mismatch"
        ok &= st == "match"
        rows[k] = {"a": va, "b": vb, "rel_diff": diff, "status": st}
    return {"ok": ok, "fields": rows}


def to_rows(events: Iterable[RequestEvent]) -> list[dict]:
    return [asdict(e) | {"total": e.total} for e in events]
