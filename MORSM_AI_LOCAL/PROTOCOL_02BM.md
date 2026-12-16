# PROTOCOL_02BM — implementação congelada do Passo 02-B.M (Mahalanobis)

- **Protocolo:** `02BM-local-1.0.0` · **Análise:** `02BM-analysis-1.0.0` · **run-id:** `02bm_v1` · **Perfil:** CPU (sem carregar o modelo de linguagem, sem `torch`).
- **Natureza:** reanálise retrospectiva exploratória dos dados reais do Passo 02-B. As escolhas abaixo são prospectivas **para esta reanálise**; não são pré-registro do experimento original. Este arquivo foi escrito e congelado **antes** de qualquer cálculo de distância, modelo ou métrica sobre os dados reais; `protocol/FROZEN_02BM.json` grava seu hash, o do código e o resultado dos testes antes da execução.
- **Fonte de autoridade:** `MORSM_AI_PASSO_02BM_PROTOCOLO_MAHALANOBIS.md` (SHA-256 `3c9700b9…`). Onde aquele texto deixa uma escolha aberta, a escolha está fixada aqui (§ 11, "decisões de implementação"). Qualquer mudança depois de ver resultados vira desvio registrado, com a análise original preservada.
- **Autorização:** `decisions/02BM.md`. Não autoriza 02-C, RSM, misturas ou otimização.

## 1. Fonte e imutabilidade

Campanha `runs/local_v1_r2/02B_cuda` (somente leitura). Antes de qualquer cálculo: SHA-256 de `records.csv` = `d67a2bc7…`, do relatório final = `9d6a8eda…`, de `PROTOCOL_02B.md` = `d7cfe20c…`; manifesto SHA-256 de todos os arquivos de `raw/`, `manifest/`, `plan.json`, `profile.json` antes e depois da análise (devem ser idênticos). Divergência de hash de origem ⇒ `BLOCKED_DATA`. Nenhuma geração de LLM, nenhum `import torch`, nenhum carregamento de pesos (verificado no gate: `torch` e `transformers` ausentes de `sys.modules`).

## 2. Conjuntos, unidades e chaves

- **Primário:** blocos `pres` + `dev_new` (desenvolvimento, 2160 gerações, 6 famílias × 9 instâncias × 4 variantes × 2 T × 5 sementes) e `ext_test` (teste retrospectivo, 960 = 4 × 6 × 4 × 2 × 5). Total 3120 gerações, 312 variantes (216 + 96), 78 instâncias (54 + 24), 624 células variante–temperatura (432 + 192).
- `cap` (1440) e `code` (60) são excluídos do primário (auditados na origem).
- **Chave de variante** = `task_id` (família + instância + estilo + contrato). **Grupo de inferência** = instância. **Unidade de generalização** = família.
- **Prefixo:** SHA-256 de `json.dumps(input_ids)` do JSON bruto. Prefixos idênticos entre chaves diferentes são listados; se cruzarem dobras, as chaves são fundidas no mesmo grupo para todas as divisões (e o fato é relatado).

## 3. Invariância e extração dos atributos pré-geração

Vetor primário $x=(T_{in},H_{raw,1},p_{max},\text{margem})$; sensibilidade com os três informacionais. Em cada variante, as 10 gerações (2 T × 5 sementes) devem ter: $T_{in}$ idêntico; amplitude (máx − mín) de $H_{raw,1}$ ≤ 1e−5 bits; de $p_{max}$ e da margem ≤ 1e−6. O valor atribuído à variante é o da geração de menor `run_id` (ordem lexicográfica). Falha de invariância ⇒ o atributo fica `BLOCKED_DATA` e é investigado (definição pré vs pós-filtro); nunca é feita média silenciosa. Sem imputação.

## 4. Geometria (MAT-M01–M03), ajustada só na referência de treino (uma linha por variante)

