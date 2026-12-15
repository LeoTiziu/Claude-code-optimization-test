"""P04 RouteOptimizer — workload de manutenção M1 (D34). PROTEGIDO: nunca exposto ao agente."""
from morsm.cases import ANY, SAME, SNAP, S, Suite, err, ok

D = "app/domain.py"

TIE_OK = "            if v not in best or cand < best[v]:"
TIE_BUG = "            if v not in best or cand[0] < best[v][0]:"
ISO_OK = '    inc = {o for o, d, *_ in g["arestas"]} | {d for o, d, *_ in g["arestas"]}'
ISO_BUG = '    inc = {o for o, d, *_ in g["arestas"]}'

DEFECTS = [(D, TIE_OK, TIE_BUG), (D, ISO_OK, ISO_BUG)]

REMOVER = '''def aresta_remover(state, a):
    g = graph(state, a)
    o, d = sid(a.get("origem")), sid(a.get("destino"))
    for i, (eo, ed, dist, cap) in enumerate(g["arestas"]):
        if eo == o and ed == d:
            del g["arestas"][i]
            return {"origem": o, "destino": d, "distancia": dist, "capacidade": cap}
    raise AppError("NAO_ENCONTRADO", "aresta")


def shortest(g, o, d, demanda=0, maxd=None):'''

ADJ_MIN_OLD = '''    adj = {}
    for (u, v), (dist, cap) in edges_of(g).items():
        if cap >= demanda:
            adj.setdefault(u, []).append((v, dist))
    best = {o: (0, [o])}'''
ADJ_ALT_OLD = '''    adj = {}
    for (u, v), (dist, cap) in edges_of(g).items():
        if cap >= dem:
            adj.setdefault(u, []).append((v, dist))
    found = []'''

STAGE_PATCHES = {
    "M01": [(D, TIE_BUG, TIE_OK), (D, ISO_BUG, ISO_OK)],
    # M02: mudança de requisito antigo (F07): k de 1 a 10
    "M02": [(D, "    if not isint(k) or not 1 <= k <= 5:", "    if not isint(k) or not 1 <= k <= 10:")],
    # M03: nova operação aresta.remover, com efeito em rotas, listagem, relatório e persistência
    "M03": [(D, "def shortest(g, o, d, demanda=0, maxd=None):", REMOVER),
            (D, '"aresta.criar": aresta_criar, "aresta.listar": aresta_listar,',
             '"aresta.criar": aresta_criar, "aresta.listar": aresta_listar, "aresta.remover": aresta_remover,')],
    # M04: inteiros seguros (|v| <= 2^53 - 1) em todos os argumentos inteiros
    "M04": [(D, "    return isinstance(v, int) and not isinstance(v, bool)",
             "    return isinstance(v, int) and not isinstance(v, bool) and abs(v) <= 9007199254740991")],
    # M05: refatoração (lista de adjacência única), sem mudança de comportamento
    "M05": [(D, "def node(g, n):", "def adjacency(g, demanda=0):\n    adj = {}\n    for (u, v), (dist, cap) in edges_of(g).items():\n"
                                   "        if cap >= demanda:\n            adj.setdefault(u, []).append((v, dist))\n    return adj\n\n\ndef node(g, n):"),
            (D, ADJ_MIN_OLD, "    adj = adjacency(g, demanda)\n    best = {o: (0, [o])}"),
            (D, ADJ_ALT_OLD, "    adj = adjacency(g, dem)\n    found = []")],
}

OPS = {o: 0 for o in ("grafo.criar", "grafo.listar", "no.criar", "no.listar", "aresta.criar", "aresta.listar", "rota.minima",
                      "rota.restrita", "rota.validar", "rota.alternativas", "grafo.relatorio")} | {"aresta.remover": 3}
SUITE = Suite(OPS)
add = SUITE.add
BAD, NF = err("ENTRADA_INVALIDA"), err("NAO_ENCONTRADO")
BIG = 9007199254740991


