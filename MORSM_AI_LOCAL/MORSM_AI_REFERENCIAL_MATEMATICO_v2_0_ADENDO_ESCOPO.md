# MORSM-AI — Referencial Matemático v2.0 (Adendo de Escopo: Eficiência Informacional, Redundância e Otimização Robusta Multiobjetivo)

**Versão:** `MAT-v2.0-adendo-escopo` · **Data:** 16/12/2026  
**Autorização:** `MORSM_AI_LOCAL/decisions/ESCOPO_V2.md`  
**Preservação:** não altera `MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md`, `v1_1.md` (`4f5a8622...`), `EXTENSAO_02BM.md`, `ADENDO_02C.md` (`3267cbee...`) nem `ADENDO_02C_rev1.md` (`68490780...`). Todos os itens abaixo recebem classificação epistêmica explícita (`identidade de medida`, `método testado`, `hipótese prospectiva` ou `proposta não testada`).

---

## 1. Estrutura Probabilística e Unidades de Observação (MAT-24)

Seja:
- $i \in \mathcal{I}$ uma **tarefa** amostrada (ou estruturada por bloco/família $f(i) \in \mathcal{F}$ e nível de dificuldade $d(i)$) da população-alvo $\mathcal{P}_{\text{task}}$;
- $x \in \mathcal{X}_{\text{viável}}$ o vetor de **fatores controláveis / política** (combinando parâmetros quantitativos de geração e políticas categóricas de contexto, feedback, extração e reparo);
- $z \in \mathcal{Z}$ as **condições de ruído** com distribuição operacional alvo $\mathcal{P}_Z$ (complexidade, classe de defeito, variações de contexto/prompt, ruído irrelevante, e perfil operacional quando separado em estudo próprio);
- $r \in \{1, \dots, R\}$ a **semente estocástica** condicionada à mesma tarefa $i$ (repetição de geração, nunca confundida com nova tarefa independente);
- $k \in \{1, \dots, K_{ir}(x)\}$ o índice da **chamada ao LLM** dentro da trajetória de solução da tarefa $i$ (geração inicial, diagnósticos, retentativas, reparos).

**Distinção obrigatória de níveis:** (1) *chamada* $(i, x, r, k)$; (2) *tentativa de reparo isolada* (como no 02-C e 02-C.1, $K=1$ sobre defeito dado); (3) *tarefa completa* $(i, x, r)$; e (4) *pipeline completo* (incluindo geração inicial, avaliação determinística, extração e todas as retentativas até sucesso ou parada).

---

## 2. Vetor de Respostas Candidatas e Regras de Medição (MAT-25)

| Dimensão | Medidas candidatas | Classe epistêmica | Regras e limites |
|---|---|---|---|
| **Qualidade funcional** | $S_{\text{funcional}} \in \{0,1\}$, fração de testes ocultos aprovados, $Q \in [0,1]$ quando validado | Identidade de medida / método testado (02-C.1) | Testes ocultos independentes nunca expostos à geração; análise por intenção de tratar sobre todas as tentativas planejadas (inclusive falhas e não extraíveis). |
| **Conformidade** | $S_{\text{contrato}}, S_{\text{estrito}}, S_{\text{extraivel}} \in \{0,1\}$ | Identidade de medida | Desacopladas de $S_{\text{funcional}}$; não confundir conteúdo correto com contrato de saída. |
| **Confiabilidade** | $P(Q \ge Q_{\min} \mid x)$, $R_{\text{conf,any}}$, $R_{\text{conf,pior\_caso}}$, taxa de falha | Hipótese prospectiva / proposta | Limiar $Q_{\min}$, risco $\alpha$ e população definidos prospectivamente antes da coleta. |
| **Recursos** | $T_{\text{in}}, T_{\text{out}}, T_{\text{pipeline}}$, latência (s), energia (J), custo monetário (\$) | Identidade de medida | Contagem por chamada sem dupla contagem; grandezas não observadas (ex.: energia local sem wattímetro, API em modelo local) registradas como **`ND`**. |
| **Retrabalho** | Número de chamadas adicionais $K-1$, tentativas até sucesso/parada, regressões $R_{\text{count}}$, custo acumulado | Identidade de medida / proposta | Contabilizar todas as tentativas falhas, reparos e avaliações; nunca filtrar só sucessos. |
| **Eficiência econômica** | $\text{CPS}_{\text{reparo}}$, $\text{CPS}_{\text{pipeline}}$, custo por tarefa resolvida | Identidade de medida | Sempre **razão de somas** ($\sum T / \sum S$), nunca média de razões individuais; denominador zero = **`ND`**; distinguir tokens, tempo e dinheiro. |
| **Informação** | $H_{\text{raw}}, H_{\text{policy}}, H_{\text{cond}}$, surpresa $S_{\text{tok}}$, $D_{\text{KL}}$, informação mútua $I(\cdot;\cdot)$ | Identidade (quando logits disponíveis) / hipótese | Precisar suporte, máscara, base logarítmica (bits), distribuição (crua vs. pós-filtro) e instante; não confundir baixa entropia/confiança com verdade funcional. |
| **Redundância informacional** | Proxies descritivos (repetição $n$-gramas, proporção de prosa) vs. $\text{RI}_{\text{validada}}$ (ablação causal) | Proxies: descritivo exploratório; $\text{RI}_{\text{validada}}$: **proposta não testada** | Proxy lexical não prova ausência de contribuição; validação exige ablação pareada controlada (§4). |