1. Padronização: média e desvio com ddof = 0 na referência; atributo com desvio ≤ 1e−12·máx(1, |média|) é constante e removido (registrado).
2. $S=\frac1n\sum(u_i-\bar u)(u_i-\bar u)^T$ (ddof = 0). Autovalores (`eigh`), posto (tolerância NumPy padrão), $\kappa_2$, log-determinante.
3. $D_E^2=\|u-\bar u\|^2$.
4. $D_M^2$ convencional por Cholesky + `solve` (sem `inv`); **ND** se não for definida positiva ou $\kappa_2>10^8$. Pseudoinversa só como sensibilidade (posto registrado).
5. Ledoit–Wolf: `sklearn.covariance.LedoitWolf(assume_centered=True)` ajustado em $U-\bar u$ da referência; registrar shrinkage $\lambda$, espectro, $\kappa_2$ e o resíduo relativo de `solve`. OAS apenas em diagnóstico de covariância (nunca escolhido pelo externo).
6. PCA pré-geração: $S=V\Lambda V^T$ (autovalores em ordem decrescente), $a=V^T(u-\bar u)$; $r$ = menor $k$ com variância acumulada ≥ 0,90; $T_r^2=\sum_{j\le r}a_j^2/\lambda_j$, $Q_r=\sum_{j>r}a_j^2$.
7. kNN: média das distâncias euclidianas (espaço padronizado) aos 5 vizinhos mais próximos da referência, **excluindo pontos da mesma instância da consulta** (em treino e em teste).
8. Diagnóstico pós-geração (descritivo, nunca preditor): vetor por célula (média de $T_{out}$, média de `H_policy_mean`, taxa de truncamento, taxa de sucesso normalizado); referência LW nas 432 células de desenvolvimento (atributos constantes removidos); escores das 192 externas.

## 5. Divisões e limiares (M04/M05)

- **GROUP:** a divisão histórica — `GroupKFold(5)` do scikit-learn sobre as 2160 linhas de desenvolvimento ordenadas por `run_id`, `groups=instance`. O mapa instância → dobra resultante é reutilizado em todas as análises por prefixo.
- **LOFO:** 6 dobras, uma família de desenvolvimento retida por vez.
- **EXT:** referência = as 216 variantes de desenvolvimento; avaliação = as 96 externas (já vistas no 02-B; **não confirmatório**).
- **Escores OOF de treino para limiares:** dentro de cada referência de treino, `GroupKFold(5)` interno por instância produz escores fora da amostra de cada variante de treino; limiares = quantis 90/95/99 (`numpy.quantile`, método linear). 95 % é o descritivo principal; 99 % só sensibilidade. Nenhuma promessa de cobertura, taxa de alarme falso ou equivalência com carta de Hotelling.
- **M05 (novidade):** em cada dobra GROUP $k$, a mesma referência pontua as variantes de desenvolvimento retidas (ID) e as 96 externas; AUC de origem (externa = positiva) e taxas acima de q95 por dobra; agregado = média das 5 dobras (as externas não são contadas 5 vezes). Intervalo: bootstrap de instâncias dentro da família (§ 8).

## 6. Predição (M07): modelos e pipeline aninhado

Linhas = gerações (2160 dev; 960 externas), ordem por `run_id`. Respostas: `normalized_success` (primária), `success`, `truncated`. Sem variáveis pós-geração, sem ID de família, sem SMOTE/oversampling/pesos de classe. Regressão logística L2 (`lbfgs`, `max_iter=2000`), `StandardScaler` no treino, $C\in\{0{,}01;0{,}1;1;10\}$ escolhido por log loss média em `GroupKFold(5)` interno por instância **no treino**; empate ⇒ menor $C$. Treino com classe única ⇒ prevalência constante e modelo logístico "não estimável".

| Modelo | Atributos | Papel |
|---|---|---|
| A | prevalência do treino | referência |
| B | $T_{in}$, estilo, contrato, T | referência (02-B) |
| C | B + $H_{raw,1}$, $p_{max}$, margem | referência (02-B) |
| **D_LW** | C + $D_{LW}^2$ | **candidato principal pré-especificado** |
| D_E | C + $D_E^2$ | controle (geometria sem covariância) |
| D_M | C + $D_M^2$ | só onde todos os ajustes forem estáveis; senão ND |
| D_PCA | C + $T_r^2$ + $Q_r$ | secundário |
| D_kNN | C + escore kNN | secundário |
| C_quad | C + 4 quadrados + 6 interações dos 4 contínuos (padronizados no treino) | controle de não linearidade |
| D_LW_loio | como D_LW, mas o escore das linhas de treino usa referência sem a própria instância | sensibilidade |
| D_LW3 | C + $D_{LW}^2$ com os 3 atributos informacionais | sensibilidade (M10) |

