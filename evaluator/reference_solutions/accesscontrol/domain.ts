// Solução de referência PROTEGIDA do P07 AccessControl.
import { AppError } from "./errors.ts";

export type Handler = (state: any, args: any) => unknown;
const bad = (m?: string) => new AppError("ENTRADA_INVALIDA", m);
const nonEmpty = (v: unknown): v is string => typeof v === "string" && v.trim() !== "";
const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
const copy = (o: any) => JSON.parse(JSON.stringify(o));

export function initialState() {
  return { usuarios: [] as any[], papeis: [] as any[], permissoes: [] as any[], atribuicoes: [] as any[], auditoria: [] as any[] };
}

function audit(state: any, tipo: string, resultado: string, ctx: Record<string, unknown>) {
  state.auditoria.push({ seq: state.auditoria.length + 1, tipo, ...ctx, resultado });
}
const usuario = (state: any, id: unknown) => {
  if (!nonEmpty(id)) throw bad("usuarioId");
  const u = state.usuarios.find((x: any) => x.id === id);
  if (!u) throw new AppError("NAO_ENCONTRADO", "usuario");
  return u;
};
const papel = (state: any, id: unknown) => {
  if (!nonEmpty(id)) throw bad("papelId");
  const p = state.papeis.find((x: any) => x.id === id);
  if (!p) throw new AppError("NAO_ENCONTRADO", "papel");
  return p;
};
function perm(a: any) {
  if (!nonEmpty(a.recurso) || !nonEmpty(a.acao)) throw bad("recurso/acao");
  return { recurso: a.recurso as string, acao: a.acao as string };
}
function effective(state: any, uid: string): { recurso: string; acao: string }[] {
  const u = state.usuarios.find((x: any) => x.id === uid);
  if (!u || !u.ativo) return [];
  const roles = state.atribuicoes.filter((x: any) => x.usuarioId === uid).map((x: any) => x.papelId);
  const seen = new Set<string>();
  const out: { recurso: string; acao: string }[] = [];
  for (const p of state.permissoes) {
    const k = JSON.stringify([p.recurso, p.acao]);
    if (roles.includes(p.papelId) && !seen.has(k)) {
      seen.add(k);
      out.push({ recurso: p.recurso, acao: p.acao });
    }
  }
  return out.sort((x, y) => cmp(x.recurso, y.recurso) || cmp(x.acao, y.acao));
}

export const handlers: Record<string, Handler> = {
  "usuario.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.nome)) throw bad();
    if (state.usuarios.some((x: any) => x.id === a.id)) throw new AppError("DUPLICADO");
    const u = { id: a.id, nome: a.nome, ativo: true };
    state.usuarios.push(u);
    return { ...u };
  },
  "usuario.ativar": (state, a) => {
    const u = usuario(state, a.id);
    if (typeof a.ativo !== "boolean") throw bad("ativo");
    u.ativo = a.ativo;
    audit(state, "ativacao", "OK", { usuarioId: u.id, ativo: a.ativo });
    return { ...u };
  },
  "papel.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.nome)) throw bad();
    if (state.papeis.some((x: any) => x.id === a.id)) throw new AppError("DUPLICADO");
    const p = { id: a.id, nome: a.nome };
    state.papeis.push(p);
    return { ...p };
  },
  "papel.listar": (state) => [...state.papeis].sort((x: any, y: any) => cmp(x.id, y.id)).map((p: any) => ({ ...p })),
  "papel.conceder": (state, a) => {
    const p = papel(state, a.papelId);
    const pm = perm(a);
    if (pm.recurso.includes("*") || pm.acao.includes("*")) throw bad("wildcard");
    if (state.permissoes.some((x: any) => x.papelId === p.id && x.recurso === pm.recurso && x.acao === pm.acao)) throw new AppError("DUPLICADO");
    state.permissoes.push({ papelId: p.id, ...pm });
    audit(state, "concessao", "OK", { papelId: p.id, ...pm });
    return { papelId: p.id, ...pm };
  },
  "usuario.atribuir": (state, a) => {
    const u = usuario(state, a.usuarioId);
    const p = papel(state, a.papelId);
    if (state.atribuicoes.some((x: any) => x.usuarioId === u.id && x.papelId === p.id)) throw new AppError("DUPLICADO");
    state.atribuicoes.push({ usuarioId: u.id, papelId: p.id });
    audit(state, "atribuicao", "OK", { usuarioId: u.id, papelId: p.id });
    return { usuarioId: u.id, papelId: p.id };
  },
  "usuario.papeis": (state, a) => {
    const u = usuario(state, a.usuarioId);
    return state.atribuicoes.filter((x: any) => x.usuarioId === u.id).map((x: any) => copy(papel(state, x.papelId))).sort((x: any, y: any) => cmp(x.id, y.id));
  },
  "acesso.verificar": (state, a) => {
    if (!nonEmpty(a.usuarioId)) throw bad("usuarioId");
    const pm = perm(a);
    const allowed = effective(state, a.usuarioId).some((p) => p.recurso === pm.recurso && p.acao === pm.acao);
    audit(state, "verificacao", allowed ? "PERMITIDO" : "NEGADO", { usuarioId: a.usuarioId, ...pm });
    return { permitido: allowed };
  },
  "acesso.permissoes": (state, a) => {
    const u = usuario(state, a.usuarioId);
    return effective(state, u.id);
  },
  "papel.revogar": (state, a) => {
    const p = papel(state, a.papelId);
    const pm = perm(a);
    const i = state.permissoes.findIndex((x: any) => x.papelId === p.id && x.recurso === pm.recurso && x.acao === pm.acao);
    if (i < 0) throw new AppError("NAO_ENCONTRADO", "permissão");
    state.permissoes.splice(i, 1);
    audit(state, "revogacao", "OK", { papelId: p.id, ...pm });
    return { papelId: p.id, ...pm };
  },
  "usuario.removerPapel": (state, a) => {
    const u = usuario(state, a.usuarioId);
    const p = papel(state, a.papelId);
    const i = state.atribuicoes.findIndex((x: any) => x.usuarioId === u.id && x.papelId === p.id);
    if (i < 0) throw new AppError("NAO_ENCONTRADO", "associação");
    state.atribuicoes.splice(i, 1);
    audit(state, "remocao", "OK", { usuarioId: u.id, papelId: p.id });
    return { usuarioId: u.id, papelId: p.id };
  },
  "auditoria.listar": (state) => copy(state.auditoria),
};
