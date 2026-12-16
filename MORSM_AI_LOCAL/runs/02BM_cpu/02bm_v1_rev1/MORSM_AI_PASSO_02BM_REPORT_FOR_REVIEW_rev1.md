# MORSM-AI — Passo 02-B.M (Mahalanobis): REPORT FOR REVIEW

**Revisão rev1 (`02BM-closing-1.0.0`).** Relatório completo revisado: `MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md`, SHA-256 `41c5e1492665bce891da955377ffcc861066425d192d56054254911044da2f6b`; original `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md`, SHA-256 `4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f`, preservado. Protocolo `02BM-local-1.0.0`, análise `02BM-analysis-1.0.0`, run-id `02bm_v1`, CPU, sem inferência de LLM. Estado computacional: **COMPUTACIONAL_COMPLETO**. Revisão científica: pendente. Recomendação proposta: **PASS COM RESSALVAS** (integridade aprovada; resultado negativo para Mahalanobis).

## O que foi feito

Reanálise das 3120 gerações primárias reais do 02-B (216 variantes de desenvolvimento, 96 externas; 78 instâncias; 624 células). Geometria de uma linha por variante sobre $T_{in}$, $H_{raw,1}$, $p_{max}$ e margem; Euclidiana, Mahalanobis convencional, Ledoit–Wolf, PCA ($T^2$, $Q$) e kNN; referências e limiares ajustados só no treino, inclusive dentro da escolha de C. Onze modelos preditivos em três esquemas (CV por instância, LOFO, externo retrospectivo) e três respostas; abstenção retrospectiva; F08; robustez. Critérios e estados congelados em `PROTOCOL_02BM.md` antes do cálculo.

## Gates

**Computacional:** 11/11 verificações efetivas da execução principal (auditoria da origem 23/23; atributos exatamente invariantes nas 10 gerações; reprodução A/B/C com máx. |ΔBrier| 7.4e-15; manifesto de 9426 arquivos de origem idêntico antes/depois; `torch` não carregado) e 6/6 do adendo pós-revisão (rótulos e custos = 02-B, previsões finitas, teste metamórfico nas 12 dobras, tabelas da tentativa 1 idênticas, limiares reconstruídos); figuras 10/10 com marcas conferidas; testes 30/30 (código 0). Duas linhas da execução principal eram gravadas com ok fixo e não entram na contagem.

**Revisão adversarial** (independente, antes da exportação): confirmou o aninhamento e os números; apontou vazamento no bootstrap com reajuste congelado, itens do protocolo não feitos e verificações que não podiam falhar. Tudo foi tratado no adendo D48, sem recalcular a execução principal; a conclusão não muda.

**Científico** (cada item separado; nenhuma soma de critérios):

| item | estado | evidencia |
| --- | --- | --- |
| (i) estabilidade geométrica | DIAGNÓSTICO APENAS | ajustes LW finitos/posto completo/κ≤1e8/resíduo≤1e−10: True; κ_LW máx 162.1; resíduo máx 4.6e-16; Spearman mediano (sem uma família vs completa) 0.949 |
| (ii) diagnóstico de atipicidade (proxy de novidade) | NÃO DEMONSTRADO | AUC de origem média 0.511 [0.457; 0.564]; taxa > q95: externas 0.098 vs dev retidas 0.050 |
| (iii) valor incremental de predição (D_LW vs C) | NÃO DEMONSTRADO | GROUP: cumpre=False (BS D_LW 0.1949 vs C 0.1942; AUC 0.769 vs 0.772); LOFO: cumpre=False (BS D_LW 0.2424 vs C 0.2307; AUC 0.687 vs 0.696); EXT: cumpre=False (BS D_LW 0.2957 vs C 0.3000; AUC 0.524 vs 0.508) |
| (iv) utilidade exploratória de abstenção (q90 de treino) | DIAGNÓSTICO APENAS | GROUP: redução D²_LW +0.0113 [-0.0030; +0.0275], cobertura 0.884; 1−p̂ +0.0502; LOFO: redução D²_LW +0.0687 [+0.0357; +0.1012], cobertura 0.708; 1−p̂ +0.0459; EXT: redução D²_LW +0.0400 [+0.0086; +0.0734], cobertura 0.844; 1−p̂ +0.0000 |
| (v) necessidade de confirmação em famílias inéditas | NÃO DEMONSTRADO | as 4 famílias externas já foram examinadas no 02-B; nenhuma afirmação de validação é possível sem famílias inéditas |

