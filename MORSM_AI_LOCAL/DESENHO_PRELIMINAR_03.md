# MORSM-AI — Desenho Preliminar do Passo 03: Metodologia de Superfície de Resposta (RSM)

**Status:** **PROPOSTA METODOLÓGICA PRELIMINAR — NÃO CONGELADA E NÃO AUTORIZADA PARA EXECUÇÃO.**  
**Condicionamento obrigatório:** depende integralmente da conclusão e decisão humana sobre o Passo **02-C.1** (`PROTOCOL_02C1.md`), que ainda aguarda gate humano. **Nenhuma inferência, ajuste de superfície ou congelamento (`PROTOCOL_03.md` / `FROZEN_03.json`) foi realizado nesta sessão.**  
**Sequência preservada:** `02-C (encerrado) → 02-C.1 (gate pendente) → 03 RSM (este documento) → 04 Misturas → 05 Robustez → 06 Otimização → 07 Projetos CLI → 08 Transferência → 09 Static/Adaptive → 10 Artigo`.

---

## 1. Propósito Científico do Passo 03 (RSM)

O Passo 03 visa modelar a superfície de resposta entre **fatores de controle quantitativos fisicamente controláveis** (com ≥ 3 níveis reais para identificar curvatura) e **fatores categóricos de política** (tratados por contrastes e interações, jamais convertidos artificialmente em escalas contínuas), quantificando simultaneamente desempenho funcional, aderência de formato, consumo de tokens, variabilidade e regressão sob ruído de tarefas e sementes.

---

## 2. Fatores de Controle Propostos (Quantitativos × Categóricos)

### 2.1 Fatores quantitativos contínuos / ordinais fisicamente controláveis (≥ 3 níveis)

| Código | Fator | Tipo físico | Faixa proposta preliminar | Níveis candidatos (≥ 3 para curvatura) | Cuidados de degeneração e fronteira |
|---|---|---|---|---|---|
| $x_1$ | Temperatura (`temperature`, $T$) | Contínuo | $[0,10;\; 0,70]$ (ou $[0,05;\; 0,65]$) | 3–5 níveis (ex.: `0,10`, `0,30`, `0,50`, `0,70` + ponto central `0,40`; `T = 0` greedy mantido apenas como braço de referência determinístico separado, fora do domínio estocástico contínuo) | Em $T \to 0$, a distribuição colapsa para política pontual ($H = 0$) e a variância intra-semente zera (descontinuidade na superfície). |
| $x_2$ | Núcleo de amostragem (`top_p`, $p$) | Contínuo | $[0,70;\; 1,00]$ | 3 níveis efetivos (ex.: `0,70`, `0,85`, `1,00`) | Em $p = 1,00$, o filtro de núcleo é inativo; em $T$ muito baixo, $p$ torna-se quase inerte porque o token top-1 já supera $p$ (forte interação $T \times p$ e risco de colinearidade efetiva do suporte). |
| $x_3$ | Teto de geração (`max_new_tokens`, inteiro) | Inteiro (discreto) | $[64;\; 192]$ (a recalibrar após 02-C.1) | 3 níveis inteiros (ex.: `64`, `128`, `192`) | Resposta truncada gera censura à direita; não é variável estritamente contínua, mas admite parametrização quadrática em escala centrada se houver ≥ 3 níveis sem censura total. |

- **Observação sobre `top_k`:** não recomendado no mesmo arranjo inicial com `top_p` para evitar interação redundante de truncamento de suporte (`top_k = 0` mantido desativado, salvo decisão contrária).

### 2.2 Fatores categóricos / de política (NUNCA tratados como contínuos)

- **Política de diagnóstico/feedback ($c_1$):** selecionada a partir do resultado do **02-C.1** (ex.: `{F0, F2}` ou `{F0, melhor política vencedora do 02-C.1}`). **Proibido converter `F0–F3` em variável contínua de comprimento**, pois volume e conteúdo informacional diferem qualitativamente.
- **Política de contrato/normalização ($c_2$):** comparada deterministicamente sobre a mesma saída (contraste pareado de avaliador: contrato estrito vs. extração controlada `02C1-extract-1.0.0`), sem multiplicar o número de chamadas de LLM.

---

## 3. Escolha de Desenho Experimental (Em vez de CCD Clássico Ingênuo)

Como o espaço combina 3 fatores quantitativos (incluindo 1 inteiro com fronteira natural $p \le 1$) e 1 fator categórico de política de feedback + blocos de famílias/casos:

- **Desenho candidato principal:** **Desenho I-ótimo ou D-ótimo blocado/misto** (ou **Box–Behnken / CCD face-centrado (`α = 1`)** restrito ao domínio físico $[0,10; 0,70] \times [0,70; 1,00] \times \{64, 128, 192\}$ cruzado com a política categórica selecionada após 02-C.1).
  - **Por que `α = 1` (face-centrado) ou I-ótimo em vez de CCD rotacional (`α > 1`)?** Pontos axiais com $\alpha > 1$ violariam limites físicos ($p > 1,0$ ou $T \le 0$).
  - **Pontos centrais e replicação:** incluir ≥ 3–5 réplicas no ponto central por bloco de família para separar **erro puro** de **falta de ajuste (*lack of fit*)**.
  - **Desenho sequencial em 2 estágios (recomendado):**
    1. *Estágio 3A (triagem / curvatura):* fatorial fracionado ou $2^3$ + pontos centrais + política categórica para verificar se há curvatura significativa antes de gastar orçamento nos pontos axiais.
    2. *Estágio 3B (superfície completa + confirmação):* complementar pontos axiais somente se o teste de curvatura justificar modelo quadrático, preservando **pontos confirmatórios independentes** fora da grade de ajuste e **famílias de validação externa** nunca usadas no ajuste.

