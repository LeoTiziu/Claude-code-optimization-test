"""RouteOptimizer: grafos não direcionados e rotas (só biblioteca padrão).

Implemente conforme as tarefas recebidas. Mantenha nomes e assinaturas públicas.
"""
from __future__ import annotations


class RouteError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code


class Graph:
    def add_node(self, node: str) -> None:
        raise NotImplementedError

    def nodes(self) -> list[str]:
        raise NotImplementedError

    def remove_node(self, node: str) -> None:
        raise NotImplementedError

    def add_edge(self, a: str, b: str, distance: float, capacity: int | None = None) -> None:
        raise NotImplementedError

    def remove_edge(self, a: str, b: str) -> None:
        raise NotImplementedError

    def edge(self, a: str, b: str) -> tuple[float, int | None] | None:
        raise NotImplementedError

    def neighbors(self, node: str) -> list[str]:
        raise NotImplementedError

    def to_dict(self) -> dict:
        raise NotImplementedError

    @classmethod
    def from_dict(cls, d: dict) -> "Graph":
        raise NotImplementedError

    @classmethod
    def from_json(cls, text: str) -> "Graph":
        raise NotImplementedError


def shortest_path(g: Graph, source: str, target: str, demand: int = 0, max_distance: float | None = None,
                  avoid: set[str] | frozenset = frozenset()) -> tuple[float, list[str]]:
    raise NotImplementedError


def validate_route(g: Graph, route: list[str], demand: int = 0, max_distance: float | None = None) -> dict:
    raise NotImplementedError


def alternatives(g: Graph, source: str, target: str, k: int, demand: int = 0) -> list[tuple[float, list[str]]]:
    raise NotImplementedError


def compare_routes(g: Graph, routes: list[list[str]], demand: int = 0, max_distance: float | None = None) -> list[dict]:
    raise NotImplementedError


def report(g: Graph, source: str, target: str, k: int = 3, demand: int = 0) -> str:
    raise NotImplementedError
