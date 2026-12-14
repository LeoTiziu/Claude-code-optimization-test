// Domínio do projeto. Registre aqui as operações ("nome.da.operacao") em `handlers`.
// Cada handler recebe o estado (objeto JSON mutável, persistido pelo CLI) e os args; devolve os dados
// de sucesso ou lança AppError com o código padronizado. O estado só é gravado se o handler terminar sem erro.
import { AppError } from "./errors.ts";

export type Handler = (state: any, args: any) => unknown;

export function initialState(): Record<string, unknown> {
  return {};
}

export const handlers: Record<string, Handler> = {};

void AppError;
