# REPORT_FOR_REVIEW — MORSM-AI Passo 02 (execução local)

**Estado computacional:** PARCIAL · **Recomendação proposta:** BLOQUEADO · **Revisão científica:** PENDENTE

Relatório completo: `MORSM_AI_PASSO_02_RELATORIO_FINAL.md` (SHA-256 `0edee3aef70a9a8b2a84211001427ba160bb8f50e6bec2e84d64900ea3d45a7e`). Contabilidade: N_plan = 504, N_valid = 149, N_failed = 0, N_pending = 355, N_invalid = 0.

## O que foi feito
480 gerações estocásticas (6 famílias × 2 estilos × T ∈ {0,3; 0,9} × p ∈ {0,8; 1} × 10 sementes, k = 0, cap 48) + 12 greedy cap 48 + 12 greedy cap 96 no Qwen2.5-Coder-1.5B-Instruct local; 432 transformações estáticas de 12 vetores de logits; auditoria da política contra os warpers reais do transformers; derivada dH/dT; contrastes S/T/P por família; variância intra/entre; Pareto discreto; entropia × qualidade exploratória.

## Verificações
| verificacao | estado | detalhe |
| --- | --- | --- |
| Identidade tokenizer/modelo (151936; 271 não mapeados; EOS 151645/151643) | OK | {"vocab_head": 151936, "unmapped_count": 271, "eos": [151645, 151643]} |
| SHA-256 do chat template | OK | cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f |
| Revisão do modelo congelada | OK | 2e1fd397ee46e1388853d2af2c993145b0f1098a |
| Gerações válidas 149/504 | FALHA |  |
| run_id únicos e pertencentes ao plano | OK |  |
| Metadados (semente, cap, T, p, k, fase) iguais ao plano congelado | OK |  |
| Contabilidade: T_tot = T_in + T_out; T_out = \|output_ids\| (EOS incluído, sem padding); conteúdo = T_out − EOS | OK |  |
| EOS somente no último token e eos coerente | OK |  |
| T_out ≤ cap; truncado ⇔ sem EOS ⇔ T_out = cap sem EOS; stop_reason coerente | OK | 48 truncadas; 0 com EOS exatamente no limite |
| Sem IDs não mapeados na saída | OK |  |
| Truncamento nunca é sucesso | OK |  |
| Auditoria da política (HF scores × política independente) ≤ 2e−4, ou núcleo equivalente por empate/arredondamento | OK | máx. filter_delta 0.0933; variantes de empate (posições) 2 |
| Greedy: scores = logits crus nos IDs mapeados; não mapeados −∞; token = argmax | OK | máx. 0.0 |
| Sem defaults ocultos: repetition_penalty = 1,0; num_beams = 1; use_model_defaults = False; T, p, k e semente = plano | OK |  |
| H_raw_first invariante ao sorteio para prefixo fixo (dispersão ≤ 1e-05) | OK | dispersão máx. 0 bits |
| Prefixo (input_ids) idêntico entre sementes da mesma tarefa | OK |  |
| Nenhum texto de referência/gabarito no prompt (prompt = texto do corpus renderizado) | OK | por construção: o prompt é task.text; target só é usado no avaliador e no diagnóstico estático |
| 432 transformações estáticas, combinações únicas | OK | 432 |
| Política independente × warpers reais do transformers (432): \|Δq\| ≤ 2e−4 ou núcleo equivalente por empate | OK | máx. \|Δq\| 0.0307; suportes diferentes 1; variantes de empate 1 |
| Massa não mapeada na cabeça crua registrada (0 ≤ m < 1) | OK | máx. 8.68e-07 |
| dH/dT analítica = diferença central (\|Δ\| ≤ 1e-09 + 1e-06·\|analítica\|) em 12 prompts × 6 T | OK | máx. erro relativo 5.86e-07 |
| H(T) não decrescente no suporte mapeado fixo (grade de 400 T em [0,05; 2]) | OK |  |
| H_raw estático (sem cache) = H_raw_first da geração (prefill), ≤ 0.01 bits | OK | máx. 0.00118 bits |
| Pré-teste de reprodutibilidade por semente (mesma semente, mesmo perfil): ids de saída idênticos | OK | 4/4; NÃO é promessa de reprodutibilidade bit a bit entre versões/hardware |
| MAT-12: N_plan = N_valid + N_failed + N_pending + N_invalid | OK | {"N_plan": 504, "N_valid": 149, "N_failed": 0, "N_pending": 355, "N_invalid": 0} |
| Sem intent órfão | OK |  |

