# MORSM-AI — Passo 02-B.M: diagnóstico multivariado por Mahalanobis

**Versão proposta:** 02BM-local-1.0.0 | **Natureza:** estudo complementar exploratório retrospectivo | **Data:** 16/12/2026

## 0. Prompt executivo para Claude Code

Atue como engenheiro científico e estatístico do MORSM-AI. Implemente e execute exclusivamente o Passo 02-B.M, localmente, a partir dos resultados reais do Passo 02-B. Não faça novas gerações de LLM, não refaça as 4620 gerações, não altere o corpus, os avaliadores históricos ou o protocolo congelado e não inicie 02-C, RSM, misturas ou otimização contínua. O objetivo é avaliar se a distância de Mahalanobis acrescenta capacidade diagnóstica e preditiva à informação já disponível, inclusive para detectar extrapolação e reconhecer casos em que o agente deveria se abster de usar uma estratégia otimizada.

Leia `CLAUDE.md`, `README.md`, o referencial matemático, `PROTOCOL_02B.md`, o relatório final local do 02-B e o parecer `MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md`. Localize a campanha real e seus arquivos brutos. Faça as correções derivadas obrigatórias do parecer anterior em adendo separado (não modificar evidência primária); caso alguma não possa ser concluída, explicite a pendência. Registre a solicitação do responsável para executar 02-B.M em `decisions/02BM.md`, sem inferir autorização para 02-C.

Crie um protocolo de implementação congelado antes de calcular os novos resultados, testes unitários, análise reproduzível e relatórios. A aprovação desta etapa depende de integridade e transparência, não de Mahalanobis superar os métodos concorrentes. As escolhas de método descritas neste arquivo são propostas prospectivas para esta **reanálise**, não pré-registro do experimento original. Não altere critérios depois de observar os resultados. Registre qualquer desvio e preserve a análise original. Encerre após gerar os arquivos para revisão humana.

## 1. Evidências de partida e rastreabilidade

Campanha de referência `local_v1_r2/02B_cuda`, Qwen2.5-Coder-1.5B-Instruct, RTX 5070 Laptop, FP16. O relatório local recebido, denominado `MORSM_AI_PASSO_02B_RELATORIO_FINAL(1).md` no upload, tem SHA-256 `9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42`. O protocolo `PROTOCOL_02B.md` tem SHA-256 `d7cfe20c65435104014cf404ebae23ec89e62a3fd9eb5d12b2a859d8ade2fd75`. O inventário do relatório registra `records.csv` com SHA-256 `d67a2bc7f7675d3279437cc6fc9efe87cfed442ede5572904b2ec7dfb6ad736f`. Compare o arquivo local correspondente; divergências de exportação/análise exigem reconciliação documentada, não substituição silenciosa.

| Bloco | Gerações | Uso em 02-B.M |
|---|---:|---|
| pres | 720 | desenvolvimento |
| dev_new | 1440 | desenvolvimento |
| ext_test | 960 | teste retrospectivo externo |
| cap | 1440 | excluído do primário; diagnóstico pareado opcional |
| code | 60 | excluído do primário; domínio funcional diferente |
| Total | 4620 | auditoria de origem |

Primário: 3120 gerações, 78 instâncias, 312 variantes de prompt. Desenvolvimento: 2160 gerações = 6 famílias × 9 instâncias × 4 variantes × 2 temperaturas × 5 sementes; 216 variantes e 432 células variante–temperatura. Externo: 960 = 4 famílias × 6 instâncias × 4 variantes × 2 temperaturas × 5 sementes; 96 variantes e 192 células. Famílias F01C, F04, F07, F08, F10, F12 e X01–X04. Teto 96, top-p 1, top-k desativado. Não confundir células, variantes, instâncias, famílias e réplicas.

No relatório anterior: Spearman H_raw_first × pmax = −0,91; pmax × margin = 0,96; H_raw_first × sucesso normalizado = −0,63. O modelo C com pré-geração falhou no teste externo para as três respostas. F08 apresentou 1/360 sucessos normalizados e concentrou 92/97 truncamentos do desenvolvimento. Estes fatos motivam o estudo, mas não comprovam que Mahalanobis é útil. As quatro famílias externas já foram examinadas; **nenhum resultado nesta etapa constitui nova confirmação externa independente**.

## 2. Objetivos e hipóteses de trabalho

