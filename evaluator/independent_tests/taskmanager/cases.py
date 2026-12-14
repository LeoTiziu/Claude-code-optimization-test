"""P06 TaskManager — 40 casos de aceitação + 8 verificações de retenção. CONGELADO.

Os casos de G02, G03 e G04 que dependem de tarefa.status (F07) têm estágio 7 (calculado pelas operações usadas)."""
from morsm.cases import CORRUPT, SAME, SNAP, S, Suite, err, ok

OPS = {"tarefa.criar": 1, "tarefa.obter": 1, "tarefa.prioridade": 2, "tarefa.prazo": 3, "tarefa.atrasadas": 3, "tarefa.dependencia": 4,
       "tarefa.ordenar": 6, "tarefa.status": 7, "tarefa.relatorio": 8, "tarefa.listar": 8}
SUITE = Suite(OPS)
add, ret = SUITE.add, SUITE.retention
BAD, NF, CONF = err("ENTRADA_INVALIDA"), err("NAO_ENCONTRADO"), err("CONFLITO")
D = "2030-01-07T"


def T(id, prio=3, prazo=None, expect=None, titulo=None):
    return S("tarefa.criar", {"id": id, "titulo": titulo or "Tarefa " + id, "prioridade": prio, "prazo": prazo}, expect)


def DEP(id, dep, expect=None):
    return S("tarefa.dependencia", {"id": id, "dependeDe": dep}, expect)


def ST(id, status, expect=None):
    return S("tarefa.status", {"id": id, "status": status}, expect)


def GET(id, expect=None):
    return S("tarefa.obter", {"id": id}, expect)


def ORD(expect):
    return S("tarefa.ordenar", {}, ok(expect))


def FINISH(id):
    return [ST(id, "EM_ANDAMENTO"), ST(id, "CONCLUIDA")]


# G01 / F01 cadastro
add("G01", "criação válida", [S("tarefa.criar", {"id": "t1", "titulo": "Escrever", "prioridade": 3, "prazo": D + "09:00:00Z"},
                                ok({"id": "t1", "titulo": "Escrever", "prioridade": 3, "prazo": D + "09:00:00Z", "status": "PENDENTE", "dependencias": []})), GET("t1", ok({"id": "t1", "status": "PENDENTE"})),
                              T("t2", 1, None, ok({"prazo": None})), GET("zz", NF)])
add("G01", "ID duplicado", [T("t1"), T("t1", expect=err("DUPLICADO"))])
add("G01", "título vazio", [S("tarefa.criar", {"id": "t1", "titulo": "", "prioridade": 3, "prazo": None}, BAD), S("tarefa.criar", {"id": "", "titulo": "x", "prioridade": 3, "prazo": None}, BAD)])
add("G01", "prioridade inválida", [T("t1", v, expect=BAD) for v in (0, 6, 2.5, "3", True)])
add("G01", "prazo inválido", [T("t1", 3, v, BAD) for v in ("2030-02-30T10:00:00Z", "2030-01-07", "2030-01-07T10:00:00", "amanhã", 12)])

# G02 / F02 prioridades
add("G02", "alteração", [T("t1", 2), S("tarefa.prioridade", {"id": "t1", "prioridade": 4}, ok({"prioridade": 4})), GET("t1", ok({"prioridade": 4})), S("tarefa.prioridade", {"id": "zz", "prioridade": 4}, NF)])
add("G02", "limite 1", [T("t1", 3), S("tarefa.prioridade", {"id": "t1", "prioridade": 1}, ok({"prioridade": 1}))])
add("G02", "limite 5", [T("t1", 3), S("tarefa.prioridade", {"id": "t1", "prioridade": 5}, ok({"prioridade": 5}))])
add("G02", "prioridade fora da faixa", [T("t1", 3)] + [S("tarefa.prioridade", {"id": "t1", "prioridade": v}, BAD) for v in (6, 0, -1, 2.5, "2")] + [GET("t1", ok({"prioridade": 3}))])
add("G02", "tarefa concluída rejeita alteração", [T("t1", 3)] + FINISH("t1") + [S("tarefa.prioridade", {"id": "t1", "prioridade": 5}, CONF), GET("t1", ok({"prioridade": 3, "status": "CONCLUIDA"}))])

