# Decisão Humana de Escopo Científico — MORSM-AI v2 (`decisions/ESCOPO_V2.md`)

**Data do registro:** 16/12/2026  
**Origem:** declarações enviadas diretamente pelo responsável humano pelo projeto (16/12/2026) no contexto de continuidade do MORSM-AI. Reproduzidas literalmente, sem invenção de assinatura, nome, identidade ou aprovações adicionais.

---

## 1. Declarações Literais do Responsável

Declaração 1 (concordância com a ampliação do escopo científico):

> concordo com a mudança de escopo, pois só reduzir tokens não fará muito sentido, a questão é o quanto consumir, a qualidade do resultado final e o quão otimizado o processo fica sem redundâncias informacionais.

Declaração 2 (autorização de elaboração e continuidade do reajuste):

> sim pode criar e seguir o prompt para isso

---

## 2. Novo Escopo Científico Oficial (Prospectivo — MORSM-AI v2)

### Objetivo geral
Desenvolver e validar uma metodologia de otimização robusta multiobjetivo para modelos e agentes de inteligência artificial, fundamentada em planejamento de experimentos (DOE), metodologia de superfície de resposta (RSM), teoria da informação e estatística multivariada, visando maximizar a qualidade, a confiabilidade e a eficiência informacional das respostas, enquanto se minimizam o consumo desnecessário de recursos, a redundância informacional e o retrabalho.

O MORSM-AI **não é simplesmente um compressor de tokens**: busca identificar políticas de geração, contexto, avaliação e reparo que entreguem a informação e a qualidade necessárias com recursos proporcionalmente justificados.

### Pergunta central da pesquisa
Qual configuração de fatores controláveis, contexto, feedback e políticas de geração/reparo proporciona resultados de qualidade confiável com maior eficiência informacional e operacional, considerando a variabilidade entre tarefas, a incerteza estocástica e os custos de todo o processo?

### Perguntas complementares
1. Qual é o benefício marginal de acrescentar informação ou recursos a uma tarefa?
2. Quando contexto, explicações e feedback adicionais deixam de contribuir funcionalmente?
3. Em quais tipos de tarefa e níveis de dificuldade maior consumo é justificável?
4. Qual parte do custo decorre de informação útil, de formato exigido, de redundância, de falhas, de reavaliações e de retrabalho?
5. Como selecionar políticas robustas que preservem qualidade em novas tarefas e condições de ruído?

---

## 3. Preservação Histórica e Delimitação de Autorização

- **Preservação histórica inviolável:** esta ampliação de escopo é estritamente **prospectiva**. Não reescreve hipóteses, desfechos primários, classificações, testes ou decisões dos passos `01` a `02-C` (incluindo o encerramento `PASS COM RESSALVAS` do 02-C em `decisions/02C.md`, o resultado negativo encerrado de Mahalanobis/kNN pré-geração do 02-B.M, a procedência C05 por declaração e a separação da linha histórica de benchmarks de agentes no commit `86b2fc2`).
- **Autorizado por esta decisão (sem LLM):** atualização documental aditiva, adendo matemático v2, matriz de rastreabilidade, auditoria e revisão do simulador de poder, ampliação do corpus e protocolo revisado `02C1-local-1.1.0` (`J = 72`), finalização do executor com mocks e testes sem LLM, revisão do roadmap e `DESENHO_PRELIMINAR_03_v2.md`, novo handoff versionado v3 e commit Git local seletivo (sem push).
- **NÃO autorizado por esta decisão (STOP ativo):** execução de smoke com modelo real, piloto ou campanha `02-C.1` (permanecem bloqueados até aprovação explícita do Gate `MORSM_AI_GATE_ENTRADA_02C1_v2.md` e registro de `decisions/02C1.md`), execução do Passo 03 (RSM) ou etapas 04–10, reexecução do 02-C original ou `git push`.

---

## 4. Âncoras de Referência Verificadas

| Referência | Caminho / Commit | SHA-256 |
|---|---|---|
| Commit local checkpoint 02-C | Branch `main` | `4ba45adf060c01352493801df2ff1f84dad63708` |
| Decisão 02-C (`PASS COM RESSALVAS`) | `MORSM_AI_LOCAL/decisions/02C.md` | `522c68efeee05ef0b8ba82a8f16bfe99cfecd680bdf5986d749b81b14266c0c7` |
| Congelamento 02-C.1 v1 (preservado) | `MORSM_AI_LOCAL/protocol/FROZEN_02C1.json` | `16ef1fd9d8101e8354f0f45c0328ccabeccdf187d18282cfbf377b8af7ffe0f0` |
| Referencial Matemático v1.1 (preservado) | `MORSM_AI_LOCAL/MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md` | `4f5a86222dc22f585be364b59fa125271584f73a630e31eea625ff67785ebec3` |