- H1: as características pré-geração têm covariância relevante e a regularização melhora o condicionamento numérico.
- H2: distância multivariada identifica perfis atípicos, inclusive eventualmente F08, sem pressupor que eles necessariamente falham.
- H3: Mahalanobis acrescenta valor preditivo ao modelo C, superior a alternativas de complexidade semelhante, especialmente no LOFO.
- H4: distâncias elevadas podem sinalizar erro de predição e permitir uma política de abstenção com menor risco entre os casos aceitos.
- H5: a geometria multivariada pode justificar um estudo futuro de seleção de candidatos, regiões de incerteza e monitoramento do MORSM-AI Static/Adaptive.

H1–H4 são investigáveis com os dados existentes, H5 é somente uma proposta futura. Hipóteses negativas, resultados inconclusivos e degradações são entregáveis válidos. Não definir F08 como anomalia verdadeira nem excluir seus dados do primário.

## 3. Dados, unidades e prevenção de vazamento

Localizar `records.csv`, `raw/*.json`, manifestos, planos e arquivos de predição (`analysis/pred_folds.csv`, `analysis/pred_reliability.csv`, previsões individuais se existirem). O Markdown compacto não contém os quatro atributos de entrada necessários (comprimento e três características probabilísticas); não reconstruir valores de gráficos, correlações ou médias. Se dados faltarem, tentar recuperar de artefatos já salvos (logits ou diagnósticos); se não existirem, emitir BLOCKED_DATA e parar sem nova inferência. Não usar teacher forcing/CE, alvo, gabarito, respostas, texto gerado ou qualquer informação pós-geração para predição pré-geração.

Auditar os 4620 run_id, hashes, contabilidade de tokens, perfil computacional, blocos, campos, níveis, chaves e duplicatas. Extrair tabelas:

1. `prefix_features.csv`: chave família + instância + estilo + contrato, hash do prefixo/IDs (quando disponível), `prompt_tokens`, `H_raw_first`, `pmax`, `margin`. Esperados 312 registros, 216 treino e 96 externo. Registrar prefixos textualmente/idênticos entre chaves; se houver duplicata cruzando folds, manter no mesmo grupo ou reportar impossibilidade de replicar split antigo e aplicar sensibilidade sem vazamento. Testar invariância dos atributos nas dez gerações da variante (duas T, cinco sementes), inclusive T_in exato e H_raw_first conforme tolerância histórica 1e−5 bits; pmax/margin tolerância numérica definida antes de rodar, proposta 1e−6. Se falhar, investigar definição pré vs pós-filtro, não promediar silenciosamente.
2. `cell_outcomes.csv`: 624 células variante–temperatura, com n=5, taxas binárias, médias de custo e variabilidade (ddof explicitado).
3. `generation_outcomes.csv`: 3120 gerações, labels congelados `success`, `normalized_success`, `truncated` e demais campos. Não reinterpretar ND como erro semântico; para sucesso operacional demonstrado, ND elegível permanece não sucesso segundo protocolo. Classificações revisadas do 02-C não entram aqui.

A estimação geométrica usa uma linha por variante, não dez linhas repetidas. Agrupar por instância (todas as variantes e sementes juntas); generalização por família. Em regressão por geração, a repetição serve para estimar probabilidade de sucesso, não para aumentar n de tarefas independentes. Reportar pesos iguais por família e por instância (primário balanceado), micro/macro e cobertura. Sem imputação de atributos essenciais na análise primária. ND e número excluído por motivo. Sem misturar GPU e CPU. A análise trabalha em CPU e não carrega o modelo.

## 4. Referencial matemático a implementar

### MAT-M01 — Padronização e geometria

Vetor primário $x=(T_{in},H_{raw,1},p_{max},margem)^T$; sensibilidade apenas atributos informacionais (últimos três). Média e desvio padrão estimados somente na referência de treinamento; $u_j=(x_j-\bar x_{j,tr})/s_{j,tr}$, com ddof=0. Variável constante é removida usando exclusivamente treino e registrada. Não usar Spearman como matriz de covariância; usar covariância de valores (Pearson nas variáveis padronizadas com convenção compatível).

$$S=\frac1n\sum_{i=1}^n(u_i-\bar u)(u_i-\bar u)^T.$$

Distância euclidiana padronizada ao centro: $D_E^2=\|u-\bar u\|_2^2$.

$$D_M^2=(u-\bar u)^TS^{-1}(u-\bar u).$$

Calcular autovalores, posto, número de condição $\kappa_2=\lambda_{max}/\lambda_{min}$ quando definida, e log-determinante. Para matriz SPD usar Cholesky/solve, nunca `inv` desnecessária. Convencional: marcar ND se singular ou $\kappa>10^8$ (limiar numérico proposto); pseudoinversa apenas sensibilidade, indicando rank e perda de direções. Não interpretar distância absoluta isoladamente como probabilidade de acerto.

