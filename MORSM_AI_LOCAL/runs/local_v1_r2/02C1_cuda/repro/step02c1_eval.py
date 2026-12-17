"""Extrator determinístico seguro e avaliador prospectivo do Passo 02-C.1 (`02C1-eval-1.0.0`).

Regras invioláveis:
- NUNCA executa código candidato via eval, exec ou subprocess.
- Reutiliza o interpretador AST restrito `evaluators.code_eval` (nós/operadores/limites enumerados).
- Separa explicitamente:
    * S_contrato (contrato original congelado: cerca integral ou texto puro + AST extended=True)
    * S_estrito   (S_contrato sem cerca Markdown)
    * S_extraivel (bloco de código único e inequívoco segundo regra congelada extract_controlled_v1)
    * S_funcional (sucesso em 4/4 públicos + 6/6 ocultos após extract_controlled_v1 + AST)
- Taxonomia mutuamente exclusiva de motivo de falha (`failure_reason`).
- Comparação pareada determinística com o avaliador histórico (`extended=False` e contrato original)
  sobre a mesma saída, sem alterar classificações históricas do 02-C.
"""
from __future__ import annotations

import ast
import re
from typing import Any

from evaluators import code_eval, unwrap

EVALUATOR_VERSION = "02C1-eval-1.0.0"
EXTRACTOR_VERSION = "02C1-extract-1.0.0"
MAX_RESPONSE_CHARS = 8192
ALLOWED_FENCE_LANGS = {"", "python", "py"}

FAILURE_REASONS = (
    "none",
    "infra_error",
    "ND_truncamento",
    "formato_nao_extraivel",
    "invalida_sintaxe",
    "invalida_estrutura",
    "ND_ast_nao_suportado",
    "falha_testes_publicos",
    "falha_testes_ocultos_apenas",
)

_FENCE_OPEN_RE = re.compile(r"```([^\n`]*)[ \t]*\n")
_FENCE_BLOCK_RE = re.compile(r"```([^\n`]*)[ \t]*\n(.*?)\n?```", re.DOTALL)


def extract_controlled_v1(response: str, eos: bool) -> dict[str, Any]:
    """Extrator determinístico seguro pré-registrado para o Passo 02-C.1.

    Política congelada:
    1. Se não terminou com EOS (truncamento) ou excede MAX_RESPONSE_CHARS -> não extraível.
    2. Se é uma cerca Markdown integral única (regra `unwrap` original) com rótulo permitido -> `full_fence`.
    3. Se não contém crases triplas (` ``` `):
       - tenta `ast.parse` como texto puro; se for sintaticamente Python válido (sem prosa ao redor) -> `raw_code`.
       - caso contrário -> não extraível (texto livre/ambíguo sem bloco delimitado).
    4. Se contém crases triplas (` ``` `):
       - rejeita cercas desbalanceadas (número ímpar de delimitadores ` ``` ` -> bloco incompleto/aberto).
       - exige EXATAMENTE UM bloco cercado completo; múltiplos blocos -> ambíguo -> rejeita.
       - exige rótulo de linguagem em `{'', 'python', 'py'}` (case-insensitive); rejeita `json`, `bash`, etc.
       - rejeita ambiguidade se o texto fora do bloco também contiver definição `def solve(`.
       - retorna o conteúdo do bloco único -> `single_fenced_block`.
    """
    if not isinstance(response, str):
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": "non_string_response"}
    if not eos:
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": "truncated_no_eos"}
    if len(response) > MAX_RESPONSE_CHARS:
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": "response_exceeds_length_limit"}

    s = response.strip()
    if not s:
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": "empty_response"}

    # Verifica cerca integral exata (compatível com contrato original)
    m_full = re.fullmatch(r"```([^\n`]*)[ \t]*\n([^`]*?)\n?```", s, re.DOTALL)
    if m_full:
        lang = m_full.group(1).strip().lower()
        if lang not in ALLOWED_FENCE_LANGS:
            return {"extractable": False, "code": None, "mode": "none", "diagnostic": f"disallowed_fence_lang:{lang}"}
        code = m_full.group(2).strip()
        if not code:
            return {"extractable": False, "code": None, "mode": "none", "diagnostic": "empty_fenced_block"}
        return {"extractable": True, "code": code, "mode": "full_fence", "diagnostic": ""}

    # Sem cercas triplas: aceita somente código Python puro sem prosa
    if "```" not in s:
        try:
            ast.parse(s)
            return {"extractable": True, "code": s, "mode": "raw_code", "diagnostic": ""}
        except SyntaxError:
            return {"extractable": False, "code": None, "mode": "none", "diagnostic": "unparseable_prose_without_fence"}

    # Com cercas triplas (prosa + bloco): exige número par de delimitadores ```
    fence_markers = re.findall(r"```", s)
    if len(fence_markers) % 2 != 0:
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": "unclosed_or_unbalanced_fence"}

    blocks = list(_FENCE_BLOCK_RE.finditer(s))
    if len(blocks) != 1:
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": f"ambiguous_block_count:{len(blocks)}"}

    blk = blocks[0]
    lang = blk.group(1).strip().lower()
    if lang not in ALLOWED_FENCE_LANGS:
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": f"disallowed_fence_lang:{lang}"}

    outside = (s[: blk.start()] + "\n" + s[blk.end() :]).strip()
    if re.search(r"\bdef\s+solve\s*\(", outside):
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": "ambiguous_def_solve_outside_fence"}

    code = blk.group(2).strip()
    if not code:
        return {"extractable": False, "code": None, "mode": "none", "diagnostic": "empty_fenced_block"}
    return {"extractable": True, "code": code, "mode": "single_fenced_block", "diagnostic": ""}


