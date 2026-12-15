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

@pytest.mark.parametrize("doc", ["research_gap.md", "literature_review.md", "research_gap_en.md", "literature_review_en.md"])
def test_research_gap_cites_only_read_sources_and_claims_no_novelty(doc):
    import re
    gap = (LIT / doc).read_text(encoding="utf-8")
    fichas = {f["key"]: f for f in json.loads((LIT / "fichas.json").read_text(encoding="utf-8"))["fichas"]}
    cited = set(re.findall(r"\[([a-z0-9]+)\]", gap))
    assert cited and cited <= set(fichas)
    for key, pages in re.findall(r"\[([a-z0-9]+)\][^\[]*?\(p\. (\d+)\)", gap):
        assert int(pages) in {c["page"] for c in fichas[key]["claims"]}, (key, pages)
    low = gap.lower()
    for w in ("inédit", "pela primeira vez", "novel", "first to", "nunca foi"):
        assert w not in low.replace("não afirma ineditismo", "").replace("afirmar ineditismo", "").replace("afirma ineditismo", "").replace("claims novelty", "").replace("claim novelty", ""), w

def test_ledger_and_search_log_are_well_formed_csv():
    for name in ("references_ledger.csv", "search_log.csv"):
        rows = list(csv.reader(open(LIT / name, encoding="utf-8")))
        assert rows and all(len(r) == len(rows[0]) for r in rows if r), name

def test_bib_contains_only_read_or_classic_verified_sources():
    import re
    ledger = {r["key"]: r for r in csv.DictReader(open(LIT / "references_ledger.csv", encoding="utf-8"))}
    keys = re.findall(r"@\w+\{([^,]+),", (ROOT / "manuscript" / "bibliography" / "references.bib").read_text(encoding="utf-8"))
    assert len(keys) == len(set(keys))
    assert all(ledger[k]["verified"] == "true" for k in keys)