### MAT-M02 — Regularização Ledoit–Wolf

$$S_{LW}=(1-\lambda)S+\lambda\frac{\operatorname{tr}(S)}{p}I,\qquad 0\le\lambda\le1.$$
$$D_{LW}^2=(u-\bar u)^TS_{LW}^{-1}(u-\bar u).$$

Usar `sklearn.covariance.LedoitWolf` com centragem explícita consistente; registrar shrinkage, espectro, condição e precisão da solução. As variantes de uma instância são dependentes, logo não reivindicar otimalidade assintótica do estimador neste corpus; avaliar sensibilidade por instância/família. Comparar com OAS opcional, não usar o externo para escolher regularização.

### MAT-M03 — PCA, vizinhos e diagnóstico pós-geração

Decomposição $S=V\Lambda V^T$, scores $a=V^T(u-\bar u)$; com todos os componentes não degenerados $D_M^2=\sum_j a_j^2/\lambda_j$. Testar equivalência numérica com a forma quadrática. PCA pré-geração (somente quatro atributos) ajustada no treino; comparar score de espaço retido $T_r^2=\sum_{j\le r}a_j^2/\lambda_j$ e resíduo $Q_r=\sum_{j>r}a_j^2$, r menor inteiro que atinge 90% da variância no treino. Se r=p, Q=0 e sem discriminação. Comparar kNN: distância média aos 5 vizinhos euclidianos padronizados, evitando vizinhos da própria instância na avaliação de treino; na regressão, kNN como feature é apenas sensibilidade com exclusão da instância de consulta também no treino. Sem usar PCA anterior que contém desfechos.

Diagnóstico pós-geração separado: vetor por célula com média de T_out, H_policy_mean, taxa de truncamento e taxa de sucesso normalizado. Ajustar referências descritivas (LW, variáveis constantes tratadas); 432 células dev, 192 externas. Não tratar distância que inclui sucesso/truncamento como preditor desses mesmos resultados. PCA e gráficos pós-geração são diagnóstico de comportamento, não validação.

### MAT-M04 — Limiares e atipicidade

Para normal multivariada com parâmetros populacionais conhecidos, $D_M^2\sim\chi_p^2$. Não assumir essa distribuição para nossos dados, estimadores regularizados ou referências pequenas. Usar percentis empíricos 90/95/99 de scores **fora da amostra** calculados no treinamento por validação agrupada por instância; 95% é limiar descritivo principal, 99% instável e apenas sensibilidade. Para cada fold externo, recalcular quantis apenas com treinamento, registrar tamanhos efetivos e possíveis diferenças entre tamanhos de referência internos e finais. Sem promessa de cobertura formal, false alarm ou equivalência com carta Hotelling. Como sensibilidade, avaliar quantis por família, LOFO interno quando viável, sem misturar escalas de métodos. Reportar proporções sinalizadas, medianas, IQR e distribuições por família, sem estabelecer categorias clínicas de risco.

## 5. Matriz dos experimentos e análises

| ID | Execução | Resultado esperado (entregável, não direção do efeito) |
|---|---|---|
| M01 | Euclidiana padronizada | distâncias de referência |
| M02 | Mahalanobis convencional | distâncias e condicionamento |
| M03 | Ledoit–Wolf | distâncias e estabilidade |
| M04 | PCA pré-geração e kNN | comparação de geometria e vizinhança |
| M05 | Perfis por família e detecção exploratória de novidade | boxplots, percentis, taxa de sinalização |
| M06 | Associação com sucesso, truncamento e custo | análises agregadas e dentro de famílias |
| M07 | Modelos A/B/C/D e alternativas | predições fora de amostra e métricas |
| M08 | Risco seletivo/erro preditivo | curvas risco–cobertura e simulação de abstenção |
| M09 | Diagnóstico F08 | LOFO F08, perfis e sensibilidades |
| M10 | Robustez da referência | exclusão de família, estabilidade de scores, pesos e atributos |

M05: a distinção entre famílias de desenvolvimento e externas é um proxy de novidade, não rótulo verdadeiro de OOD. Comparar held-out de instâncias dev vs externos usando a mesma referência dentro de cada fold de desenvolvimento; não usar observações que entraram no ajuste como grupo ID de comparação. Reportar AUC exploratória de discriminação de origem e taxa acima do limiar, se calculáveis; agregar por fold/família sem contar a repetição dos externos como novos dados. O teste principal preditivo externo usa treino completo dev e externo congelado. O fato de uma família ser externa não implica estar fora da distribuição das características.

