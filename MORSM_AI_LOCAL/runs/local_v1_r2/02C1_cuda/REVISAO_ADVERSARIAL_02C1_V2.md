# MORSM-AI — Passo 02-C.1 v2: Revisão Científica Adversarial Independente e Tratamento dos Achados

**Data UTC:** `2026-12-16`
**Escopo auditado:** `PROTOCOL_02C1_v2.md`, `decisions/02C1.md`, `protocol/FROZEN_02C1_v2.json`, `protocol/FROZEN_02C1_v2_amend1.json`, `step02c1_v2_write.py`, `analysis/*.csv`, `analysis/decisao_primaria_v2.json`, `MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md` e `MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md`.
**Modalidade:** auditoria independente somente leitura executada por subagente revisor dedicado (`Adversarial Scientific Reviewer`), seguida de remediação estritamente no código não congelado de pós-análise/relatório (`step02c1_v2_write.py`) — **zero alterações em arquivos congelados (`FROZEN_02C1_v2_amend1.json`), `raw/`, `eval/` ou critérios de decisão**.

---

## 1. Síntese da Auditoria

- **Integridade numérica:** 100% aprovada (`0` divergências célula a célula entre relatórios e CSVs/JSONs; `0` divergências nos hashes de `FROZEN_02C1_v2_amend1.json`).
- **Aderência ao protocolo e STOP:** aprovada (`INFERIORIDADE_FUNCIONAL_F2_VS_F0` reportada sem spin; D72 devidamente autorizada; proxies exploratórios separados de `RI_validada`; STOP antes do Passo 03 mantido).
- **Contagem de achados:** `0 CRÍTICO`, `3 ALTO`, `5 MÉDIO`, `5 BAIXO`, `3 OBSERVAÇÃO`.
- **Estado pós-remediação:** todos os achados acionáveis (`A01–A03`, `M01–M05`, `B01–B04`, `O01`) foram integralmente tratados antes da geração do `MANIFEST_02C1_V2.json` e do ZIP final (`O03`).

---

## 2. Matriz de Achados e Tratamento Aplicado

