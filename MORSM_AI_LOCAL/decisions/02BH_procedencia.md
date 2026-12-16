# Procedência da revisão cega do Passo 02-B (critério C05)

**Data do registro:** 16/12/2026 · **Origem:** mensagem do responsável pelo projeto nesta sessão do Claude Code. O texto abaixo é reproduzido sem alteração. O registro foi feito pelo Claude Code a pedido explícito do responsável.

## Texto do responsável

> Como responsável pelo projeto, confirmo que a revisão cega dos 555 registros foi realizada manualmente por uma terceira pessoa independente, sem acesso às classificações dos avaliadores automáticos e sem participação no desenvolvimento desses avaliadores.
>
> Autorizo o encerramento do critério C05.

## Estado registrado

REVISÃO HUMANA INDEPENDENTE CONFIRMADA (declaração do responsável).

Esta é uma **declaração do responsável**. O software não verificou a independência do revisor, o cegamento nem o método. O que o software verificou está no adendo de encerramento do 02-B.H (`runs/02BH_cpu/02bh_v1_encerramento/ADENDO_ENCERRAMENTO_02BH.md`): os hashes dos CSVs, os 555 identificadores, as colunas fixas, a junção com a chave e as contagens.

| Item | Registro |
|---|---|
| Revisor | uma única pessoa; identificador pseudonimizado **não fornecido** (nenhum nome ou identificador foi inventado) |
| Data da revisão | não informada |
| Método | revisão manual (declarado) |
| Assistência de IA | não declarada explicitamente; a declaração diz "manualmente" |
| Independência | sem acesso às classificações automáticas e sem participação no desenvolvimento dos avaliadores (declarado) |
| Cegamento quanto ao tratamento | o pacote cego não continha tratamento nem classificações automáticas (verificável pelo conteúdo do pacote; ver `decisions/02BH.md`) |

## Limitações que acompanham o registro

- Houve um único revisor, então não existe medida de concordância entre revisores, e nenhuma é afirmada.
- A amostra (555 itens) foi enriquecida por divergências entre avaliador e oráculo (346 itens de F08); não representa a campanha.
- A classe "sucesso apenas normalizado" da revisão foi derivada pela regra congelada de normalização aplicada com o oráculo (`step02bh.frozen_normalizable`). A concordância do oráculo com a revisão nessa classe depende, em parte, do próprio oráculo.
- Nada disso afirma validade universal dos avaliadores.

## Arquivos a que a declaração se refere (SHA-256)

| Arquivo | SHA-256 |
|---|---|
| runs/02B_addendum_cpu/02b_add_v1/revisao_humana/REVISAO_CEGA_02B.csv (pacote cego original) | 16952ffb99204d46efeab0a49f92bebedbb3b82dddede6765bc742e65fb30cfa |
| runs/02B_addendum_cpu/02b_add_v1/revisao_humana/REVISAO_CEGA_02B_CORRIGIDO.csv (revisão) | 4540ad2ccf46d80ec5ef3731bd73e75bc1bc9ae7420c5e5595495949ba415c10 |
| runs/02BH_cpu/02bh_v1/MORSM_AI_PASSO_02BH_RELATORIO_FINAL.md | 9a543da4d1dbfa50bd82839e69c67a380753d5985067f90e6f5a00a8643a9723 |
