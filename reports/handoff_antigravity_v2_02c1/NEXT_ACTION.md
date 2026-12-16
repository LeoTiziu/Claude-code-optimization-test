# MORSM-AI — Próxima Ação Segura v2 (`reports/handoff_antigravity_v2_02c1/NEXT_ACTION.md`)

**Último commit Git local:** `4ba45adf060c01352493801df2ff1f84dad63708` (checkpoint 02-C encerrado + errata H01–H09 + handoff v1, sem push).  
**Protocolo congelado pronto para decisão:** `MORSM_AI_LOCAL/protocol/FROZEN_02C1.json` (`16ef1fd9d8101e8354f0f45c0328ccabeccdf187d18282cfbf377b8af7ffe0f0`).  
**Gate humano ativo (STOP):** `MORSM_AI_LOCAL/MORSM_AI_GATE_ENTRADA_02C1.md` (`AGUARDANDO APROVAÇÃO HUMANA`).

---

## 1. Primeiro Comando Seguro de Retomada (Somente Leitura, Zero Inferência)

No PowerShell, na raiz `C:\Users\leona\OneDrive\Desktop\MORSM-AI`:

```powershell
git status --short --branch; git log -n 3 --oneline; C:\Users\leona\AppData\Local\morsm_ai\venv\Scripts\python.exe -m pytest -q MORSM_AI_LOCAL\tests_local.py MORSM_AI_LOCAL\tests\test_step02bm.py MORSM_AI_LOCAL\tests\test_closing.py MORSM_AI_LOCAL\tests\test_step02bh.py MORSM_AI_LOCAL\tests\test_step02c.py MORSM_AI_LOCAL\tests\test_step02c_report.py MORSM_AI_LOCAL\tests\test_step02c1.py
```

Resultado esperado: `258 passed` (código `0`).

---

## 2. Gate Humano Exato Antes de Qualquer Nova Inferência

1. Ler `MORSM_AI_LOCAL/MORSM_AI_GATE_ENTRADA_02C1.md` (§9 — decisões sobre cenário `J=48/R=3`, contraste primário `F2−F0` e margens, piloto interno `R0`, bloco opcional de defeitos naturais).
2. Somente **após** receber aprovação explícita do responsável:
   - Gravar o texto literal em `MORSM_AI_LOCAL/decisions/02C1.md` referenciando o SHA-256 `16ef1fd9d8101e8354f0f45c0328ccabeccdf187d18282cfbf377b8af7ffe0f0`.
   - Implementar a função de invocação local de inferência em `step02c1.py` (conectando `engine.Backend` ao loop atômico com fallback CPU isolado) e recongelar se o código de `step02c1.py` for ampliado (preservando a regra de congelamento), seguindo obrigatoriamente: `testes sem IA → smoke isolado → piloto R0 → gate piloto → campanha → gate final → análise → revisão adversarial → STOP`.
3. **STOP mantido** para Passo 03 (RSM) e `git push`.
