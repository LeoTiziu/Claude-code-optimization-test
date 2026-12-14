"""P01 StockManager — 40 casos de aceitação (5 por requisito) + 8 verificações de retenção. CONGELADO."""
from morsm.cases import CORRUPT, SAME, SNAP, S, Suite, err, ok

OPS = {"produto.criar":1,"produto.listar":2,"produto.obter":2,"produto.atualizar":3,"estoque.entrada":4,"estoque.saida":5,"estoque.alertas":6,"estoque.relatorio":7,"estoque.historico":8,"estoque.exportar":8}
SUITE = Suite(OPS)
add, ret = SUITE.add, SUITE.retention


def P(id, sku, nome="Caneta", cat="papelaria", preco=250, minimo=0):
    return S("produto.criar", {"id": id, "sku": sku, "nome": nome, "categoria": cat, "precoCentavos": preco, "minimo": minimo})


def IN(mid, pid, q):
    return S("estoque.entrada", {"id": mid, "produtoId": pid, "quantidade": q})


def OUT(mid, pid, q):
    return S("estoque.saida", {"id": mid, "produtoId": pid, "quantidade": q})


def QTD(pid, q):
    return S("produto.obter", {"id": pid}, ok({"quantidade": q}))


# G01 / F01 cadastro
add("G01", "produto válido", [S("produto.criar", {"id": "p1", "sku": " ab-1 ", "nome": "Caneta", "categoria": "papelaria", "precoCentavos": 250, "minimo": 5},
                               ok({"id": "p1", "sku": "AB-1", "nome": "Caneta", "categoria": "papelaria", "precoCentavos": 250, "quantidade": 0, "minimo": 5}))])
add("G01", "SKU duplicado após normalização", [P("p1", "abc"), S("produto.criar", {"id": "p2", "sku": " ABC ", "nome": "X", "categoria": "c", "precoCentavos": 1, "minimo": 0}, err("DUPLICADO"))], crit=True)
add("G01", "ID duplicado", [P("p1", "aaa"), S("produto.criar", {"id": "p1", "sku": "bbb", "nome": "X", "categoria": "c", "precoCentavos": 1, "minimo": 0}, err("DUPLICADO"))])
add("G01", "preço inválido", [S("produto.criar", {"id": "p1", "sku": "aaa", "nome": "X", "categoria": "c", "precoCentavos": v, "minimo": 0}, err("ENTRADA_INVALIDA")) for v in (-1, 1.5, "10", True)])
add("G01", "mínimo inválido", [S("produto.criar", {"id": "p1", "sku": "aaa", "nome": "X", "categoria": "c", "precoCentavos": 1, "minimo": v}, err("ENTRADA_INVALIDA")) for v in (-1, 2.5, None)])

# G02 / F02 consulta
add("G02", "lista vazia", [S("produto.listar", {}, ok([]))])
add("G02", "busca por nome", [P("p2", "k-2", "Lápis Preto"), P("p1", "k-1", "Caneta Azul"), P("p3", "k-3", "caneta Vermelha"),
                              S("produto.listar", {"busca": "CANETA"}, ok([{"id": "p1"}, {"id": "p3"}]))])
add("G02", "busca por SKU", [P("p1", "xy-01", "Alfa"), P("p2", "ab-02", "Beta"), S("produto.listar", {"busca": "Y-0"}, ok([{"id": "p1"}]))])
add("G02", "filtros combinados", [P("p1", "a-1", "Caneta", "Papelaria"), P("p2", "a-2", "Caneta", "Escritorio"), P("p3", "a-3", "Régua", "papelaria"),
                                   S("produto.listar", {"categoria": "PAPELARIA", "busca": "caneta"}, ok([{"id": "p1"}])),
                                   S("produto.listar", {"categoria": "papelaria"}, ok([{"id": "p1"}, {"id": "p3"}]))])
add("G02", "ID inexistente", [S("produto.obter", {"id": "zz"}, err("NAO_ENCONTRADO")), P("p1", "aaa"), S("produto.obter", {"id": "p1"}, ok({"id": "p1", "sku": "AAA"}))])

