"""Construtor determinístico do corpus prospectivo 02-C.1 v2 (`02C1-corpus-2.0.0`, J = 72 casos).

Preserva integralmente `build_corpus_02c1.py` e `data/corpus_02C1*.json` (v1, J = 48).
Amplia a diversidade com +4 famílias algorítmicas genuinamente novas (total: 12 famílias x 6 defeitos = 72 casos
confirmatórios + 12 casos de desenvolvimento), evitando variantes superficiais nas mesmas 8 famílias:
- Famílias 1–8 (herdadas sem alteração da v1): SPAN, BOT2_DIFF, TOP3_SUM, MEDIAN_ODD, TRIM_SUM, TAIL_DESC, INNER_MEAN, GAP_ENDS
- Famílias 9–12 (inéditas v2):
    9.  SUM_EXCEPT_MAX (low, int): sum(xs) - max(xs)
    10. TRIM_RANGE     (medium, int): sorted(xs)[-2] - sorted(xs)[1]
    11. TOP2_MEAN      (high, float): (sorted(xs)[-1] + sorted(xs)[-2]) / 2
    12. MID3_ASC       (high, list): sorted(xs)[len(xs) // 2 - 1 : len(xs) // 2 + 2]

Gera arquivos versionados com separação física geração x avaliação:
- data/corpus_02C1_v2.json (72 casos)
- data/corpus_02C1_v2_generation.json (somente públicos; zero testes ocultos)
- data/corpus_02C1_v2_evaluation.json (4 públicos + 6 ocultos disjuntos)
- data/corpus_02C1_v2_dev*.json (12 casos de desenvolvimento)
"""
from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import build_corpus_02c1 as v1
from evaluators import code_eval

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SCHEMA_VERSION = "02C1-corpus-2.0.0"

