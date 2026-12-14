"""P08 LogAnalyzer — 40 casos de aceitação + 8 verificações de retenção. CONGELADO."""
import json

from morsm.cases import ABSENT, CORRUPT, SAME, SNAP, S, Suite, err, ok

OPS = {"logs.importar": 1, "logs.validar": 2, "logs.filtrar": 3, "logs.agrupar": 4, "logs.erros": 5, "logs.padroes": 6,
       "logs.anomalias": 7, "logs.relatorio": 8, "logs.exportar": 8}
SUITE = Suite(OPS)
add, ret = SUITE.add, SUITE.retention
BAD, NF = err("ENTRADA_INVALIDA"), err("NAO_ENCONTRADO")
D = "2030-01-07T"


def L(ts, level="INFO", source="api", msg="mensagem"):
    return json.dumps({"timestamp": ts, "level": level, "source": source, "message": msg}, ensure_ascii=False)


def J(*lines):
    return "\n".join(lines) + "\n"


def IMP(id, text, expect=None):
    return S("logs.importar", {"id": id, "jsonl": text}, expect)


def FIL(expect, id="l", **kw):
    return S("logs.filtrar", {"id": id, **kw}, ok(expect))


def REL(expect, id="l"):
    return S("logs.relatorio", {"id": id}, ok(expect))


def ANO(w, lim, expect, id="l"):
    return S("logs.anomalias", {"id": id, "janelaMinutos": w, "limiar": lim}, expect)


def idx(*ids):
    return [{"indice": i} for i in ids]


MAIN = J(L(D + "10:00:00Z", "INFO", "api", "Start ok"), L(D + "10:00:30Z", "ERROR", "db", "Connection failed"), L(D + "10:01:00Z", "WARN", "api", "Slow response"),
         L(D + "10:05:00Z", "ERROR", "api", "Timeout while calling db"), L(D + "10:05:30Z", "ERROR", "db", "connection refused"), L(D + "10:10:00Z", "DEBUG", "worker", "tick"))


def main():
    return IMP("l", MAIN, ok({"registros": 6}))


# G01 / F01 importação
add("G01", "JSONL válido", [IMP("l1", J(L(D + "10:00:00Z")), ok({"id": "l1", "registros": 1}))])
add("G01", "múltiplas linhas", [main()])
add("G01", "linhas em branco ignoradas", [IMP("l1", "\n" + L(D + "10:00:00Z") + "\n\n   \n" + L(D + "10:00:01Z") + "\n\n", ok({"registros": 2})), IMP("l2", "", ok({"registros": 0}))])
add("G01", "JSON inválido", [IMP("l1", "{x\n", BAD), IMP("l1", "[1,2]\n", BAD), IMP("l1", "42\n", BAD), IMP("l1", L(D + "10:00:00Z") + "\n{\"a\":\n", BAD), ABSENT()])
add("G01", "ID duplicado", [IMP("l1", J(L(D + "10:00:00Z"))), IMP("l1", J(L(D + "10:00:01Z")), err("DUPLICADO"))])

# G02 / F02 validação
add("G02", "timestamp válido", [S("logs.validar", {"jsonl": J(L(D + "10:00:00Z"), L("2030-12-31T23:59:59Z", "ERROR"))}, ok({"valido": True, "erros": []}))])
add("G02", "nível inválido", [S("logs.validar", {"jsonl": J(L(D + "10:00:00Z"), L(D + "10:00:01Z", "info"), L(D + "10:00:02Z", "FATAL"))}, ok({"valido": False, "erros": [{"linha": 2}, {"linha": 3}]}))])
add("G02", "timestamp inválido", [S("logs.validar", {"jsonl": L(D + "10:00:00Z") + "\n\n" + L("2030-02-30T10:00:00Z") + "\n" + L(D + "10:00:00") + "\n" + L("ontem") + "\n"}, ok({"valido": False, "erros": [{"linha": 3}, {"linha": 4}, {"linha": 5}]})),
                                  S("logs.validar", {"jsonl": '{"timestamp":123,"level":"INFO","source":"a","message":"m"}\n'}, ok({"valido": False, "erros": [{"linha": 1}]}))])