**Regra anti-agregação arbitrária:** não combinar qualidade, conformidade, tokens e redundância em um escore escalar único sem justificar escalas, unidades, pesos, direção e análise de sensibilidade.

---

## 3. Contabilidade Rigorosa de Recursos e Custo por Sucesso (MAT-26)

**Identidade de medida (sem dupla contagem):**
$$T_{\text{pipeline}}(i, x, r) = \sum_{k=1}^{K_{ir}(x)} \Big( T_{\text{in},k}(i, x, r) + T_{\text{out},k}(i, x, r) \Big)$$
onde $T_{\text{in},k}$ já inclui template, contexto e eventual feedback da chamada $k$ (tokens de feedback isolado são meramente descritivos e nunca somados novamente), e $T_{\text{out},k}$ inclui o token EOS conforme convenção congelada.

- Se uma chamada inicial ($k=0$) for compartilhada entre múltiplos braços de reparo, sua atribuição deve ser explicitada (separando $T_{\text{reparo}}$ de $T_{\text{pipeline}} = T_{\text{init}} + T_{\text{reparo}}$).
- Operações determinísticas locais (extração, parser AST, execução de testes, normalização) consomem tempo de CPU ($t_{\text{eval}}$) e eventualmente energia, mas **0 tokens de LLM**; mensuram-se separadamente.
- **Eficiência por sucesso (identidade de medida):**
  $$\widehat{\text{CPS}}_{\text{pipeline}}(x) = \frac{\sum_{i=1}^{J}\sum_{r=1}^{R} T_{\text{pipeline}}(i,x,r)}{\sum_{i=1}^{J}\sum_{r=1}^{R} S_{\text{final}}(i,x,r)}, \qquad \text{ND se } \sum_{i,r} S_{\text{final}}(i,x,r) = 0$$
  Sob desenho de tentativa única ($K=1$, como no 02-C.1), a razão populacional correspondente é $\text{CPS}(x) = \mathbb{E}[T(x)] / \mathbb{P}(S(x)=1)$, satisfazendo a **identidade de razão relativa entre políticas $a$ e $b$**:
  $$\frac{\text{CPS}(a)}{\text{CPS}(b)} = \frac{\mathbb{E}[T(a)] / \mathbb{E}[T(b)]}{\mathbb{P}(S(a)=1) / \mathbb{P}(S(b)=1)}$$
  *(Verificada em planejamento para $02\text{-C.1}$: com $\mathbb{E}[T_{F2}]/\mathbb{E}[T_{F0}] \approx 195/141 \approx 1,383$ e $p_0 = 0,40$, o equilíbrio ocorre em $p_2 \approx 0,5532$, e redução $\ge 10\%$ em CPS exige $p_2 \ge 0,6147$, isto é, $\Delta S \ge +21,47\text{ p.p.}$ sob esses valores de cenário).*

---

## 4. Redundância Informacional (`RI`): Conceito e Operacionalização em Fases (MAT-27)

**Definição operacional (constructo dependente da tarefa — proposta não testada):** dado um contexto e contrato $(i, x)$, um segmento de informação $\omega$ é considerado **informacionalmente redundante** se sua remoção $\mathcal{A}_{-\omega}(x)$ não produz queda relevante de qualidade funcional, segurança, completude ou confiabilidade (dentro de margem pré-especificada $\delta_Q > 0$), nem piora relevante de custo/risco:
$$\mathbb{E}\big[Q(\mathcal{A}_{-\omega}(x)) - Q(x)\big] \ge -\delta_Q \quad \wedge \quad \mathbb{E}\big[R_{\text{falha}}(\mathcal{A}_{-\omega}(x)) - R_{\text{falha}}(x)\big] \le \delta_R$$

### 4.1 Quatro loci distintos de redundância
1. **$\text{RI}_{\text{in}}$ (entrada/contexto/prompt):** instruções duplicadas, exemplos supérfluos, contexto irrelevante.
2. **$\text{RI}_{\text{fb}}$ (feedback):** diagnósticos repetitivos ou campos que não alteram a correção (ex.: todos os 4 testes em `F1` vs. primeiro contraexemplo em `F2`/`F3`).
3. **$\text{RI}_{\text{out}}$ (saída):** prosa explicativa fora do contrato, comentários ou código morto repetitivo.
4. **$\text{RI}_{\text{op}}$ (operacional):** chamadas, retentativas ou reavaliações repetidas que não aumentam a probabilidade acumulada de resolução.