## Estático (média dos 12 prefixos)
| temperature | top_k | top_p | H_T | H_filtered | support_eff32 | mass_removed_total |
| --- | --- | --- | --- | --- | --- | --- |
| 0.1 | 0 | 0.8 | 0.25305 | 0.143875 | 1.16667 | 0.0251224 |
| 0.1 | 0 | 1 | 0.25305 | 0.25305 | 363.583 | 9.25186e-18 |
| 0.3 | 0 | 0.8 | 0.588104 | 0.319356 | 1.33333 | 0.0522576 |
| 0.3 | 0 | 1 | 0.588104 | 0.588104 | 151648 | 7.40149e-17 |
| 0.3 | 10 | 0.8 | 0.588104 | 0.319356 | 1.33333 | 0.0522576 |
| 0.3 | 10 | 1 | 0.588104 | 0.587251 | 10.0833 | 5.72211e-05 |
| 0.3 | 40 | 0.8 | 0.588104 | 0.319356 | 1.33333 | 0.0522576 |
| 0.3 | 40 | 1 | 0.588104 | 0.588103 | 40.1667 | 2.89892e-08 |
| 0.6 | 0 | 0.8 | 1.22586 | 0.66664 | 2 | 0.0988192 |
| 0.6 | 0 | 1 | 1.22586 | 1.22586 | 151665 | 1.11022e-16 |
| 0.9 | 0 | 0.8 | 2.08583 | 1.17216 | 3.33333 | 0.133013 |
| 0.9 | 0 | 1 | 2.08583 | 2.08583 | 151665 | 7.40149e-17 |
| 0.9 | 10 | 0.8 | 2.08583 | 1.07816 | 2.83333 | 0.15501 |
| 0.9 | 10 | 1 | 2.08583 | 1.65693 | 10.0833 | 0.0500165 |
| 0.9 | 40 | 0.8 | 2.08583 | 1.16075 | 3.25 | 0.135341 |
| 0.9 | 40 | 1 | 2.08583 | 1.92747 | 40.1667 | 0.0119497 |
| 1 | 0 | 0.8 | 2.51852 | 1.4192 | 4.83333 | 0.142374 |
| 1 | 0 | 1 | 2.51852 | 2.51852 | 151665 | 6.4763e-17 |
| 1.3 | 0 | 0.8 | 4.98746 | 2.83169 | 273.333 | 0.187345 |
| 1.3 | 0 | 1 | 4.98746 | 4.98746 | 151665 | 8.32667e-17 |

## Bloqueio
```text
Traceback (most recent call last):
  File "C:\Users\leona\OneDrive\Desktop\MORSM-AI\MORSM_AI_LOCAL\run.py", line 222, in _execute
    atomic(p,v);atomic(intent,dict(status='completed',run=r,device=device,utc=utc()));records.append(v)
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\leona\OneDrive\Desktop\MORSM-AI\MORSM_AI_LOCAL\run.py", line 12, in atomic
    p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8');os.replace(tmp,p)
                                                                                                                                                                             ^^^^^^^^^^^^^^^^^
PermissionError: [WinError 5] Acesso negado: 'C:\\Users\\leona\\OneDrive\\Desktop\\MORSM-AI\\MORSM_AI_LOCAL\\runs\\local_v1\\02_cuda\\attempts\\F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377240516810600.json.tmp' -> 'C:\\Users\\leona\\OneDrive\\Desktop\\MORSM-AI\\MORSM_AI_LOCAL\\runs\\local_v1\\02_cuda\\attempts\\F01C_EN_detailed__t0.3_p0.8_k0_r03_1797377240516810600.json'

```

## Limitações principais
- 6 famílias, 12 prefixos e 10 sementes por célula: variabilidade condicional de geração, sem inferência para novas tarefas.
- Efeito de estilo inclui redação; F10 concise é condicional sem premissa.
- Estático = 12 vetores transformados 36 vezes; não são 432 observações.
- ND (truncamento, formato não conforme) não é erro; sucesso demonstrado conta ND como não sucesso.
- Greedy repetido não mede erro estocástico; o teto de 48 censura T_out.
- Reprodutibilidade por semente só no mesmo perfil; sem promessa bit a bit.

## Perguntas ao avaliador
1. Contrato F10/F01C e oráculos estão aceitáveis para o 02-B?
2. A regra de empates e o critério de núcleo equivalente são aceitáveis?
3. Avançar ao 02-B, complementar ou corrigir?
