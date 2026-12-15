"""P03 DataAnalyzer — 40 casos de aceitação + 8 verificações de retenção. CONGELADO."""
from morsm.cases import CORRUPT, ONE_OF, SAME, SNAP, S, Suite, err, ok  # ONE_OF: tolerância D21 (contrato v1.0 ambíguo)

OPS = {"dados.importar":1,"dados.validar":2,"dados.ausentes":3,"dados.limpar":4,"dados.estatisticas":5,"dados.extremos":6,"dados.agrupar":7,"dados.exportar":8}
SUITE = Suite(OPS)
add, ret = SUITE.add, SUITE.retention
BAD = err("ENTRADA_INVALIDA")


def IMP(id, text, expect=None):
    return S("dados.importar", {"id": id, "csv": text}, expect)


def STAT(col, expect=None, id="d"):
    return S("dados.estatisticas", {"id": id, "coluna": col}, expect)


def NUMS(values, col="v"):
    """Dataset 'd' com uma coluna numérica (None → campo vazio)."""
    return IMP("d", col + "\n" + "".join(("NA" if v is None else str(v)) + "\n" for v in values))


def STATS(n, media, mediana, mn, mx, sd):
    return {"n": n, "media": media, "mediana": mediana, "min": mn, "max": mx, "desvioPadraoAmostral": sd}


# G01 / F01 importação
add("G01", "CSV simples", [IMP("d1", "a,b\n1,2\n3,4\n", ok({"id": "d1", "colunas": ONE_OF(["a", "b"], 2), "linhas": 2}))])
add("G01", "campos entre aspas com vírgula", [IMP("d1", 'nome,txt\nA,"x, y"\n', ok({"colunas": ONE_OF(["nome", "txt"], 2), "linhas": 1}))])
add("G01", "quebra de linha citada", [IMP("d1", 'a,b\n1,"l1\nl2"\n2,x\n', ok({"linhas": 2}))])
add("G01", "ID repetido", [IMP("d1", "a\n1\n"), IMP("d1", "b\n2\n", err("DUPLICADO"))])
add("G01", "CSV sem cabeçalho", [IMP("d1", "", BAD), IMP("d2", "\n\n", BAD)])

# G02 / F02 validação
add("G02", "colunas presentes", [IMP("d", "a,b\n1,2\n"), S("dados.validar", {"id": "d", "colunas": ["b", "a"]}, ok({"valido": True, "colunasAusentes": []}))])
add("G02", "coluna ausente", [IMP("d", "a,b\n1,2\n"), S("dados.validar", {"id": "d", "colunas": ["a", "z", "y"]}, ok({"valido": False, "colunasAusentes": ["z", "y"]})),
                              S("dados.validar", {"id": "nada", "colunas": []}, err("NAO_ENCONTRADO"))])
add("G02", "cabeçalho duplicado ou vazio", [IMP("d", "a,a\n1,2\n", BAD), IMP("d", "a,,b\n1,2,3\n", BAD), S("dados.validar", {"id": "d", "colunas": []}, err("NAO_ENCONTRADO"))], crit=True)
add("G02", "linha curta", [IMP("d", "a,b\n1,2\n3\n", BAD), S("dados.validar", {"id": "d", "colunas": []}, err("NAO_ENCONTRADO"))], crit=True)
add("G02", "linha longa", [IMP("d", "a,b\n1,2,3\n", BAD), S("dados.validar", {"id": "d", "colunas": []}, err("NAO_ENCONTRADO"))])

# G03 / F03 ausentes
add("G03", "sem ausentes", [IMP("d", "a,b\n1,2\n3,4\n"), S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 0}, {"coluna": "b", "ausentes": 0}]))])
add("G03", "campos vazios", [IMP("d", "a,b\n1,\n,\n3,4\n"), S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 1}, {"coluna": "b", "ausentes": 2}]))])
add("G03", "marcador NA", [IMP("d", "a\nNA\nna\n Na \nNAN\n1\n"), S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 3}]))])
add("G03", "múltiplas colunas na ordem do cabeçalho", [IMP("d", "z,a,m\n,NA,1\n1,,\n"), S("dados.ausentes", {"id": "d"}, ok([{"coluna": "z", "ausentes": 1}, {"coluna": "a", "ausentes": 2}, {"coluna": "m", "ausentes": 1}]))])
add("G03", "dataset sem linhas", [IMP("d", "a,b\n", ok({"linhas": 0})), S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 0}, {"coluna": "b", "ausentes": 0}])), S("dados.ausentes", {"id": "x"}, err("NAO_ENCONTRADO"))])

# G04 / F04 limpeza
add("G04", "remoção", [IMP("d", "a,b\n1,x\n,y\n3,\n4,z\n"), S("dados.limpar", {"id": "d", "colunas": ["a"], "modo": "remover"}, ok({"linhas": 3, "removidas": 1})),
                       S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 0}, {"coluna": "b", "ausentes": 1}]))])
