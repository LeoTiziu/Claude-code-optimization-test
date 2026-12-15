# MORSM-AI — Parecer científico 01-B e autorização operacional para o Passo 02

**Decisão proposta ao avaliador humano:** PASS COM RESSALVAS. O usuário autorizou seguir ao Passo 02. Registrar decisão em `decisions/01B.md`, sem atribuir assinatura pessoal inexistente. Não repetir 01/01B nem iniciar 02B/02C.

**Evidência revisada:** `MORSM_AI_PASSO_01B_RELATORIO_FINAL.md`, campanha `local_v1/01B_cuda`, análise `01B-analysis-1.0.0`, SHA-256 `ce3438ce44e5fa85efe04d28eeeb69d54bce8cd7535b2a7e5752414677b2976e` (conferido no arquivo recebido); REPORT_FOR_REVIEW e seis figuras enviadas. Código executado e arquivos raw/logits não foram auditados diretamente; resultados abaixo são leitura/recomputação de tabelas do relatório. Verificar hash no computador antes de registrar a decisão; divergência exige reconciliação, não substituir hash silenciosamente.

## 1. Parecer e correções não bloqueantes do 01-B

- 44 testes aprovados, 6000 sequências sintéticas, 54000 estimativas, 48000 permutações, 84 gerações gulosas e 84 pontuações de referência; nenhuma falha computacional reportada. 24 CE reconciliadas com 01 local, diferença máxima zero. MSE = viés² + Var_pop com erro máximo 3,55e-15. Reprodução do mesmo conjunto não constitui validação externa.
- RMSE: contagem publicada H0: Dirichlet 25, MM 35, plug-in 0; Hcond: 12, 46, 2; MI: 10, 23, 27. Há empates explícitos, por exemplo Hcond periódico: MM e plug-in ambos RMSE zero; H0 periódico N=30,K=2: plug-in e Dirichlet ambos zero. Reportar co-vencedores, regra de tolerância e contagem separada de vitórias exclusivas em adendo, sem alterar raw. Não interpretar a contagem publicada como superioridade universal; as sequências periódicas têm pouca/nenhuma variabilidade entre réplicas dependendo da construção. A suavização Dirichlet é entropia da distribuição posterior média, não esperança posterior da entropia; esclarecer. MM pode ultrapassar limites e produzir MI negativa: preservar e reportar, não corrigir por truncamento retroativo. Verdades periódicas e Markov referem-se ao processo estacionário; registrar fase/inicialização.
- Permutações: 5/48 p nominal <=0,05; 0/48 após Bonferroni/Holm. Não demonstram ausência de estrutura; teste condicional ao histograma com suporte muito esparso. H0/Hcond/MI permanecem diagnósticos exploratórios, não objetivos de minimização. N/K² não é limiar universal. Não escolher estimador por desempenho retrospectivo e transferi-lo automaticamente a prompts reais.
- 84 gerações: 76 elegíveis, 8 excluídas (4 F01 ambíguas, 4 F11 acknowledgment). Entre elegíveis, 40 sucessos estritos (52,63%), 48 normalizados (63,16%), 23 ND, 5 semanticamente incorretas, 48 semanticamente corretas. 24 truncamentos de 84 (28,57%), 20 de 76 elegíveis. Oito recuperações por normalização (F04/F06), sem mudança de geração. Não confundir formato com conteúdo. F11 pode ter reconhecimento correto, mas não mede retenção. F01C é condição nova, não substituição retroativa de F01.
- Taxa estrita entre conhecidos = 40/53; não chamar essa taxa de sucesso geral. Intervalo de identificação semântica entre elegíveis: [48/76,(48+23)/76], se ND representa semântica desconhecida. Não usar seu extremo superior como sucesso operacional: truncamentos e formato inválido não satisfazem contrato estrito. Distinguir sucesso demonstrado, falha de contrato, semântica ND e falha computacional. Não recodificar ND como erro semântico.
- Fatorial 2³: efeito detalhado−conciso +32 tokens totais (+13,875 entrada, +18,125 saída) e −25 p.p. sucesso; PT−EN +13,875 tokens e −12,5 p.p.; palavras−algarismos +0,875 tokens e 0 p.p. sucesso. Apenas quatro famílias e uma geração gulosa/célula: não há erro puro, não há evidência de equivalência nem generalização. O custo de saída está limitado ao cap. Revisar equivalência semântica; representação de números, redação e contrato precisam de distinção. F02/F03 possuem rótulos explícitos e são tarefas de cumprimento de contrato, não raciocínio independente.
- Recomputação da tabela de 84 referências (valores arredondados): soma da surpresa do primeiro token / soma S_seq = 91,14%; restrito a alvos >1 token = 86,35%. Não interpretar como descoberta causal: CE = S_seq/L contém S1 por definição. Reportar S_rest = S_seq − S1, CE_rest = S_rest/(L−1) apenas L>1, separadamente por tamanho/família. S1 e CE da referência usam gabarito, não são features operacionais.
- Fazer adendo versionado do 01B com empates e decomposição, sem novas inferências e sem substituir o relatório de hash aprovado. Se revisão achar erro material de executor, interromper 02 e registrar; não modificar resultados anteriores.

