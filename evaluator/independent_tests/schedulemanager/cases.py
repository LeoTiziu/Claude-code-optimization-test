"""P02 ScheduleManager — 40 casos de aceitação + 8 verificações de retenção. CONGELADO."""
from morsm.cases import CORRUPT, SAME, SNAP, S, Suite, err, ok

OPS = {"cliente.criar":1,"cliente.listar":1,"servico.criar":2,"servico.listar":2,"agenda.criar":3,"agenda.disponibilidade":5,"agenda.cancelar":6,"agenda.reagendar":7,"agenda.listar":8}
SUITE = Suite(OPS)
add, ret = SUITE.add, SUITE.retention
D = "2030-01-07T"


def C(id, nome="Ana"):
    return S("cliente.criar", {"id": id, "nome": nome})


def SV(id, dur=30):
    return S("servico.criar", {"id": id, "nome": "Serviço " + id, "duracaoMinutos": dur})


def A(id, cli, srv, rec, ini, expect=None):
    return S("agenda.criar", {"id": id, "clienteId": cli, "servicoId": srv, "recursoId": rec, "inicio": ini}, expect)


def base():
    return [C("c1", "Ana"), C("c2", "Bia"), C("c3", "Caio"), SV("s30", 30), SV("s60", 60), SV("s120", 120)]


# G01 / F01 clientes
add("G01", "cliente válido", [S("cliente.criar", {"id": "c1", "nome": "Ana"}, ok({"id": "c1", "nome": "Ana"}))])
add("G01", "ID repetido", [C("c1"), S("cliente.criar", {"id": "c1", "nome": "Outra"}, err("DUPLICADO"))])
add("G01", "nome vazio", [S("cliente.criar", {"id": "c1", "nome": ""}, err("ENTRADA_INVALIDA")), S("cliente.criar", {"id": "", "nome": "X"}, err("ENTRADA_INVALIDA"))])
add("G01", "dois clientes ordenados", [C("c2", "Bia"), C("c1", "Ana"), S("cliente.listar", {}, ok([{"id": "c1", "nome": "Ana"}, {"id": "c2", "nome": "Bia"}]))])
add("G01", "lista vazia", [S("cliente.listar", {}, ok([]))])

# G02 / F02 serviços
add("G02", "serviço válido", [S("servico.criar", {"id": "s1", "nome": "Corte", "duracaoMinutos": 45}, ok({"id": "s1", "nome": "Corte", "duracaoMinutos": 45}))])
add("G02", "duração zero", [S("servico.criar", {"id": "s1", "nome": "Corte", "duracaoMinutos": 0}, err("ENTRADA_INVALIDA"))])
add("G02", "duração acima de 480", [S("servico.criar", {"id": "s1", "nome": "Corte", "duracaoMinutos": 481}, err("ENTRADA_INVALIDA")),
                                     S("servico.criar", {"id": "s2", "nome": "Longo", "duracaoMinutos": 480}), S("servico.criar", {"id": "s3", "nome": "Curto", "duracaoMinutos": 1})])
add("G02", "ID repetido", [SV("s1"), S("servico.criar", {"id": "s1", "nome": "Outro", "duracaoMinutos": 10}, err("DUPLICADO"))])
add("G02", "ordenação", [SV("s2", 20), SV("s1", 10), S("servico.listar", {}, ok([{"id": "s1", "duracaoMinutos": 10}, {"id": "s2", "duracaoMinutos": 20}])), S("servico.criar", {"id": "s9", "nome": "X", "duracaoMinutos": 1.5}, err("ENTRADA_INVALIDA"))])

