// Solução de referência PROTEGIDA do P05 OrderManager.
import { AppError } from "./errors.ts";

export type Handler = (state: any, args: any) => unknown;
const bad = (m?: string) => new AppError("ENTRADA_INVALIDA", m);
const isInt = (v: unknown): v is number => typeof v === "number" && Number.isSafeInteger(v);
const nonEmpty = (v: unknown): v is string => typeof v === "string" && v.trim() !== "";
const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
const STATUS = ["ABERTO", "CONFIRMADO", "CANCELADO"];

export function initialState() {
  return { clientes: [] as any[], produtos: [] as any[], pedidos: [] as any[] };
}

const copy = (o: any) => JSON.parse(JSON.stringify(o));

function pedido(state: any, id: unknown) {
  if (!nonEmpty(id)) throw bad("id");
  const p = state.pedidos.find((x: any) => x.id === id);
  if (!p) throw new AppError("NAO_ENCONTRADO", "pedido");
  return p;
}

function recompute(p: any, bps: number) {
  let sub = 0;
  for (const it of p.itens) {
    const v = it.precoUnitarioCentavos * it.quantidade;
    if (!Number.isSafeInteger(v) || !Number.isSafeInteger(sub + v)) throw bad("overflow");
    sub += v;
  }
  const desc = Number((BigInt(sub) * BigInt(bps) + 5000n) / 10000n);
  p.descontoBps = bps;
  p.subtotalCentavos = sub;
  p.totalCentavos = sub - desc;
}

export const handlers: Record<string, Handler> = {
  "cliente.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.nome)) throw bad();
    if (state.clientes.some((c: any) => c.id === a.id)) throw new AppError("DUPLICADO");
    const c = { id: a.id, nome: a.nome };
    state.clientes.push(c);
    return { ...c };
  },
  "cliente.listar": (state) => [...state.clientes].sort((x: any, y: any) => cmp(x.id, y.id)).map((c: any) => ({ ...c })),
  "produto.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.nome) || !(isInt(a.precoCentavos) && a.precoCentavos >= 0) || !(isInt(a.estoque) && a.estoque >= 0)) throw bad();
    if (state.produtos.some((c: any) => c.id === a.id)) throw new AppError("DUPLICADO");
    const p = { id: a.id, nome: a.nome, precoCentavos: a.precoCentavos, estoque: a.estoque };
    state.produtos.push(p);
    return { ...p };
  },
  "produto.listar": (state) => [...state.produtos].sort((x: any, y: any) => cmp(x.id, y.id)).map((c: any) => ({ ...c })),
  "pedido.criar": (state, a) => {
    if (!nonEmpty(a.id) || !nonEmpty(a.clienteId) || !Array.isArray(a.itens) || a.itens.length === 0) throw bad();
    const seen = new Set<string>();
    for (const it of a.itens) {
      if (typeof it !== "object" || it === null || !nonEmpty(it.produtoId) || !(isInt(it.quantidade) && it.quantidade > 0)) throw bad("item");
      if (seen.has(it.produtoId)) throw bad("item duplicado");
      seen.add(it.produtoId);
    }
    if (!state.clientes.some((c: any) => c.id === a.clienteId)) throw new AppError("NAO_ENCONTRADO", "cliente");
    const itens = a.itens.map((it: any) => {
      const p = state.produtos.find((x: any) => x.id === it.produtoId);
      if (!p) throw new AppError("NAO_ENCONTRADO", "produto");
      return { produtoId: it.produtoId, quantidade: it.quantidade, precoUnitarioCentavos: p.precoCentavos };
    });
    if (state.pedidos.some((x: any) => x.id === a.id)) throw new AppError("DUPLICADO");
    const p: any = { id: a.id, clienteId: a.clienteId, itens, descontoBps: 0, status: "ABERTO", subtotalCentavos: 0, totalCentavos: 0 };
    recompute(p, 0);
    state.pedidos.push(p);
    return copy(p);
  },
  "pedido.desconto": (state, a) => {
    const p = pedido(state, a.id);
    if (!(isInt(a.descontoBps) && a.descontoBps >= 0 && a.descontoBps <= 3000)) throw bad("descontoBps");
    if (p.status !== "ABERTO") throw new AppError("CONFLITO", "somente ABERTO");
    recompute(p, a.descontoBps);
    return copy(p);
  },
  "pedido.obter": (state, a) => copy(pedido(state, a.id)),
  "pedido.confirmar": (state, a) => {
    const p = pedido(state, a.id);
    if (p.status !== "ABERTO") throw new AppError("CONFLITO", "somente ABERTO");
    for (const it of p.itens) {
      const pr = state.produtos.find((x: any) => x.id === it.produtoId);
      if (!pr || pr.estoque < it.quantidade) throw new AppError("CONFLITO", "estoque insuficiente");
    }
    for (const it of p.itens) state.produtos.find((x: any) => x.id === it.produtoId).estoque -= it.quantidade;
    p.status = "CONFIRMADO";
    return copy(p);
  },
  "pedido.cancelar": (state, a) => {
    const p = pedido(state, a.id);
    if (p.status === "CANCELADO") throw new AppError("CONFLITO", "já cancelado");
    if (p.status === "CONFIRMADO") for (const it of p.itens) state.produtos.find((x: any) => x.id === it.produtoId).estoque += it.quantidade;
    p.status = "CANCELADO";
    return copy(p);
  },
  "pedido.relatorio": (state) => {
    const porStatus: Record<string, number> = { ABERTO: 0, CONFIRMADO: 0, CANCELADO: 0 };
    let receita = 0;
    for (const p of state.pedidos) {
      porStatus[p.status]++;
      if (p.status === "CONFIRMADO") receita += p.totalCentavos;
    }
    return { porStatus, receitaCentavos: receita };
  },
  "pedido.listar": (state, a) => {
    if (a.status !== undefined && !STATUS.includes(a.status)) throw bad("status");
    return state.pedidos.filter((p: any) => a.status === undefined || p.status === a.status).sort((x: any, y: any) => cmp(x.id, y.id)).map(copy);
  },
};
