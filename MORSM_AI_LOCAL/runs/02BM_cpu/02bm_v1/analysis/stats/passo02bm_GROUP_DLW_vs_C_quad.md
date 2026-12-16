# Análise estatística: passo02bm_GROUP_DLW_vs_C_quad

Modo: grupos. Uso declarado: explicacao. Gerado em 2026-12-16T09:12:58 por `analise_estatistica.py` (determinístico).

**Veredito: COM RESSALVAS** (0 erro(s), 1 aviso(s)).

## Grupos

| grupo | n | média | DP | mediana |
|---|---:|---:|---:|---:|
| C_quad | 54 | 0,1912 | 0,1242 | 0,2216 |
| D_LW | 54 | 0,1949 | 0,1123 | 0,2073 |

## Teste recomendado e resultado

- t pareado: estatística = −0,813; p = 0,420; δ de Cliff = −0,03.

## Achados

### 1. [AVISO] PRESSUPOSTO: teste t com dados não normais

- Evidência: Shapiro–Wilk p < 0,05
- Consequência: p aproximado
- Sugestão: use o teste não paramétrico indicado

## Testes e melhorias sugeridos

1. Reportar a distribuição (média ± DP ou mediana e IQR, n por grupo), o tamanho de efeito com intervalo e o teste usado; não reduzir a conclusão a um valor-p.

## Observações

- Os limiares são heurísticos e servem para triagem; o julgamento final é do autor, com revisão independente (agente `stats-reviewer`).
- Valores-*p* são nominais: em experimentos computacionais determinísticos o erro puro vem de réplicas perturbadas, e não de amostragem aleatória.
