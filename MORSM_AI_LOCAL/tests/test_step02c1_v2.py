"""Testes automatizados sem LLM para o Passo 02-C.1 v2 (`02C1-local-1.1.0`, J=72, executor completo e simulador v2)."""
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

import build_corpus_02c1_v2 as bc2
from engine import BackendUnavailable
import step02c1_power_v2 as pw2
import step02c1_report_v2 as rep2
import step02c1_v2 as s2


class MockTok:
    def encode(self, s: str, add_special_tokens: bool = False):
        return [10 + (ord(ch) % 90) for ch in s[:120]]


class MockBackend:
    """Backend determinístico sem LLM compatível com a interface de engine.Backend para testes."""

    def __init__(self, device: str = "cuda", fail_after: int | None = None, transient_fail_once: bool = False):
        self.device = device
        self.tok = MockTok()
        self.calls = 0
        self.fail_after = fail_after
        self.transient_fail_once = transient_fail_once
        self._transient_done = False
        self.profile = {
            "device": device,
            "dtype": "torch.float16" if device == "cuda" else "torch.float32",
            "model": "MOCK_ONLY_NO_LLM",
        }

    def prefix(self, s: str) -> list[int]:
        return [1] * max(20, len(s) // 4)

    def generate(self, s: str, seed: int, cap: int, T=0.3, p=1.0, k=0) -> dict:
        self.calls += 1
        if self.fail_after is not None and self.calls > self.fail_after:
            raise BackendUnavailable("Simulated CUDA OOM for fallback test")
        if self.transient_fail_once and not self._transient_done:
            self._transient_done = True
            raise RuntimeError("Simulated transient runtime error")

        # Escolhe resposta determinística por presença de diagnóstico e família
        resp = "```python\ndef solve(xs):\n    return max(xs) - min(xs)\n```"
        for fam, spec in bc2.ALL_FAMILIES_V2.items():
            if spec["requirement"] in s:
                if "Public test diagnostic:" in s:
                    resp = f"Fixed logic:\n```python\n{spec['reference_code']}\n```"
                else:
                    # F0 acerta metade das famílias
                    if fam in ("SPAN", "BOT2_DIFF", "TOP3_SUM", "MEDIAN_ODD", "SUM_EXCEPT_MAX", "TRIM_RANGE"):
                        resp = f"```python\n{spec['reference_code']}\n```"
                    else:
                        resp = "```python\nreturn 0\n```"
                break

        in_ids = self.prefix(s)
        out_len = 24 if "Public test diagnostic:" not in s else 34
        out_ids = [2] * (out_len - 1) + [151645]
        return {
            "response": resp,
            "input_ids": in_ids,
            "output_ids": out_ids,
            "prompt_tokens": len(in_ids),
            "output_tokens": out_len,
            "output_content_tokens": out_len - 1,
            "total_tokens": len(in_ids) + out_len,
            "eos": True,
            "truncated": False,
            "stop_reason": "eos",
            "seconds": 0.01,
            "H_raw_first": 0.75,
            "H_policy_first": 0.20,
            "H_raw_mean": 0.30,
            "H_policy_mean": 0.08,
            "filter_delta": 1e-9,
            "tie_variants": 0,
        }


def test_corpus_v2_72_cases_12_families_oracle_and_no_overlap():
    conf = s2.jload(s2.SRC_FILE)
    dev = s2.jload(s2.DEV_FILE)
    orig = s2.jload(s2.DATA / "corpus_02C.json")

    assert len(conf) == 72
    assert len(dev) == 12
    fam_counts = pd.Series([c["family"] for c in conf]).value_counts().to_dict()
    assert len(fam_counts) == 12
    assert all(v == 6 for v in fam_counts.values())
    assert set(c["family"] for c in dev) == set(fam_counts.keys())
    assert not ({c["case_id"] for c in conf} & {c["case_id"] for c in orig})
    assert not ({c["family"] for c in conf} & {c["family"] for c in orig})

    for c in conf + dev:
        pub, hid = c["public"]["details"], c["confirmation"]["details"]
        assert len(pub) == 4 and len(hid) == 6
        assert not ({json.dumps(d["input"]) for d in pub} & {json.dumps(d["input"]) for d in hid})
        assert any(not d["passed"] for d in pub)
        for d in pub + hid:
            ref = bc2.oracle_02c1_v2(c["family"], d["input"])
            if isinstance(ref, list):
                assert d["expected"] == ref
            else:
                assert abs(d["expected"] - ref) <= 1e-12


def test_plan_v2_cardinality_864_and_pilot_288():
    gen = s2.generation_material_v2(s2.GEN_FILE)
    pl = s2.build_plan_v2(gen)
    assert len(pl) == 72 * 4 * 3 == 864
    assert len({r["run_id"] for r in pl}) == 864
    assert sum(1 for r in pl if r["pilot"]) == 72 * 4 == 288
    by_cr = {}
    for r in pl:
        by_cr.setdefault((r["case_id"], r["rep"]), set()).add(r["seed"])
    assert len(by_cr) == 72 * 3 and all(len(v) == 1 for v in by_cr.values())


def test_human_gate_blocks_without_decisions_02c1_or_wrong_sha(monkeypatch, tmp_path):
    monkeypatch.setattr(s2, "AUTH_FILE", tmp_path / "missing.md")
    with pytest.raises(RuntimeError, match="BLOQUEADO"):
        s2.require_human_authorization_v2(frozen_sha="abc123")

    auth = tmp_path / "02C1.md"
    auth.write_text("Autorizo 02-C.1 sem hash correto.", encoding="utf-8")
    monkeypatch.setattr(s2, "AUTH_FILE", auth)
    with pytest.raises(RuntimeError, match="não referencia o SHA-256"):
        s2.require_human_authorization_v2(frozen_sha="deadbeef")


def test_power_v2_marginal_calibration_accuracy():
    for target_p in (0.30, 0.40, 0.55, 0.70):
        for sigma in (0.80, 1.286, 1.65):
            alpha = pw2.solve_marginal_intercept(target_p, sigma)
            recovered = pw2.marginal_prob_from_intercept(alpha, sigma)
            assert abs(recovered - target_p) < 1e-9


def test_mock_smoke_generate_resume_retry_eval_gate_and_analysis_v2(tmp_path):
    dev_gen = s2.DATA / "corpus_02C1_v2_dev_generation.json"
    dev_eval = s2.DATA / "corpus_02C1_v2_dev_evaluation.json"

    # 1. Smoke com mock
    sm = s2.run_smoke_02c1(tmp_path / "smoke", device="cuda", backend_factory=lambda d: MockBackend(d), gen_file=dev_gen)
    assert sm["status"] == "ok" and sm["determinism_same_seed"] is True and sm["calls"] == 2

    # 2. Piloto R0 (12 casos x 4 = 48) com 1 falha transitória recuperada por retry
    camp = tmp_path / "02C1_cuda"
    r_pilot = s2.run_generate_02c1(
        camp,
        device="cuda",
        pilot_only=True,
        gen_file=dev_gen,
        backend_factory=lambda d: MockBackend(d, transient_fail_once=True),
    )
    assert r_pilot["completed_now"] == 48 and r_pilot["retries_used"] == 1 and not r_pilot["failed_runs"]

    # 3. Retomada completa (12 x 4 x 3 = 144): pula as 48 do piloto sem duplicar
    r_full = s2.run_generate_02c1(
        camp,
        device="cuda",
        pilot_only=False,
        gen_file=dev_gen,
        backend_factory=lambda d: MockBackend(d),
    )
    assert r_full["skipped_existing"] == 48 and r_full["completed_now"] == 96

    # 4. Avaliação isolada + gate operacional G01–G08
    ev_res = s2.evaluate_folder_v2(camp, eval_file=dev_eval)
    assert ev_res["evaluated"] == 144
    checks, ok = s2.run_operational_gate_v2(camp, pilot_only=False, gen_file=dev_gen, eval_file=dev_eval)
    assert ok, f"Gate falhou: {checks}"

    # 5. Análise v2 (sem FutureWarning) + proxies determinísticos exploratórios
    with warnings.catch_warnings(record=True) as wlist:
        warnings.simplefilter("always")
        an = rep2.analyze_campaign_v2(camp, boot_b=200)
    assert not [w for w in wlist if issubclass(w.category, FutureWarning)]
    assert an["primary_decision"]["veredito_primario"] == "SUPERIORIDADE_FUNCIONAL_DETECTADA_F2_VS_F0"
    assert an["primary_decision"]["delta_S_funcional"] > 0
    prox = pd.read_csv(camp / "analysis/redundancia_proxies_exploratorios.csv", keep_default_na=False)
    assert set(prox["strategy"]) == {"F0", "F1", "F2", "F3"}
    assert all("proxy_descritivo_exploratorio" in x for x in prox["classe_epistemica"])


def test_gpu_to_cpu_fallback_preserves_partial_and_isolates_profile(tmp_path):
    dev_gen = s2.DATA / "corpus_02C1_v2_dev_generation.json"

    def factory(device: str):
        if device == "cuda":
            return MockBackend("cuda", fail_after=3)
        return MockBackend("cpu")

    res = s2.execute_with_fallback(tmp_path, device="auto", pilot_only=True, gen_file=dev_gen, backend_factory=factory)
    assert res["fallback_triggered"] is True
    assert res["active_profile"] == "cpu"
    assert (tmp_path / "02C1_cuda" / "FALLBACK_EVENT.json").exists()
    assert res["fallback_event"]["partial_cuda_records"] == 3
    assert res["smoke_cpu"]["status"] == "ok"
    assert res["result"]["completed_now"] == 48
    # Perfil CPU puro, sem mistura com CUDA
    cpu_profiles = {s2.jload(p)["device"] for p in (tmp_path / "02C1_cpu" / "raw").glob("*.json")}
    assert cpu_profiles == {"cpu"}


def test_real_backend_factory_signature_matches_engine():
    import inspect
    from engine import Backend
    sig = inspect.signature(Backend.__init__)
    assert "device" in sig.parameters and "local_only" in sig.parameters
    src = inspect.getsource(s2._real_backend_factory)
    assert "local_only=True" in src and "offline=" not in src
