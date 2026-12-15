# REPORT_FOR_REVIEW — MORSM-AI Passo 01 (execução local)

**Estado computacional:** COMPUTACIONAL_COMPLETO · **Recomendação proposta:** PASS COM RESSALVAS · **Revisão científica:** PENDENTE

Relatório completo: `MORSM_AI_PASSO_01_RELATORIO_FINAL.md` (SHA-256 `f5b9cb35f59678f56aab8d0455c14e105f4ea88c4ea0754aeb08744c4979d2a2`). Evidências: `EVIDENCIAS_PASSO_01_local_v1_01_cuda.zip`.

## O que foi feito
48 textos tokenizados (12 famílias × PT/EN × conciso/detalhado), 12 controles sintéticos de símbolos e 24 pontuações de continuações fixas por teacher forcing no Qwen2.5-Coder-1.5B-Instruct (revisão `2e1fd397…`) local. Sem geração livre, sem API paga, sem Colab.

## Verificações
| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (cabeça 151936, 271 IDs não mapeados, EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| 48 textos tokenizados | OK | 48 |
| Roundtrip exato 48/48 | OK | 48/48 |
| IDs crus contíguos dentro do prompt renderizado | OK | 48/48 |
| Nenhum ID não mapeado nos textos | OK | 0 |
| Identidade Hcond + MI = H(B) nos N−1 pares (48 textos) | OK | máx. desvio 8.88e-16 bits |
| 12 controles; periódico e permutado com histogramas idênticos | OK | assert em controls() |
| Probes válidos 24/24 | OK |  |
| 72 posições-alvo (benchmark histórico) | OK | 72 |
| Tokenização conjunta = prefixo + alvo separado (todos) | OK | 24/24 |
| log-softmax numpy float64 vs torch: máx. ≤ 0.001 bits | OK | máx. observado 3.25e-06 bits |
| Causalidade do prefixo: máx. \|Δp\| ≤ 0.01 | OK | máx. observado 0.00351 |
| Recomputação independente (scipy) de CE e H_pred a partir dos logits armazenados | OK | máx. \|ΔCE\| 2.46e-15; máx. \|ΔH\| 2.14e-15 |
| Sem intent órfão (toda tentativa iniciada terminou como completed ou failed) | OK |  |
| Manifesto de mistura: 48 blocos K obrigatórios, não elegíveis, B=0, proporções ND | OK |  |
| Nove figuras PNG+SVG | OK | 9/9 |
| IDs idênticos ao histórico Colab (48 textos) | OK | 48/48 |

## Tokenização — contrastes por família (n = 12)
| contrast | metric | n | mean | median | sd | boot95_lo | boot95_hi | pct_mean | n_neg | n_pos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PT-EN | H0 | 12 | 0.561485 | 0.552184 | 0.115115 | 0.494527 | 0.620699 | 13.9942 | 0 | 12 |
| PT-EN | Hcond | 12 | -0.0416269 | -0.0321627 | 0.0741571 | -0.0843985 | -0.00415762 | -26.5414 | 10 | 2 |
| PT-EN | N | 12 | 8.75 | 9 | 1.55943 | 7.875 | 9.54167 | 42.2554 | 0 | 12 |
| PT-EN | chat_tokens | 12 | 8.75 | 9 | 1.55943 | 7.875 | 9.54167 | 17.0762 | 0 | 12 |
| concise-detailed | H0 | 12 | -0.749649 | -0.763764 | 0.235655 | -0.874445 | -0.619915 | -15.9529 | 12 | 0 |
| concise-detailed | Hcond | 12 | -0.11014 | -0.102805 | 0.080348 | -0.153861 | -0.0673062 | -62.7205 | 11 | 1 |
| concise-detailed | N | 12 | -13.8333 | -14.25 | 3.6577 | -15.75 | -11.7917 | -43.179 | 12 | 0 |
| concise-detailed | chat_tokens | 12 | -13.8333 | -14.25 | 3.6577 | -15.75 | -11.7917 | -22.3242 | 12 | 0 |

## Teacher forcing — CE por família (n = 6)
| contrast | metric | n | mean | median | sd | boot95_lo | boot95_hi | n_neg | n_pos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PT-EN | CE | 6 | -0.0130339 | 0.100838 | 1.14638 | -0.945401 | 0.706224 | 2 | 4 |
| PT-EN | H_pred_mean | 6 | 0.385456 | 0.254972 | 0.439583 | 0.114632 | 0.745929 | 1 | 5 |
| PT-EN | bits_per_target_byte | 6 | 0.138971 | 0.0956646 | 0.452786 | -0.185526 | 0.472778 | 2 | 4 |
| concise-detailed | CE | 6 | -0.71583 | -0.0829832 | 4.66763 | -4.62577 | 2.55359 | 4 | 2 |
| concise-detailed | H_pred_mean | 6 | 1.01788 | 0.0868708 | 2.22085 | -0.00834715 | 2.87472 | 3 | 3 |
| concise-detailed | bits_per_target_byte | 6 | -1.31958 | -0.0199621 | 3.88613 | -4.59171 | 0.634549 | 4 | 2 |

Os contrastes de CE são heterogêneos entre famílias (ver sinais); o IC bootstrap é descritivo sobre 6 famílias escolhidas, não inferência populacional. CE mede previsibilidade de uma referência fixa, não sucesso funcional.

## Comparação com o Colab (descritiva)

- IDs por texto idênticos: 48/48
- prompt_tokens idênticos 24/24; |ΔCE| máx. 0.0239 bits/token (mediana 0.000773)
- posições 72/72; IDs-alvo idênticos 72/72

## Bloqueio
```text
Nenhum
```

## Limitações principais
- Corpus e alvos reconstruídos do relatório Markdown histórico (não JSON bruto do notebook); verificação textual na seção 10 do relatório completo.
- Equivalência semântica das traduções pendente de revisão humana.
- Famílias e textos não são amostra aleatória; n = 12 (tokenização) e n = 6 (teacher forcing) por contraste; nenhum teste de hipótese.
- CE de alvos curtos (1 a 7 tokens) é dominada pela primeira posição; teacher forcing não mede qualidade.
- Hcond plug-in em textos curtos é limitado por suporte (contextos singleton).
- Perfil GPU local (FP16) difere do Tesla T4 histórico; diferenças numéricas pequenas são esperadas.

## Perguntas ao avaliador
1. As identidades e o alinhamento causal estão corretos?
2. Quais hipóteses são sustentadas ou inconclusivas?
3. Há confundimento comprimento × idioma/estilo que exija redesenho no 01-B?
4. Decisão: avançar ao 01-B, complementar, corrigir ou interromper?
