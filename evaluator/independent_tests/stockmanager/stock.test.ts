// Testes independentes CONGELADOS. Nome de cada teste começa com [Rk] (requisito)
// e [C] quando crítico. O avaliador agrupa por requisito (seção 14).
import { test } from "node:test";
import assert from "node:assert/strict";
import { StockError, StockManager } from "../src/stock.ts";

const code = (fn: () => unknown, c: string) =>
  assert.throws(fn, (e: any) => e instanceof StockError && e.code === c);

function seeded() {
  const m = new StockManager();
  m.addProduct({ sku: "abc-1", name: "Widget", unitCost: 2.5, unitPrice: 4, minStock: 5 });
  m.addProduct({ sku: "XYZ-9", name: "Gadget", unitCost: 10, unitPrice: 15.99 });
  return m;
}

// R1 cadastro
test("[R1] novo produto começa com quantidade 0 e minStock padrão 0", () => {
  const p = new StockManager().addProduct({ sku: "AAA", name: "A", unitCost: 1, unitPrice: 2 });
  assert.equal(p.quantity, 0); assert.equal(p.minStock, 0);
});
test("[R1] nome é aparado e não pode ser vazio", () => {
  const m = new StockManager();
  assert.equal(m.addProduct({ sku: "AAA", name: "  Caneta ", unitCost: 1, unitPrice: 2 }).name, "Caneta");
  code(() => m.addProduct({ sku: "BBB", name: "   ", unitCost: 1, unitPrice: 2 }), "INVALID_VALUE");
});
test("[R1] custo e preço negativos ou não finitos são rejeitados", () => {
  const m = new StockManager();
  code(() => m.addProduct({ sku: "AAA", name: "A", unitCost: -1, unitPrice: 2 }), "INVALID_VALUE");
  code(() => m.addProduct({ sku: "AAB", name: "A", unitCost: 1, unitPrice: Number.NaN }), "INVALID_VALUE");
  code(() => m.addProduct({ sku: "AAC", name: "A", unitCost: Infinity, unitPrice: 1 }), "INVALID_VALUE");
});
test("[R1] minStock deve ser inteiro não negativo", () => {
  const m = new StockManager();
  code(() => m.addProduct({ sku: "AAA", name: "A", unitCost: 1, unitPrice: 2, minStock: 1.5 }), "INVALID_VALUE");
  code(() => m.addProduct({ sku: "AAB", name: "A", unitCost: 1, unitPrice: 2, minStock: -1 }), "INVALID_VALUE");
});
test("[R1] custo e preço zero são aceitos", () => {
  assert.equal(new StockManager().addProduct({ sku: "ZER", name: "Z", unitCost: 0, unitPrice: 0 }).unitPrice, 0);
});
test("[R1] updateProduct valida e preserva campos não alterados", () => {
  const m = seeded();
  const p = m.updateProduct("ABC-1", { unitPrice: 5 });
  assert.equal(p.unitPrice, 5); assert.equal(p.name, "Widget");
  code(() => m.updateProduct("ABC-1", { unitCost: -3 }), "INVALID_VALUE");
  assert.equal(m.getProduct("ABC-1")!.unitCost, 2.5);
  code(() => m.updateProduct("NOPE", { name: "x" }), "NOT_FOUND");
});
test("[R1] retornos são cópias e não alteram o estado", () => {
  const m = seeded();
  const p = m.getProduct("ABC-1")!; p.quantity = 999;
  m.listProducts()[0].name = "hack";
  assert.equal(m.getProduct("ABC-1")!.quantity, 0);
  assert.equal(m.getProduct("ABC-1")!.name, "Widget");
});

// R2 SKU
test("[R2][C] SKU é normalizado (trim e maiúsculas)", () => {
  const m = new StockManager();
  assert.equal(m.addProduct({ sku: "  ab-12 ", name: "A", unitCost: 1, unitPrice: 1 }).sku, "AB-12");
  assert.ok(m.getProduct("ab-12"));
});
test("[R2][C] SKU duplicado após normalização é rejeitado", () => {
  const m = seeded();
  code(() => m.addProduct({ sku: "ABC-1", name: "B", unitCost: 1, unitPrice: 1 }), "DUPLICATE_SKU");
  code(() => m.addProduct({ sku: " abc-1", name: "B", unitCost: 1, unitPrice: 1 }), "DUPLICATE_SKU");
  assert.equal(m.listProducts().length, 2);
});
test("[R2] formato de SKU inválido", () => {
  const m = new StockManager();
  for (const s of ["AB", "A".repeat(21), "AB_1", "AB 1", "", "ÁBC"])
    code(() => m.addProduct({ sku: s, name: "A", unitCost: 1, unitPrice: 1 }), "INVALID_SKU");
});
test("[R2] SKU com 3 e 20 caracteres é aceito", () => {
  const m = new StockManager();
  m.addProduct({ sku: "A1-", name: "A", unitCost: 1, unitPrice: 1 });
  m.addProduct({ sku: "B".repeat(20), name: "B", unitCost: 1, unitPrice: 1 });
  assert.equal(m.listProducts().length, 2);
});
test("[R2] listProducts ordena por SKU", () => {
  const m = new StockManager();
  for (const s of ["ZZZ", "AAA", "MMM"]) m.addProduct({ sku: s, name: s, unitCost: 1, unitPrice: 1 });
  assert.deepEqual(m.listProducts().map((p) => p.sku), ["AAA", "MMM", "ZZZ"]);
});
test("[R2] SKU duplicado não altera o produto existente", () => {
  const m = seeded();
  try { m.addProduct({ sku: "abc-1", name: "Outro", unitCost: 99, unitPrice: 99 }); } catch { /* esperado */ }
  assert.equal(m.getProduct("ABC-1")!.name, "Widget");
});

