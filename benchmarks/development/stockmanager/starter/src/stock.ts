// StockManager: biblioteca de estoque. Implemente conforme as tarefas recebidas.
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

const TODO = (): never => { throw new Error("not implemented"); };

export class StockManager {
  addProduct(_p: { sku: string; name: string; unitCost: number; unitPrice: number; minStock?: number }): Product { return TODO(); }
  getProduct(_sku: string): Product | undefined { return TODO(); }
  listProducts(): Product[] { return TODO(); }
  updateProduct(_sku: string, _patch: Partial<Pick<Product, "name" | "unitCost" | "unitPrice" | "minStock">>): Product { return TODO(); }
  removeProduct(_sku: string): void { TODO(); }
  stockIn(_sku: string, _qty: number): Product { return TODO(); }
  stockOut(_sku: string, _qty: number): Product { return TODO(); }
  lowStockAlerts(): { sku: string; quantity: number; minStock: number }[] { return TODO(); }
  movements(_sku?: string): Movement[] { return TODO(); }
  financialReport(): FinancialReport { return TODO(); }
  toJSON(): string { return TODO(); }
  static fromJSON(_json: string): StockManager { return TODO(); }
  exportCSV(): string { return TODO(); }
}