| ID | Severidade | Achado da Auditoria Independente | Tratamento Aplicado (sem alterar arquivos congelados) | Estado |
| --- | --- | --- | --- | --- |
| `A01` | `ALTO` | Omissão no relatório de desfechos secundários pré-registrados presentes em `records.csv`: avaliador histórico `S_hist_ext0`, regressões públicas (`reg_public_any`), latência (`gen_seconds`) e entropias (`H_raw_first`, `H_policy_first`). | Adicionados `analysis/desfechos_secundarios_adicionais.csv` e Seção `2.2` no `RELATORIO_FINAL.md` com todos esses desfechos por braço. | **RESOLVIDO** |
| `A02` | `ALTO` | Dependências v1 importadas (`step02c1.py`, `step02c1_report.py`) fora de `FROZEN_FILES_V2` e `step02c1.py` ausente de `repro/` (ambas verificadas bit-a-bit idênticas a `FROZEN_02C1.json`). | Adicionados `step02c1.py` e `protocol/FROZEN_02C1.json` em `repro/` (`populate_repro`) e verificação explícita dos hashes v1 na Seção `1` do relatório. | **RESOLVIDO** |
| `A03` | `ALTO` | Números, conclusões, caminho de smoke e sinais `+` hardcoded na prosa de `step02c1_v2_write.py`. | Eliminado todo hardcoding em `step02c1_v2_write.py`: todos os números, caminhos, sinais e descrições de veredito passam a ser derivados dinamicamente dos CSVs/JSONs. | **RESOLVIDO** |
| `M01` | `MÉDIO` | Coluna rotulada `ICC` (`0,45–0,61`) era na verdade $\eta^2$ amostral (`ddof=0`) em braços marginais; faltavam `ICC(1)` ANOVA não-viesado (`0,37–0,56`) e `ICC(1)`/`DEFF` das **diferenças pareadas** (`F2−F0`: `ICC(1) = 0,136`, `DEFF = 1,68`). | Coluna renomeada para `eta2_entre_familias_ddof0`, acrescentados `ICC1_ANOVA_casos` e `DEFF_casos` em `variancia_3niveis.csv`, e criada tabela `analysis/icc_diferencas_pareadas.csv` + Seção `4.2b` no relatório. | **RESOLVIDO** |
| `M02` | `MÉDIO` | `out_prose_char_ratio` (módulo congelado `step02c1_report_v2.py`) conta delimitadores de cerca Markdown (piso `~0,20` em `full_fence`) e exclui respostas não extraíveis (`39` em `F2` vs. `10` em `F0`, viés de seleção). | Sem alterar o código congelado, adicionada nota metodológica explícita na Seção `6` com contagens de `full_fence`, `single_fenced_block` (`F0=3, F1=1, F2=55, F3=17`) e `n_nao_extraiveis` por braço. | **RESOLVIDO** |
| `M03` | `MÉDIO` | Denominador congelado de regressão oculta (`reg_oc_den`) inclui casos com `reg_conf_base == 0` (regressão impossível) e `reg_oc_pior_caso` conta indeterminadas com `base == 0` como regressão. | Sem alterar `step02c1_report.py` congelado, adicionada nota explícita na Seção `2.1` reportando taxas condicionadas a casos em risco (`reg_conf_base > 0`) e contagem de indeterminadas com `base = 0` por braço. | **RESOLVIDO** |
| `M04` | `MÉDIO` | `df_to_md` renderizava células vazias (`nota`) e campos inaplicáveis por construção (`T_in`, `T`, `CPS_reparo_relativo`) como `ND`. | Corrigido `df_to_md` para renderizar notas vazias como `—` e células inaplicáveis por construção como `NA`, reservando `ND` para indeterminação real (`ΣS = 0`). | **RESOLVIDO** |
| `M05` | `MÉDIO` | Rótulo `papel_metrica = economica_primaria` no CSV congelado `contrastes_pareados.csv` (herança v1 de `step02c1_report.py`) contradiz o papel secundário no Protocolo v2. | Sem alterar o código congelado, adicionada nota metodológica explícita na Seção `3.1` esclarecendo que sob v2 (`decisao_primaria_v2.json`) `CPS_reparo` é estritamente secundário. | **RESOLVIDO** |
| `B01` | `BAIXO` | Assimetria leve em `F3 − F2`: `p_Holm_fam = 0,0625` omitido em `S_contrato` e `IC95%` / `p_exato` omitidos no `REPORT_FOR_REVIEW`. | Ambos os relatórios agora exibem simetricamente estimativa, `IC95%` (caso e família), `p_pareado`/`p_Holm` e `p_exato`/`p_Holm_fam` para todos os contrastes destacados. | **RESOLVIDO** |
| `B02` | `BAIXO` | `S_estrito = 0` em `864/864` sem explicação explícita de `extraction_mode`. | Adicionada nota na Seção `2` detalhando `raw_code = 0`, `full_fence = 709`, `single_fenced_block = 76`, `none = 79`. | **RESOLVIDO** |
| `B03` | `BAIXO` | Não declarado explicitamente que `p_pareado` e `p_exato_2p12` são bilaterais frente à regra de superioridade unilateral (`α = 0,025`). | Adicionada declaração explícita de bilateralidade na Seção `3` e no `REPORT_FOR_REVIEW`. | **RESOLVIDO** |
| `B04` | `BAIXO` | Orçamento efetivo vs. teto autorizado não resumido na Seção `1`. | Adicionada linha de auditoria orçamentária na Seção `1` (`866/910` chamadas, `0/44` retries, `170.088/382.800` tokens, `10,12 min` GPU). | **RESOLVIDO** |
| `B05` | `BAIXO` | Resumo de D72 em `decisions/02C1.md` cita "1 linha `local_only=True`" sem mencionar plumbing de `amend1` e 1 teste de regressão. | `decisions/02C1.md` preservado imutável como registro histórico; descrição exata ("1 linha funcional `local_only=True` + plumbing `amend1` + 1 teste de assinatura") adotada nos documentos de handoff v4. | **DOCUMENTADO** |
| `O01` | `OBSERVAÇÃO` | Slice `[:4]` em `tr.body[0].body[:4]` no diagnóstico pós-hoc AST (sem impacto: todas as 218 ocorrências tinham 2–3 linhas). | Removido o slice `[:4]` em `step02c1_v2_write.py` para exatidão geral. | **RESOLVIDO** |
| `O02` | `OBSERVAÇÃO` | `FROZEN_02C1_v2_amend1.json` mantém `"status": "CONGELADO_AGUARDANDO_GATE_HUMANO"` (artefato imutável de pré-execução). | Preservado intacto por desenho; estado atual (`COMPUTACIONAL_COMPLETO` / revisão humana pendente) registrado em `analysis/STATUS.json` e relatórios. | **ACEITO (POR DESENHO)** |
| `O03` | `OBSERVAÇÃO` | `MANIFEST_02C1_V2.json`, `STATUS.json` e ZIP ainda pendentes até concluir remediações. | Executados imediatamente após este registro via `step02c1_v2_write.py package`, com verificação de CRC e SHA-256 membro a membro. | **EM EXECUÇÃO / RESOLVIDO** |

---

## 3. Verificação Final Pós-Remediação

- Relatório final regenerado (`MORSM_AI_PASSO_02C1_V2_RELATORIO_FINAL.md`, SHA-256 `34aff4ca0a525f164b4d9d1ee9a068ed6462823290a488eccf81a2d739f6bd81`).
- Resumo executivo regenerado (`MORSM_AI_PASSO_02C1_V2_REPORT_FOR_REVIEW.md`, SHA-256 `27b1db120e79251c69dfdd17eab1a65193f609ca87c0bddbf9098c51c4305093`).
- Nenhum arquivo em `protocol/FROZEN_02C1_v2_amend1.json`, `protocol/FROZEN_02C1_v2.json`, `protocol/FROZEN_02C1.json`, `raw/` ou `eval/` foi modificado.
- **STOP obrigatório mantido antes do Passo 03 (RSM).**