# G03 / F03 reserva
add("G03", "reserva válida", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z", ok({"id": "a1", "clienteId": "c1", "servicoId": "s30", "recursoId": "r1", "inicio": D + "09:00Z", "fim": D + "09:30Z", "status": "ATIVO"}))])
add("G03", "fim correto atravessando o dia", base() + [A("a1", "c1", "s60", "r1", D + "23:30Z", ok({"fim": "2030-01-08T00:30Z"}))])
add("G03", "cliente ausente", base() + [A("a1", "zz", "s30", "r1", D + "09:00Z", err("NAO_ENCONTRADO"))])
add("G03", "serviço ausente", base() + [A("a1", "c1", "zz", "r1", D + "09:00Z", err("NAO_ENCONTRADO"))])
add("G03", "horário inválido", base() + [A("a1", "c1", "s30", "r1", v, err("ENTRADA_INVALIDA"))
                                           for v in ("2030-02-30T10:00Z", "2030-01-07T10:00:30Z", "2030-01-07 10:00Z", "2030-01-07T10:00", "2030-01-07T25:00Z", 12)])

# G04 / F04 conflitos
add("G04", "sobreposição no recurso", base() + [A("a1", "c1", "s60", "r1", D + "10:00Z"), A("a2", "c2", "s30", "r1", D + "10:30Z", err("CONFLITO"))], crit=True)
add("G04", "sobreposição no cliente", base() + [A("a1", "c1", "s60", "r1", D + "10:00Z"), A("a2", "c1", "s30", "r2", D + "10:30Z", err("CONFLITO"))], crit=True)
add("G04", "recursos e clientes distintos", base() + [A("a1", "c1", "s60", "r1", D + "10:00Z"), A("a2", "c2", "s60", "r2", D + "10:00Z", ok({"id": "a2"}))])
add("G04", "horários adjacentes", base() + [A("a1", "c1", "s60", "r1", D + "10:00Z"), A("a2", "c2", "s30", "r1", D + "11:00Z", ok({"inicio": D + "11:00Z"})),
                                             A("a3", "c3", "s30", "r1", D + "09:30Z", ok({"fim": D + "10:00Z"})), A("a4", "c3", "s30", "r1", D + "10:59Z", err("CONFLITO"))])
add("G04", "reserva contida em outra", base() + [A("a1", "c1", "s120", "r1", D + "10:00Z"), A("a2", "c2", "s30", "r1", D + "10:30Z", err("CONFLITO")), A("a3", "c2", "s120", "r1", D + "09:30Z", err("CONFLITO"))])

# G05 / F05 disponibilidade
def W(i, f):
    return {"inicio": D + i + "Z", "fim": D + f + "Z"}


add("G05", "janela livre", base() + [S("agenda.disponibilidade", {"recursoId": "r1", "servicoId": "s30", "de": D + "09:00Z", "ate": D + "10:00Z"},
                                         ok([W("09:00", "09:30"), W("09:15", "09:45"), W("09:30", "10:00")]))])
add("G05", "horário bloqueado", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), S("agenda.disponibilidade", {"recursoId": "r1", "servicoId": "s30", "de": D + "09:00Z", "ate": D + "10:00Z"}, ok([W("09:30", "10:00")])),
                                          S("agenda.disponibilidade", {"recursoId": "r2", "servicoId": "s30", "de": D + "09:00Z", "ate": D + "09:30Z"}, ok([W("09:00", "09:30")]))])
add("G05", "intervalo adjacente", base() + [A("a1", "c1", "s30", "r1", D + "09:30Z"), S("agenda.disponibilidade", {"recursoId": "r1", "servicoId": "s30", "de": D + "09:00Z", "ate": D + "10:00Z"}, ok([W("09:00", "09:30")]))])
add("G05", "duração maior que a janela", base() + [S("agenda.disponibilidade", {"recursoId": "r1", "servicoId": "s60", "de": D + "09:00Z", "ate": D + "09:30Z"}, ok([])),
                                                   S("agenda.disponibilidade", {"recursoId": "r1", "servicoId": "s60", "de": D + "10:00Z", "ate": D + "09:00Z"}, err("ENTRADA_INVALIDA"))])
add("G05", "serviço ausente", base() + [S("agenda.disponibilidade", {"recursoId": "r1", "servicoId": "zz", "de": D + "09:00Z", "ate": D + "10:00Z"}, err("NAO_ENCONTRADO"))])

