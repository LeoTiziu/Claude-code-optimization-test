// Solução de referência PROTEGIDA do P01 StockManager (domínio; o molde de CLI é comum).
import { AppError } from "./errors.ts";

export type Handler = (state: any, args: any) => unknown;
const bad = (m?: string) => new AppError("ENTRADA_INVALIDA", m);
const isInt = (v: unknown): v is number => typeof v === "number" && Number.isSafeInteger(v);
const nonEmpty = (v: unknown): v is string => typeof v === "string" && v.trim() !== "";
const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
const normSku = (s: string) => s.trim().toUpperCase();

export function initialState() {
  return { produtos: [] as any[], movimentos: [] as any[] };
}

function find(state: any, id: unknown) {
  if (!nonEmpty(id)) throw bad("id inválido");
  const p = state.produtos.find((x: any) => x.id === id);
  if (!p) throw new AppError("NAO_ENCONTRADO", id);
  return p;
}

function checkFields(a: any, partial: boolean) {
  if ((!partial || "nome" in a) && !nonEmpty(a.nome)) throw bad("nome");
  if ((!partial || "categoria" in a) && !nonEmpty(a.categoria)) throw bad("categoria");
  if ((!partial || "precoCentavos" in a) && !(isInt(a.precoCentavos) && a.precoCentavos >= 0)) throw bad("precoCentavos");
  if ((!partial || "minimo" in a) && !(isInt(a.minimo) && a.minimo >= 0)) throw bad("minimo");
}

function movimento(tipo: "entrada" | "saida") {
  return (state: any, a: any) => {
    if (!nonEmpty(a.id)) throw bad("id");
    if (!nonEmpty(a.produtoId)) throw bad("produtoId");
    if (!(isInt(a.quantidade) && a.quantidade > 0)) throw bad("quantidade");
    const p = find(state, a.produtoId);
    if (state.movimentos.some((m: any) => m.id === a.id)) throw new AppError("DUPLICADO", a.id);
    if (tipo === "saida") {
      if (a.quantidade > p.quantidade) throw new AppError("CONFLITO", "saldo insuficiente");
      p.quantidade -= a.quantidade;
    } else {
      if (!Number.isSafeInteger(p.quantidade + a.quantidade)) throw bad("overflow");
      p.quantidade += a.quantidade;
    }
    const m = { id: a.id, produtoId: a.produtoId, tipo, quantidade: a.quantidade };
    state.movimentos.push(m);
    return { ...m };
  };
}

const csvField = (v: string | number) => {
  const s = String(v);
  return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

export const handlers: Record<string, Handler> = {
  "produto.criar": (state, a) => {
    if (!nonEmpty(a.id)) throw bad("id");
    if (!nonEmpty(a.sku)) throw bad("sku");
    checkFields(a, false);
    const sku = normSku(a.sku);
    if (state.produtos.some((p: any) => p.id === a.id || p.sku === sku)) throw new AppError("DUPLICADO");
    const p = { id: a.id, sku, nome: a.nome, categoria: a.categoria, precoCentavos: a.precoCentavos, quantidade: 0, minimo: a.minimo };
    state.produtos.push(p);
    return { ...p };
  },
  "produto.obter": (state, a) => ({ ...find(state, a.id) }),
  "produto.listar": (state, a) => {
    if (a.categoria !== undefined && typeof a.categoria !== "string") throw bad("categoria");
    if (a.busca !== undefined && typeof a.busca !== "string") throw bad("busca");
    const b = a.busca?.toLowerCase();
    const c = a.categoria?.toLowerCase();
    return state.produtos
      .filter((p: any) => (c === undefined || p.categoria.toLowerCase() === c)
        && (b === undefined || p.nome.toLowerCase().includes(b) || p.sku.toLowerCase().includes(b)))
      .sort((x: any, y: any) => cmp(x.id, y.id)).map((p: any) => ({ ...p }));
  },
  "produto.atualizar": (state, a) => {
    const p = find(state, a.id);
    const c = a.campos;
    if (typeof c !== "object" || c === null || Array.isArray(c) || Object.keys(c).length === 0) throw bad("campos");
    const allowed = ["nome", "categoria", "precoCentavos", "minimo"];
    if (Object.keys(c).some((k) => !allowed.includes(k))) throw bad("campo não permitido");
    checkFields(c, true);
    Object.assign(p, c);
    return { ...p };
  },
  "estoque.entrada": movimento("entrada"),
  "estoque.saida": movimento("saida"),
  "estoque.alertas": (state) =>
    state.produtos.filter((p: any) => p.quantidade <= p.minimo).sort((x: any, y: any) => cmp(x.id, y.id)).map((p: any) => ({ ...p })),
  "estoque.relatorio": (state) => {
    const cats = new Map<string, number>();
    let total = 0;
    for (const p of state.produtos) {
      const v = p.precoCentavos * p.quantidade;
      if (!Number.isSafeInteger(v) || !Number.isSafeInteger(total + v)) throw new AppError("CONFLITO", "overflow");
      total += v;
      cats.set(p.categoria, (cats.get(p.categoria) ?? 0) + v);
    }
    return { totalCentavos: total, porCategoria: [...cats].sort((x, y) => cmp(x[0], y[0])).map(([categoria, totalCentavos]) => ({ categoria, totalCentavos })) };
  },
  "estoque.historico": (state, a) => {
    if (a.produtoId !== undefined) find(state, a.produtoId);
    return state.movimentos.filter((m: any) => a.produtoId === undefined || m.produtoId === a.produtoId).map((m: any) => ({ ...m }));
  },
  "estoque.exportar": (state) => {
    const rows = [...state.produtos].sort((x: any, y: any) => cmp(x.id, y.id));
    const head = "id,sku,nome,categoria,precoCentavos,quantidade,minimo";
    const lines = rows.map((p: any) => [p.id, p.sku, p.nome, p.categoria, p.precoCentavos, p.quantidade, p.minimo].map(csvField).join(","));
    return { csv: [head, ...lines].join("\n") + "\n" };
  },
};