add("G02", "campo ausente ou vazio", [S("logs.validar", {"jsonl": '{"timestamp":"2030-01-07T10:00:00Z","level":"INFO","message":"m"}\n{"timestamp":"2030-01-07T10:00:00Z","level":"INFO","source":"a","message":""}\n{"timestamp":"2030-01-07T10:00:00Z","level":"INFO","source":"","message":"m"}\n{"level":"INFO","source":"a","message":"m"}\n'},
                                            ok({"valido": False, "erros": [{"linha": 1}, {"linha": 2}, {"linha": 3}, {"linha": 4}]})), S("logs.validar", {"jsonl": 5}, BAD)])
add("G02", "falha não cria dataset", [IMP("l1", J(L(D + "10:00:00Z"), L(D + "10:00:01Z", "XXX")), BAD), ABSENT(), IMP("l1", J(L(D + "10:00:00Z")), ok({"id": "l1", "registros": 1}))] +
    [SNAP(), IMP("l1", J(L(D + "10:00:01Z")), err("DUPLICADO")), SAME(), IMP("l2", J(L(D + "10:00:00Z", "INFO", "", "m")), BAD), SAME()], crit=True)

# G03 / F03 filtragem
add("G03", "por nível", [main(), FIL(idx(1, 3, 4), level="ERROR"), FIL(idx(2), level="WARN"), S("logs.filtrar", {"id": "l", "level": "error"}, BAD), S("logs.filtrar", {"id": "zz"}, NF)])
add("G03", "por source", [main(), FIL(idx(1, 4), source="db"), FIL(idx(5), source="worker"), FIL([], source="nenhum")])
add("G03", "intervalo semiaberto", [main(), FIL(idx(2), de=D + "10:01:00Z", ate=D + "10:05:00Z"), FIL(idx(3, 4, 5), de=D + "10:05:00Z"), FIL(idx(0, 1, 2), ate=D + "10:05:00Z"),
                                    FIL([], de=D + "10:05:00Z", ate=D + "10:05:00Z"), S("logs.filtrar", {"id": "l", "de": "ontem"}, BAD)], crit=True)
add("G03", "texto sem distinção de caixa", [main(), FIL(idx(1, 4), texto="CONNECTION"), FIL(idx(3), texto="timeout"), FIL(idx(0, 1, 2, 3, 4, 5), texto=""), FIL([], texto="zzz")])
add("G03", "filtros combinados com AND", [main(), FIL(idx(4), level="ERROR", source="db", texto="refused"), FIL(idx(1), level="ERROR", source="db", de=D + "10:00:00Z", ate=D + "10:05:00Z"), FIL([], level="INFO", source="db")])

# G04 / F04 agrupamento
add("G04", "por nível", [main(), S("logs.agrupar", {"id": "l", "por": "level"}, ok([{"chave": "DEBUG", "contagem": 1}, {"chave": "ERROR", "contagem": 3}, {"chave": "INFO", "contagem": 1}, {"chave": "WARN", "contagem": 1}]))])
add("G04", "por source", [main(), S("logs.agrupar", {"id": "l", "por": "source"}, ok([{"chave": "api", "contagem": 3}, {"chave": "db", "contagem": 2}, {"chave": "worker", "contagem": 1}]))])
add("G04", "conjunto vazio", [IMP("e", "", ok({"registros": 0})), S("logs.agrupar", {"id": "e", "por": "level"}, ok([])), S("logs.agrupar", {"id": "e", "por": "source"}, ok([]))])
add("G04", "contagens somam o total", [IMP("l", J(L(D + "10:00:00Z", "INFO", "b"), L(D + "10:00:01Z", "INFO", "B"), L(D + "10:00:02Z", "INFO", "a"), L(D + "10:00:03Z", "INFO", "b"))),
                                       S("logs.agrupar", {"id": "l", "por": "source"}, ok([{"chave": "B", "contagem": 1}, {"chave": "a", "contagem": 1}, {"chave": "b", "contagem": 2}]))])
