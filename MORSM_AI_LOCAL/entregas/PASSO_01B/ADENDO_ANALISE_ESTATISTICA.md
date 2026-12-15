# Adendo — análise estatística obrigatória (Passo 01-B, campanha local_v1/01B_cuda)

Saída separada; não altera evidências nem o código congelado. Ferramenta: `analise_estatistica.py regressao` (skill academic-q1), `--uso triagem`, modelo `interacao` (L, S, R codificados −1/+1: EN/PT, concise/detailed, digits/words), 32 ensaios do fatorial. Entradas e relatórios: `analysis/stats/`. SHA-256 do relatório antes deste adendo: `5a78f59bf83efbbbd7ffccac7db6412617e8f7c82047a20d731016406ae43712`.

| resposta | veredito | R² de predição (LOO) | achados | código de saída |
| --- | --- | --- | --- | --- |
| ln(total_tokens) | APTO para triagem | 0,505 | nenhum | 0 |
| CE | INAPTO sem correção | −0,282 | ERRO R2PRED_NEGATIVO; AVISOS: GAP_R2, RESIDUO_ALTO, HETEROCEDASTICIDADE, TRANSFORMACAO | 1 |
| ln(CE) (correção testada) | INAPTO sem correção | −0,550 | ERRO R2PRED_NEGATIVO; AVISOS: GAP_R2, NAO_NORMAL | 1 |

**ERRO mantido com justificativa** (anexada por `analise_estatistica.py justificar`, código 0): o modelo agrupado não é usado para decidir, otimizar ou estimar efeitos. O protocolo calcula contrastes por família (bloco) e os relata só descritivamente. O R² de predição negativo decorre da heterogeneidade entre famílias (CE média de 0,011 em F02 a 3,50 em F07), não modelada sem o termo de bloco; com 8 ensaios por família, o modelo por família é saturado. Nenhuma inferência sobre CE a partir de modelo ajustado; o tema volta na RSM (Passo 03), com replicação e bloco.

**Comparação descritiva com o Colab (efeitos médios entre famílias).** Local: CE/language=0.9623; CE/representation=0.3136; CE/style=1.4491; success/language=-0.125; success/representation=0; success/style=-0.25; total_tokens/language=13.875; total_tokens/representation=0.875; total_tokens/style=32. Histórico (termos L, S, R): CE/L=-0.963522104; CE/R=0.31161292; CE/S=1.45197827; strict_operational_success/L=0.125; strict_operational_success/R=0; strict_operational_success/S=-0.25; total_tokens_observed/L=-13.875; total_tokens_observed/R=0.875; total_tokens_observed/S=32.
Os efeitos de estilo e de representação coincidem em sinal e magnitude. O efeito de idioma tem a mesma magnitude e sinal oposto; isso é compatível com o histórico ter codificado EN = +1, mas a codificação não está documentada no relatório histórico (NÃO SUPORTADO PELAS FONTES DISPONÍVEIS). Aqui, EN = −1 e PT = +1.