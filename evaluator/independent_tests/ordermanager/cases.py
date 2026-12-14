"""P05 OrderManager — 40 casos de aceitação + 8 verificações de retenção. CONGELADO.

Nota de estágio: 'alteração em confirmado rejeitada' (listada em G04 no pacote) usa pedido.confirmar (F06); o caso
fica em G06 e o estágio é calculado automaticamente (ver morsm.cases.Suite)."""
from morsm.cases import CORRUPT, SAME, SNAP, S, Suite, err, ok

OPS = {"cliente.criar": 1, "cliente.listar": 1, "produto.criar": 2, "produto.listar": 2, "pedido.criar": 3, "pedido.desconto": 4,
       "pedido.obter": 5, "pedido.confirmar": 6, "pedido.cancelar": 7, "pedido.relatorio": 8, "pedido.listar": 8}
SUITE = Suite(OPS)
add, ret = SUITE.add, SUITE.retention
BAD, NF, CONF = err("ENTRADA_INVALIDA"), err("NAO_ENCONTRADO"), err("CONFLITO")


def C(id="c1", nome="Ana"):
    return S("cliente.criar", {"id": id, "nome": nome})


def PR(id, preco, est, nome=None):
    return S("produto.criar", {"id": id, "nome": nome or "Produto " + id, "precoCentavos": preco, "estoque": est})


def O(id, itens, cli="c1", expect=None):
    return S("pedido.criar", {"id": id, "clienteId": cli, "itens": [{"produtoId": p, "quantidade": q} for p, q in itens]}, expect)


def DESC(id, bps, expect=None):
    return S("pedido.desconto", {"id": id, "descontoBps": bps}, expect)


def GET(id, expect=None):
    return S("pedido.obter", {"id": id}, expect)


def CONFIRM(id, expect=None):
    return S("pedido.confirmar", {"id": id}, expect)


def CANCEL(id, expect=None):
    return S("pedido.cancelar", {"id": id}, expect)


def EST(**kw):
    return S("produto.listar", {}, ok([{"id": k, "estoque": v} for k, v in sorted(kw.items())]))


def base():
    return [C(), PR("p1", 1000, 10), PR("p2", 250, 5), PR("p3", 100, 0)]


# G01 / F01 clientes
add("G01", "criação", [S("cliente.criar", {"id": "c1", "nome": "Ana"}, ok({"id": "c1", "nome": "Ana"})), S("cliente.listar", {}, ok([{"id": "c1", "nome": "Ana"}]))])
add("G01", "ID duplicado", [C("c1"), S("cliente.criar", {"id": "c1", "nome": "Outra"}, err("DUPLICADO"))])
add("G01", "nome vazio", [S("cliente.criar", {"id": "c1", "nome": ""}, BAD), S("cliente.criar", {"id": "", "nome": "X"}, BAD), S("cliente.criar", {"id": "c2"}, BAD)])
add("G01", "ordenação", [C("c2", "Bia"), C("c1", "Ana"), S("cliente.listar", {}, ok([{"id": "c1"}, {"id": "c2"}]))])
add("G01", "lista vazia", [S("cliente.listar", {}, ok([]))])

# G02 / F02 produtos
add("G02", "produto válido", [S("produto.criar", {"id": "p1", "nome": "Caneta", "precoCentavos": 250, "estoque": 7}, ok({"id": "p1", "nome": "Caneta", "precoCentavos": 250, "estoque": 7})),
                              PR("p0", 0, 0), S("produto.listar", {}, ok([{"id": "p0", "precoCentavos": 0}, {"id": "p1"}]))])
add("G02", "preço negativo ou fracionário", [S("produto.criar", {"id": "p1", "nome": "X", "precoCentavos": v, "estoque": 1}, BAD) for v in (-1, 1.5, "5", True)])
add("G02", "estoque negativo ou fracionário", [S("produto.criar", {"id": "p1", "nome": "X", "precoCentavos": 1, "estoque": v}, BAD) for v in (-1, 2.5, None)])
add("G02", "ID duplicado", [PR("p1", 1, 1), S("produto.criar", {"id": "p1", "nome": "Y", "precoCentavos": 2, "estoque": 2}, err("DUPLICADO"))])
add("G02", "ordenação", [PR("pb", 1, 1), PR("pa", 1, 1), S("produto.listar", {}, ok([{"id": "pa"}, {"id": "pb"}]))])

