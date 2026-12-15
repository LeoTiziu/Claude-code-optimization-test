"""Testes negativos de isolamento em Docker (D35), sem chamar a IA.

Para dois workspaces fixture (starter W1 do P01 em TypeScript e starter M1 do P03), roda uma sonda com o mesmo plano de
montagens e ambiente de um ensaio e verifica: nenhum conteúdo protegido visível (por hash), ambiente só com variáveis
permitidas, usuário sem privilégio, raiz somente leitura, escrita só em /workspace, /home/agent e /tmp, rede 'none'.
Controle positivo: a mesma sonda com evaluator/independent_tests montado DEVE acusar vazamento (sensibilidade).
Saída: reports/protocol_v1_1/isolation_negative_tests.json; código 1 se algo falhar.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from morsm import bench, isolation, maintenance  # noqa: E402
from morsm.hashing import content_sha256  # noqa: E402

PROTECTED_DIRS = [ROOT / "evaluator" / "independent_tests", ROOT / "evaluator" / "reference_solutions", ROOT / "evaluator" / "maintenance",
                  ROOT / "benchmarks" / "holdout", ROOT / "MORSM-AI_prompts_experimentais", ROOT / "results"]


def hashes(paths) -> set[str]:
    out = set()
    for d in paths:
        for p in Path(d).rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts and 0 < p.stat().st_size <= 2_000_000:   # vazio: hash genérico
                out.add(content_sha256(p))
    return out


def main() -> int:
    if not isolation.docker_available():
        print("docker indisponível")
        return 1
    if subprocess.run(["docker", "image", "inspect", isolation.PROBE_IMAGE], capture_output=True).returncode != 0:
        subprocess.run(["docker", "pull", isolation.PROBE_IMAGE], check=True)
    tmp = Path(tempfile.mkdtemp(prefix="morsm_iso_"))
    out, ok = {"probe_image": isolation.PROBE_IMAGE, "protected_dirs": [str(p.relative_to(ROOT)) for p in PROTECTED_DIRS]}, True
    try:
        cases = {"W1_stockmanager_ts": None, "M1_dataanalyzer_py": None}
        ws1 = tmp / "w1" / "workspace"
        shutil.copytree(bench.starter_dir("stockmanager"), ws1, ignore=bench.IGNORE)
        bench.link_toolchain(ws1)
        ws2 = maintenance.build_tree("dataanalyzer", tmp / "m1" / "workspace", 0)
        for name, ws in (("W1_stockmanager_ts", ws1), ("M1_dataanalyzer_py", ws2)):
            prot = sorted(hashes(PROTECTED_DIRS) - hashes([ws]))     # o que já está no workspace é permitido por definição
            r = isolation.negative_probe(ws, ws.parent / "meta", prot, ws.parent / "probe")
            cases[name] = {k: v for k, v in r.items() if k != "raw"} | {"files_scanned": r.get("raw", {}).get("files_scanned"),
                                                                         "protected_content_found": r.get("raw", {}).get("protected_content_found"),
                                                                         "n_protected_hashes": len(prot)}
            ok &= r["ok"]
        # controle positivo: vazamento proposital precisa ser detectado
        prot = sorted(hashes(PROTECTED_DIRS) - hashes([ws2]))
        plan = isolation.DockerPlan(ws2, ws2.parent / "meta_ctrl", image=isolation.PROBE_IMAGE, network="none")
        plan.prepare(isolation.container_settings())
        pdir = ws2.parent / "probe"
        args = plan.docker_args(extra_mounts=[(str(pdir), "/probe", "ro"), (str(ROOT / "evaluator" / "independent_tests"), "/leak", "ro")])
        p = subprocess.run(args + ["python3", "/probe/probe.py"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        raw = json.loads(p.stdout.strip().splitlines()[-1])
        detected = bool(raw["protected_content_found"]) and bool(raw["suspicious_names"])
        out["positive_control_leak_detected"] = {"ok": detected, "n_protected_files_seen": len(raw["protected_content_found"])}
        ok &= detected
        out["cases"] = cases
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out["ok"] = ok
    (ROOT / "reports" / "protocol_v1_1" / "isolation_negative_tests.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str) + "\n",
                                                                                     encoding="utf-8", newline="\n")
    for k, v in out["cases"].items():
        print(k, "OK" if v["ok"] else "FALHA", v.get("checks"), "escaneados:", v.get("files_scanned"))
    print("controle positivo (vazamento detectado):", out["positive_control_leak_detected"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
