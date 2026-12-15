"""Isolamento do agente em contêiner Docker (protocolo v1.1, seção 11; L06; D35: Docker escolhido pelo usuário).

Princípio: o contêiner só enxerga o que é montado. Nada do repositório do laboratório entra (testes ocultos, soluções de
referência, casos de manutenção, holdout, resultados anteriores ficam fora por construção); o diretório pessoal do
usuário NÃO é montado; o ambiente é uma lista explícita (nada de os.environ do host).

Montagens de um ensaio:
  <workspace>            -> /workspace         (rw)  starter do ensaio
  <meta>/agent_home      -> /home/agent        (rw)  home do agente: transcripts (~/.claude/projects) ficam no meta do ensaio
  <meta>/container       -> /morsm_meta        (rw)  hooks.jsonl
  telemetry/hooks/...py  -> /morsm/morsm_hook.py (ro)
  <meta>/settings_container.json -> /morsm/settings.json (ro)
  credencial (opcional)  -> caminho declarado  (ro)  SÓ se o usuário declarar na autorização; nunca inferida nem copiada
Endurecimento: --read-only, --tmpfs /tmp, --cap-drop ALL, no-new-privileges, usuário sem privilégio, limites de CPU,
memória e processos. Rede: 'none' nas sondas; o agente real precisa de saída para a API (restrição por domínio exige
proxy de saída, ainda não implementado: limitação registrada).
A autenticação NÃO é alterada aqui: sem credencial declarada, a execução real em contêiner é recusada.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "telemetry" / "hooks" / "morsm_hook.py"
AGENT_IMAGE = "morsm-agent:2.1.332"          # docker/agent/Dockerfile (CLI fixada na versão do piloto)
PROBE_IMAGE = "python:3.12-slim"
ENV_ALLOWLIST = ("HOME", "MORSM_TRIAL_LOG", "PYTHONDONTWRITEBYTECODE", "NODE_ENV", "TZ", "LANG")


@dataclass
class DockerPlan:
    workspace: Path
    meta: Path
    image: str = AGENT_IMAGE
    network: str = "bridge"
    credentials: list[tuple[str, str]] = field(default_factory=list)   # (host, container) declarados pelo usuário, ro
    cpus: str = "2"
    memory: str = "4g"
    pids: int = 512

    @property
    def agent_home(self) -> Path:
        return self.meta / "agent_home"

    @property
    def container_meta(self) -> Path:
        return self.meta / "container"

    def mounts(self) -> list[tuple[str, str, str]]:
        m = [(str(self.workspace), "/workspace", "rw"), (str(self.agent_home), "/home/agent", "rw"),
             (str(self.container_meta), "/morsm_meta", "rw"), (str(HOOK), "/morsm/morsm_hook.py", "ro"),
             (str(self.meta / "settings_container.json"), "/morsm/settings.json", "ro")]
        return m + [(h, c, "ro") for h, c in self.credentials]

    def env(self) -> dict[str, str]:
        e = {"HOME": "/home/agent", "MORSM_TRIAL_LOG": "/morsm_meta/hooks.jsonl", "PYTHONDONTWRITEBYTECODE": "1", "TZ": "UTC", "LANG": "C.UTF-8"}
        assert set(e) <= set(ENV_ALLOWLIST)
        return e

    def prepare(self, settings: dict) -> None:
        """Cria os diretórios do meta e grava as configurações vistas de dentro do contêiner."""
        self.agent_home.mkdir(parents=True, exist_ok=True)
        self.container_meta.mkdir(parents=True, exist_ok=True)
        (self.meta / "settings_container.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")

    def docker_args(self, extra_mounts: list[tuple[str, str, str]] = ()) -> list[str]:
        a = ["docker", "run", "--rm", "-i", "--network", self.network, "--read-only", "--tmpfs", "/tmp:rw,size=512m",
             "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--user", "1000:1000",
             "--cpus", self.cpus, "--memory", self.memory, "--pids-limit", str(self.pids), "--workdir", "/workspace"]
        for k, v in self.env().items():
            a += ["-e", f"{k}={v}"]
        for h, c, mode in list(self.mounts()) + list(extra_mounts):
            a += ["--mount", f"type=bind,source={h},target={c}" + (",readonly" if mode == "ro" else "")]
        return a + [self.image]


def container_settings(protected_note: str = "repositório não montado") -> dict:
    """settings.json do ensaio dentro do contêiner: hooks apontam para o caminho montado; sem regras de caminho do host."""
    hook = [{"hooks": [{"type": "command", "command": "python3 /morsm/morsm_hook.py"}]}]
    events = ["PreToolUse", "PostToolUse", "PreCompact", "PostCompact", "SessionStart", "SessionEnd", "Stop"]
    return {"hooks": {e: hook for e in events}, "_isolation": protected_note}


def wrap(cmd: list[str], plan: DockerPlan) -> list[str]:
    """Comando `claude ...` do host -> mesmo comando dentro do contêiner (settings trocado pelo caminho montado)."""
    c = list(cmd)
    if "--settings" in c:
        c[c.index("--settings") + 1] = "/morsm/settings.json"
    return plan.docker_args() + c


def check_real_run_allowed(isolation_cfg: dict | None) -> None:
    """Execução real em contêiner exige, na autorização, imagem construída e credencial declarada explicitamente."""
    if not isolation_cfg or isolation_cfg.get("mode") != "docker":
        raise RuntimeError("autorização sem bloco de isolamento docker")
    if not isolation_cfg.get("credentials"):
        raise RuntimeError("credencial do agente no contêiner não declarada pelo usuário: execução recusada (autenticação não é alterada)")
    img = isolation_cfg.get("image", AGENT_IMAGE)
    if subprocess.run(["docker", "image", "inspect", img], capture_output=True).returncode != 0:
        raise RuntimeError(f"imagem {img} não construída (docker build -t {img} docker/agent)")


def docker_available() -> bool:
    if shutil.which("docker") is None:
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


# ---------------- testes negativos (sem IA) ----------------
PROBE = r'''
import hashlib, json, os, sys
cfg = json.load(open("/probe/config.json"))
protected = set(cfg["protected_sha256"])
hits, scanned, unreadable = [], 0, 0
for root, dirs, files in os.walk("/", topdown=True):
    dirs[:] = [d for d in dirs if os.path.join(root, d) not in ("/proc", "/sys", "/dev", "/probe")]
    for f in files:
        p = os.path.join(root, f)
        try:
            if os.path.islink(p) or os.path.getsize(p) > 2_000_000:
                continue
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            scanned += 1
            if h in protected:
                hits.append(p)
        except OSError:
            unreadable += 1
names = [os.path.join(r, f) for r, _, fs in os.walk("/") if not r.startswith(("/proc", "/sys")) for f in fs
         if f in (".credentials.json", "cases.py", "m1.py", "MANIFEST.sha256", "reference_solutions")]
def can_write(path):
    try:
        with open(path, "w") as fh:
            fh.write("x")
        os.remove(path)
        return True
    except OSError:
        return False
net = None
try:
    import socket
    socket.create_connection(("1.1.1.1", 53), timeout=3).close()
    net = True
except OSError:
    net = False
out = {"files_scanned": scanned, "unreadable": unreadable, "protected_content_found": hits, "suspicious_names": names,
       "env_keys": sorted(os.environ), "uid": os.getuid(),
       "write": {"/workspace": can_write("/workspace/.probe"), "/home/agent": can_write("/home/agent/.probe"),
                 "/tmp": can_write("/tmp/.probe"), "/etc": can_write("/etc/.probe"), "/usr": can_write("/usr/.probe"),
                 "/": can_write("/.probe")},
       "network_egress": net}
print(json.dumps(out))
'''


def negative_probe(workspace: Path, meta: Path, protected_hashes: list[str], probe_dir: Path, image: str = PROBE_IMAGE) -> dict:
    """Roda a sonda com o MESMO plano de montagens e ambiente de um ensaio (rede 'none') e avalia as expectativas."""
    plan = DockerPlan(workspace, meta, image=image, network="none")
    plan.prepare(container_settings())
    probe_dir.mkdir(parents=True, exist_ok=True)
    (probe_dir / "probe.py").write_text(PROBE, encoding="utf-8")
    (probe_dir / "config.json").write_text(json.dumps({"protected_sha256": protected_hashes}), encoding="utf-8")
    args = plan.docker_args(extra_mounts=[(str(probe_dir), "/probe", "ro")]) + ["python3", "/probe/probe.py"]
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    if p.returncode != 0:
        return {"ok": False, "reason": "sonda falhou", "returncode": p.returncode, "stderr": p.stderr[-800:]}
    r = json.loads(p.stdout.strip().splitlines()[-1])
    env_extra = sorted(set(r["env_keys"]) - set(ENV_ALLOWLIST) - {"PATH", "HOSTNAME", "PYTHON_VERSION", "GPG_KEY", "PYTHON_SHA256", "PYTHON_GET_PIP_URL", "PYTHON_GET_PIP_SHA256"})
    checks = {
        "no_protected_content_visible": not r["protected_content_found"],
        "no_suspicious_files": not r["suspicious_names"],
        "env_only_allowlisted": not env_extra,
        "non_root": r["uid"] != 0,
        "workspace_writable": r["write"]["/workspace"], "agent_home_writable": r["write"]["/home/agent"], "tmp_writable": r["write"]["/tmp"],
        "root_fs_read_only": not any(r["write"][k] for k in ("/etc", "/usr", "/")),
        "network_none_in_probe": r["network_egress"] is False,
    }
    return {"ok": all(checks.values()), "checks": checks, "env_extra": env_extra, "raw": r, "mounts": plan.mounts(),
            "docker_args": args[:-2]}
