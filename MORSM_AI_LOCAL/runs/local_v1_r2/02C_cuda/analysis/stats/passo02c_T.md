# Análise estatística: passo02c_T

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T16:13:47 por `analise_estatistica.py` (determinístico).

**Veredito: SEM PROBLEMAS DETECTADOS** (0 erro(s), 0 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| F0 | 12 | 141,0278 | 9,1325 | 140,6667 |
| F1 | 12 | 260,2778 | 29,2657 | 248,1667 |
| F2 | 12 | 195,3889 | 15,0942 | 190,1667 |
| F3 | 12 | 196,6944 | 16,0507 | 196,6667 |

## Teste recomendado e resultado

- Friedman (blocos): estatística = 32,800; p = < 0,001; η² = 0,845.

## Achados

### 1. [INFO] MULTIPLICIDADE: 4 grupos: comparações par a par exigem correção

- Evidência: 6 pares
- Consequência: sem correção, a taxa de falsos positivos cresce
- Sugestão: use Holm ou Benjamini–Hochberg nos pós-testes

## Testes e melhorias sugeridos

1. Pós-teste de Nemenyi ou Wilcoxon pareado com correção de Holm entre os pares.
2. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
