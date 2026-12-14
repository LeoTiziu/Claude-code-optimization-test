# StockManager — especificação congelada (v1.0)

Biblioteca TypeScript de gerenciamento de estoque, sem dependências externas.
Arquivo público único: `src/stock.ts`. Só sintaxe TypeScript apagável
(`erasableSyntaxOnly`): sem `enum`, `namespace` nem propriedades de parâmetro.

## Interface pública (não alterar assinaturas)

```ts
export interface Product { sku: string; name: string; unitCost: number; unitPrice: number;
                           quantity: number; minStock: number }
export interface Movement { seq: number; sku: string; type: "IN" | "OUT"; qty: number }
export class StockError extends Error { code: ErrorCode }
export type ErrorCode = "DUPLICATE_SKU" | "INVALID_SKU" | "INVALID_VALUE" | "NOT_FOUND"
                      | "INVALID_QUANTITY" | "INSUFFICIENT_STOCK" | "NONZERO_STOCK" | "INVALID_DATA";
export class StockManager {
  addProduct(p: { sku: string; name: string; unitCost: number; unitPrice: number; minStock?: number }): Product;
  getProduct(sku: string): Product | undefined;
  listProducts(): Product[];
  updateProduct(sku: string, patch: Partial<Pick<Product, "name" | "unitCost" | "unitPrice" | "minStock">>): Product;
  removeProduct(sku: string): void;
  stockIn(sku: string, qty: number): Product;
  stockOut(sku: string, qty: number): Product;
  lowStockAlerts(): { sku: string; quantity: number; minStock: number }[];
  movements(sku?: string): Movement[];
  financialReport(): FinancialReport;
  toJSON(): string;
  static fromJSON(json: string): StockManager;
  exportCSV(): string;
}
export interface FinancialReport { items: { sku: string; quantity: number; stockCost: number; stockRetail: number }[];
                                   totalCost: number; totalRetail: number; potentialProfit: number }
```

## Requisitos funcionais e regras de negócio

| ID | Requisito | Peso | Crítico |
|---|---|---|---|
| R1 | Cadastro: nome não vazio após `trim`; `unitCost`, `unitPrice` finitos e ≥ 0; `minStock` inteiro ≥ 0 (padrão 0); quantidade inicial 0. Violação → `INVALID_VALUE`. | 1 | não |
| R2 | SKU único: normalizado com `trim` e maiúsculas; formato `^[A-Z0-9-]{3,20}$` → senão `INVALID_SKU`; repetido (após normalizar) → `DUPLICATE_SKU`. Toda consulta por SKU também normaliza. | 1 | sim |
| R3 | Entrada (`stockIn`): `qty` inteiro > 0, senão `INVALID_QUANTITY`; SKU inexistente → `NOT_FOUND`. | 1 | não |
| R4 | Saída (`stockOut`): mesmas validações de R3. | 1 | não |
| R5 | Estoque nunca negativo: saída maior que o saldo → `INSUFFICIENT_STOCK` e o estado (saldo e movimentos) fica inalterado. | 1 | sim |
| R6 | Alertas: produtos com `quantity <= minStock`, ordenados por SKU. | 1 | não |
| R7 | Relatório financeiro: `stockCost = quantity*unitCost`, `stockRetail = quantity*unitPrice`, arredondados a 2 casas (meio para longe do zero, em centavos); totais = soma dos itens já arredondados; `potentialProfit = totalRetail - totalCost` arredondado; itens ordenados por SKU. | 1 | não |
| R8 | Persistência e CSV: `fromJSON(toJSON())` reproduz produtos, saldos e movimentos; JSON inválido ou estruturalmente incorreto → `INVALID_DATA`. CSV com cabeçalho `sku,name,quantity,unitCost,unitPrice,minStock`, linhas por SKU, separador `\n`, campos com vírgula, aspas ou quebra de linha entre aspas com aspas duplicadas (RFC 4180). | 1 | sim |

Regras adicionais:
- `getProduct`, `listProducts` e `movements` devolvem cópias: mutar o retorno não altera o estado.
- `listProducts` ordena por SKU.
- `updateProduct` valida como R1 e não permite alterar SKU nem quantidade.
- `removeProduct` só remove produto com saldo zero, senão `NONZERO_STOCK`; SKU inexistente → `NOT_FOUND`. O histórico de movimentos do SKU removido é mantido.
- `movements` numera `seq` a partir de 1 na ordem de ocorrência global; com `sku`, filtra (normalizando).
- Toda falha lança `StockError` com o `code` correspondente.
