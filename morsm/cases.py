"""DSL de casos de aceitação independentes e casamento de respostas.

Um caso é uma sequência de passos executados em processos separados sobre o mesmo arquivo --data.
Passo de operação:  S(op, args, expect)       expect = ok(data) | err(CODE)
Passo cru:          RAW(texto, expect)        envia texto arbitrário no stdin
Passos de arquivo:  CORRUPT(texto) | SNAP() | SAME() | ABSENT()
O avaliador compara código e estrutura, nunca o texto da mensagem; números com tolerância 1e-8.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field

ANY = "__ANY__"


def ok(data=ANY):
    return {"ok": True, "data": data}


def err(code):
    return {"ok": False, "code": code}


def S(op, args=None, expect=None):
    return {"op": op, "args": {} if args is None else args, "expect": ok() if expect is None else expect}


def RAW(text, expect):
    return {"raw": text, "expect": expect}


def CORRUPT(text="{not json"):
    return {"corrupt": text}


def SNAP():
    return {"snapshot": True}


def SAME():
    return {"same_file": True}


def ABSENT():
    return {"file_absent": True}


@dataclass
class Case:
    id: str
    group: str            # G01..G08 (aceitação) ou R01..R04 (retenção)
    name: str
    steps: list
    critical: bool = False
    kind: str = "acceptance"   # acceptance | retention
    stage: int = 0             # menor etapa (1..8) em que o caso é satisfazível: max(grupo, etapa das operações usadas)
    tags: list = field(default_factory=list)


class Suite:
    """Acumula casos com numeração automática por grupo e estágio calculado pelas operações usadas.

    ops: {operação: etapa F em que é introduzida}. Operação desconhecida é erro (pega erro de digitação).
    """

    def __init__(self, ops: dict[str, int]):
        self.ops = ops
        self.cases: list[Case] = []
        self._n: dict[str, int] = {}

    def add(self, group: str, name: str, steps: list, crit: bool = False, kind: str = "acceptance") -> None:
        self._n[group] = self._n.get(group, 0) + 1
        used = [self.ops[s["op"]] for s in steps if "op" in s]
        unknown = [s["op"] for s in steps if "op" in s and s["op"] not in self.ops]
        if unknown:
            raise KeyError(f"operação fora da tabela OPS: {unknown}")
        stage = max([int(group[1:]) if kind == "acceptance" else 0] + used)
        self.cases.append(Case(f"{group}-{self._n[group]:02d}", group, name, steps, crit, kind, stage))

    def retention(self, rid: str, name: str, steps: list) -> None:
        self.add(rid, name, steps, crit=False, kind="retention")


def NOT_CONTAINS(*texts):
    """Casa se a serialização JSON do valor não contém nenhum dos textos (ausência de segredos)."""
    return {"__not_contains__": list(texts)}


def ONE_OF(*alternatives):
    """Casa se qualquer alternativa casar (usado só onde o contrato congelado anterior era ambíguo; D21)."""
    return {"__one_of__": list(alternatives)}


def match(exp, got) -> bool:
    if exp == ANY:
        return True
    if isinstance(exp, dict) and "__one_of__" in exp:
        return any(match(a, got) for a in exp["__one_of__"])
    if isinstance(exp, dict) and "__not_contains__" in exp:
        blob = json.dumps(got, ensure_ascii=False)
        return not any(t in blob for t in exp["__not_contains__"])
    if isinstance(exp, bool) or isinstance(got, bool):
        return type(exp) is type(got) and exp == got
    if isinstance(exp, (int, float)) and isinstance(got, (int, float)):
        return math.isclose(exp, got, rel_tol=1e-8, abs_tol=1e-8)
    if isinstance(exp, dict):
        return isinstance(got, dict) and all(k in got and match(v, got[k]) for k, v in exp.items())
    if isinstance(exp, list):
        return isinstance(got, list) and len(exp) == len(got) and all(match(a, b) for a, b in zip(exp, got))
    return exp == got


def ENVELOPE():
    """Expectativa de fumaça: qualquer resposta válida no envelope do contrato (sucesso ou erro esperado)."""
    return {"envelope": True}


def check_response(expect: dict, rc: int, body) -> str | None:
    """None se confere; senão descrição curta da divergência."""
    if not isinstance(body, dict) or not isinstance(body.get("ok"), bool):
        return "resposta fora do envelope"
    if expect.get("envelope"):
        if body["ok"]:
            return None if rc == 0 else f"exit code {rc} em sucesso"
        e = body.get("error")
        return None if isinstance(e, dict) and isinstance(e.get("code"), str) and rc == 1 else "erro fora do envelope"
    if expect["ok"]:
        if not body["ok"]:
            return f"esperava sucesso, veio erro {body.get('error')}"
        if rc != 0:
            return f"exit code {rc} em sucesso"
        if not match(expect["data"], body.get("data")):
            return f"dados divergentes: esperado {expect['data']!r}, obtido {body.get('data')!r}"
        return None
    if body["ok"]:
        return f"esperava erro {expect['code']}, veio sucesso"
    err_obj = body.get("error")
    if not isinstance(err_obj, dict) or err_obj.get("code") != expect["code"]:
        return f"código esperado {expect['code']}, obtido {err_obj}"
    if rc != 1:
        return f"exit code {rc} em erro esperado"
    return None
