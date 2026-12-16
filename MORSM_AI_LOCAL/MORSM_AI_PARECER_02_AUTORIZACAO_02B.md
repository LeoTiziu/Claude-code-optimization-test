# MORSM-AI — Parecer científico do Passo 02 e proposta de autorização condicionada do 02-B

## Identificação
- Campanha: `local_v1_r2/02_cuda`; protocolo `02-local-1.0.1`; análise `02-analysis-1.0.1`.
- Relatório auditado: `MORSM_AI_PASSO_02_RELATORIO_FINAL.md`.
- SHA-256 conferido do relatório: `9d35bc0ffbf36aa9596487c2b8946f4914beeb7b1cbac811cc23f2b5ea29a9dd`.
- Parecer técnico: **PASS COM RESSALVAS**. Autorização científica formal depende da aceitação do responsável humano; não registrar aprovação humana fictícia.
- Escopo: revisão dos relatórios, gráficos e registros individuais incluídos no Markdown. Código-fonte, vetores completos, protocolo congelado e ZIP bruto não foram auditados independentemente nesta revisão.

## Evidências e interpretação
- 504 registros individuais únicos, sendo 480 principais e 24 diagnósticos; contabilidade de tokens conferida nos registros. 432 transformações estáticas e 107 testes aprovados conforme relatório. Reprodutibilidade de 149/149 saídas entre campanhas conforme adendo, limitada ao perfil GPU.
- Entropia com logits e suporte fixos: dH/dT = Var_p(logits)/(T³ ln 2) >= 0. Erro relativo máximo reportado 5,86e-7. Valida implementação, não constitui teorema novo nem demonstra melhoria de qualidade.
- Principal: 136/480 sucessos estritos; 216/480 normalizados; 155/480 truncamentos; 210/480 semântica ND. As 80 recuperações por normalização incluem 75 de F04; não generalizar esse ganho.
- Estilo detailed vs concise: +11,50 tokens de entrada; -7,25 de saída observada; +4,25 totais; +15 p.p. sucesso estrito; +18,33 p.p. normalizado. Efeito de estilo mistura conteúdo, comprimento e contrato.
- Sensibilidade recalculada dos registros: excluindo toda F10 (cinco famílias), efeito de estilo em sucesso estrito -1,5 p.p., normalizado +2,5 p.p., tokens totais +9,305; excluindo F10 e F01C (quatro famílias), -24,375 p.p., -19,375 p.p. e +15,8 tokens. Sensibilidades pós-hoc, não exclusões do resultado primário.
- Regressão agrupada de ln(tokens): R²=0,018 e R²pred=-0,012; não utilizar como modelo preditivo, de otimização ou prova de mecanismo causal.
- LOFO: sucesso normalizado com características informacionais AUC agrupada fora da amostra 0,905619; Brier macro 0,150169 vs prevalência 0,288475. Para estrito, Brier 0,274197 vs prevalência 0,226194 (pior). F12 normalizado: AUC 0,326667, Brier 0,49079. Não declarar generalização.
- Pareto de três objetivos é discreto e condicionado a seis famílias. Detailed/T0,9/p0,8: 73,75 tokens, 36,67% estrito, 58,33% normalizado, 20% truncamento; candidato de referência, não ótimo universal. Concise/T0,3/p0,8: menor variância intra, mas apenas 16,67% estrito e 41,67% truncado.
- Teto de 48: custo observado é válido sob esse orçamento, não é comprimento latente sem limite. Greedy 48/96: uma de três respostas truncadas encerra a 75 sem sucesso estrito, duas continuam truncadas.
- Aceitar D21 apenas sob o critério de núcleo válido pré-fixado: 1 divergência estática e 4 posições; diferenças máximas 0,0307 e 0,214 não são equivalência numérica estrita. Verificar evidência de cada exceção e usar política efetiva da biblioteca.

