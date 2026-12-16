# MORSM-AI — Próxima Ação Segura v3 (`reports/handoff_antigravity_v3_escopo_v2/NEXT_ACTION.md`)

**Protocolo congelado pronto para decisão humana:** `MORSM_AI_LOCAL/protocol/FROZEN_02C1_v2.json` — SHA-256 **`aeebdc1ba266fd918612d8f650daf5961f215115eaf0834f1cb932ff136afc65`** (`02C1-local-1.1.0`).  
**Gate humano ativo (STOP):** `MORSM_AI_LOCAL/MORSM_AI_GATE_ENTRADA_02C1_v2.md` (`AGUARDANDO APROVAÇÃO HUMANA`).

## 1. Primeiro Comando Seguro de Retomada (Somente Leitura, Zero Inferência)

No PowerShell, na raiz `C:\Users\leona\OneDrive\Desktop\MORSM-AI`:

```powershell
git status --short --branch; git log -n 4 --oneline; C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe -m pytest -q MORSM_AI_LOCAL\tests_local.py MORSM_AI_LOCAL\tests\test_step02bm.py MORSM_AI_LOCAL\tests\test_closing.py MORSM_AI_LOCAL\tests\test_step02bh.py MORSM_AI_LOCAL\tests\test_step02c.py MORSM_AI_LOCAL\tests\test_step02c_report.py MORSM_AI_LOCAL\tests\test_step02c1.py MORSM_AI_LOCAL\tests\test_step02c1_v2.py
```

Resultado esperado: `264 passed` (código `0`).

## 2. Sequência Somente Após Aprovação Explícita do Gate 02-C.1 v2

1. Registrar o texto literal de aprovação em `MORSM_AI_LOCAL/decisions/02C1.md` referenciando o SHA-256 `aeebdc1ba266fd918612d8f650daf5961f215115eaf0834f1cb932ff136afc65`.
2. Executar estritamente na ordem (sem pular gates):
   - `python MORSM_AI_LOCAL\step02c1_v2.py smoke MORSM_AI_LOCAL\smoke\02C1_cuda --device cuda`
   - `python MORSM_AI_LOCAL\step02c1_v2.py generate MORSM_AI_LOCAL\runs\local_v1_r2 --device auto --pilot`
   - `python MORSM_AI_LOCAL\step02c1_v2.py evaluate MORSM_AI_LOCAL\runs\local_v1_r2\02C1_cuda`
   - `python MORSM_AI_LOCAL\step02c1_v2.py gate MORSM_AI_LOCAL\runs\local_v1_r2\02C1_cuda --pilot`
   - Somente com gate do piloto OK (sem mudança de protocolo): completar campanha (`--device auto`), `evaluate`, `gate`, `step02c1_report_v2.py`, revisão adversarial e **STOP antes do Passo 03**.
