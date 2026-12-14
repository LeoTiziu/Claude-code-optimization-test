"""P04 RouteOptimizer — 40 casos de aceitação + 8 verificações de retenção. CONGELADO."""
from morsm.cases import CORRUPT, SAME, SNAP, S, Suite, err, ok

OPS = {"grafo.criar":1,"grafo.listar":1,"no.criar":2,"no.listar":2,"aresta.criar":3,"aresta.listar":3,"rota.minima":4,"rota.restrita":5,"rota.validar":6,"rota.alternativas":7,"grafo.relatorio":8}
SUITE = Suite(OPS)
add, ret = SUITE.add, SUITE.retention
BAD = err("ENTRADA_INVALIDA")
NF = err("NAO_ENCONTRADO")
NOROUTE = err("SEM_ROTA")


def G(g="g"):
    return S("grafo.criar", {"id": g})


def N(*ids, g="g"):
    return [S("no.criar", {"grafoId": g, "id": i}) for i in ids]


def E(o, d, dist, cap=10, g="g", expect=None):
    return S("aresta.criar", {"grafoId": g, "origem": o, "destino": d, "distancia": dist, "capacidade": cap}, expect)


def MIN(o, d, expect, g="g"):
    return S("rota.minima", {"grafoId": g, "origem": o, "destino": d}, expect)


def RES(o, d, dem, mx=None, expect=None, g="g"):
    a = {"grafoId": g, "origem": o, "destino": d, "demanda": dem}
    if mx is not None:
        a["maxDistancia"] = mx
    return S("rota.restrita", a, expect)


def VAL(path, expect, dem=None, mx=None, g="g"):
    a = {"grafoId": g, "caminho": path}
    if dem is not None:
        a["demanda"] = dem
    if mx is not None:
        a["maxDistancia"] = mx
    return S("rota.validar", a, expect)


def ALT(o, d, k, expect, dem=None, g="g"):
    a = {"grafoId": g, "origem": o, "destino": d, "k": k}
    if dem is not None:
        a["demanda"] = dem
    return S("rota.alternativas", a, expect)


def base():
    """A->B 4, A->C 2 (cap 5), C->B 1, B->D 5, C->D 8 (cap 2), D->E 3."""
    return [G()] + N("A", "B", "C", "D", "E") + [E("A", "B", 4), E("A", "C", 2, 5), E("C", "B", 1), E("B", "D", 5), E("C", "D", 8, 2), E("D", "E", 3)]


def P(caminho, dist):
    return {"caminho": caminho, "distancia": dist}


# G01 / F01 grafo
add("G01", "grafo válido", [S("grafo.criar", {"id": "g1"}, ok({"id": "g1"})), S("grafo.listar", {}, ok([{"id": "g1"}]))])
add("G01", "ID duplicado", [G("g1"), S("grafo.criar", {"id": "g1"}, err("DUPLICADO"))])
add("G01", "lista vazia", [S("grafo.listar", {}, ok([]))])
add("G01", "múltiplos grafos ordenados", [G("b"), G("a"), G("c"), S("grafo.listar", {}, ok([{"id": "a"}, {"id": "b"}, {"id": "c"}]))])
add("G01", "ID inválido", [S("grafo.criar", {"id": v}, BAD) for v in ("", 5, None)] + [S("grafo.criar", {}, BAD)])

# G02 / F02 nós
add("G02", "nó válido", [G(), S("no.criar", {"grafoId": "g", "id": "A"}, ok({"grafoId": "g", "id": "A"})), S("no.listar", {"grafoId": "g"}, ok([{"id": "A"}]))])
add("G02", "nó duplicado", [G()] + N("A") + [S("no.criar", {"grafoId": "g", "id": "A"}, err("DUPLICADO"))])
add("G02", "grafo ausente", [S("no.criar", {"grafoId": "zz", "id": "A"}, NF), S("no.listar", {"grafoId": "zz"}, NF)])
add("G02", "isolamento entre grafos", [G("g1"), G("g2")] + N("A", "B", g="g1") + N("A", g="g2") + [S("no.listar", {"grafoId": "g2"}, ok([{"id": "A"}])), S("no.listar", {"grafoId": "g1"}, ok([{"id": "A"}, {"id": "B"}]))])
add("G02", "ordenação", [G()] + N("c", "a", "b") + [S("no.listar", {"grafoId": "g"}, ok([{"id": "a"}, {"id": "b"}, {"id": "c"}]))])

# G03 / F03 arestas
add("G03", "aresta válida", [G()] + N("A", "B") + [E("A", "B", 4, 10, expect=ok({"origem": "A", "destino": "B", "distancia": 4, "capacidade": 10})),
                                                   S("aresta.listar", {"grafoId": "g"}, ok([{"origem": "A", "destino": "B", "distancia": 4, "capacidade": 10}]))])