# G03 / F03 prazos
add("G03", "atualização e atrasadas ordenadas", [T("b", 3, D + "10:00:00Z"), T("a", 3, D + "10:00:00Z"), T("c", 3), S("tarefa.prazo", {"id": "c", "prazo": D + "08:00:00Z"}, ok({"prazo": D + "08:00:00Z"})),
                                                S("tarefa.atrasadas", {"agora": D + "11:00:00Z"}, ok([{"id": "c"}, {"id": "a"}, {"id": "b"}])), S("tarefa.atrasadas", {"agora": D + "09:00:00Z"}, ok([{"id": "c"}]))])
add("G03", "remoção do prazo", [T("t1", 3, D + "10:00:00Z"), S("tarefa.prazo", {"id": "t1", "prazo": None}, ok({"prazo": None})), S("tarefa.atrasadas", {"agora": "2099-01-01T00:00:00Z"}, ok([]))])
add("G03", "prazo inválido", [T("t1", 3, D + "10:00:00Z")] + [S("tarefa.prazo", {"id": "t1", "prazo": v}, BAD) for v in ("x", "2030-13-01T00:00:00Z", 5)] + [S("tarefa.atrasadas", {"agora": "ontem"}, BAD), GET("t1", ok({"prazo": D + "10:00:00Z"}))])
add("G03", "prazo igual a agora não é atraso", [T("t1", 3, D + "10:00:00Z"), S("tarefa.atrasadas", {"agora": D + "10:00:00Z"}, ok([])), S("tarefa.atrasadas", {"agora": D + "10:00:01Z"}, ok([{"id": "t1"}]))])
add("G03", "tarefa concluída não é atrasada", [T("t1", 3, D + "10:00:00Z")] + FINISH("t1") + [S("tarefa.atrasadas", {"agora": "2099-01-01T00:00:00Z"}, ok([])), S("tarefa.prazo", {"id": "t1", "prazo": None}, CONF)])

# G04 / F04 dependências
add("G04", "dependência válida", [T("t1"), T("t2"), DEP("t1", "t2", ok({"id": "t1", "dependencias": ["t2"]})), GET("t2", ok({"dependencias": []}))])
add("G04", "ID ausente", [T("t1"), DEP("t1", "zz", NF), DEP("zz", "t1", NF)])
add("G04", "auto dependência", [T("t1"), DEP("t1", "t1", BAD)])
add("G04", "dependência duplicada", [T("t1"), T("t2"), DEP("t1", "t2"), DEP("t1", "t2", err("DUPLICADO")), GET("t1", ok({"dependencias": ["t2"]}))])
add("G04", "tarefa iniciada rejeita nova dependência", [T("t1"), T("t2"), ST("t1", "EM_ANDAMENTO"), DEP("t1", "t2", CONF), GET("t1", ok({"dependencias": []}))])

# G05 / F05 ciclos
add("G05", "ciclo de dois nós", [T("t1"), T("t2"), DEP("t1", "t2"), DEP("t2", "t1", CONF)], crit=True)
add("G05", "ciclo de três nós", [T("t1"), T("t2"), T("t3"), DEP("t1", "t2"), DEP("t2", "t3"), DEP("t3", "t1", CONF)], crit=True)
add("G05", "cadeia válida e losango", [T("t1"), T("t2"), T("t3"), DEP("t1", "t2"), DEP("t2", "t3"), DEP("t1", "t3", ok({"dependencias": ["t2", "t3"]}))])
add("G05", "componentes independentes", [T("t1"), T("t2"), T("t3"), T("t4"), DEP("t1", "t2"), DEP("t3", "t4"), DEP("t2", "t3", ok({"dependencias": ["t3"]})), DEP("t4", "t1", CONF)])
add("G05", "falha não altera o grafo", [T("t1"), T("t2"), T("t3"), DEP("t1", "t2"), DEP("t2", "t3"), SNAP(), DEP("t3", "t1", CONF), SAME(), DEP("t3", "t2", CONF), SAME(), GET("t3", ok({"dependencias": []}))], crit=True)

