"""Infraestrutura do CLI (fornecida): uma solicitação JSON por processo, estado em --data PATH.

Implemente as operações em app/domain.py. O estado só é gravado quando a operação termina com sucesso.
"""
import json
import os
import sys

from .domain import handlers, initial_state
from .errors import AppError


def fail(code, message=None):
    return 1, {"ok": False, "error": {"code": code, "message": message or code}}


def run(argv, text):
    if "--data" not in argv or argv.index("--data") + 1 >= len(argv):
        return fail("ENTRADA_INVALIDA", "--data PATH é obrigatório")
    path = argv[argv.index("--data") + 1]
    try:
        req = json.loads(text)
    except ValueError:
        return fail("ENTRADA_INVALIDA", "solicitação não é JSON válido")
    if not isinstance(req, dict) or not isinstance(req.get("op"), str):
        return fail("ENTRADA_INVALIDA", "esperado {op, args}")
    args = req.get("args", {})
    if not isinstance(args, dict):
        return fail("ENTRADA_INVALIDA", "args deve ser objeto")
    handler = handlers.get(req["op"])
    if handler is None:
        return fail("OPERACAO_INVALIDA", req["op"])

    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                state = json.load(f)
        except ValueError:
            return fail("DADOS_CORROMPIDOS", "arquivo de dados ilegível")
        if not isinstance(state, dict):
            return fail("DADOS_CORROMPIDOS", "formato inesperado")
    else:
        state = initial_state()
    before = json.dumps(state, ensure_ascii=False, sort_keys=True)
    try:
        data = handler(state, args)
    except AppError as e:
        return fail(e.code, str(e))
    after = json.dumps(state, ensure_ascii=False, sort_keys=True)
    if after != before:
        tmp = "%s.tmp-%d" % (path, os.getpid())
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(json.dumps(state, ensure_ascii=False))
        os.replace(tmp, path)
    return 0, {"ok": True, "data": data}


def main():
    try:
        text = sys.stdin.read()
    except OSError:
        text = ""
    code, body = run(sys.argv[1:], text)
    sys.stdout.write(json.dumps(body, ensure_ascii=False) + "\n")
    sys.exit(code)


if __name__ == "__main__":
    main()
