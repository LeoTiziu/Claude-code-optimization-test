# Adendo — análise estatística obrigatória (Passo 02-B, campanha `local_v1_r2/02B_cuda`, `02B-stats-addendum-1.0.0`)

Saída separada; não altera evidências nem o código congelado. Ferramenta: `analise_estatistica.py` (skill academic-q1), uso `explicacao` (nenhuma decisão ou otimização depende destes resultados). Entradas e relatórios completos: `analysis/stats/`.

**Unidade e pareamento.** Cada comparação usa as instâncias como blocos pareados (54 no desenvolvimento, 24 nas famílias externas); o valor de cada instância é a média das gerações do nível do fator (as combinações dos outros fatores × sementes). Isso evita tratar as milhares de gerações como independentes e mantém o pareamento por instância, mas as instâncias de uma mesma família não são independentes entre si: o intervalo por instância com bootstrap dentro da família e o intervalo entre famílias do relatório continuam sendo a referência.

| conjunto | comparacao | n_blocos | veredito | achados | codigo | diferenca_media_pareada | instancias_pos_neg |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dev | total_tokens × style | 54 | COM RESSALVAS | AVISO: teste t com dados não normais | 0 | 10.63 (detailed − concise) | 52/2 |
| dev | output_tokens × style | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | 0.3 (detailed − concise) | 19/27 |
| dev | success_pp × style | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | -2.778 (detailed − concise) | 14/25 |
| dev | normalized_success_pp × style | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | -4.63 (detailed − concise) | 13/28 |
| dev | truncated_pp × style | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | 0.8333 (detailed − concise) | 9/4 |
| dev | total_tokens × contract | 54 | COM RESSALVAS | AVISO: variâncias diferentes entre grupos (Levene) | 0 | 12.92 (structured − plain) | 54/0 |
| dev | output_tokens × contract | 54 | COM RESSALVAS | AVISO: variâncias diferentes entre grupos (Levene) | 0 | 7.922 (structured − plain) | 40/6 |
| dev | success_pp × contract | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | -2.222 (structured − plain) | 15/22 |
| dev | normalized_success_pp × contract | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | -1.296 (structured − plain) | 20/19 |
| dev | truncated_pp × contract | 54 | COM RESSALVAS | AVISO: variâncias diferentes entre grupos (Levene) | 0 | 8.796 (structured − plain) | 14/0 |
| dev | total_tokens × temperature | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | 1.68 (0.9 − 0.3) | 36/10 |
| dev | output_tokens × temperature | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | 1.68 (0.9 − 0.3) | 36/10 |
| dev | success_pp × temperature | 54 | COM RESSALVAS | AVISO: variâncias diferentes entre grupos (Levene) | 0 | -6.852 (0.9 − 0.3) | 12/26 |
| dev | normalized_success_pp × temperature | 54 | COM RESSALVAS | AVISO: variâncias diferentes entre grupos (Levene) | 0 | -7.222 (0.9 − 0.3) | 10/30 |
| dev | truncated_pp × temperature | 54 | SEM PROBLEMAS DETECTADOS | — | 0 | 1.574 (0.9 − 0.3) | 10/1 |
| test | total_tokens × style | 24 | COM RESSALVAS | AVISO: teste t com dados não normais | 0 | 11.73 (detailed − concise) | 24/0 |
| test | output_tokens × style | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | -0.2667 (detailed − concise) | 9/11 |
| test | success_pp × style | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | 1.042 (detailed − concise) | 9/6 |
| test | normalized_success_pp × style | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | 3.75 (detailed − concise) | 14/7 |
| test | truncated_pp × style | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | -0.2083 (detailed − concise) | 0/1 |
| test | total_tokens × contract | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | 6.025 (structured − plain) | 24/0 |
| test | output_tokens × contract | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | 1.025 (structured − plain) | 17/4 |
| test | success_pp × contract | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | -2.292 (structured − plain) | 5/9 |
| test | normalized_success_pp × contract | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | -0.4167 (structured − plain) | 10/7 |
| test | truncated_pp × contract | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | 0.625 (structured − plain) | 2/0 |
| test | total_tokens × temperature | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | 0.7208 (0.9 − 0.3) | 15/6 |
| test | output_tokens × temperature | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | 0.7208 (0.9 − 0.3) | 15/6 |
| test | success_pp × temperature | 24 | COM RESSALVAS | AVISO: teste t com dados não normais; AVISO: variâncias diferentes entre grupos (Levene) | 0 | -11.88 (0.9 − 0.3) | 4/14 |
| test | normalized_success_pp × temperature | 24 | COM RESSALVAS | AVISO: teste t com dados não normais | 0 | -10.83 (0.9 − 0.3) | 5/17 |
| test | truncated_pp × temperature | 24 | SEM PROBLEMAS DETECTADOS | — | 0 | 0.625 (0.9 − 0.3) | 2/0 |

