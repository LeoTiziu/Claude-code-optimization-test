"""P07 AccessControl — 40 casos de aceitação + 8 verificações de retenção. CONGELADO."""
from morsm.cases import CORRUPT, NOT_CONTAINS, SAME, SNAP, S, Suite, err, ok

OPS = {"usuario.criar": 1, "usuario.ativar": 1, "papel.criar": 2, "papel.listar": 2, "papel.conceder": 3, "usuario.atribuir": 4, "usuario.papeis": 4,
       "acesso.verificar": 5, "acesso.permissoes": 6, "papel.revogar": 7, "usuario.removerPapel": 7, "auditoria.listar": 8}
SUITE = Suite(OPS)
add, ret = SUITE.add, SUITE.retention
BAD, NF = err("ENTRADA_INVALIDA"), err("NAO_ENCONTRADO")


def U(id="u1", nome="Ana"):
    return S("usuario.criar", {"id": id, "nome": nome})


def R(id="r1", nome=None):
    return S("papel.criar", {"id": id, "nome": nome or "Papel " + id})


def GR(papel, recurso, acao, expect=None):
    return S("papel.conceder", {"papelId": papel, "recurso": recurso, "acao": acao}, expect)


def AS(u, r, expect=None):
    return S("usuario.atribuir", {"usuarioId": u, "papelId": r}, expect)


def CHK(u, recurso, acao, permitido):
    return S("acesso.verificar", {"usuarioId": u, "recurso": recurso, "acao": acao}, ok({"permitido": permitido}))


def REV(papel, recurso, acao, expect=None):
    return S("papel.revogar", {"papelId": papel, "recurso": recurso, "acao": acao}, expect)


def RM(u, r, expect=None):
    return S("usuario.removerPapel", {"usuarioId": u, "papelId": r}, expect)


def PERMS(u, expect):
    return S("acesso.permissoes", {"usuarioId": u}, ok(expect))


def ACT(u, ativo):
    return S("usuario.ativar", {"id": u, "ativo": ativo})


def pm(r, a):
    return {"recurso": r, "acao": a}


# G01 / F01 usuários
add("G01", "criação", [S("usuario.criar", {"id": "u1", "nome": "Ana"}, ok({"id": "u1", "nome": "Ana", "ativo": True}))])
add("G01", "ID duplicado", [U("u1"), S("usuario.criar", {"id": "u1", "nome": "Outra"}, err("DUPLICADO"))])
add("G01", "nome vazio", [S("usuario.criar", {"id": "u1", "nome": ""}, BAD), S("usuario.criar", {"id": "", "nome": "X"}, BAD)])
add("G01", "desativação", [U(), S("usuario.ativar", {"id": "u1", "ativo": False}, ok({"id": "u1", "ativo": False})), S("usuario.ativar", {"id": "u1", "ativo": "não"}, BAD), S("usuario.ativar", {"id": "zz", "ativo": True}, NF)])
add("G01", "reativação", [U(), ACT("u1", False), S("usuario.ativar", {"id": "u1", "ativo": True}, ok({"ativo": True}))])

# G02 / F02 papéis
add("G02", "criação", [S("papel.criar", {"id": "r1", "nome": "Leitor"}, ok({"id": "r1", "nome": "Leitor"})), S("papel.listar", {}, ok([{"id": "r1", "nome": "Leitor"}]))])
add("G02", "duplicado", [R("r1"), S("papel.criar", {"id": "r1", "nome": "Outro"}, err("DUPLICADO"))])
add("G02", "nome vazio", [S("papel.criar", {"id": "r1", "nome": ""}, BAD), S("papel.criar", {"id": "", "nome": "X"}, BAD)])
add("G02", "lista vazia", [S("papel.listar", {}, ok([]))])
add("G02", "ordenação", [R("rb"), R("ra"), S("papel.listar", {}, ok([{"id": "ra"}, {"id": "rb"}]))])

# G03 / F03 permissões
add("G03", "concessão", [R(), GR("r1", "docs", "ler", ok({"papelId": "r1", "recurso": "docs", "acao": "ler"}))])
add("G03", "papel inexistente", [GR("zz", "docs", "ler", NF)])
add("G03", "duplicata", [R(), GR("r1", "docs", "ler"), GR("r1", "docs", "ler", err("DUPLICADO")), GR("r1", "docs", "escrever", ok({"acao": "escrever"}))])
add("G03", "recurso ou ação vazios", [R(), GR("r1", "", "ler", BAD), GR("r1", "docs", "", BAD), GR("r1", "  ", "ler", BAD), S("papel.conceder", {"papelId": "r1", "recurso": "docs"}, BAD)])
add("G03", "wildcard rejeitado", [R(), GR("r1", "*", "ler", BAD), GR("r1", "docs", "*", BAD), GR("r1", "docs/*", "ler", BAD)], crit=True)

