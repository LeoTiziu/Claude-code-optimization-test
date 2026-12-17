# MORSM-AI Local | versão inicial de migração

Projeto Python para executar a pesquisa sem Colab e sem API de LLM paga. Claude Code desenvolve, revisa e orquestra; a inferência experimental utiliza o modelo aberto Qwen local. A primeira entrega contém um executor funcional inicial, dados/planos reconstruídos dos relatórios anteriores e especificações completas para finalizar e validar cada etapa. Não é uma conversão byte a byte dos notebooks originais, que não estavam disponíveis nesta sessão. Os testes de inferência real no hardware do usuário permanecem pendentes.

## Começar com Claude Code (recomendado)

1. Extraia o ZIP em uma pasta nova, por exemplo `C:\Pesquisa\MORSM_AI_LOCAL`. Abra o terminal nessa pasta.
2. Inicie `claude` normalmente, sem desabilitar permissões. Cole o texto de `PROMPT_INICIAL.md`. O arquivo `CLAUDE.md` contém as regras permanentes e o roadmap.
3. Claude deve auditar o starter, concluir a instrumentação e análises da etapa autorizada, instalar dependências em venv local, testar, executar e parar para revisão. Não executar as cinco etapas em uma única chamada. Envie o Markdown da etapa e, se necessário, o ZIP de evidências ao avaliador.

## Instalação manual alternativa (PowerShell, Windows)

Detecte primeiro o hardware e o Python. Se `nvidia-smi` existir, registre seu resultado; ausência não comprova falha de GPU (pode ser de outro fabricante). Se necessário, instale Python 3.11/3.12 pelo instalador oficial. Não altere a política global de scripts: é possível usar o executável do venv diretamente sem ativação.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```

Instale **torch** com o comando indicado em https://pytorch.org/get-started/locally/ para o SO e GPU/driver reais, usando `.\.venv\Scripts\python.exe -m pip` no lugar de `pip`. Se não houver backend GPU suportado, escolha CPU. Não adivinhe versão CUDA a partir dos 8 GB. Depois:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q tests_local.py
.\.venv\Scripts\python.exe run.py 01 --plan-only
```

No Linux/macOS, use `python3 -m venv .venv` e `.venv/bin/python`. Registre versões e verifique RAM, espaço e revisão do modelo antes do download. Dependências fixadas para o tokenizer; o torch deve ser escolhido localmente. O modelo histórico é Qwen2.5-Coder-1.5B-Instruct; download histórico ~3,09 GB, cache reutilizado. Execute com rede no primeiro carregamento; `--offline` permite exigir cache local nas próximas execuções.

## Fluxo local validado (Windows, protocolo `01-local-1.0.0`)

Ambiente usado: venv Python 3.11 em `%LOCALAPPDATA%\morsm_ai\venv` (fora do OneDrive), torch 2.14.1+cu130 do índice oficial, `requirements.txt`. Com `$py="$env:LOCALAPPDATA\morsm_ai\venv\Scripts\python.exe"`:

```powershell
& $py -m pytest -q tests_local.py          # testes sem IA
& $py test_fixture_pipeline.py             # integração com backend artificial (temporário; não é evidência)
& $py local_setup.py download              # revisão fixa; tamanhos e SHA-256 conferidos
& $py local_setup.py inventory             # protocol/ENVIRONMENT.json, pip_freeze.txt
& $py local_setup.py smoke --device cuda   # inferência isolada em smoke/ (não científica)
& $py local_setup.py smoke --device cpu    # valida o caminho de fallback
& $py local_setup.py freeze 01             # protocol/FROZEN_01.json (exige pytest verde)
& $py run.py 01 --run-id local_v1 --device auto
& $py run.py 01 --report-only runs\local_v1\01_cuda   # regenera relatório a partir das evidências
& $py exportar_entrega.py 01 runs/local_v1/01_cuda    # cópias verificadas em entregas/PASSO_01/
# Passo 01-B (após decisions/01.md): protocolo 01B-local-1.0.0, ver PROTOCOL_01B.md
& $py local_setup.py freeze 01B
& $py run.py 01B --run-id local_v1 --device auto
& $py exportar_entrega.py 01B runs/local_v1/01B_cuda
```

`entregas/PASSO_<etapa>/` contém só os relatórios de entrega (relatório final, `REPORT_FOR_REVIEW.md`, adendos e figuras), copiados e conferidos por SHA-256 (`MANIFESTO.json`). A fonte das evidências continua em `runs/`.

Ver `PROTOCOL.md`, `DECISIONS.md`, `LIMITATIONS.md` e `CHANGELOG.md`.

## Comandos reais (executar um por vez; autorização e parecer entre etapas)

Com o Python do venv, a partir da raiz:

```text
python run.py 01 --run-id local_v1 --device auto
python run.py 01B --run-id local_v1 --device auto
python run.py 02 --run-id local_v1 --device auto --pilot
python run.py 02 --run-id local_v1 --device auto
python run.py 02B --run-id local_v1 --device auto --pilot
python run.py 02B --run-id local_v1 --device auto
python run.py 02C --run-id local_v1 --device auto --pilot
python run.py 02C --run-id local_v1 --device auto
```

`--plan-only` não baixa modelo; `--device auto` tenta CUDA e reinicia a etapa em CPU separado caso o backend não seja utilizável; `--device cpu` força CPU; `--device cuda` força GPU sem fallback. FP16 em GPU, FP32 em CPU, batch 1. Um estágio parcial pode ser retomado com o mesmo ID e perfil, sem repetir registros completos. Se uma execução CPU já foi iniciada após fallback, retome explicitamente `--device cpu` para evitar nova tentativa GPU. `--max-seconds N` limita a sessão entre corridas, não interrompe uma inferência no meio; o precompute e relatório podem ultrapassar o limite. Se mudar código/planos/perfil, usar novo ID. Não executar dois processos no mesmo run/profile. O Claude deve acrescentar lock e validação dos gates antes da campanha real, conforme CLAUDE.md. Se for necessário usar um ID novo apenas em 02C, adaptar seleção explícita e hash da fonte 02B; não copiar arquivos entre perfis para contornar bloqueios.

## Planejamento reconstruído

| Passo | Unidades com modelo | Piloto | Outras operações |
|---|---:|---:|---|
| 01 | 24 probes teacher forcing | 24 | 48 tokenizações, 12 controles |
| 01B | 84 gerações + 84 probes | 84 | 6000 sequências, 48000 permutações |
| 02 | 504 gerações | 72 | 432 transformações de logits fixos |
| 02B | 780 gerações | 156 | auditoria dos 480 principais do 02 e validação multivariada |
| 02C | 144 gerações | 48 | auditoria determinística dos 780 do 02B |

Total: 1512 gerações livres (84+504+780+144), mais 108 probes de referência, sem contar pré-computações. Pilotos pertencem ao plano, não são adicionais. Não confundir probes/transformações com gerações livres nem com réplicas independentes. Planos 02/02B preservam ordem/seeds extraídas do relatório; 02C reconstitui planejamento proposto, sem corridas históricas reais. 01B greedy não depende de amostragem por seed. CPU e GPU são perfis distintos; comparar com cautela.

## Arquivos e resultados

- `CLAUDE.md`: prompt mestre e roteiro completo até a RSM, misturas, otimização robusta, Static/Adaptive e transferência futura para Claude Code.
- `PROMPT_INICIAL.md`: texto de kickoff para colar no Claude Code.
- `prompts/`: especificações completas e critérios de revisão para as partes 1 e 2.
- `run.py`, `engine.py`, `evaluators.py`, `analysis_core.py`: implementação inicial do executor, backend, avaliação e análises.
- `data/`: corpora, planos, casos de teste, manifesto da origem.
- `historico/`: cópias dos cinco relatórios recebidos; **referência, não resultado local**.
- `tests_local.py`, `test_fixture_pipeline.py`: testes sem inferência real.
- `runs/<id>/<stage>_<device>/`: plano, perfil, hashes, raw JSON por corrida, log de tentativas, CSV, gráficos, Markdown; Claude deve completar pacote ZIP, inventário e análises específicas conforme instruções.

## Estado da implementação

O núcleo já implementa tokenização/controles, simulação e permutações, probes, geração de todas as campanhas, auditoria de políticas de amostragem, avaliação independente, normalização, feedback, checkpoint, fallback, resumo, contrastes, PCA/CV por família e bootstrap pareado. Não é uma versão final validada de artigo. Pendências a completar pelo Claude antes dos gates científicos: inventário completo, lock, gates e registro de tentativas/interrupções, testes de integração com torch real, auditoria 02→02B, métricas auxiliares e todas as figuras/tabelas originais, teste de invariância de features, equivalência dos avaliadores, ZIP e relatório curto, validação de fontes dos checkpoints. Os prompts detalham essas pendências. A escolha de Python local, bibliotecas, estrutura de arquivos, limites de memória e tolerâncias é decisão de engenharia inicial, sujeita a verificação. Não declare conclusão científica até revisão humana.

