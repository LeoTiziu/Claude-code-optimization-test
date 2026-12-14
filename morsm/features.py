"""Características W observáveis ANTES da execução (seção 11).

Só usa o estado inicial do projeto e a descrição da tarefa. Medidas
aproximadas são rotuladas como tal (W3 é contagem de pontos de decisão, não
uma ferramenta de complexidade ciclomática certificada).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

EXT_LANG = {".ts": "typescript", ".py": "python", ".js": "javascript"}
DECISION = {
    "typescript": re.compile(r"\b(if|for|while|case|catch)\b|\?\?|&&|\|\||\?(?!\.)"),
    "python": re.compile(r"\b(if|elif|for|while|except|and|or|case)\b"),
}
SKIP = {"node_modules", ".git", "__pycache__", ".venv", "dist", "build"}


def _source_files(root: Path) -> list[Path]:
    return [p for p in root.rglob("*") if p.is_file() and p.suffix in EXT_LANG and not (set(p.parts) & SKIP)]


def project_features(root: Path) -> dict:
    root = Path(root)
    files = _source_files(root)
    langs = {}
    loc = 0
    decisions = 0
    test_files = 0
    imports = set()
    for f in files:
        lang = EXT_LANG[f.suffix]
        langs[lang] = langs.get(lang, 0) + 1
        text = f.read_text(encoding="utf-8", errors="replace")
        lines = [l for l in text.splitlines() if l.strip() and not l.strip().startswith(("#", "//"))]
        loc += len(lines)
        if lang in DECISION:
            decisions += len(DECISION[lang].findall(text))
        if re.search(r"(^test_|\.test\.|_test\.)", f.name):
            test_files += 1
        imports |= set(re.findall(r"^\s*(?:from|import)\s+([A-Za-z_][\w.]*)", text, re.M))
        imports |= set(re.findall(r"from\s+['\"]([^'\"./][^'\"]*)['\"]", text))
    deps = 0
    pkg = root / "package.json"
    if pkg.exists():
        d = json.loads(pkg.read_text(encoding="utf-8"))
        deps = len(d.get("dependencies", {}))
    language = max(langs, key=langs.get) if langs else "unknown"
    return {
        "W1_loc": loc,
        "W2_files": len(files),
        "W3_decision_points_approx": decisions,
        "W4_runtime_dependencies": deps,
        "W7_language": language,
        "W9_has_initial_tests": test_files > 0,
        "W10_internal_imports": len({i for i in imports if not i.startswith(("node:", "typing", "__future__"))}),
        "provenance": "estado inicial, antes da execução",
    }


def task_features(task: dict) -> dict:
    """W5 (requisitos), W6 (tipo), W11 (criticidade) a partir da definição da tarefa."""
    return {"W5_requirements": len(task.get("requirements", [])), "W6_task_kind": task.get("kind"),
            "W11_critical": bool(task.get("critical")), "prompt_chars": len(task.get("prompt", ""))}
