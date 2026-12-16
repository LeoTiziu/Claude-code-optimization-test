# MORSM-AI — Auditoria de Transferência e Continuidade (`HANDOFF_AUDIT.md`)

**Data/hora UTC da auditoria:** 2026-12-16T19:43:00Z (horário local: 16/12/2026 ~16:43 -03:00)  
**Agente sucessor:** Antigravity (Gemini 4 Neon) — atuando exclusivamente como agente de desenvolvimento/auditoria.  
**Agente anterior:** Claude Code (interrompido por esgotamento de cota após concluir computacionalmente o Passo 02-C local).  
**Modelo experimental congelado (linha local):** `Qwen/Qwen2.5-Coder-1.5B-Instruct`, revisão `2e1fd397ee46e1388853d2af2c993145b0f1098a` (nenhuma inferência executada nesta sessão).  
**Regra de integridade:** nenhum arquivo histórico, relatório, dado bruto, decisão, protocolo, figura, checksum ou commit anterior foi alterado ou removido. Todos os artefatos novos desta transferência foram gravados exclusivamente em `reports/handoff_antigravity/`.

---

## 1. Estado do Repositório, Git e Processos

- **Raiz do workspace:** `C:\Users\leona\OneDrive\Desktop\MORSM-AI`
- **Branch atual:** `main` (rastreando `origin/main`)
- **Último commit (HEAD):** `4528027` — *"Passo 02-B.H: auditoria dos avaliadores por revisao cega (C05 parcialmente cumprido)"* (`origin/main` sincronizado no mesmo commit).
- **Árvore de trabalho (working tree) encontrada antes desta sessão:** **suja (alterações legítimas não commitadas do Passo 02-C e encerramento do 02-B.H)**:
  - **4 arquivos rastreados modificados (unstaged):**
    - `MORSM_AI_LOCAL/CHANGELOG.md` (+6 linhas: seção `02C-local-1.0.0 / 02C-eval-1.0.0 / 02C-retro-1.0.0 / 02C-analysis-1.0.0`)
    - `MORSM_AI_LOCAL/DECISIONS.md` (+5 linhas: `D56` a `D60`)
    - `MORSM_AI_LOCAL/LIMITATIONS.md` (+8 linhas: seção `## Passo 02-C`)
    - `MORSM_AI_LOCAL/gate_02c.py` (+54/-14 linhas: atualização para `gate-02C-1.1.0`)
  - **Arquivos/diretórios não rastreados (preexistentes antes desta sessão):**
    - `Dados anteriores/` (5 relatórios finais históricos do Colab)
    - `MORSM_AI_LOCAL_PACOTE.zip` (531.314 bytes — pacote inicial de migração)
    - `MORSM_AI_LOCAL/MORSM_AI_PROMPT_PASSO_02C_LOCAL.md`
    - `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C.md`
    - `MORSM_AI_LOCAL/PROTOCOL_02C.md`
    - `MORSM_AI_LOCAL/closing_02bh.py`, `step02c.py`, `step02c_report.py`, `step02c_retro.py`, `step02c_write.py`
    - `MORSM_AI_LOCAL/data/corpus_02C_generation.json`, `MORSM_AI_LOCAL/data/corpus_02C_evaluation.json`
    - `MORSM_AI_LOCAL/decisions/02B.md`, `MORSM_AI_LOCAL/decisions/02BH_procedencia.md`
    - `MORSM_AI_LOCAL/protocol/FROZEN_02C.json`, `MORSM_AI_LOCAL/protocol/pytest_02C.log`
    - `MORSM_AI_LOCAL/runs/02BH_cpu/02bh_v1_encerramento/`
    - `MORSM_AI_LOCAL/runs/gate_02C_v1_1/`
    - `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/`
    - `MORSM_AI_LOCAL/runs/local_v1_r2/02C_retro_cpu/`
    - `MORSM_AI_LOCAL/smoke/02C_cuda_20261216T185528Z/`
    - `MORSM_AI_LOCAL/tests/test_step02c.py`, `MORSM_AI_LOCAL/tests/test_step02c_report.py`
