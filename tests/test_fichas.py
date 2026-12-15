import csv
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LIT = ROOT / "research" / "literature"


def test_fichas_reference_only_verified_ledger_entries():
    fichas = json.loads((LIT / "fichas.json").read_text(encoding="utf-8"))["fichas"]
    ledger = {r["key"]: r for r in csv.DictReader(open(LIT / "references_ledger.csv", encoding="utf-8"))}
    for f in fichas:
        assert ledger[f["key"]]["verified"] == "true"
        assert f["claims"] and all(c["quote"] and c["page"] >= 1 for c in f["claims"])


def test_fichas_quotes_found_on_cited_pages():
    if importlib.util.find_spec("pymupdf") is None and importlib.util.find_spec("fitz") is None:
        pytest.skip("pymupdf indisponível neste ambiente")
    if not any((LIT / "pdfs").glob("*.pdf")):
        pytest.skip("PDFs não versionados (licenças); rode após baixar")
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verify_fichas.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr