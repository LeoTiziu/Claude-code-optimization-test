"""Solução de referência PROTEGIDA do DataAnalyzer (não acessível ao agente)."""
from __future__ import annotations

import csv
import io
import math
from dataclasses import dataclass, field

TYPES = {"int", "float", "str"}


class DataError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code


@dataclass
class Table:
    columns: list[str]
    rows: list[dict] = field(default_factory=list)

    def values(self, column: str) -> list:
        if column not in self.columns:
            raise DataError("UNKNOWN_COLUMN", column)
        return [r[column] for r in self.rows]


def _parse(v: str, typ: str, col: str, line: int):
    s = v.strip()
    if s == "":
        return None
    if typ == "str":
        return s
    try:
        if typ == "int":
            return int(s)
        x = float(s)
    except ValueError:
        raise DataError("INVALID_VALUE", f"linha {line}, coluna {col}: {v!r}") from None
    if not math.isfinite(x):
        raise DataError("INVALID_VALUE", f"linha {line}, coluna {col}: {v!r}")
    return x


def load_csv(text: str, schema: dict[str, str]) -> Table:
    for t in schema.values():
        if t not in TYPES:
            raise DataError("INVALID_SCHEMA", t)
    reader = csv.reader(io.StringIO(text))
    try:
        header = [h.strip() for h in next(reader)]
    except StopIteration:
        raise DataError("EMPTY_INPUT") from None
    if len(set(header)) != len(header):
        raise DataError("DUPLICATE_COLUMN")
    missing = [c for c in schema if c not in header]
    if missing:
        raise DataError("MISSING_COLUMN", ",".join(missing))
    idx = {c: header.index(c) for c in schema}
    rows = []
    for line, rec in enumerate(reader, start=2):
        if not rec or all(x.strip() == "" for x in rec):
            continue
        if len(rec) != len(header):
            raise DataError("MALFORMED_ROW", f"linha {line}")
        rows.append({c: _parse(rec[i], schema[c], c, line) for c, i in idx.items()})
    return Table(list(schema), rows)


def missing_report(t: Table) -> dict[str, int]:
    return {c: sum(r[c] is None for r in t.rows) for c in t.columns}


def _present(t: Table, column: str) -> list[float]:
    return [v for v in t.values(column) if v is not None]


def _quantile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    pos = (len(s) - 1) * q
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def fill_missing(t: Table, strategy: dict[str, tuple]) -> Table:
    fills = {}
    for col, spec in strategy.items():
        kind = spec[0]
        vals = _present(t, col)
        if kind == "constant":
            fills[col] = spec[1]
        elif kind in ("mean", "median"):
            if not vals:
                raise DataError("NO_DATA", col)
            if any(isinstance(v, str) for v in vals):
                raise DataError("NOT_NUMERIC", col)
            fills[col] = sum(vals) / len(vals) if kind == "mean" else _quantile(vals, 0.5)
        else:
            raise DataError("INVALID_STRATEGY", kind)
    rows = [{c: (fills[c] if c in fills and r[c] is None else r[c]) for c in t.columns} for r in t.rows]
    return Table(list(t.columns), rows)


def drop_missing(t: Table, columns: list[str] | None = None) -> Table:
    cols = t.columns if columns is None else columns
    for c in cols:
        if c not in t.columns:
            raise DataError("UNKNOWN_COLUMN", c)
    return Table(list(t.columns), [dict(r) for r in t.rows if all(r[c] is not None for c in cols)])


def clean(t: Table) -> Table:
    """Normaliza espaços internos de strings e remove linhas duplicadas exatas (mantém a primeira)."""
    seen, rows = set(), []
    for r in t.rows:
        n = {c: (" ".join(v.split()) if isinstance(v, str) else v) for c, v in r.items()}
        key = tuple(n[c] for c in t.columns)
        if key in seen:
            continue
        seen.add(key)
        rows.append(n)
    return Table(list(t.columns), rows)


def describe(t: Table, column: str) -> dict:
    vals = _present(t, column)
    if any(isinstance(v, str) for v in vals):
        raise DataError("NOT_NUMERIC", column)
    n = len(vals)
    out = {"count": n, "missing": len(t.rows) - n}
    if n == 0:
        return out | {k: None for k in ("mean", "std", "min", "q1", "median", "q3", "max")}
    mean = sum(vals) / n
    std = math.sqrt(sum((v - mean) ** 2 for v in vals) / (n - 1)) if n > 1 else None
    return out | {"mean": mean, "std": std, "min": min(vals), "q1": _quantile(vals, 0.25),
                  "median": _quantile(vals, 0.5), "q3": _quantile(vals, 0.75), "max": max(vals)}


def outliers_iqr(t: Table, column: str, k: float = 1.5) -> list[int]:
    d = describe(t, column)
    if d["count"] < 4:
        return []
    iqr = d["q3"] - d["q1"]
    lo, hi = d["q1"] - k * iqr, d["q3"] + k * iqr
    return [i for i, r in enumerate(t.rows) if r[column] is not None and (r[column] < lo or r[column] > hi)]


def group_by(t: Table, key: str, column: str, agg: str) -> dict:
    if agg not in {"sum", "mean", "count", "min", "max"}:
        raise DataError("INVALID_AGG", agg)
    for c in (key, column):
        if c not in t.columns:
            raise DataError("UNKNOWN_COLUMN", c)
    groups: dict = {}
    for r in t.rows:
        if r[key] is None:
            continue
        groups.setdefault(r[key], [])
        if r[column] is not None:
            groups[r[key]].append(r[column])
    out = {}
    for g in sorted(groups):
        vs = groups[g]
        if agg == "count":
            out[g] = len(vs)
        elif not vs:
            out[g] = None
        elif agg == "sum":
            out[g] = sum(vs)
        elif agg == "mean":
            out[g] = sum(vs) / len(vs)
        else:
            out[g] = min(vs) if agg == "min" else max(vs)
    return out


def to_csv(t: Table) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(t.columns)
    for r in t.rows:
        w.writerow(["" if r[c] is None else r[c] for c in t.columns])
    return buf.getvalue()


def summary_csv(t: Table, columns: list[str]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    stats = ["count", "missing", "mean", "std", "min", "q1", "median", "q3", "max"]
    w.writerow(["column", *stats])
    for c in columns:
        d = describe(t, c)
        w.writerow([c, *["" if d[s] is None else (round(d[s], 6) if isinstance(d[s], float) else d[s]) for s in stats]])
    return buf.getvalue()
