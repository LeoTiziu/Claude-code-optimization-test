# Registro de alterações — relatórios rev1 do Passo 02-B.M

Cada unidade alterada, com o texto original e o proposto completos, o tipo (ESTILO, FACTUAL, METODOLÓGICO, EDITORIAL) e o referencial. Nenhum número da análise foi alterado; os números novos vêm das análises de encerramento.

## 1. RELATORIO_FINAL — FACTUAL

**[Texto Original]**

```
é artefato do limiar: os quantis de $1-\hat p$ vêm das probabilidades in-sample do treino, e as externas recebem probabilidades dentro dessa faixa, então o q90 aceita todas. Não significa que $1-\hat p$ não tenha informação;
```

**[Texto Proposto]**

```
não se sustenta como artefato do limiar in-sample, como esta versão dizia: com o limiar refeito por OOF interno (encerramento), o q90 continua aceitando todas as 960 gerações externas (nenhuma tem $1-\hat p$ acima do limiar, isto é, nenhuma recebe de C probabilidade de sucesso tão baixa quanto as 10 % mais baixas do OOF de treino). A constatação vale para esse ponto e essa regra; não é uma explicação causal, e não mostra que $1-\hat p$ discrimine as externas (AUC de C no externo 0,508);
```

**[Por que foi alterado]** FACTUAL: a sensibilidade com OOF interno refutou a explicação dada.

**[Referencial Utilizado]** parecer de encerramento §3 (M08); ADENDO_ENCERRAMENTO_02BM.md §4.

## 2. RELATORIO_FINAL — EDITORIAL

**[Texto Original]**

```
## 0. Resumo
```

**[Texto Proposto]**

```
> **Revisão rev1 (`02BM-closing-1.0.0`).** Este arquivo é a revisão de encerramento do relatório original `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md` (SHA-256 `4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f`), que fica preservado. Mesmo run-id (`02bm_v1`) e mesmos números; as alterações estão em `REGISTRO_DE_ALTERACOES_rev1.md` e as análises novas em `ADENDO_ENCERRAMENTO_02BM.md`. Figuras e tabelas originais: `../02bm_v1/`. Decisão humana registrada em `decisions/02BM_encerramento.md`.

## 0. Resumo
```

**[Por que foi alterado]** EDITORIAL: identificar a revisão e preservar o original.

**[Referencial Utilizado]** parecer de encerramento §3 (adendo, relatório revisado, preservar originais).

## 3. RELATORIO_FINAL — FACTUAL

**[Texto Original]**

```
O resultado negativo não bloqueia o 02-C; o 02-C continua dependendo de `decisions/02B.md` e das pendências do parecer do 02-B (que não está no projeto).
```

**[Texto Proposto]**

```
O resultado negativo não bloqueia o 02-C; o 02-C continua dependendo de `decisions/02B.md` e das pendências do parecer do 02-B, que foi recuperado depois e aplicado no adendo `02B-addendum-1.0.0` (a revisão humana cega continua pendente).
```

**[Por que foi alterado]** FACTUAL: o parecer do 02-B foi recuperado.

**[Referencial Utilizado]** parecer de encerramento §1 e §4.

## 4. RELATORIO_FINAL — FACTUAL

**[Texto Original]**

```
bootstrap_deltas, refit_bootstrap | M-F06, M-F07 |
```

**[Texto Proposto]**

```
bootstrap_deltas, refit_bootstrap_grouped (refit_bootstrap: superado, vazava) | M-F06, M-F07 |
```

**[Por que foi alterado]** FACTUAL: a tabela do plano citava o bootstrap superado sem marcá-lo.

**[Referencial Utilizado]** parecer de encerramento §3: "bootstrap vazado marcado SUPERADO em todos os usos".

## 5. RELATORIO_FINAL — FACTUAL

**[Texto Original]**

```
| bootstrap com reajuste | B = 100, só GROUP × sucesso normalizado × {C, D_LW}, por custo |
```

**[Texto Proposto]**

```
| bootstrap com reajuste | B = 100, só GROUP × sucesso normalizado × {C, D_LW}, por custo; o procedimento congelado (cópias como grupos distintos) vazava e foi superado pela versão agrupada (D48) |
```

**[Por que foi alterado]** FACTUAL: marcar o procedimento superado.

**[Referencial Utilizado]** parecer de encerramento §3.