EXTRA_FAMILIES_V2 = {
    "SUM_EXCEPT_MAX": {
        "difficulty": "low",
        "output_type": "int",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of at least 2 integers `xs` "
            "and returns the sum of all elements after removing one occurrence of the maximum element."
        ),
        "reference_code": "def solve(xs):\n    return sum(xs) - max(xs)",
        "public_inputs": [[3, 1, 9, 4], [5, 5, 2], [-10, -2, -5], [7, 1]],
        "hidden_inputs": [[10, 20, 30, 40], [-1, -1, -1], [0, 100, 0], [8, 3, 8, 1, 2], [-5, 5, 0, -2], [1, 2, 3, 4, 5, 6]],
        "dev_fault": ("dev_sub_min", "wrong_operator", "def solve(xs):\n    return sum(xs) - min(xs)"),
        "faults": [
            ("wrong_operator", "def solve(xs):\n    return sum(xs) + max(xs)"),
            ("wrong_order_or_sign", "def solve(xs):\n    return max(xs) - sum(xs)"),
            ("missing_sort", "def solve(xs):\n    return sum(xs[:-1])"),
            ("off_by_one", "def solve(xs):\n    return sum(sorted(xs)[:-2])"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sum(xs) - min(xs)"),
            ("wrong_slice_or_index", "def solve(xs):\n    return sum(sorted(xs)[1:])"),
        ],
    },
    "TRIM_RANGE": {
        "difficulty": "medium",
        "output_type": "int",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of at least 4 integers `xs` "
            "and returns the difference between the second largest element and the second smallest element."
        ),
        "reference_code": "def solve(xs):\n    return sorted(xs)[-2] - sorted(xs)[1]",
        "public_inputs": [[20, 1, 8, 3], [100, 5, 12, 5, 9], [10, -20, 2, -4], [7, 7, 2, 2]],
        "hidden_inputs": [[0, 10, 20, 30, 40], [-10, -8, -6, -4], [4, 4, 4, 4], [100, 1, 50, 25, 75, 2], [-5, 15, -2, 8, 3], [9, 1, 8, 2, 7, 3]],
        "dev_fault": ("dev_full_span", "off_by_one", "def solve(xs):\n    return max(xs) - min(xs)"),
        "faults": [
            ("off_by_one", "def solve(xs):\n    return max(xs) - min(xs)"),
            ("wrong_order_or_sign", "def solve(xs):\n    return sorted(xs)[1] - sorted(xs)[-2]"),
            ("missing_sort", "def solve(xs):\n    return xs[-2] - xs[1]"),
            ("wrong_operator", "def solve(xs):\n    return sorted(xs)[-2] + sorted(xs)[1]"),
            ("wrong_slice_or_index", "def solve(xs):\n    return sorted(xs)[-1] - sorted(xs)[1]"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sorted(xs)[-2] - sorted(xs)[0]"),
        ],
    },
    "TOP2_MEAN": {
        "difficulty": "high",
        "output_type": "float",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of at least 2 integers `xs` "
            "and returns the arithmetic mean of the 2 largest elements (as a float/number)."
        ),
        "reference_code": "def solve(xs):\n    return (sorted(xs)[-1] + sorted(xs)[-2]) / 2",
        "public_inputs": [[1, 4, 7, 2], [10, 10, 3], [-8, -3, -1, -5], [6, 9]],
        "hidden_inputs": [[100, 50, 25, 10], [-10, -9, -8], [5, 5, 5, 5], [2, 11, 4, 8, 1], [-3, 4, 0, 7], [20, 1, 19, 2, 18]],
        "dev_fault": ("dev_floordiv", "wrong_operator", "def solve(xs):\n    return (sorted(xs)[-1] + sorted(xs)[-2]) // 2"),
        "faults": [
            ("wrong_operator", "def solve(xs):\n    return (sorted(xs)[-1] + sorted(xs)[-2]) // 2"),
            ("wrong_slice_or_index", "def solve(xs):\n    return (sorted(xs)[0] + sorted(xs)[1]) / 2"),
            ("missing_sort", "def solve(xs):\n    return (xs[-1] + xs[-2]) / 2"),
            ("off_by_one", "def solve(xs):\n    return (sorted(xs)[-1] + sorted(xs)[-2])"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sum(xs) / len(xs)"),
            ("wrong_order_or_sign", "def solve(xs):\n    return (sorted(xs)[-1] - sorted(xs)[-2]) / 2"),
        ],
    },
    "MID3_ASC": {
        "difficulty": "high",
        "output_type": "list",
        "requirement": (
            "Write a Python function `def solve(xs):` that takes a list of integers `xs` with odd length (>= 5) "
            "and returns a list of the 3 middle elements in ascending sorted order."
        ),
        "reference_code": "def solve(xs):\n    return sorted(xs)[len(xs) // 2 - 1 : len(xs) // 2 + 2]",
        "public_inputs": [[9, 1, 5, 3, 7], [20, 4, 16, 8, 12, 2, 10], [-5, -1, -9, -3, -7], [4, 4, 9, 1, 4]],
        "hidden_inputs": [[100, 1, 50, 25, 75], [7, 2, 9, 4, 5, 1, 8, 6, 3], [-10, 0, 10, -5, 5], [3, 3, 3, 3, 3], [15, 3, 12, 6, 9, 18, 21], [-2, -8, -4, -6, -10]],
        "dev_fault": ("dev_unsorted_mid3", "missing_sort", "def solve(xs):\n    return xs[len(xs) // 2 - 1 : len(xs) // 2 + 2]"),
        "faults": [
            ("missing_sort", "def solve(xs):\n    return xs[len(xs) // 2 - 1 : len(xs) // 2 + 2]"),
            ("off_by_one", "def solve(xs):\n    return sorted(xs)[len(xs) // 2 - 1 : len(xs) // 2 + 1]"),
            ("wrong_slice_or_index", "def solve(xs):\n    return sorted(xs)[len(xs) // 2 : len(xs) // 2 + 3]"),
            ("wrong_order_or_sign", "def solve(xs):\n    return sorted(xs, reverse=True)[len(xs) // 2 - 1 : len(xs) // 2 + 2]"),
            ("wrong_agg_or_boundary", "def solve(xs):\n    return sorted(xs)[:3]"),
            ("wrong_operator", "def solve(xs):\n    return sorted(xs)[-3:]"),
        ],
    },
}

ALL_FAMILIES_V2 = {**v1.FAMILIES_SPEC, **EXTRA_FAMILIES_V2}


def oracle_02c1_v2(family: str, xs: list[int]):
    """Independent exact oracle for all 12 prospective 02-C.1 v2 families."""
    if family in v1.FAMILIES_SPEC:
        return v1.oracle_02c1(family, xs)
    vals = list(xs)
    if family == "SUM_EXCEPT_MAX":
        if len(vals) < 2:
            raise ValueError("SUM_EXCEPT_MAX requires >= 2 integers")
        return sum(vals) - max(vals)
    if family == "TRIM_RANGE":
        if len(vals) < 4:
            raise ValueError("TRIM_RANGE requires >= 4 integers")
        s = sorted(vals)
        return s[-2] - s[1]
    if family == "TOP2_MEAN":
        if len(vals) < 2:
            raise ValueError("TOP2_MEAN requires >= 2 integers")
        s = sorted(vals)
        return float(Fraction(s[-1] + s[-2], 2))
    if family == "MID3_ASC":
        if len(vals) < 5 or len(vals) % 2 == 0:
            raise ValueError("MID3_ASC requires odd length >= 5")
        s = sorted(vals)
        m = len(s) // 2
        return s[m - 1 : m + 2]
    raise KeyError(f"Unknown 02-C.1 v2 family: {family}")