// R3 entrada
test("[R3] entrada soma ao saldo e registra movimento", () => {
  const m = seeded();
  assert.equal(m.stockIn("abc-1", 7).quantity, 7);
  assert.deepEqual(m.movements(), [{ seq: 1, sku: "ABC-1", type: "IN", qty: 7 }]);
});
test("[R3] quantidade de entrada inválida", () => {
  const m = seeded();
  for (const q of [0, -1, 1.5, Number.NaN]) code(() => m.stockIn("ABC-1", q), "INVALID_QUANTITY");
  assert.equal(m.getProduct("ABC-1")!.quantity, 0);
});
test("[R3] entrada em SKU inexistente", () => code(() => seeded().stockIn("NOPE-1", 1), "NOT_FOUND"));
test("[R3] entradas sucessivas acumulam", () => {
  const m = seeded(); m.stockIn("ABC-1", 3); m.stockIn("ABC-1", 4);
  assert.equal(m.getProduct("ABC-1")!.quantity, 7);
});

// R4 saída
test("[R4] saída subtrai do saldo e registra movimento", () => {
  const m = seeded(); m.stockIn("ABC-1", 10);
  assert.equal(m.stockOut("ABC-1", 4).quantity, 6);
  assert.equal(m.movements("abc-1")[1].type, "OUT");
});
test("[R4] quantidade de saída inválida", () => {
  const m = seeded(); m.stockIn("ABC-1", 10);
  for (const q of [0, -2, 0.5]) code(() => m.stockOut("ABC-1", q), "INVALID_QUANTITY");
});
test("[R4] saída em SKU inexistente", () => code(() => seeded().stockOut("NOPE-1", 1), "NOT_FOUND"));
test("[R4] saída exata zera o saldo", () => {
  const m = seeded(); m.stockIn("ABC-1", 5);
  assert.equal(m.stockOut("ABC-1", 5).quantity, 0);
});

// R5 não negativo
test("[R5][C] saída maior que o saldo é rejeitada", () => {
  const m = seeded(); m.stockIn("ABC-1", 2);
  code(() => m.stockOut("ABC-1", 3), "INSUFFICIENT_STOCK");
});
test("[R5][C] falha de saída não altera saldo nem movimentos", () => {
  const m = seeded(); m.stockIn("ABC-1", 2);
  try { m.stockOut("ABC-1", 3); } catch { /* esperado */ }
  assert.equal(m.getProduct("ABC-1")!.quantity, 2);
  assert.equal(m.movements().length, 1);
});
test("[R5][C] saída em produto sem estoque é rejeitada", () => code(() => seeded().stockOut("XYZ-9", 1), "INSUFFICIENT_STOCK"));
test("[R5] sequência longa nunca fica negativa", () => {
  const m = seeded(); m.stockIn("ABC-1", 3);
  m.stockOut("ABC-1", 1); m.stockOut("ABC-1", 1); m.stockOut("ABC-1", 1);
  code(() => m.stockOut("ABC-1", 1), "INSUFFICIENT_STOCK");
  assert.equal(m.getProduct("ABC-1")!.quantity, 0);
});

// R6 alertas
test("[R6] alerta quando quantidade <= minStock", () => {
  const m = seeded(); m.stockIn("ABC-1", 5); m.stockIn("XYZ-9", 1);
  assert.deepEqual(m.lowStockAlerts(), [{ sku: "ABC-1", quantity: 5, minStock: 5 }]);
});
test("[R6] sem alerta acima do mínimo", () => {
  const m = seeded(); m.stockIn("ABC-1", 6); m.stockIn("XYZ-9", 1);
  assert.deepEqual(m.lowStockAlerts(), []);
});
test("[R6] produtos com minStock 0 e saldo 0 alertam, ordenados por SKU", () => {
  const m = seeded();
  assert.deepEqual(m.lowStockAlerts().map((a) => a.sku), ["ABC-1", "XYZ-9"]);
});
test("[R6] alerta reflete atualização de minStock", () => {
  const m = seeded(); m.stockIn("XYZ-9", 3); m.stockIn("ABC-1", 50);
  m.updateProduct("XYZ-9", { minStock: 3 });
  assert.deepEqual(m.lowStockAlerts().map((a) => a.sku), ["XYZ-9"]);
});

