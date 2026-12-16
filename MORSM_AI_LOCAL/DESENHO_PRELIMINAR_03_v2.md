# MORSM-AI — Desenho Preliminar do Passo 03 v2: RSM sob o Escopo Ampliado (Proposta Condicionada)

**Versão:** `03-preliminar-v2.0` (preserva `DESENHO_PRELIMINAR_03.md` v1 intacto)  
**Status:** **PROPOSTA METODOLÓGICA — NÃO CONGELADA E BLOQUEADA PARA EXECUÇÃO.**  
**Condicionamento obrigatório:** depende da conclusão e decisão humana sobre o Passo **02-C.1 v2** (`02C1-local-1.1.0`). Nenhum ajuste de superfície, experimento de misturas ou otimização é autorizado nesta sessão.

---

## 1. Roadmap Revisado do MORSM-AI v2 (Sem Renumerar Etapas Antigas)

| Etapa | Papel no escopo MORSM-AI v2 | Estado atual |
|---|---|---|
| **01–02-C** | Evidências fundamentais históricas de tokenização, entropia, DOE, avaliação, Mahalanobis negativo (02-B.M) e reparo (02-C). Preservadas sem reclassificação. | **HISTÓRICO / ENCERRADO** |
| **02-C.1** (`v2`) | Validar experimentalmente superioridade funcional (`F2 − F0`) e desacoplamento formato × conteúdo (`J = 72`), com eficiência econômica (`CPS_reparo`) e proxies descritivos de redundância como secundários/exploratórios. | **CONGELADO — AGUARDANDO GATE HUMANO** |
| **03 — RSM** | Modelar qualidade funcional, conformidade, recursos (`T_out`, latência), variabilidade em 3 níveis, respostas informacionais validadas (`H`, benefício marginal) e interações; identificar curvatura. | **BLOQUEADO (esta proposta)** |
| **Subestudo 03-R (opcional, pré-04)** | Validação causal de **Redundância Informacional (`RI_validada`)** via ablações pareadas randomizadas com controles positivos/negativos (preservando instruções de segurança/robustez), sem renumerar as etapas 03–10. | **PROPOSTA OPCIONAL — BLOQUEADO** |
| **04 — Misturas** | Investigar composição de informação/contexto/feedback **apenas** quando fatores genuinamente composicionais ($m_i \ge 0, \sum m_i = 1$, orçamento $B > 0$ separado de composição) forem justificáveis; não forçar mistura artificial. | **BLOQUEADO** |
| **05 — Robustez** | Avaliar ruídos de tarefa, dificuldade, sementes, variantes de prompt, contexto irrelevante e perfil operacional (estudo separado) sob distribuição alvo $\mathcal{P}_Z$. | **BLOQUEADO** |
| **06 — Otimização** | Otimização multiobjetivo sob restrições pré-especificadas de qualidade $\mathbb{P}(Q \ge Q_{\min} \mid x) \ge 1 - \alpha$, análise de covariância/sobreposição de objetivos, fronteira de Pareto com incerteza e validação de candidatos. | **BLOQUEADO** |
| **07–10** | Projetos CLI de validação independente (treino vs. externos), transferência, **MORSM-AI Static** congelado vs. **MORSM-AI Adaptive** prequencial, software/skill e artigo científico. | **BLOQUEADO** |

---

## 2. Fatores Controláveis e Desenho Experimental da RSM (Passo 03)

- **Fatores quantitativos com ≥ 3 níveis reais (curvatura identificável):**
  - $x_1$: `temperature` $\in [0,10;\; 0,70]$ (3–5 níveis; `T = 0` greedy somente como referência determinística fora do domínio contínuo estocástico).
  - $x_2$: `top_p` $\in [0,70;\; 1,00]$ (3 níveis; monitorando interação/colinearidade efetiva $T \times p$ em $T$ baixo).
  - $x_3$: `max_new_tokens` discreto/inteiro $\in \{64, 128, 192\}$ (a recalibrar após 02-C.1 para evitar censura total).
- **Fatores categóricos / políticas (NUNCA convertidos em escala artificial contínua):**
  - Política de feedback selecionada a partir do 02-C.1 (ex.: `{F0, F2}` ou política vencedora);
  - Política de normalização/extração avaliada em contraste pareado determinístico sobre a mesma saída (sem custo extra de inferência).
- **Estratégia de desenho (misto / sequencial em 2 estágios):**
  1. *Estágio 3A (triagem e teste de curvatura):* desenho fatorial + pontos centrais replicados por bloco de família para testar curvatura e estimar erro puro antes de gastar orçamento nos pontos axiais.
  2. *Estágio 3B (superfície completa + confirmação):* desenho **I-ótimo / D-ótimo blocado** ou **CCD face-centrado (`α = 1`)** respeitando fronteiras físicas ($p \le 1$, $T > 0$), reservando **pontos confirmatórios independentes** e **famílias externas inéditas**.

---

## 3. Modelagem Apropriada por Natureza da Resposta (Alinhada a MAT-25–29)

- **Respostas binárias (`S_funcional`, `S_contrato`, regressão):** GLMM binomial / logística regularizada com efeito aleatório de tarefa/família (jamais superfície normal contínua sem justificativa), avaliada por Brier/calibração e validação agrupada (LOFO).
- **Respostas contínuas positivas (`T_out`, latência):** modelo quadrático hierárquico em $\ln(Y)$ ou GLM Gamma/log com *smearing*, examinando posto, número de condição, VIF, alias, erro puro, falta de ajuste (*lack of fit*), resíduos e heterocedasticidade. `T_in` permanece separado como parcela determinística de desenho.
- **Variabilidade e respostas informacionais:** decomposição em 3 níveis ($E_F E_I \text{Var}_{\text{seed}}$, $E_F \text{Var}_I E_{\text{seed}}$, $\text{Var}_F E_I E_{\text{seed}}$); entropia ($H_{\text{raw}}$, $H_{\text{policy}}$, $D_{\text{KL}}$) e benefício marginal ($\Delta Q / \Delta R$) tratados como objetos de investigação empírica, sem assumir minimização universal de entropia.
- **Evitar sobreposição na otimização futura:** estudar a matriz de correlação/covariância entre custo total, tokens, tempo, retrabalho e `RI_validada` antes de formular o vetor multiobjetivo do Passo 06.

---

## 4. Decisões Humanas Pendentes (Somente Após Conclusão do 02-C.1)

1. Quais políticas categóricas avançam do 02-C.1 para o Passo 03 e sob qual avaliador primário congelado.
2. Ratificação das faixas de `temperature`, `top_p` e `max_new_tokens`, e opção por desenho sequencial 3A→3B vs. completo.
3. Inclusão ou não do **Subestudo 03-R** (ablação pareada causal de redundância informacional) antes do Passo 04 (Misturas).
4. Definição prospectiva de $Q_{\min}$, nível de risco $\alpha$, orçamento máximo e partição treino/validação externa do Passo 03.
