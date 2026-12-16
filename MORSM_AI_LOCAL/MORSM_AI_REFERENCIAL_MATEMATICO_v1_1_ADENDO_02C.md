# MORSM-AI — Referencial matemático v1.1, adendo 02-C (MAT-08)

Adendo versionado (`02C-analysis-1.0.0`, 2026-12-16T19:13:47Z). Não altera o v1.1 (SHA-256 `4f5a86222dc22f585be364b59fa125271584f73a630e31eea625ff67785ebec3`). Cada item é classificado como identidade matemática, proposta, hipótese testada ou evidência observada.

| Item | Classe | Conteúdo |
|---|---|---|
| $T_{jra}=T_{in,jra}+T_{out,jra}$ | identidade de medida | verificada em 144/144 tentativas (P05) |
| $\widehat\Delta_{Y,a:b}=J^{-1}\sum_j R^{-1}\sum_r (Y_{jra}-Y_{jrb})$ | identidade (estimador) | calculado por caso, J = 12 |
| $R_{count},R_{any},R_{rate}$ | identidade de medida | ND quando $\sum_i b_i=0$ ou saída não determinada |
| $E_a=\sum T/\sum S$ | identidade de medida | ND quando $\sum S=0$; inclui tentativas sem sucesso |
| Bootstrap por caso, 2000 reamostragens, percentis 2,5 %/97,5 % | método testado (descritivo) | mesmo índice de reamostragem para todos os contrastes |
| $\Delta_S(a:b)\neq0$, $\Delta_T(a:b)\neq0$ (feedback) | hipótese testada (exploratória) | resultados abaixo; condicionada a 12 defeitos construídos |
| $S_{\le r}$, $E[T_{acum}]$ com várias tentativas | proposta não testada | o 02-C tem uma tentativa por braço |

## Evidência observada (campanha local, perfil CUDA FP16)

| strategy | n | S | taxa_S | T_media | E_tokens_por_sucesso |
| --- | --- | --- | --- | --- | --- |
| B0 | 36 | 0 | 0,000 | 0,000 | ND |
| F0 | 36 | 13 | 0,361 | 141,028 | 390,538 |
| F1 | 36 | 15 | 0,417 | 260,278 | 624,667 |
| F2 | 36 | 11 | 0,306 | 195,389 | 639,455 |
| F3 | 36 | 12 | 0,333 | 196,694 | 590,083 |

| contraste | metrica | delta | ic95_inf | ic95_sup | p_holm_5_contrastes |
| --- | --- | --- | --- | --- | --- |
| F1-F0 | S | 0,056 | -0,222 | 0,333 | 1,000 |
| F1-F0 | T | 119,250 | 108,333 | 132,361 | 0,002 |
| F2-F0 | S | -0,056 | -0,333 | 0,222 | 1,000 |
| F2-F0 | T | 54,361 | 46,749 | 62,556 | 0,002 |
| F3-F0 | S | -0,028 | -0,306 | 0,278 | 1,000 |
| F3-F0 | T | 55,667 | 48,026 | 63,558 | 0,002 |
| F3-F2 | S | 0,028 | 0,000 | 0,083 | 1,000 |
| F3-F2 | T | 1,306 | -2,028 | 5,139 | 0,596 |
| F1-F3 | S | 0,083 | 0,000 | 0,167 | 1,000 |
| F1-F3 | T | 63,583 | 52,746 | 74,724 | 0,002 |

Limite: os intervalos são descritivos e condicionados aos casos; não são cobertura populacional nem generalização a outros modelos ou ao Claude Code.