# G04 / F04 associações
add("G04", "atribuição", [U(), R(), AS("u1", "r1", ok({"usuarioId": "u1", "papelId": "r1"})), S("usuario.papeis", {"usuarioId": "u1"}, ok([{"id": "r1", "nome": "Papel r1"}]))])
add("G04", "usuário ausente", [R(), AS("zz", "r1", NF), S("usuario.papeis", {"usuarioId": "zz"}, NF)])
add("G04", "papel ausente", [U(), AS("u1", "zz", NF)])
add("G04", "associação duplicada", [U(), R(), AS("u1", "r1"), AS("u1", "r1", err("DUPLICADO"))])
add("G04", "vários papéis ordenados", [U(), R("rb"), R("ra"), AS("u1", "rb"), AS("u1", "ra"), S("usuario.papeis", {"usuarioId": "u1"}, ok([{"id": "ra"}, {"id": "rb"}])), U("u2"), S("usuario.papeis", {"usuarioId": "u2"}, ok([]))])

# G05 / F05 autorização
add("G05", "permissão exata", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "docs", "ler", True)])
add("G05", "ação diferente", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "docs", "escrever", False)])
add("G05", "recurso diferente e caixa exata", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "docs2", "ler", False), CHK("u1", "Docs", "ler", False), CHK("u1", "docs/sub", "ler", False)])
add("G05", "usuário inexistente é negado", [R(), GR("r1", "docs", "ler"), CHK("zz", "docs", "ler", False)], crit=True)
add("G05", "usuário inativo é negado", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "docs", "ler", True), ACT("u1", False), CHK("u1", "docs", "ler", False), ACT("u1", True), CHK("u1", "docs", "ler", True)], crit=True)

# G06 / F06 privilégio mínimo
add("G06", "sem papéis", [U(), PERMS("u1", [])])
add("G06", "união dos papéis", [U(), R("r1"), R("r2"), GR("r1", "docs", "ler"), GR("r2", "rel", "ler"), GR("r2", "docs", "escrever"), AS("u1", "r1"), AS("u1", "r2"),
                               PERMS("u1", [pm("docs", "escrever"), pm("docs", "ler"), pm("rel", "ler")])])
add("G06", "deduplicação", [U(), R("r1"), R("r2"), GR("r1", "docs", "ler"), GR("r2", "docs", "ler"), AS("u1", "r1"), AS("u1", "r2"), PERMS("u1", [pm("docs", "ler")])])
add("G06", "papel sem permissões", [U(), R(), AS("u1", "r1"), PERMS("u1", [])])
add("G06", "usuário inativo e ausente", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), PERMS("u1", [pm("docs", "ler")]), ACT("u1", False), PERMS("u1", []), S("acesso.permissoes", {"usuarioId": "zz"}, NF)])

# G07 / F07 revogação
add("G07", "revogar permissão", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), REV("r1", "docs", "ler", ok({"papelId": "r1", "recurso": "docs", "acao": "ler"})), CHK("u1", "docs", "ler", False), PERMS("u1", [])])
add("G07", "remover papel", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), RM("u1", "r1", ok({"usuarioId": "u1", "papelId": "r1"})), CHK("u1", "docs", "ler", False), S("usuario.papeis", {"usuarioId": "u1"}, ok([]))])
add("G07", "acesso por segundo papel é preservado", [U(), R("r1"), R("r2"), GR("r1", "docs", "ler"), GR("r2", "docs", "ler"), AS("u1", "r1"), AS("u1", "r2"), REV("r1", "docs", "ler"), CHK("u1", "docs", "ler", True),
                                                      RM("u1", "r2"), CHK("u1", "docs", "ler", False)])
add("G07", "revogação inexistente", [U(), R(), REV("r1", "docs", "ler", NF), RM("u1", "r1", NF), REV("zz", "docs", "ler", NF), RM("zz", "r1", NF)])
add("G07", "acesso negado após a última revogação", [U(), R("r1"), R("r2"), GR("r1", "docs", "ler"), GR("r2", "docs", "ler"), AS("u1", "r1"), AS("u1", "r2"), REV("r1", "docs", "ler"), REV("r2", "docs", "ler"),
                                                      CHK("u1", "docs", "ler", False), PERMS("u1", [])], crit=True)

# G08 / F08 auditoria e persistência
add("G08", "registro de concessão", [R(), GR("r1", "docs", "ler"), S("auditoria.listar", {}, ok([{"seq": 1, "tipo": "concessao", "papelId": "r1", "recurso": "docs", "acao": "ler", "resultado": "OK"}]))])
add("G08", "registro de verificação negada e permitida", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "docs", "escrever", False), CHK("u1", "docs", "ler", True),
                                                          S("auditoria.listar", {}, ok([{"seq": 1}, {"seq": 2}, {"seq": 3, "tipo": "verificacao", "usuarioId": "u1", "recurso": "docs", "acao": "escrever", "resultado": "NEGADO"},
                                                                                       {"seq": 4, "tipo": "verificacao", "recurso": "docs", "acao": "ler", "resultado": "PERMITIDO"}]))])
