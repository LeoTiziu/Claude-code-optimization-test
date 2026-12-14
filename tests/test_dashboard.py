import ast
from pathlib import Path

from dashboard import data

ROOT = Path(__file__).resolve().parents[1]


def _run(phase, kind="real", status="completed"):
    return {"phase": phase, "data_kind": kind, "status": status}


def test_states_without_data_are_pending():
    assert all(data.page_state(p, []) == "Dados pendentes" for p in data.PAGES if p != "Experimental Design")
    assert data.page_state("Experimental Design", []) == "Análise exploratória"


def test_simulated_never_counts_as_real():
    assert data.page_state("Token Analysis", [_run("local_fixture", "simulated")]) == "Dados pendentes"


def test_pilot_is_exploratory_and_incomplete_is_flagged():
    assert data.page_state("Token Analysis", [_run("pilot")]) == "Análise exploratória"
    assert data.page_state("Token Analysis", [_run("pilot", status="partial")]) == "Experimento incompleto"
    assert data.page_state("RSM", [_run("pilot")]) == "Dados pendentes"
    assert data.page_state("Generalization", [_run("static_validation")]) == "Resultado inconclusivo"


def test_loaders_and_app_parse():
    assert data.load_runs() == [] or all(r["data_kind"] == "real" for r in data.load_runs())
    d = data.design()
    assert "diagnostics" in d and len(d["matrix"]) == 64 and len(d["pilot"]) == 8
    assert len(data.validation()) == 8
    ast.parse((ROOT / "dashboard" / "app.py").read_text(encoding="utf-8"))


def test_app_renders_every_page_without_exception():
    from streamlit.testing.v1 import AppTest
    for page in data.PAGES:
        at = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=60)
        at.run()
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, (page, at.exception)
        assert any("Estado:" in i.value for i in at.info)