- **Processos ativos:** nenhum processo Python/Node/PowerShell do projeto em execução ou órfão detectado.
- **Telemetria / orçamento do agente de desenvolvimento:** ND (não observável localmente no repositório; cota esgotada do Claude Code não autoriza chamadas pagas ou novas inferências).

### 1.1 Reconciliação das duas linhas experimentais no histórico do Git

Verificado por inspeção direta do histórico Git (`git log` e `git show --stat`):
- **Linha 1 — Benchmarks de Agentes (Claude Code / P01–P08 / M1 / Docker / D01–D36 originais):** presente no histórico do Git até o commit `86b2fc2` (*"Portaria de modelos, workload de manutencao M1 e isolamento Docker (D32-D36)"*, 15/12/2026 12:24). Continha `benchmarks/`, `evaluator/`, `morsm/`, `reports/protocol_v1_1/`, `DECISIONS.md`, `PROGRESS.md`, `PROJECT_STATE.json`, `AGENTS.md`, `CLAUDE.md`.
- **Linha 2 — Campanha Local Qwen (`MORSM_AI_LOCAL/`, D01–D60 locais):** o commit `db971de` (*"MORSM-AI Local: migracao do Colab para Python local e Passo 01 executado (GPU)"*, 15/12/2026 16:58) substituiu o working tree da Linha 1 pela estrutura `MORSM_AI_LOCAL/`. A Linha 1 permanece integralmente preservada na história do Git (acessível via `86b2fc2`), sem mistura de corpora, unidades, telemetria, orçamentos ou resultados com a Linha 2.
- **Ausência de `AGENTS.md` e `PROGRESS.md` no HEAD atual:** `CLAUDE.md`, `DECISIONS.md`, `LIMITATIONS.md`, `CHANGELOG.md` e `README.md` existem em `MORSM_AI_LOCAL/`. Os arquivos `AGENTS.md` e `PROGRESS.md` existiam apenas na Linha 1 (até `86b2fc2`). A memória operacional atualizada desta linha é mantida agora em `reports/handoff_antigravity/PROJECT_STATE.md`.

---

## 2. Ambiente e Hardware Verificados

Verificado diretamente nesta sessão sem carregar pesos de modelo nem alterar pacotes do sistema:

| Item | Valor verificado | Fonte |
|---|---|---|
| Ambiente virtual oficial | `C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe` | Verificado por execução direta |
| Python (venv oficial) | `3.11.9` (MSC v.1938 64 bit AMD64) | Verificado por execução direta |
| Python (sistema) | `3.13.15` (sem `pytest`/`torch`/`transformers`) | Verificado por execução direta |
| SO | `Windows-10-10.0.26300-SP0` (AMD64) | Verificado por execução direta |
| CPU / RAM / Disco | Intel Core Ultra 9 275HX (24 núcleos); ~31,4 GiB RAM (33.752.997.888 B); disco livre reportado em `ENVIRONMENT.json`: ~57,8 GiB | `protocol/ENVIRONMENT.json` + inspeção local |
| GPU / CUDA | `NVIDIA GeForce RTX 5070 Laptop GPU` (7,93 GiB VRAM, `sm_120`), `cuda_available = True`, CUDA `13.0` | Verificado via `torch.cuda` no venv oficial |
| Pacotes congelados | `torch==2.14.1+cu130`, `transformers==4.57.1`, `huggingface_hub==0.36.0`, `safetensors==0.6.2`, `numpy==2.4.6`, `scipy==1.17.1`, `pandas==2.3.3`, `pytest==9.2.0` | Verificado por importação no venv oficial |
| Pesos do modelo | `Qwen/Qwen2.5-Coder-1.5B-Instruct`, rev. `2e1fd397ee46e1388853d2af2c993145b0f1098a` (7 arquivos conferidos em `protocol/ENVIRONMENT.json`, `model.safetensors` = 3.087.467.144 B, SHA-256 `c1b9b30e907950516ba3c646bdf570d8084c25a6410a0cdca80cf04b11bc13a8`) | Reportado e congelado em `ENVIRONMENT.json` (pesos não recarregados nesta sessão) |

