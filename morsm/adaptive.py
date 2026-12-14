"""MORSM-AI Adaptive (seção 33).

- Avaliação prequential: a previsão é registrada ANTES de executar; o
  resultado só é aceito para uma previsão já registrada; a atualização só é
  permitida depois que o erro foi avaliado.
- Monitoramento: EWMA e CUSUM tabular dos erros padronizados.
- Champion-challenger com promoção por critério pré-definido e rollback.
- Nunca escreve na pasta do Static.
"""
from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np


class ProtocolError(RuntimeError):
    pass


@dataclass
class PrequentialLog:
    path: Path
    _pending: dict = field(default_factory=dict)
    _evaluated: set = field(default_factory=set)

    def __post_init__(self):
        self.path = Path(self.path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            for rec in self.records():
                if rec["kind"] == "prediction":
                    self._pending[rec["task_id"]] = rec
                elif rec["kind"] == "observation":
                    self._pending.pop(rec["task_id"], None)
                    self._evaluated.add(rec["task_id"])

    def _append(self, rec: dict) -> None:
        rec["ts"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def records(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(l) for l in self.path.read_text(encoding="utf-8").splitlines() if l.strip()]

    def predict(self, task_id: str, model_version: str, pred: dict, sd: dict | None = None) -> None:
        if task_id in self._pending or task_id in self._evaluated:
            raise ProtocolError(f"tarefa {task_id} já possui previsão")
        rec = {"kind": "prediction", "task_id": task_id, "model_version": model_version, "pred": pred, "sd": sd or {}}
        self._append(rec)
        self._pending[task_id] = rec

    def observe(self, task_id: str, obs: dict) -> dict:
        if task_id not in self._pending:
            raise ProtocolError(f"observação sem previsão registrada antes: {task_id}")
        p = self._pending.pop(task_id)
        err = {k: (obs[k] - p["pred"][k]) if obs.get(k) is not None else None for k in p["pred"]}
        z = {k: (err[k] / p["sd"][k]) if err[k] is not None and p["sd"].get(k) else None for k in err}
        self._append({"kind": "observation", "task_id": task_id, "obs": obs, "error": err, "z": z})
        self._evaluated.add(task_id)
        return {"error": err, "z": z}

    def can_update_with(self, task_ids) -> bool:
        return all(t in self._evaluated for t in task_ids)

    def errors(self, key: str) -> np.ndarray:
        return np.array([r["error"][key] for r in self.records()
                         if r["kind"] == "observation" and r["error"].get(key) is not None], float)


def ewma(x, lam: float = 0.2, sigma: float | None = None, L: float = 3.0) -> dict:
    x = np.asarray(x, float)
    s = np.std(x, ddof=1) if sigma is None and len(x) > 1 else (sigma or 1.0)
    z, zs, alarms = 0.0, [], []
    for i, v in enumerate(x, 1):
        z = lam * v + (1 - lam) * z
        lim = L * s * np.sqrt(lam / (2 - lam) * (1 - (1 - lam) ** (2 * i)))
        zs.append(z)
        if abs(z) > lim:
            alarms.append(i - 1)
    return {"ewma": zs, "alarms": alarms}


def cusum(x, k: float = 0.5, h: float = 5.0, sigma: float = 1.0, target: float = 0.0) -> dict:
    """CUSUM tabular sobre erros (padronizados por sigma)."""
    sp = sn = 0.0
    alarms = []
    for i, v in enumerate(np.asarray(x, float)):
        zt = (v - target) / sigma
        sp = max(0.0, sp + zt - k)
        sn = max(0.0, sn - zt - k)
        if sp > h or sn > h:
            alarms.append(i)
            sp = sn = 0.0
    return {"alarms": alarms}


@dataclass
class Registry:
    """Registro de versões do Adaptive. champion = versão em produção."""
    path: Path
    static_dir: Path | None = None

    def __post_init__(self):
        self.path = Path(self.path)
        if self.static_dir is not None and Path(self.static_dir).resolve() in self.path.resolve().parents:
            raise ProtocolError("registro Adaptive não pode ficar dentro da pasta Static")
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._save({"champion": None, "history": [], "versions": {}})

    def _load(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self, d: dict) -> None:
        self.path.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")

    @property
    def champion(self):
        return self._load()["champion"]

    def register(self, version: str, model: dict, parent: str | None, cost_tokens: float | None = None) -> None:
        d = self._load()
        if version in d["versions"]:
            raise ProtocolError(f"versão {version} já registrada")
        d["versions"][version] = {"model": model, "parent": parent, "recalibration_cost_tokens": cost_tokens}
        if d["champion"] is None:
            d["champion"] = version
            d["history"].append({"event": "init", "version": version})
        self._save(d)

    def challenge(self, challenger: str, metrics_champion: dict, metrics_challenger: dict,
                  criteria: dict) -> dict:
        """criteria: {'rmse_T_rel_improvement': 0.05, 'max_quality_drop': 0.0} (definidos antes)."""
        imp = 1 - metrics_challenger["rmse_T"] / metrics_champion["rmse_T"]
        qdrop = metrics_champion["mean_Q"] - metrics_challenger["mean_Q"]
        ok = imp >= criteria["rmse_T_rel_improvement"] and qdrop <= criteria["max_quality_drop"]
        d = self._load()
        d["history"].append({"event": "challenge", "challenger": challenger, "champion": d["champion"],
                             "rmse_improvement": imp, "quality_drop": qdrop, "promoted": ok})
        if ok:
            d["champion"] = challenger
        self._save(d)
        return {"promoted": ok, "rmse_improvement": imp, "quality_drop": qdrop}

    def rollback(self) -> str:
        d = self._load()
        parent = d["versions"][d["champion"]]["parent"]
        if parent is None:
            raise ProtocolError("champion inicial não tem versão anterior")
        d["history"].append({"event": "rollback", "from": d["champion"], "to": parent})
        d["champion"] = parent
        self._save(d)
        return parent


def recursive_least_squares(beta, P, x, y, forgetting: float = 1.0):
    """Uma atualização RLS (com fator de esquecimento). Usada só após observação avaliada."""
    x = np.asarray(x, float)
    Px = P @ x
    k = Px / (forgetting + x @ Px)
    beta = beta + k * (y - x @ beta)
    P = (P - np.outer(k, Px)) / forgetting
    return beta, P