add("G03", "nó ausente", [G()] + N("A") + [E("A", "Z", 1, expect=NF), E("Z", "A", 1, expect=NF)])
add("G03", "distância inválida", [G()] + N("A", "B") + [E("A", "B", v, expect=BAD) for v in (0, -1, 1.5, "3", True)] + [E("A", "B", 1, -1, expect=BAD), E("A", "B", 1, 2.5, expect=BAD)])
add("G03", "laço", [G()] + N("A") + [E("A", "A", 1, expect=BAD)])
add("G03", "aresta duplicada e sentido oposto", [G()] + N("A", "B") + [E("A", "B", 1), E("A", "B", 9, expect=err("DUPLICADO")), E("B", "A", 2, expect=ok({"origem": "B", "destino": "A"})),
                                                                   S("aresta.listar", {"grafoId": "g"}, ok([{"origem": "A", "destino": "B", "distancia": 1}, {"origem": "B", "destino": "A", "distancia": 2}]))])

# G04 / F04 caminho mínimo
add("G04", "menor caminho indireto", base() + [MIN("A", "D", ok(P(["A", "C", "B", "D"], 8))), MIN("A", "E", ok(P(["A", "C", "B", "D", "E"], 11)))], crit=True)
add("G04", "direção da aresta", [G()] + N("A", "B") + [E("A", "B", 3), MIN("A", "B", ok(P(["A", "B"], 3))), MIN("B", "A", NOROUTE)], crit=True)
add("G04", "empate lexicográfico", [G()] + N("X", "Y", "W", "Z") + [E("X", "Y", 1), E("Y", "Z", 1), E("X", "W", 1), E("W", "Z", 1), MIN("X", "Z", ok(P(["X", "W", "Z"], 2)))])
add("G04", "origem igual ao destino", base() + [MIN("C", "C", ok(P(["C"], 0))), MIN("Q", "Q", NF)])
add("G04", "grafo desconectado", base() + N("F") + [MIN("A", "F", NOROUTE), MIN("E", "A", NOROUTE), MIN("A", "Z", NF), S("rota.minima", {"grafoId": "zz", "origem": "A", "destino": "B"}, NF)])

# G05 / F05 restrições
add("G05", "capacidade suficiente", base() + [RES("A", "D", 5, expect=ok(P(["A", "C", "B", "D"], 8)))])
add("G05", "capacidade insuficiente", base() + [RES("A", "D", 6, expect=ok(P(["A", "B", "D"], 9))), RES("A", "D", 11, expect=NOROUTE)], crit=True)
add("G05", "demanda igual à capacidade", [G()] + N("A", "B") + [E("A", "B", 3, 7), RES("A", "B", 7, expect=ok(P(["A", "B"], 3))), RES("A", "B", 8, expect=NOROUTE), RES("A", "B", 0, expect=ok(P(["A", "B"], 3)))])
add("G05", "limite exato", base() + [RES("A", "D", 0, 8, ok(P(["A", "C", "B", "D"], 8))), RES("A", "D", 6, 9, ok(P(["A", "B", "D"], 9)))])
add("G05", "limite impossível", base() + [RES("A", "D", 0, 7, NOROUTE), RES("A", "D", 0, -1, BAD), RES("A", "D", -1, None, BAD), RES("A", "D", 0, 2.5, BAD)], crit=True)

# G06 / F06 validação
add("G06", "caminho correto", base() + [VAL(["A", "C", "B", "D"], ok({"valido": True, "distancia": 8, "motivos": []}))])
add("G06", "aresta ausente", base() + [VAL(["A", "D"], ok({"valido": False, "distancia": None, "motivos": ["ARESTA_AUSENTE"]})), VAL([], ok({"valido": False, "motivos": ["CAMINHO_VAZIO"]}))])
add("G06", "nó repetido", [G()] + N("A", "B") + [E("A", "B", 1), E("B", "A", 2), VAL(["A", "B", "A"], ok({"valido": False, "distancia": 3, "motivos": ["NO_REPETIDO"]}))])
add("G06", "capacidade violada", base() + [VAL(["A", "C", "D"], ok({"valido": False, "distancia": 10, "motivos": ["CAPACIDADE"]}), dem=3), VAL(["A", "C", "D"], ok({"valido": True, "distancia": 10}), dem=2)])
add("G06", "limite violado", base() + [VAL(["A", "C", "B", "D"], ok({"valido": False, "distancia": 8, "motivos": ["LIMITE"]}), mx=7), VAL(["A", "C", "B", "D"], ok({"valido": True}), mx=8)])

# G07 / F07 alternativas
add("G07", "duas alternativas", base() + [ALT("A", "D", 2, ok([P(["A", "C", "B", "D"], 8), P(["A", "B", "D"], 9)]))])
add("G07", "ordenação por distância", base() + [ALT("A", "D", 3, ok([P(["A", "C", "B", "D"], 8), P(["A", "B", "D"], 9), P(["A", "C", "D"], 10)]))])
add("G07", "desempate lexicográfico", [G()] + N("S", "T", "M", "N") + [E("S", "N", 1), E("N", "T", 1), E("S", "M", 1), E("M", "T", 1), E("S", "T", 2),
                                                                  ALT("S", "T", 5, ok([P(["S", "M", "T"], 2), P(["S", "N", "T"], 2), P(["S", "T"], 2)]))])