M06: correlacionar scores OOF com taxas de sucesso/truncamento e custo por variante (média das temperaturas, balanceada) e por célula/temperatura, mantendo a agregação. Spearman, dispersões, curvas por quantis, contrastes dentro de família e bootstrap por instância. Para custo, usar tokens observados, não duração sem censura. Não atribuir causalidade. Na análise F08, distinguir pré-geração de pós-geração e sucesso operacional de erro semântico, e comparar com demais famílias sem ocultar extremos.

## 6. Predição — ablação sem vazamento

Reproduzir A/B/C do protocolo anterior com mesmos splits, dados, features, escala, pesos e grade de regularização logística; comparar diferenças numéricas com relatório histórico e justificar desvios. B: tokens de entrada, estilo, contrato, temperatura; C: B + H_raw_first, pmax, margem. A: prevalência do treino. D_LW: C + D_LW², candidato principal pré-especificado. D_E: C + D_E²; D_M: C + D_M² se estável; D_PCA: C + T² e Q (secundário); D_kNN: C + score kNN (secundário). Controle adicional C_quad: C + termos quadráticos/interações dos quatro atributos contínuos (regularização L2, padronização no treino). Ele ajuda a verificar se o ganho vem de qualquer não linearidade, não especificamente da geometria de covariância. D não cria informação nova, pois usa transformação determinística dos atributos de C.

$$\operatorname{logit}(p_i)=\beta_0+\beta^T w_i+\beta_D D^2_i,$$
$$p_i=\frac{1}{1+\exp[-(\beta_0+\beta^Tw_i+\beta_D D_i^2)]}.$$

Respostas: normalized_success (primária), success e truncated (secundárias). Sem variáveis pós-geração e sem family ID como feature preditiva; família/instância usadas para agrupamento. Não usar SMOTE, oversampling, ou pesos de classe no primário, pois alteram interpretação das probabilidades. Se treino tiver classe única, usar baseline constante e marcar modelo logístico não estimável; sem inventar AUC.

Esquemas:
- CV por instância: GroupKFold(5), mantendo todas as variantes e gerações da instância juntas.
- LOFO: seis famílias dev, uma família inteira retida em cada fold.
- Externo retrospectivo: todo dev → X01–X04; nunca usar externo no ajuste, escolha de método ou threshold. Dados já vistos motivam a hipótese, portanto não confirmatório.

**Pipeline aninhado obrigatório:** cada fit interno deve ajustar padronizador, PCA/covariância/referência de vizinhos apenas nos prefixos únicos do treino interno, gerar a feature distância para treino e validação e ajustar o modelo logístico no treino. Ajustar regularização C∈{0.01,0.1,1,10} por log loss na CV agrupada interna conforme protocolo original; tie-break determinístico (menor C). Para o fold externo refazer todo pipeline no treino externo; gerar scores de treino em relação à referência daquele fit e scores de teste em relação à mesma referência. Essa inclusão do próprio ponto na referência para treino paramétrico é permitida e explicitada; avaliar sensibilidade com distâncias leave-one-instance-out no treino, calibrando a diferença de tamanhos de referência e mantendo todo procedimento aninhado. Para limiares, usar scores de treino fora da amostra, não distâncias in-sample. Não pré-calcular distância global para depois fazer CV. Prevenir contaminação inclusive dentro da busca de hiperparâmetros.

Salvar ids de treino/teste por fold, hash das referências, médias, escalas, matrizes, espectros, shrinkage, C, coeficientes e probabilidades por run_id. Teste metamórfico: alterar os atributos/labels de holdout não pode alterar objetos ajustados no treino. Conferir cada run_id possui uma previsão OOF por modelo/esquema/resposta elegível. Registrar divergências de baseline em vez de esconder.

## 7. Métricas, incerteza e critérios de decisão

$$BS=\frac1n\sum_i(\hat p_i-y_i)^2,\quad BSS=1-\frac{BS_{modelo}}{BS_{referência}}.$$
$$LL=-\frac1n\sum_i[y_i\ln\hat p_i+(1-y_i)\ln(1-\hat p_i)].$$

