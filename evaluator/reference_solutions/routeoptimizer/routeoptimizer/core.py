"""Solução de referência PROTEGIDA do RouteOptimizer."""
from __future__ import annotations

import heapq
import json
import math
import re

NODE_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,15}$")
EPS = 1e-9


class RouteError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code


class Graph:
    def __init__(self) -> None:
        self._nodes: set[str] = set()
        self._adj: dict[str, dict[str, tuple[float, int | None]]] = {}

    # R1
    def add_node(self, node: str) -> None:
        if not isinstance(node, str) or not NODE_RE.match(node):
            raise RouteError("INVALID_VALUE", repr(node))
        if node in self._nodes:
            raise RouteError("DUPLICATE_NODE", node)
        self._nodes.add(node)
        self._adj[node] = {}

    def nodes(self) -> list[str]:
        return sorted(self._nodes)

    def remove_node(self, node: str) -> None:
        self._need(node)
        for nb in list(self._adj[node]):
            del self._adj[nb][node]
        del self._adj[node]
        self._nodes.remove(node)

    def _need(self, node: str) -> None:
        if node not in self._nodes:
            raise RouteError("UNKNOWN_NODE", str(node))

    # R2
    def add_edge(self, a: str, b: str, distance: float, capacity: int | None = None) -> None:
        self._need(a)
        self._need(b)
        if a == b:
            raise RouteError("INVALID_VALUE", "laço")
        if isinstance(distance, bool) or not isinstance(distance, (int, float)) or not math.isfinite(distance) or distance <= 0:
            raise RouteError("INVALID_VALUE", "distância")
        if capacity is not None and (isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0):
            raise RouteError("INVALID_VALUE", "capacidade")
        if b in self._adj[a]:
            raise RouteError("DUPLICATE_EDGE", f"{a}-{b}")
        self._adj[a][b] = self._adj[b][a] = (float(distance), capacity)

    def remove_edge(self, a: str, b: str) -> None:
        self._need(a)
        self._need(b)
        if b not in self._adj[a]:
            raise RouteError("UNKNOWN_EDGE", f"{a}-{b}")
        del self._adj[a][b]
        del self._adj[b][a]

    def edge(self, a: str, b: str) -> tuple[float, int | None] | None:
        return self._adj.get(a, {}).get(b)

    def neighbors(self, node: str) -> list[str]:
        self._need(node)
        return sorted(self._adj[node])

    # R3
    def to_dict(self) -> dict:
        edges = sorted({tuple(sorted((a, b))) for a in self._adj for b in self._adj[a]})
        return {"nodes": self.nodes(),
                "edges": [{"a": a, "b": b, "distance": self._adj[a][b][0], "capacity": self._adj[a][b][1]} for a, b in edges]}

    @classmethod
    def from_dict(cls, d: dict) -> "Graph":
        try:
            g = cls()
            for n in d["nodes"]:
                g.add_node(n)
            for e in d["edges"]:
                g.add_edge(e["a"], e["b"], e["distance"], e.get("capacity"))
            return g
        except RouteError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise RouteError("INVALID_DATA", repr(exc)) from None

    @classmethod
    def from_json(cls, text: str) -> "Graph":
        try:
            d = json.loads(text)
        except json.JSONDecodeError:
            raise RouteError("INVALID_DATA") from None
        if not isinstance(d, dict):
            raise RouteError("INVALID_DATA")
        return cls.from_dict(d)


def _usable(cap: int | None, demand: int) -> bool:
    return cap is None or cap >= demand