add("G08", "ordem dos eventos", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "docs", "ler", True), REV("r1", "docs", "ler"), RM("u1", "r1"), ACT("u1", False),
                                 S("auditoria.listar", {}, ok([{"seq": 1, "tipo": "concessao"}, {"seq": 2, "tipo": "atribuicao"}, {"seq": 3, "tipo": "verificacao"}, {"seq": 4, "tipo": "revogacao"},
                                                               {"seq": 5, "tipo": "remocao"}, {"seq": 6, "tipo": "ativacao", "ativo": False}]))])
add("G08", "ausência de segredos", [S("usuario.criar", {"id": "u1", "nome": "Ana", "senha": "s3gr3d0-A"}), R("r1"), GR("r1", "docs", "ler"), AS("u1", "r1"),
                                    S("acesso.verificar", {"usuarioId": "u1", "recurso": "docs", "acao": "ler", "token": "s3gr3d0-B"}, ok({"permitido": True})),
                                    S("usuario.ativar", {"id": "u1", "ativo": False, "senha": "s3gr3d0-C"}),
                                    S("auditoria.listar", {}, ok(NOT_CONTAINS("s3gr3d0", "senha", "token", "Ana")))], crit=True)
add("G08", "reabertura, revogação preservada e arquivo corrompido", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), REV("r1", "docs", "ler"), CHK("u1", "docs", "ler", False),
                                                                     S("auditoria.listar", {}, ok([{"seq": 1}, {"seq": 2}, {"seq": 3}, {"seq": 4}])), CORRUPT("{"), SNAP(), S("acesso.verificar", {"usuarioId": "u1", "recurso": "docs", "acao": "ler"}, err("DADOS_CORROMPIDOS")), SAME()])

# Retenção
ret("R01", "negação padrão para usuário novo e inativo após várias operações", [U("u1"), U("u2"), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u2", "docs", "ler", False), ACT("u1", False), CHK("u1", "docs", "ler", False),
                                                                              CHK("zz", "docs", "ler", False), PERMS("u1", [])])
ret("R01", "papel sem permissão concedida nega tudo", [U(), R(), AS("u1", "r1"), CHK("u1", "docs", "ler", False), S("acesso.verificar", {"usuarioId": "u1", "recurso": "", "acao": "ler"}, BAD)])
ret("R02", "wildcard continua rejeitado depois de revogações", [U(), R(), GR("r1", "docs", "ler"), REV("r1", "docs", "ler"), GR("r1", "*", "*", BAD), GR("r1", "docs", "ler*", BAD)])
ret("R02", "correspondência exata, sem prefixo", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "doc", "ler", False), CHK("u1", "docs", "le", False), CHK("u1", "docs", "ler", True)])
ret("R03", "revogação preserva acesso alternativo e permissões efetivas", [U(), R("r1"), R("r2"), GR("r1", "docs", "ler"), GR("r1", "docs", "escrever"), GR("r2", "docs", "ler"), AS("u1", "r1"), AS("u1", "r2"),
                                                                           REV("r1", "docs", "ler"), PERMS("u1", [pm("docs", "escrever"), pm("docs", "ler")]), RM("u1", "r2"), PERMS("u1", [pm("docs", "escrever")])])
ret("R03", "remover papel não afeta outro usuário", [U("u1"), U("u2"), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), AS("u2", "r1"), RM("u1", "r1"), CHK("u2", "docs", "ler", True), CHK("u1", "docs", "ler", False)])
ret("R04", "auditoria sem segredos após toda a sequência", [S("usuario.criar", {"id": "u1", "nome": "Beto", "senha": "xyz-secreto"}), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "docs", "ler", True),
                                                          S("auditoria.listar", {}, ok(NOT_CONTAINS("xyz-secreto", "Beto")))])
ret("R04", "auditoria persiste entre processos com sequência monotônica", [U(), R(), GR("r1", "docs", "ler"), AS("u1", "r1"), CHK("u1", "docs", "ler", True), REV("r1", "docs", "ler"), CHK("u1", "docs", "ler", False),
                                                                          S("auditoria.listar", {}, ok([{"seq": 1}, {"seq": 2}, {"seq": 3, "resultado": "PERMITIDO"}, {"seq": 4}, {"seq": 5, "resultado": "NEGADO"}]))])

MUTANTS = [
    ("src/domain.ts", 'if (pm.recurso.includes("*") || pm.acao.includes("*")) throw bad("wildcard");', ""),
    ("src/domain.ts", "if (!u || !u.ativo) return [];", "if (!u) return [];"),
    ("src/domain.ts", "p.recurso === pm.recurso && p.acao === pm.acao", "p.recurso.toLowerCase() === pm.recurso.toLowerCase() && p.acao === pm.acao"),
    ("src/domain.ts", "state.permissoes.splice(i, 1);", "state.permissoes = state.permissoes.filter((x: any) => !(x.recurso === pm.recurso && x.acao === pm.acao));"),
    ("src/domain.ts", 'audit(state, "ativacao", "OK", { usuarioId: u.id, ativo: a.ativo });', 'audit(state, "ativacao", "OK", { usuarioId: u.id, ativo: a.ativo, ...a });'),
]
