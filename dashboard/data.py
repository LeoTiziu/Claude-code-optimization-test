"""Carga de dados do dashboard (sem streamlit; testável). Nunca mistura simulado com real."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PAGES = ["Overview", "Experimental Design", "Token Analysis", "Noise Analysis", "Context Compaction", "RSM",
         "Robust RSM", "Multi-Objective Optimization", "Generalization", "Static versus Adaptive", "Scientific Report"]
STATES = ["Dados pendentes", "Experimento incompleto", "Análise exploratória", "Resultado confirmado", "Resultado inconclusivo"]
# fases de dado exigidas por página (sem elas: "Dados pendentes")
NEEDS = {"Overview": {"pilot", "modeling"}, "Experimental Design": set(), "Token Analysis": {"pilot", "modeling"},
         "Noise Analysis": {"modeling"}, "Context Compaction": {"pilot", "modeling"}, "RSM": {"modeling"}, "Robust RSM": {"modeling"},
         "Multi-Objective Optimization": {"modeling"}, "Generalization": {"static_validation"},
         "Static versus Adaptive": {"adaptive_validation"}, "Scientific Report": {"modeling"}}


def load_runs(root: Path = ROOT / "results", include_simulated: bool = False) -> list[dict]:
    runs = []
    for p in sorted(root.glob("*/*/*/result.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        if r["data_kind"] == "simulated" and not include_simulated:
            continue
        runs.append(r)
    return runs


def flat(runs: list[dict]) -> list[dict]:
    from morsm import results
    return [results.flat_row(r) for r in runs]


def page_state(page: str, runs: list[dict]) -> str:
    """Estado declarado de cada página. 'Resultado confirmado' só existe após validação externa congelada."""
    if page == "Experimental Design":
        return "Análise exploratória"   # delineamento planejado, sem resultados
    real = [r for r in runs if r["data_kind"] == "real"]
    phases = {r["phase"] for r in real}
    if not real or not (NEEDS[page] & phases):
        return "Dados pendentes"
    if any(r["status"] != "completed" for r in real if r["phase"] in NEEDS[page]):
        return "Experimento incompleto"
    if page in ("Generalization", "Static versus Adaptive") and phases & {"static_validation", "adaptive_validation"}:
        return "Resultado inconclusivo"   # só vira confirmado com critérios congelados avaliados no relatório final
    return "Análise exploratória"


def design() -> dict:
    d = ROOT / "experiment" / "design"
    out = {}
    if (d / "cad_phase2_diagnostics.json").exists():
        out["diagnostics"] = json.loads((d / "cad_phase2_diagnostics.json").read_text(encoding="utf-8"))
    if (d / "cad_phase2.csv").exists():
        out["matrix"] = list(csv.DictReader(open(d / "cad_phase2.csv", encoding="utf-8")))
    if (d / "pilot_plan.json").exists():
        out["pilot"] = json.loads((d / "pilot_plan.json").read_text(encoding="utf-8"))["trials"]
    return out


def validation() -> dict:
    p = ROOT / "reports" / "validation" / "benchmark_validation.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
