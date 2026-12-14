"""DataAnalyzer: processamento e análise de dados tabulares (só biblioteca padrão).

Implemente conforme as tarefas recebidas. Mantenha nomes e assinaturas públicas.
"""
from __future__ import annotations

from dataclasses import dataclass, field


class DataError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code


@dataclass
class Table:
    columns: list[str]
    rows: list[dict] = field(default_factory=list)


def load_csv(text: str, schema: dict[str, str]) -> Table:
    raise NotImplementedError


def missing_report(t: Table) -> dict[str, int]:
    raise NotImplementedError


def fill_missing(t: Table, strategy: dict[str, tuple]) -> Table:
    raise NotImplementedError


def drop_missing(t: Table, columns: list[str] | None = None) -> Table:
    raise NotImplementedError


def clean(t: Table) -> Table:
    raise NotImplementedError


def describe(t: Table, column: str) -> dict:
    raise NotImplementedError


def outliers_iqr(t: Table, column: str, k: float = 1.5) -> list[int]:
    raise NotImplementedError


def group_by(t: Table, key: str, column: str, agg: str) -> dict:
    raise NotImplementedError


def to_csv(t: Table) -> str:
    raise NotImplementedError


def summary_csv(t: Table, columns: list[str]) -> str:
    raise NotImplementedError