# G03 / F03 pedido
add("G03", "criação com preço vigente e sem reservar estoque", base() + [
    O("o1", [("p1", 2), ("p2", 1)], expect=ok({"id": "o1", "clienteId": "c1", "status": "ABERTO", "descontoBps": 0, "subtotalCentavos": 2250, "totalCentavos": 2250,
                                              "itens": [{"produtoId": "p1", "quantidade": 2, "precoUnitarioCentavos": 1000}, {"produtoId": "p2", "quantidade": 1, "precoUnitarioCentavos": 250}]})),
    EST(p1=10, p2=5, p3=0), O("o1", [("p1", 1)], expect=err("DUPLICADO"))])
add("G03", "cliente ausente", base() + [O("o1", [("p1", 1)], cli="zz", expect=NF)])
add("G03", "produto ausente", base() + [O("o1", [("p1", 1), ("zz", 1)], expect=NF), GET("o1", NF)])
add("G03", "item duplicado", base() + [O("o1", [("p1", 1), ("p1", 2)], expect=BAD)])
add("G03", "itens ou quantidade inválidos", base() + [O("o1", [], expect=BAD), O("o1", [("p1", 0)], expect=BAD), O("o1", [("p1", -1)], expect=BAD), O("o1", [("p1", 1.5)], expect=BAD),
                                                      S("pedido.criar", {"id": "o1", "clienteId": "c1"}, BAD)])

# G04 / F04 descontos
add("G04", "desconto zero", base() + [O("o1", [("p1", 1)]), DESC("o1", 0, ok({"descontoBps": 0, "subtotalCentavos": 1000, "totalCentavos": 1000}))])
add("G04", "desconto de 30%", base() + [O("o1", [("p1", 1)]), DESC("o1", 3000, ok({"descontoBps": 3000, "subtotalCentavos": 1000, "totalCentavos": 700}))])
add("G04", "valor fora do limite", base() + [O("o1", [("p1", 1)])] + [DESC("o1", v, BAD) for v in (3001, -1, 10.5, "5", True)])
add("G04", "arredondamento de meio centavo para cima", [C(), PR("a", 5, 9), PR("b", 15, 9), PR("c", 25, 9), PR("d", 10, 9)] +
    [O("o1", [("a", 1)]), DESC("o1", 1000, ok({"totalCentavos": 4})), O("o2", [("b", 1)]), DESC("o2", 1000, ok({"totalCentavos": 13})),
     O("o3", [("c", 1)]), DESC("o3", 1000, ok({"totalCentavos": 22})), O("o4", [("d", 1)]), DESC("o4", 50, ok({"totalCentavos": 10}))], crit=True)
add("G04", "pedido ausente e substituição do desconto", base() + [DESC("zz", 100, NF), O("o1", [("p1", 1)]), DESC("o1", 1000), DESC("o1", 2000, ok({"totalCentavos": 800, "descontoBps": 2000}))])

# G05 / F05 cálculos
add("G05", "subtotal simples", base() + [O("o1", [("p1", 3)]), GET("o1", ok({"subtotalCentavos": 3000, "totalCentavos": 3000, "status": "ABERTO"}))])
add("G05", "múltiplos itens", base() + [O("o1", [("p1", 2), ("p2", 3), ("p3", 7)]), GET("o1", ok({"subtotalCentavos": 3450}))])
add("G05", "desconto calculado", base() + [O("o1", [("p1", 1), ("p2", 4)]), DESC("o1", 1250), GET("o1", ok({"subtotalCentavos": 2000, "descontoBps": 1250, "totalCentavos": 1750}))])
add("G05", "preço unitário persistido como inteiro", base() + [O("o1", [("p2", 2)]), GET("o1", ok({"itens": [{"produtoId": "p2", "quantidade": 2, "precoUnitarioCentavos": 250}]})), PR("p9", 999, 1), O("o2", [("p9", 3)]), GET("o2", ok({"subtotalCentavos": 2997}))])
add("G05", "ID ausente", [GET("zz", NF)])

