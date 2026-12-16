# MORSM-AI — Referencial matemático, extensão 1.1 (Passo 02-B.M): Mahalanobis, atipicidade e risco preditivo

**Versão:** 1.1-ext-02BM — 16/12/2026 · **Estende:** `MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md` (SHA-256 `0d9c19f6e2b2e353de6574249716cc7816e7fc744e6280edca5870ef34aa7c53`, não modificado) · **Natureza:** documento vivo, versionado. Uma futura revisão cria 1.2 sem apagar esta.

> Esta extensão detalha a observação **[OPCIONAL]** de MAT-07.3 (distância de Mahalanobis para domínio de aplicabilidade) e acrescenta as formulações do protocolo `MORSM_AI_PASSO_02BM_PROTOCOLO_MAHALANOBIS.md`. As identidades (§§ M01–M03 e a derivação de M06) são matemática; os estimadores, limiares, critérios e as aplicações futuras são escolhas empíricas sujeitas a revisão. O resultado do 02-B.M sobre esses métodos está no relatório da etapa; esta extensão não afirma que eles funcionam.

## Classificação e índice

| Código | Conteúdo | Classe | Uso |
|---|---|---|---|
| MAT-M01 | Padronização, covariância, $D_E^2$, $D_M^2$, espectro e condicionamento | [BASE] identidade; [P02B.M] escolhas | 02-B.M |
| MAT-M02 | Shrinkage de Ledoit–Wolf | [P02B.M] | 02-B.M |
| MAT-M03 | PCA ($T_r^2$, $Q_r$), kNN e diagnóstico pós-geração | [BASE]/[P02B.M] | 02-B.M |
| MAT-M04 | Limiares empíricos fora da amostra e atipicidade | [P02B.M] | 02-B.M |
| MAT-M05 | Seleção de candidatos por maximin Mahalanobis | [PROPOSTA] | Passos 03–04 |
| MAT-M06 | Robustez elipsoidal (pior caso da média condicional) | [BASE] derivação; [PROPOSTA] uso | Passos 05–06 |
| MAT-M07 | Monitoramento Static/Adaptive por $D^2$ e $T^2$ | [PROPOSTA] | Passos 08–09 |

Unidades: $T_{in}$ em tokens; $H_{raw,1}$ em bits; $p_{max}$ e margem adimensionais (probabilidades). Todas as distâncias abaixo são adimensionais (espaço padronizado).

## MAT-M01 — Padronização e geometria

Referência de treino com $n$ linhas (uma por variante de prompt, nunca uma por geração repetida) e $p$ atributos. Para o atributo $j$:

$$u_j=\frac{x_j-\bar x_{j,\mathrm{tr}}}{s_{j,\mathrm{tr}}},\qquad s_{j,\mathrm{tr}}=\Big[\tfrac1n\textstyle\sum_i(x_{ij}-\bar x_{j,\mathrm{tr}})^2\Big]^{1/2}\ \ (\text{ddof}=0).$$

Atributo com $s_{j,\mathrm{tr}}\le 10^{-12}\max(1,|\bar x_{j,\mathrm{tr}}|)$ é constante na referência e sai (registrado). Covariância das variáveis padronizadas (com ddof = 0 ela é a matriz de correlação de Pearson):

$$S=\frac1n\sum_{i=1}^n(u_i-\bar u)(u_i-\bar u)^{\mathsf T}.$$

$$D_E^2=\lVert u-\bar u\rVert_2^2,\qquad D_M^2=(u-\bar u)^{\mathsf T}S^{-1}(u-\bar u).$$

Espectro $S=V\Lambda V^{\mathsf T}$, $\lambda_1\ge\dots\ge\lambda_p$; posto; $\kappa_2=\lambda_1/\lambda_p$; $\log\det S$. $D_M^2$ é calculada por Cholesky e `solve`, nunca por inversão explícita; é **ND** se $S$ não for definida positiva ou $\kappa_2>10^8$. A pseudoinversa só entra como sensibilidade, com o posto declarado. Spearman não é covariância e não substitui $S$.

Propriedades usadas nos testes: $D_M^2=D_E^2$ quando $S=I$; $D_M^2$ é invariante a transformação afim invertível $x\mapsto Ax+b$ aplicada à referência e à consulta (o shrinkage não tem essa invariância); $D^2\ge0$ e $D^2=0$ no centro. **A distância não é probabilidade de acerto.**

## MAT-M02 — Ledoit–Wolf

$$S_{LW}=(1-\lambda)S+\lambda\,\frac{\operatorname{tr}S}{p}\,I,\qquad 0\le\lambda\le1,\qquad D_{LW}^2=(u-\bar u)^{\mathsf T}S_{LW}^{-1}(u-\bar u).$$

