"""FASE 01 - inspeção reproduzível do ambiente.

Gera reports/environment/environment_report.json. Só registra o que o comando
devolve; o que não roda fica como "unavailable" com a mensagem de erro.
Não lê nem grava credenciais: de `claude auth status` guarda apenas
authMethod e subscriptionType.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "environment" / "environment_report.json"


def run(cmd: list[str], timeout: int = 60, limit: int | None = 4000) -> dict:
    exe = shutil.which(cmd[0])
    if exe is None:
        return {"status": "unavailable", "error": f"{cmd[0]} not on PATH"}
    try:
        p = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True,
                           timeout=timeout, encoding="utf-8", errors="replace")
    except Exception as exc:  # noqa: BLE001 - registrar qualquer falha
        return {"status": "error", "error": repr(exc)}
    return {"status": "ok" if p.returncode == 0 else "error",
            "returncode": p.returncode,
            "stdout": p.stdout.strip()[:limit],
            "stderr": p.stderr.strip()[:1000]}


def claude_flags(help_text: str) -> list[str]:
    return sorted(set(re.findall(r"(--[a-z][a-z0-9-]+)", help_text)))


def main() -> None:
    py_mods = ["numpy", "scipy", "pandas", "statsmodels", "matplotlib", "sklearn",
               "pymoo", "yaml", "openpyxl", "docx", "pytest", "jsonschema",
               "plotly", "streamlit", "pyarrow"]
    mods = {}
    for m in py_mods:
        if importlib.util.find_spec(m) is None:
            mods[m] = None
        else:
            try:
                from importlib.metadata import version
                name = {"sklearn": "scikit-learn", "yaml": "PyYAML", "docx": "python-docx"}.get(m, m)
                mods[m] = version(name)
            except Exception:  # noqa: BLE001
                mods[m] = "installed"

    help_out = run(["claude", "--help"], limit=None)
    auth = run(["claude", "auth", "status"])
    auth_summary = {}
    if auth.get("status") == "ok":
        try:
            a = json.loads(auth["stdout"])
            auth_summary = {k: a.get(k) for k in ("loggedIn", "authMethod", "subscriptionType")}
        except json.JSONDecodeError:
            auth_summary = {"parse": "failed"}

    flags = claude_flags(help_out.get("stdout", ""))
    relevant = ["--print", "--output-format", "--max-turns", "--max-budget-usd", "--effort",
                "--model", "--autocompact", "--resume", "--session-id", "--no-session-persistence",
                "--settings", "--allowed-tools", "--disallowed-tools", "--append-system-prompt",
                "--system-prompt", "--bare", "--strict-mcp-config", "--json-schema",
                "--permission-mode", "--add-dir", "--fallback-model"]

    report = {
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "generator": "scripts/inspect_env.py",
        "os": {"system": platform.system(), "release": platform.release(),
               "version": platform.version(), "machine": platform.machine()},
        "python": {"version": sys.version.split()[0], "executable": sys.executable,
                   "venv": sys.prefix != sys.base_prefix, "packages": mods},
        "node": run(["node", "--version"]),
        "npm": run(["npm", "--version"]),
        "typescript_global": run(["tsc", "--version"]),
        "git": run(["git", "--version"]),
        "docker_client": run(["docker", "--version"]),
        "docker_daemon": run(["docker", "version", "--format", "{{.Server.Version}}"]),
        "wsl": {"on_path": shutil.which("wsl") is not None},
        "codex": run(["codex", "--version"]),
        "gemini": run(["gemini", "--version"]),
        "pdflatex": run(["pdflatex", "--version"]),
        "pandoc": run(["pandoc", "--version"]),
        "claude_code": {
            "version": run(["claude", "--version"]),
            "auth": auth_summary,
            "relevant_flags_present": {f: (f in flags) for f in relevant},
            "all_flags": flags,
            "help_text_chars": len(help_out.get("stdout", "")),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    for f, ok in report["claude_code"]["relevant_flags_present"].items():
        print(f"  {f:28s} {'yes' if ok else 'NO'}")


if __name__ == "__main__":
    main()