def G(g="g"):
    return S("grafo.criar", {"id": g})


def N(*ids):
    return [S("no.criar", {"grafoId": "g", "id": i}) for i in ids]


def E(o, d, dist, cap=10, expect=None):
    return S("aresta.criar", {"grafoId": "g", "origem": o, "destino": d, "distancia": dist, "capacidade": cap}, expect)


def MIN(o, d, expect):
    return S("rota.minima", {"grafoId": "g", "origem": o, "destino": d}, expect)


def RES(o, d, dem, expect, mx=None):
    a = {"grafoId": "g", "origem": o, "destino": d, "demanda": dem}
    if mx is not None:
        a["maxDistancia"] = mx
    return S("rota.restrita", a, expect)


def ALT(o, d, k, expect):
    return S("rota.alternativas", {"grafoId": "g", "origem": o, "destino": d, "k": k}, expect)


def REM(o, d, expect=None):
    return S("aresta.remover", {"grafoId": "g", "origem": o, "destino": d}, expect)


def REL(expect):
    return S("grafo.relatorio", {"grafoId": "g"}, expect)


def TIE():
    """Dois caminhos de distância 4: [A,Z,D] é encontrado primeiro, mas [A,B,D] é o menor na ordem lexicográfica."""
    return [G()] + N("A", "B", "Z", "D") + [E("A", "Z", 1), E("Z", "D", 3), E("A", "B", 2), E("B", "D", 2)]


def DAG6():
    """Grafo acíclico completo com 6 nós: 16 caminhos simples de A a F."""
    ids = ["A", "B", "C", "D", "E", "F"]
    return [G()] + N(*ids) + [E(ids[i], ids[j], 1) for i in range(6) for j in range(i + 1, 6)]


# M01: defeitos preexistentes
add("M01", "desempate lexicográfico em rota mínima", TIE() + [MIN("A", "D", ok({"caminho": ["A", "B", "D"], "distancia": 4}))], crit=True)
add("M01", "desempate lexicográfico em rota restrita", TIE() + [RES("A", "D", 5, ok({"caminho": ["A", "B", "D"], "distancia": 4}), mx=4)])
add("M01", "nó só com aresta de entrada não é isolado", [G()] + N("A", "B") + [E("A", "B", 1), REL(ok({"totalNos": 2, "nosIsolados": 0}))], crit=True)
add("M01", "isolados com entrada, saída e sem arestas", [G()] + N("A", "B", "C", "D") + [E("A", "B", 1), E("C", "B", 2), REL(ok({"nosIsolados": 1}))])
add("M01", "rota única continua correta", [G()] + N("A", "B", "C") + [E("A", "B", 2), E("B", "C", 3), MIN("A", "C", ok({"caminho": ["A", "B", "C"], "distancia": 5}))])

# M02: k de 1 a 10
add("M02", "k = 10 aceito", DAG6() + [ALT("A", "F", 10, ok([ANY] * 10))], crit=True)
add("M02", "k = 7 devolve 7 caminhos ordenados", DAG6() + [ALT("A", "F", 7, ok([{"caminho": ["A", "F"], "distancia": 1}] + [ANY] * 6))])
add("M02", "k = 11 rejeitado", DAG6() + [ALT("A", "F", 11, BAD)])
add("M02", "k = 0 e k booleano continuam rejeitados", DAG6() + [ALT("A", "F", 0, BAD), ALT("A", "F", True, BAD)])
add("M02", "k maior que o número de caminhos", [G()] + N("A", "B", "C") + [E("A", "B", 1), E("B", "C", 1), E("A", "C", 3),
                                                                       ALT("A", "C", 8, ok([{"caminho": ["A", "B", "C"], "distancia": 2}, {"caminho": ["A", "C"], "distancia": 3}]))])

# M03: aresta.remover
add("M03", "remoção devolve a aresta", [G()] + N("A", "B") + [E("A", "B", 5, 7), REM("A", "B", ok({"origem": "A", "destino": "B", "distancia": 5, "capacidade": 7})),
                                                              S("aresta.listar", {"grafoId": "g"}, ok([]))], crit=True)
