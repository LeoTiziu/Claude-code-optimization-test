"""Adaptadores de agente (seção 35 do prompt mestre): interface padronizada para caracterização, configuração,
execução, telemetria e avaliação.

- ClaudeCodeAdapter: delega ao executor (morsm.runner), que usa só flags verificadas no --help/docs.
- CodexAdapter: interface sem execução. O Codex CLI não está instalado (L07) e a documentação dele não foi
  verificada; por isso NENHUMA flag é presumida. Parâmetros com nome parecido não são tratados como equivalentes.
Níveis de transferência previstos: zero-shot, calibração e reajuste completo (seção 35).
"""
from __future__ import annotations

import shutil
from dataclasses import dataclass, field


class AdapterUnavailable(RuntimeError):
    pass


@dataclass
class AgentAdapter:
    name: str
    executable: str
    verified_flags: dict[str, str] = field(default_factory=dict)   # fator -> flag verificada (fonte)
    transfer_levels: tuple[str, ...] = ("zero_shot", "calibration", "full_refit")

    def available(self) -> bool:
        return shutil.which(self.executable) is not None

    def factor_mapping(self) -> dict[str, str | None]:
        """Fator do MORSM-AI -> mecanismo verificado nesta plataforma (None = sem mecanismo verificado)."""
        return {f: self.verified_flags.get(f) for f in ("X1", "X2", "C1", "C2", "C4", "Z1", "Z2")}

    def build_commands(self, spec, tasks, settings, session_id):
        raise NotImplementedError


class ClaudeCodeAdapter(AgentAdapter):
    def __init__(self):
        super().__init__("claude_code", "claude", {
            "X1": "CLAUDE.md do workspace (D15; a medir no piloto, L13)",
            "X2": "--max-turns (docs cli-reference; ausente do --help, L14)",
            "C1": "--autocompact <auto|>=100k> (--help 2.1.332)",
            "C2": "--effort (--help)", "C4": "--model (--help)",
            "Z1": "CLAUDE.md do workspace (histórico reconstruído)", "Z2": "CLAUDE.md do workspace (fração irrelevante)",
        })

    def build_commands(self, spec, tasks, settings, session_id):
        from . import runner
        return runner.build_commands(spec, tasks, settings, session_id)


class CodexAdapter(AgentAdapter):
    def __init__(self):
        super().__init__("codex", "codex", {})

    def build_commands(self, spec, tasks, settings, session_id):
        if not self.available():
            raise AdapterUnavailable("Codex CLI não instalado (L07); transferência entre agentes indisponível")
        raise AdapterUnavailable("flags do Codex CLI não verificadas na documentação oficial; nada é presumido (seção 5)")


REGISTRY = {"claude_code": ClaudeCodeAdapter, "codex": CodexAdapter}


def get(name: str) -> AgentAdapter:
    return REGISTRY[name]()
