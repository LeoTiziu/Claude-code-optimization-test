# Passo 02-C — Revisão adversarial (reviewer2) e tratamento dos achados

Revisão independente (agente `academic-q1:reviewer2`, contexto novo, sem permissão de edição) feita sobre o relatório, o REPORT_FOR_REVIEW, o protocolo, as tabelas e o código, em 16/12/2026, antes do fechamento. O revisor conferiu contas e tabelas contra os CSVs e o código e não encontrou achado crítico. Pareamento, bootstrap por caso, inversão de sinais (zeros contam como diferença 0) e Holm foram considerados corretos, e os números do texto batem com as tabelas.

## Achados (resumo do revisor)

- A1. MAIOR. Linguagem causal na leitura post hoc D60 ("melhora o conteúdo", "induz", "compensam") e em §11; os dados não distinguem melhora de conteúdo de mudança no modo de falha (10 das 13 falhas de sintaxe de F0 são cerca integral sem função; nenhuma em F1–F3).
- A2. MAIOR. IC e p na tabela post hoc parecem confirmatórios numa regra escolhida depois de ver os dados; faltava rotular e declarar o número de variantes.
- A3. MAIOR. Sucesso estrito = 0 em todos os braços e 55/144 em `invalida_sintaxe`: S mede formato e conteúdo juntos; isso faltava na interpretação e nas limitações.
- A4. MAIOR. ΔT_in é determinado pelo desenho; testar ΔT/ΔT_in é vacuoso; p do Friedman de T aparecia como "0,000".
- A5. MAIOR. Sem poder nem menor efeito detectável; o resultado em S é inconclusivo, não nulo.
- A6. MAIOR. IC degenerado em F3−F2 e F1−F3 (S) com ≤ 3 casos não nulos.
- A7. MAIOR. Regressão e frações de testes condicionam em saídas determinadas (seleção pós-tratamento); faltava o pior caso; B0 com denominador 36 e taxa 0 não é comparável.
- A8. MENOR/MAIOR. Dominância de Pareto sem incerteza; B0 não dominado trivialmente.
- A9. MENOR. O contraste com B0 é trivial.
- A10. MENOR. Variância com ddof = 0 e R = 3: viés não declarado.
- A11. MENOR. O veredito do analisador pode soar como aval metodológico.
- A12. MENOR. p não ajustados de métricas exploratórias não devem ser citados nos achados.
- A13. MENOR. ZIP e manifesto não vistos pelo revisor.
- A14. MENOR. §10 sem a ressalva científica (PASS operacional; resultado inconclusivo).

## Tratamento dos achados

| Achado | Estado | Tratamento |
|---|---|---|
| A1 | CORRIGIDO | §9/REPORT_FOR_REVIEW reescritos como "diferença descritiva na composição das falhas", com as contagens de cerca integral por braço e a frase explícita de que os dados não distinguem melhora de conteúdo de mudança do modo de falha; §11 sem linguagem causal. |
| A2 | CORRIGIDO | Tabela post hoc sem IC nem p (só Δ e contagens por caso); colunas rotuladas "(exploratório)"; declarada a única variante de extração considerada. |
| A3 | CORRIGIDO | Parágrafo "O que S mede" (estrito = 0; contagem de `invalida_sintaxe`) e limitação nova "S confunde formato e conteúdo". |
| A4 | CORRIGIDO | Achados passam a dar ΔT como aritmético (parcela de entrada) e a inferência exploratória só em ΔT_out; nota em §8.4; p do analisador formatado como "< 0,001" com explicação. |
| A5 | CORRIGIDO | Interpretação e REPORT_FOR_REVIEW: "inconclusivo, e não nulo", com a amplitude dos intervalos; limitação sobre ausência de cálculo de poder. |
| A6 | CORRIGIDO | Coluna `nota` marca "IC degenerado (≤ 3 casos não nulos)"; os achados passam a dar só contagens nesses casos; esses contrastes não são citados como IC que exclui zero. |
| A7 | CORRIGIDO | Pior caso (`reg_*_pior_caso`, toda tentativa não determinada = regressão, sobre 36); descrições das métricas marcam "só determinadas; seleção pós-tratamento"; B0 retirado da tabela de regressão como "não aplicável por construção". |
| A8 | CORRIGIDO | B0 fora da dominância (referência, marcador quadrado); texto diz que a dominância é sobre médias, sem incerteza, e não ordena as estratégias. |
| A9 | CORRIGIDO | Frase explícita de que o contraste com B0 é trivial e só informa custo incremental. |
| A10 | CORRIGIDO | Nota sobre ddof = 0, viés (R − 1)/R e uso só descritivo. |
| A11 | CORRIGIDO | Nota de que o veredito se refere só aos pressupostos do Friedman. |
| A12 | MANTIDO/DECLARADO | Os achados citam p só de S (com Holm); latência e T_out ficam como exploratórios, sem p citados nos achados; a tabela completa continua com todos os p, marcada como não ajustada. |
| A13 | VERIFICADO NO FECHAMENTO | Manifesto e ZIP são gerados depois do relatório, com reverificação de cada SHA-256 (no ZIP e no disco) pelo próprio script; o resultado é registrado em `analysis/STATUS.json` e na exportação. |
| A14 | CORRIGIDO | §10: PASS declarado operacional; resultado confirmatório inconclusivo; o único sinal vem de análise post hoc; gate computacional não equivale a aprovação científica. |