---

## 3. Verificação de Hashes SHA-256 e Integridade dos Manifestos

### 3.1 Hashes de referência (Prompt Mestre, `decisions/02B.md` e `decisions/02BH_procedencia.md`)

**13 de 13 hashes verificados por recálculo direto de bytes em disco: 100% de correspondência (`MATCH`).**

| Artefato | Caminho relativo | Bytes | SHA-256 verificado | Status |
|---|---|---:|---|---|
| Relatório Final 02-C | `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/MORSM_AI_PASSO_02C_RELATORIO_FINAL.md` | 115.644 | `0fd8d07d719910dffd625fab0778c4ce184b88fe38d5ad76b9f17d3df35c980b` | MATCH (ref. prompt) |
| Decisão 02-B / Autorização 02-C | `MORSM_AI_LOCAL/decisions/02B.md` | 5.736 | `7d787b229b189c09bb52633f6ace40b7e06abd4af3d95c36192df26b9264fa3e` | MATCH (ref. prompt) |
| Protocolo congelado 02-C | `MORSM_AI_LOCAL/protocol/FROZEN_02C.json` | 2.370 | `8a21345e6f2105c8dfcf6667f136b8443adcd777884fd5c6f5f4c1278062117b` | MATCH (ref. prompt) |
| Referencial Matemático v1.1 | `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md` | 117.427 | `4f5a86222dc22f585be364b59fa125271584f73a630e31eea625ff67785ebec3` | MATCH (ref. prompt) |
| Adendo 02-C ao Referencial v1.1 | `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C.md` | 2.415 | `3267cbee2e456a04e364e00424b3f81aa10db1f18b839cda993b191a5da64d09` | Idêntico à cópia em `02C_cuda/` |
| REPORT FOR REVIEW 02-C | `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/MORSM_AI_PASSO_02C_REPORT_FOR_REVIEW.md` | 6.255 | `d722c332090e54c907e35cff96c480d6e5327c3cf6e220671cfee8472fee8cc9` | MATCH `STATUS.json` |
| ZIP de Evidências 02-C | `MORSM_AI_LOCAL/runs/local_v1_r2/02C_cuda/MORSM_AI_PASSO_02C_EVIDENCIAS.zip` | 2.584.346 | `2902345c125f7c8dda35719ee08d88fc907810f452f85143c61d6f7a09380f5c` | MATCH `STATUS.json` |
| Decisão 02-B.H Procedência (C05) | `MORSM_AI_LOCAL/decisions/02BH_procedencia.md` | 2.882 | `85b23890919a9246f8ed77c51e1a11860242f00816ee6d46d01d93ef1b3036f1` | MATCH |
| Adendo Encerramento 02-B.H | `MORSM_AI_LOCAL/runs/02BH_cpu/02bh_v1_encerramento/ADENDO_ENCERRAMENTO_02BH.md` | 11.548 | `76ac15650f842e67b4ed7910f38a6a0d51a0bc15aacafea05ac9790746fb166e` | MATCH |
| Decisão 02-B.M Encerramento | `MORSM_AI_LOCAL/decisions/02BM_encerramento.md` | 2.880 | `e9845ea4cd908e4f7dc23120950f4600cf2821bec905010d4919e0a8379fd243` | MATCH |
| Relatório Final 02-B | `MORSM_AI_LOCAL/runs/local_v1_r2/02B_cuda/MORSM_AI_PASSO_02B_RELATORIO_FINAL.md` | 1.369.699 | `9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42` | MATCH |
| Relatório Final 02-B.M rev1 | `MORSM_AI_LOCAL/runs/02BM_cpu/02bm_v1_rev1/MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md` | 134.945 | `41c5e1492665bce891da955377ffcc861066425d192d56054254911044da2f6b` | MATCH |
| Relatório Final 02-B.H | `MORSM_AI_LOCAL/runs/02BH_cpu/02bh_v1/MORSM_AI_PASSO_02BH_RELATORIO_FINAL.md` | 46.347 | `9a543da4d1dbfa50bd82839e69c67a380753d5985067f90e6f5a00a8643a9723` | MATCH |

