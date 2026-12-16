# MORSM-AI — Passo 02-C: REPORT FOR REVIEW

Relatório completo: `MORSM_AI_PASSO_02C_RELATORIO_FINAL.md`, SHA-256 `0fd8d07d719910dffd625fab0778c4ce184b88fe38d5ad76b9f17d3df35c980b`. Protocolo `02C-local-1.0.0`; perfil CUDA FP16 (sem fallback); estado computacional **COMPUTACIONAL_COMPLETO**; decisão proposta **PASS COM RESSALVAS**; revisão científica pendente.

**Gates:** entrada 18/18; piloto P01–P17 OK; final P01–P18 OK. 144/144 tentativas válidas; 0 erros de infraestrutura.

**Parte 1 (retrospectiva, sem inferência):** o avaliador histórico reproduz 4620/4620 registros gravados. Nos 780 preservados, a ampliação AST (exploratória) muda o sucesso normalizado só no código (5 de 60). Na F08, a equivalência aritmética reconhecida não vira sucesso, porque o formato continua exigido. Contra a revisão cega (555 itens), a ampliação tem FP = 0 e FN = 9. Os números do Colab (277→389, 59/60, F08 9/79/32, 61430 tokens) são reproduzidos exatamente a partir do Markdown.

**Parte 2 (reparo), por braço:**

| strategy | n | S | taxa_S | S_estrito | ND_truncamento | ND_nao_suportado | T_media | E_tokens_por_sucesso | reg_oc_qualquer | reg_oc_denominador |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | 36 | 0 | 0,000 | 0 | 0 | 0 | 0,000 | ND | 0 | 36 |
| F0 | 36 | 13 | 0,361 | 0 | 0 | 3 | 141,028 | 390,538 | 3 | 20 |
| F1 | 36 | 15 | 0,417 | 0 | 0 | 3 | 260,278 | 624,667 | 3 | 21 |
| F2 | 36 | 11 | 0,306 | 0 | 0 | 2 | 195,389 | 639,455 | 4 | 18 |
| F3 | 36 | 12 | 0,333 | 0 | 0 | 3 | 196,694 | 590,083 | 4 | 19 |

**Contrastes planejados (J = 12 casos; IC95 % bootstrap descritivo; p exato com Holm):**

- **F1−F0:** ΔS = +5,6 p.p. (IC95 % bootstrap [-22,2; +33,3]; casos +/−/0 = 4/3/5; p exato 0,859, Holm 1,000). ΔT = +119,2 tokens, dos quais +111,4 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = +7,8 tokens ([+4,0; +11,8]; exploratório, sem ajuste).
- **F2−F0:** ΔS = -5,6 p.p. (IC95 % bootstrap [-33,3; +22,2]; casos +/−/0 = 3/4/5; p exato 0,859, Holm 1,000). ΔT = +54,4 tokens, dos quais +41,7 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = +12,7 tokens ([+6,5; +19,4]; exploratório, sem ajuste).
- **F3−F0:** ΔS = -2,8 p.p. (IC95 % bootstrap [-30,6; +27,8]; casos +/−/0 = 3/4/5; p exato 1,000, Holm 1,000). ΔT = +55,7 tokens, dos quais +41,8 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = +13,8 tokens ([+7,0; +21,1]; exploratório, sem ajuste).
- **F3−F2:** ΔS = +2,8 p.p. (IC degenerado, 1 caso(s) não nulo(s): só contagens; casos +/−/0 = 1/0/11; p exato 1,000, Holm 1,000). ΔT = +1,3 tokens, dos quais +0,2 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = +1,1 tokens ([-1,5; +4,7]; exploratório, sem ajuste).
- **F1−F3:** ΔS = +8,3 p.p. (IC degenerado, 3 caso(s) não nulo(s): só contagens; casos +/−/0 = 3/0/9; p exato 0,250, Holm 1,000). ΔT = +63,6 tokens, dos quais +69,6 de entrada, que são aritméticos (o prompt é maior por desenho; por isso não se testam). ΔT_out = -6,0 tokens ([-12,0; -1,2]; exploratório, sem ajuste).

**Leitura:** sobre S, o resultado é **inconclusivo** (não nulo), com intervalos largos e sem cálculo de poder. O sucesso estrito é 0 em todas as 144 tentativas (todo sucesso exigiu retirar a cerca), então S mistura formato e conteúdo. O PASS proposto é operacional.

**Falha de formato (leitura post hoc, D60).** A classe de falha mais frequente é `invalida_sintaxe` (F0 13/36, F1 12/36, F2 16/36, F3 14/36). Das 55 respostas dessa classe, 45 têm prosa em volta de um único bloco de código, que a regra congelada não normaliza (por desenho), e 10 são um bloco cercado integral cujo conteúdo não é uma função válida (por exemplo, só `return …`), sem recuperação possível. Extraído esse bloco, passariam nos 10 testes: F0 2, F1 12, F2 14, F3 13. Há uma diferença **descritiva** na composição das falhas: em F0, 10 das 13 falhas de sintaxe são cerca integral com conteúdo inválido, contra 0 das 42 nos braços com diagnóstico, cujas falhas são quase só prosa em volta de um bloco. Com a extração, as diferenças com F0 ficariam F1-F0: +33,3 p.p. (casos +/−/0 = 7/0/5); F2-F0: +27,8 p.p. (casos +/−/0 = 5/0/7); F3-F0: +27,8 p.p. (casos +/−/0 = 5/0/7). Os dados **não distinguem** se o diagnóstico melhora o conteúdo ou se muda só o modo de falha: não há como ver o conteúdo que F0 teria produzido nas respostas sem função. **Não é efeito estimado nem resultado principal:** a extração foi escolhida depois de ver os dados (uma única variante considerada: exatamente um bloco com rótulo `python`, `py` ou sem rótulo), não é regra congelada e, por isso, não tem IC nem p. Serve só para motivar um protocolo futuro, com formato e conteúdo como respostas separadas e pré-registradas.

**Falhas e negativos:** ver §13 do relatório (todas as tentativas sem sucesso, com a classe e a resposta) e as linhas de ND. Nenhum resultado foi omitido.

**Hashes:** `decisions/02B.md` `7d787b229b189c09bb52633f6ace40b7e06abd4af3d95c36192df26b9264fa3e`; `protocol/FROZEN_02C.json` `8a21345e6f2105c8dfcf6667f136b8443adcd777884fd5c6f5f4c1278062117b`; adendo de encerramento 02-B.H `76ac15650f842e67b4ed7910f38a6a0d51a0bc15aacafea05ac9790746fb166e`.

**Caminhos:** campanha `runs/local_v1_r2/02C_cuda/`; retrospectiva `runs/local_v1_r2/02C_retro_cpu/`; gate de entrada `runs/gate_02C_v1_1/`; encerramento 02-B.H `runs/02BH_cpu/02bh_v1_encerramento/`.

**Bloqueios:** nenhum para a execução. STOP antes do Passo 03.

**Perguntas ao avaliador:** (1) Aceita a decisão proposta e as ressalvas? (2) A estratégia de diagnóstico deve entrar no Passo 03 como fator categórico, ou o volume e o conteúdo devem ser separados por desenho próprio antes? (3) A ampliação AST exploratória da parte 1 deve virar avaliador primário numa versão futura, com efeito só prospectivo? (4) O tamanho do conjunto (12 casos construídos) é suficiente para o uso pretendido, ou é preciso uma amostra de defeitos naturais?