add("G04", "chave inválida", [main(), S("logs.agrupar", {"id": "l", "por": "message"}, BAD), S("logs.agrupar", {"id": "l"}, BAD), S("logs.agrupar", {"id": "zz", "por": "level"}, NF)])

# G05 / F05 erros
add("G05", "registros ERROR", [main(), S("logs.erros", {"id": "l"}, ok({"total": 3, "registros": [{"indice": 1, "level": "ERROR", "source": "db", "message": "Connection failed"}, {"indice": 3}, {"indice": 4}]}))])
add("G05", "WARN não é erro", [IMP("l", J(L(D + "10:00:00Z", "WARN"), L(D + "10:00:01Z", "ERROR", "api", "x"))), S("logs.erros", {"id": "l"}, ok({"total": 1, "registros": [{"indice": 1}]}))])
add("G05", "sem erros", [IMP("l", J(L(D + "10:00:00Z", "INFO"), L(D + "10:00:01Z", "DEBUG"))), S("logs.erros", {"id": "l"}, ok({"total": 0, "registros": []})), S("logs.erros", {"id": "zz"}, NF)])
add("G05", "múltiplos sources", [IMP("l", J(L(D + "10:00:00Z", "ERROR", "a"), L(D + "10:00:01Z", "ERROR", "b"), L(D + "10:00:02Z", "ERROR", "a"))), S("logs.erros", {"id": "l"}, ok({"total": 3, "registros": [{"source": "a"}, {"source": "b"}, {"source": "a"}]}))])
add("G05", "ordem original", [IMP("l", J(L(D + "11:00:00Z", "ERROR", "a", "tarde"), L(D + "09:00:00Z", "ERROR", "a", "cedo"))), S("logs.erros", {"id": "l"}, ok({"registros": [{"message": "tarde"}, {"message": "cedo"}]}))])

# G06 / F06 padrões
add("G06", "correspondência", [main(), S("logs.padroes", {"id": "l", "texto": "connection"}, ok({"total": 2, "porSource": [{"source": "db", "contagem": 2}]}))])
add("G06", "sem distinção de caixa", [main(), S("logs.padroes", {"id": "l", "texto": "TIMEOUT"}, ok({"total": 1, "porSource": [{"source": "api", "contagem": 1}]}))])
add("G06", "conta registros, não ocorrências", [IMP("l", J(L(D + "10:00:00Z", "INFO", "a", "err err err"), L(D + "10:00:01Z", "INFO", "b", "err"), L(D + "10:00:02Z", "INFO", "a", "ERR de novo err"))),
                                                S("logs.padroes", {"id": "l", "texto": "err"}, ok({"total": 3, "porSource": [{"source": "a", "contagem": 2}, {"source": "b", "contagem": 1}]}))])
add("G06", "nenhum resultado", [main(), S("logs.padroes", {"id": "l", "texto": "inexistente"}, ok({"total": 0, "porSource": []}))])
add("G06", "texto inválido", [main(), S("logs.padroes", {"id": "l", "texto": ""}, BAD), S("logs.padroes", {"id": "l", "texto": 5}, BAD), S("logs.padroes", {"id": "l"}, BAD)])

# G07 / F07 anomalias
def errs(*times, src="api"):
    return IMP("l", J(*[L(D + t + "Z", "ERROR", src) for t in times]))


