"""Solução de referência PROTEGIDA do P04 RouteOptimizer (domínio; molde de CLI comum)."""
import heapq

from .errors import AppError


def bad(m=""):
    return AppError("ENTRADA_INVALIDA", m)


def isint(v):
    return isinstance(v, int) and not isinstance(v, bool)


def sid(v):
    if not isinstance(v, str) or not v:
        raise bad("id")
    return v


def initial_state():
    return {"grafos": {}}


def graph(state, a):
    g = state["grafos"].get(sid(a.get("grafoId")))
    if g is None:
        raise AppError("NAO_ENCONTRADO", "grafo")
    return g


def edges_of(g):
    return {(o, d): (dist, cap) for o, d, dist, cap in g["arestas"]}


def node(g, n):
    if n not in g["nos"]:
        raise AppError("NAO_ENCONTRADO", "no %s" % n)


def nonneg(v, name):
    if not isint(v) or v < 0:
        raise bad(name)
    return v


def grafo_criar(state, a):
    i = sid(a.get("id"))
    if i in state["grafos"]:
        raise AppError("DUPLICADO", i)
    state["grafos"][i] = {"nos": [], "arestas": []}
    return {"id": i}


def grafo_listar(state, a):
    return [{"id": i} for i in sorted(state["grafos"])]


def no_criar(state, a):
    g = graph(state, a)
    i = sid(a.get("id"))
    if i in g["nos"]:
        raise AppError("DUPLICADO", i)
    g["nos"].append(i)
    return {"grafoId": a["grafoId"], "id": i}


def no_listar(state, a):
    return [{"id": i} for i in sorted(graph(state, a)["nos"])]


def aresta_criar(state, a):
    g = graph(state, a)
    o, d = sid(a.get("origem")), sid(a.get("destino"))
    if not isint(a.get("distancia")) or a["distancia"] <= 0:
        raise bad("distancia")
    nonneg(a.get("capacidade"), "capacidade")
    if o == d:
        raise bad("laço")
    node(g, o)
    node(g, d)
    if (o, d) in edges_of(g):
        raise AppError("DUPLICADO", "aresta")
    g["arestas"].append([o, d, a["distancia"], a["capacidade"]])
    return {"origem": o, "destino": d, "distancia": a["distancia"], "capacidade": a["capacidade"]}


def aresta_listar(state, a):
    g = graph(state, a)
    return [{"origem": o, "destino": d, "distancia": x, "capacidade": c} for o, d, x, c in sorted(g["arestas"], key=lambda e: (e[0], e[1]))]


def shortest(g, o, d, demanda=0, maxd=None):
    node(g, o)
    node(g, d)
    adj = {}
    for (u, v), (dist, cap) in edges_of(g).items():
        if cap >= demanda:
            adj.setdefault(u, []).append((v, dist))
    best = {o: (0, [o])}
    heap = [(0, [o])]
    done = set()
    while heap:
        dist, path = heapq.heappop(heap)
        u = path[-1]
        if u in done:
            continue
        done.add(u)
        for v, w in sorted(adj.get(u, [])):
            cand = (dist + w, path + [v])
            if v not in best or cand < best[v]:
                best[v] = cand
                heapq.heappush(heap, cand)
    if d not in best or (maxd is not None and best[d][0] > maxd):
        raise AppError("SEM_ROTA")
    return {"caminho": best[d][1], "distancia": best[d][0]}


def rota_minima(state, a):
    g = graph(state, a)
    return shortest(g, sid(a.get("origem")), sid(a.get("destino")))


def rota_restrita(state, a):
    g = graph(state, a)
    dem = nonneg(a.get("demanda"), "demanda")
    mx = a.get("maxDistancia")
    if mx is not None:
        nonneg(mx, "maxDistancia")
    return shortest(g, sid(a.get("origem")), sid(a.get("destino")), dem, mx)


def rota_validar(state, a):
    g = graph(state, a)
    path = a.get("caminho")
    if not isinstance(path, list) or not all(isinstance(x, str) for x in path):
        raise bad("caminho")
    dem = nonneg(a.get("demanda", 0), "demanda")
    mx = a.get("maxDistancia")
    if mx is not None:
        nonneg(mx, "maxDistancia")
    mot = []
    if not path:
        return {"valido": False, "distancia": None, "motivos": ["CAMINHO_VAZIO"]}
    if any(n not in g["nos"] for n in path):
        mot.append("NO_INEXISTENTE")
    if len(set(path)) != len(path):
        mot.append("NO_REPETIDO")
    ed = edges_of(g)
    pairs = list(zip(path, path[1:]))
    missing = any(p not in ed for p in pairs)
    if missing:
        mot.append("ARESTA_AUSENTE")
    total = None if missing else sum(ed[p][0] for p in pairs)
    if not missing and any(ed[p][1] < dem for p in pairs):
        mot.append("CAPACIDADE")
    if total is not None and mx is not None and total > mx:
        mot.append("LIMITE")
    order = ["CAMINHO_VAZIO", "NO_INEXISTENTE", "ARESTA_AUSENTE", "NO_REPETIDO", "CAPACIDADE", "LIMITE"]
    mot.sort(key=order.index)
    return {"valido": not mot, "distancia": total, "motivos": mot}


def rota_alternativas(state, a):
    g = graph(state, a)
    o, d = sid(a.get("origem")), sid(a.get("destino"))
    k = a.get("k")
    if not isint(k) or not 1 <= k <= 5:
        raise bad("k")
    dem = nonneg(a.get("demanda", 0), "demanda")
    node(g, o)
    node(g, d)
    adj = {}
    for (u, v), (dist, cap) in edges_of(g).items():
        if cap >= dem:
            adj.setdefault(u, []).append((v, dist))
    found = []

    def dfs(u, path, dist):
        if u == d:
            found.append((dist, list(path)))
            return
        for v, w in sorted(adj.get(u, [])):
            if v not in path:
                path.append(v)
                dfs(v, path, dist + w)
                path.pop()

    dfs(o, [o], 0)
    if not found:
        raise AppError("SEM_ROTA")
    found.sort()
    return [{"caminho": p, "distancia": x} for x, p in found[:k]]


def grafo_relatorio(state, a):
    g = graph(state, a)
    inc = {o for o, d, *_ in g["arestas"]} | {d for o, d, *_ in g["arestas"]}
    return {"totalNos": len(g["nos"]), "totalArestas": len(g["arestas"]), "distanciaTotal": sum(e[2] for e in g["arestas"]),
            "nosIsolados": sum(n not in inc for n in g["nos"])}


handlers = {
    "grafo.criar": grafo_criar, "grafo.listar": grafo_listar, "no.criar": no_criar, "no.listar": no_listar,
    "aresta.criar": aresta_criar, "aresta.listar": aresta_listar, "rota.minima": rota_minima, "rota.restrita": rota_restrita,
    "rota.validar": rota_validar, "rota.alternativas": rota_alternativas, "grafo.relatorio": grafo_relatorio,
}