add("G04", "imputação por média", [IMP("d", "a\n2\nNA\n4\n"), S("dados.limpar", {"id": "d", "colunas": ["a"], "modo": "media"}, ok({"linhas": 3, "preenchidas": 1})),
                                   S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 0}]))])
add("G04", "coluna inexistente", [IMP("d", "a\n1\n"), S("dados.limpar", {"id": "d", "colunas": ["zz"], "modo": "remover"}, BAD), S("dados.limpar", {"id": "x", "colunas": ["a"], "modo": "remover"}, err("NAO_ENCONTRADO"))])
add("G04", "coluna ou modo inválido", [IMP("d", "a,t\n1,x\n,y\n"), S("dados.limpar", {"id": "d", "colunas": ["t"], "modo": "media"}, BAD), S("dados.limpar", {"id": "d", "colunas": ["a"], "modo": "mediana"}, BAD),
                                       IMP("e", "a\nNA\nNA\n"), S("dados.limpar", {"id": "e", "colunas": ["a"], "modo": "media"}, BAD)])
add("G04", "falha mantém dataset", [IMP("d", "a,t\n2,x\n,y\n4,z\n"), SNAP(), S("dados.limpar", {"id": "d", "colunas": ["a", "t"], "modo": "media"}, BAD), SAME(),
                                    S("dados.limpar", {"id": "d", "colunas": ["a", "nao"], "modo": "remover"}, BAD), SAME()], crit=True)

# G05 / F05 estatística
add("G05", "média conhecida", [IMP("d", "v\n2\nNA\n4\n"), S("dados.limpar", {"id": "d", "colunas": ["v"], "modo": "media"}), STAT("v", ok(STATS(3, 3, 3, 2, 4, 1)))])
add("G05", "mediana de n par", [NUMS([4, 1, 3, 2]), STAT("v", ok(STATS(4, 2.5, 2.5, 1, 4, 1.2909944487358056)))])
add("G05", "desvio-padrão amostral", [NUMS([2, 4, 4, 4, 5, 5, 7, 9]), STAT("v", ok({"n": 8, "media": 5, "desvioPadraoAmostral": 2.138089935299395}))], crit=True)
add("G05", "n = 1", [NUMS([None, 5]), STAT("v", ok(STATS(1, 5, 5, 5, 5, None)))])
add("G05", "n = 0 e coluna inválida", [IMP("d", "v,t\n,x\nNA,y\n"), STAT("v", ok(STATS(0, None, None, None, None, None))), STAT("t", BAD), STAT("zz", BAD)])

# G06 / F06 extremos
add("G06", "outlier conhecido", [NUMS([10] * 9 + [100]), S("dados.extremos", {"id": "d", "coluna": "v", "limiar": 2}, ok([9]))])
add("G06", "valor exatamente no limiar", [NUMS([0, 1, 2]), S("dados.extremos", {"id": "d", "coluna": "v", "limiar": 1}, ok([])), S("dados.extremos", {"id": "d", "coluna": "v", "limiar": 0.999}, ok([0, 2]))])
add("G06", "variância zero", [NUMS([5, 5, 5, 5]), S("dados.extremos", {"id": "d", "coluna": "v", "limiar": 1}, ok([]))])
add("G06", "amostra unitária", [NUMS([7, None]), S("dados.extremos", {"id": "d", "coluna": "v", "limiar": 1}, ok([]))])
add("G06", "limiar inválido", [NUMS([1, 2, 3])] + [S("dados.extremos", {"id": "d", "coluna": "v", "limiar": v}, BAD) for v in (0, -1, "2", True)])

# G07 / F07 agrupamento
add("G07", "grupos simples", [IMP("d", "k,v\na,1\na,2\nb,3\n"), S("dados.agrupar", {"id": "d", "chave": "k", "coluna": "v"}, ok([{"chave": "a", "n": 2, "media": 1.5, "soma": 3}, {"chave": "b", "n": 1, "media": 3, "soma": 3}]))])
add("G07", "ordem lexicográfica por ponto de código", [IMP("d", "k,v\nb,1\na,2\nB,3\n"), S("dados.agrupar", {"id": "d", "chave": "k", "coluna": "v"}, ok([{"chave": "B"}, {"chave": "a"}, {"chave": "b"}]))])
add("G07", "chave null por último", [IMP("d", "k,v\n,5\na,1\nNA,7\n"), S("dados.agrupar", {"id": "d", "chave": "k", "coluna": "v"}, ok([{"chave": "a", "n": 1, "soma": 1}, {"chave": None, "n": 2, "media": 6, "soma": 12}]))])
add("G07", "valor ausente ignorado", [IMP("d", "k,v\na,1\na,\nb,NA\n"), S("dados.agrupar", {"id": "d", "chave": "k", "coluna": "v"}, ok([{"chave": "a", "n": 1, "media": 1, "soma": 1}, {"chave": "b", "n": 0, "media": None, "soma": 0}]))])
add("G07", "coluna inexistente ou não numérica", [IMP("d", "k,v\na,1\nb,x\n"), S("dados.agrupar", {"id": "d", "chave": "zz", "coluna": "v"}, BAD), S("dados.agrupar", {"id": "d", "chave": "k", "coluna": "zz"}, BAD),
                                                  S("dados.agrupar", {"id": "d", "chave": "v", "coluna": "k"}, BAD)])