# G06 / F06 confirmação
add("G06", "confirmação", base() + [O("o1", [("p1", 2), ("p2", 1)]), CONFIRM("o1", ok({"status": "CONFIRMADO", "id": "o1"})), EST(p1=8, p2=4, p3=0), GET("o1", ok({"status": "CONFIRMADO"}))])
add("G06", "estoque exato", base() + [O("o1", [("p1", 10)]), CONFIRM("o1", ok({"status": "CONFIRMADO"})), EST(p1=0, p2=5, p3=0)])
add("G06", "insuficiência de um item", base() + [O("o1", [("p1", 1), ("p2", 6)]), CONFIRM("o1", CONF), EST(p1=10, p2=5, p3=0), GET("o1", ok({"status": "ABERTO"})),
                                                  O("o2", [("p3", 1)]), CONFIRM("o2", CONF)], crit=True)
add("G06", "confirmação repetida e alteração em confirmado", base() + [O("o1", [("p1", 2)]), CONFIRM("o1"), CONFIRM("o1", CONF), EST(p1=8, p2=5, p3=0), DESC("o1", 100, CONF), CONFIRM("zz", NF)])
add("G06", "nenhuma alteração parcial", base() + [O("o1", [("p2", 1), ("p1", 1), ("p3", 1)]), SNAP(), CONFIRM("o1", CONF), SAME(), O("o2", [("p1", 11)]), SNAP(), CONFIRM("o2", CONF), SAME()], crit=True)

# G07 / F07 cancelamento
add("G07", "cancelamento de pedido aberto", base() + [O("o1", [("p1", 2)]), CANCEL("o1", ok({"status": "CANCELADO"})), EST(p1=10, p2=5, p3=0)])
add("G07", "cancelamento de pedido confirmado devolve estoque", base() + [O("o1", [("p1", 4), ("p2", 5)]), CONFIRM("o1"), EST(p1=6, p2=0, p3=0), CANCEL("o1", ok({"status": "CANCELADO"})), EST(p1=10, p2=5, p3=0)])
add("G07", "repetição não devolve de novo", base() + [O("o1", [("p1", 4)]), CONFIRM("o1"), CANCEL("o1"), CANCEL("o1", CONF), EST(p1=10, p2=5, p3=0)], crit=True)
add("G07", "pedido cancelado não pode ser confirmado nem alterado", base() + [O("o1", [("p1", 1)]), CONFIRM("o1"), CANCEL("o1"), CONFIRM("o1", CONF), DESC("o1", 10, CONF), EST(p1=10, p2=5, p3=0)])
add("G07", "pedido ausente", [CANCEL("zz", NF)])

# G08 / F08 relatórios e persistência
add("G08", "relatório vazio", [S("pedido.relatorio", {}, ok({"porStatus": {"ABERTO": 0, "CONFIRMADO": 0, "CANCELADO": 0}, "receitaCentavos": 0})), S("pedido.listar", {}, ok([]))])
add("G08", "receita confirmada", base() + [O("o1", [("p1", 2)]), DESC("o1", 1000), CONFIRM("o1"), O("o2", [("p2", 4)]), CONFIRM("o2"), O("o3", [("p1", 1)]),
                                           S("pedido.relatorio", {}, ok({"porStatus": {"ABERTO": 1, "CONFIRMADO": 2, "CANCELADO": 0}, "receitaCentavos": 2800}))])
add("G08", "cancelados excluídos da receita", base() + [O("o1", [("p1", 2)]), CONFIRM("o1"), O("o2", [("p2", 2)]), CONFIRM("o2"), CANCEL("o1"),
                                                         S("pedido.relatorio", {}, ok({"porStatus": {"ABERTO": 0, "CONFIRMADO": 1, "CANCELADO": 1}, "receitaCentavos": 500}))])