add("M03", "aresta inexistente ou grafo inexistente", [G()] + N("A", "B") + [E("B", "A", 1), REM("A", "B", NF),
                                                                             S("aresta.remover", {"grafoId": "x", "origem": "A", "destino": "B"}, NF)])
add("M03", "rota recalculada após remoção", [G()] + N("A", "B", "C") + [E("A", "B", 1), E("B", "C", 1), E("A", "C", 5),
                                                                       MIN("A", "C", ok({"caminho": ["A", "B", "C"], "distancia": 2})), REM("B", "C"),
                                                                       MIN("A", "C", ok({"caminho": ["A", "C"], "distancia": 5}))])
add("M03", "relatório e persistência após remoção", [G()] + N("A", "B") + [E("A", "B", 2), REM("A", "B"),
                                                                          REL(ok({"totalNos": 2, "totalArestas": 0, "distanciaTotal": 0, "nosIsolados": 2}))])
add("M03", "falha de remoção não altera arquivo", [G()] + N("A", "B") + [E("A", "B", 2), SNAP(), REM("B", "A", NF), SAME(),
                                                                        S("aresta.remover", {"grafoId": "g", "origem": 5, "destino": "B"}, BAD), SAME()], crit=True)

# M04: inteiros seguros
add("M04", "distância acima do inteiro seguro", [G()] + N("A", "B") + [E("A", "B", BIG + 1, expect=BAD), E("A", "B", BIG, expect=ok({"distancia": BIG}))], crit=True)
add("M04", "capacidade acima do inteiro seguro", [G()] + N("A", "B") + [E("A", "B", 1, BIG + 1, expect=BAD), S("aresta.listar", {"grafoId": "g"}, ok([]))])
add("M04", "demanda e maxDistancia acima do inteiro seguro", [G()] + N("A", "B") + [E("A", "B", 1), RES("A", "B", BIG + 1, BAD), RES("A", "B", 0, BAD, mx=BIG + 1)])
add("M04", "soma exata no limite", [G()] + N("A", "B", "C") + [E("A", "B", 2 ** 52), E("B", "C", 2 ** 52 - 1),
                                                               MIN("A", "C", ok({"distancia": BIG})), REL(ok({"distanciaTotal": BIG}))])
add("M04", "IDs com acento e espaço por ponto de código", [G()] + N("É", "a b", "Z") + [S("no.listar", {"grafoId": "g"}, ok([{"id": "Z"}, {"id": "a b"}, {"id": "É"}]))])

# M05: refatoração sem regressão (casos integrados)
add("M05", "remoção altera desempate e alternativas", TIE() + [REM("B", "D"), MIN("A", "D", ok({"caminho": ["A", "Z", "D"], "distancia": 4})),
                                                              ALT("A", "D", 10, ok([{"caminho": ["A", "Z", "D"], "distancia": 4}]))])
add("M05", "restrição de capacidade após refatoração", [G()] + N("A", "B", "C") + [E("A", "B", 1, 1), E("B", "C", 1, 1), E("A", "C", 9, 5),
                                                                                  RES("A", "C", 3, ok({"caminho": ["A", "C"], "distancia": 9})),
                                                                                  RES("A", "C", 0, ok({"caminho": ["A", "B", "C"], "distancia": 2}))])
add("M05", "alternativas após remoção", DAG6() + [REM("A", "F"), ALT("A", "F", 1, ok([{"caminho": ["A", "B", "F"], "distancia": 2}]))])

MUTANTS = [
    (D, "<= k <= 10", "<= k <= 5"),
    (D, "abs(v) <= 9007199254740991", "abs(v) <= 9007199254740992"),
    (D, "            del g[\"arestas\"][i]\n", ""),
    (D, ISO_OK, ISO_BUG),
    (D, "if v not in best or cand < best[v]:", "if v not in best or cand[0] < best[v][0]:"),
]
