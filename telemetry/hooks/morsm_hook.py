"""Hook de ensaio do MORSM-AI (stdlib apenas; roda no processo do agente experimental).

Registrado via --settings do ensaio para os eventos PreToolUse, PostToolUse,
PreCompact, PostCompact, SessionStart, SessionEnd e Stop. Grava uma linha JSONL
por evento em $MORSM_TRIAL_LOG (fora do workspace do agente).

Controles (documentados em code.claude.com/docs/en/hooks):
- PreToolUse: se MORSM_MAX_TOOL_CALLS estiver definido e o número de chamadas
  já atingiu o limite, bloqueia com exit code 2 (motivo vai para stderr).
  Implementa X2 (limite de iterações) de forma aproximada: conta chamadas de
  ferramenta, não "turnos" internos do modelo.
- PreToolUse: bloqueia acesso a caminhos protegidos listados em
  MORSM_PROTECTED_PATHS (separados por os.pathsep). É defesa em profundidade,
  não isolamento: o isolamento real é o contêiner/usuário separado.
- PreCompact: se MORSM_COMPACT_INSTRUCTIONS_FILE existir, imprime seu conteúdo
  (vira instruções do resumo, limite de 10.000 caracteres segundo a doc).
Não grava conteúdo de prompts nem saídas de ferramentas: só metadados.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path


def _log(rec: dict) -> None:
    path = os.environ.get("MORSM_TRIAL_LOG")
    if not path:
        return
    rec["ts"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def _count_tool_calls() -> int:
    path = os.environ.get("MORSM_TRIAL_LOG")
    if not path or not Path(path).exists():
        return 0
    n = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                if json.loads(line).get("event") == "PreToolUse" and json.loads(line).get("allowed"):
                    n += 1
            except json.JSONDecodeError:
                continue
    return n


def _touches_protected(tool_input: dict) -> str | None:
    prot = [p for p in os.environ.get("MORSM_PROTECTED_PATHS", "").split(os.pathsep) if p]
    if not prot:
        return None
    blob = json.dumps(tool_input, ensure_ascii=False).replace("\\\\", "/").lower()
    for p in prot:
        key = p.replace("\\", "/").lower().rstrip("/")
        if key and key in blob:
            return p
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    ev = data.get("hook_event_name")
    base = {"event": ev, "session_id": data.get("session_id")}
    if ev == "PreToolUse":
        tool = data.get("tool_name")
        prot = _touches_protected(data.get("tool_input") or {})
        if prot:
            _log({**base, "tool": tool, "allowed": False, "reason": "protected_path"})
            print(f"MORSM: acesso negado a caminho protegido do avaliador ({prot}).", file=sys.stderr)
            return 2
        limit = os.environ.get("MORSM_MAX_TOOL_CALLS")
        if limit and _count_tool_calls() >= int(limit):
            _log({**base, "tool": tool, "allowed": False, "reason": "tool_call_limit"})
            print(f"MORSM: limite de {limit} chamadas de ferramenta atingido; conclua sem novas ferramentas.",
                  file=sys.stderr)
            return 2
        _log({**base, "tool": tool, "allowed": True})
        return 0
    if ev == "PreCompact":
        _log({**base, "trigger": data.get("trigger"),
              "has_custom_instructions": data.get("custom_instructions") is not None})
        f = os.environ.get("MORSM_COMPACT_INSTRUCTIONS_FILE")
        if f and Path(f).exists():
            sys.stdout.write(Path(f).read_text(encoding="utf-8")[:10000])
        return 0
    if ev == "PostCompact":
        s = data.get("compact_summary") or ""
        _log({**base, "trigger": data.get("trigger"), "summary_chars": len(s)})
        return 0
    if ev == "PostToolUse":
        _log({**base, "tool": data.get("tool_name")})
        return 0
    _log(base)
    return 0


if __name__ == "__main__":
    sys.exit(main())