// R7 relatório financeiro
test("[R7] relatório por item e totais", () => {
  const m = seeded(); m.stockIn("ABC-1", 3); m.stockIn("XYZ-9", 2);
  const r = m.financialReport();
  assert.deepEqual(r.items, [
    { sku: "ABC-1", quantity: 3, stockCost: 7.5, stockRetail: 12 },
    { sku: "XYZ-9", quantity: 2, stockCost: 20, stockRetail: 31.98 }]);
  assert.equal(r.totalCost, 27.5); assert.equal(r.totalRetail, 43.98); assert.equal(r.potentialProfit, 16.48);
});
test("[R7] arredondamento a centavos, meio para longe do zero", () => {
  const m = new StockManager();
  m.addProduct({ sku: "RND", name: "R", unitCost: 0.125, unitPrice: 0.375 });
  m.stockIn("RND", 1);
  const r = m.financialReport();
  assert.equal(r.items[0].stockCost, 0.13); assert.equal(r.items[0].stockRetail, 0.38);
});
test("[R7] totais somam itens já arredondados", () => {
  const m = new StockManager();
  for (const s of ["AA1", "AA2", "AA3"]) { m.addProduct({ sku: s, name: s, unitCost: 0.125, unitPrice: 0.125 }); m.stockIn(s, 1); }
  assert.equal(m.financialReport().totalCost, 0.39);
});
test("[R7] relatório vazio", () => {
  assert.deepEqual(new StockManager().financialReport(), { items: [], totalCost: 0, totalRetail: 0, potentialProfit: 0 });
});

// R8 persistência e CSV
test("[R8][C] ida e volta JSON preserva produtos, saldos e movimentos", () => {
  const m = seeded(); m.stockIn("ABC-1", 4); m.stockOut("ABC-1", 1);
  const n = StockManager.fromJSON(m.toJSON());
  assert.deepEqual(n.listProducts(), m.listProducts());
  assert.deepEqual(n.movements(), m.movements());
});
test("[R8][C] JSON inválido gera INVALID_DATA", () => {
  code(() => StockManager.fromJSON("{nope"), "INVALID_DATA");
  code(() => StockManager.fromJSON(JSON.stringify({ products: 3 })), "INVALID_DATA");
});
test("[R8] JSON com produto inválido gera INVALID_DATA", () => {
  const bad = JSON.stringify({ products: [{ sku: "A", name: "x", unitCost: 1, unitPrice: 1, quantity: 0, minStock: 0 }], movements: [] });
  code(() => StockManager.fromJSON(bad), "INVALID_DATA");
});
test("[R8] estado restaurado continua operando", () => {
  const m = seeded(); m.stockIn("ABC-1", 2);
  const n = StockManager.fromJSON(m.toJSON());
  n.stockOut("ABC-1", 2);
  code(() => n.stockOut("ABC-1", 1), "INSUFFICIENT_STOCK");
  assert.equal(n.movements().at(-1)!.seq, 2);
});
test("[R8][C] CSV com cabeçalho e linhas ordenadas", () => {
  const m = seeded(); m.stockIn("XYZ-9", 2);
  assert.equal(m.exportCSV(), "sku,name,quantity,unitCost,unitPrice,minStock\nABC-1,Widget,0,2.5,4,5\nXYZ-9,Gadget,2,10,15.99,0");
});
test("[R8] CSV escapa vírgula e aspas (RFC 4180)", () => {
  const m = new StockManager();
  m.addProduct({ sku: "Q-1", name: 'Parafuso "M6", inox', unitCost: 1, unitPrice: 2 });
  assert.equal(m.exportCSV().split("\n")[1], 'Q-1,"Parafuso ""M6"", inox",0,1,2,0');
});
test("[R8] CSV vazio tem só cabeçalho", () => {
  assert.equal(new StockManager().exportCSV(), "sku,name,quantity,unitCost,unitPrice,minStock");
});

// regras adicionais
test("[R1] remover exige saldo zero e mantém histórico", () => {
  const m = seeded(); m.stockIn("ABC-1", 1);
  code(() => m.removeProduct("ABC-1"), "NONZERO_STOCK");
  m.stockOut("ABC-1", 1); m.removeProduct("abc-1");
  assert.equal(m.getProduct("ABC-1"), undefined);
  assert.equal(m.movements("ABC-1").length, 2);
  code(() => m.removeProduct("ABC-1"), "NOT_FOUND");
});
test("[R3] movimentos filtrados por SKU e numerados globalmente", () => {
  const m = seeded(); m.stockIn("ABC-1", 1); m.stockIn("XYZ-9", 1); m.stockIn("ABC-1", 1);
  assert.deepEqual(m.movements("ABC-1").map((x) => x.seq), [1, 3]);
});
