"""Solução de referência PROTEGIDA do P08 LogAnalyzer (domínio; molde de CLI comum)."""
import calendar
import datetime as dt
import json
import re

from .errors import AppError

TS = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})Z$")
LEVELS = ["DEBUG", "INFO", "WARN", "ERROR"]


def bad(m=""):
    return AppError("ENTRADA_INVALIDA", m)


def isint(v):
    return isinstance(v, int) and not isinstance(v, bool)


def epoch(ts):
    """Segundos desde epoch para 'YYYY-MM-DDTHH:MM:SSZ' estrito; None se inválido."""
    if not isinstance(ts, str):
        return None
    m = TS.match(ts)
    if not m:
        return None
    y, mo, d, h, mi, s = map(int, m.groups())
    try:
        t = dt.datetime(y, mo, d, h, mi, s)
    except ValueError:
        return None
    return calendar.timegm(t.timetuple()) if y >= 1970 else None


def fmt(sec):
    return dt.datetime.fromtimestamp(sec, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(text):
    """Devolve (registros, erros[{linha,motivo}])."""
    recs, errs = [], []
    for n, line in enumerate(text.split("\n"), 1):
        if line.strip() == "":
            continue
        try:
            o = json.loads(line)
        except ValueError:
            errs.append({"linha": n, "motivo": "JSON inválido"})
            continue
        if not isinstance(o, dict):
            errs.append({"linha": n, "motivo": "não é objeto"})
        elif epoch(o.get("timestamp")) is None:
            errs.append({"linha": n, "motivo": "timestamp"})
        elif o.get("level") not in LEVELS:
            errs.append({"linha": n, "motivo": "level"})
        elif not isinstance(o.get("source"), str) or not o["source"].strip():
            errs.append({"linha": n, "motivo": "source"})
        elif not isinstance(o.get("message"), str) or not o["message"].strip():
            errs.append({"linha": n, "motivo": "message"})
        else:
            recs.append({"timestamp": o["timestamp"], "level": o["level"], "source": o["source"], "message": o["message"]})
    return recs, errs


def initial_state():
    return {"conjuntos": {}}


def conj(state, a):
    i = a.get("id")
    if not isinstance(i, str) or not i:
        raise bad("id")
    if i not in state["conjuntos"]:
        raise AppError("NAO_ENCONTRADO", i)
    return state["conjuntos"][i]


def rec(i, r):
    return {"indice": i, **r}


def importar(state, a):
    i = a.get("id")
    if not isinstance(i, str) or not i or not isinstance(a.get("jsonl"), str):
        raise bad()
    if i in state["conjuntos"]:
        raise AppError("DUPLICADO", i)
    recs, errs = parse(a["jsonl"])
    if errs:
        raise bad("registros inválidos: linha %d" % errs[0]["linha"])
    state["conjuntos"][i] = recs
    return {"id": i, "registros": len(recs)}


def validar(state, a):
    if not isinstance(a.get("jsonl"), str):
        raise bad("jsonl")
    _, errs = parse(a["jsonl"])
    return {"valido": not errs, "erros": errs}


def filtrar(state, a):
    rs = conj(state, a)
    lv, src, de, ate, tx = (a.get(k) for k in ("level", "source", "de", "ate", "texto"))
    if lv is not None and lv not in LEVELS:
        raise bad("level")
    if src is not None and not isinstance(src, str):
        raise bad("source")
    if tx is not None and not isinstance(tx, str):
        raise bad("texto")
    de_s = epoch(de) if de is not None else None
    ate_s = epoch(ate) if ate is not None else None
    if (de is not None and de_s is None) or (ate is not None and ate_s is None):
        raise bad("intervalo")
    out = []
    for i, r in enumerate(rs):
        t = epoch(r["timestamp"])
        if (lv is None or r["level"] == lv) and (src is None or r["source"] == src) and (de_s is None or t >= de_s) \
                and (ate_s is None or t < ate_s) and (tx is None or tx.lower() in r["message"].lower()):
            out.append(rec(i, r))
    return out


def agrupar(state, a):
    rs = conj(state, a)
    por = a.get("por")
    if por not in ("level", "source"):
        raise bad("por")
    c = {}
    for r in rs:
        c[r[por]] = c.get(r[por], 0) + 1
    return [{"chave": k, "contagem": c[k]} for k in sorted(c)]


def erros(state, a):
    rs = [rec(i, r) for i, r in enumerate(conj(state, a)) if r["level"] == "ERROR"]
    return {"total": len(rs), "registros": rs}


def padroes(state, a):
    rs = conj(state, a)
    tx = a.get("texto")
    if not isinstance(tx, str) or tx == "":
        raise bad("texto")
    c = {}
    for r in rs:
        if tx.lower() in r["message"].lower():
            c[r["source"]] = c.get(r["source"], 0) + 1
    return {"total": sum(c.values()), "porSource": [{"source": k, "contagem": c[k]} for k in sorted(c)]}


def anomalias(state, a):
    rs = conj(state, a)
    w, lim = a.get("janelaMinutos"), a.get("limiar")
    if not isint(w) or w <= 0 or not isint(lim) or lim <= 0:
        raise bad("parâmetros")
    c = {}
    for r in rs:
        if r["level"] == "ERROR":
            start = (epoch(r["timestamp"]) // 60 // w) * w
            c[(start, r["source"])] = c.get((start, r["source"]), 0) + 1
    return [{"source": s, "inicio": fmt(st * 60), "fim": fmt((st + w) * 60), "contagem": n} for (st, s), n in sorted(c.items()) if n >= lim]


def relatorio(state, a):
    rs = conj(state, a)
    nivel = {k: 0 for k in LEVELS}
    src = {}
    for r in rs:
        nivel[r["level"]] += 1
        src[r["source"]] = src.get(r["source"], 0) + 1
    ts = sorted(epoch(r["timestamp"]) for r in rs)
    return {"total": len(rs), "porNivel": nivel, "porSource": [{"source": k, "contagem": src[k]} for k in sorted(src)],
            "primeiro": fmt(ts[0]) if ts else None, "ultimo": fmt(ts[-1]) if ts else None}


def exportar(state, a):
    rs = conj(state, a)
    return {"jsonl": "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rs)}


handlers = {
    "logs.importar": importar, "logs.validar": validar, "logs.filtrar": filtrar, "logs.agrupar": agrupar, "logs.erros": erros,
    "logs.padroes": padroes, "logs.anomalias": anomalias, "logs.relatorio": relatorio, "logs.exportar": exportar,
}
