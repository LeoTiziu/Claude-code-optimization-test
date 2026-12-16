# MORSM-AI — Parecer Científico Pós-Reajustes (`reports/handoff_antigravity_v2_02c1/SCIENTIFIC_REVIEW_CURRENT_STEP.md`)

**Data:** 16/12/2026 · **Etapa encerrada:** Passo 02-C (`PASS COM RESSALVAS`, formalizado em `decisions/02C.md`)  
**Próxima etapa em gate:** Passo 02-C.1 (`02C1-local-1.0.0`, `AGUARDANDO APROVAÇÃO HUMANA`)  
**Etapa bloqueada:** Passo 03 (RSM — apenas proposta preliminar em `DESENHO_PRELIMINAR_03.md`)

---

## 1. O que é Evidência Consolidada (Preservada sem Reclassificação)

1. **Passo 02-C local (`02C_cuda`, 144/144):** integridade computacional confirmada; `S` primário permanece **inconclusivo** (`p_Holm = 1,000` em todos os 5 contrastes, `S_estrito = 0/144`, acoplamento formato × conteúdo).
2. **Auditoria retrospectiva (`02C_retro_cpu`):** 4.620/4.620 reproduzidos, 780 preservados auditados, ampliação AST exploratória com FP=0 e FN=9 na amostra enriquecida de 555 itens (C05 por declaração de revisor único).
3. **Decomposição de tokens (`ADENDO_02C_rev1`):** `ΔT_in` é aritmético de desenho (sem inferência); `ΔT_out` é exploratório (`+7,8` a `+13,8` tokens em F1–F3 vs. F0); Friedman bruto em `T` é `p = 3,549 × 10⁻⁷` (`< 0,001`).
4. **Decisões negativas mantidas intactas:** Mahalanobis pré-geração (02-B.M) permanece encerrado como negativo; nenhuma mistura com a linha histórica de benchmarks de agentes (`86b2fc2`).

## 2. O que é Hipótese Prospectiva (A Testar em 02-C.1, Não Resultado)

1. **Sinal exploratório D60 recalculado com exatidão:** `CPS_ph` exato `F0 = 338,4667`, `F1 = 347,0370`, `F2 = 281,3600`, `F3 = 283,2400` (`F2` vs `F0 = −16,8722%`). Isso é estritamente pós-hoc e **não prova redução futura de custo**.
2. **Hipótese 02-C.1:** em 48 tarefas novas (`8 famílias × 6 defeitos`), feedback compacto (`F2`) + extração segura pré-registrada (`extract_controlled_v1`) desacopla conteúdo de formato e testa falseavelmente se há ganho de eficiência econômica sob não inferioridade (`δ_NI = −5 p.p.`).
3. **Achado crítico do planejamento de poder (`step02c1_power.py`):** com `T_F2 / T_F0 ≈ 1,383` e `p0 = 0,40`, o ponto de equilíbrio (*break-even*) de `CPS_reparo` exige `ΔS_funcional ≥ +15,3 p.p.`. Em `J = 48, R = 3`, a precisão em `ΔS_funcional` é sólida (`±10,6 p.p.`, poder `79%–91%` para `+20` a `+25 p.p.`), mas a largura do IC95% de `CPS_reparo` permanece `±22%–29%` — limitação exposta abertamente ao responsável no Gate 02-C.1 antes de gastar qualquer inferência.