def _compute_regression(initial_passed: list[bool], details: list[dict] | None, determined: bool) -> dict[str, Any]:
    base = sum(1 for b in initial_passed if b)
    if not determined or details is None:
        return {"count": None, "any": None, "base": base, "rate": None}
    after = [bool(d["passed"]) for d in details]
    count = sum(1 for b, a in zip(initial_passed, after) if b and not a)
    if base == 0:
        return {"count": count, "any": count > 0, "base": 0, "rate": None}
    return {"count": count, "any": count > 0, "base": base, "rate": count / base}


def _eval_contract_original(response: str, eos: bool, pub_tests: list[dict], conf_tests: list[dict], extended: bool) -> dict[str, Any]:
    """Reproduz exatamente a regra de contrato congelada do 02-C (cerca integral apenas)."""
    if not eos:
        return {"success": False, "strict": False, "outcome": "ND_truncamento", "removed_fence": False}
    code, fenced = unwrap(response)
    ep = code_eval(code, pub_tests, extended=extended)
    if not ep["syntax_ok"]:
        return {"success": False, "strict": False, "outcome": "invalida_sintaxe", "removed_fence": fenced}
    if not ep["structure_ok"]:
        return {"success": False, "strict": False, "outcome": "invalida_estrutura", "removed_fence": fenced}
    if not ep["supported"]:
        return {"success": False, "strict": False, "outcome": "ND_nao_suportado", "removed_fence": fenced}
    ec = code_eval(code, conf_tests, extended=extended)
    ok = bool(ep["semantic_ok"] and ec["semantic_ok"])
    return {
        "success": ok,
        "strict": bool(ok and not fenced),
        "outcome": "sucesso" if ok else "falha_testes",
        "removed_fence": fenced,
    }


