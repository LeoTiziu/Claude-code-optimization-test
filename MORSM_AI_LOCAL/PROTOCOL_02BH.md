# PROTOCOL_02BH — Auditoria dos avaliadores por revisão cega (protocolo `02BH-local-1.0.0`)

Congelado antes da abertura da chave e de qualquer comparação (hash em `protocol/FROZEN_02BH.json`). Sem LLM, sem nova inferência, sem `eval`/`exec`; CPU.

## 1. Entradas e integridade

- Pacote cego original e arquivo revisado (hashes em `decisions/02BH.md`), lidos com `keep_default_na=False`, `dtype=str` e `encoding='utf-8-sig'` (aceita com e sem BOM). Literais como `null` são preservados.
- Bloqueia a etapa se: `review_id` não for único ou o conjunto diferir do pacote; alguma das colunas `familia`, `formato_exigido`, `gabarito`, `saida_original` ou `terminou_com_EOS` diferir do pacote; ou houver valor fora dos vocabulários `formato_conforme` ∈ {sim, não, ND}, `semantica` ∈ {correta, incorreta, ND}, `equivalente_nao_conforme` ∈ {sim, não}.
- Conferência dos totais esperados informados pelo responsável. Uma diferença é registrada e não é corrigida.
- Chave lida só depois do congelamento do arquivo revisado. A junção por `review_id` deve ser um a um; cada `run_id` da chave deve existir nos registros do 02-B, com a mesma família e a mesma classe do avaliador primário (verificações registradas).
- Procedência: o que não foi informado fica "não informado". A revisão não é declarada humana nem independente sem confirmação do responsável.

## 2. Classes (seis, multiclasse com ND explícito)

As classes do avaliador primário e do oráculo são as gravadas na chave. A classe da revisão é derivada assim:

1. `sucesso_estrito`: `formato_conforme` = sim e `semantica` = correta.
2. `sucesso_apenas_normalizado`: `semantica` = correta, `formato_conforme` = não, e a saída se torna conforme pela regra congelada de normalização. A regra só retira um bloco integral cercado por ``` (com as tags permitidas); a conformidade é verificada pelo oráculo sobre o texto desembrulhado.
3. `semantica_correta_sem_sucesso`: `semantica` = correta nos demais casos (equivalência sem conformidade). Expressões aritméticas equivalentes **não** são promovidas a sucesso normalizado.
4. `semantica_incorreta`: `semantica` = incorreta.
5. `ND_truncamento`: `semantica` = ND e `terminou_com_EOS` = False.
6. `ND_formato_nao_conforme`: `semantica` = ND e `terminou_com_EOS` = True.

Agregação em três classes (correta = 1–3; incorreta = 4; ND = 5–6).

## 3. Métricas

- A referência é a revisão. Para o avaliador primário e o oráculo: matriz de confusão de 6 e de 3 classes, concordância observada e kappa de Cohen (multiclasse, rótulos fixos).
- Análises binárias com denominador declarado: (a) semântica correta, com ND contado como "não correta" (n = 555) e, à parte, só com os casos completos (excluídos os ND da revisão ou do avaliador); (b) sucesso estrito (classe 1); (c) sucesso normalizado (classes 1–2). Para cada uma: TP, FP, FN, TN, acurácia, precisão, recall, especificidade, F1 e kappa. Uma métrica com denominador zero é ND.
- McNemar exato (binomial, p = 0,5) entre avaliador primário e oráculo, sobre o acerto de cada um em relação à revisão: b = primário certo e oráculo errado; c = o contrário. Aplicável quando b + c > 0.
- IC 95 % percentil por bootstrap de instâncias (B = 2000, semente 20261231), para a concordância em 3 classes, o kappa e a acurácia binária (a) de cada avaliador e para a diferença entre eles. As trajetórias pareadas do teto ficam na mesma instância.
- Recortes: por família, por estrato de seleção, nos 346 casos selecionados por divergência, e com e sem F08 (sensibilidade).
- Amostra enriquecida (346 de 555 são divergências): nenhuma taxa é extrapolada para a campanha.
- O analisador estatístico obrigatório (`analise_estatistica.py`, modo `grupos`, uso `explicacao`) é aplicado à acurácia por instância (avaliador primário × oráculo, pareados por instância).

## 4. Normalização (58 equivalentes não conformes)

Recuperável pela regra congelada, sem regra nova, só quando a retirada de um bloco integral cercado torna a saída conforme e correta. Os demais são classificados pela regra nova que exigiriam (equivalência aritmética, LaTeX, texto extra, representação decimal, outra), por detecção sintática; a observação do revisor é registrada ao lado. Nenhuma reclassificação é aplicada ao histórico.

## 5. F08 (382 registros)

Parâmetros recuperados do texto do prompt (`oracle_02b.extract`); alvo V = variância amostral (divisor n − 1). A saída, sem a cerca, é analisada pela árvore sintática (`ast.parse`, sem avaliar nomes; avaliação numérica só por `oracle_02b._arith`, que aceita + − × ÷, potências limitadas e `sqrt`). Indicadores, que podem acumular:

- valor correto (|valor − √V| ≤ 1e−6);
- denominador fora da raiz (divisão aplicada ao resultado de `sqrt`);
- erro de precedência (divisão aplicada só ao último termo da soma);
- erro de média (todos os termos (xᵢ − c) com o mesmo c ≠ média);
- desvios incorretos (termos que não cobrem os dados, ou diferenças entre pares de dados);
- divisor da variância diferente de n − 1, ou ausente;
- forma canônica `sqrt(N)` com N errado (N = SS/n é divisor populacional; outro valor é erro aritmético);
- representação (LaTeX, texto, decimal);
- truncamento (sem EOS).

A categoria principal segue esta ordem de prioridade: truncamento; correta e conforme; expressão equivalente; representação; denominador fora da raiz; precedência; erro de média; desvios incorretos; divisor; erro aritmético; outros. Divergência entre valor e procedimento = valor correto com algum indicador estrutural de erro, ou estrutura sem erro detectado e valor errado.

## 6. Impacto (sensibilidade, sem extrapolação)

As classes da revisão substituem as do avaliador primário **só nos registros revisados** dos blocos primários (`pres`, `dev_new`, `ext_test`); os demais registros mantêm a classe original. Sob essa substituição são recalculados as taxas de sucesso estrito e normalizado, os contrastes fatoriais e o veredito preditivo A/B/C do 02-B. Os resultados históricos são preservados. A reconsideração de Mahalanobis só ocorre se o veredito de C mudar.

## 7. Gate

C05 é CUMPRIDO só com revisão completa e procedência confirmada pelo responsável como humana e independente. Com a revisão completa e a procedência não confirmada, C05 fica PARCIALMENTE CUMPRIDO e continua bloqueando. C13 não é alterado.
