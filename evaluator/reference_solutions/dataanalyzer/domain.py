"""Solução de referência PROTEGIDA do P03 DataAnalyzer (domínio; molde de CLI comum)."""
import csv
import io
import math
import re

from .errors import AppError

NUM = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")


def bad(m=""):
    return AppError("ENTRADA_INVALIDA", m)


def initial_state():
    return {"datasets": {}}


def _ds(state, a):
    i = a.get("id")
    if not isinstance(i, str) or not i:
        raise bad("id")
    if i not in state["datasets"]:
        raise AppError("NAO_ENCONTRADO", i)
    return state["datasets"][i]


def _col(ds, name):
    if not isinstance(name, str) or name not in ds["colunas"]:
        raise bad("coluna inexistente")
    return ds["colunas"].index(name)


def _num(v):
    if v is None:
        return None
    s = v.strip()
    if not NUM.match(s):
        raise bad("valor não numérico: %r" % v)
    x = float(s)
    if not math.isfinite(x):
        raise bad("valor não finito")
    return x


def _values(ds, j):
    return [_num(r[j]) for r in ds["linhas"]]


def _stats(xs):
    n = len(xs)
    if n == 0:
        return {"n": 0, "media": None, "mediana": None, "min": None, "max": None, "desvioPadraoAmostral": None}
    mean = math.fsum(xs) / n
    s = sorted(xs)
    med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    sd = math.sqrt(math.fsum((x - mean) ** 2 for x in xs) / (n - 1)) if n > 1 else None
    return {"n": n, "media": mean, "mediana": med, "min": s[0], "max": s[-1], "desvioPadraoAmostral": sd}


def importar(state, a):
    i = a.get("id")
    if not isinstance(i, str) or not i or not isinstance(a.get("csv"), str):
        raise bad()
    if i in state["datasets"]:
        raise AppError("DUPLICADO", i)
    rows = [r for r in csv.reader(io.StringIO(a["csv"], newline="")) if r]
    if not rows:
        raise bad("sem cabeçalho")
    head = rows[0]
    if any(h == "" for h in head) or len(set(head)) != len(head):
        raise bad("cabeçalho vazio ou duplicado")
    linhas = []
    for r in rows[1:]:
        if len(r) != len(head):
            raise bad("largura da linha")
        linhas.append([None if c.strip() == "" or c.strip().lower() == "na" else c for c in r])
    state["datasets"][i] = {"colunas": head, "linhas": linhas}
    return {"id": i, "colunas": list(head), "linhas": len(linhas)}


def validar(state, a):
    ds = _ds(state, a)
    cols = a.get("colunas")
    if not isinstance(cols, list) or not all(isinstance(c, str) for c in cols):
        raise bad("colunas")
    miss = [c for c in cols if c not in ds["colunas"]]
    return {"valido": not miss, "colunasAusentes": miss}


def ausentes(state, a):
    ds = _ds(state, a)
    return [{"coluna": c, "ausentes": sum(r[j] is None for r in ds["linhas"])} for j, c in enumerate(ds["colunas"])]


def limpar(state, a):
    ds = _ds(state, a)
    cols, modo = a.get("colunas"), a.get("modo")
    if modo not in ("remover", "media") or not isinstance(cols, list) or not cols:
        raise bad("modo/colunas")
    idx = [_col(ds, c) for c in cols]
    if modo == "remover":
        keep = [r for r in ds["linhas"] if all(r[j] is not None for j in idx)]
        removidas = len(ds["linhas"]) - len(keep)
        ds["linhas"] = keep
        return {"linhas": len(keep), "removidas": removidas, "preenchidas": 0}
    means = {}
    for j in idx:
        xs = [x for x in _values(ds, j) if x is not None]
        if not xs:
            raise bad("coluna sem valores para média")
        means[j] = math.fsum(xs) / len(xs)
    n = 0
    for r in ds["linhas"]:
        for j in idx:
            if r[j] is None:
                r[j] = repr(means[j])
                n += 1
    return {"linhas": len(ds["linhas"]), "removidas": 0, "preenchidas": n}


def estatisticas(state, a):
    ds = _ds(state, a)
    xs = [x for x in _values(ds, _col(ds, a.get("coluna"))) if x is not None]
    return _stats(xs)


def extremos(state, a):
    ds = _ds(state, a)
    j = _col(ds, a.get("coluna"))
    lim = a.get("limiar")
    if isinstance(lim, bool) or not isinstance(lim, (int, float)) or not math.isfinite(lim) or lim <= 0:
        raise bad("limiar")
    vals = _values(ds, j)
    xs = [x for x in vals if x is not None]
    st = _stats(xs)
    if st["n"] < 2 or not st["desvioPadraoAmostral"]:
        return []
    return [i for i, x in enumerate(vals) if x is not None and abs((x - st["media"]) / st["desvioPadraoAmostral"]) > lim]


def agrupar(state, a):
    ds = _ds(state, a)
    k, j = _col(ds, a.get("chave")), _col(ds, a.get("coluna"))
    vals = _values(ds, j)
    groups = {}
    for r, v in zip(ds["linhas"], vals):
        groups.setdefault(r[k], [])
        if v is not None:
            groups[r[k]].append(v)
    keys = sorted(g for g in groups if g is not None) + ([None] if None in groups else [])
    out = []
    for g in keys:
        xs = groups[g]
        out.append({"chave": g, "n": len(xs), "media": (math.fsum(xs) / len(xs)) if xs else None, "soma": math.fsum(xs)})
    return out


def exportar(state, a):
    ds = _ds(state, a)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(ds["colunas"])
    for r in ds["linhas"]:
        w.writerow(["" if c is None else c for c in r])
    return {"csv": buf.getvalue()}


handlers = {
    "dados.importar": importar, "dados.validar": validar, "dados.ausentes": ausentes, "dados.limpar": limpar,
    "dados.estatisticas": estatisticas, "dados.extremos": extremos, "dados.agrupar": agrupar, "dados.exportar": exportar,
}
