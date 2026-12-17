"""Construtor determinístico do corpus prospectivo do Passo 02-C.1 (protocolo 02C1-local-1.0.0).

Gera tarefas inéditas (sem sobreposição com data/corpus_02C.json):
- 8 famílias novas (SPAN, BOT2_DIFF, TOP3_SUM, MEDIAN_ODD, TRIM_SUM, TAIL_DESC, INNER_MEAN, GAP_ENDS)
- Split de desenvolvimento separado: data/corpus_02C1_dev.json (8 casos: 1 por família)
- Split confirmatório: data/corpus_02C1.json (48 casos: 8 famílias x 6 defeitos distintos)
- Separação física obrigatória:
    * data/corpus_02C1_generation.json (somente requisitos, código inicial e 4 testes públicos)
    * data/corpus_02C1_evaluation.json (4 públicos + 6 testes ocultos disjuntos + aprovações iniciais)

Todos os gabaritos são calculados por oráculo independente em aritmética exata (Fraction / Python puro).
Nenhum código candidato é executado via eval/exec; o código inicial é validado pelo interpretador AST restrito.
"""
from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from evaluators import code_eval

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

SCHEMA_VERSION = "02C1-corpus-1.0.0"

FAMILIES_SPEC = {
    "SPAN": {
        "difficulty": "low",
        "output_type": "int",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a non-empty list of integers `xs` "
            "and returns the span (maximum element minus minimum element)."
        ),
        "reference_code": "def solve(xs):\n    return max(xs) - min(xs)",
        "public_inputs": [[3, 1, 9, 4], [-5, 2, -1], [7, 7, 7], [10, -10]],
        "hidden_inputs": [[0, 100, 50, 25], [-8, -2, -15, -1], [42], [5, -3, 8, -3, 8], [1, 2, 3, 4, 5], [-100, 0, 100]],
        "dev_fault": ("dev_add_instead_of_sub", "wrong_operator", "def solve(xs):\n    return max(xs) + min(xs)"),
        "faults": [
            ("wrong_operator", "def solve(xs):\n    return max(xs) + min(xs)"),
            ("wrong_order_or_sign", "def solve(xs):\n    return min(xs) - max(xs)"),
            ("missing_sort", "def solve(xs):\n    return xs[-1] - xs[0]"),
            ("off_by_one", "def solve(xs):\n    return max(xs) - min(xs) - 1"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sum(xs) - min(xs)"),
            ("wrong_slice_or_index", "def solve(xs):\n    return max(xs) - xs[0]"),
        ],
    },
    "BOT2_DIFF": {
        "difficulty": "low",
        "output_type": "int",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of at least 2 integers `xs` "
            "and returns the difference between the second smallest element and the smallest element "
            "(with duplicates counted individually)."
        ),
        "reference_code": "def solve(xs):\n    return sorted(xs)[1] - sorted(xs)[0]",
        "public_inputs": [[10, 2, 5, 8], [4, 4, 9], [-3, -10, 0, 5], [7, 1]],
        "hidden_inputs": [[100, 50, 25, 10], [-1, -1, -1, 2], [9, 3, 6, 3, 12], [-20, -5, -12], [0, 1, 2], [8, 2, 15, 4, 20]],
        "dev_fault": ("dev_unsorted", "missing_sort", "def solve(xs):\n    return xs[1] - xs[0]"),
        "faults": [
            ("missing_sort", "def solve(xs):\n    return xs[1] - xs[0]"),
            ("wrong_order_or_sign", "def solve(xs):\n    return sorted(xs)[0] - sorted(xs)[1]"),
            ("wrong_slice_or_index", "def solve(xs):\n    return sorted(xs)[2] - sorted(xs)[0]"),
            ("wrong_operator", "def solve(xs):\n    return sorted(xs)[1] + sorted(xs)[0]"),
            ("off_by_one", "def solve(xs):\n    return sorted(xs)[-1] - sorted(xs)[-2]"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return max(xs) - sorted(xs)[0]"),
        ],
    },
    "TOP3_SUM": {
        "difficulty": "medium",
        "output_type": "int",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of at least 3 integers `xs` "
            "and returns the sum of the 3 largest elements."
        ),
        "reference_code": "def solve(xs):\n    return sum(sorted(xs)[-3:])",
        "public_inputs": [[1, 5, 2, 9, 3], [4, 4, 4, 1], [-10, -2, -5, -1, -8], [7, 2, 6]],
        "hidden_inputs": [[10, 20, 30, 40, 50], [-1, -2, -3], [0, 0, 5, 5, 2], [9, 1, 8, 2, 7, 3], [-5, 10, -2, 4, 0], [100, 1, 2, 3, 99]],
        "dev_fault": ("dev_bottom3", "wrong_slice_or_index", "def solve(xs):\n    return sum(sorted(xs)[:3])"),
        "faults": [
            ("wrong_slice_or_index", "def solve(xs):\n    return sum(sorted(xs)[:3])"),
            ("off_by_one", "def solve(xs):\n    return sum(sorted(xs)[-2:])"),
            ("missing_sort", "def solve(xs):\n    return sum(xs[-3:])"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sum(sorted(xs)[-3:-1])"),
            ("wrong_operator", "def solve(xs):\n    return max(xs) * 3"),
            ("wrong_order_or_sign", "def solve(xs):\n    return sum(sorted(xs)[3:])"),
        ],
    },
    "MEDIAN_ODD": {
        "difficulty": "medium",
        "output_type": "int",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of integers `xs` with odd length (>= 3) "
            "and returns its median element."
        ),
        "reference_code": "def solve(xs):\n    return sorted(xs)[len(xs) // 2]",
        "public_inputs": [[100, 1, 2], [10, 2, 8, 4, 6], [-7, -1, -3, -9, -5], [3, 3, 8, 1, 3]],
        "hidden_inputs": [[100, 1, 50], [7, 2, 9, 4, 5, 1, 8], [-10, 0, 10], [4, 4, 4, 4, 4], [20, 15, 25, 5, 30, 10, 35], [-2, -8, -4, -6, -10]],
        "dev_fault": ("dev_unsorted_mid", "missing_sort", "def solve(xs):\n    return xs[len(xs) // 2]"),
        "faults": [
            ("missing_sort", "def solve(xs):\n    return xs[len(xs) // 2]"),
            ("off_by_one", "def solve(xs):\n    return sorted(xs)[len(xs) // 2 - 1]"),
            ("wrong_slice_or_index", "def solve(xs):\n    return sorted(xs)[len(xs) // 2 + 1]"),
            ("wrong_operator", "def solve(xs):\n    return sum(xs) // len(xs)"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return (min(xs) + max(xs)) // 2"),
            ("wrong_order_or_sign", "def solve(xs):\n    return sorted(xs)[0]"),
        ],
    },
    "TRIM_SUM": {
        "difficulty": "medium",
        "output_type": "int",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of at least 5 integers `xs` "
            "and returns the sum of the remaining elements after discarding the 2 smallest and 2 largest elements."
        ),
        "reference_code": "def solve(xs):\n    return sum(sorted(xs)[2:-2])",
        "public_inputs": [[1, 2, 10, 20, 100, 200], [5, 1, 9, 3, 7], [-10, -5, 0, 5, 10, 15], [4, 4, 4, 4, 4, 4]],
        "hidden_inputs": [[10, 1, 2, 3, 4, 5, 6], [-20, -10, -5, -2, -1], [0, 100, 1, 99, 2, 98, 50], [8, 3, 6, 1, 9, 2, 7, 4], [1, 1, 2, 2, 3, 3], [-5, 5, -4, 4, -3, 3, 0]],
        "dev_fault": ("dev_trim1", "off_by_one", "def solve(xs):\n    return sum(sorted(xs)[1:-1])"),
        "faults": [
            ("off_by_one", "def solve(xs):\n    return sum(sorted(xs)[1:-1])"),
            ("missing_sort", "def solve(xs):\n    return sum(xs[2:-2])"),
            ("wrong_slice_or_index", "def solve(xs):\n    return sum(sorted(xs)[2:-1])"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sum(sorted(xs)[1:-2])"),
            ("wrong_operator", "def solve(xs):\n    return sum(sorted(xs)[2:-2]) / len(xs)"),
            ("wrong_order_or_sign", "def solve(xs):\n    return sum(sorted(xs)[:2]) + sum(sorted(xs)[-2:])"),
        ],
    },
    "TAIL_DESC": {
        "difficulty": "medium",
        "output_type": "list",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of at least 3 integers `xs` "
            "and returns a list containing the 3 smallest elements sorted in descending order."
        ),
        "reference_code": "def solve(xs):\n    return sorted(sorted(xs)[:3], reverse=True)",
        "public_inputs": [[9, 2, 7, 1, 5], [4, 4, 1, 8], [-1, -5, 0, -3, 2], [10, 3, 6]],
        "hidden_inputs": [[100, 50, 25, 12, 6], [-10, -2, -8, -4], [3, 3, 3, 3], [8, 1, 9, 2, 7, 0], [5, 4, 3], [-1, 1, -2, 2, -3, 3]],
        "dev_fault": ("dev_asc", "wrong_order_or_sign", "def solve(xs):\n    return sorted(xs)[:3]"),
        "faults": [
            ("wrong_order_or_sign", "def solve(xs):\n    return sorted(xs)[:3]"),
            ("wrong_slice_or_index", "def solve(xs):\n    return sorted(xs, reverse=True)[:3]"),
            ("off_by_one", "def solve(xs):\n    return sorted(sorted(xs)[:2], reverse=True)"),
            ("missing_sort", "def solve(xs):\n    return sorted(xs[:3], reverse=True)"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sorted(xs)[-3:]"),
            ("wrong_operator", "def solve(xs):\n    return sorted(sorted(xs)[1:4], reverse=True)"),
        ],
    },
    "INNER_MEAN": {
        "difficulty": "high",
        "output_type": "float",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of integers `xs` with even length (>= 4) "
            "and returns the arithmetic mean of the two middle elements in sorted order (as a float/number)."
        ),
        "reference_code": "def solve(xs):\n    return (sorted(xs)[len(xs) // 2 - 1] + sorted(xs)[len(xs) // 2]) / 2",
        "public_inputs": [[10, 2, 7, 4], [1, 9, 3, 7, 5, 11], [-6, -2, -10, -3], [3, 3, 7, 7]],
        "hidden_inputs": [[0, 1, 2, 3], [20, 5, 15, 10, 25, 30], [-1, -5, -3, -7, -9, -11], [4, 4, 4, 4], [100, 1, 50, 51], [8, 2, 6, 4, 12, 10, 16, 14]],
        "dev_fault": ("dev_floordiv", "wrong_operator", "def solve(xs):\n    return (sorted(xs)[len(xs) // 2 - 1] + sorted(xs)[len(xs) // 2]) // 2"),
        "faults": [
            ("wrong_operator", "def solve(xs):\n    return (sorted(xs)[len(xs) // 2 - 1] + sorted(xs)[len(xs) // 2]) // 2"),
            ("off_by_one", "def solve(xs):\n    return (sorted(xs)[len(xs) // 2] + sorted(xs)[len(xs) // 2 + 1]) / 2"),
            ("missing_sort", "def solve(xs):\n    return (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sum(xs) / len(xs)"),
            ("wrong_slice_or_index", "def solve(xs):\n    return sorted(xs)[len(xs) // 2]"),
            ("wrong_order_or_sign", "def solve(xs):\n    return (sorted(xs)[len(xs) // 2 - 1] + sorted(xs)[len(xs) // 2])"),
        ],
    },
    "GAP_ENDS": {
        "difficulty": "high",
        "output_type": "int",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of at least 4 integers `xs` "
            "and returns the absolute difference between the sum of the 2 largest elements and the sum of the 2 smallest elements."
        ),
        "reference_code": "def solve(xs):\n    return abs(sum(sorted(xs)[-2:]) - sum(sorted(xs)[:2]))",
        "public_inputs": [[1, 2, 10, 20], [-10, -5, 1, 2, 8], [5, 5, 5, 5], [9, 3, 7, 1, 4]],
        "hidden_inputs": [[0, 1, 2, 3, 4, 5], [-20, -15, -2, -1], [100, 1, 2, 99], [4, 8, 4, 8, 6], [-5, 5, -1, 1], [10, 20, 30, 40, 50, 60]],
        "dev_fault": ("dev_add", "wrong_operator", "def solve(xs):\n    return abs(sum(sorted(xs)[-2:]) + sum(sorted(xs)[:2]))"),
        "faults": [
            ("wrong_operator", "def solve(xs):\n    return abs(sum(sorted(xs)[-2:]) + sum(sorted(xs)[:2]))"),
            ("wrong_order_or_sign", "def solve(xs):\n    return sum(sorted(xs)[:2]) - sum(sorted(xs)[-2:])"),
            ("off_by_one", "def solve(xs):\n    return abs(max(xs) - min(xs))"),
            ("missing_sort", "def solve(xs):\n    return abs(sum(xs[-2:]) - sum(xs[:2]))"),
            ("wrong_slice_or_index", "def solve(xs):\n    return abs(sum(sorted(xs)[-3:]) - sum(sorted(xs)[:2]))"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return abs(sum(sorted(xs)[-2:]) - sum(sorted(xs)[:3]))"),
        ],
    },
}


