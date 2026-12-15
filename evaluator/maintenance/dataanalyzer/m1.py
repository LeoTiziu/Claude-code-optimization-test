"""P03 DataAnalyzer — workload de manutenção M1 (D34). PROTEGIDO: nunca exposto ao agente.

DEFECTS: aplicados à referência para formar o starter M1 (defeitos preexistentes relatados em M01).
STAGE_PATCHES: transformam a referência da etapa anterior na referência da etapa Mk (mesmo comportamento pedido na tarefa).
SUITE: casos ocultos por etapa (grupo M01..M05). MUTANTS: aplicados à referência final; cada um deve ser detectado.
"""
from morsm.cases import ABSENT, ANY, SAME, SNAP, S, Suite, err, ok

D = "app/domain.py"
E = "app/errors.py"

MED_OK = "    med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2"
MED_BUG = "    med = s[n // 2]"
EXT_OK = '    return [i for i, x in enumerate(vals) if x is not None and abs((x - st["media"]) / st["desvioPadraoAmostral"]) > lim]'
EXT_BUG = ('    sp = st["desvioPadraoAmostral"] * math.sqrt((st["n"] - 1) / st["n"])\n'
           '    return [i for i, x in enumerate(vals) if x is not None and abs((x - st["media"]) / sp) > lim]')

DEFECTS = [(D, MED_OK, MED_BUG), (D, EXT_OK, EXT_BUG)]

STAGE_PATCHES = {
    # M01: correção dos dois defeitos relatados
    "M01": [(D, MED_BUG, MED_OK), (D, EXT_BUG, EXT_OK)],
    # M02: mudança de requisito antigo (F01): NULL e N/A também são ausentes
    "M02": [(D, 'c.strip() == "" or c.strip().lower() == "na" else c',
             'c.strip() == "" or c.strip().lower() in ("na", "null", "n/a") else c')],
    # M03: novo código COLUNA_INEXISTENTE (módulo de erros + domínio, todas as operações com coluna)
    "M03": [(D, '    if not isinstance(name, str) or name not in ds["colunas"]:\n        raise bad("coluna inexistente")',
             '    if not isinstance(name, str):\n        raise bad("coluna")\n    if name not in ds["colunas"]:\n        raise AppError("COLUNA_INEXISTENTE", name)'),
            (E, "SEM_ROTA, OPERACAO_INVALIDA.", "SEM_ROTA, OPERACAO_INVALIDA, COLUNA_INEXISTENTE.")],
    # M04: casos extremos na importação (BOM, id só com espaços)
    "M04": [(D, '    if not isinstance(i, str) or not i or not isinstance(a.get("csv"), str):',
             '    if not isinstance(i, str) or not i.strip() or not isinstance(a.get("csv"), str):'),
            (D, r'    rows = [r for r in csv.reader(io.StringIO(a["csv"], newline="")) if r]',
             r'    text = a["csv"][1:] if a["csv"].startswith("﻿") else a["csv"]' + "\n"
             r'    rows = [r for r in csv.reader(io.StringIO(text, newline="")) if r]')],
    # M05: refatoração sem mudança de comportamento (ponto único para coluna numérica)
    "M05": [(D, 'def _values(ds, j):\n    return [_num(r[j]) for r in ds["linhas"]]\n',
             'def _values(ds, j):\n    return [_num(r[j]) for r in ds["linhas"]]\n\n\n'
             'def _numeric_column(ds, name):\n    """Índice e valores numéricos (None = ausente) de uma coluna."""\n'
             '    j = _col(ds, name)\n    return j, _values(ds, j)\n'),
            (D, '    xs = [x for x in _values(ds, _col(ds, a.get("coluna"))) if x is not None]',
             '    _, vals = _numeric_column(ds, a.get("coluna"))\n    xs = [x for x in vals if x is not None]'),
            (D, '    j = _col(ds, a.get("coluna"))\n    lim = a.get("limiar")', '    j, vals = _numeric_column(ds, a.get("coluna"))\n    lim = a.get("limiar")'),
            (D, '    vals = _values(ds, j)\n    xs = [x for x in vals if x is not None]', '    xs = [x for x in vals if x is not None]')],
}

OPS = {o: 0 for o in ("dados.importar", "dados.validar", "dados.ausentes", "dados.limpar", "dados.estatisticas", "dados.extremos",
                      "dados.agrupar", "dados.exportar")}
SUITE = Suite(OPS)
add = SUITE.add
BAD = err("ENTRADA_INVALIDA")
COL = err("COLUNA_INEXISTENTE")


def IMP(id, text, expect=None):
    return S("dados.importar", {"id": id, "csv": text}, expect)


def NUMS(values, col="v"):
    return IMP("d", col + "\n" + "".join(("NA" if v is None else str(v)) + "\n" for v in values))


def STAT(col, expect=None, id="d"):
    return S("dados.estatisticas", {"id": id, "coluna": col}, expect)


def EXT(lim, expect, col="v"):
    return S("dados.extremos", {"id": "d", "coluna": col, "limiar": lim}, expect)


# M01: defeitos preexistentes
add("M01", "mediana com quantidade par", [NUMS([4, 1, 3, 2]), STAT("v", ok({"n": 4, "mediana": 2.5}))], crit=True)
add("M01", "mediana par com ausentes", [NUMS([10, None, 2, 8, 4]), STAT("v", ok({"n": 4, "mediana": 6, "min": 2, "max": 10}))])
add("M01", "mediana ímpar inalterada", [NUMS([5, 1, 3]), STAT("v", ok({"mediana": 3}))])
add("M01", "extremos usam o desvio amostral", [NUMS([0, 0, 0, 0, 10]), EXT(1.9, ok([])), EXT(1.7, ok([4]))], crit=True)
add("M01", "extremos coerentes com estatísticas", [NUMS([1, 2, 3, 4, 100]), EXT(1.85, ok([])), EXT(1.5, ok([4]))])

