# Protocolo experimental — rascunho v0 (NÃO congelado)

Status: rascunho para revisão humana. Congela-se como v1 depois do piloto,
antes da campanha de modelagem, com hash SHA-256 registrado em DECISIONS.md.

## Unidade experimental

Uma execução independente de um workload padronizado (sequência de 10 tarefas de
um projeto) sob uma configuração atribuída, iniciada de cópia nova do estado
inicial congelado (`runner.tree_sha256`). Testes, chamadas de ferramenta e
requisições dentro do ensaio **não** são observações independentes.

## Fatores e níveis

`config/factors.yaml` (X1, X2, C1 na campanha inicial) e `config/noise.yaml`
(Z1, Z2). Níveis provisórios; recalibração no piloto.

## Delineamento da Fase 2

`experiment/design/cad_phase2.csv`: 64 corridas (56 + 8 réplicas, 2 por projeto no bloco seguinte), 16 por projeto, blocos fixos por projeto, ordem aleatória por semente 20261214. Critério escolhido pela regra D19 (variância de predição na grade de X ≤ 2× a menor; entre os aceitáveis, maior Ds): **D-ótimo**. Modelo: 17 coeficientes + 3 de bloco; 44 g.l. residuais; 20 g.l. de erro puro; N·Var no centro 12,2. Diagnósticos em `cad_phase2_diagnostics.json`.

## Respostas e métricas

`config/objectives.yaml`. Y1 definido em `morsm/telemetry.py` (D01, provisória).
Q por requisito com pesos iguais (D06). Testes não executados ≠ reprovados.

## Análise pré-especificada

1. RSM convencional (só X) e robusta (X, Z, c, blocos) por OLS; Y1 com
   transformação log se resíduos indicarem variância crescente com a média
   (decisão registrada antes de ver os resultados confirmatórios).
2. Seleção do modelo por R² de predição com validação cruzada por projeto
   (leave-one-project-out, reajuste completo), nunca pelo R² de ajuste.
3. Todo modelo ajustado passa pelo analisador estatístico antes de otimizar.
4. Superfícies de média e variância com ΣZ de referência declarada (não a do DOE
   por padrão); análise de sensibilidade a ΣZ.
5. Otimização: enumeração/grade e ε-restrito; NSGA-II só como comparador.
6. Critério de escolha da configuração final congelado antes da validação externa.
7. Não inferioridade de Q com margem candidata de 2 pontos, pareada por workload.

## Critérios de interrupção

`config/budget.yaml` (`stop_conditions`).

## Ameaças já identificadas

L01–L12 em `reports/environment/limitations_register.md`; em especial
isolamento (L06), compactação inatingível com Z1 ≤ 45k (L02) e contaminação por
configuração global do usuário (L05).