Implementação: `sklearn.covariance.LedoitWolf(assume_centered=True)` sobre $U-\bar u$ da referência; o teste confere a identidade acima com erro ≤ 1e−12. Registrar $\lambda$, espectro de $S_{LW}$, $\kappa_2$ e o resíduo relativo de `solve`. A otimalidade assintótica do estimador supõe observações independentes; as quatro variantes de uma instância não são, portanto o 02-B.M avalia a sensibilidade por instância e família e não reivindica otimalidade. OAS é alternativa de diagnóstico, nunca escolhida pelo conjunto externo.

## MAT-M03 — PCA, vizinhança e diagnóstico pós-geração

Escores $a=V^{\mathsf T}(u-\bar u)$. Com todos os componentes não degenerados,

$$D_M^2=\sum_{j=1}^p\frac{a_j^2}{\lambda_j}\quad(\text{identidade conferida em teste}).$$

Com $r$ = menor $k$ cuja variância acumulada no treino é ≥ 0,90: $T_r^2=\sum_{j\le r}a_j^2/\lambda_j$ e $Q_r=\sum_{j>r}a_j^2$. Se $r=p$, $Q_r\equiv0$ e não discrimina. kNN: média das distâncias euclidianas padronizadas aos 5 vizinhos da referência, excluindo os da mesma instância da consulta.

Diagnóstico pós-geração (separado, descritivo): por célula variante × temperatura, $(\bar T_{out},\ \overline{H}_{policy},\ \text{taxa de truncamento},\ \text{taxa de sucesso normalizado})$. Uma distância que contém sucesso ou truncamento **não** prediz esses mesmos desfechos.

## MAT-M04 — Limiares e atipicidade

Para $x\sim\mathcal N_p(\mu,\Sigma)$ com parâmetros conhecidos, $D_M^2\sim\chi^2_p$. Isso **não** se aplica a parâmetros estimados, a estimadores regularizados, a referências pequenas ou a dados não normais. O 02-B.M usa quantis empíricos 0,90/0,95/0,99 de escores **fora da amostra** da própria referência de treino (`GroupKFold(5)` por instância dentro do treino); 0,95 é o limiar descritivo principal e 0,99 é só sensibilidade. Sem promessa de cobertura, de taxa de alarme falso ou de equivalência com a carta $T^2$ de Hotelling. Ser de família externa é **proxy** de novidade, não rótulo de fora da distribuição.

**Abstenção seletiva** (retrospectiva). Com limiar $q$ aprendido no treino, aceitar se $D^2\le q$:

$$c(q)=\frac{n_{\text{aceitos}}}{n},\qquad R(q)=\frac{1}{n_{\text{aceitos}}}\sum_{i\,\in\,\text{aceitos}}(1-y_i)\quad(\text{ND se }n_{\text{aceitos}}=0).$$

Risco de falha ($1-\hat p$) e risco de erro de classificação ($1-|2\hat p-1|$) são escores distintos e não se confundem.

**Predição com termo de distância** (feature determinística dos atributos de C, sem informação nova):

$$\operatorname{logit}(p_i)=\beta_0+\beta^{\mathsf T}w_i+\beta_D D_i^2,\qquad p_i=\frac{1}{1+\exp[-(\beta_0+\beta^{\mathsf T}w_i+\beta_D D_i^2)]}.$$

Métricas (definidas em MAT-07.3): $BS=n^{-1}\sum(\hat p_i-y_i)^2$, $BSS=1-BS_{\text{modelo}}/BS_{\text{ref}}$, log loss, AUC (ND sem uma das classes), AP com prevalência, ECE em bins fixos. Toda referência, padronização, PCA e vizinhança é reajustada dentro de cada treino, inclusive nos folds internos da escolha de hiperparâmetros.

## MAT-M05 — Seleção de candidatos (Passos 03–04) [PROPOSTA, não executada]

$$\max_{A\subseteq\mathcal C,\ |A|=m}\ \min_{i\ne j\in A}\sqrt{(x_i-x_j)^{\mathsf T}\Sigma^{-1}(x_i-x_j)}.$$

Comparar, com o mesmo orçamento $m$, região, replicação, blocos e modelo: seleção aleatória, maximin euclidiano, maximin Mahalanobis e D/I-ótimo. Em DOE têm prioridade o posto completo, $\det(X^{\mathsf T}X)$, a variância de predição $\sigma^2 f(x)^{\mathsf T}(X^{\mathsf T}X)^{-1}f(x)$ e o erro fora da amostra; maximin não garante estimabilidade de uma superfície. $\Sigma$ dos candidatos é estimada sem desfechos e congelada. Em misturas, $\sum_j m_j=1$ torna $\Sigma$ singular: usar $q-1$ coordenadas ortonormais de contraste, ou ilr apenas com composições estritamente positivas e tratamento de zeros justificado; nunca inverter diretamente a matriz de todas as proporções.

