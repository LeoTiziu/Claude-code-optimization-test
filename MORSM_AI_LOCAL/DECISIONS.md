# Decisões de engenharia e metodologia (Passo 01, protocolo `01-local-1.0.0`)

Decisões tomadas sem orientação explícita do avaliador; todas revisáveis.

| ID | Decisão | Justificativa |
| --- | --- | --- |
| D01 | Ambiente virtual fora da pasta do projeto: `%LOCALAPPDATA%\morsm_ai\venv` (Python 3.11.9). | O projeto está no OneDrive; um venv com torch CUDA (~5 GB) seria sincronizado. Pesos no cache padrão do Hugging Face (`~/.cache/huggingface`), também fora do OneDrive. |
| D02 | torch 2.14.1+cu130 do índice oficial PyTorch (`download.pytorch.org/whl/cu130`). | Mesma versão do Colab histórico; o driver local (621.24, CUDA 13.5) suporta CUDA 13.0 e a GPU sm_120. |
| D03 | Logits do teacher forcing salvos em `logits/*.npz` no dtype nativo do modelo (FP16 na GPU, sem perda; FP32 na CPU). | Permite recomputação independente de CE/H_pred e auditoria futura sem nova inferência. |
| D04 | Verificação de causalidade e de log-softmax com tolerâncias pré-especificadas (1e−2 em probabilidade; 1e−3 bits). | Exigência de cálculo independente; tolerâncias fixadas antes da campanha. A tolerância do log-softmax foi proposta em 1e−4 e ampliada para 1e−3 antes do congelamento, após o smoke CPU (fora da campanha) mostrar 4,8e−5 bits por erro de arredondamento float32 em log-probabilidades muito negativas; smoke GPU: 1,5e−6. Erro de implementação geraria desvios ≫ 1e−3. |
| D05 | Regra de palavras: `len(texto.split())`. | Regra explícita e idêntica à contagem do relatório histórico (verificada na comparação). |
| D06 | Controles renomeados de `structured` (histórico) para `periodic` (prompt do Passo 01); mesma construção `arange(120) % K`. | Nomenclatura do prompt; a permutação usa `numpy.default_rng(20261215)` e pode diferir da permutação histórica. |
| D07 | Contrastes pareados: diff = a − b, pct = 100·(a − b)/b com denominador no nível b (`detailed`; `EN`); resumo com a família como unidade (média dos pares da família); IC bootstrap percentil descritivo (10 000 reamostragens, semente 20261215). | Não tratar tokens/posições como réplicas; denominador declarado. Nenhum teste de hipótese no Passo 01. |
| D08 | Comparação com o Colab feita por leitura das tabelas Markdown de `historico/01.md`, apenas lado a lado. | Fonte disponível; valores históricos não entram em estimativas. |
| D09 | ZIP determinístico (data fixa nos membros, ordem ordenada). | Reprodutibilidade do pacote de evidências; o relatório também não contém relógio de parede. |
| D11 | Cache do Hugging Face no modo sem symlinks no Windows (arquivos copiados em `snapshots/<revisão>/`). | O primeiro download falhou com `WinError 1314` (sem privilégio de symlink). Mesma revisão e mesmos bytes, conferidos por tamanho e SHA-256; não altera o modelo. |
| D12 (01-B) | Semente por sequência sintética `default_rng([20261216, condição, réplica])`, em vez do fluxo único do starter (mantido como `synthetic_v0`). | Cada sequência fica reprodutível isoladamente e a ordem de execução não altera resultados. A realização difere da histórica; a comparação é distribucional. |
| D13 (01-B) | Fração fora de faixa com tolerância 1e−10; nenhuma estimativa truncada. | Evita contar −1e−16 de arredondamento como violação. |
| D14 (01-B) | Geração com `use_model_defaults=False`, `temperature/top_p/top_k=None` no modo guloso e auditoria `check_greedy` por token. | O `generation_config.json` do modelo traz `repetition_penalty=1.1`; a auditoria garante que nenhum processador de logits altera a política gulosa. |
| D15 (01-B) | Teacher forcing das 84 referências sem salvar logits crus. | 84 × ~5 × 151 936 valores (~120 MB); as verificações internas (log-softmax, causalidade, concatenação) são feitas no momento e registradas. |
| D16 (01-B) | Holm acrescentado ao lado de Bonferroni como correção pré-especificada. | Previsto no MAT-03.4; não substitui Bonferroni. |
| D17 (01-B 1.1) | Nova campanha `local_v1_r2` em vez de sobrescrever `local_v1/01B_cuda`. | O parecer exige preservar resultados; a campanha 1.0.0 foi executada antes do parecer e fica como registro, sem ser combinada. |
| D18 (01-B 1.1) | F10 concise mantido no denominador primário; sensibilidade sem esses 2 textos, declarada antes da campanha. | O corpus congelado classifica F10 como `short_answer_contract`; o parecer pede sinalizar, não eliminar casos retrospectivamente. Observação: a campanha 1.0.0 já havia revelado os resultados de F10, o que é declarado. |
| D19 (01-B 1.1) | Teste de sinais exato em vez de t pareado ou δ de Cliff para contrastes por família. | n pequeno (6–12 famílias), diferenças não normais; o δ de Cliff não preserva o pareamento (parecer §2). |
| D20 (01-B 1.1) | Intent iniciado sem conclusão contado como `invalid` no ledger MAT-12. | Distingue tentativa interrompida (custo ND) de falha registrada com traceback. |
| D10 | Hashes de todos os `*.py` (incluindo testes e `fake_backend.py`, este só para testes) e `data/*.json` congelados. | Qualquer mudança de código exige novo protocolo e novo ID. |