# G03 / F03 atualização
add("G03", "alteração válida", [P("p1", "aaa", "Velho", "c", 100, 1),
                                S("produto.atualizar", {"id": "p1", "campos": {"nome": "Novo", "precoCentavos": 300}}, ok({"nome": "Novo", "precoCentavos": 300, "sku": "AAA", "quantidade": 0, "minimo": 1})),
                                S("produto.obter", {"id": "p1"}, ok({"nome": "Novo", "precoCentavos": 300}))])
add("G03", "campo desconhecido", [P("p1", "aaa"), S("produto.atualizar", {"id": "p1", "campos": {"cor": "azul"}}, err("ENTRADA_INVALIDA"))])
add("G03", "tentativa de mudar SKU", [P("p1", "aaa"), S("produto.atualizar", {"id": "p1", "campos": {"sku": "zzz"}}, err("ENTRADA_INVALIDA")), S("produto.obter", {"id": "p1"}, ok({"sku": "AAA"}))])
add("G03", "preço inválido", [P("p1", "aaa"), S("produto.atualizar", {"id": "p1", "campos": {"precoCentavos": -5}}, err("ENTRADA_INVALIDA"))])
add("G03", "falha mantém estado", [P("p1", "aaa", "Original", "c", 100), S("produto.atualizar", {"id": "p1", "campos": {"nome": "Outro", "precoCentavos": -1}}, err("ENTRADA_INVALIDA")),
                                   S("produto.obter", {"id": "p1"}, ok({"nome": "Original", "precoCentavos": 100}))], crit=True)

# G04 / F04 entrada
add("G04", "entrada simples", [P("p1", "aaa"), S("estoque.entrada", {"id": "m1", "produtoId": "p1", "quantidade": 10}, ok({"id": "m1", "produtoId": "p1", "tipo": "entrada", "quantidade": 10})), QTD("p1", 10)])
add("G04", "entradas acumuladas", [P("p1", "aaa"), IN("m1", "p1", 5), IN("m2", "p1", 7), QTD("p1", 12)])
add("G04", "produto ausente", [S("estoque.entrada", {"id": "m1", "produtoId": "zz", "quantidade": 1}, err("NAO_ENCONTRADO"))])
add("G04", "quantidade inválida", [P("p1", "aaa")] + [S("estoque.entrada", {"id": "m1", "produtoId": "p1", "quantidade": v}, err("ENTRADA_INVALIDA")) for v in (0, -1, 1.5, "3", True)] + [QTD("p1", 0)])
add("G04", "movimento duplicado", [P("p1", "aaa"), IN("m1", "p1", 3), S("estoque.entrada", {"id": "m1", "produtoId": "p1", "quantidade": 4}, err("DUPLICADO")), QTD("p1", 3)])

# G05 / F05 saída
add("G05", "saída parcial", [P("p1", "aaa"), IN("m1", "p1", 10), S("estoque.saida", {"id": "m2", "produtoId": "p1", "quantidade": 4}, ok({"id": "m2", "tipo": "saida", "quantidade": 4})), QTD("p1", 6)])
add("G05", "saída igual ao saldo", [P("p1", "aaa"), IN("m1", "p1", 10), OUT("m2", "p1", 10), QTD("p1", 0)])
add("G05", "saída excessiva", [P("p1", "aaa"), IN("m1", "p1", 10), S("estoque.saida", {"id": "m2", "produtoId": "p1", "quantidade": 11}, err("CONFLITO")), QTD("p1", 10)], crit=True)
add("G05", "quantidade negativa", [P("p1", "aaa"), IN("m1", "p1", 10), S("estoque.saida", {"id": "m2", "produtoId": "p1", "quantidade": -3}, err("ENTRADA_INVALIDA"))])
add("G05", "falha não altera histórico", [P("p1", "aaa"), IN("m1", "p1", 2), SNAP(), S("estoque.saida", {"id": "m2", "produtoId": "p1", "quantidade": 3}, err("CONFLITO")), SAME(),
                                         S("estoque.saida", {"id": "m3", "produtoId": "zz", "quantidade": 1}, err("NAO_ENCONTRADO")), SAME()])