# G06 / F06 ordenação
add("G06", "cadeia simples", [T("t3"), T("t2"), T("t1"), DEP("t3", "t2"), DEP("t2", "t1"), ORD(["t1", "t2", "t3"])])
add("G06", "prioridade e elegibilidade", [T("hi", 5), T("lo", 1), T("mid", 3), DEP("hi", "lo"), ORD(["mid", "lo", "hi"])])
add("G06", "prazo crescente com null por último", [T("a", 3, D + "12:00:00Z"), T("b", 3, D + "09:00:00Z"), T("c", 3), ORD(["b", "a", "c"])])
add("G06", "desempate por id", [T("c"), T("a"), T("b"), ORD(["a", "b", "c"])])
add("G06", "dependência concluída é ignorada", [T("t1"), T("t2"), DEP("t2", "t1")] + FINISH("t1") + [ORD(["t2"])])

# G07 / F07 estados
add("G07", "início válido", [T("t1"), ST("t1", "EM_ANDAMENTO", ok({"status": "EM_ANDAMENTO"})), GET("t1", ok({"status": "EM_ANDAMENTO"})), ST("zz", "EM_ANDAMENTO", NF), ST("t1", "FEITA", BAD)])
add("G07", "conclusão válida", [T("t1"), ST("t1", "EM_ANDAMENTO"), ST("t1", "CONCLUIDA", ok({"status": "CONCLUIDA"}))])
add("G07", "conclusão exige dependências concluídas", [T("t1"), T("t2"), DEP("t2", "t1"), ST("t2", "EM_ANDAMENTO"), ST("t2", "CONCLUIDA", CONF), GET("t2", ok({"status": "EM_ANDAMENTO"})),
                                                        ST("t1", "EM_ANDAMENTO"), ST("t2", "CONCLUIDA", CONF), ST("t1", "CONCLUIDA"), ST("t2", "CONCLUIDA", ok({"status": "CONCLUIDA"}))], crit=True)
add("G07", "salto de estado", [T("t1"), ST("t1", "CONCLUIDA", CONF), GET("t1", ok({"status": "PENDENTE"}))])
add("G07", "reversão e repetição", [T("t1"), ST("t1", "EM_ANDAMENTO"), ST("t1", "EM_ANDAMENTO", CONF), ST("t1", "PENDENTE", CONF), ST("t1", "CONCLUIDA"), ST("t1", "EM_ANDAMENTO", CONF), ST("t1", "CONCLUIDA", CONF)])

# G08 / F08 relatório
Z = {"PENDENTE": 0, "EM_ANDAMENTO": 0, "CONCLUIDA": 0}
add("G08", "relatório vazio", [S("tarefa.relatorio", {}, ok({"porStatus": Z, "bloqueadas": 0})), S("tarefa.listar", {}, ok([]))])
add("G08", "contagens", [T("t1"), T("t2"), T("t3"), ST("t2", "EM_ANDAMENTO")] + FINISH("t3") + [S("tarefa.relatorio", {}, ok({"porStatus": {"PENDENTE": 1, "EM_ANDAMENTO": 1, "CONCLUIDA": 1}}))])
add("G08", "bloqueadas", [T("t1"), T("t2"), T("t3"), T("t4"), DEP("t2", "t1"), DEP("t3", "t1"), DEP("t4", "t3"), S("tarefa.relatorio", {}, ok({"bloqueadas": 3}))] + FINISH("t1")
    + [S("tarefa.relatorio", {}, ok({"bloqueadas": 1}))])
