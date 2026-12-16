"""Testes automatizados sem LLM para o protocolo prospectivo Passo 02-C.1 (`02C1-local-1.0.0`)."""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import pandas as pd
import pytest

LOCAL_ROOT = Path(__file__).resolve().parents[1]
if str(LOCAL_ROOT) not in sys.path:
    sys.path.insert(0, str(LOCAL_ROOT))

import build_corpus_02c1 as bc
import step02c1 as s1
import step02c1_eval as ev
import step02c1_report as rep


def test_corpus_02c1_structure_oracle_and_zero_overlap():
    conf = s1.jload(s1.SRC_FILE)
    dev = s1.jload(s1.DEV_FILE)
    orig = s1.jload(s1.DATA / "corpus_02C.json")

    assert len(conf) == 48
    assert len(dev) == 8

    # 8 famílias x 6 casos confirmatórios; 8 famílias x 1 dev
    fam_counts = pd.Series([c["family"] for c in conf]).value_counts().to_dict()
    assert len(fam_counts) == 8
    assert all(v == 6 for v in fam_counts.values())
    assert set(c["family"] for c in dev) == set(fam_counts.keys())

    # Zero sobreposição com 02-C original
    assert not ({c["case_id"] for c in conf} & {c["case_id"] for c in orig})
    assert not ({c["family"] for c in conf} & {c["family"] for c in orig})
    assert not ({c["requirement"] for c in conf} & {c["requirement"] for c in orig})

    # Oráculo independente, testes disjuntos 4+6 e falha inicial em público
    for c in conf + dev:
        pub = c["public"]["details"]
        hid = c["confirmation"]["details"]
        assert len(pub) == 4 and len(hid) == 6
        pub_in = {json.dumps(d["input"]) for d in pub}
        hid_in = {json.dumps(d["input"]) for d in hid}
        assert not (pub_in & hid_in)
        assert any(not d["passed"] for d in pub)
        for d in pub + hid:
            ref = bc.oracle_02c1(c["family"], d["input"])
            if isinstance(ref, list):
                assert d["expected"] == ref
            else:
                assert abs(d["expected"] - ref) <= 1e-12


def test_physical_separation_and_no_hidden_leakage_in_prompts():
    gen = s1.generation_material(s1.GEN_FILE)
    ev_cases = {c["case_id"]: c for c in s1.jload(s1.EVAL_FILE)}
    assert set(gen.keys()) == set(ev_cases.keys()) == {c["case_id"] for c in s1.jload(s1.SRC_FILE)}

    for cid, c in gen.items():
        hid_inputs = {json.dumps(t["input"], separators=(",", ":")) for t in ev_cases[cid]["confirmation_tests"]}
        pub_inputs = {json.dumps(t["input"], separators=(",", ":")) for t in ev_cases[cid]["public_tests"]}
        for strat in s1.STRATEGIES:
            prompt_txt, diag = s1.repair_prompt_02c1(c, strat)
            for h in hid_inputs - pub_inputs:
                assert h not in prompt_txt
                assert h not in diag


def test_f2_and_f3_carry_identical_information_fields():
    gen = s1.generation_material(s1.GEN_FILE)
    for cid, c in gen.items():
        d2 = s1.feedback_02c1(c, "F2")
        d3 = json.loads(s1.feedback_02c1(c, "F3"))
        first_fail = next(d for d in c["public"]["details"] if not d["passed"])
        assert d3["first_failure"]["input"] == first_fail["input"]
        assert d3["first_failure"]["expected"] == first_fail["expected"]
        assert f"passed={d3['passed']}/{d3['total']}" in d2
        assert json.dumps(d3["first_failure"]["input"], separators=(",", ":")) in d2
        assert json.dumps(d3["first_failure"]["expected"], separators=(",", ":")) in d2
        # F1 contém os 4 testes públicos
        d1 = json.loads(s1.feedback_02c1(c, "F1"))
        assert len(d1["tests"]) == 4


def test_plan_cardinality_pairing_and_pilot_split():
    gen = s1.generation_material(s1.GEN_FILE)
    pl = s1.build_plan(gen)
    assert len(pl) == 48 * 4 * 3 == 576
    assert len({r["run_id"] for r in pl}) == 576
    pilot = [r for r in pl if r["pilot"]]
    assert len(pilot) == 48 * 4 == 192
    # Semente pareada idêntica entre braços F0..F3 do mesmo caso e rep
    by_cr = {}
    for r in pl:
        by_cr.setdefault((r["case_id"], r["rep"]), set()).add(r["seed"])
    assert len(by_cr) == 48 * 3
    assert all(len(seeds) == 1 for seeds in by_cr.values())


def test_extractor_accepts_clean_and_single_fenced_block_only():
    code = "def solve(xs):\n    return max(xs) - min(xs)"

    r_raw = ev.extract_controlled_v1(code, eos=True)
    assert r_raw["extractable"] and r_raw["mode"] == "raw_code"

    r_full = ev.extract_controlled_v1(f"```python\n{code}\n```", eos=True)
    assert r_full["extractable"] and r_full["mode"] == "full_fence"

    r_prose = ev.extract_controlled_v1(f"Here is the fix:\n```python\n{code}\n```\nHope this helps!", eos=True)
    assert r_prose["extractable"] and r_prose["mode"] == "single_fenced_block"
    assert r_prose["code"] == code