# G06 / F06 alertas
add("G06", "igual ao mínimo", [P("p1", "aaa", minimo=5), IN("m1", "p1", 5), S("estoque.alertas", {}, ok([{"id": "p1", "quantidade": 5}]))])
add("G06", "abaixo do mínimo", [P("p1", "aaa", minimo=5), IN("m1", "p1", 2), S("estoque.alertas", {}, ok([{"id": "p1"}]))])
add("G06", "acima do mínimo", [P("p1", "aaa", minimo=5), IN("m1", "p1", 6), S("estoque.alertas", {}, ok([]))])
add("G06", "atualização do mínimo", [P("p1", "aaa", minimo=1), IN("m1", "p1", 5), S("estoque.alertas", {}, ok([])),
                                     S("produto.atualizar", {"id": "p1", "campos": {"minimo": 10}}), S("estoque.alertas", {}, ok([{"id": "p1"}]))])
add("G06", "ordenação e estoque zero", [P("p3", "ccc"), P("p1", "aaa"), P("p2", "bbb", minimo=0), S("estoque.alertas", {}, ok([{"id": "p1", "quantidade": 0}, {"id": "p2"}, {"id": "p3"}]))])

# G07 / F07 relatório
add("G07", "estoque vazio", [S("estoque.relatorio", {}, ok({"totalCentavos": 0, "porCategoria": []}))])
add("G07", "cálculo individual", [P("p1", "aaa", preco=250, cat="a"), IN("m1", "p1", 3), S("estoque.relatorio", {}, ok({"totalCentavos": 750, "porCategoria": [{"categoria": "a", "totalCentavos": 750}]}))])
add("G07", "soma por categoria", [P("p1", "aaa", preco=100, cat="a"), P("p2", "bbb", preco=50, cat="a"), IN("m1", "p1", 2), IN("m2", "p2", 4),
                                  S("estoque.relatorio", {}, ok({"totalCentavos": 400, "porCategoria": [{"categoria": "a", "totalCentavos": 400}]}))])
add("G07", "múltiplas categorias ordenadas", [P("p1", "aaa", preco=10, cat="b"), P("p2", "bbb", preco=20, cat="a"), IN("m1", "p1", 1), IN("m2", "p2", 1),
                                              S("estoque.relatorio", {}, ok({"totalCentavos": 30, "porCategoria": [{"categoria": "a", "totalCentavos": 20}, {"categoria": "b", "totalCentavos": 10}]}))])
add("G07", "zero em estoque", [P("p1", "aaa", preco=999, cat="z"), S("estoque.relatorio", {}, ok({"totalCentavos": 0, "porCategoria": [{"categoria": "z", "totalCentavos": 0}]}))])

# G08 / F08 exportação e histórico
add("G08", "histórico ordenado", [P("p1", "aaa"), IN("m1", "p1", 5), OUT("m2", "p1", 2), IN("m3", "p1", 1),
                                  S("estoque.historico", {}, ok([{"id": "m1", "tipo": "entrada", "quantidade": 5}, {"id": "m2", "tipo": "saida", "quantidade": 2}, {"id": "m3", "tipo": "entrada", "quantidade": 1}]))])
add("G08", "filtro por produto", [P("p1", "aaa"), P("p2", "bbb"), IN("m1", "p1", 5), IN("m2", "p2", 1), IN("m3", "p1", 1),
                                  S("estoque.historico", {"produtoId": "p1"}, ok([{"id": "m1"}, {"id": "m3"}])), S("estoque.historico", {"produtoId": "zz"}, err("NAO_ENCONTRADO"))])
add("G08", "CSV com aspas e vírgulas", [S("produto.criar", {"id": "p2", "sku": "b-1", "nome": 'Parafuso "M6", inox', "categoria": "fix", "precoCentavos": 15, "minimo": 2}), P("p1", "a-1", "Prego", "fix", 5, 0), IN("m1", "p1", 3),
                                        S("estoque.exportar", {}, ok({"csv": 'id,sku,nome,categoria,precoCentavos,quantidade,minimo\np1,A-1,Prego,fix,5,3,0\np2,B-1,"Parafuso ""M6"", inox",fix,15,0,2\n'}))])