### 3.2 Verificação de congelamento, manifestos e ZIP

- **`protocol/FROZEN_02C.json`:** 9/9 `source_hashes` conferem com os arquivos atuais em `MORSM_AI_LOCAL/` **e** com as cópias congeladas em `runs/local_v1_r2/02C_cuda/repro/`; 10/10 `docs` conferem; `environment_sha256` confere com `protocol/ENVIRONMENT.json`.
- **`MANIFEST_02C.json` vs `MORSM_AI_PASSO_02C_EVIDENCIAS.zip`:** 555 entradas no manifesto, 556 membros no ZIP (o único membro extra é o próprio `MANIFEST_02C.json`, sem autorreferência); `testzip() = None` (CRC íntegro); **0 ausentes, 0 divergências**.
- **`EXPORT_MANIFEST.json` (`02C_cuda/`):** 501/501 arquivos verificados em disco; **0 ausentes, 0 divergências**.
- **`EXPORT_MANIFEST_RETRO.json` (`02C_retro_cpu/`):** 24/24 arquivos verificados; **0 ausentes, 0 divergências**.
- **`EXPORT_MANIFEST_GATE_v1_1.json` (`gate_02C_v1_1/`):** 9/9 arquivos verificados; **0 ausentes, 0 divergências**.
- **`EXPORT_MANIFEST_ENCERRAMENTO_02BH.json` (`02bh_v1_encerramento/`):** 8/8 arquivos verificados; **0 ausentes, 0 divergências**.
- **`MANIFEST_02BH_rev1.json` (sobre `runs/02BH_cpu/02bh_v1/`):** 57/57 arquivos verificados; **0 ausentes, 0 divergências**.
- **`Dados anteriores/` vs `MORSM_AI_LOCAL/historico/`:**
  - `01`, `01B`, `02`, `02B`: **idênticos byte a byte**.
  - `Dados anteriores/MORSM_AI_PASSO_02C_RELATORIO_FINAL.md` (`201afe7cc093...`, 287.547 B) vs `MORSM_AI_LOCAL/historico/02C.md` (`ee6996343e2c...`, 287.547 B): **diferença única na linha 3 (carimbo UTC do Colab: `2026-12-15T18:30:35.350832+00:00` vs `2026-12-15T18:51:16.073597+00:00`)**; todos os dados, tabelas e textos são idênticos.

---

## 4. Testes Executados nesta Sessão vs. Apenas Relatados

### 4.1 Testes executados nesta sessão (verificados por execução real)

Comando executado no ambiente virtual oficial (`C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe -m pytest -v ...`), **zero inferências de LLM, zero acessos de rede**:

| Suíte | Passou | Falhou | Código de saída | Origem |
|---|---:|---:|---:|---|
| `MORSM_AI_LOCAL/tests_local.py` | 136 | 0 | 0 | Executado nesta sessão |
| `MORSM_AI_LOCAL/tests/test_step02bm.py` | 30 | 0 | 0 | Executado nesta sessão |
| `MORSM_AI_LOCAL/tests/test_closing.py` | 7 | 0 | 0 | Executado nesta sessão |
| `MORSM_AI_LOCAL/tests/test_step02bh.py` | 21 | 0 | 0 | Executado nesta sessão |
| `MORSM_AI_LOCAL/tests/test_step02c.py` | 34 | 0 | 0 | Executado nesta sessão |
| `MORSM_AI_LOCAL/tests/test_step02c_report.py` | 6 | 0 | 0 | Executado nesta sessão |
| **Total executado nesta sessão** | **234** | **0** | **0** | Duração: 31,17 s (1 `FutureWarning` pandas em `step02c_report.py:157`) |