## Passo 02 (amostragem, incerteza e custo)
```
python local_setup.py smoke --device cuda          # amostragem incluída; não é evidência
python local_setup.py freeze 02                    # testes + hashes; sem isso run.py recusa
python run.py 02 --run-id local_v1_r2 --device auto --pilot
python step02.py gate runs/local_v1_r2/02_cuda --pilot # gate do piloto (72); código de saída 0 = OK
python run.py 02 --run-id local_v1_r2 --device auto   # campanha completa (reaproveita o piloto íntegro)
python step02.py gate runs/local_v1_r2/02_cuda
python addendum_01b.py runs/local_v1_r2/01B_cuda runs/local_v1/01B_cuda   # adendo 01-B (somente leitura)
```
Protocolo em `PROTOCOL_02.md`; decisão de entrada em `decisions/01B.md`.

## Passo 02-B (estrutura e funcionalidade; protocolo `02B-local-1.0.0`)
Autorização: `decisions/02.md`. Protocolo: `PROTOCOL_02B.md`. Plano: 4620 execuções (780 preservadas do plano original + 3840 aditivas).
```
python local_setup.py freeze 02B
python run.py 02B --run-id local_v1_r2 --device auto --workdir %LOCALAPPDATA%\morsm_ai\work --pilot
python step02b.py gate %LOCALAPPDATA%\morsm_ai\work\local_v1_r2\02B_cuda --pilot
python run.py 02B --run-id local_v1_r2 --device auto --workdir %LOCALAPPDATA%\morsm_ai\work
python step02b.py gate %LOCALAPPDATA%\morsm_ai\work\local_v1_r2\02B_cuda
python stats_addendum_02b.py %LOCALAPPDATA%\morsm_ai\work\local_v1_r2\02B_cuda
python run.py 02B --report-only %LOCALAPPDATA%\morsm_ai\work\local_v1_r2\02B_cuda
python run.py 02B --run-id local_v1_r2 --export-only %LOCALAPPDATA%\morsm_ai\work\local_v1_r2\02B_cuda
```
Não avançar ao 02-C sem `decisions/02B.md` com o hash do relatório do 02-B.

## Passo 02-B.M (Mahalanobis; protocolo `02BM-local-1.0.0`, sem inferência de LLM)
Reanálise em CPU dos dados reais do 02-B. Ver `PROTOCOL_02BM.md` e `decisions/02BM.md`.
```powershell
python step02bm.py --source runs/local_v1_r2/02B_cuda --workdir $env:LOCALAPPDATA/morsm_ai/work/02BM_cpu/02bm_v1 --audit-only
python -m pytest tests/test_step02bm.py -q
python step02bm.py --source runs/local_v1_r2/02B_cuda --workdir $env:LOCALAPPDATA/morsm_ai/work/02BM_cpu/02bm_v1 --run-id 02bm_v1 --device cpu
python step02bm.py --source runs/local_v1_r2/02B_cuda --workdir $env:LOCALAPPDATA/morsm_ai/work/02BM_cpu/02bm_v1 --run-id 02bm_v1 --report-only --export runs/02BM_cpu/02bm_v1
```
Saídas: `runs/02BM_cpu/02bm_v1/` (`MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md`, `MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW.md`, `MORSM_AI_PASSO_02BM_EVIDENCIAS.zip`, `EXPORT_MANIFEST_02BM.json`).