def evaluate_attempt_02c1(
    response: str,
    eos: bool,
    eval_case: dict[str, Any],
    infra_error: str | None = None,
) -> dict[str, Any]:
    """Avalia uma tentativa do 02-C.1 separando contrato, extração controlada e conteúdo funcional."""
    pub_tests = eval_case["public_tests"]
    conf_tests = eval_case["confirmation_tests"]
    init_pub = eval_case["initial_public_passed"]
    init_conf = eval_case["initial_confirmation_passed"]

    base_out: dict[str, Any] = {
        "evaluator_version": EVALUATOR_VERSION,
        "extractor_version": EXTRACTOR_VERSION,
        "eos": bool(eos),
        "S_contrato": 0,
        "S_estrito": 0,
        "S_extraivel": 0,
        "S_funcional": 0,
        "extraction_mode": "none",
        "extraction_diagnostic": "",
        "determined": False,
        "syntax_ok": False,
        "structure_ok": False,
        "supported": False,
        "failure_reason": "infra_error",
        "diagnostic": "",
        "public_passed": None,
        "public_total": len(pub_tests),
        "confirmation_passed": None,
        "confirmation_total": len(conf_tests),
        "reg_public": _compute_regression(init_pub, None, False),
        "reg_conf": _compute_regression(init_conf, None, False),
        "historical_comparison": {
            "S_hist_ext0": 0,
            "S_hist_ext1": 0,
            "S_estrito_hist": 0,
            "outcome_hist_ext0": "infra_error",
            "outcome_hist_ext1": "infra_error",
        },
    }

    if infra_error:
        base_out["diagnostic"] = str(infra_error)
        return base_out

    # 1. Comparação pareada determinística com contrato original (extended=False e extended=True)
    h0 = _eval_contract_original(response, eos, pub_tests, conf_tests, extended=False)
    h1 = _eval_contract_original(response, eos, pub_tests, conf_tests, extended=True)
    base_out["S_contrato"] = int(h1["success"])
    base_out["S_estrito"] = int(h1["strict"])
    base_out["historical_comparison"] = {
        "S_hist_ext0": int(h0["success"]),
        "S_hist_ext1": int(h1["success"]),
        "S_estrito_hist": int(h1["strict"]),
        "outcome_hist_ext0": h0["outcome"],
        "outcome_hist_ext1": h1["outcome"],
    }

    # 2. Truncamento sem EOS -> ND_truncamento (nunca recupera truncamento)
    if not eos:
        base_out["failure_reason"] = "ND_truncamento"
        base_out["diagnostic"] = "no_eos_truncated"
        return base_out

    # 3. Extração controlada segura (extract_controlled_v1)
    ext = extract_controlled_v1(response, eos=eos)
    base_out["S_extraivel"] = int(ext["extractable"])
    base_out["extraction_mode"] = ext["mode"]
    base_out["extraction_diagnostic"] = ext["diagnostic"]

    if not ext["extractable"]:
        base_out["failure_reason"] = "formato_nao_extraivel"
        base_out["diagnostic"] = ext["diagnostic"]
        return base_out

    code = ext["code"]
    ep = code_eval(code, pub_tests, extended=True)
    base_out["syntax_ok"] = bool(ep["syntax_ok"])
    base_out["structure_ok"] = bool(ep["structure_ok"])
    base_out["supported"] = bool(ep["supported"])
    base_out["diagnostic"] = ep["diagnostic"]

    if not ep["syntax_ok"]:
        base_out["failure_reason"] = "invalida_sintaxe"
        return base_out
    if not ep["structure_ok"]:
        base_out["failure_reason"] = "invalida_estrutura"
        return base_out
    if not ep["supported"]:
        base_out["failure_reason"] = "ND_ast_nao_suportado"
        return base_out

    ec = code_eval(code, conf_tests, extended=True)
    pub_all = bool(ep["semantic_ok"])
    conf_all = bool(ec["semantic_ok"])
    ok = pub_all and conf_all

    base_out["determined"] = True
    base_out["public_passed"] = int(ep["tests_passed"])
    base_out["confirmation_passed"] = int(ec["tests_passed"])
    base_out["S_funcional"] = int(ok)
    base_out["reg_public"] = _compute_regression(init_pub, ep["details"], True)
    base_out["reg_conf"] = _compute_regression(init_conf, ec["details"], True)
    base_out["public_details"] = ep["details"]
    base_out["confirmation_details"] = ec["details"]

    if ok:
        base_out["failure_reason"] = "none"
    elif not pub_all:
        base_out["failure_reason"] = "falha_testes_publicos"
    else:
        base_out["failure_reason"] = "falha_testes_ocultos_apenas"
    return base_out