- Inclui testes negativos de segurança contra código hostil (`__import__("os")`, `open(...)`, `xs.__class__`, `10**10**10`, `lambda`), teste do caso EOS exatamente no teto (`test_eos_at_cap_is_not_truncation`), isolamento físico de testes ocultos (`test_generation_material_has_no_hidden_tests`, `test_generation_code_never_opens_evaluation_material`), equivalência de campos F2/F3, conferência cruzada com `run.eval_repair` e fixture completa de relatório.

### 4.2 Apenas relatados (não reexecutados nesta sessão por proibição de nova inferência)

- Smoke do tokenizer/geração em CUDA (`smoke/02C_cuda_20261216T185528Z/smoke.json`): `status = "ok"`, 48 prompts válidos, `determinism_same_seed = True`, `vram_peak_bytes = 3.157.090.304`.
- Piloto (48 tentativas R0, `gate_pilot.txt`: P01–P17 OK) e campanha final (144 tentativas, `gate_final.txt`: P01–P18 OK).
- Execução do analisador estatístico obrigatório (`analise_estatistica.py`) registrada em `ADENDO_ANALISE_ESTATISTICA.md` e `analysis/analisador_estatistico.csv`.

---

## 5. Recálculo Independente dos Dados Brutos do Passo 02-C

Recálculo executado diretamente a partir dos 144 arquivos `raw/*.json`, 144 `eval/*.json`, `records.csv`, `analysis/post_hoc_D60_tentativas.csv` e `runs/local_v1_r2/02C_retro_cpu/analysis/*.csv` (sem nenhuma inferência):

1. **Integridade registro a registro (144/144):**
   - `raw/*.json` (144) = `eval/*.json` (144) = `records.csv` (144 linhas, 144 `run_id` únicos); **0 divergências** em `T_in`, `T_out`, `T`, `S`, `S_strict`, `outcome`, `eos`, `truncated`.
   - Contabilidade: `T_in = |input_ids|`, `T_out = |output_ids|`, `T = T_in + T_out` em 144/144.
   - EOS e truncamento: EOS (`151645` ou `151643`) exclusivamente na última posição em 144/144; `truncated = False` em 144/144; `EOS exatamente no teto (128) = 0`.
   - Perfil único: `('cuda', 'torch.float16')` em 144/144; `max(filter_delta) = 1.2302306287570453e-06` (≤ 2e-4).
2. **Métricas por braço (reproduzidas exatamente):**
   - `B0`: n=36, S=0 (0,000), T=0,000, E=ND.
   - `F0`: n=36, S=13 (0,361), S_estrito=0, ND_trunc=0, ND_nao_sup=3, invalida_sintaxe=13, falha_testes=7, T_in=117,917, T_out=23,111, T=141,028, E=390,538, reg_oc=3/20 (pior caso 0,5278), reg_pub=1/20 (pior caso 0,4722).
   - `F1`: n=36, S=15 (0,417), S_estrito=0, ND_trunc=0, ND_nao_sup=3, invalida_sintaxe=12, falha_testes=6, T_in=229,333, T_out=30,944, T=260,278, E=624,667, reg_oc=3/21 (pior caso 0,5000), reg_pub=2/21 (pior caso 0,4722).
   - `F2`: n=36, S=11 (0,306), S_estrito=0, ND_trunc=0, ND_nao_sup=2, invalida_sintaxe=16, falha_testes=7, T_in=159,583, T_out=35,806, T=195,389, E=639,455, reg_oc=4/18 (pior caso 0,6111), reg_pub=4/18 (pior caso 0,6111).
   - `F3`: n=36, S=12 (0,333), S_estrito=0, ND_trunc=0, ND_nao_sup=3, invalida_sintaxe=14, falha_testes=7, T_in=159,750, T_out=36,944, T=196,694, E=590,083, reg_oc=4/19 (pior caso 0,5833), reg_pub=4/19 (pior caso 0,5833).
