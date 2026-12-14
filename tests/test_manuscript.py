import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_manuscript_skeleton_has_no_invented_results_or_references():
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_manuscript.py")], check=True, capture_output=True)
    v = json.loads((ROOT / "reports" / "validation" / "benchmark_validation.json").read_text(encoding="utf-8"))
    for d in ("english", "portuguese"):
        main = (ROOT / "manuscript" / d / "main.tex").read_text(encoding="utf-8")
        gen = (ROOT / "manuscript" / d / "generated_methods.tex").read_text(encoding="utf-8")
        assert main.count("\\section{") == 27
        assert "\\cite" not in main and "\\cite" not in gen          # nenhuma referência inventada
        assert str(sum(x["n_acceptance"] for x in v.values())) in gen  # números vêm das fontes
        # o abstract e as seções de resultados não têm números: só marcação de pendência
        abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", main, re.S).group(1)
        assert "\\pending" in abstract and not re.search(r"\d+(\.\d+)?\s*%", abstract)
    bib = (ROOT / "manuscript" / "bibliography" / "references.bib").read_text(encoding="utf-8")
    assert "@" not in bib
