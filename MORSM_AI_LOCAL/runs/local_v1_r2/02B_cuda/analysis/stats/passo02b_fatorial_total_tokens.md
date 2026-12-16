# Análise estatística: passo02b_fatorial_total_tokens

Modo: regressao. Uso declarado: explicacao. Gerado em 2026-12-16T00:54:40 por `analise_estatistica.py` (determinístico).

**Veredito: APTO COM RESSALVAS para explicacao** (0 erro(s), 4 aviso(s)).

## Modelo ajustado (OLS (sem pesos), resposta em ln; fatores codificados em [−1, 1])

| termo | coeficiente | EP | t | p |
|---|---:|---:|---:|---:|
| constante | 4,4429 | 0,0046 | 956,27 | < 0,001 |
| S | 0,0622 | 0,0046 | 13,39 | < 0,001 |
| C | 0,0617 | 0,0046 | 13,28 | < 0,001 |
| T | 0,0069 | 0,0046 | 1,48 | 0,139 |
| S·C | 0,0001 | 0,0046 | 0,02 | 0,984 |
| S·T | −0,0009 | 0,0046 | −0,19 | 0,846 |
| C·T | 0,0064 | 0,0046 | 1,37 | 0,172 |

## Ajuste e capacidade preditiva

| indicador | valor |
|---|---:|
| n / p / gl do resíduo | 2160 / 7 / 2153 |
| R² | 0,143 |
| R² ajustado | 0,141 |
| R² de predição (LOO) | 0,138 |
| falta de ajuste | F(1, 2152) = 0,09; p = 0,762 |

## Corridas com os maiores resíduos

| corrida | y | ajustado | resíduo est. externo | alavancagem | Cook |
|---:|---:|---:|---:|---:|---:|
| linha 1167 | 5,1240 | 4,3204 | 3,74 | 0,003 | 0,006 |
| linha 1414 | 5,1874 | 4,4281 | 3,53 | 0,003 | 0,006 |
| linha 1253 | 5,1874 | 4,4281 | 3,53 | 0,003 | 0,006 |
| linha 1252 | 5,1874 | 4,4281 | 3,53 | 0,003 | 0,006 |
| linha 1416 | 5,1874 | 4,4281 | 3,53 | 0,003 | 0,006 |
| linha 1415 | 5,1874 | 4,4281 | 3,53 | 0,003 | 0,006 |
| linha 1258 | 5,1874 | 4,4564 | 3,40 | 0,003 | 0,005 |
| linha 1261 | 5,1874 | 4,4564 | 3,40 | 0,003 | 0,005 |

## Achados

### 1. [AVISO] R2PRED_BAIXO: o R² de predição é baixo para o uso declarado

- Evidência: R² pred = 0,138 contra R² = 0,143 (limiar heurístico 0,5)
- Consequência: o modelo descreve tendências, mas prevê mal corridas individuais; ótimos e PI95 ficam frágeis
- Sugestão: teste pesos pela incerteza de cada corrida (WLS), modelo reduzido, transformação e exclusão justificada de corridas inválidas; confirme qualquer ótimo com corridas novas

### 2. [AVISO] RESIDUO_ALTO: resíduos estudentizados externos acima de 2,5 sem significância de Bonferroni

- Evidência: linha 120: 3,34; linha 699: 2,73; linha 719: 2,85; linha 960: 2,64; linha 977: 2,57; linha 1021: 2,90; linha 1097: 3,16; linha 1100: 3,16; linha 1112: 2,86; linha 1114: 2,86; linha 1116: 2,86; linha 1117: 2,75; linha 1118: 2,75; linha 1119: 2,75; linha 1132: 3,29; linha 1134: 3,29; linha 1136: 3,29; linha 1141: 3,16; linha 1152: 2,86; linha 1158: 2,75; linha 1160: 2,75; linha 1161: 2,75; linha 1167: 3,74; linha 1174: 3,37; linha 1177: 3,24; linha 1181: 3,24; linha 1193: 2,94; linha 1195: 2,94; linha 1196: 2,94; linha 1198: 2,83; linha 1199: 2,83; linha 1200: 2,83; linha 1201: 2,83; linha 1212: 3,29; linha 1213: 3,29; linha 1216: 3,29; linha 1219: 3,16; linha 1221: 3,16; linha 1232: 2,86; linha 1235: 2,86; linha 1240: 2,75; linha 1241: 2,75; linha 1248: 3,39; linha 1252: 3,53; linha 1253: 3,53; linha 1257: 3,40; linha 1258: 3,40; linha 1259: 3,40; linha 1260: 2,61; linha 1261: 3,40; linha 1277: 2,98; linha 1278: 2,98; linha 1279: 2,98; linha 1281: 2,98; linha 1292: 3,40; linha 1293: 3,40; linha 1295: 3,40; linha 1297: 3,27; linha 1298: 3,27; linha 1300: 3,27; linha 1312: 2,97; linha 1313: 2,97; linha 1314: 2,97; linha 1315: 2,97; linha 1316: 2,53; linha 1317: 2,85; linha 1318: 2,85; linha 1319: 2,85; linha 1320: 2,85; linha 1328: 2,65; linha 1331: 3,33; linha 1332: 3,37; linha 1333: 3,37; linha 1337: 3,24; linha 1339: 3,24; linha 1341: 3,24; linha 1353: 2,94; linha 1354: 2,94; linha 1356: 2,94; linha 1357: 2,83; linha 1360: 2,83; linha 1361: 2,83; linha 1376: 3,29; linha 1377: 2,96; linha 1378: 3,16; linha 1379: 3,16; linha 1392: 2,86; linha 1395: 2,86; linha 1396: 2,86; linha 1397: 2,75; linha 1398: 2,69; linha 1401: 2,75; linha 1402: 2,97; linha 1414: 3,53; linha 1415: 3,53; linha 1416: 3,53; linha 1417: 3,40; linha 1418: 3,40; linha 1419: 3,40; linha 1420: 3,40; linha 1421: 3,40; linha 1426: 2,57; linha 1433: 3,09; linha 1435: 3,09; linha 1436: 3,09; linha 1437: 2,98; linha 1438: 2,69; linha 1439: 2,98
- Consequência: possíveis corridas atípicas
- Sugestão: verifique essas corridas

### 3. [AVISO] NAO_NORMAL: resíduos não normais (Shapiro–Wilk)

- Evidência: p = < 0,001
- Consequência: intervalos e testes t ficam aproximados
- Sugestão: transforme a resposta (Box–Cox) ou use bootstrap

### 4. [AVISO] HETEROCEDASTICIDADE: variância dos resíduos depende dos fatores (Breusch–Pagan)

- Evidência: LM = 104,19; p = < 0,001
- Consequência: PI95 uniforme fica errado em parte da região
- Sugestão: use pesos (WLS) ou transforme a resposta

## Testes e melhorias sugeridos

1. Ajustar por WLS com pesos fixados a priori (incerteza registrada de cada corrida) e comparar o R² de predição.
2. Testar o modelo reduzido por eliminação hierárquica (--reduzir); termos com p > 0,10: T, S·C, S·T, C·T.
3. Reportar R², R² ajustado, R² de predição (LOO com reajuste de pesos e seleção) e falta de ajuste no texto.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