def oracle_02c1(family: str, xs: list[int]):
    """Independent exact oracle for all 8 prospective 02-C.1 families."""
    vals = list(xs)
    if family == "SPAN":
        if not vals:
            raise ValueError("SPAN requires >= 1 integer")
        return max(vals) - min(vals)
    if family == "BOT2_DIFF":
        if len(vals) < 2:
            raise ValueError("BOT2_DIFF requires >= 2 integers")
        s = sorted(vals)
        return s[1] - s[0]
    if family == "TOP3_SUM":
        if len(vals) < 3:
            raise ValueError("TOP3_SUM requires >= 3 integers")
        return sum(sorted(vals)[-3:])
    if family == "MEDIAN_ODD":
        if len(vals) < 3 or len(vals) % 2 == 0:
            raise ValueError("MEDIAN_ODD requires odd length >= 3")
        return sorted(vals)[len(vals) // 2]
    if family == "TRIM_SUM":
        if len(vals) < 5:
            raise ValueError("TRIM_SUM requires >= 5 integers")
        return sum(sorted(vals)[2:-2])
    if family == "TAIL_DESC":
        if len(vals) < 3:
            raise ValueError("TAIL_DESC requires >= 3 integers")
        return sorted(sorted(vals)[:3], reverse=True)
    if family == "INNER_MEAN":
        if len(vals) < 4 or len(vals) % 2 != 0:
            raise ValueError("INNER_MEAN requires even length >= 4")
        s = sorted(vals)
        m = len(s) // 2
        return float(Fraction(s[m - 1] + s[m], 2))
    if family == "GAP_ENDS":
        if len(vals) < 4:
            raise ValueError("GAP_ENDS requires >= 4 integers")
        s = sorted(vals)
        return abs(sum(s[-2:]) - sum(s[:2]))
    raise KeyError(f"Unknown 02-C.1 family: {family}")


def make_case(case_id: str, family: str, spec: dict, defect_type: str, initial_code: str, split: str) -> dict:
    pub_tests = [{"input": x, "expected": oracle_02c1(family, x)} for x in spec["public_inputs"]]
    hid_tests = [{"input": x, "expected": oracle_02c1(family, x)} for x in spec["hidden_inputs"]]

    # Verify public and hidden inputs are strictly disjoint
    pub_set = {json.dumps(t["input"]) for t in pub_tests}
    hid_set = {json.dumps(t["input"]) for t in hid_tests}
    assert not (pub_set & hid_set), f"{case_id}: overlapping public/hidden inputs"
    assert len(pub_tests) == 4 and len(hid_tests) == 6

    # Verify reference code passes 100% under restricted AST
    ref_pub = code_eval(spec["reference_code"], pub_tests, extended=True)
    ref_hid = code_eval(spec["reference_code"], hid_tests, extended=True)
    assert ref_pub["supported"] and ref_pub["semantic_ok"], f"{case_id}: reference failed public"
    assert ref_hid["supported"] and ref_hid["semantic_ok"], f"{case_id}: reference failed hidden"

    # Evaluate initial faulty code under restricted AST
    init_pub = code_eval(initial_code, pub_tests, extended=True)
    init_hid = code_eval(initial_code, hid_tests, extended=True)
    assert init_pub["supported"] and init_hid["supported"], f"{case_id}: initial code unsupported in AST"
    assert init_pub["tests_passed"] < len(pub_tests), (
        f"{case_id}: initial code unexpectedly passed all public tests! ({initial_code})"
    )

    return {
        "case_id": case_id,
        "family": family,
        "split": split,
        "difficulty": spec["difficulty"],
        "output_type": spec["output_type"],
        "defect_type": defect_type,
        "source": "constructed_prospective_02C1",
        "requirement": spec["requirement"],
        "initial": initial_code,
        "public": {"details": init_pub["details"]},
        "confirmation": {"details": init_hid["details"]},
    }


def split_materials(cases: list[dict]):
    gen = [
        {
            "case_id": c["case_id"],
            "family": c["family"],
            "split": c["split"],
            "difficulty": c["difficulty"],
            "defect_type": c["defect_type"],
            "source": c["source"],
            "requirement": c["requirement"],
            "initial": c["initial"],
            "public": {
                "details": [
                    {
                        "input": d["input"],
                        "expected": d["expected"],
                        **({"actual": d["actual"]} if "actual" in d else {"error": d["error"]}),
                        "passed": bool(d["passed"]),
                    }
                    for d in c["public"]["details"]
                ]
            },
        }
        for c in cases
    ]
    ev = [
        {
            "case_id": c["case_id"],
            "family": c["family"],
            "split": c["split"],
            "difficulty": c["difficulty"],
            "defect_type": c["defect_type"],
            "output_type": c["output_type"],
            "public_tests": [{"input": d["input"], "expected": d["expected"]} for d in c["public"]["details"]],
            "confirmation_tests": [{"input": d["input"], "expected": d["expected"]} for d in c["confirmation"]["details"]],
            "initial_public_passed": [bool(d["passed"]) for d in c["public"]["details"]],
            "initial_confirmation_passed": [bool(d["passed"]) for d in c["confirmation"]["details"]],
        }
        for c in cases
    ]
    return gen, ev


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build_all() -> dict:
    dev_cases = []
    conf_cases = []
    for fam, spec in FAMILIES_SPEC.items():
        dev_name, dev_dtype, dev_code = spec["dev_fault"]
        dev_cases.append(make_case(f"DEV_{fam}_1", fam, spec, dev_dtype, dev_code, "dev"))
        for idx, (dtype, code) in enumerate(spec["faults"], start=1):
            conf_cases.append(make_case(f"{fam}_{idx}", fam, spec, dtype, code, "confirmatory"))

    # Verify zero overlap with original 02-C corpus
    orig_path = DATA / "corpus_02C.json"
    orig_cases = json.loads(orig_path.read_text(encoding="utf-8"))
    orig_ids = {c["case_id"] for c in orig_cases}
    orig_fams = {c["family"] for c in orig_cases}
    orig_reqs = {c["requirement"] for c in orig_cases}
    new_ids = {c["case_id"] for c in conf_cases} | {c["case_id"] for c in dev_cases}
    new_fams = {c["family"] for c in conf_cases}
    new_reqs = {c["requirement"] for c in conf_cases}
    assert not (orig_ids & new_ids), "Case ID overlap with 02-C"
    assert not (orig_fams & new_fams), "Family overlap with 02-C"
    assert not (orig_reqs & new_reqs), "Requirement overlap with 02-C"

    # Verify unique case_ids and unique (family, initial) within confirmatory split
    assert len({c["case_id"] for c in conf_cases}) == 48
    assert len({(c["family"], c["initial"]) for c in conf_cases}) == 48

    gen, ev = split_materials(conf_cases)
    dev_gen, dev_ev = split_materials(dev_cases)

    files = {
        "corpus_02C1.json": conf_cases,
        "corpus_02C1_generation.json": gen,
        "corpus_02C1_evaluation.json": ev,
        "corpus_02C1_dev.json": dev_cases,
        "corpus_02C1_dev_generation.json": dev_gen,
        "corpus_02C1_dev_evaluation.json": dev_ev,
    }
    hashes = {}
    for fname, obj in files.items():
        p = DATA / fname
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        hashes[f"data/{fname}"] = {"bytes": p.stat().st_size, "sha256": sha(p), "n_cases": len(obj)}
    return hashes


if __name__ == "__main__":
    res = build_all()
    print(json.dumps(res, indent=2, ensure_ascii=False))
