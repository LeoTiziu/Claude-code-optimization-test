# Protocolo local — Passo 01 (versão `01-local-1.0.0`)

Congelado em `protocol/FROZEN_01.json` (hashes de todo `*.py` e `data/*.json`, documentos, relatórios históricos, ambiente e resultado do pytest). `run.py 01` recusa executar se qualquer hash diferir.

## Objetivo
Medir a representação em tokens, a entropia empírica (H0, Hcond, MI) dos 48 textos e de 12 controles de símbolos, e a previsibilidade de continuações de referência fixas (teacher forcing) em 24 textos, no Qwen2.5-Coder-1.5B-Instruct local. Instrumentar o manifesto de misturas sem DOE. Sem geração livre.

## Modelo e backend
- `Qwen/Qwen2.5-Coder-1.5B-Instruct`, revisão `2e1fd397ee46e1388853d2af2c993145b0f1098a`, `trust_remote_code=False`, safetensors.
- Chat template SHA-256 `cd8e9439…527f`; cabeça 151936; 271 IDs não mapeados; EOS 151645 e 151643 (falha de identidade bloqueia).
- Arquivos do modelo conferidos por tamanho e SHA-256 contra o relatório histórico (tokenizer/config) e contra o LFS do Hub na revisão fixa (pesos).
- Perfil GPU: CUDA, FP16, batch 1, `use_cache=False` no teacher forcing. Perfil CPU: FP32. Perfis em diretórios separados (`runs/<id>/01_cuda`, `runs/<id>/01_cpu`), nunca combinados.

## Unidades e plano
- E01-A: 48 textos = 12 famílias × {PT, EN} × {concise, detailed}; tokenização sem modelo.
- E01-B: 12 controles (K = 2, 4, 6 × periodic, permuted, repeated, diverse), N = 120, semente 20261215.
- E01-C: 24 probes = famílias F01, F02, F04, F05, F07, F10 × 4 variantes; alvo = campo `target` do corpus congelado.
- Unidade de comparação: família. Tokens e posições não são réplicas.

## Medidas (bits)
H0 = −Σ p log2 p; K_eff = 2^H0; H0/log2 K (K > 1); com os N − 1 pares adjacentes: Hcond = H(A,B) − H(A), MI = H(A) + H(B) − H(A,B) (marginais derivadas dos mesmos pares). n-gramas repetidos = (ocorrências − distintos)/ocorrências. Teacher forcing: linha de logits em len(prefixo) − 1 + j prediz o alvo j; log-softmax estável em float64; S = −log2 p(alvo); S_seq = Σ S; CE = S_seq/n; PPL = 2^CE; bits por byte = S_seq / bytes UTF-8 do alvo; H_pred na cabeça completa; rank; top-5 e massa restante; massa de IDs não mapeados; p(EOS) após a referência.

## Verificações pré-especificadas (bloqueiam a corrida se violadas)
- Template renderizado (`tokenize=False`) + `add_special_tokens=False` igual a `tokenize=True`, `return_dict=False`; adaptador de IDs rejeita lote, vazio, bool e IDs negativos.
- Alvo sem IDs não mapeados nem EOS.
- |log-softmax numpy float64 − torch float32| ≤ 1e−3 bits em todas as posições (máximo sobre a cabeça completa).
- Causalidade: max |p(passagem conjunta) − p(passagem só do prefixo)| ≤ 1e−2 na última posição do prompt (tolerância para kernels FP16 com comprimentos diferentes; violação de máscara causal produz diferenças de ordem 1).
- Após a corrida (relatório): recomputação independente (scipy) de CE e H_pred a partir dos logits salvos, |ΔCE| < 1e−6.

## Execução
1. `local_setup.py inventory` → `protocol/ENVIRONMENT.json`, `protocol/pip_freeze.txt`.
2. `local_setup.py download` → revisão e arquivos verificados.
3. `pytest tests_local.py` e fixture de integração.
4. `local_setup.py smoke --device cuda` (e `cpu` para validar o caminho de fallback) em `smoke/`, fora da campanha.
5. `local_setup.py freeze 01`.
6. `run.py 01 --run-id local_v1 --device auto`.
Lock por perfil (`.lock` com PID; lock órfão só com `--recover-lock`, registrado). Toda tentativa gera intent em `attempts/` (UTC); falha preserva traceback; nada em `raw/` ou `logits/` é sobrescrito.

## Fallback
`--device auto` tenta CUDA; somente indisponibilidade, OOM ou erro genuíno de GPU reinicia a etapa inteira no perfil CPU, em processo novo. Erros de lógica, tokenizer ou modelo interrompem sem troca de hardware.

## Saídas
`runs/local_v1/01_<device>/`: `plan.json`, `profile.json`, `source_hashes.json`, `protocol_*.json`, `tokenization.json/csv`, `controls.csv`, `raw/*.json`, `logits/*.npz` (dtype nativo), `attempts/`, `analysis/*.csv`, `figures/*.png|svg`, `MORSM_AI_PASSO_01_RELATORIO_FINAL.md`, `REPORT_FOR_REVIEW.md`, `EVIDENCIAS_PASSO_01_*.zip` (determinístico; sem pesos, cache ou credenciais).
