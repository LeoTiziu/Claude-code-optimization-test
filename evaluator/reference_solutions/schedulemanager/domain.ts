// Solução de referência PROTEGIDA do P02 ScheduleManager.
import { AppError } from "./errors.ts";

export type Handler = (state: any, args: any) => unknown;
const bad = (m?: string) => new AppError("ENTRADA_INVALIDA", m);
const isInt = (v: unknown): v is number => typeof v === "number" && Number.isSafeInteger(v);
const nonEmpty = (v: unknown): v is string => typeof v === "string" && v.trim() !== "";
const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
const TIME = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})Z$/;

export function initialState() {
  return { clientes: [] as any[], servicos: [] as any[], agenda: [] as any[] };
}

function toMin(s: unknown): number {
  if (typeof s !== "string") throw bad("data");
  const m = TIME.exec(s);
  if (!m) throw bad("data");
  const [y, mo, d, h, mi] = m.slice(1).map(Number);
  const t = Date.UTC(y, mo - 1, d, h, mi);
  const dt = new Date(t);
  if (y < 1970 || dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d || h > 23 || mi > 59) throw bad("data");
  return t / 60000;
}
const fmt = (min: number) => new Date(min * 60000).toISOString().slice(0, 16) + "Z";
const out = (a: any) => ({ ...a });

function conflicts(state: any, cli: string, rec: string, ini: number, fim: number, ignore?: string): boolean {
  return state.agenda.some((x: any) => x.status === "ATIVO" && x.id !== ignore && (x.recursoId === rec || x.clienteId === cli)
    && toMin(x.inicio) < fim && ini < toMin(x.fim));
}

export const handlers: Record<string, Handler> = {
  "cliente.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.nome)) throw bad();
    if (state.clientes.some((c: any) => c.id === a.id)) throw new AppError("DUPLICADO");
    const c = { id: a.id, nome: a.nome };
    state.clientes.push(c);
    return out(c);
  },
  "cliente.listar": (state) => [...state.clientes].sort((x: any, y: any) => cmp(x.id, y.id)).map(out),
  "servico.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.nome) || !(isInt(a.duracaoMinutos) && a.duracaoMinutos >= 1 && a.duracaoMinutos <= 480)) throw bad();
    if (state.servicos.some((c: any) => c.id === a.id)) throw new AppError("DUPLICADO");
    const s = { id: a.id, nome: a.nome, duracaoMinutos: a.duracaoMinutos };
    state.servicos.push(s);
    return out(s);
  },
  "servico.listar": (state) => [...state.servicos].sort((x: any, y: any) => cmp(x.id, y.id)).map(out),
  "agenda.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.clienteId) || !nonEmpty(a.servicoId) || !nonEmpty(a.recursoId)) throw bad();
    const ini = toMin(a.inicio);
    if (!state.clientes.some((c: any) => c.id === a.clienteId)) throw new AppError("NAO_ENCONTRADO", "cliente");
    const s = state.servicos.find((x: any) => x.id === a.servicoId);
    if (!s) throw new AppError("NAO_ENCONTRADO", "servico");
    if (state.agenda.some((x: any) => x.id === a.id)) throw new AppError("DUPLICADO");
    const fim = ini + s.duracaoMinutos;
    if (conflicts(state, a.clienteId, a.recursoId, ini, fim)) throw new AppError("CONFLITO");
    const r = { id: a.id, clienteId: a.clienteId, servicoId: a.servicoId, recursoId: a.recursoId, inicio: fmt(ini), fim: fmt(fim), status: "ATIVO" };
    state.agenda.push(r);
    return out(r);
  },
  "agenda.disponibilidade": (state, a) => {
    if (!nonEmpty(a.recursoId) || !nonEmpty(a.servicoId)) throw bad();
    const de = toMin(a.de), ate = toMin(a.ate);
    if (de >= ate) throw bad("janela");
    const s = state.servicos.find((x: any) => x.id === a.servicoId);
    if (!s) throw new AppError("NAO_ENCONTRADO", "servico");
    const res: any[] = [];
    for (let t = de; t + s.duracaoMinutos <= ate; t += 15) {
      const busy = state.agenda.some((x: any) => x.status === "ATIVO" && x.recursoId === a.recursoId && toMin(x.inicio) < t + s.duracaoMinutos && t < toMin(x.fim));
      if (!busy) res.push({ inicio: fmt(t), fim: fmt(t + s.duracaoMinutos) });
    }
    return res;
  },
  "agenda.cancelar": (state, a) => {
    if (!nonEmpty(a.id)) throw bad();
    const r = state.agenda.find((x: any) => x.id === a.id);
    if (!r) throw new AppError("NAO_ENCONTRADO");
    if (r.status !== "ATIVO") throw new AppError("CONFLITO", "já cancelado");
    r.status = "CANCELADO";
    return out(r);
  },
  "agenda.reagendar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.recursoId)) throw bad();
    const ini = toMin(a.inicio);
    const r = state.agenda.find((x: any) => x.id === a.id);
    if (!r) throw new AppError("NAO_ENCONTRADO");
    if (r.status !== "ATIVO") throw new AppError("CONFLITO", "somente ATIVO");
    const dur = toMin(r.fim) - toMin(r.inicio);
    if (conflicts(state, r.clienteId, a.recursoId, ini, ini + dur, r.id)) throw new AppError("CONFLITO");
    r.inicio = fmt(ini);
    r.fim = fmt(ini + dur);
    r.recursoId = a.recursoId;
    return out(r);
  },
  "agenda.listar": (state, a) => {
    if (a.status !== undefined && a.status !== "ATIVO" && a.status !== "CANCELADO") throw bad("status");
    for (const k of ["clienteId", "recursoId"]) if (a[k] !== undefined && typeof a[k] !== "string") throw bad(k);
    return state.agenda
      .filter((x: any) => (a.clienteId === undefined || x.clienteId === a.clienteId) && (a.recursoId === undefined || x.recursoId === a.recursoId)
        && (a.status === undefined || x.status === a.status))
      .sort((x: any, y: any) => cmp(x.inicio, y.inicio) || cmp(x.id, y.id)).map(out);
  },
};
