"""Confere cada trecho das fichas de leitura contra o texto da página indicada do PDF (reabertura da página).

Normaliza só espaços e hifenização de quebra de linha. Gera research/literature/fichas.md com o status
VERIFICADO / NAO_ENCONTRADO por afirmação. Código 1 se algum trecho não for encontrado; 2 se faltar PDF.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIT = ROOT / "research" / "literature"


def norm(s: str) -> str:
    s = s.replace("­", "")
    s = re.sub(r"(\w)-\s+(\w)", r"\1\2", s)      # hifenização de fim de linha
    return re.sub(r"\s+", " ", s).strip().lower()


def main() -> int:
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    data = json.loads((LIT / "fichas.json").read_text(encoding="utf-8"))
    md = ["# Fichas de leitura (geradas de fichas.json; trechos conferidos na página do PDF)", "",
          "Status: VERIFICADO = trecho literal encontrado na página indicada. 'Relação' é interpretação deste projeto.", ""]
    bad = missing = 0
    for f in data["fichas"]:
        pdf = LIT / "pdfs" / f["pdf"]
        md += [f"## {f['key']}", "", f"**Objetivo:** {f['objetivo']}", ""]
        if not pdf.exists():
            missing += 1
            md += [f"PDF ausente ({f['pdf']}): trechos não conferidos.", ""]
            continue
        doc = pymupdf.open(str(pdf))
        for c in f["claims"]:
            page = norm(doc[c["page"] - 1].get_text())
            ok = norm(c["quote"]) in page or norm(c["quote"]).replace(" ", "") in page.replace(" ", "")
            c["status"] = "VERIFICADO" if ok else "NAO_ENCONTRADO"
            bad += not ok
            md.append(f"- {c['claim']} — p. {c['page']}: \"{c['quote']}\" **[{c['status']}]**")
        md += ["", f"**Relação com o MORSM-AI:** {f['relacao']}", ""]
    (LIT / "fichas.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    (LIT / "fichas_status.json").write_text(json.dumps({f["key"]: [c.get("status") for c in f["claims"]] for f in data["fichas"]}, indent=1),
                                            encoding="utf-8", newline="\n")
    print(f"fichas: {len(data['fichas'])}; trechos não encontrados: {bad}; PDFs ausentes: {missing}")
    return 2 if missing else (1 if bad else 0)


if __name__ == "__main__":
    sys.exit(main())