## Critério de D_LW (sucesso normalizado)

| scheme | Brier_A | Brier_B | Brier_C | Brier_D_LW | AUC_C | AUC_D_LW | cumpre |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | 0.2508 | 0.2483 | 0.1942 | 0.1949 | 0.7719 | 0.7694 | False |
| LOFO | 0.2826 | 0.2967 | 0.2307 | 0.2424 | 0.6958 | 0.6865 | False |
| EXT | 0.2502 | 0.268 | 0.3 | 0.2957 | 0.5079 | 0.5238 | False |

## Comparação C / D_LW / D_E / C_quad

| esquema | Brier C | Brier D_LW | Brier D_E | Brier C_quad | Brier D_kNN | AUC C | AUC D_LW | AUC D_E | AUC C_quad | AUC D_kNN | ΔBrier D_LW − C [IC95] | ΔBrier D_LW − D_E [IC95] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | 0.1942 | 0.1949 | 0.1955 | 0.1912 | 0.1944 | 0.7719 | 0.7694 | 0.7686 | 0.7766 | 0.7712 | +0.0007 [-0.0032; +0.0049] | -0.0006 [-0.0041; +0.0032] |
| LOFO | 0.2307 | 0.2424 | 0.2433 | 0.2632 | 0.2239 | 0.6958 | 0.6865 | 0.6813 | 0.6449 | 0.7205 | +0.0117 [+0.0043; +0.0197] | -0.0009 [-0.0041; +0.0026] |
| EXT | 0.3 | 0.2957 | 0.2946 | 0.3042 | 0.2963 | 0.5079 | 0.5238 | 0.5171 | 0.4541 | 0.5271 | -0.0043 [-0.0076; -0.0009] | +0.0011 [-0.0017; +0.0038] |

Bootstrap com reajuste completo, cópias de cada instância no mesmo grupo (adendo D48; B = 100, GROUP): ΔBrier D_LW − C +0.00137 [-0.00493; +0.00739]. **D_LW não cumpre o critério em nenhum esquema, não se distingue de D_E (sem vantagem específica da covariância) e piora C no LOFO.** A AUC agrupada de C (0.772 em GROUP) vem em grande parte de separar famílias (sem afirmar ausência de sinal dentro delas: 0,583 sem F08); a AUC média por família é 0.492. C_quad não difere de C em GROUP e piora em LOFO. D_kNN melhora a AUC no LOFO, mas é secundário, exploratório (IC sem ajuste de multiplicidade) e não cumpre o critério.

## Atipicidade e F08

AUC de origem (externas vs instâncias novas do desenvolvimento, mesma referência): D²_LW 0.511 [0.457; 0.564]; kNN 0.732 [0.682; 0.779]. Exceto X01, as externas ficam na mesma faixa de distâncias que o desenvolvimento. F08 não é atípica antes da geração quando está na referência e só moderadamente quando sai dela (LOFO: mediana 6.10, 25 % acima do q95, isto é, 9 de 36, todas em concise/plain; a mais atípica é F01C, 58 %). Depois da geração, F08 é de longe a mais atípica. Os atributos pré-geração não antecipam a falha de F08.

## Risco–cobertura