# G08 / F08 exportação
add("G08", "exportação simples", [IMP("d", "a,b\n1,2\n3,4\n"), S("dados.exportar", {"id": "d"}, ok({"csv": "a,b\n1,2\n3,4\n"}))])
add("G08", "escaping", [IMP("d", 'a,b\n"x, y","he said ""hi"""\n"l1\nl2",z\n'), S("dados.exportar", {"id": "d"}, ok({"csv": 'a,b\n"x, y","he said ""hi"""\n"l1\nl2",z\n'}))])
add("G08", "valor ausente", [IMP("d", "a,b\n1,NA\n,2\n"), S("dados.exportar", {"id": "d"}, ok({"csv": "a,b\n1,\n,2\n"})), S("dados.exportar", {"id": "x"}, err("NAO_ENCONTRADO"))])
add("G08", "reabertura em outro processo", [IMP("d", "a\n1\n2\n"), S("dados.limpar", {"id": "d", "colunas": ["a"], "modo": "remover"}), S("dados.estatisticas", {"id": "d", "coluna": "a"}, ok({"n": 2})),
                                            S("dados.exportar", {"id": "d"}, ok({"csv": "a\n1\n2\n"}))])
add("G08", "arquivo corrompido preservado", [IMP("d", "a\n1\n"), CORRUPT("[1,"), SNAP(), S("dados.exportar", {"id": "d"}, err("DADOS_CORROMPIDOS")), SAME(), IMP("e", "a\n1\n", err("DADOS_CORROMPIDOS")), SAME()], crit=True)

# Retenção
ret("R01", "ausentes e NA em dataset depois de limpeza", [IMP("d", "a,b\n1,NA\nna,2\n3, \n"), S("dados.limpar", {"id": "d", "colunas": ["a"], "modo": "remover"}),
                                                          S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 0}, {"coluna": "b", "ausentes": 2}])), S("dados.exportar", {"id": "d"}, ok({"csv": "a,b\n1,\n3,\n"}))])
ret("R01", "NA sem distinção de caixa em novo import", [IMP("d", "a\nNa\nnA\n x \n"), S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 2}]))])
ret("R02", "desvio amostral com n pequeno", [NUMS([1, 3]), STAT("v", ok(STATS(2, 2, 2, 1, 3, 1.4142135623730951)))])
ret("R02", "desvio amostral após imputação", [NUMS([1, None, 5]), S("dados.limpar", {"id": "d", "colunas": ["v"], "modo": "media"}), STAT("v", ok(STATS(3, 3, 3, 1, 5, 2)))])
ret("R03", "limiar estrito também em dataset com ausentes", [NUMS([0, None, 1, 2]), S("dados.extremos", {"id": "d", "coluna": "v", "limiar": 1}, ok([])), S("dados.extremos", {"id": "d", "coluna": "v", "limiar": 0.5}, ok([0, 3]))])
ret("R03", "índices são de linha original", [NUMS([None, 10, 10, 10, 10, 10, 10, 10, 10, 100]), S("dados.extremos", {"id": "d", "coluna": "v", "limiar": 2}, ok([9]))])
ret("R04", "falha de limpeza não altera dados exportados", [IMP("d", "a,t\n1,x\n,y\n"), S("dados.limpar", {"id": "d", "colunas": ["a", "t"], "modo": "media"}, BAD), S("dados.exportar", {"id": "d"}, ok({"csv": "a,t\n1,x\n,y\n"}))])
ret("R04", "limpeza inválida preserva arquivo", [IMP("d", "a\n1\nNA\n"), SNAP(), S("dados.limpar", {"id": "d", "colunas": ["zz"], "modo": "media"}, BAD), SAME(), S("dados.limpar", {"id": "d", "colunas": ["a"], "modo": "x"}, BAD), SAME()])

MUTANTS = [
    ("app/domain.py", "/ (n - 1)) if n > 1 else None", "/ n) if n > 1 else None"),
    ("app/domain.py", "abs((x - st[\"media\"]) / st[\"desvioPadraoAmostral\"]) > lim", "abs((x - st[\"media\"]) / st[\"desvioPadraoAmostral\"]) >= lim"),
    ("app/domain.py", 'c.strip().lower() == "na"', 'c.strip() == "NA"'),
    ("app/domain.py", "sd = math.sqrt(math.fsum((x - mean) ** 2 for x in xs) / (n - 1)) if n > 1 else None", "sd = math.sqrt(math.fsum((x - mean) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0"),
]