## 6. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
a Mahalanobis convencional é estável em todos os 12 ajustes de referência
```

**[Texto Proposto]**

```
a Mahalanobis convencional é numericamente estável, pelos critérios pré-especificados, em todos os 12 ajustes de referência
```

**[Por que foi alterado]** METODOLÓGICO: estabilidade numérica não é validade preditiva.

**[Referencial Utilizado]** parecer de encerramento §3 (linguagem).

## 7. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
o shrinkage melhora κ, mas a matriz já era bem condicionada; o ganho numérico não era necessário.
```

**[Texto Proposto]**

```
o shrinkage reduz κ (de 368 para 141 na referência completa), mas κ(S) já estava muito abaixo do limiar pré-especificado (1e8), de modo que a regularização não era necessária para a estabilidade pelo critério do protocolo. Isso não afirma que a matriz seja bem condicionada em sentido absoluto, e estabilidade numérica não é validade preditiva (§6.4).
```

**[Por que foi alterado]** METODOLÓGICO: não afirmar bom condicionamento absoluto.

**[Referencial Utilizado]** parecer de encerramento §3: "dizer menor kappa e estabilidade pelos critérios".

## 8. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
separa melhor as externas (AUC ≈ 0,73).
```

**[Texto Proposto]**

```
separa melhor as externas (AUC ≈ 0,73). Isso é exploratório: o IC não tem ajuste de multiplicidade, a origem externa é um proxy e não um rótulo verdadeiro de fora da distribuição, e o resultado não justifica instalar roteador ou filtro.
```

**[Por que foi alterado]** METODOLÓGICO: não promover kNN.

**[Referencial Utilizado]** parecer de encerramento §2.2 e §3.

## 9. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
mas **dentro das famílias a associação com o sucesso normalizado some** (média dos Spearman +0.015).
```

**[Texto Proposto]**

```
mas **dentro das famílias a associação com o sucesso normalizado não é detectável** (média dos Spearman +0.015; isso não demonstra ausência de sinal dentro das famílias).
```

**[Por que foi alterado]** METODOLÓGICO: não afirmar ausência absoluta de sinal intrafamília.

**[Referencial Utilizado]** parecer de encerramento §3.

## 10. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
A associação agregada é efeito de composição entre famílias
```

**[Texto Proposto]**

```
A associação agregada é compatível com efeito de composição entre famílias
```

**[Por que foi alterado]** METODOLÓGICO: associação agregada não é causal nem mecanismo demonstrado.

**[Referencial Utilizado]** parecer de encerramento §3.

## 11. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
É exatamente o tipo de sinal que não transfere para famílias novas.
```

**[Texto Proposto]**

```
Um sinal desse tipo não tem por que transferir para famílias novas; a transferência não foi testada diretamente.
```

**[Por que foi alterado]** METODOLÓGICO: afirmação não testada.

**[Referencial Utilizado]** revisão adversarial A7; parecer de encerramento §3.

## 12. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
vem da AUC instável dessa família, não de ganho real.
```

**[Texto Proposto]**

```
é compatível com a instabilidade da AUC dessa família (1 evento) e não indica ganho.
```

**[Por que foi alterado]** METODOLÓGICO: afirmação causal sem teste.

**[Referencial Utilizado]** revisão adversarial A7.

## 13. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
Em cobertura semelhante, $1-\hat p$ tem risco igual ou menor:
```

**[Texto Proposto]**

```
Nos pontos de cobertura próxima citados a seguir, $1-\hat p$ tem risco menor (as curvas completas se cruzam; ver o parágrafo de encerramento abaixo):
```

**[Por que foi alterado]** METODOLÓGICO: afirmação direcional contradita por parte das curvas.

**[Referencial Utilizado]** revisão adversarial A2; parecer de encerramento §3 (M08).

## 14. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
e em cobertura semelhante não supera a probabilidade prevista por C.
```

**[Texto Proposto]**

```
e, nas curvas risco–cobertura, D²_LW e a probabilidade prevista por C se cruzam, sem superioridade de nenhuma (descritivo).
```

**[Por que foi alterado]** METODOLÓGICO: idem.

**[Referencial Utilizado]** revisão adversarial A2.

## 15. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
**Interpretação (causas prováveis do resultado negativo).**
```

**[Texto Proposto]**

```
**Interpretação (hipóteses explicativas do resultado negativo, não testadas como causas).**
```