## 2. Escopo obrigatório do Passo 02

Leia `CLAUDE.md`, `README.md`, `prompts/PASSO_02_02B_02C.md` (somente seção 02), o referencial `MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md`, protocolos e decisões anteriores. Implementar lacunas antes de congelar. Preserve `data/corpus_02.json` e `data/plan_02.json`. Não reconstruir níveis ou sementes por conveniência. A execução é local Qwen/Qwen2.5-Coder-1.5B-Instruct revisão `2e1fd397ee46e1388853d2af2c993145b0f1098a`. Claude Code é orquestrador, não unidade experimental. Sem API paga/Colab. Não iniciar experimentos de mistura/RSM nesta etapa.

### 2.1 Plano congelado

| Fator principal | Níveis |
|---|---|
| família | F01C, F04, F07, F08, F10, F12 |
| estilo | concise / detailed |
| idioma | EN fixo |
| temperatura | 0,3 / 0,9 |
| top-p | 0,8 / 1,0 |
| top-k | 0 (desabilitado) |
| sementes | 10 por célula conforme plano |
| cap | 48 tokens |

- Principal: 6×2×2×2×10 = 480 gerações estocásticas; 48 células família×tratamento; 8 tratamentos. Semente pareada por tarefa/célula conforme plano, não tratar pareamento como independência. 12 greedy cap48 + 12 greedy cap96 = 24 diagnósticos separados. Total 504 gerações. Piloto 72 (48 principais + 24 diagnósticas), subconjunto da campanha, sem dupla contagem. Não expandir top-k na campanha de geração sem autorização.
- Diagnóstico estático: 12 prompts × 6 T (0,1; 0,3; 0,6; 0,9; 1; 1,3) × 3 k (0; 10; 40) × 2 p (0,8; 1) = 432 transformações, sem geração. Um vetor inicial por prompt; não tratar 432 linhas como independentes.
- F07/F08 em algarismos conforme corpus. F10 preservar redação condicional e flag de equivalência; não atribuir efeito exclusivamente a comprimento. Revisar contrato e oráculos antes da execução; distinção entre tarefas com saída explícita e cálculo. Se ambiguidade material impedir avaliação, registrar ND/exclusão prospectiva, não mudar corpus silenciosamente.

### 2.2 Probabilidades e entropias

Use logsumexp estável e bits. Para logits l_i no suporte fixo mapeado V_m:

p_i(T) = exp(l_i/T)/sum_j exp(l_j/T).

H(T) = -sum_i p_i(T) log2 p_i(T).

dH/dT = Var_{p(T)}(l)/(T^3 ln 2) >= 0.