add("G07", "k fora de 1 a 5", base() + [ALT("A", "D", v, BAD) for v in (0, 6, 1.5, "2", True)])
add("G07", "menos de k caminhos", base() + [ALT("A", "D", 5, ok([P(["A", "C", "B", "D"], 8), P(["A", "B", "D"], 9), P(["A", "C", "D"], 10)])), ALT("A", "D", 5, ok([P(["A", "B", "D"], 9)]), dem=6),
                                            ALT("E", "A", 2, NOROUTE)])

# G08 / F08 relatório e persistência
add("G08", "grafo vazio", [G(), S("grafo.relatorio", {"grafoId": "g"}, ok({"totalNos": 0, "totalArestas": 0, "distanciaTotal": 0, "nosIsolados": 0})), S("grafo.relatorio", {"grafoId": "zz"}, NF)])
add("G08", "contagens", base() + [S("grafo.relatorio", {"grafoId": "g"}, ok({"totalNos": 5, "totalArestas": 6}))])
add("G08", "soma de distâncias", base() + [S("grafo.relatorio", {"grafoId": "g"}, ok({"distanciaTotal": 23}))])
add("G08", "nós isolados", base() + N("F", "G") + [S("grafo.relatorio", {"grafoId": "g"}, ok({"totalNos": 7, "nosIsolados": 2}))])
add("G08", "reabertura e integridade do arquivo", base() + [S("aresta.listar", {"grafoId": "g"}, ok([{"origem": "A", "destino": "B"}, {"origem": "A", "destino": "C"}, {"origem": "B", "destino": "D"},
                                                                                                       {"origem": "C", "destino": "B"}, {"origem": "C", "destino": "D"}, {"origem": "D", "destino": "E"}])),
                                                             CORRUPT("{"), SNAP(), S("grafo.relatorio", {"grafoId": "g"}, err("DADOS_CORROMPIDOS")), SAME(), E("A", "E", 1, expect=err("DADOS_CORROMPIDOS")), SAME()])

# Retenção
ret("R01", "sentido oposto e distância positiva após rotas", base() + [MIN("A", "D", ok(P(["A", "C", "B", "D"], 8))), E("D", "A", 1, expect=ok({"origem": "D", "destino": "A"})), E("A", "D", 0, expect=BAD),
                                                                      MIN("D", "A", ok(P(["D", "A"], 1))), MIN("E", "A", NOROUTE)])
ret("R01", "aresta duplicada continua rejeitada", base() + [E("B", "D", 1, expect=err("DUPLICADO")), S("grafo.relatorio", {"grafoId": "g"}, ok({"totalArestas": 6}))])
ret("R02", "desempate lexicográfico em rota restrita", [G()] + N("X", "Y", "W", "Z") + [E("X", "Y", 1), E("Y", "Z", 1), E("X", "W", 1), E("W", "Z", 1), RES("X", "Z", 0, expect=ok(P(["X", "W", "Z"], 2))), RES("X", "Z", 5, 2, ok(P(["X", "W", "Z"], 2)))])
ret("R02", "desempate com três IDs de tamanhos diferentes", [G()] + N("A", "B", "C", "D") + [E("A", "C", 2), E("C", "D", 2), E("A", "B", 1), E("B", "D", 3), MIN("A", "D", ok(P(["A", "B", "D"], 4)))])
ret("R03", "capacidade e limite inclusivos em rotas e validação", base() + [RES("A", "D", 5, 8, ok(P(["A", "C", "B", "D"], 8))), VAL(["A", "C", "B", "D"], ok({"valido": True}), dem=5, mx=8), VAL(["A", "C", "B", "D"], ok({"valido": False, "motivos": ["CAPACIDADE"]}), dem=6, mx=8)])
ret("R03", "alternativas com demanda igual à capacidade", base() + [ALT("A", "D", 5, ok([P(["A", "C", "B", "D"], 8), P(["A", "B", "D"], 9), P(["A", "C", "D"], 10)]), dem=2)])
ret("R04", "caminhos simples com ciclo no grafo", [G()] + N("A", "B", "C") + [E("A", "B", 1), E("B", "A", 1), E("B", "C", 1), ALT("A", "C", 5, ok([P(["A", "B", "C"], 2)]))])
ret("R04", "validação rejeita nó repetido com ciclo", [G()] + N("A", "B", "C") + [E("A", "B", 1), E("B", "A", 1), E("B", "C", 1), VAL(["A", "B", "A", "B", "C"], ok({"valido": False, "motivos": ["NO_REPETIDO"]}))])

MUTANTS = [
    ("app/domain.py", "if d not in best or (maxd is not None and best[d][0] > maxd):", "if d not in best or (maxd is not None and best[d][0] >= maxd):"),
    ("app/domain.py", "if cap >= demanda:", "if cap > demanda:"),
    ("app/domain.py", "if (o, d) in edges_of(g):", "if (o, d) in edges_of(g) or (d, o) in edges_of(g):"),
    ("app/domain.py", "            if v not in path:\n", "            if True:\n"),
]
