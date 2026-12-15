"""Gera os entregáveis da seção 44 a partir do ledger e das fichas (nada é digitado à mão aqui).

Saídas em research/literature/: literature_database.xlsx (ledger + ficha + status dos trechos),
literature_clusters.csv (agrupamento temático definido abaixo, explícito e revisável) e atualiza o ledger
(content_read) e a .bib com as fontes lidas e verificadas que ainda não estiverem nela.
"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIT = ROOT / "research" / "literature"

CLUSTERS = {
    "Fundamentos de RSM, DOE e otimização multiobjetivo": ["box1951", "vining1990", "myers1997", "derringer1980", "deb2002", "nist_handbook",
                                                         "myers_rsm_book", "montgomery_dae"],
    "Eficiência e custo de agentes de programação": ["li2026tokeneconomizer", "lulla2026agentsmd", "zhao2026pairing", "li2026morewithless"],
    "Compactação e gestão de contexto": ["lindenbauer2025complexity", "tirmazi2026compaction", "chen2026compactbench", "dixit2026focus"],
    "Compressão e otimização de prompts": ["jiang2023llmlingua", "pan2024llmlingua2", "zehle2025capo"],
    "DOE e RSM aplicados a LLMs": ["mao2026mixture", "ying2026orderofaddition", "vazquez2025factorial"],
    "Benchmarks de agentes de programação": ["jimenez2023swebench", "zhang2025swebenchlive", "zhu2026swecontext"],
    "Método em estudos empíricos com LLMs e custo de avaliação": ["baltes2025guidelines", "wagner2024guidelines", "asgari2026morewithless"],
}


def main() -> int:
    import openpyxl
    rows = list(csv.DictReader(open(LIT / "references_ledger.csv", encoding="utf-8")))
    head = list(rows[0].keys())
    fichas = {f["key"]: f for f in json.loads((LIT / "fichas.json").read_text(encoding="utf-8"))["fichas"]}
    status = json.loads((LIT / "fichas_status.json").read_text(encoding="utf-8")) if (LIT / "fichas_status.json").exists() else {}
    keys = {r["key"] for r in rows}
    clustered = [k for ks in CLUSTERS.values() for k in ks]
    missing = keys - set(clustered)
    unknown = set(clustered) - keys
    if missing or unknown:
        print(f"ERRO: fontes sem cluster {sorted(missing)}; chaves de cluster fora do ledger {sorted(unknown)}")
        return 1
    for r in rows:
        if r["key"] in fichas:
            r["content_read"] = "true (ficha; trechos)"
    w = io.StringIO()
    c = csv.DictWriter(w, fieldnames=head, lineterminator="\n")
    c.writeheader()
    c.writerows(rows)
    (LIT / "references_ledger.csv").write_text(w.getvalue(), encoding="utf-8", newline="")
    cluster_of = {k: name for name, ks in CLUSTERS.items() for k in ks}
    with open(LIT / "literature_clusters.csv", "w", encoding="utf-8", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["cluster", "key", "verified", "has_ficha", "year", "title"])
        for name, ks in CLUSTERS.items():
            for k in ks:
                r = next(x for x in rows if x["key"] == k)
                cw.writerow([name, k, r["verified"], k in fichas, r["year"], r["title"]])
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "ledger"
    ws.append(head + ["cluster", "objetivo", "relacao_com_MORSM", "trechos_conferidos"])
    for r in rows:
        f = fichas.get(r["key"], {})
        ws.append([r[h] for h in head] + [cluster_of[r["key"]], f.get("objetivo", ""), f.get("relacao", ""),
                                          f"{sum(s == 'VERIFICADO' for s in status.get(r['key'], []))}/{len(status.get(r['key'], []))}"])
    ws2 = wb.create_sheet("trechos")
    ws2.append(["key", "page", "claim", "quote", "status"])
    for k, f in fichas.items():
        for i, cl in enumerate(f["claims"]):
            ws2.append([k, cl["page"], cl["claim"], cl["quote"], (status.get(k) or [None] * 99)[i]])
    wb.save(LIT / "literature_database.xlsx")
    print(f"ledger {len(rows)}; fichas {len(fichas)}; clusters {len(CLUSTERS)}; xlsx e clusters gerados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