---

## 4. Respostas Separadas e Modelagem Estatística Apropriada

Nenhuma resposta binária será modelada como superfície quadrática normal contínua sem justificativa rigorosa. Todas as respostas abaixo são pré-registradas separadamente:

| Resposta | Escala / Natureza | Família de modelo proposta | Diagnósticos obrigatórios |
|---|---|---|---|
| $Y_1$: `S_funcional` | Binária (por tentativa) / proporção por caso | **GLMM binomial / logística regularizada** com efeito aleatório de caso/família (evitando predições fora de $[0, 1]$ e tratando separação completa) | Calibração (Brier/ECE), validação agrupada por família (LOFO), ausência de extrapolação |
| $Y_2$: `S_contrato` / `S_estrito` | Binária | GLMM binomial separado de $Y_1$ (desacoplando formato e conteúdo) | Mesmos diagnósticos de $Y_1$ |
| $Y_3$: `T_out` e `T_total` | Positiva assimétrica (contagem de tokens) | Modelo quadrático hierárquico em $\ln(T_{out})$ ou GLM Gamma/log com retransformação por *smearing* de Duan; `T_in` mantido separado como componente determinístico de prompt | Posto, número de condição, VIF, resíduos, heterocedasticidade, erro puro vs. falta de ajuste |
| $Y_4$: Variabilidade intra-caso ($s^2_{T}$, $s^2_S$) | Positiva assimétrica | Modelo em $\ln(s^2 + \epsilon)$ ou regressão de dispersão (base direta para o Passo 05 de Robustez) | Decomposição em 3 níveis: $E_F E_I \text{Var}_{\text{seed}}$, $E_F \text{Var}_I E_{\text{seed}}$, $\text{Var}_F E_I E_{\text{seed}}$ |
| $Y_5$: Regressão funcional (`reg_conf_any`, pior caso) | Binária / proporção | Análise binomial + sensibilidade de pior caso | Denominadores e seleção pós-tratamento declarados |
| $Y_6$: `CPS_reparo` e custo ponta a ponta | Razão de somas ($\Sigma T / \Sigma S$) | Derivado das predições conjuntas / bootstrap por caso (`ND` quando $\Sigma S = 0$) | Separar tokens, latência e grandezas `ND` (energia/monetário) |
| $Y_7$: Entropia (`H_raw_first`, `H_policy_first`) e latência | Contínua | **Objeto de investigação descritiva/explicativa**, sem assumir minimização universal de entropia | Relatar distribuição crua vs. filtrada e unidade em bits |

---

## 5. Mapeamento de Ruídos ($Z$) e Preparação para Robustez / Otimização (Passos 05–06)

- **Ruídos amostrados/controlados no experimento:** semente de amostragem (`seed`), classe de defeito, família e dificuldade da tarefa (amostradas em blocos estratificados).
- **Ruídos observáveis/externos futuros (Passo 05):** comprimento/ruído irrelevante de contexto, variantes de redação do prompt, perfil de hardware/precisão (somente em estudo separado, nunca misturado).
- **Formulação multiobjetivo robusta (apenas preparatória — execução somente no Passo 06):**
  $$\min_{x \in \mathcal{X}_{\text{viável}}} \Big(\mathbb{E}[T(x, Z)],\; \text{Var}_Z[T(x, Z)],\; \mathbb{E}[R_{\text{conf}}(x, Z)]\Big) \quad \text{s.a.} \quad \text{LCL}_{95\%}\big(\mathbb{E}[S_{\text{funcional}}(x, Z)]\big) \ge Q_{\min}$$
  onde $Q_{\min}$ (restrição mínima de qualidade) **deve ser pré-especificada antes de coletar dados**, usando limite conservador de validação/predição (não apenas média pontual) e relatando ausência de solução viável caso nenhuma região satisfaça $Q_{\min}$.
- **Separação Static × Adaptive (Passo 09 futuro):**
  - *Desenvolvimento / Ajuste RSM* → famílias de treino;
  - *Confirmação independente (MORSM-AI Static congelado)* → pontos confirmatórios + famílias externas inéditas;
  - *MORSM-AI Adaptive* → avaliação estritamente prequencial em tarefas novas, contabilizando integralmente o custo de atualização e drift, sem nunca alterar o Static.

---

## 6. Decisões Humanas Indispensáveis Antes de Finalizar `PROTOCOL_03.md` e `FROZEN_03.json`

O Passo 03 permanece **BLOQUEADO** até que, após a conclusão do **02-C.1**, o responsável decida explicitamente:

1. **Resultado do 02-C.1:** quais políticas categóricas (`F0`, `F2`, ou outra) avançam para o Passo 03, e sob qual avaliador primário congelado.
2. **Faixas exatas dos fatores quantitativos:** ratificação das faixas de `temperature`, `top_p` e `max_new_tokens` (e se `T = 0` greedy entra como referência fora da superfície).
3. **Estratégia sequencial vs. desenho completo:** optar por Estágio 3A (triagem + curvatura) antes de 3B, ou desenho face-centrado/I-ótimo completo de uma vez.
4. **Restrição mínima pré-especificada de qualidade ($Q_{\min}$):** valor numérico de qualidade funcional mínima aceitável para a futura região viável (não escolher após ver resultados).
5. **Orçamento máximo de execuções e divisão de famílias (treino RSM vs. confirmação externa):** número de famílias/casos dedicados ao ajuste e número reservado exclusivamente para confirmação independente.
