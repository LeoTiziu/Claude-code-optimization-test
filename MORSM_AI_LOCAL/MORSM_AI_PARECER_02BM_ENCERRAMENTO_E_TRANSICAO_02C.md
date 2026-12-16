# MORSM-AI — Parecer técnico do Passo 02-B.M e transição condicionada ao 02-C

Data: 16/12/2026. Recomendação técnica: PASS COM RESSALVAS, resultado preditivo negativo. Não constitui autorização humana nem assinatura. Não executar novas inferências até registrar a decisão do responsável e satisfazer as condições de entrada do 02-C.

## 1. Identificação

- Campanha `02bm_v1`, protocolo `02BM-local-1.0.0`, análise `02BM-analysis-1.0.0`.
- SHA-256 do relatório final recebido e conferido: `4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f`.
- SHA-256 do protocolo de autoridade conferido: `3c9700b94ab3b485e8cb2a9ec99d461e49f18772cd4dfa592d029ed8bd5a07c2`.
- SHA-256 do relatório 02-B correspondente: `9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42`.
- Parecer anterior recuperado, `MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md`, SHA-256 `b8589a71413146921ba2ae2576f21af9839324c396cbe0760eb17b724a2d1c45`. Copiar este documento original para o projeto; não substituí-lo pelo presente.
- Base da revisão: dois relatórios, dez figuras, protocolo de autoridade e parecer anterior. Sem ZIP, código e predições individuais da campanha 02-B.M, não há reprodução independente dos testes ou auditorias internas.

## 2. Decisões científicas

1. Estabilidade geométrica: DIAGNÓSTICO APENAS. Correlações H/pmax=-0.898, pmax/margem=0.959; PC1+PC2=93.9%; kappa 368 -> 141 na referência completa. Spearman D_M/D_LW=0.97; shrinkage não resolve ausência de informação sobre a tarefa.
2. Novidade: NÃO DEMONSTRADO. AUC de origem D_LW=0.5106 [0.4567,0.5636], kNN=0.7315 [0.6824,0.7793]. Origem externa é proxy, não rótulo OOD verdadeiro. Não instalar qualquer roteador com base nisso.
3. Predição: NÃO DEMONSTRADO. D_LW vs C (Brier) GROUP 0.1949 vs 0.1942, LOFO 0.2424 vs 0.2307, EXT 0.2957 vs 0.3000; AUC respectivamente 0.7694 vs 0.7719, 0.6865 vs 0.6958, 0.5238 vs 0.5079. Nenhum gate atendido. EXT prevalência 0.2502, melhor que os modelos complexos. ICs pareados condicionados às famílias observadas, não prova de generalização. D_LW é função determinística dos atributos de C, não informação nova. Não afirmar equivalência formal ou inutilidade universal de Mahalanobis.
4. Abstenção: DIAGNÓSTICO APENAS. q90 LOFO cobertura 0.7083, risco 0.4248 vs 0.4935; 214 sucessos rejeitados; comparação com probabilidades não tem mesma cobertura e usa limiar in-sample. Não houve execução de fallback nem demonstração de economia. Não usar D_LW como filtro.
5. Confirmação: NÃO DEMONSTRADO. As famílias externas já foram vistas; único modelo Qwen2.5-Coder-1.5B FP16. Encerrar a linha preditiva neste desenho, sem novo experimento dedicado neste momento. kNN fica hipótese exploratória para estudo prospectivo independente, não requisito do 02-C.
6. F08 continua no primário. 1/360 sucesso normalizado; distância mediana pré LOFO 6.104, pós 35.9 (escalas e atributos diferentes). Diagnóstico pós-geração não é previsão e pode incluir desfechos; não interpretar como detecção independente.

## 3. Ajustes de encerramento 02-B.M (CPU, zero novas gerações)

- Reconciliar a inconsistência F08: tabela §6.2 registra 25% de 36 variantes LOFO acima de q95 (9), mas §6.6 por estilo/contrato soma 1. Auditar chaves, referência, limiar e se o campo é contagem/proporção/booleano. Recalcular a tabela a partir dos escores LOFO e do limiar correto, assert soma dos quatro estratos = total de sinalizadas; revisar texto e figuras afetados. Não escolher qual tabela está certa sem os dados.
- D46 e D48: aceitar tecnicamente como correções documentadas, condicionadas à preservação da tentativa e das versões; não exigir nova inferência nem reexecução integral. Usar identificador de revisão de análise/exportação novo, preservar run-id de origem e manifestos antigos, registrar hashes. Confirmar que bootstrap vazado está marcado SUPERADO em todos os usos, e que os 2 checks fixos não entram nos gates. 11+6 checks e 30 testes são reportados, não reproduzidos nesta revisão.
- M08: recalcular probabilidades OOF internas de C com ajuste/tuning aninhado exclusivamente no treino externo, mesmo agrupamento por instância; calibrar quantis de 1-p e de 1-|2p-1| sem usar desfechos externos. Comparar risco/cobertura a alvos pré-fixados com limiares do treino e cobertura realizada; curvas empíricas a cobertura semelhante apenas descritivas; reportar diferença de cobertura, empates e casos rejeitados. Não alterar gate original; adendo de sensibilidade. Se inviável, registrar limitação explícita e retirar comparação inferencial de superioridade entre regras. Sem fallback operacional.
- M10: acrescentar matriz de concordância de flags, Jaccard dos positivos, contagens e taxa sinalizada. Concordância global pode ser inflada por negativos predominantes. Referência por média de instância sinaliza 29.17% e concordância 77.56%; não chamar estabilidade universal. OAS sem limiar: ND, sem inventar. D_LW_loio sem calibração de tamanho: manter limitação, não requisito para prosseguir, pois não altera conclusão negativa.
- Corrigir linguagem: estabilidade numérica não é validade preditiva; associação agregada não é causal; AUC pooled 0.7719 vs macro 0.4916 para C GROUP (macro sem F08 0.583); sem afirmar ausência absoluta de sinal intrafamília. IC exploratórios sem multiplicidade, não promover kNN. No relatório §6.1 dizer menor kappa e estabilidade pelos critérios, não dizer que a matriz é bem condicionada em sentido absoluto. Corrigir typo do REPORT FOR REVIEW em 1-p. Auditar se os 154 s incluem adendo ou não. Confirmar se M08 reporta custos observados e taxa de falha entre rejeitados, conforme protocolo; anexar se ausentes.
- Entregar adendo de encerramento, tabelas/figuras corrigidas quando aplicável, manifesto atualizado, relatório final revisado e ZIP. Preservar originais e registrar desvios. Não alterar critérios, respostas, corpus, modelo nem splits para obter resultado positivo.