Calcular AUC pooled e por família, macro e cobertura de AUC definida; PR-AUC/AP com prevalência explícita (especialmente truncamento), Brier, log loss (clipping apenas numérico declarado), ECE em bins fixos [0,.1,...,1], curvas de confiabilidade com contagem por bin, intercepto/inclinação de calibração quando estimáveis. Não atribuir AUC=0,5 quando uma classe falta. Calcular métricas por instância e família, micro/macro com denominadores e N efetivo. ECE e inclinação são instáveis com poucos eventos; reportar ND e motivos. Truncamento externo contém apenas três eventos, todos concentrados em uma família: sem conclusão geral de capacidade discriminativa.

Intervalos exploratórios: B=2000 bootstrap pareado por instância dentro de família, seed 20261231, preservar todos tratamentos e sementes; mesmas amostras para diferenças de métricas. Explicitar que bootstrap de predições fixas condiciona aos ajustes e às famílias observadas, não mede plenamente incerteza de treinamento. Se viável, sensibilidade refazendo pipeline dentro de bootstrap de grupos (sem externo no ajuste); reportar falhas e custo. LOFO por família, sensibilidades leave-family-out, não interpretar intervalo como garantia para novas famílias. Sem p-valores de milhares de réplicas como independentes. Se testes múltiplos exploratórios forem realizados, separar família de hipóteses e ajustar Holm; foco em efeitos e incerteza.

**Critério candidato para D_LW, congelar antes dos cálculos:** para sucesso normalizado, em CV por instância e LOFO, BS(D_LW) ≤ BS(C)−0,01, BS(D_LW)<BS(A), BS(D_LW)<BS(B) e AUC(D_LW) ≥ AUC(C)+0,02. Reportar LL/AP/calibração, ganhos vs D_E e C_quad (não declarar vantagem específica de Mahalanobis se empatar/perder). No externo retrospectivo aplicar os mesmos critérios e reportar resultados sem ajuste. Se cumprir os três esquemas: PROMISSOR PARA CONFIRMAÇÃO, não validado. Se não cumprir: NÃO DEMONSTRADO ou DIAGNÓSTICO APENAS conforme evidência. Intervalos cruzando zero indicam incerteza, não equivalência. Nenhum modelo é autorizado para produção aqui. O critério antigo A/B/C permanece intacto.

Para truncamento e eventos raros, não exigir redução absoluta 0,01 quando matematicamente inviável. Como regra secundária nova e exploratória, reportar BSS relativo a A/B/C quando BS_ref>0, LL, AP, quantidade de eventos e cobertura; sem gate positivo de transferência para eventos raros. Não reinterpretar a reprovação anterior por trocar o critério.

## 8. M08 — Incerteza preditiva e abstenção

Avaliar se distância OOF está associada ao erro quadrático $(\hat p-y)^2$, log loss individual e falha operacional. Primário: modelo C congelado por fold; comparar scores D_LW, D_E, kNN e confiança predita (para erro de classificação, $1-|2\hat p-1|$; para risco de falha, $1-\hat p$). Não confundir os dois riscos.

Para limiar q aprendido no treino, aceitar se $D^2\le q$; reportar cobertura $c(q)=n_{aceitos}/n$, risco seletivo $R(q)=\sum_{aceitos}(1-y_i)/n_{aceitos}$, erro de Brier seletivo, taxa de falha entre rejeitados, total de sucessos rejeitados e custos observados. Se n_aceitos=0, risco ND. Construir curvas risco–cobertura com quantis de treino (50,60,70,80,90,95,99,100; também aceitar todos explicitamente) e comparar a coberturas semelhantes, sem otimizar no teste. AUC para falha se ambas classes presentes. Reportar resultados por família e condição, custos da extração de features (os logits já existiam; prefill futuro não é custo zero), tempo de scoring CPU, sem alegar economia de tokens de política não executada.

Exemplo futuro de política, NÃO executar: caso atípico, escolher estratégia conservadora ou validação adicional; contabilizar custo de fallback e possíveis perdas. A análise retrospectiva somente mede qualidade/custo observados dos casos aceitos/rejeitados, não resultados contrafactuais de reencaminhamento. Não rejeitar F08 automaticamente.

## 9. M09/M10 — Sensibilidades e robustez

F08: referência treino sem F08 para avaliá-la por LOFO; comparar mediana e quantis, distância pré e pós separadas, erro preditivo, distribuição por estilo/contrato. Não usar F08 no treino para definir limiar que a avalia. Análise primária inclui F08 onde pertencer ao treino. Repetir diagnóstico com exclusão de cada família (ajuste e avaliação separados), somente três atributos informacionais, padronização robusta por mediana/IQR quando não degenerada, e pesos/referências alternativos por instância quando desbalanceado. Medir estabilidade de ranking (Spearman), concordância da sinalização e intervalos de scores, condições de matriz, e efeito nos resultados. Se comparações derem diferentes conclusões, reportar. Não escolher melhor sensibilidade pelo teste externo.

