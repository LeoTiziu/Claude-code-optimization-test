"""Tabelas e figuras que não dependem de dados experimentais (derivadas de config, validação e delineamento).

Tabelas: reports/tables/<nome>.{csv,md,tex,xlsx} + <nome>.meta.json (hash dos insumos e script gerador).
Figuras F01–F04: reports/figures/<nome>.{pdf,svg,png(300 dpi)}; sem título embutido (a legenda fica no manuscrito).
Nada aqui usa resultado de ensaio.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import yaml  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from morsm import bench  # noqa: E402

TAB, FIG = ROOT / "reports" / "tables", ROOT / "reports" / "figures"
OKABE = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#000000"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})


def sha(paths) -> str:
    h = hashlib.sha256()
    for p in paths:
        h.update(Path(p).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


def tex_escape(s) -> str:
    return str(s).replace("\\", "\\textbackslash{}").replace("_", "\\_").replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")


def write_table(name: str, header: list[str], rows: list[list], inputs: list[Path]) -> None:
    import openpyxl
    TAB.mkdir(parents=True, exist_ok=True)
    meta = {"table": name, "generator": "scripts/make_static_artifacts.py", "inputs_sha256_prefix": sha(inputs),
            "inputs": [str(p.relative_to(ROOT)) for p in inputs], "data_kind": "design/config (sem resultados experimentais)"}
    with open(TAB / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(header)
    for r in rows:
        ws.append(r)
    wb.save(TAB / f"{name}.xlsx")
    md = [f"<!-- {json.dumps(meta, ensure_ascii=False)} -->", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    md += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    (TAB / f"{name}.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    tex = [f"% {json.dumps(meta, ensure_ascii=False)}", "\\begin{tabular}{" + "l" * len(header) + "}", "\\toprule",
           " & ".join(f"\\textbf{{{tex_escape(h)}}}" for h in header) + " \\\\", "\\midrule"]
    tex += [" & ".join(tex_escape(c) for c in r) + " \\\\" for r in rows] + ["\\bottomrule", "\\end{tabular}"]
    (TAB / f"{name}.tex").write_text("\n".join(tex) + "\n", encoding="utf-8", newline="\n")
    (TAB / f"{name}.meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")


def tables() -> None:
    val = ROOT / "reports" / "validation" / "benchmark_validation.json"
    v = json.loads(val.read_text(encoding="utf-8"))
    rows = []
    for pid, p in sorted(bench.PROJECTS.items()):
        r = v[p["slug"]]
        rows.append([pid, p["name"], p["group"], "TypeScript" if p["lang"] == "ts" else "Python", 8, r["n_acceptance"], r["critical_total"], 8, 10, len(r["mutants"])])
    write_table("T01_benchmarks", ["ID", "Project", "Group", "Language", "Requirements", "Acceptance cases", "Critical cases", "Retention checks", "Tasks", "Mutants detected"], rows, [val])
    f = ROOT / "config" / "factors.yaml"
    fy = yaml.safe_load(f.read_text(encoding="utf-8"))
    rows = [[k, x["name"], x["levels"]["low"], x["levels"]["center"], x["levels"]["high"], x["controllability"], x["unit"]] for k, x in fy["quantitative"].items()]
    rows += [[k, x["name"], ", ".join(x["levels"]), "", "", x["controllability"], ""] for k, x in fy["categorical"].items()]
    write_table("T02_controllable_factors", ["Code", "Factor", "Low / levels", "Center", "High", "Controllability", "Unit"], rows, [f])
    n = ROOT / "config" / "noise.yaml"
    ny = yaml.safe_load(n.read_text(encoding="utf-8"))
    rows = [[k, x["name"], x["levels"]["-1"], x["levels"]["0"], x["levels"]["+1"], x["unit"], x["mechanism"]] for k, x in ny["campaign"].items()]
    write_table("T03_noise_factors", ["Code", "Factor", "-1", "0", "+1", "Unit", "Mechanism"], rows, [n])
    c = ROOT / "experiment" / "design" / "cad_phase2.csv"
    if c.exists():
        rd = list(csv.DictReader(open(c, encoding="utf-8")))
        cols = ["run_order", "block_project", "x1_natural", "x2_natural", "z1_natural", "z2_natural", "c_natural", "replicate_of"]
        write_table("T04_cad_matrix", cols, [[r[k] for k in cols] for r in rd], [c])


def _save(fig, name: str) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    for ext, kw in (("pdf", {}), ("svg", {}), ("png", {"dpi": 300})):
        fig.savefig(FIG / f"{name}.{ext}", bbox_inches="tight", **kw)
    plt.close(fig)


def _box(ax, x, y, w, h, text, color, fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03", fc=color, ec="#333333", lw=0.8, alpha=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, wrap=True)


def f01_architecture() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 2)
    ax.axis("off")
    boxes = [("A. Research\nLaboratory", 0.05, 1.15, "#56B4E9"), ("B. Mathematical\nEngine", 1.05, 1.15, "#009E73"), ("C. MORSM-AI\nStatic", 2.05, 1.15, "#0072B2"),
             ("D. MORSM-AI\nAdaptive", 0.05, 0.1, "#E69F00"), ("E. Agent\nIntegration", 1.05, 0.1, "#CC79A7"), ("F. Scientific\nReporting", 2.05, 0.1, "#D55E00")]
    for t, x, y, c in boxes:
        _box(ax, x, y, 0.9, 0.7, t, c, 9)
    for (x0, y0, x1, y1) in [(0.95, 1.5, 1.05, 1.5), (1.95, 1.5, 2.05, 1.5), (2.5, 1.15, 0.5, 0.8), (1.5, 1.15, 1.5, 0.8), (1.95, 0.45, 2.05, 0.45)]:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=1))
    _save(fig, "F01_architecture")


def f02_flow() -> None:
    steps = ["Environment\ninspection", "Benchmarks\n+ frozen tests", "Pilot\n(8 runs)", "Combined-array\nmodeling (64)", "Robust RSM\n+ convexity", "Multi-objective\noptimization",
             "FREEZE\nStatic", "External\nvalidation (96)", "Adaptive\n(48)", "Skill +\nmiddleware"]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 2)
    ax.axis("off")
    pos = [(0.05 + (i % 5) * 0.98, 1.1 if i < 5 else 0.15) for i in range(10)]
    for i, (s, (x, y)) in enumerate(zip(steps, pos)):
        _box(ax, x, y, 0.82, 0.65, s, OKABE[5] if i < 6 else OKABE[2], 7.5)
        if i < 9:
            nx, ny = pos[i + 1]
            if i == 4:  # retorno de linha: conector em cotovelo (desce, volta à esquerda, desce)
                mid = (y + ny + 0.65) / 2
                ax.plot([x + 0.41, x + 0.41, nx + 0.41], [y, mid, mid], color="black", lw=1)
                ax.annotate("", xy=(nx + 0.41, ny + 0.65), xytext=(nx + 0.41, mid), arrowprops=dict(arrowstyle="->", lw=1))
            else:
                ax.annotate("", xy=(nx, ny + 0.325), xytext=(x + 0.82, y + 0.325), arrowprops=dict(arrowstyle="->", lw=1))
    _save(fig, "F02_methodology_flow")


def f03_benchmarks() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.set_xlim(0, 4.3)
    ax.set_ylim(0, 2.2)
    ax.axis("off")
    for i, (pid, p) in enumerate(sorted(bench.PROJECTS.items())):
        row, col = (0 if p["group"] == "A" else 1), i % 4
        _box(ax, 0.1 + col * 1.05, 1.25 - row * 1.15, 0.95, 0.8, f"{pid}\n{p['name']}\n{'TS' if p['lang'] == 'ts' else 'Python'}", OKABE[0] if p["group"] == "A" else OKABE[3], 7.5)
    ax.text(4.25, 1.65, "Group A\nmodeling", ha="right", va="center", fontsize=8)
    ax.text(4.25, 0.5, "Group B\nexternal\nvalidation", ha="right", va="center", fontsize=8)
    _save(fig, "F03_benchmark_structure")


def f04_design() -> None:
    c = ROOT / "experiment" / "design" / "cad_phase2.csv"
    if not c.exists():
        return
    import numpy as np
    rd = list(csv.DictReader(open(c, encoding="utf-8")))
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3))
    rng = np.random.default_rng(1)
    projs = sorted({r["block_project"] for r in rd})
    for ax, (a, b, la, lb) in zip(axes, [("x1_coded", "x2_coded", "X1 (coded)", "X2 (coded)"), ("z1_coded", "z2_coded", "Z1 (coded)", "Z2 (coded)")]):
        for k, p in enumerate(projs):
            pts = [(float(r[a]), float(r[b])) for r in rd if r["block_project"] == p]
            ax.scatter([x + rng.normal(0, 0.04) for x, _ in pts], [y + rng.normal(0, 0.04) for _, y in pts], s=14, color=OKABE[k], label=p, alpha=0.85)
        ax.set_xlabel(la)
        ax.set_ylabel(lb)
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
    axes[0].legend(fontsize=6, frameon=False, loc="lower right")
    _save(fig, "F04_combined_design")


if __name__ == "__main__":
    tables()
    for f in (f01_architecture, f02_flow, f03_benchmarks, f04_design):
        f()
    print("tabelas:", sorted(p.stem for p in TAB.glob("*.csv")))
    print("figuras:", sorted(p.stem for p in FIG.glob("*.png")))
