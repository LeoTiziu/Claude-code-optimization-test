"""MORSM-AI Static: congelamento e verificação de integridade (seção 32).

freeze() grava os cinco artefatos e o manifesto SHA-256 numa pasta de versão
nova; recusa sobrescrever uma versão existente. verify() recalcula os hashes.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

ARTIFACTS = ["static_model.json", "static_model_coefficients.csv", "static_model_card.md",
             "static_validation_protocol.json"]
MANIFEST = "static_model.sha256"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


class FrozenError(RuntimeError):
    pass


def freeze(model: dict, coefficients: list[dict], card_md: str, protocol: dict, out_dir: Path,
           version: str) -> Path:
    required = ["responses", "variables", "transformations", "noise_distribution", "validity_region",
                "decision_criteria", "constraints", "risk_limits", "reference_configurations", "data_provenance"]
    missing = [k for k in required if k not in model]
    if missing:
        raise ValueError(f"modelo incompleto para congelamento: {missing}")
    prov = model["data_provenance"]
    if prov.get("contains_holdout"):
        raise FrozenError("dados do grupo B (holdout) não podem ajustar o Static")
    vdir = Path(out_dir) / version
    if vdir.exists():
        raise FrozenError(f"versão {version} já existe e está congelada; crie nova versão")
    vdir.mkdir(parents=True)
    meta = {"version": version, "frozen_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "status": "FROZEN"}
    (vdir / ARTIFACTS[0]).write_text(json.dumps({**meta, **model}, indent=2, ensure_ascii=False), encoding="utf-8")
    with open(vdir / ARTIFACTS[1], "w", newline="", encoding="utf-8") as f:
        if coefficients:
            wr = csv.DictWriter(f, fieldnames=list(coefficients[0]))
            wr.writeheader()
            wr.writerows(coefficients)
    (vdir / ARTIFACTS[2]).write_text(card_md, encoding="utf-8")
    (vdir / ARTIFACTS[3]).write_text(json.dumps({**meta, **protocol}, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [f"{sha256(vdir / a)}  {a}" for a in ARTIFACTS]
    (vdir / MANIFEST).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return vdir


def verify(vdir: Path) -> dict:
    vdir = Path(vdir)
    man = vdir / MANIFEST
    if not man.exists():
        return {"ok": False, "reason": "manifesto ausente"}
    bad = []
    for line in man.read_text(encoding="utf-8").splitlines():
        h, name = line.split("  ", 1)
        p = vdir / name
        if not p.exists() or sha256(p) != h:
            bad.append(name)
    return {"ok": not bad, "mismatched": bad}


def load(vdir: Path) -> dict:
    v = verify(vdir)
    if not v["ok"]:
        raise FrozenError(f"integridade violada em {vdir}: {v}")
    return json.loads((Path(vdir) / ARTIFACTS[0]).read_text(encoding="utf-8"))