No q90 de treino, D²_LW reduz o risco de falha entre aceitos em LOFO (+0.069 [+0.036; +0.101], cobertura 0.708) e no externo (+0.040), não em GROUP. Nos pontos de cobertura próxima citados, $1-\hat p$ tem risco menor (GROUP: 0.435 vs 0.376 a ~0.71; LOFO: 0.425 a 0.71 vs 0.374 a 0.68), mas as curvas completas se cruzam (GROUP: 8 pares, D²_LW com risco menor em 0, $1-\hat p$ em 8; LOFO: 5 pares, D²_LW com risco menor em 1, $1-\hat p$ em 4; externo: 4 pares, D²_LW com risco menor em 4, $1-\hat p$ em 0): nenhuma superioridade é afirmada. O +0,000 de $1-\hat p$ no externo não se sustenta como artefato do limiar in-sample, como esta versão dizia: com o limiar refeito por OOF interno, o q90 continua aceitando todas as externas (constatação para esse ponto e essa regra, não explicação causal); isso não indica que $1-\hat p$ discrimine as externas (AUC 0,508). Sensibilidade do encerramento, com limiares de $\hat p$ por OOF interno aninhado (q90, cobertura → risco): GROUP D²_LW 0,884 → 0,482 vs $1-\hat p$ 0,914 → 0,455; LOFO 0,708 → 0,425 vs 0,866 → 0,440; externo 0,844 → 0,470 vs 1,000 → 0,510. Coberturas desiguais: comparação só descritiva. A redução vem de rejeitar grande parte das famílias novas para a referência (F01C, F07, F08), com 214 sucessos rejeitados no LOFO. No externo, D²_E reduz o risco mais que D²_LW em coberturas semelhantes. Sem economia de tokens a alegar: nenhuma alternativa foi executada.

## Custos

CPU: execução principal 154 s (predição aninhada 37 s; bootstrap com reajuste congelado, superado, 81 s), sem o adendo pós-revisão D48 (83 s: bootstrap agrupado 80 s, teste metamórfico nas 12 dobras 4 s). A sensibilidade do M08 no encerramento levou 6 s. Cálculo das distâncias: frações de segundo. Os atributos exigiriam, em uso futuro, um prefill do modelo por prompt (não medido).

## Limitações principais

Retrospectivo e não confirmatório (externas já vistas); 6 + 4 famílias; bootstrap de previsões fixas condicionado aos ajustes (o com reajuste cobre só GROUP, C e D_LW); limiares empíricos sem cobertura formal; poucos eventos em truncamento externo (3) e em F08 (1/360); atributos de um único modelo; M08 não mede alternativas para os rejeitados. IC sem ajuste de multiplicidade; calibração do tamanho de referência no LOIO não feita. Desvios: D46 (erro de código na tentativa 1, corrigido com o mesmo run-id; as tabelas de M01–M07 da tentativa são idênticas às válidas); D47 (parecer do 02-B ausente); D48 (adendo pós-revisão: bootstrap com reajuste agrupado no lugar do congelado, que vazava; tabelas faltantes; verificações reais).

## Adendo estatístico

9 comparações pareadas por instância no analisador obrigatório (uso `explicacao`), códigos de saída [0]: GROUP D_LW − C: SEM PROBLEMAS DETECTADOS; GROUP D_LW − D_E: SEM PROBLEMAS DETECTADOS; GROUP D_LW − C_quad: COM RESSALVAS; LOFO D_LW − C: SEM PROBLEMAS DETECTADOS; LOFO D_LW − D_E: SEM PROBLEMAS DETECTADOS; LOFO D_LW − C_quad: COM RESSALVAS; EXT D_LW − C: SEM PROBLEMAS DETECTADOS; EXT D_LW − D_E: COM RESSALVAS; EXT D_LW − C_quad: SEM PROBLEMAS DETECTADOS.

## Decisão humana e pendências (rev1)

Decisão do responsável, 16/12/2026: "Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos." (`decisions/02BM_encerramento.md`); sem novos experimentos de Mahalanobis ou kNN. Recomendações técnicas do parecer de encerramento (não são decisão humana): kNN só como hipótese exploratória fora do 02-C; D46/D48 aceitos tecnicamente (aceitação humana pendente). Parecer do 02-B recuperado e aplicado (adendo `02B-addendum-1.0.0`). O 02-C continua dependendo de `decisions/02B.md` e da revisão humana cega.

## Perguntas originais (respostas técnicas no parecer de encerramento)

1. Encerrar a linha "Mahalanobis como preditor pré-geração" com este resultado negativo, ou exigir teste em famílias inéditas?
2. Estudar o kNN como sinal de novidade em estudo próprio?
3. Fornecer o parecer `MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md` para as correções pendentes do 02-B.
4. Aceitar D46 e D48 com o mesmo run-id, ou exigir reexecução completa com novo run-id?
5. Registrar `decisions/02B.md` (com hash do relatório do 02-B) quando quiser liberar o 02-C; o 02-B.M não o autoriza.