# M02: NULL e N/A passam a ser ausentes
add("M02", "novos marcadores de ausente", [IMP("d", "a\nNULL\nnull\n N/A \nn/a\n1\n"), S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 4}]))])
add("M02", "NULL ignorado na estatística", [IMP("d", "v\n1\nNULL\n3\n"), STAT("v", ok({"n": 2, "media": 2}))])
add("M02", "NULL exportado como campo vazio", [IMP("d", "a,b\nNULL,1\n"), S("dados.exportar", {"id": "d"}, ok({"csv": "a,b\n,1\n"}))])
add("M02", "NA continua ausente e NAN não", [IMP("d", "a\nNA\nNAN\nnull\n"), S("dados.ausentes", {"id": "d"}, ok([{"coluna": "a", "ausentes": 2}]))])
add("M02", "imputação por média com NULL", [IMP("d", "v\n2\nNULL\n4\n"), S("dados.limpar", {"id": "d", "colunas": ["v"], "modo": "media"}, ok({"preenchidas": 1})),
                                           STAT("v", ok({"n": 3, "media": 3}))])

# M03: COLUNA_INEXISTENTE
add("M03", "estatística de coluna inexistente", [NUMS([1, 2]), STAT("zz", COL)])
add("M03", "limpeza com coluna inexistente não altera arquivo", [IMP("d", "a\n1\nNA\n"), SNAP(), S("dados.limpar", {"id": "d", "colunas": ["a", "zz"], "modo": "media"}, COL), SAME()], crit=True)
add("M03", "extremos e agrupamento com coluna inexistente", [IMP("d", "k,v\na,1\nb,2\n"), EXT(1, COL, col="zz"),
                                                             S("dados.agrupar", {"id": "d", "chave": "zz", "coluna": "v"}, COL),
                                                             S("dados.agrupar", {"id": "d", "chave": "k", "coluna": "zz"}, COL)])
add("M03", "coluna não numérica continua ENTRADA_INVALIDA", [IMP("d", "k,v\na,1\nb,x\n"), S("dados.agrupar", {"id": "d", "chave": "k", "coluna": "v"}, BAD), STAT("k", BAD)])
add("M03", "tipo errado e dataset inexistente mantêm seus códigos", [NUMS([1, 2]), STAT(5, BAD), STAT("v", err("NAO_ENCONTRADO"), id="x"),
                                                                     S("dados.limpar", {"id": "d", "colunas": [], "modo": "remover"}, BAD)])

# M04: casos extremos
add("M04", "BOM inicial descartado", [IMP("d", "﻿a,b\n1,2\n", ok({"colunas": ["a", "b"], "linhas": 1})),
                                      S("dados.validar", {"id": "d", "colunas": ["a"]}, ok({"valido": True, "colunasAusentes": []}))], crit=True)
add("M04", "BOM não volta na exportação", [IMP("d", "﻿a,b\n1,2\n"), S("dados.exportar", {"id": "d"}, ok({"csv": "a,b\n1,2\n"}))])
add("M04", "terminações CRLF", [IMP("d", "a,b\r\n1,2\r\n3,4\r\n", ok({"linhas": 2})), S("dados.exportar", {"id": "d"}, ok({"csv": "a,b\n1,2\n3,4\n"}))])
add("M04", "última linha sem quebra", [IMP("d", "a\n1\n2", ok({"linhas": 2})), STAT("a", ok({"n": 2, "media": 1.5}))])
add("M04", "id só com espaços rejeitado", [IMP("   ", "a\n1\n", BAD), ABSENT()])

# M05: refatoração sem regressão (casos integrados de todas as mudanças)
add("M05", "fluxo integrado após refatoração", [IMP("d", "﻿k,v\na,1\na,NULL\nb,3\n"),
                                                S("dados.limpar", {"id": "d", "colunas": ["v"], "modo": "media"}, ok({"preenchidas": 1})),
                                                S("dados.agrupar", {"id": "d", "chave": "k", "coluna": "v"},
                                                  ok([{"chave": "a", "n": 2, "media": 1.5, "soma": 3}, {"chave": "b", "n": 1, "media": 3, "soma": 3}]))])
add("M05", "estatística e extremos após remoção", [IMP("d", "v\n1\nnull\n3\n10\n"),
                                                   S("dados.limpar", {"id": "d", "colunas": ["v"], "modo": "remover"}, ok({"linhas": 3, "removidas": 1})),
                                                   STAT("v", ok({"n": 3, "media": 14 / 3, "mediana": 3})), EXT(1.1, ok([2]))])
add("M05", "coluna inexistente em todas as operações", [NUMS([1, 2, 3]), STAT("zz", COL), EXT(1, COL, col="zz"),
                                                         S("dados.limpar", {"id": "d", "colunas": ["zz"], "modo": "remover"}, COL),
                                                         S("dados.exportar", {"id": "d"}, ok({"csv": ANY}))])

MUTANTS = [
    (D, 'in ("na", "null", "n/a")', 'in ("na", "null")'),
    (D, 'raise AppError("COLUNA_INEXISTENTE", name)', 'raise bad("coluna inexistente")'),
    (D, r'a["csv"][1:] if a["csv"].startswith("﻿") else a["csv"]', 'a["csv"]'),
    (D, "(s[n // 2 - 1] + s[n // 2]) / 2", "s[n // 2]"),
    (D, "not i.strip() or", "not i or"),
]