add("G08", "reabertura em outro processo", [P("p1", "aaa"), IN("m1", "p1", 4), S("produto.obter", {"id": "p1"}, ok({"quantidade": 4})), S("estoque.historico", {}, ok([{"id": "m1"}])),
                                            S("estoque.exportar", {}, ok({"csv": "id,sku,nome,categoria,precoCentavos,quantidade,minimo\np1,AAA,Caneta,papelaria,250,4,0\n"}))])
add("G08", "arquivo corrompido preservado", [P("p1", "aaa"), CORRUPT("{truncado"), SNAP(), S("produto.listar", {}, err("DADOS_CORROMPIDOS")), SAME(),
                                             S("estoque.entrada", {"id": "m1", "produtoId": "p1", "quantidade": 1}, err("DADOS_CORROMPIDOS")), SAME()], crit=True)

# Retenção (fora dos 40)
ret("R01", "SKU único normalizado após atualização e movimentos", [P("p1", "k1"), S("produto.atualizar", {"id": "p1", "campos": {"nome": "Z"}}), IN("m1", "p1", 2),
                                                                S("produto.criar", {"id": "p2", "sku": "K1 ", "nome": "X", "categoria": "c", "precoCentavos": 1, "minimo": 0}, err("DUPLICADO"))])
ret("R01", "SKU não pode ser alterado nem reutilizado", [P("p1", "k1"), P("p2", "k2"), S("produto.atualizar", {"id": "p2", "campos": {"sku": "k1"}}, err("ENTRADA_INVALIDA")),
                                                        S("produto.criar", {"id": "p3", "sku": "k1", "nome": "X", "categoria": "c", "precoCentavos": 1, "minimo": 0}, err("DUPLICADO"))])
ret("R02", "saldo nunca negativo após sequência", [P("p1", "aaa"), IN("m1", "p1", 3), OUT("m2", "p1", 2), S("estoque.saida", {"id": "m3", "produtoId": "p1", "quantidade": 2}, err("CONFLITO")), QTD("p1", 1)])
ret("R02", "quantidades inteiras em todas as operações", [P("p1", "aaa"), S("estoque.entrada", {"id": "m1", "produtoId": "p1", "quantidade": 1.5}, err("ENTRADA_INVALIDA")),
                                                         IN("m2", "p1", 2), S("estoque.saida", {"id": "m3", "produtoId": "p1", "quantidade": 0.5}, err("ENTRADA_INVALIDA")), QTD("p1", 2)])
ret("R03", "valor em centavos inteiros no relatório após atualização", [P("p1", "aaa", preco=100, cat="a"), S("produto.atualizar", {"id": "p1", "campos": {"precoCentavos": 199}}), IN("m1", "p1", 3),
                                                                       S("estoque.relatorio", {}, ok({"totalCentavos": 597}))])
ret("R03", "preço decimal rejeitado também na atualização", [P("p1", "aaa"), S("produto.atualizar", {"id": "p1", "campos": {"precoCentavos": 1.99}}, err("ENTRADA_INVALIDA")),
                                                            S("produto.criar", {"id": "p2", "sku": "bbb", "nome": "X", "categoria": "c", "precoCentavos": 0.5, "minimo": 0}, err("ENTRADA_INVALIDA"))])
ret("R04", "arquivo inválido não é sobrescrito por movimentação", [P("p1", "aaa"), IN("m1", "p1", 1), CORRUPT("lixo"), SNAP(),
                                                                   S("estoque.saida", {"id": "m2", "produtoId": "p1", "quantidade": 1}, err("DADOS_CORROMPIDOS")), SAME()])
ret("R04", "histórico preservado após operação rejeitada", [P("p1", "aaa"), IN("m1", "p1", 2), S("estoque.saida", {"id": "m2", "produtoId": "p1", "quantidade": 5}, err("CONFLITO")),
                                                           S("estoque.historico", {}, ok([{"id": "m1"}]))])

MUTANTS = [
    ("src/domain.ts", 'if (a.quantidade > p.quantidade) throw new AppError("CONFLITO", "saldo insuficiente");', ""),
    ("src/domain.ts", "const normSku = (s: string) => s.trim().toUpperCase();", "const normSku = (s: string) => s.trim();"),
    ("src/domain.ts", "p.quantidade <= p.minimo", "p.quantidade < p.minimo"),
]
