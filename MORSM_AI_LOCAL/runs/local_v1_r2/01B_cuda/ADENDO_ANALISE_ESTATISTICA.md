# Adendo — análise estatística obrigatória (Passo 01-B, campanha local_v1_r2/01B_cuda, protocolo 01B-local-1.1.0)

Saída separada; não altera evidências nem o código congelado. Ferramenta: `analise_estatistica.py` (skill academic-q1). Entradas e relatórios completos: `analysis/stats/`. SHA-256 do relatório antes deste adendo: `428670973143dbf5b2b968f7535934dd4175badec95428781504979eaf974300`.

**Direção dos grupos.** O analisador ordena os grupos alfabeticamente: em idioma, compara EN com PT; em estilo, concise com detailed. A direção usada no relatório é explícita (PT − EN; concise − detailed) e vem do teste de sinais em `analysis/orig_family.csv`. O δ de Cliff impresso pelo analisador é um estimando **não pareado**; por isso o relatório usa as diferenças pareadas por família e o teste de sinais (parecer §2).

| comparação (médias por família, corpus original) | veredito | teste do analisador | achados | código |
| --- | --- | --- | --- | --- |
| total_tokens × estilo (n = 12) | COM RESSALVAS | t pareado = −3,154; p = 0,009 | AVISO: t com dados não normais | 0 |
| total_tokens × idioma (n = 12) | SEM PROBLEMAS | Wilcoxon pareado = 13,5; p = 0,044 | — | 0 |
| CE × estilo (n = 12) | COM RESSALVAS | t pareado = −0,028; p = 0,978 | AVISO: t com dados não normais | 0 |
| CE × idioma (n = 12) | SEM PROBLEMAS | Wilcoxon pareado = 25; p = 0,301 | — | 0 |
| fatorial ln(total_tokens), 32 ensaios | APTO para triagem | R² de predição (LOO) = 0,505 | — | 0 |
| fatorial ln(CE), 32 ensaios | INAPTO sem correção | R² de predição (LOO) = −0,550 | ERRO R2PRED_NEGATIVO; AVISOS GAP_R2, NAO_NORMAL | 1 |

Teste de sinais exato bilateral sobre as diferenças por família (do relatório): total_tokens concise − detailed 10 negativas / 2 positivas, p = 0,0386; total_tokens PT − EN 2/10, p = 0,0386; CE concise − detailed 7/5, p = 0,774; CE PT − EN 3/9, p = 0,146. Valores-*p* nominais e exploratórios (12 famílias escolhidas por desenho, uma geração gulosa por texto).

**ERRO mantido com justificativa** (anexada por `analise_estatistica.py justificar`, código 0): o modelo agrupado da CE não é usado para decidir, otimizar ou estimar efeitos; o protocolo usa contrastes por família, só descritivos. O R² de predição negativo decorre da heterogeneidade entre famílias (CE média de 0,011 em F02 a 3,50 em F07); com 8 ensaios gulosos por família o modelo por família é saturado e não há erro puro. Tema adiado para a RSM, com replicação e bloco.