# G06 / F06 cancelamento
add("G06", "cancelamento válido", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), S("agenda.cancelar", {"id": "a1"}, ok({"id": "a1", "status": "CANCELADO", "inicio": D + "09:00Z"}))], crit=True)
add("G06", "horário liberado", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), S("agenda.cancelar", {"id": "a1"}), A("a2", "c1", "s30", "r1", D + "09:00Z", ok({"status": "ATIVO"})),
                                          S("agenda.disponibilidade", {"recursoId": "r1", "servicoId": "s30", "de": D + "09:00Z", "ate": D + "09:30Z"}, ok([]))])
add("G06", "cancelamento repetido", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), S("agenda.cancelar", {"id": "a1"}), S("agenda.cancelar", {"id": "a1"}, err("CONFLITO"))])
add("G06", "ID inexistente", [S("agenda.cancelar", {"id": "zz"}, err("NAO_ENCONTRADO"))])
add("G06", "registro mantido", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), S("agenda.cancelar", {"id": "a1"}), A("a1", "c2", "s30", "r2", D + "11:00Z", err("DUPLICADO"))])

# G07 / F07 reagendamento
add("G07", "novo horário válido", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), S("agenda.reagendar", {"id": "a1", "inicio": D + "14:00Z", "recursoId": "r2"},
                                                                                   ok({"id": "a1", "inicio": D + "14:00Z", "fim": D + "15:00Z", "recursoId": "r2", "status": "ATIVO"}))])
add("G07", "horário idêntico", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), S("agenda.reagendar", {"id": "a1", "inicio": D + "09:00Z", "recursoId": "r1"}, ok({"inicio": D + "09:00Z"})),
                                         S("agenda.reagendar", {"id": "a1", "inicio": D + "09:30Z", "recursoId": "r1"}, ok({"inicio": D + "09:30Z", "fim": D + "10:30Z"}))])
add("G07", "conflito no recurso", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), A("a2", "c2", "s60", "r1", D + "12:00Z"), S("agenda.reagendar", {"id": "a2", "inicio": D + "09:30Z", "recursoId": "r1"}, err("CONFLITO"))])
add("G07", "reserva cancelada", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), S("agenda.cancelar", {"id": "a1"}), S("agenda.reagendar", {"id": "a1", "inicio": D + "13:00Z", "recursoId": "r1"}, err("CONFLITO")),
                                          S("agenda.reagendar", {"id": "zz", "inicio": D + "13:00Z", "recursoId": "r1"}, err("NAO_ENCONTRADO"))])
add("G07", "falha atômica", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), A("a2", "c2", "s60", "r2", D + "12:00Z"), SNAP(),
                                       S("agenda.reagendar", {"id": "a2", "inicio": D + "09:30Z", "recursoId": "r1"}, err("CONFLITO")), SAME(),
                                       S("agenda.reagendar", {"id": "a2", "inicio": "inválido", "recursoId": "r1"}, err("ENTRADA_INVALIDA")), SAME()], crit=True)

# G08 / F08 consulta e persistência
def three():
    return base() + [A("a2", "c2", "s30", "r2", D + "10:00Z"), A("a1", "c1", "s30", "r1", D + "09:00Z"), A("a3", "c1", "s30", "r2", D + "12:00Z")]


add("G08", "filtro por cliente", three() + [S("agenda.listar", {"clienteId": "c1"}, ok([{"id": "a1"}, {"id": "a3"}]))])
add("G08", "filtro combinado", three() + [S("agenda.cancelar", {"id": "a3"}), S("agenda.listar", {"clienteId": "c1", "recursoId": "r2", "status": "CANCELADO"}, ok([{"id": "a3"}])),
                                           S("agenda.listar", {"status": "ATIVO"}, ok([{"id": "a1"}, {"id": "a2"}])), S("agenda.listar", {"status": "X"}, err("ENTRADA_INVALIDA"))])
add("G08", "ordem cronológica", three() + [S("agenda.listar", {}, ok([{"id": "a1"}, {"id": "a2"}, {"id": "a3"}])),
                                            A("a0", "c3", "s30", "r3", D + "09:00Z"), S("agenda.listar", {}, ok([{"id": "a0"}, {"id": "a1"}, {"id": "a2"}, {"id": "a3"}]))])