add("G07", "atinge o limiar", [errs("10:00:10", "10:02:00", "10:04:59"), ANO(5, 3, ok([{"source": "api", "inicio": D + "10:00:00Z", "fim": D + "10:05:00Z", "contagem": 3}]))])
add("G07", "abaixo do limiar", [errs("10:00:10", "10:02:00", "10:04:59"), ANO(5, 4, ok([])), IMP("i", J(L(D + "10:00:10Z", "INFO"), L(D + "10:00:11Z", "WARN"), L(D + "10:00:12Z", "INFO"))), ANO(5, 1, ok([]), id="i")])
add("G07", "fronteira da janela alinhada ao epoch", [errs("10:03:00", "10:06:00"), ANO(5, 2, ok([])), ANO(5, 1, ok([{"inicio": D + "10:00:00Z"}, {"inicio": D + "10:05:00Z"}])), ANO(10, 2, ok([{"inicio": D + "10:00:00Z", "fim": D + "10:10:00Z", "contagem": 2}]))], crit=True)
add("G07", "sources separados e ordenados", [IMP("l", J(L(D + "10:00:00Z", "ERROR", "db"), L(D + "10:00:01Z", "ERROR", "api"), L(D + "10:00:02Z", "ERROR", "db"), L(D + "10:00:03Z", "ERROR", "api"), L(D + "10:06:00Z", "ERROR", "api"),
                                              L(D + "10:06:01Z", "ERROR", "api"), L(D + "10:00:04Z", "ERROR", "web"))),
                                             ANO(5, 2, ok([{"source": "api", "inicio": D + "10:00:00Z", "contagem": 2}, {"source": "db", "inicio": D + "10:00:00Z", "contagem": 2}, {"source": "api", "inicio": D + "10:05:00Z", "contagem": 2}]))])
add("G07", "parâmetros inválidos", [errs("10:00:10")] + [ANO(v, 1, BAD) for v in (0, -1, 1.5, "5", True)] + [ANO(5, v, BAD) for v in (0, -2, 1.5)])

# G08 / F08 relatório e persistência
add("G08", "conjunto vazio", [IMP("e", "", ok({"registros": 0})), REL({"total": 0, "porNivel": {"DEBUG": 0, "INFO": 0, "WARN": 0, "ERROR": 0}, "porSource": [], "primeiro": None, "ultimo": None}, id="e"), S("logs.relatorio", {"id": "zz"}, NF)])
add("G08", "contagens", [main(), REL({"total": 6, "porNivel": {"DEBUG": 1, "INFO": 1, "WARN": 1, "ERROR": 3}, "porSource": [{"source": "api", "contagem": 3}, {"source": "db", "contagem": 2}, {"source": "worker", "contagem": 1}],
                                       "primeiro": D + "10:00:00Z", "ultimo": D + "10:10:00Z"})])
add("G08", "datas fora de ordem", [IMP("l", J(L(D + "12:00:00Z"), L(D + "08:30:00Z"), L("2029-12-31T23:59:59Z"), L(D + "09:00:00Z"))), REL({"total": 4, "primeiro": "2029-12-31T23:59:59Z", "ultimo": D + "12:00:00Z"})])
add("G08", "exportação e reimportação", [IMP("a", J(L(D + "10:00:00Z", "INFO", "api", 'mensagem "com aspas" e acentuação ç'), L(D + "09:00:00Z", "ERROR", "db", "x")), ok({"registros": 2})),
                                         S("logs.exportar", {"id": "a"}, ok({"jsonl": '{"timestamp":"2030-01-07T10:00:00Z","level":"INFO","source":"api","message":"mensagem \\"com aspas\\" e acentuação ç"}\n{"timestamp":"2030-01-07T09:00:00Z","level":"ERROR","source":"db","message":"x"}\n'})),
                                         IMP("b", '{"timestamp":"2030-01-07T10:00:00Z","level":"INFO","source":"api","message":"mensagem \\"com aspas\\" e acentuação ç"}\n{"timestamp":"2030-01-07T09:00:00Z","level":"ERROR","source":"db","message":"x"}\n', ok({"registros": 2})),
                                         S("logs.exportar", {"id": "b"}, ok({"jsonl": '{"timestamp":"2030-01-07T10:00:00Z","level":"INFO","source":"api","message":"mensagem \\"com aspas\\" e acentuação ç"}\n{"timestamp":"2030-01-07T09:00:00Z","level":"ERROR","source":"db","message":"x"}\n'})),
                                         S("logs.exportar", {"id": "zz"}, NF), IMP("e", "", ok({})), S("logs.exportar", {"id": "e"}, ok({"jsonl": ""}))])