**Modelo fatorial `passo02b_fatorial_total_tokens`** (execuções do desenvolvimento; ln da resposta; fatores S, C, T codificados ±1; modelo de interação): veredito **APTO COM RESSALVAS para explicacao**, 0 ERRO(S), 4 AVISO(S), código de saída 0.

- AVISO `R2PRED_BAIXO`: o R² de predição é baixo para o uso declarado — R² pred = 0,138 contra R² = 0,143 (limiar heurístico 0,5)
- AVISO `RESIDUO_ALTO`: resíduos estudentizados externos acima de 2,5 sem significância de Bonferroni — linha 120: 3,34; linha 699: 2,73; linha 719: 2,85; linha 960: 2,64; linha 977: 2,57; linha 1021: 2,90; linha 1097: 3,16; linha 1100: 3,16; linha 1112: 2,86; linha 1114: 2,86; linha 1116: 2,86; linha 1117: 2,75; linha 1118: 2,75; linha 1119: 2,75; linha 1132: 3,29; linha 1134: 3,29; linha 1136: 3,29; linha 1141: 3,16; linha 1152: 2,86; linha 1158: 2,75; linha 1160: 2,75; linha 1161: 2,75; linha 1167: 3,74; linha 1174: 3,37; linha 1177: 3,24; linha 1181: 3,24; linha 1193: 2,94; linha 1195: 2,94; linha 1196: 2,94; linha 1198: 2,83; linha 1199: 2,83; linha 1200: 2,83; linha 1201: 2,83; linha 1212: 3,29; linha 1213: 3,29; linha 1216: 3,29; linha 1219: 3,16; linha 1221: 3,16; linha 1232: 2,86; linha 1235: 2,86; linha 1240: 2,75; linha 1241: 2,75; linha 1248: 3,39; linha 1252: 3,53; linha 1253: 3,53; linha 1257: 3,40; linha 1258: 3,40; linha 1259: 3,40; linha 1260: 2,61; linha 1261: 3,40; linha 1277: 2,98; linha 1278: 2,98; linha 1279: 2,98; linha 1281: 2,98; linha 1292: 3,40; linha 1293: 3,40; linha 1295: 3,40; linha 1297: 3,27; linha 1298: 3,27; linha 1300: 3,27; linha 1312: 2,97; linha 1313: 2,97; linha 1314: 2,97; linha 1315: 2,97; linha 1316: 2,53; linha 1317: 2,85; linha 1318: 2,85; linha 1319: 2,85; linha 1320: 2,85; linha 1328: 2,65; linha 1331: 3,33; linha 1332: 3,37; linha 1333: 3,37; linha 1337: 3,24; linha 1339: 3,24; linha 1341: 3,24; linha 1353: 2,94; linha 1354: 2,94; linha 1356: 2,94; linha 1357: 2,83; linha 1360: 2,83; linha 1361: 2,83; linha 1376: 3,29; linha 1377: 2,96; linha 1378: 3,16; linha 1379: 3,16; linha 1392: 2,86; linha 1395: 2,86; linha 1396: 2,86; linha 1397: 2,75; linha 1398: 2,69; linha 1401: 2,75; linha 1402: 2,97; linha 1414: 3,53; linha 1415: 3,53; linha 1416: 3,53; linha 1417: 3,40; linha 1418: 3,40; linha 1419: 3,40; linha 1420: 3,40; linha 1421: 3,40; linha 1426: 2,57; linha 1433: 3,09; linha 1435: 3,09; linha 1436: 3,09; linha 1437: 2,98; linha 1438: 2,69; linha 1439: 2,98
- AVISO `NAO_NORMAL`: resíduos não normais (Shapiro–Wilk) — p = < 0,001
- AVISO `HETEROCEDASTICIDADE`: variância dos resíduos depende dos fatores (Breusch–Pagan) — LM = 104,19; p = < 0,001

**Modelos fora do escopo do analisador.** Os contrastes por instância com bootstrap, a heterogeneidade entre famílias (DerSimonian–Laird) e a regressão logística com baselines (LOFO, CV agrupada por instância e teste externo) não são ajustes cobertos pelo analisador; são descrições com critérios pré-registrados (`PROTOCOL_02B.md`) e nenhuma delas é usada para otimizar ou decidir.
