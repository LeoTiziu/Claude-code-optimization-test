# MORSM-AI — Próxima Ação Segura (`NEXT_ACTION.md`)

**Último checkpoint verificado:** Passo 02-C local **COMPUTACIONAL_COMPLETO** (`runs/local_v1_r2/02C_cuda/`, relatório SHA-256 `0fd8d07d719910dffd625fab0778c4ce184b88fe38d5ad76b9f17d3df35c980b`, 144/144 tentativas, 0 erros de infraestrutura, 234/234 testes `pytest` passando em 16/12/2026).  
**Transferência auditada:** concluída em `reports/handoff_antigravity/` (7 arquivos verificados).  
**Estado de parada:** **STOP ATIVO ANTES DO PASSO 03.**

---

## 1. Arquivos Normativos a Ler Primeiro na Próxima Sessão

1. `reports/handoff_antigravity/PROJECT_STATE.md` (memória operacional concisa)
2. `reports/handoff_antigravity/SCIENTIFIC_REVIEW_CURRENT_STEP.md` (parecer do 02-C e gates do 03)
3. `MORSM_AI_LOCAL/CLAUDE.md` (regras permanentes invioláveis — preservado intacto)
4. `MORSM_AI_LOCAL/DECISIONS.md` (D01–D60) e `MORSM_AI_LOCAL/LIMITATIONS.md`
5. `MORSM_AI_LOCAL/decisions/02B.md` (última autorização humana registrada) e `MORSM_AI_LOCAL/decisions/02C.md` (quando existir)

---

## 2. Primeiro Comando Seguro de Retomada (Somente Leitura, Zero Inferência)

No PowerShell, a partir da raiz `C:\Users\leona\OneDrive\Desktop\MORSM-AI`:

```powershell
git status --short --branch; git log -n 5 --oneline; C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe -m pytest -q MORSM_AI_LOCAL\tests_local.py MORSM_AI_LOCAL\tests\test_step02bm.py MORSM_AI_LOCAL\tests\test_closing.py MORSM_AI_LOCAL\tests\test_step02bh.py MORSM_AI_LOCAL\tests\test_step02c.py MORSM_AI_LOCAL\tests\test_step02c_report.py
```

Resultado esperado antes de qualquer nova ação:
- `HEAD` em `4528027` (ou no novo commit do checkpoint 02-C, caso já tenha sido autorizado e executado).
- `234 passed` com código de saída `0`.

---

## 3. Escopo Permitido na Próxima Sessão

Somente **após** receber resposta explícita do responsável humano:

1. **Se o responsável aprovar o Passo 02-C e fornecer decisão textual:**
   - Registrar a decisão literal e os SHA-256 completos em `MORSM_AI_LOCAL/decisions/02C.md` (sem inventar assinatura ou texto).
   - Se autorizado, fazer commit Git organizado do checkpoint 02-C + transferência (`git add` seletivo, sem dados sensíveis, sem reescrever histórico).
   - Se autorizado, emitir errata/adendo versionado (sem sobrescrever originais) para H01 (`ADENDO_02C` separando `T_in`/`T_out`), H03 (`ADENDO_ANALISE_ESTATISTICA.md` `< 0,001`), H04 (`B0` na tabela de regressão do RFR), H05 ("3 casos por família") e atualizar `README.md` / `entregas/PASSO_02C/`.
2. **Se o responsável autorizar o desenho do Passo 03 (RSM):**
   - Elaborar primeiro o desenho, estimandos, potência/precisão, separação formato × conteúdo, `PROTOCOL_03.md`, testes unitários sem LLM e `protocol/FROZEN_03.json` **antes** de qualquer smoke ou inferência.
   - Seguir obrigatoriamente: testes sem IA → smoke isolado → piloto → gate de piloto → campanha → gate final → análise → revisão → STOP.

---

## 4. Limite Rígido (STOP)

- **NÃO** repetir o piloto nem as 144 tentativas do Passo 02-C.
- **NÃO** iniciar Passo 03 (RSM), misturas, otimização robusta, novos testes de Mahalanobis/kNN ou qualquer inferência de LLM sem `decisions/02C.md` e protocolo congelado.
- **NÃO** alterar nenhum arquivo em `MORSM_AI_LOCAL/runs/`, `MORSM_AI_LOCAL/data/`, `MORSM_AI_LOCAL/protocol/FROZEN_*.json`, `MORSM_AI_LOCAL/decisions/` existentes ou `Dados anteriores/`.