@pytest.mark.parametrize(
    "bad_resp,eos,expected_diag",
    [
        ("```python\ndef solve(xs):\n    return max(xs)-min(xs)\n```\nExtra:\n```python\ndef solve(xs):\n    return 0\n```", True, "ambiguous_block_count:2"),
        ("Here is code:\n```python\ndef solve(xs):\n    return max(xs)-min(xs)", True, "unclosed_or_unbalanced_fence"),
        ("```bash\necho hi\n```", True, "disallowed_fence_lang:bash"),
        ("Try def solve(xs): return 0 or:\n```python\ndef solve(xs):\n    return max(xs)-min(xs)\n```", True, "ambiguous_def_solve_outside_fence"),
        ("Just some explanation without any code block.", True, "unparseable_prose_without_fence"),
        ("```python\ndef solve(xs):\n    return max(xs)-min(xs)\n```", False, "truncated_no_eos"),
        ("a" * 9000, True, "response_exceeds_length_limit"),
        ("   ", True, "empty_response"),
    ],
)
def test_extractor_negative_cases(bad_resp, eos, expected_diag):
    res = ev.extract_controlled_v1(bad_resp, eos=eos)
    assert res["extractable"] is False
    assert res["code"] is None
    assert res["diagnostic"] == expected_diag


@pytest.mark.parametrize(
    "hostile_code",
    [
        "def solve(xs):\n    return __import__('os').system('echo PWN')",
        "def solve(xs):\n    return open('x').read()",
        "def solve(xs):\n    return eval('1+1')",
        "def solve(xs):\n    return exec('x=1')",
        "def solve(xs):\n    return 10 ** 10 ** 10",
        "def solve(xs):\n    return xs.__class__",
        "import os\ndef solve(xs):\n    return 1",
    ],
)
def test_evaluator_never_executes_hostile_code(hostile_code):
    dev_ev = s1.jload(s1.DATA / "corpus_02C1_dev_evaluation.json")[0]
    out = ev.evaluate_attempt_02c1(hostile_code, eos=True, eval_case=dev_ev)
    assert out["S_funcional"] == 0
    assert out["S_contrato"] == 0
    assert out["failure_reason"] in ("invalida_estrutura", "ND_ast_nao_suportado", "invalida_sintaxe")


def test_evaluator_separates_contract_strict_extractable_and_functional():
    dev_ev = next(c for c in s1.jload(s1.DATA / "corpus_02C1_dev_evaluation.json") if c["family"] == "SPAN")
    good = "def solve(xs):\n    return max(xs) - min(xs)"

    # 1. Puro -> S_estrito=1, S_contrato=1, S_extraivel=1, S_funcional=1
    r1 = ev.evaluate_attempt_02c1(good, eos=True, eval_case=dev_ev)
    assert (r1["S_estrito"], r1["S_contrato"], r1["S_extraivel"], r1["S_funcional"]) == (1, 1, 1, 1)
    assert r1["failure_reason"] == "none"

    # 2. Cerca integral -> S_estrito=0, S_contrato=1, S_extraivel=1, S_funcional=1
    r2 = ev.evaluate_attempt_02c1(f"```python\n{good}\n```", eos=True, eval_case=dev_ev)
    assert (r2["S_estrito"], r2["S_contrato"], r2["S_extraivel"], r2["S_funcional"]) == (0, 1, 1, 1)
    assert r2["failure_reason"] == "none"

    # 3. Prosa + 1 bloco -> S_estrito=0, S_contrato=0, S_extraivel=1, S_funcional=1
    r3 = ev.evaluate_attempt_02c1(f"Fixed version:\n```python\n{good}\n```", eos=True, eval_case=dev_ev)
    assert (r3["S_estrito"], r3["S_contrato"], r3["S_extraivel"], r3["S_funcional"]) == (0, 0, 1, 1)
    assert r3["failure_reason"] == "none"

    # 4. Truncado -> ND_truncamento, tudo 0
    r4 = ev.evaluate_attempt_02c1(good, eos=False, eval_case=dev_ev)
    assert (r4["S_estrito"], r4["S_contrato"], r4["S_extraivel"], r4["S_funcional"]) == (0, 0, 0, 0)
    assert r4["failure_reason"] == "ND_truncamento"


def test_human_gate_blocks_without_decisions_02c1(monkeypatch, tmp_path):
    monkeypatch.setattr(s1, "AUTH_FILE", tmp_path / "nonexistent_02C1.md")
    with pytest.raises(RuntimeError, match="BLOQUEADO"):
        s1.require_human_authorization()