3. **Contrastes pareados (J=12 casos, bootstrap B=2000 semente `20261220`, teste exato 2¹² + Holm):**
   - Reproduzidos integralmente para `S`, `T`, `T_in` e `T_out` com diferença máxima absoluta `1,42e-14` contra `analysis/contrastes_pareados.csv`.
4. **Análise post hoc D60 (`post_hoc_D60_tentativas.csv`, 55 linhas):**
   - Reproduzida exatamente: 10 cercas integrais com conteúdo inválido em F0 (0 em F1–F3); 45 respostas com prosa + 1 bloco cercado (recuperáveis com sucesso: F0=2, F1=12, F2=14, F3=13; ND_nao_sup: F0=1, F2=1, F3=1; falha_testes: F2=1).
5. **Auditoria retrospectiva (`02C_retro_cpu/`):**
   - Reproduzidos 4.620 registros (`pres=720`, `code=60`, `dev_new=1440`, `ext_test=960`, `cap=1440`), 780 preservados (`720 + 60`), reprodução histórica 4.620/4.620, concordância contra revisão cega (555 itens: histórico FP=0/FN=36; ampliação AST exploratória FP=0/FN=9), e reprodução exata dos números do Colab (`277→389`, `59/60`, F08 `9/79/32`, `61.430` tokens).
6. **Figuras:** 9 pares PNG+SVG em `02C_cuda/figures/` (`G00`, `G04`–`G11`) + 3 pares PNG+SVG em `02C_retro_cpu/figures/` (`G01`–`G03`); todas as contagens de marcas conferem em `figure_checks.csv` e `retro_figure_checks.csv`.

---

## 6. Divergências e Inconsistências Encontradas (Classificadas por Criticidade)

Nenhuma divergência **crítica** (dados corrompidos, vazamento de testes ocultos, erro de cálculo nos estimadores ou falsificação de evidência) foi encontrada. Foram encontradas inconsistências **maiores** (redacionais/documentais que afetam interpretação se lidas isoladamente) e **menores**:

| ID | Criticidade | Artefato(s) | Achado verificado | Impacto |
|---|---|---|---|---|
| H01 | **MAIOR** | `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_ADENDO_02C.md` (duas cópias idênticas) | A tabela de contrastes exibe `p_holm_5_contrastes = 0,002` para `T` (`F1-F0`, `F2-F0`, `F3-F0`, `F1-F3`) **sem** separar `T_in` (aritmético por desenho) de `T_out` (estocástico exploratório) e sem a ressalva A4 presente no `RELATORIO_FINAL.md` (§8.4/§9) e `REPORT_FOR_REVIEW.md`. | Leitura isolada do adendo matemático pode induzir interpretação de `p = 0,002` em `T` como descoberta empírica, contradizendo o próprio `REPORT_FOR_REVIEW.md`. Recomenda-se adendo de redação versionado (após aprovação, sem sobrescrever o arquivo congelado). |
| H02 | **MAIOR** | Repositório Git (`HEAD = 4528027`) | Todo o trabalho do encerramento 02-B.H, gate 02-C v1.1, retrospectiva 02-C e campanha 02-C CUDA (4 modificados + 22 itens/pastas não rastreados) está fora de commit, portanto desprotegido no controle de versão. | Risco operacional de perda acidental em futuras sessões; recomenda-se commit auditado após revisão humana (não executado nesta sessão conforme regra de autorização). |
| H03 | **MENOR** | `runs/local_v1_r2/02C_cuda/ADENDO_ANALISE_ESTATISTICA.md` (L8) | Formata o p-valor do Friedman de `T` como `0,000` (enquanto `RELATORIO_FINAL.md` §8.9 L626 corrigiu para `< 0,001` atendendo A4) e omite a nota explícita de que `p` em `T` reflete sobretudo a aritmética de `T_in`. | Inconsistência editorial entre o adendo avulso e a §8.9 do relatório final. |
| H04 | **MENOR** | `runs/local_v1_r2/02C_cuda/MORSM_AI_PASSO_02C_REPORT_FOR_REVIEW.md` (L13) | A tabela resumo por braço ainda lista `B0` com `reg_oc_qualquer = 0` e `reg_oc_denominador = 36`, apesar de `RELATORIO_FINAL.md` §8.5 e `REVISAO_ADVERSARIAL_02C.md` (A7) declararem B0 "não aplicável por construção" em regressão. | Risco de comparação indevida de `0/36` de B0 com `3/20..4/18` de F0–F3 no resumo executivo. |
| H05 | **MENOR** | `runs/local_v1_r2/02C_cuda/MORSM_AI_PASSO_02C_RELATORIO_FINAL.md` (L649) | Nas Limitações, afirma *"os 4 casos por família são intencionais"* — o correto é **3 casos por família** (4 famílias × 3 casos = 12 casos). | Grifo tipográfico menor; contagens tabulares (12 casos, 3 por família) estão corretas. |
| H06 | **MENOR** | `runs/gate_02C_v1_1/MORSM_AI_GATE_ENTRADA_02C_v1_1.md` (L24, C08) | A evidência de C08 mantém o texto *"aceitação humana pendente"* para D44, embora `decisions/02B.md` (verificado em C13) já contenha a aceitação explícita de D44, D46 e D48 pelo responsável. | Texto residual herdado do `gate_02c.py` 1.0.0; C08 e C13 já constam como `CUMPRIDO`. |
| H07 | **MENOR** | `MORSM_AI_LOCAL/step02c_report.py:157` | Emite `FutureWarning` do pandas (`fillna` downcasting em `S_post_hoc`) durante `pytest`. | Sem efeito numérico na versão atual (`pandas 2.3.3`), mas deve ser corrigido em versões futuras de código. |
| H08 | **MENOR** | `MORSM_AI_LOCAL/README.md` e `MORSM_AI_LOCAL/entregas/` | `README.md` documenta até o 02-B.H (sem seção 02-C); `entregas/` não contém `PASSO_02BH/` nem `PASSO_02C/`. | Documentação operacional defasada frente ao estado em `runs/`. |
| H09 | **INFORMATIVO** | `Dados anteriores/MORSM_AI_PASSO_02C_RELATORIO_FINAL.md` vs `MORSM_AI_LOCAL/historico/02C.md` | Diferença única no timestamp UTC do cabeçalho do Colab (linha 3: `18:30:35Z` vs `18:51:16Z`). | Nenhuma divergência de dados; ambos preservados intactos. |

---

## 7. Classificação do Checkpoint Atual

- **Último passo computacional concluído:** **Passo 02-C local (`02C-local-1.0.0` / `02C-eval-1.0.0` / `02C-retro-1.0.0` / `02C-analysis-1.0.0`)** — `COMPUTACIONAL_COMPLETO` em 16/12/2026 19:13:48Z (144/144 tentativas válidas, piloto 48 integrado sem mudança de protocolo, gate de entrada 18/18, piloto P01–P17 OK, final P01–P18 OK, auditoria retrospectiva completa, revisão adversarial documentada).
- **Último passo cientificamente autorizado por decisão humana:** **Passo 02-C** (autorizado em `MORSM_AI_LOCAL/decisions/02B.md`, 16/12/2026, com encerramento de C05 em `decisions/02BH_procedencia.md` e aceitação das ressalvas D44, D46 e D48).
- **Pendência humana central:** revisão científica e decisão formal do responsável sobre o Passo 02-C (`decisions/02C.md`, ainda inexistente).
- **Passo 03 e posteriores:** **STOP BLOQUEADO.** Nenhuma autorização humana existe para RSM, misturas, otimização robusta, novos experimentos de Mahalanobis/kNN ou qualquer nova inferência.