## MAT-M06 — Robustez elipsoidal (Passos 05–06) [BASE: derivação; PROPOSTA: uso]

Ruídos contínuos $z$ com centro $\mu_z$ e $\Sigma_z$ SPD; região $\mathcal U_\rho=\{z:(z-\mu_z)^{\mathsf T}\Sigma_z^{-1}(z-\mu_z)\le\rho^2\}$. Se $Y(x,z)=f(x)+a(x)^{\mathsf T}(z-\mu_z)+\varepsilon$, com ruído centrado e $\varepsilon$ independente de média zero: $E[Y\mid x]=f(x)$ e $\operatorname{Var}(Y\mid x)=a(x)^{\mathsf T}\Sigma_z a(x)+\sigma_\varepsilon^2$.

**Derivação.** Escreva $z-\mu_z=\Sigma_z^{1/2}v$; então $z\in\mathcal U_\rho\iff\lVert v\rVert\le\rho$, e $a^{\mathsf T}(z-\mu_z)=(\Sigma_z^{1/2}a)^{\mathsf T}v$. Por Cauchy–Schwarz, $|(\Sigma_z^{1/2}a)^{\mathsf T}v|\le\lVert\Sigma_z^{1/2}a\rVert\,\lVert v\rVert\le\rho\sqrt{a^{\mathsf T}\Sigma_z a}$, com igualdade em $v^\*=\pm\rho\,\Sigma_z^{1/2}a/\lVert\Sigma_z^{1/2}a\rVert$ (se $a\ne0$; se $a=0$ o termo é nulo). Logo

$$\max_{z\in\mathcal U_\rho}E[Y\mid x,z]=f(x)+\rho\sqrt{a(x)^{\mathsf T}\Sigma_z a(x)},\qquad \min_{z\in\mathcal U_\rho}E[Y\mid x,z]=f(x)-\rho\sqrt{a(x)^{\mathsf T}\Sigma_z a(x)}.$$

(Conferido numericamente em `tests/test_step02bm.py::test_ellipsoid_worst_case_formula`, apenas como identidade.) Os extremos valem para a média condicional, não para o erro residual, que é ilimitado. Se a região real intersecta o elipsoide com outras restrições, as expressões são limites, não necessariamente atingíveis. Para resposta binária com logit linear no ruído, a pior probabilidade vem da sigmoide monotônica aplicada ao menor logit; com termos quadráticos, o subproblema é próprio. $\rho$ é calibrado em ruídos operacionais medidos; a covariância dos quatro atributos pré-geração **não** é, automaticamente, a covariância dos ruídos. Ruídos categóricos (família) entram como cenários explícitos. A região de incerteza ($z$) não é a região experimental de decisão ($x$).

## MAT-M07 — Static e Adaptive (Passos 08–09) [PROPOSTA]

Monitorar $D^2$ contra uma referência congelada (hash da média, da covariância e do limiar). Distância individual não é a estatística $T^2$ de Hotelling com limites de controle das fases I/II; estes exigem pressupostos próprios. A versão Adaptive só atualiza média e covariância com lotes verificados, com controle de drift, validação, rollback e sem usar famílias de teste; o Static nunca é recalibrado em silêncio. Comparar o custo do monitoramento com o benefício operacional.

## Implementação e testes de referência (02-B.M)

`step02bm.py`: `Geometry` (M01–M03), `inner_oof`/`Ref` (M04), `Features`/`fit_predict` (pipeline aninhado), `m08_tables` (risco–cobertura). `tests/test_step02bm.py`: identidade, diagonal, correlacionado, invariância afim, não negatividade, PCA = forma quadrática, fórmula LW, colinearidade, mal condicionamento, atributo constante, IQR nulo, kNN, elipsoide, vazamento, métricas.

## Referências citadas pelo protocolo de autoridade

Listadas como aparecem em `MORSM_AI_PASSO_02BM_PROTOCOLO_MAHALANOBIS.md` §14; os metadados **não foram conferidos** em fonte primária nesta etapa (pendência de verificação antes de qualquer uso em artigo):

- Ledoit, O.; Wolf, M. (2004). A well-conditioned estimator for large-dimensional covariance matrices. *Journal of Multivariate Analysis*, 88(2), 365–411. doi:10.1016/S0047-259X(03)00096-4.
- Lee, K.; Lee, K.; Lee, H.; Shin, J. (2018). A Simple Unified Framework for Detecting Out-of-Distribution Samples and Adversarial Attacks. NeurIPS 31.
- NIST/SEMATECH e-Handbook of Statistical Methods, seção 6.5.4.3.3.
- Documentação do scikit-learn, `LedoitWolf` (versão local 1.9.1).