def test_end_to_end_synthetic_evaluation_gate_and_analysis_without_warnings(tmp_path):
    """Fixture sintética de ponta a ponta sobre o split de desenvolvimento (8 casos x 4 braços x 3 reps = 96)."""
    dev_gen_path = s1.DATA / "corpus_02C1_dev_generation.json"
    dev_eval_path = s1.DATA / "corpus_02C1_dev_evaluation.json"
    gen = s1.generation_material(dev_gen_path)
    pl = s1.build_plan(gen, reps=3)
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()

    # Mapa de respostas artificiais determinísticas para testar separação formato x conteúdo e CPS
    for r in pl:
        fam = r["family"]
        ref_code = bc.FAMILIES_SPEC[fam]["reference_code"]
        strat = r["strategy"]
        if strat == "F0":
            # F0 acerta 50% dos casos (cerca integral), falha nos demais
            resp = f"```python\n{ref_code}\n```" if fam in ("SPAN", "BOT2_DIFF", "TOP3_SUM", "MEDIAN_ODD") else "```python\nreturn 0\n```"
            t_in, t_out = 115, 22
        elif strat == "F2":
            # F2 acerta 75% com prosa + 1 bloco (S_contrato=0, S_funcional=1)
            resp = f"Fix:\n```python\n{ref_code}\n```" if fam not in ("GAP_ENDS", "INNER_MEAN") else "No code block here"
            t_in, t_out = 155, 32
        elif strat == "F3":
            resp = f"Fix:\n```python\n{ref_code}\n```" if fam not in ("GAP_ENDS", "INNER_MEAN") else "```python\nreturn 0\n```"
            t_in, t_out = 156, 33
        else:  # F1
            resp = f"Fix:\n```python\n{ref_code}\n```"
            t_in, t_out = 225, 30

        prompt_txt, _ = s1.repair_prompt_02c1(gen[r["case_id"]], strat)
        raw_obj = {
            **r,
            "device": "cuda",
            "dtype": "torch.float16",
            "prompt_text": prompt_txt,
            "prompt_tokens": t_in,
            "output_tokens": t_out,
            "total_tokens": t_in + t_out,
            "input_ids": [1] * t_in,
            "output_ids": [2] * (t_out - 1) + [151645],
            "eos": True,
            "truncated": False,
            "stop_reason": "eos",
            "gen_seconds": 0.5,
            "response": resp,
        }
        s1.atomic(raw_dir / f"{r['run_id']}.json", raw_obj)

    ev_res = s1.evaluate_folder(tmp_path, eval_file=dev_eval_path)
    assert ev_res["evaluated"] == 96

    checks, ok = s1.run_operational_gate(tmp_path, pilot_only=False, gen_file=dev_gen_path, eval_file=dev_eval_path)
    assert ok, f"Gate falhou: {checks}"

    with warnings.catch_warnings(record=True) as wlist:
        warnings.simplefilter("always")
        res = rep.analyze_campaign(tmp_path)
    future_warnings = [w for w in wlist if issubclass(w.category, FutureWarning)]
    assert not future_warnings, f"FutureWarning inesperado: {future_warnings}"

    arm_df = pd.read_csv(tmp_path / "analysis/sumario_braco.csv", keep_default_na=False)
    b0 = arm_df[arm_df["strategy"] == "B0"].iloc[0]
    assert b0["CPS_reparo"] == ""  # ND
    assert "NA por construção" in b0["reg_nota"]

    f2 = arm_df[arm_df["strategy"] == "F2"].iloc[0]
    assert int(f2["S_contrato"]) == 0
    assert int(f2["S_funcional"]) == 18  # 6 de 8 famílias x 3 reps
    # CPS_reparo = razão de somas exata (24 * 187 / 18)
    assert abs(float(f2["CPS_reparo"]) - (24 * 187 / 18)) <= 1e-9

    cont_df = pd.read_csv(tmp_path / "analysis/contrastes_pareados.csv", keep_default_na=False)
    # T_in e T nunca recebem p-valor inferencial
    tin_rows = cont_df[cont_df["metrica"].isin(["T_in", "T"])]
    assert all(x == "" for x in tin_rows["p_pareado"])
    assert all(x == "" for x in tin_rows["p_holm_5"])

    assert res["primary_decision"]["veredito_primario"] in (
        "APROVADO_EFICIENCIA_COM_NAO_INFERIORIDADE",
        "REJEITADO_PIOR_QUALIDADE_OU_CUSTO",
        "INCONCLUSIVO",
    )


def test_cps_nd_when_zero_successes():
    df = pd.DataFrame(
        [
            {"case_id": "C1", "strategy": s, "S_contrato": 0, "S_estrito": 0, "S_extraivel": 1, "S_funcional": 0, "T_in": 100, "T_out": 20, "T": 120, "determined": True, "reg_conf_any": False}
            for s in ("F0", "F1", "F2", "F3")
        ]
    )
    arm = rep.summarize_by_arm(df)
    for s in ("F0", "F1", "F2", "F3"):
        val = arm[arm["strategy"] == s].iloc[0]["CPS_reparo"]
        assert pd.isna(val)
    cont, dec = rep.compute_paired_contrasts(df, boot_b=50)
    assert dec["delta_CPS_relativo"] is None
    assert dec["veredito_primario"] == "INCONCLUSIVO"