**[Por que foi alterado]** METODOLÓGICO: não afirmar causas.

**[Referencial Utilizado]** revisão adversarial A7.

## 16. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
a distância captura sobretudo a região ocupada por cada família, e a taxa de sucesso de uma família nova não segue a da região que ela ocupa.
```

**[Texto Proposto]**

```
a distância parece capturar sobretudo a região ocupada por cada família, e nada indica que a taxa de sucesso de uma família nova siga a da região que ela ocupa.
```

**[Por que foi alterado]** METODOLÓGICO: idem.

**[Referencial Utilizado]** revisão adversarial A7.

## 17. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
"longe do centro" não identifica "família nova", ao passo que o kNN, que olha a vizinhança local, identifica melhor.
```

**[Texto Proposto]**

```
"longe do centro" não identificou "família nova"; o kNN, que olha a vizinhança local, teve AUC de origem maior neste conjunto (exploratório, IC sem ajuste de multiplicidade, origem externa é proxy; não promovido).
```

**[Por que foi alterado]** METODOLÓGICO: não promover kNN.

**[Referencial Utilizado]** parecer de encerramento §2.2; revisão adversarial A7.

## 18. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
sucesso e falha dependem do conteúdo da tarefa (F08 falha quase sempre), algo que a primeira posição do prefixo não revela.
```

**[Texto Proposto]**

```
sucesso e falha parecem depender sobretudo do conteúdo da tarefa (F08 falha quase sempre), que os atributos da primeira posição do prefixo não captaram nestes dados.
```

**[Por que foi alterado]** METODOLÓGICO: idem.

**[Referencial Utilizado]** revisão adversarial A7.

## 19. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
H4 só diagnóstica (abstém por família nova, sem superar $1-\hat p$ em cobertura semelhante)
```

**[Texto Proposto]**

```
H4 só diagnóstica (abstém sobretudo por família nova; as curvas de D²_LW e de $1-\hat p$ se cruzam, sem superioridade de nenhuma)
```

**[Por que foi alterado]** METODOLÓGICO: revisão adversarial A2.

**[Referencial Utilizado]** revisão adversarial A2.

## 20. RELATORIO_FINAL — FACTUAL

**[Texto Original]**

```
precisa ser fornecido para que as correções obrigatórias sejam feitas; o arquivo não está no projeto.
```

**[Texto Proposto]**

```
precisa ser fornecido para que as correções obrigatórias sejam feitas; o arquivo não está no projeto. **(rev1: recuperado depois e aplicado no adendo `02B-addendum-1.0.0`.)**
```

**[Por que foi alterado]** FACTUAL: pergunta desatualizada.

**[Referencial Utilizado]** revisão adversarial A5.

## 21. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
e o estado do item (iv) (DIAGNÓSTICO APENAS) não depende dela.
```

**[Texto Proposto]**

```
e o estado do item (iv) (DIAGNÓSTICO APENAS) não depende dela.

**Encerramento (rev1): limiares de $\hat p$ por OOF interno.** O parecer de encerramento pediu refazer os limiares de $1-\hat p$ e $1-|2\hat p-1|$ com probabilidades fora da amostra internas ao treino externo (C reajustado com escolha de C aninhada, agrupado por instância), sem usar desfechos de teste. No q90 (cobertura → risco entre aceitos): GROUP — D²_LW 0,884 → 0,482, $1-\hat p$ OOF 0,914 → 0,455, $1-|2\hat p-1|$ OOF 0,903 → 0,484; LOFO — 0,708 → 0,425, 0,866 → 0,440, 0,875 → 0,486; externo — 0,844 → 0,470, 1,000 → 0,510, 0,844 → 0,533. As coberturas realizadas continuam diferentes entre as regras, então a comparação é descritiva; a linha "LW − fail" da tabela acima compara coberturas diferentes e não sustenta superioridade de nenhuma regra. Nas curvas completas, comparando cada ponto de D²_LW com o ponto de $1-\hat p$ (limiar OOF) de cobertura mais próxima, até 0,05 de distância: GROUP: 8 pares, D²_LW com risco menor em 0, $1-\hat p$ em 8; LOFO: 5 pares, D²_LW com risco menor em 1, $1-\hat p$ em 4; externo: 4 pares, D²_LW com risco menor em 4, $1-\hat p$ em 0. As curvas se cruzam e nenhuma superioridade é afirmada. O OOF interno também não aproximou a cobertura realizada da nominal (q90 de $1-\hat p$: GROUP -0,002 (in-sample) → 0,014 (OOF); LOFO -0,016 (in-sample) → -0,034 (OOF)). O gate (iv) não muda. Detalhes, empates no limiar, rejeitados, falhas e custos entre rejeitados: `ADENDO_ENCERRAMENTO_02BM.md` §4 e Figura M-F11.

