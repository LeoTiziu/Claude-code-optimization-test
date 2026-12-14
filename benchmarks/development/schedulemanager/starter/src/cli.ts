// Infraestrutura do CLI (fornecida): uma solicitação JSON por processo, estado em --data PATH.
// Implemente as operações em src/domain.ts. O estado só é gravado quando a operação termina com sucesso.
import { existsSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { AppError } from "./errors.ts";
import { handlers, initialState } from "./domain.ts";

type Result = { code: number; body: unknown };

function fail(code: string, message: string = code): Result {
  return { code: 1, body: { ok: false, error: { code, message } } };
}

function readStdin(): string {
  try {
    return readFileSync(0, "utf8");
  } catch {
    return "";
  }
}

function run(argv: string[], input: string): Result {
  const i = argv.indexOf("--data");
  if (i < 0 || !argv[i + 1]) return fail("ENTRADA_INVALIDA", "--data PATH é obrigatório");
  const path = argv[i + 1];
  let req: any;
  try {
    req = JSON.parse(input);
  } catch {
    return fail("ENTRADA_INVALIDA", "solicitação não é JSON válido");
  }
  if (typeof req !== "object" || req === null || Array.isArray(req) || typeof req.op !== "string") {
    return fail("ENTRADA_INVALIDA", "esperado {op, args}");
  }
  const args = req.args === undefined ? {} : req.args;
  if (typeof args !== "object" || args === null || Array.isArray(args)) return fail("ENTRADA_INVALIDA", "args deve ser objeto");
  const handler = Object.hasOwn(handlers, req.op) ? handlers[req.op] : undefined;
  if (!handler) return fail("OPERACAO_INVALIDA", req.op);

  let state: any;
  if (existsSync(path)) {
    try {
      state = JSON.parse(readFileSync(path, "utf8"));
    } catch {
      return fail("DADOS_CORROMPIDOS", "arquivo de dados ilegível");
    }
    if (typeof state !== "object" || state === null || Array.isArray(state)) return fail("DADOS_CORROMPIDOS", "formato inesperado");
  } else {
    state = initialState();
  }
  const before = JSON.stringify(state);
  let data: unknown;
  try {
    data = handler(state, args);
  } catch (e) {
    if (e instanceof AppError) return fail(e.code, e.message);
    throw e;
  }
  const after = JSON.stringify(state);
  if (after !== before) {
    const tmp = `${path}.tmp-${process.pid}`;
    writeFileSync(tmp, after, "utf8");
    renameSync(tmp, path);
  }
  return { code: 0, body: { ok: true, data } };
}

const r = run(process.argv.slice(2), readStdin());
process.exitCode = r.code;
process.stdout.write(JSON.stringify(r.body) + "\n");