## 10. Conexão matemática com fases futuras — não executar nesta etapa

### Seleção de candidatos (DOE, Passos 03–04)

$$\max_{A\subseteq\mathcal C,|A|=m}\min_{i\ne j\in A}\sqrt{(x_i-x_j)^T\Sigma^{-1}(x_i-x_j)}.$$

Comparar seleção aleatória, maximin Euclidiana, maximin Mahalanobis e D/I-ótimo com mesmo orçamento m, região candidata, replicação, blocos e modelo. Para DOE, posto completo, $\det(X^TX)$, variância de predição $\sigma^2f(x)^T(X^TX)^{-1}f(x)$ e erro fora da amostra têm prioridade; maximin não garante estimabilidade de uma superfície. Covariância dos candidatos estimada sem desfechos, congelada. Em misturas $\sum m_j=1$ implica singularidade; usar q−1 coordenadas ortonormais de contraste (preservam vértices) ou transformação ilr apenas em composições estritamente positivas e com tratamento de zeros justificado. Não aplicar inversão direta de todas as proporções.

### Robustez elipsoidal (Passos 05–06)

Ruídos contínuos correlacionados $z$, centro $\mu_z$, matriz SPD $\Sigma_z$:
$$\mathcal U_\rho=\{z:(z-\mu_z)^T\Sigma_z^{-1}(z-\mu_z)\le\rho^2\}.$$

Se $Y(x,z)=f(x)+a(x)^T(z-\mu_z)+\epsilon$, com ruídos centrados e erro independente de média zero, então $E[Y|x]=f(x)$ e $Var(Y|x)=a(x)^T\Sigma_z a(x)+\sigma_\epsilon^2$. No elipsoide completo, para a média condicional (não o erro residual ilimitado):
$$\max_{z\in\mathcal U_\rho} E[Y|x,z]=f(x)+\rho\sqrt{a(x)^T\Sigma_z a(x)},$$
$$\min_{z\in\mathcal U_\rho} E[Y|x,z]=f(x)-\rho\sqrt{a(x)^T\Sigma_z a(x)}.$$

Derivar por $z-\mu_z=\Sigma_z^{1/2}v$, $\|v\|\le\rho$ e Cauchy–Schwarz. Se região real intersecta o elipsoide com outras restrições, as expressões são limites, não necessariamente atingíveis. Para qualidade binária com logit linear em ruído, pior probabilidade via sigmoide monotônica do menor logit; com termos quadráticos, resolver subproblema próprio. Calibrar rho empiricamente em ruídos operacionais, não reutilizar automaticamente covariância dos quatro atributos pré-geração como covariância de ruídos. Ruídos categóricos/famílias por cenários explícitos, não codificação numérica arbitrária. Otimizar custo médio, variância, falha e pior caso/risco com pesos e restrições definidos posteriormente. A região de incerteza não é a região experimental de decisão; não confundir $x$ e $z$.

### Static e Adaptive (Passos 08–09)

Monitorar $D^2$ em referência congelada, testar alarmes e mudança de distribuição, distinguir distância individual de Hotelling T² com limites de controle apropriados às fases I/II. A versão Adaptive poderá atualizar média/covariância com lotes verificados, controle de drift, validação e rollback. Não adaptar com famílias de teste ou recalibrar silenciosamente. Comparar custo total de monitoramento com benefício operacional. Estas são hipóteses futuras, não componentes validados do agente.

## 11. Implementação, testes e execução local

Criar módulo isolado, por exemplo `step02bm.py`, `tests/test_step02bm.py` e `prompts/PASSO_02BM.md` (ou equivalente coerente com arquitetura existente). Não modificar engine de geração. CLI sugerida, a implementar e documentar, não assumir já existente:

```powershell
python step02bm.py --source <campanha_02B> --workdir <pasta_local_nao_sincronizada> --audit-only
python -m pytest tests/test_step02bm.py -q
python step02bm.py --source <campanha_02B> --workdir <pasta_local_nao_sincronizada> --run-id 02bm_v1 --device cpu
python step02bm.py --source <campanha_02B> --workdir <pasta_local_nao_sincronizada> --run-id 02bm_v1 --report-only
```

