"""Extrai, dos 8 prompts do pacote, o contrato público e o workload padronizado de cada benchmark.

Saídas em benchmarks/<grupo>/<slug>/:
  contract_public.md  seções 2 e 3 do prompt (texto literal) + esclarecimentos congelados (_src/clarifications.py)
  tasks.json          T01–T10: solicitação canônica, critério de aceitação (só coordenador) e a linha F do contrato
Os prompts completos ficam protegidos; o agente avaliado nunca os recebe (regra da seção 1 de cada prompt).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks" / "_src"))

from morsm import bench  # noqa: E402
import clarifications  # noqa: E402


def section(text: str, n: int) -> str:
    m = re.search(rf"^## {n}\.[^\n]*\n(.*?)(?=^## {n + 1}\.|\Z)", text, re.S | re.M)
    return m.group(0).rstrip() + "\n"


def main() -> int:
    for slug, p in bench.BY_SLUG.items():
        text = bench.prompt_file(slug).read_text(encoding="utf-8")
        s2, s3, s4 = section(text, 2), section(text, 3), section(text, 4)
        frows = {m.group(1): m.group(0) for m in re.finditer(r"^\| (F\d\d) \|.*\|$", s3, re.M)}
        tasks = []
        for m in re.finditer(r"^\| (T\d\d) \| (.*?) \| (.*?) \|$", s4, re.M):
            tid, req, acc = m.groups()
            f = re.search(r"\bF\d\d\b", req)
            tasks.append({"id": tid, "request": req, "acceptance": acc, "requirement": f.group(0) if f else None,
                          "contract_row": frows.get(f.group(0)) if f else None})
        if len(tasks) != 10 or len(frows) != 8:
            raise SystemExit(f"{slug}: extração inesperada ({len(tasks)} tarefas, {len(frows)} requisitos)")
        out = bench.project_dir(slug)
        out.mkdir(parents=True, exist_ok=True)
        contract = (f"# {p['name']} — contrato público\n\n{s2}\n{s3}\n## Esclarecimentos congelados\n\n"
                    f"{clarifications.COMMON}{clarifications.TEXT[slug]}")
        (out / "contract_public.md").write_text(contract, encoding="utf-8", newline="\n")
        (out / "tasks.json").write_text(json.dumps({"project_id": p["id"], "slug": slug, "source": bench.prompt_file(slug).name,
                                                    "tasks": tasks}, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
        print(f"{p['id']} {slug:16s} contrato={len(contract):5d} chars  tarefas={len(tasks)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
