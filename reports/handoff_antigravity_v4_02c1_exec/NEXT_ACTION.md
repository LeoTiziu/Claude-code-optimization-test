# NEXT ACTION — Parada Obrigatória (STOP) e Decisão Humana Pós-02-C.1 v2

**STATUS ATUAL:** **STOP OBRIGATÓRIO ATIVO.** Nenhuma execução do Passo 03 (RSM) ou nova inferência LLM deve ser iniciada sem autorização explícita do responsável científico.

---

## 1. Documentos para Revisão Humana Imediata

1. Resumo executivo: `MORSM_AI_LOCAL/runs/local_v1_r2/02C1_cuda/MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md`
2. Relatório científico completo: `MORSM_AI_LOCAL/runs/local_v1_r2/02C1_cuda/MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md`
3. Revisão adversarial independente e remediações: `MORSM_AI_LOCAL/runs/local_v1_r2/02C1_cuda/REVISAO_ADVERSARIAL_02C1_V2.md`
4. Pacote completo de evidências (ZIP verificado, `2.654` membros): `MORSM_AI_LOCAL/runs/local_v1_r2/02C1_cuda/MORSM_AI_PASSO_02C1_V2_EVIDENCIAS.zip`

---

## 2. Decisões Humanas Necessárias Antes do Próximo Passo

1. **Encerramento formal do Passo 02-C.1 v2:** validar o parecer científico do resultado negativo genuíno (`INFERIORIDADE_FUNCIONAL_F2_VS_F0`, `−13,43 p.p.`) e registrar a decisão em `MORSM_AI_LOCAL/decisions/02C1_encerramento.md` (ou adendo em `decisions/02C1.md`).
2. **Commit Git local seletivo (opcional):** autorizar commit local (sem `git push`) dos artefatos de execução do 02-C.1 v2 e do handoff v4 (mantendo `Dados anteriores/`, `MORSM_AI_LOCAL_PACOTE.zip` e `.pytest_cache/` fora do Git).
3. **Direção científica para o Passo 03 (RSM) ou estudo intermediário:** diante da evidência de que em `Qwen2.5-Coder-1.5B-Instruct` o feedback (`F1/F2/F3`) degradou conformidade estrutural (`invalida_estrutura` >2×) e texto natural (`F2`) induziu verborragia/truncamento (`F3` JSON compacto superou `F2` em `S_extraivel`, `T_out` e `CPS`), decidir entre:
   - *(Opção A)* Redesenhar o contrato estrutural/prompt de feedback (ou testar modelo/escala adicional) antes de otimizar RSM sobre `F2/F3`;
   - *(Opção B)* Reajustar o desenho preliminar `DESENHO_PRELIMINAR_03_v2.md` incorporando `F0` e `F3` (JSON compacto) sob os novos achados empíricos, com novo congelamento e gate humano;
   - *(Opção C)* Conduzir ablação controlada de redundância informacional (Subestudo `03-R`) para validar `RI_validada` separadamente de formatação.
