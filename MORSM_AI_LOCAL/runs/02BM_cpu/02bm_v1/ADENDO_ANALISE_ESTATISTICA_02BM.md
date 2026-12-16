# Adendo — análise estatística obrigatória do Passo 02-B.M

Ferramenta: `analise_estatistica.py` (skill academic-q1), modo `grupos`, uso `explicacao`: nenhuma decisão, otimização ou escolha de modelo depende destes testes; o critério de D_LW está congelado em `PROTOCOL_02BM.md` §9 e é avaliado por estimativas pontuais agregadas com IC bootstrap. Entradas e saídas completas: `analysis/stats/`.

**Unidade.** O valor de cada instância é o Brier médio das suas gerações (previsões fora da amostra da resposta primária, sucesso normalizado); os dois modelos são pareados por instância (54 no desenvolvimento, 24 nas externas). As instâncias de uma família não são independentes entre si; o IC bootstrap de instâncias dentro da família do relatório continua sendo a referência. Nenhum p-valor trata gerações como independentes.

| esquema | comparacao | n_instancias | diferenca_media | instancias_D_LW_menor_maior | teste | p | efeito | veredito | achados | codigo_saida |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GROUP | Brier por instância: D_LW − C | 54 | +0.00069 | 32/22 | Wilcoxon pareado | 0.561113 | δ de Cliff = −0,00 | SEM PROBLEMAS DETECTADOS | — | 0 |
| GROUP | Brier por instância: D_LW − D_E | 54 | -0.00063 | 30/24 | Wilcoxon pareado | 0.532469 | δ de Cliff = 0,01 | SEM PROBLEMAS DETECTADOS | — | 0 |
| GROUP | Brier por instância: D_LW − C_quad | 54 | +0.00374 | 21/33 | t pareado | 0.419952 | δ de Cliff = −0,03 | COM RESSALVAS | AVISO PRESSUPOSTO: teste t com dados não normais | 0 |
| LOFO | Brier por instância: D_LW − C | 54 | +0.01175 | 30/24 | Wilcoxon pareado | 0.295496 | δ de Cliff = 0,02 | SEM PROBLEMAS DETECTADOS | — | 0 |
| LOFO | Brier por instância: D_LW − D_E | 54 | -0.00086 | 34/20 | Wilcoxon pareado | 0.0391937 | δ de Cliff = 0,04 | SEM PROBLEMAS DETECTADOS | — | 0 |
| LOFO | Brier por instância: D_LW − C_quad | 54 | -0.02074 | 33/21 | t pareado | 0.00900054 | δ de Cliff = 0,14 | COM RESSALVAS | AVISO PRESSUPOSTO: teste t com dados não normais | 0 |
| EXT | Brier por instância: D_LW − C | 24 | -0.00426 | 13/11 | Wilcoxon pareado | 0.128027 | δ de Cliff = 0,02 | SEM PROBLEMAS DETECTADOS | — | 0 |
| EXT | Brier por instância: D_LW − D_E | 24 | +0.00111 | 13/11 | t pareado | 0.621221 | δ de Cliff = 0,01 | COM RESSALVAS | AVISO PRESSUPOSTO: teste t com dados não normais | 0 |
| EXT | Brier por instância: D_LW − C_quad | 24 | -0.00850 | 10/14 | Wilcoxon pareado | 0.746926 | δ de Cliff = 0,09 | SEM PROBLEMAS DETECTADOS | — | 0 |

**Leitura conjunta com o relatório.** O teste do analisador compara a distribuição das diferenças por instância (cada instância pesa igual; teste de postos quando os dados não são normais); o IC do relatório é do Brier agregado de todas as gerações, com bootstrap de instâncias dentro da família. São estimandos diferentes e podem divergir: no LOFO, por exemplo, o IC agregado de D_LW − C exclui zero (D_LW pior), enquanto o teste por instância não detecta diferença. Em nenhuma das duas leituras D_LW melhora C de forma detectável no desenvolvimento.

Resumo: 9 comparações; códigos de saída [0]; comparações com algum ERRO: 0. Nenhum ERRO a justificar.