Verificar numericamente monotonicidade e derivada para T>0 no suporte fixo, sem estender a garantia diferencial a mudanças de suporte por filtros. Separar logits crus, cabeça completa, máscara de 271 IDs não mapeados, distribuição pós-máscara, temperatura, top-k e top-p na ordem efetiva de geração. Registrar entropias por estágio, suporte teórico/efetivo, massa removida com denominador explícito, pmax/margem, IDs selecionados, surpresa do token efetivamente amostrado. Definir regra de empate de top-k e de top-p (inclui token que alcança limiar) e comparar com a política real da versão instalada do HF, inclusive empates e valores extremos. Sem defaults ocultos (repetition_penalty etc.). Testar k=0, p=1, T=1, EOS e máscara. Em greedy, H_policy=0 não implica H_raw=0. Se divergência excede tolerância pré-congelada, bloquear a campanha.

Para trajetória observada de L passos (incluindo EOS, quando gerado): H_mean = sum_t H_policy,t/L e S_sample = -sum_t log2 q_t(y_t). Separar entropia média da distribuição e surpresa realizada. Média por posição não é réplica independente. Essas características de trajetória são pós-geração; não usar para prever a mesma corrida antes dela ocorrer. H_raw_first, pmax, margem são pré-geração sem gabarito. Probabilidade/rank de alvo são apenas diagnósticos com referência.

### 2.3 Métricas e estatística

- T_total=T_in+T_out; T_out conta EOS e nenhum padding; registrar comprimento de conteúdo, cap, EOS, razão de parada, tempo de inferência, tempo de avaliação, respostas brutas, IDs, configurações e seed. T_out observado é limitado pelo cap: não estimar comprimento latente a partir de truncamento sem modelo/hipóteses. Comparar greedy 48/96 por prompt pareado, fora do principal. Não recuperar truncamentos automaticamente. Distinguir EOS exatamente no limite de cap sem EOS.
- Avaliador congelado e testado com fixtures positivas, negativas, ND, normalização Markdown integral permitida e casos truncados. Não ampliar silenciosamente regras retrospectivas do 02B/02C. Manter sucesso estrito e normalizado separados; qualidade semântica conhecida/ND; elegibilidade prospectiva; falhas técnicas separadas. Revisão humana posterior pode reclassificar somente em adendo versionado.
- Por família×tratamento: n planejado, completado, elegível, ND, sucessos, taxa estrita e normalizada com denominadores explícitos, Wilson descritivo condicional (não generalizar para novas famílias), média/mediana/DP/variância de tokens, quantis, frequência de cap e tempo. Reportar macro por família com pesos iguais e micro conforme denominadores. Mostrar composição dos casos ND. Sem DP artificial de célula n=1.
- Para cada tratamento com pesos w_f explícitos, mu=sum w_f mu_f; V_intra=sum w_f Var_f(T); V_entre=sum w_f(mu_f−mu)^2; Var_total=V_intra+V_entre (usar variâncias empíricas ddof=0 para identidade e reportar ddof=1 separadamente para dispersão amostral). Não confundir semente com família, nem incerteza do modelo com variabilidade operacional.
- Contrastes fatoriais estilo × T × p: Effect_A=2 média_c(Ybar_c s_A,c); beta=Effect/2 em fatores codificados ±1. Reportar por família e distribuição de efeitos; analisar interações e heterogeneidade. Não ajustar RSM quadrática a dois níveis. Reamostragem/intervalos exploratórios respeitam agrupamento/pareamento e apenas seis famílias escolhidas. Não usar p-value como gate automático.
- CPS=sum tokens/sum sucessos (ND se zero); sucessos/1000 tokens=1000 sum sucessos/sum tokens. Não calcular média de razões individuais com denominador zero. Pareto discreto: minimizar média total de tokens, variância intra e 1−taxa de sucesso demonstrado; separar estrito e normalizado. Relatar todas as condições dominadas/não dominadas, empates, pesos, unidades e sensibilidade. Pareto observado não é ótimo contínuo nem validação robusta. Se campanha incompleta, não declarar Pareto final.
- Entropia e qualidade: associações descritivas por família/condição; avaliar utilidade incremental de H_raw_first/pmax/margem sem vazamento, comparação com baseline; AUC apenas quando duas classes, não alegar generalização; se tentar validação por família, ajustar toda transformação exclusivamente no treino. Guardar testes de generalização para 02B. CE e S1 de referência nunca como preditores operacionais. Não interpretar associação CE×S1 como independente, nem H baixo como correção.