add("G08", "persistência após reabertura", three() + [S("agenda.reagendar", {"id": "a1", "inicio": D + "15:00Z", "recursoId": "r1"}), S("agenda.listar", {"recursoId": "r1"}, ok([{"id": "a1", "inicio": D + "15:00Z"}]))])
add("G08", "arquivo corrompido preservado", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), CORRUPT("{x"), SNAP(), S("agenda.listar", {}, err("DADOS_CORROMPIDOS")), SAME(),
                                                       S("agenda.cancelar", {"id": "a1"}, err("DADOS_CORROMPIDOS")), SAME()], crit=True)

# Retenção
ret("R01", "intervalo semiaberto após reagendar", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), A("a2", "c2", "s60", "r1", D + "12:00Z"), S("agenda.reagendar", {"id": "a2", "inicio": D + "10:00Z", "recursoId": "r1"}, ok({"inicio": D + "10:00Z"})),
                                                            S("agenda.reagendar", {"id": "a2", "inicio": D + "09:59Z", "recursoId": "r1"}, err("CONFLITO"))])
ret("R01", "disponibilidade respeita fronteira", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), S("agenda.disponibilidade", {"recursoId": "r1", "servicoId": "s30", "de": D + "08:30Z", "ate": D + "09:30Z"}, ok([{"inicio": D + "08:30Z", "fim": D + "09:00Z"}]))])
ret("R02", "conflito de cliente ao reagendar", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), A("a2", "c1", "s30", "r2", D + "12:00Z"), S("agenda.reagendar", {"id": "a2", "inicio": D + "09:15Z", "recursoId": "r3"}, err("CONFLITO"))])
ret("R02", "conflito de recurso e cliente após cancelamento parcial", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), A("a2", "c2", "s60", "r2", D + "09:00Z"), S("agenda.cancelar", {"id": "a1"}),
                                                                              A("a3", "c2", "s30", "r1", D + "09:30Z", err("CONFLITO")), A("a4", "c3", "s30", "r1", D + "09:30Z", ok({"id": "a4"}))])
ret("R03", "cancelamento libera horário e mantém registro", base() + [A("a1", "c1", "s30", "r1", D + "09:00Z"), S("agenda.cancelar", {"id": "a1"}), A("a2", "c2", "s30", "r1", D + "09:00Z"),
                                                                      S("agenda.listar", {"status": "CANCELADO"}, ok([{"id": "a1", "status": "CANCELADO"}])), S("agenda.listar", {}, ok([{"id": "a1"}, {"id": "a2"}]))])
ret("R03", "cliente liberado após cancelar", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), S("agenda.cancelar", {"id": "a1"}), A("a2", "c1", "s30", "r2", D + "09:30Z", ok({"id": "a2"}))])
ret("R04", "reagendar mantém duração", base() + [A("a1", "c1", "s120", "r1", D + "09:00Z"), S("agenda.reagendar", {"id": "a1", "inicio": D + "13:15Z", "recursoId": "r1"}, ok({"fim": D + "15:15Z"}))])
ret("R04", "reagendamento falho não altera registro", base() + [A("a1", "c1", "s60", "r1", D + "09:00Z"), A("a2", "c2", "s60", "r1", D + "11:00Z"), S("agenda.reagendar", {"id": "a1", "inicio": D + "10:30Z", "recursoId": "r1"}, err("CONFLITO")),
                                                                S("agenda.listar", {"recursoId": "r1"}, ok([{"id": "a1", "inicio": D + "09:00Z", "fim": D + "10:00Z"}, {"id": "a2"}]))])

MUTANTS = [
    ("src/domain.ts", "&& toMin(x.inicio) < fim && ini < toMin(x.fim));", "&& toMin(x.inicio) <= fim && ini <= toMin(x.fim));"),
    ("src/domain.ts", "(x.recursoId === rec || x.clienteId === cli)", "(x.recursoId === rec)"),
    ("src/domain.ts", 'if (r.status !== "ATIVO") throw new AppError("CONFLITO", "somente ATIVO");', ""),
    ("src/domain.ts", "r.fim = fmt(ini + dur);", "r.fim = fmt(ini + 30);"),
]
