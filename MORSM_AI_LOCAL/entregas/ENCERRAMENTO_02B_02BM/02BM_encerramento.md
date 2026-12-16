# Decisão humana — encerramento do Passo 02-B.M

**Data:** 16/12/2026  
**Origem:** mensagem do responsável nesta sessão de trabalho (texto reproduzido sem alteração). O parecer técnico citado abaixo não é assinatura nem autorização; esta decisão é a do responsável.

## Texto do responsável

> Leia integralmente os arquivos:
>
> - MORSM_AI_PARECER_02BM_ENCERRAMENTO_E_TRANSICAO_02C.md
> - MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md
>
> Execute os ajustes de encerramento do Passo 02-B.M e as correções pendentes do Passo 02-B.
>
> Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos.
>
> Não execute novos experimentos de Mahalanobis ou kNN.
>
> Preserve a fundamentação matemática de Mahalanobis para as futuras etapas de DOE, misturas, otimização robusta e monitoramento multivariado.
>
> Consolide o referencial matemático na versão v1.1, distinguindo os resultados validados das hipóteses e propostas futuras.
>
> Não repita as gerações anteriores desnecessariamente.
>
> Mantenha a regra de execução local com GPU preferencial e fallback automático para CPU.
>
> Gere o relatório consolidado de encerramento e a verificação de todas as condições necessárias para iniciar o Passo 02-C.
>
> Não fabrique verificações, resultados ou autorizações humanas.
>
> Encerre a etapa de ajustes e apresente o gate de entrada do 02-C para aprovação.
>
> Não avance para RSM, misturas ou Passo 03.

## O que esta decisão estabelece

1. **Aceito:** resultado negativo de Mahalanobis (D_LW) como preditor pré-geração. A linha "Mahalanobis como preditor pré-geração" fica encerrada neste desenho, sem novo experimento.
2. **Preservado:** todos os resultados científicos do 02-B.M (execução `02bm_v1`, adendo D48), sem recálculo da análise principal.
3. **Preservado:** a fundamentação matemática, para uso futuro em DOE, misturas, otimização robusta e monitoramento (referencial v1.1, MAT-22 e MAT-23), sem autorização de execução.
4. **Não autorizado por esta decisão:** o Passo 02-C. O responsável pediu que o gate de entrada fosse apresentado para aprovação; a autorização, se vier, será registrada em `decisions/02B.md`.

## Documentos de referência (SHA-256)

| Documento | SHA-256 |
|---|---|
| MORSM_AI_PARECER_02BM_ENCERRAMENTO_E_TRANSICAO_02C.md | 5c4d04694f8cb2b31c1fd4fe198a4f16b7320da64f86b5e4f8e41ce875fde88b |
| MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md | b8589a71413146921ba2ae2576f21af9839324c396cbe0760eb17b724a2d1c45 |
| runs/02BM_cpu/02bm_v1/MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md (analisado pelo parecer) | 4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f |
| decisions/02BM.md (autorização do 02-B.M, mantida) | 4406f8745b9fd31158366e196a9dc89ea46a38c92bfed5d1b1f44098ec8124f9 |
