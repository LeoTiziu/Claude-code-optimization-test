"""Especificação de modelos polinomiais por termos e construção da matriz de regressão.

Um termo é uma tupla ordenada de nomes de variáveis:
    ()            intercepto
    ("x1",)       efeito linear
    ("x1", "x1")  quadrático
    ("x1", "z2")  interação
As variáveis entram codificadas (tipicamente em [-1, 1]); a codificação é
responsabilidade de quem chama (ver morsm.design.code / decode).
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, Mapping, Sequence

import numpy as np

Term = tuple[str, ...]


def term_name(t: Term) -> str:
    if not t:
        return "Intercept"
    if len(t) == 2 and t[0] == t[1]:
        return f"{t[0]}^2"
    return ":".join(t)


def canonical(t: Iterable[str]) -> Term:
    return tuple(sorted(t))


@dataclass(frozen=True)
class ModelSpec:
    terms: tuple[Term, ...]

    def __post_init__(self) -> None:
        seen = set()
        for t in self.terms:
            if t in seen:
                raise ValueError(f"termo duplicado: {term_name(t)}")
            seen.add(t)

    @property
    def names(self) -> list[str]:
        return [term_name(t) for t in self.terms]

    @property
    def p(self) -> int:
        return len(self.terms)

    def variables(self) -> list[str]:
        return sorted({v for t in self.terms for v in t})

    def is_hierarchical(self) -> bool:
        """Hierarquia fraca: todo fator de um termo de ordem 2 aparece como linear."""
        present = set(self.terms)
        for t in self.terms:
            if len(t) >= 2:
                for v in set(t):
                    if (v,) not in present:
                        return False
        return () in present

    def matrix(self, data: Mapping[str, Sequence[float]] | "np.ndarray", columns: Sequence[str] | None = None) -> np.ndarray:
        cols = _as_columns(data, columns)
        n = len(next(iter(cols.values()))) if cols else 0
        out = np.empty((n, self.p))
        for j, t in enumerate(self.terms):
            v = np.ones(n)
            for name in t:
                if name not in cols:
                    raise KeyError(f"variável ausente nos dados: {name}")
                v = v * cols[name]
            out[:, j] = v
        return out


def _as_columns(data, columns) -> dict[str, np.ndarray]:
    if hasattr(data, "columns") and hasattr(data, "to_numpy"):  # DataFrame
        return {c: data[c].to_numpy(dtype=float) for c in data.columns}
    if isinstance(data, np.ndarray):
        if columns is None:
            raise ValueError("columns é obrigatório para ndarray")
        arr = np.atleast_2d(data)
        return {c: arr[:, i].astype(float) for i, c in enumerate(columns)}
    return {k: np.asarray(v, dtype=float) for k, v in data.items()}


def quadratic_terms(xs: Sequence[str]) -> list[Term]:
    t: list[Term] = [(x,) for x in xs]
    t += [(x, x) for x in xs]
    t += [canonical(p) for p in combinations(xs, 2)]
    return t


def conventional_rsm(xs: Sequence[str]) -> ModelSpec:
    """Y(X) = b0 + b'X + X'BX."""
    return ModelSpec(tuple([()] + quadratic_terms(xs)))


def combined_array(xs: Sequence[str], zs: Sequence[str], c: str | None = None,
                   z_quadratic: bool = False, extra: Sequence[Term] = ()) -> ModelSpec:
    """Y(X,Z,c) = b0 + b'X + X'BX + g'Z + X'DZ [+ tau c + c u'X + c v'Z] [+ Z'CZ].

    Com 2 X, 2 Z e c binário dá os 17 coeficientes do modelo básico (seção 17).
    """
    t: list[Term] = [()] + quadratic_terms(xs)
    t += [(z,) for z in zs]
    t += [(x, z) for x in xs for z in zs]
    if c is not None:
        t += [(c,)]
        t += [(c, x) for x in xs]
        t += [(c, z) for z in zs]
    if z_quadratic:
        t += [(z, z) for z in zs]
        t += [canonical(p) for p in combinations(zs, 2)]
    t += [tuple(e) for e in extra]
    return ModelSpec(tuple(canonical(x) if len(x) > 1 else x for x in t))