Usar Python, NumPy float64, pandas, SciPy, scikit-learn, matplotlib e versões já instaladas/compatíveis, sem upgrade desnecessário; registrar versões e sementes. CPU 32 GB RAM suficiente em princípio; GPU 8 GB não é necessária para regressões e matrizes pequenas. Se optar por acelerar cálculo que realmente suporte GPU, testar equivalência e manter fallback CPU com perfil separado; nunca fazer inferência de LLM por esse motivo. Evitar OneDrive durante escrita, exportar após fechamento. Escrita atômica, lock, logs, checkpoints por fold, traceback completo, manifesto de hashes antes/depois e preservação de tentativas. Para alterar método ou código substantivamente, novo run-id/versão; reanálise separada. Fixtures sintéticas apenas para testes, fora das tabelas científicas.

Testes mínimos:
- Matriz identidade: Mahalanobis = Euclidiana, matriz diagonal: cálculo manual por escala; exemplo correlacionado com pontos equidistantes euclidianos e distâncias diferentes; invariância por transformação linear invertível da distância convencional com referência transformada (sem prometer invariância de LW); não negatividade e distância zero ao centro.
- Equivalência PCA completa com forma quadrática; verificar ordenação de autovalores, tolerância float64 (rtol=1e-8, atol=1e-10 em exemplos bem condicionados). Teste de colinearidade perfeita, atributo constante, matriz mal condicionada, shrinkage e caso todo constante (ND, não score artificial).
- Deduplicação, invariância por replicação de sementes no ajuste da geometria, chaves, contagens, separação família/instância, detecção de duplicata entre folds e exclusão de blocos cap/code.
- Teste de ausência de vazamento em splits interno e externo, inclusive escala, PCA, covariância, quantis e escolha de C; alteração de dados do holdout não altera objetos do treino. Validar que não há variáveis pós-geração no pipeline pré-geração.
- Recomputar Brier, log loss, ECE e AUC em fixtures com resultado conhecido, classe única, empate de scores, bins vazios, p=0/1 e nenhum aceito. Verificar que pontos da figura de calibração correspondem aos dados e contagens, sem gráfico vazio apresentado como válido.
- Verificar que modelo A usa exclusivamente prevalência de treino, que cada previsão OOF aparece uma vez por modelo/resposta/esquema e que custo e classes históricos não mudaram.
- Verificar fórmula elipsoidal em fixture matemática apenas, caso deseje anexar teste para referencial; não executar otimização da pesquisa.

## 12. Entregáveis obrigatórios

Pasta de campanha independente `runs/02BM_<perfil>/<run-id>/` ou convenção existente. Nomes dos três primeiros arquivos obrigatórios e específicos para evitar enviar o relatório errado:

- `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md`: completo, autocontido; incluir objetivo, escopo, hipóteses, identificação e hashes, plano vs execução, auditoria, equações e implementação, testes, resultados M01–M10, métricas por família/fold, análise de sensibilidade, discussão, limitações, decisões metodológicas não solicitadas, conclusão e recomendação ao 02-C. Distinguir achado descritivo, hipótese e resultado de validação. Incluir tabelas individuais de scores dos 312 prefixos e predições resumidas; CSV integral no ZIP.
- `MORSM_AI_PASSO_02BM_REPORT_FOR_REVIEW.md`: síntese de 2–5 páginas equivalentes, com SHA-256 do relatório final, gates e quadro de critérios, resultado positivo/negativo/ND, comparação C/D_LW/D_E/C_quad, F08, risco–cobertura, custos, limitações e perguntas para decisão humana.
- `MORSM_AI_PASSO_02BM_EVIDENCIAS.zip`: código de análise, testes e logs, `PROTOCOL_02BM.md`, `FROZEN_02BM.json`, manifestos, tabelas, figuras e registro de desvios. Referenciar evidências brutas originais por hash/caminho; não duplicar pesos de modelo. Incluir hash do ZIP em manifesto externo, evitando circularidade de hashes.
- CSV/JSON: `prefix_features`, `cell_outcomes`, `generation_outcomes`, `distance_scores` (run/fold/chave/método, referência, score, limiar, flags), `covariance_diagnostics` (matrizes, escalas, rank, condição, lambda), `fold_manifest`, `model_predictions`, `pred_metrics`, `pred_reliability`, `risk_coverage`, `family_diagnostics`, `sensitivity`, `bootstrap_deltas`, `integrity_checks`, `test_results`, `runtime`, `decisions`. Campos e denominadores documentados. Previsões identificáveis por run_id e dobra. Não incluir arquivos com dados inexistentes sem marcar ND.

Figuras reais, PNG e SVG quando viável, título, unidades, n, referência, split e legenda:

