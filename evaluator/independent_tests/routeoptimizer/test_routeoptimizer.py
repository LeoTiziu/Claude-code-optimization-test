"""Testes independentes CONGELADOS do RouteOptimizer. Nome: test_R<k>_[C_]... (C = crítico)."""
import json

import pytest

from routeoptimizer import Graph, RouteError, alternatives, compare_routes, report, shortest_path, validate_route


class code:
    def __init__(self, c):
        self.c = c

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        assert et is RouteError, f"esperava RouteError({self.c}), obteve {et}"
        assert ev.code == self.c, f"código {ev.code} != {self.c}"
        return True


def g0():
    g = Graph()
    for n in "ABCDE":
        g.add_node(n)
    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 2, capacity=5)
    g.add_edge("C", "B", 1, capacity=10)
    g.add_edge("B", "D", 5)
    g.add_edge("C", "D", 8, capacity=2)
    g.add_edge("D", "E", 3)
    return g


# R1 nós
def test_R1_nodes_sorted():
    g = Graph()
    for n in ["Z1", "A", "M_2"]:
        g.add_node(n)
    assert g.nodes() == ["A", "M_2", "Z1"]


def test_R1_invalid_node_ids():
    g = Graph()
    for n in ["a", "1A", "", "A-B", "A" * 17, None]:
        with code("INVALID_VALUE"):
            g.add_node(n)


def test_R1_duplicate_node():
    g = g0()
    with code("DUPLICATE_NODE"):
        g.add_node("A")


def test_R1_remove_node_removes_incident_edges():
    g = g0()
    g.remove_node("C")
    assert g.neighbors("A") == ["B"] and g.neighbors("B") == ["A", "D"]
    with code("UNKNOWN_NODE"):
        g.remove_node("C")


# R2 arestas
def test_R2_C_edges_are_undirected():
    g = g0()
    assert g.edge("B", "A") == (4.0, None) and g.neighbors("C") == ["A", "B", "D"]


def test_R2_C_invalid_distance():
    g = g0()
    for d in [0, -1, float("nan"), float("inf"), "3", True]:
        with code("INVALID_VALUE"):
            g.add_edge("A", "E", d)


def test_R2_invalid_capacity_and_self_loop():
    g = g0()
    for c in [-1, 1.5, True]:
        with code("INVALID_VALUE"):
            g.add_edge("A", "E", 1, capacity=c)
    with code("INVALID_VALUE"):
        g.add_edge("A", "A", 1)


def test_R2_C_duplicate_edge_either_direction():
    g = g0()
    with code("DUPLICATE_EDGE"):
        g.add_edge("B", "A", 9)


def test_R2_unknown_node_in_edge_and_remove_edge():
    g = g0()
    with code("UNKNOWN_NODE"):
        g.add_edge("A", "Q", 1)
    g.remove_edge("D", "B")
    assert g.edge("B", "D") is None
    with code("UNKNOWN_EDGE"):
        g.remove_edge("B", "D")


# R3 construção / serialização
def test_R3_to_dict_canonical():
    d = g0().to_dict()
    assert d["nodes"] == list("ABCDE")
    assert d["edges"][0] == {"a": "A", "b": "B", "distance": 4.0, "capacity": None}
    assert [(e["a"], e["b"]) for e in d["edges"]] == [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "D"), ("D", "E")]


def test_R3_roundtrip_dict_and_json():
    g = g0()
    assert Graph.from_dict(g.to_dict()).to_dict() == g.to_dict()
    assert Graph.from_json(json.dumps(g.to_dict())).to_dict() == g.to_dict()


def test_R3_invalid_json():
    with code("INVALID_DATA"):
        Graph.from_json("{nope")
    with code("INVALID_DATA"):
        Graph.from_json(json.dumps({"nodes": ["A"]}))


def test_R3_invalid_content_keeps_specific_code():
    with code("DUPLICATE_EDGE"):
        Graph.from_dict({"nodes": ["A", "B"], "edges": [{"a": "A", "b": "B", "distance": 1}, {"a": "B", "b": "A", "distance": 2}]})


# R4 menor caminho
def test_R4_C_shortest_path():
    assert shortest_path(g0(), "A", "D") == (8, ["A", "C", "B", "D"])


def test_R4_C_shortest_to_far_node():
    assert shortest_path(g0(), "A", "E") == (11, ["A", "C", "B", "D", "E"])


def test_R4_C_tie_break_lexicographic():
    g = Graph()
    for n in ["X", "Y", "W", "Z"]:
        g.add_node(n)
    g.add_edge("X", "Y", 1)
    g.add_edge("Y", "Z", 1)
    g.add_edge("X", "W", 1)
    g.add_edge("W", "Z", 1)
    assert shortest_path(g, "X", "Z") == (2, ["X", "W", "Z"])