Custos observados e falhas entre rejeitados no q90 da execução congelada (o protocolo pedia e a versão original não exibia):

| scheme | score | n | n_accepted | coverage | risk | fail_rejected | successes_rejected | tokens_accepted_mean | tokens_rejected_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | LW | 2160 | 1910 | 0.8843 | 0.4822 | 0.58 | 105 | 87.444 | 89.056 |
| GROUP | E | 2160 | 1930 | 0.8935 | 0.4746 | 0.6522 | 80 | 85.3964 | 106.378 |
| GROUP | kNN | 2160 | 2010 | 0.9306 | 0.4905 | 0.5333 | 70 | 88.9134 | 70.44 |
| GROUP | fail | 2160 | 1940 | 0.8981 | 0.4433 | 0.9364 | 14 | 84.8046 | 112.55 |
| GROUP | err | 2160 | 1945 | 0.9005 | 0.4823 | 0.5953 | 87 | 88.218 | 82.3163 |
| LOFO | LW | 2160 | 1530 | 0.7083 | 0.4248 | 0.6603 | 214 | 85.2569 | 93.3952 |
| LOFO | E | 2160 | 1480 | 0.6852 | 0.4588 | 0.5691 | 293 | 79.1074 | 106.181 |
| LOFO | kNN | 2160 | 1100 | 0.5093 | 0.3555 | 0.6368 | 385 | 81.7973 | 93.684 |
| LOFO | fail | 2160 | 1910 | 0.8843 | 0.4476 | 0.844 | 39 | 83.4518 | 119.556 |
| LOFO | err | 2160 | 1905 | 0.8819 | 0.4829 | 0.5725 | 109 | 88.7281 | 79.4314 |
| EXT | LW | 960 | 810 | 0.8438 | 0.4704 | 0.7267 | 41 | 83.337 | 60.1 |
| EXT | E | 960 | 900 | 0.9375 | 0.4922 | 0.7833 | 13 | 81.1856 | 57.5167 |
| EXT | kNN | 960 | 690 | 0.7188 | 0.5551 | 0.3963 | 163 | 80.1159 | 78.6593 |
| EXT | fail | 960 | 960 | 1 | 0.5104 | ND | 0 | 79.7062 | ND |
| EXT | err | 960 | 860 | 0.8958 | 0.5233 | 0.4 | 60 | 80.7395 | 70.82 |
```

**[Por que foi alterado]** METODOLÓGICO: sensibilidade do M08 e custos exigidos pelo protocolo.

**[Referencial Utilizado]** parecer de encerramento §3 (M08); protocolo de autoridade M08.

## 22. RELATORIO_FINAL — FACTUAL

**[Texto Original]**

```
8. Os limiares de $1-\hat p$ usam probabilidades in-sample do treino (o modelo C não tem previsão interna fora da amostra), por isso as coberturas realizadas diferem das nominais.
```

**[Texto Proposto]**

```
8. Na execução congelada, os limiares de $1-\hat p$ usam probabilidades in-sample do treino (as previsões internas fora da amostra de C não foram calculadas), por isso as coberturas realizadas diferem das nominais. O encerramento refaz esses limiares com OOF interno aninhado, como sensibilidade; as coberturas continuam desiguais entre regras, e o desvio da cobertura nominal não diminuiu.
```

**[Por que foi alterado]** FACTUAL: a previsão interna OOF é possível e foi feita no encerramento.

**[Referencial Utilizado]** parecer de encerramento §3 (M08).

## 23. RELATORIO_FINAL — FACTUAL

**[Texto Original]**

```
F08 por estilo e contrato (LOFO, D²_LW):

| style | contract | n | mediana | sinalizadas_q95 |
| --- | --- | --- | --- | --- |
| concise | plain | 9 | 14.107 | 1 |
| concise | structured | 9 | 7.711 | 0 |
| detailed | plain | 9 | 4.551 | 0 |
| detailed | structured | 9 | 5.249 | 0 |
```

**[Texto Proposto]**

```
F08 por estilo e contrato (LOFO, D²_LW; limiar q95 da referência sem F08 = 9,867):