| ID | Figura |
|---|---|
| M-F01 | Covariância/correlação Pearson e espectro pré/pós-LW |
| M-F02 | PCA pré-geração com scores e elipses ilustrativas da referência, sem assumir cobertura probabilística |
| M-F03 | Distâncias OOF por família, F08 e externas identificadas |
| M-F04 | Comparação Euclidiana, Mahalanobis, LW e kNN (ranks/associação) |
| M-F05 | Distância vs sucesso normalizado/truncamento por quantis, com contagens |
| M-F06 | Comparação preditiva A/B/C/D e controles por esquema (Brier e AUC) |
| M-F07 | Curvas de calibração com bins ocupados e histograma de probabilidades |
| M-F08 | Risco–cobertura e Brier seletivo, comparação entre scores |
| M-F09 | Diagnóstico F08 pré e pós, sem misturar escalas |
| M-F10 | Sensibilidade à retirada de famílias e estabilidade dos rankings |

Se uma figura não puder ser construída, explicar em relatório e registrar o motivo, sem inventar dados. Anexar adendo das pendências 02-B em arquivo separado. Exportar uma pasta única para revisão.

## 13. Gates e decisão científica

**Gate computacional:** hashes de origem conciliados; 4620 registros auditados; 3120 principais e 312 variantes/78 instâncias confirmadas ou diferenças justificadas com bloqueio se materiais; zero novas gerações; dados de origem imutáveis; testes aprovados; nenhum vazamento; modelos reproduzíveis; métricas e gráficos reconciliados; resultados negativos preservados. Se campos essenciais indisponíveis ou falha material, BLOCKED e relatório parcial. Não tratar falta de evidências como reprovação científica de Mahalanobis.

**Gate científico:** classificar separadamente (i) estabilidade geométrica, (ii) diagnóstico de atipicidade, (iii) valor incremental de predição, (iv) utilidade exploratória de abstenção, (v) necessidade de confirmação em famílias inéditas. Estados: PROMISSOR PARA CONFIRMAÇÃO, DIAGNÓSTICO APENAS, NÃO DEMONSTRADO, ND/BLOQUEADO. Não usar somatória de critérios para fabricar aprovação geral; apresentar cada resultado. Resultado negativo não bloqueia 02-C se integridade estiver aprovada e pendências obrigatórias do parecer anterior forem resolvidas ou explicitamente aceitas pelo responsável. Mahalanobis pode permanecer somente para DOE/robustez futura mesmo se falhar como preditor, mas essas aplicações deverão ter experimentos próprios.

**STOP:** não iniciar 02-C; enviar os três arquivos específicos e figuras. Solicitar avaliação humana com hash, decisão e registro de limitações. Não alterar o plano 02-C de 144 gerações ou a regra GPU→CPU do projeto. Não alegar que o artigo, a RSM ou o agente foram validados.

## 14. Referências e interpretação

- Ledoit, O.; Wolf, M. (2004). *A well-conditioned estimator for large-dimensional covariance matrices*. Journal of Multivariate Analysis, 88(2), 365–411. https://doi.org/10.1016/S0047-259X(03)00096-4 — fundamenta shrinkage; não demonstra ganho preditivo neste corpus.
- Lee, K.; Lee, K.; Lee, H.; Shin, J. (2018). *A Simple Unified Framework for Detecting Out-of-Distribution Samples and Adversarial Attacks*. NeurIPS 31. https://proceedings.neurips.cc/paper/2018/hash/abdeb6f575ac5c6676b747bca8d09cc2-Abstract.html — precedente para scores Mahalanobis em redes neurais; aplica features e hipóteses diferentes das nossas, não prova eficácia em prompts ou LLMs.
- NIST/SEMATECH e-Handbook of Statistical Methods, seção 6.5.4.3.3, Chart for Individual Observations — Phase I. https://www.itl.nist.gov/div898/handbook/pmc/section5/pmc5433.htm — base para distinguir análise retrospectiva e monitoramento; limites dependem dos pressupostos.
- Documentação scikit-learn, `LedoitWolf`: https://scikit-learn.org/stable/modules/generated/sklearn.covariance.LedoitWolf.html — conferir versão local instalada antes da implementação.
- Referências internas: PROTOCOL_02B.md, relatório final 02-B local, parecer 02-B e MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md. Atualizar o referencial em adendo MAT-M01–M04 e as extensões da seção 10, não sobrescrever versão anterior. As equações e métodos empíricos são candidatos sujeitos a revisão versionada.

**Fim do protocolo.**