def shortest_path(g: Graph, source: str, target: str, demand: int = 0, max_distance: float | None = None,
                  avoid: set[str] | frozenset = frozenset()) -> tuple[float, list[str]]:
    """Dijkstra; empate de distância (tol 1e-9) resolvido pelo caminho lexicograficamente menor."""
    g._need(source)
    g._need(target)
    if not isinstance(demand, int) or demand < 0:
        raise RouteError("INVALID_VALUE", "demanda")
    if source in avoid or target in avoid:
        raise RouteError("NO_PATH")
    best: dict[str, tuple[float, list[str]]] = {source: (0.0, [source])}
    heap = [(0.0, [source])]
    done: set[str] = set()
    while heap:
        d, path = heapq.heappop(heap)
        u = path[-1]
        if u in done:
            continue
        cur = best[u]
        if abs(cur[0] - d) > EPS or cur[1] != path:
            continue
        done.add(u)
        if u == target:
            break
        for v, (w, cap) in sorted(g._adj[u].items()):
            if v in done or v in avoid or not _usable(cap, demand):
                continue
            nd, np_ = d + w, path + [v]
            old = best.get(v)
            if old is None or nd < old[0] - EPS or (abs(nd - old[0]) <= EPS and np_ < old[1]):
                best[v] = (nd, np_)
                heapq.heappush(heap, (nd, np_))
    if target not in best or target not in done:
        raise RouteError("NO_PATH")
    dist, path = best[target]
    if max_distance is not None and dist > max_distance + EPS:
        raise RouteError("NO_FEASIBLE_PATH")
    return round(dist, 9), path


def validate_route(g: Graph, route: list[str], demand: int = 0, max_distance: float | None = None) -> dict:
    violations: list[str] = []
    total = 0.0
    if len(route) < 2:
        violations.append("TOO_SHORT")
    if any(n not in g._nodes for n in route):
        violations.append("UNKNOWN_NODE")
    if len(set(route)) != len(route):
        violations.append("REPEATED_NODE")
    missing = cap_bad = False
    for a, b in zip(route, route[1:]):
        e = g.edge(a, b)
        if e is None:
            missing = True
            continue
        total += e[0]
        if not _usable(e[1], demand):
            cap_bad = True
    if missing:
        violations.append("MISSING_EDGE")
    if cap_bad:
        violations.append("CAPACITY")
    dist = None if missing or "UNKNOWN_NODE" in violations else round(total, 9)
    if max_distance is not None and dist is not None and dist > max_distance + EPS:
        violations.append("MAX_DISTANCE")
    return {"valid": not violations, "distance": dist, "violations": violations}


def alternatives(g: Graph, source: str, target: str, k: int, demand: int = 0) -> list[tuple[float, list[str]]]:
    """Até k caminhos simples, ordenados por (distância, caminho)."""
    g._need(source)
    g._need(target)
    if not isinstance(k, int) or k < 1:
        raise RouteError("INVALID_VALUE", "k")
    found: list[tuple[float, list[str]]] = []

    def dfs(u, path, d):
        if u == target:
            found.append((round(d, 9), list(path)))
            return
        for v, (w, cap) in sorted(g._adj[u].items()):
            if v not in path and _usable(cap, demand):
                path.append(v)
                dfs(v, path, d + w)
                path.pop()

    dfs(source, [source], 0.0)
    found.sort(key=lambda x: (x[0], x[1]))
    if not found:
        raise RouteError("NO_PATH")
    return found[:k]


def compare_routes(g: Graph, routes: list[list[str]], demand: int = 0, max_distance: float | None = None) -> list[dict]:
    rows = []
    for i, r in enumerate(routes):
        v = validate_route(g, r, demand, max_distance)
        rows.append({"index": i, "route": list(r), **v})
    return sorted(rows, key=lambda x: (not x["valid"], x["distance"] if x["distance"] is not None else math.inf, x["index"]))


def report(g: Graph, source: str, target: str, k: int = 3, demand: int = 0) -> str:
    lines = [f"ROUTE REPORT {source} -> {target} (demand={demand})"]
    try:
        alts = alternatives(g, source, target, k, demand)
    except RouteError as e:
        if e.code != "NO_PATH":
            raise
        return "\n".join(lines + ["no feasible route"])
    best = alts[0][0]
    for i, (d, p) in enumerate(alts, 1):
        extra = "" if i == 1 else f" (+{d - best:.2f})"
        lines.append(f"{i}. {' > '.join(p)} | {d:.2f}{extra}")
    return "\n".join(lines)