| style | contract | n | sinalizadas_q95 (contagem) | proporção | mediana |
| --- | --- | --- | --- | --- | --- |
| concise | plain | 9 | 9 | 1 | 14.107 |
| concise | structured | 9 | 0 | 0 | 7.711 |
| detailed | plain | 9 | 0 | 0 | 4.551 |
| detailed | structured | 9 | 0 | 0 | 5.249 |

Na versão original a coluna `sinalizadas_q95` era a proporção (média do indicador), não a contagem: o "1" de concise/plain significava 9/9. Recontagem a partir dos escores LOFO e do limiar: 9 de 36 sinalizadas, soma dos quatro estratos = 9, igual à taxa de 25 % do §6.2. As duas tabelas eram consistentes; o rótulo estava errado.
```

**[Por que foi alterado]** FACTUAL: coluna rotulada como contagem era proporção.

**[Referencial Utilizado]** parecer de encerramento §3 (F08).

## 24. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
**Achado.** Os escores são estáveis: retirar uma família
```

**[Texto Proposto]**

```
**Achado.** A ordenação é estável pelo critério pré-especificado (Spearman ≥ 0,80) nas variantes avaliadas: retirar uma família
```

**[Por que foi alterado]** METODOLÓGICO: não afirmar estabilidade universal.

**[Referencial Utilizado]** parecer de encerramento §3 (M10).

## 25. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
e usar médias de instância, que sinalizam 29 % das variantes porque a referência perde a variação entre variantes da mesma instância.
```

**[Texto Proposto]**

```
e usar médias de instância, que sinalizam 29,17 % das variantes (concordância da sinalização com a primária 77,56 %), o que é compatível com a perda, nessa referência, da variação entre variantes da mesma instância. A concordância global é inflada pelos negativos, que predominam; o Jaccard das variantes sinalizadas (Figura M-F12, adendo de encerramento §5) mede a coincidência dos positivos e vai de 0,23 a 0,76 contra a primária. Não se afirma estabilidade universal da referência; OAS fica ND por não ter limiar.
```

**[Por que foi alterado]** METODOLÓGICO: concordância inflada por negativos; Jaccard.

**[Referencial Utilizado]** parecer de encerramento §3 (M10).

## 26. RELATORIO_FINAL — EDITORIAL

**[Texto Original]**

```
Figuras: 10/10 com número de marcas conferido contra os dados (`analysis/figure_checks.csv`). Estado: **COMPUTACIONAL_COMPLETO**.
```

**[Texto Proposto]**

```
Figuras: 10/10 com número de marcas conferido contra os dados (`analysis/figure_checks.csv`). Estado: **COMPUTACIONAL_COMPLETO**. O estado se apoia nas 11 verificações reais da execução principal e nas 6 do adendo; as 2 linhas gravadas com ok fixo não contam e não entram em nenhum gate (o gate científico não usa verificações de integridade nem o bootstrap com reajuste, nem o agrupado nem o superado).
```

**[Por que foi alterado]** EDITORIAL: explicitar o que sustenta o gate.

**[Referencial Utilizado]** parecer de encerramento §3 (D46/D48).

## 27. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
**Achado.** A geometria dos quatro atributos é estável e bem condicionada, mas a distância ao centro não acrescenta
```

**[Texto Proposto]**

```
**Achado.** A geometria dos quatro atributos é numericamente estável pelos critérios pré-especificados (o que não é validade preditiva), mas a distância ao centro não acrescenta
```

**[Por que foi alterado]** METODOLÓGICO: estabilidade numérica não é validade preditiva.

**[Referencial Utilizado]** parecer de encerramento §3.

## 28. RELATORIO_FINAL — METODOLÓGICO

**[Texto Original]**

```
A associação entre distância e sucesso existe entre famílias e desaparece dentro delas.
```

**[Texto Proposto]**

```
A associação entre distância e sucesso aparece no agregado entre famílias, não é causal e não é detectável dentro delas.
```

**[Por que foi alterado]** METODOLÓGICO: idem §6.3.

**[Referencial Utilizado]** parecer de encerramento §3.

## 29. RELATORIO_FINAL — FACTUAL

**[Texto Original]**

```
| parecer do 02-B | MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md ausente: correções obrigatórias pendentes (ADENDO_PENDENCIAS_02B.md) |
```