## 3. Execução local, testes e rastreabilidade

Usar o ambiente já validado; confirmar hardware, memória livre, hash do modelo e template. GPU RTX 5070 Laptop 8GB, FP16, batch=1, KV cache; CPU 32GB RAM (registrar disponibilidade real) FP32 fallback automático para indisponibilidade/OOM/erro genuíno de GPU, perfil separado. Não misturar GPU e CPU em estimativas da mesma campanha. Se CPU necessária, retomar/rodar protocolo completo no perfil CPU, preservando GPU parcial; reportar limitações. Não alterar precisão/quantização/modelo sem novo protocolo e autorização. Não baixar novamente se cache válido. Salvar por ensaio, atomicamente, com checkpoint e log de tentativas; resume só IDs íntegros.

1. Registrar `decisions/01B.md` com hash; adendo 01B separado. Auditar implementação 02, plano, avaliador e testes; congelar hashes, protocolo, tolerâncias, critérios, ambiente e ordem antes de inferência real.
2. Usar interpretador Python do ambiente local validado. Comando previsto no projeto: `python run.py 02 --run-id local_v1 --device auto --pilot`. Conferir CLI existente antes de usar. Se falha no piloto exigir alteração do executor, usar novo ID/protocolo conforme CLAUDE.md; não mesclar evidências.
3. Gate piloto: 72 gerações válidas (48 principais + 24 diagnósticas), verificações de contabilidade e política efetiva, sem perda de dados ou vazamento; 432 transformações estáticas no máximo uma vez por perfil quando previsto. Baixa qualidade funcional isolada não é falha computacional. Se gate aprovado, executar `python run.py 02 --run-id local_v1 --device auto` (ou mesmo novo ID aprovado), reaproveitando piloto íntegro. Não repetir 72 automaticamente.
4. Gate final: 480 principais + 24 diagnósticas e 432 transformações; unicidade/contabilidade completa, verificações de filtros, seeds, EOS/cap, raw imutável, nenhum intent órfão, análises e figuras reproduzíveis. Se parcial, relatório parcial com traceback e lacunas. Não inventar resultados nem exigir números idênticos ao Colab; confronto histórico lado a lado.

## 4. Entrega obrigatória

- `MORSM_AI_PASSO_02_RELATORIO_FINAL.md` completo; `REPORT_FOR_REVIEW.md` conciso; `EVIDENCIAS_PASSO_02_<campanha>_<perfil>.zip`, sem pesos/cache/credenciais. Tabelas CSV completas, raw JSON, logs/attempts, fontes e hashes, protocolo, ambiente, decisões, limitações e changelog. Evidências dos 432 filtros e distribuição real: preservar logits iniciais e scores necessários para auditoria, com dtype e compressão documentados; não descartar dados essenciais por conveniência.
- Figuras PNG e SVG: H×T; interação k/p; H antes/depois filtros; boxplots tokens; heatmap de sucesso por família; H trajetória×saída com marca de truncamento; Pareto; contrastes por família; cap48/96; complementar com componentes de variância, taxa ND e decomposição entrada/saída. Não inventar gráfico para dado ausente.
- Relatório com método, equações e unidades, hipóteses exploratórias, fatores, unidade experimental, checks, métricas, dados individuais, comparação histórica, resultados negativos, limitações e perguntas ao avaliador. Adendo estatístico versionado se previsto pelas instruções do projeto; não aplicar testes automáticos inadequados.
- STOP após o Passo 02. Estado COMPUTACIONAL_COMPLETO apenas se cumprir todos os gates; revisão científica PENDENTE. Nenhum avanço 02B, 02C, RSM, misturas ou otimização sem nova avaliação e autorização explícita.

## 5. Critério científico futuro

O objetivo final não é minimizar entropia nem encontrar prompt curto universal. É identificar fatores controláveis que reduzam consumo e variabilidade preservando qualidade demonstrada. Esta etapa investiga efeitos discretos de parâmetros de geração e permite planejar próximos experimentos. Não inferir robustez, transferência para Claude, benefício de agente completo ou composição ótima antes das etapas próprias.