### 4.2 Protocolo de operacionalização em 2 fases
- **Fase 1 (02-C.1 — proxies descritivos determinísticos, estritamente exploratórios):**
  - Calculáveis sem LLM e congelados antes da coleta: razão de repetição lexical de 3-gramas na saída (`out_trigram_repeat_ratio`), proporção de caracteres fora do bloco extraído (`out_prose_char_ratio`), e sobrecarga relativa de tokens de feedback (`fb_overhead_ratio = (T_in - T_in,F0)/T_in,F0`).
  - **Restrição estrita:** não alteram o objetivo primário (`S_funcional`), não definem seleção de amostra e **nunca** provam ausência de contribuição semântica isoladamente.
- **Fase 2 (etapa futura de ablação pareada — proposta não testada):**
  - Ablações pareadas e randomizadas por tarefa com **controles positivos** (remoção de informação deliberadamente redundante) e **controles negativos** (remoção de requisito essencial), avaliadas com testes ocultos independentes e ICs.
  - **Salvaguarda de segurança:** repetições necessárias à segurança, verificação, recuperação, focalização ou robustez **não devem ser penalizadas automaticamente**.

---

## 5. Teoria da Informação e Benefício Marginal da Informação (MAT-28)

- **Grandezas informacionais (quando logits completos estão disponíveis — identidade condicional ao modelo):**
  - Entropia de Shannon pré-filtro $H_{\text{raw}}(t) = -\sum_{v \in \mathcal{V}_{\text{map}}} p_{\text{raw}}(v) \log_2 p_{\text{raw}}(v)$ (bits);
  - Entropia pós-política $H_{\text{policy}}(t)$ (após temperatura $T$, `top_k`, `top_p`);
  - Surpresa realizada $S_{\text{tok}}(t) = -\log_2 p(y_t)$; divergência $D_{\text{KL}}(p_{\text{policy}} \| p_{\text{raw}})$ (distorção informacional do filtro);
  - Proibição explícita: não substituir entropia preditiva por frequência empírica de palavras como se fossem equivalentes, nem presumir que minimizar $H$ maximiza qualidade.
- **Benefício marginal de recursos/informação (hipótese prospectiva — exige contraste experimental controlado):**
  Para dois níveis controlados $x^{(2)}$ vs. $x^{(1)}$ com $\Delta R = \mathbb{E}[T(x^{(2)}) - T(x^{(1)})] > 0$:
  $$\widehat{\text{MB}}(x^{(2)} : x^{(1)}) = \frac{\widehat{\Delta Q}(x^{(2)} : x^{(1)})}{\widehat{\Delta R}(x^{(2)} : x^{(1)})}$$
  com IC por bootstrap pareado por caso (e `ND` se $\widehat{\Delta R} \le 0$). A identificação causal exige alocação experimental de níveis de informação/orçamento (não regressão observacional sobre o comprimento gerado pela própria resposta).

---

## 6. Formulação Matemática da Otimização Robusta Multiobjetivo Futura (MAT-29 — Proposta não testada)

Para os Passos 05–06 futuros (não executada nesta etapa), após seleção de respostas por análise de correlação/covariância (evitando dupla contagem quando custo total $C$ já incorpora tokens, tempo e retrabalho):
$$\min_{x \in \mathcal{X}_{\text{viável}}} \Big[\; \mathbb{E}_Z[T_{\text{pipeline}}(x, Z)],\; \mathbb{E}_Z[\text{RI}_{\text{validada}}(x, Z)],\; \mathbb{E}_Z[\text{Retrabalho}(x, Z)],\; \text{Var}_Z(Q(x, Z)),\; -\mathbb{E}_Z[Q(x, Z)] \;\Big]$$
$$\text{sujeito a} \quad \mathbb{P}_Z\big(Q(x, Z) \ge Q_{\min} \mid x\big) \ge 1 - \alpha, \qquad x \in \mathcal{X}_{\text{viável}}$$
- Se $Q \in \{0,1\}$ (binária), a restrição reduz-se diretamente a $\text{LCL}_{1-\alpha}\big(\mathbb{P}(S_{\text{funcional}}=1 \mid x)\big) \ge Q_{\min}$ usando limite conservador de validação/predição.
- **Sem suposição de convexidade global:** não assumir convexidade da fronteira de Pareto nem existência automática de solução viável; reportar ausência de solução se nenhuma política satisfizer $Q_{\min}$.

---

## 7. Produtos Finais do Projeto (MAT-30 — Planejamento Futuro)

1. **MORSM-AI Static:** política congelada $(x^*, \text{extrator}^*, \text{avaliador}^*, \text{limites}^*)$ identificada por SHA-256 e validada em tarefas/famílias externas inéditas sem retuning.
2. **MORSM-AI Adaptive:** política $\pi(w_i)$ que adapta fatores/contexto/estratégia segundo covariáveis observáveis pré-geração $w_i$, avaliada de forma estritamente prequencial (prever → observar → atualizar), contabilizando custo total de adaptação e comparada diretamente contra `Static` (sem nunca alterar `Static`).
3. **Software/skill auditável, pacote de evidências e artigo científico:** relatando resultados positivos, negativos, inconclusivos e limitações sem prometer ganhos prévios à validação.