## 4. Desbloqueio 02-C

O relatório indica ausência do parecer anterior (D47). O documento original foi recuperado nesta conversa. Copiar para a raiz e aplicar integralmente §3 desse parecer: G10/calibração e predições, cinco contrastes externos faltantes e replicação/multiplicidade, auditoria de oráculos F08/F01C/F10 e ND com revisão humana independente cega, decomposição de variância em família/instância/semente e Pareto externo, EOS no cap e versionamento. A melhoria de calibração 02-B.M não substitui automaticamente G10 do 02-B. Registrar evidências e pendências; se revisão humana não disponível, marcar bloqueado ou obter aceitação explícita do responsável, nunca simular aprovação. Não sobrescrever rótulos históricos. Gerar checklist de fechamento com caminhos, hashes e status.

Após cumprir condições ou aceitação explícita de pendências pelo responsável, registrar autorização real em `decisions/02B.md` (data, texto humano, hashes, escopo). Manter `decisions/02BM.md` e registrar parecer de encerramento separadamente. Sem autorização, STOP e relatório de pendências.

## 5. Próxima campanha — escopo original (não alterar)

Conservar o protocolo e corpus existentes de 02-C; auditoria retrospectiva dos 780 registros (720+60), adendo dev_new/ext_test se viável e cap separado; normalização versionada, AST restrita sem eval/exec arbitrário. Reparo: 12 casos TRIM/SECOND/DESC/MIDRANGE x 3 defeitos, F0 sem diagnóstico, F1 testes públicos em JSON, F2 contagem+primeiro contraexemplo em texto, F3 mesmos campos JSON compacto, 3 sementes pareadas = 144 tentativas; piloto 48 conforme plano original, T=.3, p=1, k=0, cap128. Testes públicos 4 e ocultos 6 disjuntos. Não enviar ocultos ao modelo. F0 é retentativa, baseline sem retentativa distinto. Medir custo incremental, qualidade pública/oculta, regressão, conformidade, suporte, ND, truncamento, latência, Pareto e custo por reparo confirmado; inferência por caso, não por semente. Verificar protocolo e corrigir previamente qualquer erro de tokenizer/AssertionError; preservar traceback. Piloto -> gate -> campanha sem duplicar registros.

GPU CUDA FP16 batch 1 preferencial. Se GPU indisponível ou falha genuína de recurso não resolvida no perfil previsto, reiniciar campanha em CPU FP32 com novo perfil/ID; nunca misturar perfis na análise principal. Falha de I/O não é falha de GPU. Preservar histórico, execução parcial e manifests. Entregáveis conforme parecer 02-B §4.4; STOP antes de 03. Não acrescentar kNN, Mahalanobis ou outros fatores à campanha 02-C.

## 6. Referencial e usos futuros

Incorporar extensão matemática v1.1 ao referencial principal em versão consolidada, preservar v1.0 e extensão original com hashes e changelog. Classificar cada equação como identidade matemática, hipótese, método testado ou proposta não testada. Distância maximin para seleção de candidatos, comparação D/I-ótimo sob mesmo orçamento e análise de posto/variância preditiva; em mistura usar coordenadas independentes de dimensão q-1 (ilr apenas quando positivo). Região elipsoidal de ruídos contínuos correlacionados, calibrada em ruídos reais, não na covariância dos quatro atributos pré-geração; extremos f(x) ± rho sqrt(a(x)^T Sigma_z a(x)) para média condicional linear nos ruídos, não erro residual. Ruídos categóricos por cenários. Monitoramento pós-geração precisa de variáveis não tautológicas e validação prospectiva. Não promover técnica para Static/Adaptive sem experimento próprio. Nenhuma destas propostas é autorizada para execução agora.

## 7. Decisão humana

PENDENTE. Este parecer recomenda o encerramento condicionado do 02-B.M e a transição ao 02-C após condições acima. Não fabricar autorização nem transformar parecer técnico em assinatura. Se o responsável autorizar expressamente, registrar sua decisão e iniciar somente após os gates de entrada. Não avançar para 03.