**Aninhamento:** em todo ajuste (externo e cada dobra interna da escolha de $C$) padronizador, covariância, PCA e vizinhos são ajustados apenas nos prefixos únicos do treino daquele ajuste; a distância das linhas de treino usa essa referência (inclui o próprio ponto, permitido e declarado), a das linhas avaliadas também. Nada é pré-calculado globalmente. Salvos por dobra: ids de treino/teste, hash da referência, médias, escalas, matrizes, espectro, shrinkage, $C$, coeficientes, probabilidades por `run_id`. **Reprodução:** A/B/C devem reproduzir `analysis/pred_folds.csv` do 02-B (Brier e AUC por dobra); diferença máxima > 1e−9 é registrada e explicada, não escondida.

## 7. Métricas

Brier; log loss com probabilidades limitadas a [1e−12, 1 − 1e−12] (só numérico); AUC (empates com meio ponto; **ND** se faltar classe, nunca 0,5); AP com prevalência; ECE em bins fixos [0; 0,1; …; 1] (último bin fechado) com contagens; intercepto e inclinação de calibração (logística do logit, quando estimável; senão ND); BSS = 1 − BS/BS_ref quando BS_ref > 0. Métricas agregadas (pooled/micro) e por família (macro, com denominadores e cobertura de AUC definida).

## 8. Incerteza

Bootstrap pareado: B = 2000, semente 20261231; reamostra instâncias com reposição **dentro de cada família**, preservando todas as variantes, temperaturas e sementes da instância; as mesmas reamostras para todos os modelos e escores (diferenças pareadas); intervalo percentil 95 %. Réplicas com AUC indefinida são descartadas daquela métrica e contadas. O bootstrap de predições fixas condiciona aos ajustes e às famílias observadas. Sensibilidade com reajuste completo do pipeline: B = 100 (semente 20261232), esquema GROUP, resposta primária, modelos C e D_LW, instâncias duplicadas renomeadas como grupos distintos. Sem p-valores tratando gerações como independentes.

## 9. Critérios e estados (congelados)

**Critério de D_LW** (sucesso normalizado, métricas agregadas): BS(D_LW) ≤ BS(C) − 0,01 **e** BS(D_LW) < BS(A) **e** BS(D_LW) < BS(B) **e** AUC(D_LW) ≥ AUC(C) + 0,02. Avaliado em GROUP, LOFO e EXT (EXT sem ajuste). "Vantagem específica de Mahalanobis" só se, além disso, BS(D_LW) < BS(D_E) e BS(D_LW) < BS(C_quad) no mesmo esquema. Truncamento e `success`: só descritivo (BSS, LL, AP, eventos), sem gate. O critério A/B/C do 02-B fica intacto.

Estados do gate científico, por item:

| Item | PROMISSOR PARA CONFIRMAÇÃO | DIAGNÓSTICO APENAS | NÃO DEMONSTRADO | ND/BLOQUEADO |
|---|---|---|---|---|
| (i) estabilidade geométrica | — | todos os ajustes LW finitos, posto completo, $\kappa_2$(LW) ≤ 1e8, resíduo de `solve` ≤ 1e−10 e Spearman mediano entre escores da referência completa e de cada referência sem uma família ≥ 0,80 | alguma condição falha | dados ausentes |
| (ii) atipicidade | — (o externo já foi visto) | AUC de origem média (D_LW) com limite inferior do IC > 0,5 **e** taxa q95 externa > taxa q95 ID | caso contrário | AUC indefinida |
| (iii) predição incremental | critério de D_LW cumprido em GROUP, LOFO e EXT | — | critério falha em algum esquema | modelo não estimável |
| (iv) abstenção | em GROUP, LOFO e EXT, redução de risco (taxa de falha geral − taxa entre aceitos, limiar q90 de treino de D_LW) ≥ 0,02 com IC inferior > 0 **e** ≥ a redução do escore 1 − p̂(C) no seu próprio q90 de treino | IC inferior > 0 em pelo menos um esquema, sem cumprir o anterior | caso contrário | sem aceitos |
| (v) confirmação em famílias inéditas | necessária se (iii) ou (iv) for PROMISSOR | — | sem base para confirmar | — |

Falha = 1 − `normalized_success`. Nenhuma soma de critérios gera aprovação geral; cada item é apresentado. Resultado negativo não bloqueia o 02-C se a integridade passar.

