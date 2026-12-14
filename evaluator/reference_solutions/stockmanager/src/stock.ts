// Solução de referência PROTEGIDA (não acessível ao agente experimental).
export interface Product { sku: string; name: string; unitCost: number; unitPrice: number; quantity: number; minStock: number }
export interface Movement { seq: number; sku: string; type: "IN" | "OUT"; qty: number }
export type ErrorCode = "DUPLICATE_SKU" | "INVALID_SKU" | "INVALID_VALUE" | "NOT_FOUND"
  | "INVALID_QUANTITY" | "INSUFFICIENT_STOCK" | "NONZERO_STOCK" | "INVALID_DATA";
export interface FinancialReport {
  items: { sku: string; quantity: number; stockCost: number; stockRetail: number }[];
  totalCost: number; totalRetail: number; potentialProfit: number;
}

export class StockError extends Error {
  code: ErrorCode;
  constructor(code: ErrorCode, message?: string) {
    super(message ?? code);
    this.code = code;
    this.name = "StockError";
  }
}

const SKU_RE = /^[A-Z0-9-]{3,20}$/;

function round2(v: number): number {
  const s = Math.sign(v);
  return (s * Math.round(Math.abs(v) * 100)) / 100;
}

function normSku(sku: unknown): string {
  if (typeof sku !== "string") throw new StockError("INVALID_SKU");
  return sku.trim().toUpperCase();
}

function checkMoney(v: unknown): number {
  if (typeof v !== "number" || !Number.isFinite(v) || v < 0) throw new StockError("INVALID_VALUE");
  return v;
}

function checkMin(v: unknown): number {
  if (typeof v !== "number" || !Number.isInteger(v) || v < 0) throw new StockError("INVALID_VALUE");
  return v;
}

function checkName(v: unknown): string {
  if (typeof v !== "string" || v.trim() === "") throw new StockError("INVALID_VALUE");
  return v.trim();
}

function checkQty(q: unknown): number {
  if (typeof q !== "number" || !Number.isInteger(q) || q <= 0) throw new StockError("INVALID_QUANTITY");
  return q;
}

function csvField(v: string | number): string {
  const s = String(v);
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

export class StockManager {
  private products = new Map<string, Product>();
  private log: Movement[] = [];

  addProduct(p: { sku: string; name: string; unitCost: number; unitPrice: number; minStock?: number }): Product {
    const sku = normSku(p.sku);
    if (!SKU_RE.test(sku)) throw new StockError("INVALID_SKU");
    if (this.products.has(sku)) throw new StockError("DUPLICATE_SKU");
    const prod: Product = {
      sku, name: checkName(p.name), unitCost: checkMoney(p.unitCost), unitPrice: checkMoney(p.unitPrice),
      quantity: 0, minStock: checkMin(p.minStock ?? 0),
    };
    this.products.set(sku, prod);
    return { ...prod };
  }

  private get(sku: string): Product {
    const p = this.products.get(normSku(sku));
    if (!p) throw new StockError("NOT_FOUND");
    return p;
  }

  getProduct(sku: string): Product | undefined {
    const p = this.products.get(normSku(sku));
    return p ? { ...p } : undefined;
  }

  listProducts(): Product[] {
    return [...this.products.values()].sort((a, b) => (a.sku < b.sku ? -1 : a.sku > b.sku ? 1 : 0)).map((p) => ({ ...p }));
  }

  updateProduct(sku: string, patch: Partial<Pick<Product, "name" | "unitCost" | "unitPrice" | "minStock">>): Product {
    const p = this.get(sku);
    const next = { ...p };
    if ("sku" in patch || "quantity" in patch) throw new StockError("INVALID_VALUE");
    if (patch.name !== undefined) next.name = checkName(patch.name);
    if (patch.unitCost !== undefined) next.unitCost = checkMoney(patch.unitCost);
    if (patch.unitPrice !== undefined) next.unitPrice = checkMoney(patch.unitPrice);
    if (patch.minStock !== undefined) next.minStock = checkMin(patch.minStock);
    this.products.set(p.sku, next);
    return { ...next };
  }

  removeProduct(sku: string): void {
    const p = this.get(sku);
    if (p.quantity !== 0) throw new StockError("NONZERO_STOCK");
    this.products.delete(p.sku);
  }

  stockIn(sku: string, qty: number): Product {
    const p = this.get(sku);
    const q = checkQty(qty);
    p.quantity += q;
    this.log.push({ seq: this.log.length + 1, sku: p.sku, type: "IN", qty: q });
    return { ...p };
  }

  stockOut(sku: string, qty: number): Product {
    const p = this.get(sku);
    const q = checkQty(qty);
    if (q > p.quantity) throw new StockError("INSUFFICIENT_STOCK");
    p.quantity -= q;
    this.log.push({ seq: this.log.length + 1, sku: p.sku, type: "OUT", qty: q });
    return { ...p };
  }

  lowStockAlerts(): { sku: string; quantity: number; minStock: number }[] {
    return this.listProducts().filter((p) => p.quantity <= p.minStock)
      .map((p) => ({ sku: p.sku, quantity: p.quantity, minStock: p.minStock }));
  }

  movements(sku?: string): Movement[] {
    const s = sku === undefined ? undefined : normSku(sku);
    return this.log.filter((m) => s === undefined || m.sku === s).map((m) => ({ ...m }));
  }

  financialReport(): FinancialReport {
    const items = this.listProducts().map((p) => ({
      sku: p.sku, quantity: p.quantity, stockCost: round2(p.quantity * p.unitCost), stockRetail: round2(p.quantity * p.unitPrice),
    }));
    const totalCost = round2(items.reduce((a, i) => a + i.stockCost, 0));
    const totalRetail = round2(items.reduce((a, i) => a + i.stockRetail, 0));
    return { items, totalCost, totalRetail, potentialProfit: round2(totalRetail - totalCost) };
  }

  toJSON(): string {
    return JSON.stringify({ version: 1, products: this.listProducts(), movements: this.log });
  }

  static fromJSON(json: string): StockManager {
    let d: any;
    try { d = JSON.parse(json); } catch { throw new StockError("INVALID_DATA"); }
    if (!d || !Array.isArray(d.products) || !Array.isArray(d.movements)) throw new StockError("INVALID_DATA");
    const m = new StockManager();
    try {
      for (const p of d.products) {
        m.addProduct(p);
        const q = p.quantity;
        if (!Number.isInteger(q) || q < 0) throw new StockError("INVALID_DATA");
        m.products.get(normSku(p.sku))!.quantity = q;
      }
      for (const mv of d.movements) {
        if (!(mv.type === "IN" || mv.type === "OUT") || !Number.isInteger(mv.qty) || mv.qty <= 0) throw new StockError("INVALID_DATA");
        m.log.push({ seq: m.log.length + 1, sku: normSku(mv.sku), type: mv.type, qty: mv.qty });
      }
    } catch (e) {
      throw new StockError("INVALID_DATA");
    }
    return m;
  }

  exportCSV(): string {
    const head = "sku,name,quantity,unitCost,unitPrice,minStock";
    const rows = this.listProducts().map((p) => [p.sku, p.name, p.quantity, p.unitCost, p.unitPrice, p.minStock].map(csvField).join(","));
    return [head, ...rows].join("\n");
  }
}