def make_case_v2(case_id: str, family: str, spec: dict, defect_type: str, initial_code: str, split: str) -> dict:
    pub_tests = [{"input": x, "expected": oracle_02c1_v2(family, x)} for x in spec["public_inputs"]]
    hid_tests = [{"input": x, "expected": oracle_02c1_v2(family, x)} for x in spec["hidden_inputs"]]

    pub_set = {json.dumps(t["input"]) for t in pub_tests}
    hid_set = {json.dumps(t["input"]) for t in hid_tests}
    assert not (pub_set & hid_set), f"{case_id}: overlapping public/hidden inputs"
    assert len(pub_tests) == 4 and len(hid_tests) == 6

    ref_pub = code_eval(spec["reference_code"], pub_tests, extended=True)
    ref_hid = code_eval(spec["reference_code"], hid_tests, extended=True)
    assert ref_pub["supported"] and ref_pub["semantic_ok"], f"{case_id}: reference failed public"
    assert ref_hid["supported"] and ref_hid["semantic_ok"], f"{case_id}: reference failed hidden"

    init_pub = code_eval(initial_code, pub_tests, extended=True)
    init_hid = code_eval(initial_code, hid_tests, extended=True)
    assert init_pub["supported"] and init_hid["supported"], f"{case_id}: initial code unsupported in AST"
    assert init_pub["tests_passed"] < len(pub_tests), f"{case_id}: initial code passed all public tests! ({initial_code})"

    return {
        "case_id": case_id,
        "family": family,
        "split": split,
        "difficulty": spec["difficulty"],
        "output_type": spec["output_type"],
        "defect_type": defect_type,
        "source": "constructed_prospective_02C1_v2",
        "requirement": spec["requirement"],
        "initial": initial_code,
        "public": {"details": init_pub["details"]},
        "confirmation": {"details": init_hid["details"]},
    }


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build_all_v2() -> dict:
    dev_cases = []
    conf_cases = []
    for fam, spec in ALL_FAMILIES_V2.items():
        _, dev_dtype, dev_code = spec["dev_fault"]
        dev_cases.append(make_case_v2(f"DEV_{fam}_1", fam, spec, dev_dtype, dev_code, "dev"))
        for idx, (dtype, code) in enumerate(spec["faults"], start=1):
            conf_cases.append(make_case_v2(f"{fam}_{idx}", fam, spec, dtype, code, "confirmatory"))

    # Zero overlap with original 02-C
    orig_cases = json.loads((DATA / "corpus_02C.json").read_text(encoding="utf-8"))
    assert not ({c["case_id"] for c in conf_cases} & {c["case_id"] for c in orig_cases})
    assert not ({c["family"] for c in conf_cases} & {c["family"] for c in orig_cases})
    assert not ({c["requirement"] for c in conf_cases} & {c["requirement"] for c in orig_cases})

    assert len(conf_cases) == 72 and len(dev_cases) == 12
    assert len({c["case_id"] for c in conf_cases}) == 72
    assert len({(c["family"], c["initial"]) for c in conf_cases}) == 72

    gen, ev = v1.split_materials(conf_cases)
    dev_gen, dev_ev = v1.split_materials(dev_cases)

    files = {
        "corpus_02C1_v2.json": conf_cases,
        "corpus_02C1_v2_generation.json": gen,
        "corpus_02C1_v2_evaluation.json": ev,
        "corpus_02C1_v2_dev.json": dev_cases,
        "corpus_02C1_v2_dev_generation.json": dev_gen,
        "corpus_02C1_v2_dev_evaluation.json": dev_ev,
    }
    out = {}
    for fname, obj in files.items():
        p = DATA / fname
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        out[f"data/{fname}"] = {"bytes": p.stat().st_size, "sha256": sha(p), "n_cases": len(obj)}
    return out


if __name__ == "__main__":
    print(json.dumps(build_all_v2(), indent=2, ensure_ascii=False))