## 10. M06, M08, M09, M10

- **M06:** Spearman entre escores OOF (dev: GROUP; externo: EXT) e desfechos por variante (média balanceada das duas temperaturas: sucesso normalizado, sucesso, truncamento, $T_{out}$ médio, tokens totais médios) e por célula; agregado e dentro de família (média das famílias com desfecho não constante); IC por bootstrap (§ 8); curvas por quintis com contagens. Sem causalidade.
- **M08:** modelo C por dobra; escores D_LW, D_E, kNN, $1-\hat p$ (risco de falha) e $1-|2\hat p-1|$ (erro de classificação), não confundidos. Limiares = quantis de treino 50/60/70/80/90/95/99/100 (distâncias: OOF interno do treino; escores de $\hat p$: probabilidades in-sample do treino, declarado) e "aceitar todos". Relatar cobertura, risco seletivo, Brier seletivo, taxa de falha entre rejeitados, sucessos rejeitados, tokens observados; AURC descritiva; AUC de falha. $n_{aceitos}=0$ ⇒ risco ND. Associação das distâncias com erro quadrático e log loss individual. Tempo de cálculo em CPU. Nenhuma política executada; nada de economia contrafactual.
- **M09 (F08):** referência sem F08 (LOFO) para avaliá-la; medianas e quantis vs demais famílias (cada uma pela sua LOFO); pré e pós-geração em painéis separados; erro preditivo de C e D_LW por família no LOFO; distribuição por estilo/contrato. F08 não é rejeitada nem excluída do primário.
- **M10:** referência sem cada família (escores de todas as 312 variantes), só 3 atributos, padronização robusta mediana/IQR (ND se IQR = 0), referência por média de instância e OAS. Estabilidade: Spearman dos escores, concordância da sinalização q95, faixas de escores, condição da matriz; efeito em predição via D_LW3. Pesos por família/instância: o desenho é balanceado (cada família 36 variantes, cada instância 4); a ponderação igual coincide com a primária e isto é verificado, não presumido.

## 11. Decisões de implementação (lacunas do protocolo de autoridade)

1. Valor do atributo por variante: geração de menor `run_id` (após passar a invariância).
2. Mapa instância → dobra GROUP herdado da divisão histórica por geração.
3. Tolerâncias: $p_{max}$/margem 1e−6, $H_{raw,1}$ 1e−5 bits, constância 1e−12, $\kappa$ 1e8, reprodução A/B/C 1e−9, testes `rtol=1e-8, atol=1e-10`.
4. Limiar da abstenção no gate: q90 de treino (q95 é o descritivo de atipicidade).
5. Bootstrap com reajuste: B = 100, só GROUP × resposta primária × {C, D_LW} (custo).
6. ECE histórico (bins por quantis) recalculado só para conferir a reprodução; o ECE do 02-B.M usa bins fixos.
7. Parecer `MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md` ausente: pendência em `ADENDO_PENDENCIAS_02B.md`.

## 12. Gate computacional

Hashes de origem conciliados e manifesto bruto idêntico antes/depois; 4620 `run_id` únicos auditados (contagem de tokens, blocos, níveis, chaves); 3120/312/78/624 confirmados; invariância dos atributos; zero gerações e `torch` não carregado; testes aprovados; ausência de vazamento (teste metamórfico em dados reais); uma predição OOF por `run_id` × modelo × esquema × resposta; reprodução A/B/C; rótulos e custos iguais aos históricos; figuras com marcas conferidas. Falha material ⇒ BLOQUEADO com relatório parcial.

## 13. Comandos

```powershell
python step02bm.py --source runs/local_v1_r2/02B_cuda --workdir %LOCALAPPDATA%/morsm_ai/work/02BM_cpu/02bm_v1 --audit-only
python -m pytest tests/test_step02bm.py -q
python step02bm.py --source runs/local_v1_r2/02B_cuda --workdir ... --run-id 02bm_v1 --device cpu
python step02bm.py --source runs/local_v1_r2/02B_cuda --workdir ... --run-id 02bm_v1 --report-only
```

Saída exportada (com verificação SHA-256) para `runs/02BM_cpu/02bm_v1/`. Mudança substantiva de método ou código ⇒ novo run-id e versão.