add("G08", "filtro por status", [T("b"), T("a"), T("c"), ST("b", "EM_ANDAMENTO"), S("tarefa.listar", {"status": "PENDENTE"}, ok([{"id": "a"}, {"id": "c"}])), S("tarefa.listar", {"status": "EM_ANDAMENTO"}, ok([{"id": "b"}])),
                                  S("tarefa.listar", {}, ok([{"id": "a"}, {"id": "b"}, {"id": "c"}])), S("tarefa.listar", {"status": "X"}, BAD)])
add("G08", "reabertura preserva o grafo", [T("t1"), T("t2"), DEP("t1", "t2"), GET("t1", ok({"dependencias": ["t2"]})), S("tarefa.ordenar", {}, ok(["t2", "t1"])), CORRUPT("[]x"), SNAP(), S("tarefa.relatorio", {}, err("DADOS_CORROMPIDOS")), SAME()])

# Retenção
ret("R01", "prioridade e prazo UTC validados depois de dependências", [T("t1", 3, D + "10:00:00Z"), T("t2"), DEP("t1", "t2"), S("tarefa.prioridade", {"id": "t1", "prioridade": 6}, BAD), S("tarefa.prazo", {"id": "t1", "prazo": "2030-01-07T10:00Z"}, BAD),
                                                                       GET("t1", ok({"prioridade": 3, "prazo": D + "10:00:00Z"}))])
ret("R01", "criação com prazo e prioridade inválidos continua rejeitada", [T("t1"), T("t2", 9, expect=BAD), T("t3", 3, "2030-01-07 10:00:00Z", BAD), S("tarefa.listar", {}, ok([{"id": "t1"}]))])
ret("R02", "ciclo indireto após estados", [T("t1"), T("t2"), T("t3"), T("t4"), DEP("t1", "t2"), DEP("t2", "t3"), DEP("t3", "t4"), DEP("t4", "t1", CONF), ST("t4", "EM_ANDAMENTO"), SNAP(), DEP("t4", "t1", CONF), SAME()])
ret("R02", "grafo permanece sem ciclos e ordenável", [T("a"), T("b"), T("c"), DEP("a", "b"), DEP("b", "c"), DEP("c", "a", CONF), DEP("c", "b", CONF), ORD(["c", "b", "a"])])
ret("R03", "ordem topológica com desempate fixo", [T("t1", 2), T("t2", 5), T("t3", 5, D + "08:00:00Z"), T("t4", 5, D + "08:00:00Z"), DEP("t2", "t1"), ORD(["t3", "t4", "t1", "t2"])])
ret("R03", "elegibilidade e dependência concluída", [T("x", 1), T("y", 5), DEP("y", "x"), T("z", 3)] + FINISH("x") + [ORD(["y", "z"])])
ret("R04", "conclusão condicionada às dependências", [T("t1"), T("t2"), DEP("t2", "t1"), ST("t2", "EM_ANDAMENTO"), ST("t2", "CONCLUIDA", CONF)] + FINISH("t1") + [ST("t2", "CONCLUIDA", ok({"status": "CONCLUIDA"}))])
ret("R04", "relatório reflete dependências não concluídas", [T("t1"), T("t2"), DEP("t2", "t1"), S("tarefa.relatorio", {}, ok({"bloqueadas": 1})), ST("t2", "EM_ANDAMENTO"), ST("t2", "CONCLUIDA", CONF), S("tarefa.relatorio", {}, ok({"bloqueadas": 1}))])

MUTANTS = [
    ("src/domain.ts", "if (reaches(state, d.id, t.id)) throw new AppError(\"CONFLITO\", \"ciclo\");", ""),
    ("src/domain.ts", "y.prioridade - x.prioridade ||", "x.prioridade - y.prioridade ||"),
    ("src/domain.ts", 'if (a.status === "CONCLUIDA" && !t.dependencias.every((d: string) => tarefa(state, d).status === "CONCLUIDA")) throw new AppError("CONFLITO", "dependências pendentes");', ""),
    ("src/domain.ts", "t.prazo < agora)", "t.prazo <= agora)"),
]