def test_R4_same_node_and_no_path():
    g = g0()
    assert shortest_path(g, "B", "B") == (0, ["B"])
    g.add_node("F")
    with code("NO_PATH"):
        shortest_path(g, "A", "F")


def test_R4_unknown_nodes():
    with code("UNKNOWN_NODE"):
        shortest_path(g0(), "A", "Q")


def test_R4_float_distances():
    g = Graph()
    for n in "ABC":
        g.add_node(n)
    g.add_edge("A", "B", 0.1)
    g.add_edge("B", "C", 0.2)
    g.add_edge("A", "C", 0.3)
    d, p = shortest_path(g, "A", "C")
    assert d == pytest.approx(0.3) and p == ["A", "B", "C"]  # empate numérico: menor lexicográfico


# R5 restrições
def test_R5_C_capacity_demand_excludes_edges():
    assert shortest_path(g0(), "A", "D", demand=6) == (9, ["A", "B", "D"])


def test_R5_C_max_distance_infeasible():
    with code("NO_FEASIBLE_PATH"):
        shortest_path(g0(), "A", "D", max_distance=7.5)
    assert shortest_path(g0(), "A", "D", max_distance=8)[0] == 8


def test_R5_avoid_nodes():
    assert shortest_path(g0(), "A", "D", avoid={"C"}) == (9, ["A", "B", "D"])
    with code("NO_PATH"):
        shortest_path(g0(), "A", "D", avoid={"A"})


def test_R5_capacity_makes_unreachable():
    with code("NO_PATH"):
        shortest_path(g0(), "C", "D", demand=100, avoid={"B"})


def test_R5_invalid_demand():
    with code("INVALID_VALUE"):
        shortest_path(g0(), "A", "D", demand=-1)


# R6 validação de soluções
def test_R6_valid_route():
    assert validate_route(g0(), ["A", "C", "B", "D"]) == {"valid": True, "distance": 8, "violations": []}


def test_R6_missing_edge_and_unknown_node():
    r = validate_route(g0(), ["A", "D"])
    assert r["valid"] is False and r["violations"] == ["MISSING_EDGE"] and r["distance"] is None
    assert "UNKNOWN_NODE" in validate_route(g0(), ["A", "Q"])["violations"]


def test_R6_capacity_and_max_distance_violations():
    r = validate_route(g0(), ["A", "C", "D"], demand=3, max_distance=9)
    assert r["violations"] == ["CAPACITY", "MAX_DISTANCE"] and r["distance"] == 10


def test_R6_repeated_and_too_short():
    assert validate_route(g0(), ["A", "C", "A", "B"])["violations"] == ["REPEATED_NODE"]
    assert validate_route(g0(), ["A"])["violations"] == ["TOO_SHORT"]


# R7 comparação de alternativas
def test_R7_alternatives_ranked():
    alts = alternatives(g0(), "A", "D", 3)
    assert alts == [(8, ["A", "C", "B", "D"]), (9, ["A", "B", "D"]), (10, ["A", "C", "D"])]


def test_R7_alternatives_respect_demand_and_k():
    assert alternatives(g0(), "A", "D", 10, demand=3) == [(8, ["A", "C", "B", "D"]), (9, ["A", "B", "D"])]
    assert len(alternatives(g0(), "A", "D", 1)) == 1


def test_R7_alternatives_errors():
    with code("INVALID_VALUE"):
        alternatives(g0(), "A", "D", 0)
    g = g0()
    g.add_node("F")
    with code("NO_PATH"):
        alternatives(g, "A", "F", 2)


def test_R7_compare_routes_orders_valid_first():
    rows = compare_routes(g0(), [["A", "B", "D"], ["A", "D"], ["A", "C", "B", "D"]])
    assert [r["index"] for r in rows] == [2, 0, 1]
    assert rows[-1]["valid"] is False


# R8 relatório
def test_R8_report_format():
    assert report(g0(), "A", "D", 2) == ("ROUTE REPORT A -> D (demand=0)\n"
                                         "1. A > C > B > D | 8.00\n"
                                         "2. A > B > D | 9.00 (+1.00)")


def test_R8_report_without_route():
    g = g0()
    g.add_node("F")
    assert report(g, "A", "F") == "ROUTE REPORT A -> F (demand=0)\nno feasible route"


def test_R8_report_with_demand():
    assert report(g0(), "A", "D", 1, demand=6).splitlines()[1] == "1. A > B > D | 9.00"