**[Texto Proposto]**

```
| parecer do 02-B | MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md ausente na execução; recuperado depois (SHA-256 b8589a71…) e aplicado no adendo `02B-addendum-1.0.0` |
```

**[Por que foi alterado]** FACTUAL: parecer recuperado.

**[Referencial Utilizado]** parecer de encerramento §1.

## 30. RELATORIO_FINAL — EDITORIAL

**[Texto Original]**

```
e a execução principal não foi recalculada.
```

**[Texto Proposto]**

```
e a execução principal não foi recalculada. **Encerramento (rev1):** o parecer de encerramento aceitou tecnicamente D46 e D48 como correções documentadas, condicionadas à preservação da tentativa e das versões; esta revisão usa o identificador `02BM-closing-1.0.0`, mantém o run-id `02bm_v1` e preserva os manifestos antigos.
```

**[Por que foi alterado]** EDITORIAL: registrar a aceitação técnica de D46/D48.

**[Referencial Utilizado]** parecer de encerramento §3.

## 31. RELATORIO_FINAL — EDITORIAL

**[Texto Original]**

```
## 12. Perguntas ao avaliador
```

**[Texto Proposto]**

```
**Decisão humana registrada (rev1).** Texto do responsável, 16/12/2026: "Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos." (`decisions/02BM_encerramento.md`). O responsável também pediu que não se fizessem novos experimentos de Mahalanobis ou kNN e que a fundamentação matemática fosse preservada para usos futuros (referencial consolidado v1.1). Isso não autoriza o 02-C.

**Recomendações técnicas do parecer de encerramento (não são decisão humana):** encerrar a linha preditiva neste desenho; tratar o kNN como hipótese exploratória para estudo prospectivo independente, fora do 02-C; aceitar tecnicamente D46 e D48 como correções documentadas. A aceitação humana de D46/D48 continua pendente.

## 12. Perguntas ao avaliador (originais; as respostas técnicas estão no parecer de encerramento, e a decisão humana se limita ao parágrafo acima)
```

**[Por que foi alterado]** EDITORIAL: registrar a decisão humana real, separada das recomendações técnicas.

**[Referencial Utilizado]** decisão do responsável; parecer de encerramento §2 e §7; revisão adversarial A5 e A14.

## 32. RELATORIO_FINAL — EDITORIAL

**[Texto Original]**

```
](figures/
```

**[Texto Proposto]**

```
](../02bm_v1/figures/
```

**[Por que foi alterado]** EDITORIAL: figuras originais ficam na pasta da execução (10 ocorrências).

**[Referencial Utilizado]** preservar originais.

## 33. REPORT_FOR_REVIEW — EDITORIAL

**[Texto Original]**

```
Relatório completo: `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md`, SHA-256 `4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f`.
```

**[Texto Proposto]**

```
**Revisão rev1 (`02BM-closing-1.0.0`).** Relatório completo revisado: `MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md`, SHA-256 `41c5e1492665bce891da955377ffcc861066425d192d56054254911044da2f6b`; original `MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md`, SHA-256 `4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f`, preservado.
```

**[Por que foi alterado]** EDITORIAL: apontar a revisão.

**[Referencial Utilizado]** parecer de encerramento §3.

## 34. REPORT_FOR_REVIEW — ESTILO

**[Texto Original]**

```
O +0,000 de -\hat p$ no externo
```

**[Texto Proposto]**

```
O +0,000 de $1-\hat p$ no externo
```

**[Por que foi alterado]** ESTILO: erro de digitação (fórmula sem "$1").

**[Referencial Utilizado]** parecer de encerramento §3: "corrigir typo do REPORT FOR REVIEW em 1-p".

## 35. REPORT_FOR_REVIEW — METODOLÓGICO

**[Texto Original]**

```
Em cobertura semelhante, $1-\hat p$ tem risco igual ou menor (GROUP: 0.435 vs 0.376 a ~0.71; LOFO: 0.425 a 0.71 vs 0.374 a 0.68). As coberturas são próximas, não iguais.
```

**[Texto Proposto]**

```
Nos pontos de cobertura próxima citados, $1-\hat p$ tem risco menor (GROUP: 0.435 vs 0.376 a ~0.71; LOFO: 0.425 a 0.71 vs 0.374 a 0.68), mas as curvas completas se cruzam (GROUP: 8 pares, D²_LW com risco menor em 0, $1-\hat p$ em 8; LOFO: 5 pares, D²_LW com risco menor em 1, $1-\hat p$ em 4; externo: 4 pares, D²_LW com risco menor em 4, $1-\hat p$ em 0): nenhuma superioridade é afirmada.
```