### Encerramento 02-B / 02-B.M e gate do 02-C (CPU, sem inferência)
```powershell
python addendum_02b.py --workdir $env:LOCALAPPDATA/morsm_ai/work/closing/02b_add_v1 --export runs/02B_addendum_cpu/02b_add_v1
python closing_02bm_report.py --workdir $env:LOCALAPPDATA/morsm_ai/work/closing/02bm_close_v1 --export runs/02BM_cpu/02bm_v1_rev1
python build_referencial_v1_1.py
python gate_02c.py --workdir $env:LOCALAPPDATA/morsm_ai/work/closing/gate_02c --export runs/encerramento_02B_02BM
```
Saída principal: `runs/encerramento_02B_02BM/MORSM_AI_ENCERRAMENTO_02B_02BM_E_GATE_02C.md` e `checklist_gate_02C.csv`.
### Passo 02-B.H — auditoria dos avaliadores por revisão cega (CPU, sem inferência)
```powershell
python step02bh_report.py --workdir $env:LOCALAPPDATA/morsm_ai/work/02BH_cpu/02bh_v1 --export runs/02BH_cpu/02bh_v1
python closing_02bh.py --export runs/02BH_cpu/02bh_v1_encerramento
python gate_02c.py --workdir $env:LOCALAPPDATA/morsm_ai/work/closing/gate_02c --export runs/gate_02C_v1_1
```
Fontes canônicas do 02-B.H: `runs/02BH_cpu/02bh_v1/` (relatório original) e `runs/02BH_cpu/02bh_v1_encerramento/` (`ADENDO_ENCERRAMENTO_02BH.md`, `MANIFEST_02BH_rev1.json`; decisão de procedência em `decisions/02BH_procedencia.md`).

### Passo 02-C — normalização, feedback e reparo funcional (encerrado: PASS COM RESSALVAS)
Autorização de entrada: `decisions/02B.md` (gate `runs/gate_02C_v1_1/`, 18/18). Protocolo congelado: `PROTOCOL_02C.md` / `protocol/FROZEN_02C.json` (`02C-local-1.0.0`).
- **Auditoria retrospectiva (CPU, sem inferência):** `runs/local_v1_r2/02C_retro_cpu/` (`step02c_retro.py`, 4.620 registros reproduzidos, 780 preservados auditados).
- **Campanha de reparo (CUDA FP16, 144/144):** `runs/local_v1_r2/02C_cuda/` (`MORSM_AI_PASSO_02C_RELATORIO_FINAL.md`, `MORSM_AI_PASSO_02C_REPORT_FOR_REVIEW.md`, `MORSM_AI_PASSO_02C_EVIDENCIAS.zip`, `MANIFEST_02C.json`).
- **Encerramento e errata versionada:** `decisions/02C.md` (16/12/2026), `MORSM_AI_ERRATA_02C_v1_0.md`, `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C_rev1.md`.
- **Mapa canônico de entregas:** `runs/` permanece a fonte canônica de todas as campanhas (incluindo `02-B.H` e `02-C`); `entregas/` guarda cópias verificadas das etapas 01 a 02-B.M e `ENCERRAMENTO_02B_02BM` (pacotes originais preservados intactos).

### Passo 02-C.1 v2 (encerrado cientificamente — resultado negativo aceito com ressalvas; STOP mantido antes do Passo 03)
- **Escopo científico v2 e decisões:** `decisions/ESCOPO_V2.md`, `decisions/02C1.md` (autorização + D72) e `decisions/02C1_encerramento.md` (encerramento científico, `D73`).
- **Errata e reconciliações:** `MORSM_AI_ERRATA_02C1_V2_v1_0.md` e auditoria retrospectiva sem LLM em `runs/local_v1_r2/02C1_audit_retro_cpu/`.
- **Protocolo e congelamento:** `PROTOCOL_02C1_v2.md`, `protocol/FROZEN_02C1_v2.json` (`aeebdc1b...`) e emenda técnica `protocol/FROZEN_02C1_v2_amend1.json` (`aa840db4...`).
- **Evidências canônicas (`864/864` GPU CUDA FP16, `G01–G08 = OK`):** `runs/local_v1_r2/02C1_cuda/` (`MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md`, `MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md`, `REVISAO_ADVERSARIAL_02C1_V2.md`, `MANIFEST_02C1_V2.json`, `MORSM_AI_PASSO_02C1_V2_EVIDENCIAS.zip`).
- **Veredito primário preservado:** **`INFERIORIDADE_FUNCIONAL_F2_VS_F0`** (`ΔS_funcional = −13,43 p.p.`, `IC95% caso [−21,76; −4,63]`, `p_Holm = 0,0200`; `IC95% família [−24,54; −2,78]`, `p_exato = 0,0488`, `p_Holm_fam = 0,2441`).
- **Próximo estágio em preparação (sem LLM):** Subestudo **03-R** (`D74`, `PROTOCOL_03R.md`, `PROTOCOL_03RA.md`, `MORSM_AI_GATE_ENTRADA_03RA.md`) antes da RSM (`DESENHO_PRELIMINAR_03_v3.md`, **BLOQUEADO**).