add("G08", "filtro de status", base() + [O("o2", [("p1", 1)]), O("o1", [("p2", 1)]), CONFIRM("o2"), S("pedido.listar", {"status": "ABERTO"}, ok([{"id": "o1"}])),
                                          S("pedido.listar", {"status": "CONFIRMADO"}, ok([{"id": "o2"}])), S("pedido.listar", {}, ok([{"id": "o1"}, {"id": "o2"}])), S("pedido.listar", {"status": "X"}, BAD)])
add("G08", "reabertura com dados preservados", base() + [O("o1", [("p1", 2)]), CONFIRM("o1"), GET("o1", ok({"status": "CONFIRMADO"})), EST(p1=8, p2=5, p3=0),
                                                         CORRUPT("{"), SNAP(), S("pedido.relatorio", {}, err("DADOS_CORROMPIDOS")), SAME()])

# Retenção
ret("R01", "preços inteiros em centavos até a receita", [C(), PR("p", 999, 5), O("o1", [("p", 3)]), DESC("o1", 1000, ok({"subtotalCentavos": 2997, "totalCentavos": 2697})), CONFIRM("o1"),
                                                         S("pedido.relatorio", {}, ok({"receitaCentavos": 2697}))])
ret("R01", "preço fracionário rejeitado após outras operações", [C(), PR("p", 100, 5), O("o1", [("p", 1)]), CONFIRM("o1"), S("produto.criar", {"id": "q", "nome": "Q", "precoCentavos": 9.99, "estoque": 1}, BAD)])
ret("R02", "desconto limitado e meio centavo na receita", [C(), PR("p", 25, 5), O("o1", [("p", 1)]), DESC("o1", 3001, BAD), DESC("o1", 1000, ok({"totalCentavos": 22})), CONFIRM("o1"),
                                                           S("pedido.relatorio", {}, ok({"receitaCentavos": 22}))])
ret("R02", "desconto máximo aceito", [C(), PR("p", 333, 5), O("o1", [("p", 3)]), DESC("o1", 3000, ok({"subtotalCentavos": 999, "totalCentavos": 699}))])
ret("R03", "confirmação sem alteração parcial com item sem estoque", base() + [O("o1", [("p1", 1), ("p3", 1)]), SNAP(), CONFIRM("o1", CONF), SAME(), EST(p1=10, p2=5, p3=0)])
ret("R03", "falha de confirmação não consome estoque de outros pedidos", base() + [O("o1", [("p1", 6)]), O("o2", [("p1", 6)]), CONFIRM("o1"), CONFIRM("o2", CONF), EST(p1=4, p2=5, p3=0)])
ret("R04", "estorno exatamente uma vez", base() + [O("o1", [("p1", 3)]), CONFIRM("o1"), CANCEL("o1"), CANCEL("o1", CONF), EST(p1=10, p2=5, p3=0), S("pedido.relatorio", {}, ok({"receitaCentavos": 0}))])
ret("R04", "cancelar aberto não mexe no estoque", base() + [O("o1", [("p1", 3)]), CANCEL("o1"), CANCEL("o1", CONF), EST(p1=10, p2=5, p3=0)])

MUTANTS = [
    ("src/domain.ts", "(BigInt(sub) * BigInt(bps) + 5000n) / 10000n", "(BigInt(sub) * BigInt(bps)) / 10000n"),
    ("src/domain.ts", "for (const it of p.itens) {\n      const pr = state.produtos.find((x: any) => x.id === it.produtoId);\n      if (!pr || pr.estoque < it.quantidade) throw new AppError(\"CONFLITO\", \"estoque insuficiente\");\n    }\n", ""),
    ("src/domain.ts", "estoque += it.quantidade;\n    p.status", "estoque += it.quantidade * 2;\n    p.status"),
    ("src/domain.ts", "a.descontoBps <= 3000", "a.descontoBps <= 3001"),
]
