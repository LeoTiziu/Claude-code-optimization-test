# Imagem do agente para ensaios isolados (D35). Construir com:
#   docker build -t morsm-agent:2.1.332 docker/agent
# Contém só: Node.js (TypeScript dos benchmarks), Python 3 (benchmarks Python e hook de telemetria) e a CLI do agente
# na mesma versão do piloto. Nenhum arquivo do laboratório é copiado para a imagem; workspace e meta são montados por ensaio.
# Credenciais NÃO entram na imagem: a forma de autenticação dentro do contêiner é decisão do usuário (autenticação não é alterada).
FROM node:22-bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 git ca-certificates \
 && rm -rf /var/lib/apt/lists/*

RUN npm install -g @anthropic-ai/claude-code@2.1.332 && npm cache clean --force

# usuário sem privilégio (uid 1000 = o usado por isolation.DockerPlan)
RUN id -u node >/dev/null 2>&1 && usermod -l agent -d /home/agent node || useradd -u 1000 -m -d /home/agent agent
USER 1000:1000
WORKDIR /workspace
ENV HOME=/home/agent PYTHONDONTWRITEBYTECODE=1 TZ=UTC LANG=C.UTF-8
