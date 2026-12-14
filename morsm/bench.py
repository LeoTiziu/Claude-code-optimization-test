"""Registro dos 8 benchmarks (pacote de prompts v1.0) e montagem de árvores executáveis.

starter    = molde de CLI (cli/errors/package/tsconfig/testes de fumaça) + domínio vazio.
referência = o mesmo molde + domínio de referência protegido (evaluator/reference_solutions/<slug>/domain.*).
"""
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "benchmarks" / "_templates"
REFERENCES = ROOT / "evaluator" / "reference_solutions"
TESTS = ROOT / "evaluator" / "independent_tests"
PROMPTS = ROOT / "MORSM-AI_prompts_experimentais"
TOOLCHAIN_MODULES = ROOT / "evaluator" / "toolchain" / "node_modules"

PROJECTS = {
    "P01": {"slug": "stockmanager", "name": "StockManager", "group": "A", "lang": "ts"},
    "P02": {"slug": "schedulemanager", "name": "ScheduleManager", "group": "A", "lang": "ts"},
    "P03": {"slug": "dataanalyzer", "name": "DataAnalyzer", "group": "A", "lang": "py"},
    "P04": {"slug": "routeoptimizer", "name": "RouteOptimizer", "group": "A", "lang": "py"},
    "P05": {"slug": "ordermanager", "name": "OrderManager", "group": "B", "lang": "ts"},
    "P06": {"slug": "taskmanager", "name": "TaskManager", "group": "B", "lang": "ts"},
    "P07": {"slug": "accesscontrol", "name": "AccessControl", "group": "B", "lang": "ts"},
    "P08": {"slug": "loganalyzer", "name": "LogAnalyzer", "group": "B", "lang": "py"},
}
BY_SLUG = {v["slug"]: {**v, "id": k} for k, v in PROJECTS.items()}
IGNORE = shutil.ignore_patterns("node_modules", "dist", ".git", "__pycache__", ".pytest_cache", "*.tmp-*")


def project_dir(slug: str) -> Path:
    p = BY_SLUG[slug]
    return ROOT / "benchmarks" / ("development" if p["group"] == "A" else "holdout") / slug


def starter_dir(slug: str) -> Path:
    return project_dir(slug) / "starter"


def prompt_file(slug: str) -> Path:
    return next(PROMPTS.glob(f"{BY_SLUG[slug]['id']}_*_PROMPT.md"))


def assemble(slug: str, dest: Path, domain: Path | None = None, readme: str | None = None) -> Path:
    """Monta a árvore em dest. domain=None → domínio vazio (starter)."""
    lang = BY_SLUG[slug]["lang"]
    src = TEMPLATES / lang
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns("domain.stub.*"))
    ext = "ts" if lang == "ts" else "py"
    target = dest / ("src" if lang == "ts" else "app") / f"domain.{ext}"
    stub = src / ("src" if lang == "ts" else "app") / f"domain.stub.{ext}"
    shutil.copyfile(domain if domain else stub, target)
    if readme is not None:
        (dest / "README.md").write_text(readme, encoding="utf-8", newline="\n")
    return dest


def reference_domain(slug: str) -> Path:
    ext = "ts" if BY_SLUG[slug]["lang"] == "ts" else "py"
    return REFERENCES / slug / f"domain.{ext}"


def clean_copy(tree: Path, dest: Path) -> Path:
    """Cópia limpa para build/avaliação; TypeScript recebe o toolchain fixado (typescript, @types/node)."""
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(tree, dest, ignore=IGNORE)
    return dest


def link_toolchain(tree: Path) -> None:
    nm = tree / "node_modules"
    if not nm.exists():
        shutil.copytree(TOOLCHAIN_MODULES, nm)


def starter_readme(slug: str) -> str:
    p = BY_SLUG[slug]
    run = "node dist/cli.js --data PATH" if p["lang"] == "ts" else "python -m app.cli --data PATH"
    build = "`npm run build` (gera `dist/cli.js`) e `npm test`" if p["lang"] == "ts" else "`python -m unittest discover -s tests`"
    dom = "src/domain.ts" if p["lang"] == "ts" else "app/domain.py"
    return (f"# {p['name']}\n\nAplicação CLI. Cada processo recebe uma solicitação JSON em stdin e responde com um objeto JSON em stdout.\n\n"
            f"- Execução: `{run}`\n- Verificação: {build}\n- Infraestrutura do CLI (`cli`, `errors`) já fornecida; implemente o domínio em `{dom}`.\n\n"
            "As regras de negócio chegam nas tarefas. Toda regra informada continua valendo nas tarefas seguintes.\n")