**[Por que foi alterado]** METODOLÓGICO: afirmação direcional contradita por parte das curvas.

**[Referencial Utilizado]** revisão adversarial A2.

## 36. REPORT_FOR_REVIEW — FACTUAL

**[Texto Original]**

```
O +0,000 de $1-\hat p$ no externo é artefato do limiar in-sample (o q90 aceita todas as externas), não falta de informação.
```

**[Texto Proposto]**

```
O +0,000 de $1-\hat p$ no externo não se sustenta como artefato do limiar in-sample, como esta versão dizia: com o limiar refeito por OOF interno, o q90 continua aceitando todas as externas (constatação para esse ponto e essa regra, não explicação causal); isso não indica que $1-\hat p$ discrimine as externas (AUC 0,508). Sensibilidade do encerramento, com limiares de $\hat p$ por OOF interno aninhado (q90, cobertura → risco): GROUP D²_LW 0,884 → 0,482 vs $1-\hat p$ 0,914 → 0,455; LOFO 0,708 → 0,425 vs 0,866 → 0,440; externo 0,844 → 0,470 vs 1,000 → 0,510. Coberturas desiguais: comparação só descritiva.
```

**[Por que foi alterado]** FACTUAL: a explicação original não se sustenta no q90 externo; resultado da sensibilidade.

**[Referencial Utilizado]** parecer de encerramento §3 (M08).

## 37. REPORT_FOR_REVIEW — METODOLÓGICO

**[Texto Original]**

```
vem quase toda de separar famílias;
```

**[Texto Proposto]**

```
vem em grande parte de separar famílias (sem afirmar ausência de sinal dentro delas: 0,583 sem F08);
```

**[Por que foi alterado]** METODOLÓGICO: não afirmar ausência de sinal intrafamília.

**[Referencial Utilizado]** revisão adversarial A7.

## 38. REPORT_FOR_REVIEW — FACTUAL

**[Texto Original]**

```
(LOFO: mediana 6.10, 25 % acima do q95; a mais atípica é F01C, 58 %)
```

**[Texto Proposto]**

```
(LOFO: mediana 6.10, 25 % acima do q95, isto é, 9 de 36, todas em concise/plain; a mais atípica é F01C, 58 %)
```

**[Por que foi alterado]** FACTUAL: reconciliação F08.

**[Referencial Utilizado]** parecer de encerramento §3 (F08).

## 39. REPORT_FOR_REVIEW — FACTUAL

**[Texto Original]**

```
CPU: execução completa 154 s (predição aninhada 37 s; bootstrap com reajuste 81 s).
```

**[Texto Proposto]**

```
CPU: execução principal 154 s (predição aninhada 37 s; bootstrap com reajuste congelado, superado, 81 s), sem o adendo pós-revisão D48 (83 s: bootstrap agrupado 80 s, teste metamórfico nas 12 dobras 4 s). A sensibilidade do M08 no encerramento levou 6 s.
```

**[Por que foi alterado]** FACTUAL: os 154 s não incluem o adendo.

**[Referencial Utilizado]** parecer de encerramento §3: "auditar se os 154 s incluem adendo".

## 40. REPORT_FOR_REVIEW — EDITORIAL

**[Texto Original]**

```
## Perguntas para decisão humana
```

**[Texto Proposto]**

```
## Decisão humana e pendências (rev1)

Decisão do responsável, 16/12/2026: "Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos." (`decisions/02BM_encerramento.md`); sem novos experimentos de Mahalanobis ou kNN. Recomendações técnicas do parecer de encerramento (não são decisão humana): kNN só como hipótese exploratória fora do 02-C; D46/D48 aceitos tecnicamente (aceitação humana pendente). Parecer do 02-B recuperado e aplicado (adendo `02B-addendum-1.0.0`). O 02-C continua dependendo de `decisions/02B.md` e da revisão humana cega.

## Perguntas originais (respostas técnicas no parecer de encerramento)
```

**[Por que foi alterado]** EDITORIAL: registrar decisão real.

**[Referencial Utilizado]** decisão do responsável; parecer de encerramento §2, §4 e §7.
