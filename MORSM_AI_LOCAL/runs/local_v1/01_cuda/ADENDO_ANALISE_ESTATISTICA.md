# Adendo — análise estatística obrigatória (Passo 01, campanha local_v1/01_cuda)

Saída separada e versionada; não altera o relatório nem o código congelado. Ferramenta: `analise_estatistica.py grupos` (skill academic-q1), `--uso explicacao`, executada em 2026-12-15 sobre as médias por família (unidade experimental): CE com n = 6 famílias; N com n = 12 famílias. Entradas: `analysis/stats/in_*.csv`; relatórios completos: `analysis/stats/passo01_*.md`. Códigos de saída: 0 nos quatro casos.

SHA-256 do relatório gerado na campanha, antes deste adendo: `92CEB11A2CA44602568B8FDBEC592F06F00EA0FF47BB7BA3FCF472C4111D9AC3` (regenerado depois por `run.py 01 --report-only` apenas para incluir este adendo e o log do console no inventário e no ZIP).

| contraste | veredito | teste (escolhido pelo analisador) | achados |
| --- | --- | --- | --- |
| CE_style | COM RESSALVAS | t pareado: estatística = −0,376; p = 0,723; δ de Cliff = 0,00. | [AVISO] PRESSUPOSTO: teste t com dados não normais |
| CE_language | SEM PROBLEMAS DETECTADOS | t pareado: estatística = 0,028; p = 0,979; δ de Cliff = −0,11. | — |
| N_style | SEM PROBLEMAS DETECTADOS | t pareado: estatística = −13,101; p = < 0,001; δ de Cliff = −0,97. | — |
| N_language | SEM PROBLEMAS DETECTADOS | t pareado: estatística = −19,437; p = < 0,001; δ de Cliff = −0,80. | — |

Leitura: os valores-*p* são nominais e descritivos (6 ou 12 famílias escolhidas por desenho, nenhuma hipótese confirmatória pré-registrada no Passo 01). O AVISO em CE × estilo indica que o t pareado não é adequado às diferenças não normais; a interpretação deve usar mediana, sinais por família e δ de Cliff (≈ 0), que não indicam efeito consistente do estilo sobre a CE. Os contrastes de comprimento (N) são consistentes em todas as famílias (sinais 12/12), mas a equivalência semântica das variantes continua pendente de revisão humana.