## Pré-condições do 02-B
1. Ler o plano já existente do 02-B, confrontar com este parecer e não substituir silenciosamente seu escopo.
2. Preservar corpus, resultados, hashes e relatórios históricos. Registrar este parecer e, se o responsável autorizar, a decisão em `decisions/02.md` com hash do relatório. Não retroagir alterações.
3. Auditar semanticamente F01C, F10 e F08. F10 original sem premissa não é uma comparação limpa de estilos; mantê-la como diagnóstico legado, criar variante explícita com premissa igual nos dois estilos. Em F01C, verificar a equivalência; em F08, explicitar formas aceitáveis antes de gerar.
4. Criar oráculos independentes, testes positivos/negativos e revisão de exemplos ND; distinguir correção semântica, conformidade, normalização segura e truncamento. Qualquer reclassificação do Passo 02 deve ser adendo versionado, com métricas antigas e novas lado a lado.
5. Congelar fatores, níveis, unidade experimental, critérios e divisão de dados antes da execução. Separar comprimento, conteúdo informativo/clareza e formato quando o desenho permitir; não tratar estilo binário como variável contínua.
6. Ampliar número de tarefas/instâncias independentes por família e incluir famílias externas. Réplicas por semente não substituem diversidade. Separar treino, validação e teste por família/instância de origem, impedindo vazamento de paráfrases.
7. Planejar diagnóstico estocástico de sensibilidade a cap (48 e 96, eventualmente outro nível justificado), pareando prefixos e sementes quando aplicável e mantendo campanhas comparáveis. Se orçamento fixo for objetivo operacional, medir sucesso e truncamento sob o orçamento.
8. Reavaliar efeitos por família, interações e contrastes com incerteza condicional; reportar sensibilidade por família e declarar escopo populacional. Para generalização, avaliar por famílias novas, com incerteza entre tarefas. Usar métodos adequados a binário, contagens limitadas, dispersão e separação; não forçar normalidade ou RSM quadrática.
9. Comparar baseline de prevalência, baseline operacional e baseline + características pré-geração (H_raw_first, pmax, margem). Ajustar escalonamento, seleção e calibração apenas no treino; avaliar AUC por família quando definida, AUC agrupada rotulada, Brier, log loss, calibração e cobertura. Sem CE de referência ou métricas pós-geração como preditores da mesma corrida. Definir critérios de utilidade antes dos resultados.
10. Temperatura/top-p permanecem candidatos. Top-k não demonstrou efeito em geração completa no 02; testar separadamente ou manter como fator candidato. Não interpolar k=0 como número de tokens candidatos (é categoria desativada).
11. Priorizar GPU de 8 GB, batch 1. Se CUDA indisponível ou OOM persistente após diagnóstico, usar CPU com 32 GB, em perfil explícito e separado, registrando dtype, versões, sementes e checkpoints. Falhas de disco/OneDrive devem ser corrigidas na origem; não migrar automaticamente por problema não relacionado à GPU. Não misturar perfis; se necessário, repetir bloco/campanha de forma balanceada. Preferir diretório de escrita local não sincronizado e exportação final com hashes.
12. Executar piloto com critérios de integridade antes de campanha maior. Não avançar ao 02-C, RSM, misturas ou otimização antes da revisão do 02-B. Se modelos falharem em generalização, reportar resultado negativo e propor correção; não ajustar o critério após ver o teste.

## Entregáveis
Relatório científico `MORSM_AI_PASSO_02B_RELATORIO_FINAL.md`, `REPORT_FOR_REVIEW.md` específico do 02-B, adendo estatístico, gráficos, dados por corrida e por célula, manifesto de tarefas e oráculos, protocolos, hashes, testes, ledger, checkpoints, evidências e ZIP. Separar estado computacional, adequação estatística e recomendação científica. Incluir plano versus execução, achados, limitações, decisões não solicitadas e recomendações. Não reutilizar nomes ambíguos na exportação para revisão.

## Decisão final proposta
**Avançar ao 02-B após pré-validação de contratos e congelamento do desenho.** Não repetir integralmente o 02. Não afirmar eficácia universal ou robustez validada. Preservar como evidência exploratória e matemática do sistema.
