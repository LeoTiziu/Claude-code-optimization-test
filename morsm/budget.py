"""Controle de orçamento (seção 49).

Execução real exige um arquivo de autorização explícito por fase
(config/authorizations/<fase>.json) criado pelo usuário. Sem ele, só dry-run.
O livro-razão é append-only (JSONL) e permite retomada.
"""
from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass
from pathlib import Path


class BudgetError(RuntimeError):
    pass


@dataclass
class Authorization:
    phase: str
    max_trials: int
    max_total_tokens: int
    max_tokens_per_trial: int
    max_wall_minutes_per_trial: float
    authorized_by: str
    authorized_utc: str
    max_tokens_per_trial_by_project: dict[str, int] | None = None   # teto por projeto (L18); ausente = teto geral
    isolation: dict | None = None   # D35: {"mode": "docker", "image": ..., "credentials": [[host, container], ...]} declarado pelo usuário

    @classmethod
    def load(cls, path: Path) -> "Authorization":
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        if d.get("authorized") is not True:
            raise BudgetError(f"{path}: 'authorized' não é true")
        by_proj = {k: int(v) for k, v in (d.get("max_tokens_per_trial_by_project") or {}).items()}
        return cls(d["phase"], int(d["max_trials"]), int(d["max_total_tokens"]), int(d["max_tokens_per_trial"]),
                   float(d["max_wall_minutes_per_trial"]), d["authorized_by"], d["authorized_utc"], by_proj or None, d.get("isolation"))

    def cap_for(self, project_id: str | None = None) -> int:
        """Teto de tokens de um ensaio do projeto: o valor por projeto, se houver, senão o geral."""
        return (self.max_tokens_per_trial_by_project or {}).get(project_id, self.max_tokens_per_trial)


class Ledger:
    def __init__(self, path: Path, auth: Authorization | None):
        self.path = Path(path)
        self.auth = auth
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def entries(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(l) for l in self.path.read_text(encoding="utf-8").splitlines() if l.strip()]

    def status_of(self) -> dict[str, str]:
        """Status final por ensaio: trial_end, corrigido por entradas 'reclassify' posteriores (log append-only)."""
        st: dict[str, str] = {}
        for x in self.entries():
            if x["kind"] in ("trial_end", "reclassify"):
                st[x["trial_id"]] = x.get("status", "completed")
        return st

    def consumed(self) -> dict:
        """Ensaios 'blocked' (interrompidos pelo limite de uso do serviço) não ocupam vaga da autorização,
        mas seus tokens contam no orçamento consumido."""
        st = self.status_of()
        e = [x for x in self.entries() if x["kind"] == "trial_end"]
        tok = [x.get("y1_total") for x in e]
        counted = [x for x in e if st.get(x["trial_id"]) != "blocked"]
        return {"trials": len(counted), "tokens": sum(t for t in tok if t is not None),
                "trials_missing_tokens": sum(x.get("y1_total") is None for x in counted),
                "blocked": sum(1 for s in st.values() if s == "blocked")}

    def done(self, trial_id: str) -> bool:
        return any(x["kind"] == "trial_end" and x["trial_id"] == trial_id for x in self.entries())

    def check_can_start(self, trial_id: str, project_id: str | None = None) -> None:
        if self.auth is None:
            raise BudgetError("sem autorização de orçamento para esta fase: apenas dry-run")
        c = self.consumed()
        if c["trials_missing_tokens"]:
            raise BudgetError("ensaio anterior sem tokens registrados: falha de telemetria interrompe a campanha")
        if c["trials"] >= self.auth.max_trials:
            raise BudgetError(f"limite de ensaios atingido ({self.auth.max_trials})")
        if c["tokens"] + self.auth.cap_for(project_id) > self.auth.max_total_tokens:
            raise BudgetError("orçamento total de tokens não comporta mais um ensaio no limite por ensaio")
        if self.done(trial_id):
            raise BudgetError(f"ensaio {trial_id} já concluído (retomada pula ensaios concluídos)")

    def record(self, kind: str, trial_id: str, **kw) -> None:
        rec = {"kind": kind, "trial_id": trial_id,
               "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **kw}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
