// Solução de referência PROTEGIDA do P06 TaskManager.
import { AppError } from "./errors.ts";

export type Handler = (state: any, args: any) => unknown;
const bad = (m?: string) => new AppError("ENTRADA_INVALIDA", m);
const isInt = (v: unknown): v is number => typeof v === "number" && Number.isSafeInteger(v);
const nonEmpty = (v: unknown): v is string => typeof v === "string" && v.trim() !== "";
const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
const ISO = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})Z$/;
const STATUS = ["PENDENTE", "EM_ANDAMENTO", "CONCLUIDA"];
const copy = (o: any) => JSON.parse(JSON.stringify(o));

export function initialState() {
  return { tarefas: [] as any[] };
}

function iso(v: unknown): string {
  if (typeof v !== "string") throw bad("data");
  const m = ISO.exec(v);
  if (!m) throw bad("data");
  const [y, mo, d, h, mi, s] = m.slice(1).map(Number);
  const dt = new Date(Date.UTC(y, mo - 1, d, h, mi, s));
  if (y < 1970 || dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d || h > 23 || mi > 59 || s > 59) throw bad("data");
  return v;
}
const prazoOrNull = (v: unknown) => (v === null || v === undefined ? null : iso(v));
const prio = (v: unknown): number => {
  if (!(isInt(v) && v >= 1 && v <= 5)) throw bad("prioridade");
  return v;
};

function tarefa(state: any, id: unknown) {
  if (!nonEmpty(id)) throw bad("id");
  const t = state.tarefas.find((x: any) => x.id === id);
  if (!t) throw new AppError("NAO_ENCONTRADO", String(id));
  return t;
}

function reaches(state: any, from: string, target: string, seen = new Set<string>()): boolean {
  if (from === target) return true;
  if (seen.has(from)) return false;
  seen.add(from);
  const t = state.tarefas.find((x: any) => x.id === from);
  return !!t && t.dependencias.some((d: string) => reaches(state, d, target, seen));
}

export const handlers: Record<string, Handler> = {
  "tarefa.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.titulo)) throw bad();
    const p = prio(a.prioridade);
    const prazo = prazoOrNull(a.prazo);
    if (state.tarefas.some((x: any) => x.id === a.id)) throw new AppError("DUPLICADO");
    const t = { id: a.id, titulo: a.titulo, prioridade: p, prazo, status: "PENDENTE", dependencias: [] as string[] };
    state.tarefas.push(t);
    return copy(t);
  },
  "tarefa.obter": (state, a) => copy(tarefa(state, a.id)),
  "tarefa.prioridade": (state, a) => {
    const t = tarefa(state, a.id);
    const p = prio(a.prioridade);
    if (t.status === "CONCLUIDA") throw new AppError("CONFLITO", "concluída");
    t.prioridade = p;
    return copy(t);
  },
  "tarefa.prazo": (state, a) => {
    const t = tarefa(state, a.id);
    const p = a.prazo === undefined ? (() => { throw bad("prazo"); })() : prazoOrNull(a.prazo);
    if (t.status === "CONCLUIDA") throw new AppError("CONFLITO", "concluída");
    t.prazo = p;
    return copy(t);
  },
  "tarefa.atrasadas": (state, a) => {
    const agora = iso(a.agora);
    return state.tarefas.filter((t: any) => t.status !== "CONCLUIDA" && t.prazo !== null && t.prazo < agora)
      .sort((x: any, y: any) => cmp(x.prazo, y.prazo) || cmp(x.id, y.id)).map(copy);
  },
  "tarefa.dependencia": (state, a) => {
    const t = tarefa(state, a.id);
    if (!nonEmpty(a.dependeDe)) throw bad("dependeDe");
    const d = tarefa(state, a.dependeDe);
    if (t.id === d.id) throw bad("auto dependência");
    if (t.dependencias.includes(d.id)) throw new AppError("DUPLICADO");
    if (t.status !== "PENDENTE") throw new AppError("CONFLITO", "somente PENDENTE");
    if (reaches(state, d.id, t.id)) throw new AppError("CONFLITO", "ciclo");
    t.dependencias.push(d.id);
    return copy(t);
  },
  "tarefa.ordenar": (state) => {
    const rest = state.tarefas.filter((t: any) => t.status !== "CONCLUIDA");
    const open = new Set<string>(rest.map((t: any) => t.id));
    const out: string[] = [];
    const byPrazo = (x: any, y: any) => (x.prazo === y.prazo ? 0 : x.prazo === null ? 1 : y.prazo === null ? -1 : cmp(x.prazo, y.prazo));
    const better = (x: any, y: any) => y.prioridade - x.prioridade || byPrazo(x, y) || cmp(x.id, y.id);
    while (open.size) {
      const elig = rest.filter((t: any) => open.has(t.id) && t.dependencias.every((d: string) => !open.has(d)));
      elig.sort(better);
      out.push(elig[0].id);
      open.delete(elig[0].id);
    }
    return out;
  },
  "tarefa.status": (state, a) => {
    const t = tarefa(state, a.id);
    if (!STATUS.includes(a.status)) throw bad("status");
    const from = STATUS.indexOf(t.status), to = STATUS.indexOf(a.status);
    if (to !== from + 1) throw new AppError("CONFLITO", "transição inválida");
    if (a.status === "CONCLUIDA" && !t.dependencias.every((d: string) => tarefa(state, d).status === "CONCLUIDA")) throw new AppError("CONFLITO", "dependências pendentes");
    t.status = a.status;
    return copy(t);
  },
  "tarefa.relatorio": (state) => {
    const porStatus: Record<string, number> = { PENDENTE: 0, EM_ANDAMENTO: 0, CONCLUIDA: 0 };
    let bloqueadas = 0;
    for (const t of state.tarefas) {
      porStatus[t.status]++;
      if (t.status !== "CONCLUIDA" && t.dependencias.some((d: string) => tarefa(state, d).status !== "CONCLUIDA")) bloqueadas++;
    }
    return { porStatus, bloqueadas };
  },
  "tarefa.listar": (state, a) => {
    if (a.status !== undefined && !STATUS.includes(a.status)) throw bad("status");
    return state.tarefas.filter((t: any) => a.status === undefined || t.status === a.status).sort((x: any, y: any) => cmp(x.id, y.id)).map(copy);
  },
};