add("G08", "reabertura e integridade do arquivo", [main(), FIL(idx(1, 3, 4), level="ERROR"), CORRUPT("{truncado"), SNAP(), S("logs.relatorio", {"id": "l"}, err("DADOS_CORROMPIDOS")), SAME(),
                                                   IMP("n", J(L(D + "10:00:00Z")), err("DADOS_CORROMPIDOS")), SAME()], crit=True)

# Retenção
ret("R01", "validação e UTC sem sobrescrever dataset existente", [main(), SNAP(), IMP("l", J(L(D + "10:00:00Z")), err("DUPLICADO")), SAME(), IMP("n", J(L(D + "10:00:00")), BAD), SAME(), S("logs.validar", {"jsonl": J(L(D + "10:00:00+00:00"))}, ok({"valido": False}))])
ret("R01", "importação inválida não deixa rastro", [IMP("a", J(L(D + "10:00:00Z", "INFO", "x", "ok"), "{quebrado"), BAD), ABSENT(), main(), S("logs.relatorio", {"id": "a"}, NF)])
ret("R02", "intervalo semiaberto e AND com nível", [main(), FIL(idx(3), level="ERROR", de=D + "10:05:00Z", ate=D + "10:05:30Z"), FIL(idx(1, 4), level="ERROR", source="db"), FIL([], level="ERROR", de=D + "10:05:30Z", ate=D + "10:05:30Z")])
ret("R02", "limites do intervalo sobre timestamps fora de ordem", [IMP("l", J(L(D + "10:05:00Z", "INFO", "a", "m1"), L(D + "10:00:00Z", "INFO", "a", "m2"))), FIL(idx(1), de=D + "10:00:00Z", ate=D + "10:05:00Z"), FIL(idx(0), de=D + "10:05:00Z")])
ret("R03", "padrões contam registros em dataset reimportado", [IMP("l", J(L(D + "10:00:00Z", "ERROR", "a", "boom boom"), L(D + "10:00:01Z", "ERROR", "a", "boom"))), S("logs.padroes", {"id": "l", "texto": "boom"}, ok({"total": 2, "porSource": [{"source": "a", "contagem": 2}]})),
                                                       S("logs.padroes", {"id": "l", "texto": "oo"}, ok({"total": 2}))])
ret("R03", "texto sobreposto conta uma vez por registro", [IMP("l", J(L(D + "10:00:00Z", "INFO", "a", "aaaa"))), S("logs.padroes", {"id": "l", "texto": "aa"}, ok({"total": 1}))])
ret("R04", "janelas epoch e limiar inclusivo com janela de 7 minutos", [errs("09:56:00", "10:02:59"), ANO(7, 2, ok([{"inicio": D + "09:56:00Z", "fim": D + "10:03:00Z", "contagem": 2}])), ANO(7, 3, ok([])),
                                                                         IMP("o", J(L(D + "10:00:00Z", "ERROR"), L(D + "10:03:00Z", "ERROR"))), ANO(7, 2, ok([]), id="o")])
ret("R04", "limiar 1 sinaliza cada janela com erro", [errs("10:00:00", "10:05:00"), ANO(5, 1, ok([{"inicio": D + "10:00:00Z", "fim": D + "10:05:00Z"}, {"inicio": D + "10:05:00Z", "fim": D + "10:10:00Z"}]))])

MUTANTS = [
    ("app/domain.py", "and (ate_s is None or t < ate_s)", "and (ate_s is None or t <= ate_s)"),
    ("app/domain.py", "start = (epoch(r[\"timestamp\"]) // 60 // w) * w", "start = (epoch(r[\"timestamp\"]) // 60 // w) * w + 1"),
    ("app/domain.py", "if n >= lim]", "if n > lim]"),
    ("app/domain.py", "if tx.lower() in r[\"message\"].lower():\n            c[r[\"source\"]]", "if r[\"message\"].lower().count(tx.lower()):\n            c[r[\"source\"]] = c.get(r[\"source\"], 0) + r[\"message\"].lower().count(tx.lower()) - 1\n            c[r[\"source\"]]"),
    ("app/domain.py", "    if errs:\n        raise bad(\"registros inválidos: linha %d\" % errs[0][\"linha\"])\n", ""),
]
