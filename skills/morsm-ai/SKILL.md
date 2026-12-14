---
name: morsm-ai
description: Escolhe e aplica configurações operacionais de baixo consumo de tokens para tarefas de programação, consultando o motor estatístico local do MORSM-AI (modelo Static ou Adaptive). Use quando o usuário pedir para economizar tokens, configurar uma sessão de programação eficiente, consultar o MORSM-AI ou executar um protocolo experimental do laboratório.
---

# MORSM-AI

Interface do motor matemático local. A matemática roda em Python local; não use
outra IA para calcular.

## Antes de tudo

1. Rode `python -m morsm.cli doctor` na raiz do laboratório. Se falhar, pare e mostre o erro.
2. Rode `python -m morsm.cli recommend <pasta-do-projeto>`.
3. Se a resposta tiver `"mode": "safe"`, diga ao usuário que a recomendação é conservadora e **não** derivada de modelo (não há modelo congelado ou a tarefa está fora do domínio).

## Modos

| Modo | Quando | O que fazer |
|---|---|---|
| Recommend | padrão | só recomenda parâmetros; nenhuma chamada extra |
| Observe | usuário quer medir | não muda configuração; coleta tokens do transcript ao final |
| Safe | fora do domínio ou sem modelo | configuração conservadora; avise baixa confiabilidade |
| Static / Adaptive | há modelo válido | use `recommend`; Adaptive só com versão promovida |
| Research | protocolo do laboratório | `python -m morsm.cli experiment --phase <fase>` (dry-run; execução exige autorização do usuário) |
| Auto | usuário autorizou limites | execute dentro dos limites; nunca os amplie sozinho |

## Durante a tarefa

- Leia só os arquivos que a tarefa toca; prefira busca direcionada a leituras completas.
- Mantenha uma lista curta de requisitos já combinados e confira-a antes de concluir.
- Verifique com testes ou checagem de tipos, não com releitura extensa.
- Resposta final curta: o que mudou e como foi verificado.

Detalhes de cada modo e dos parâmetros: `references/modes.md` (leia só se precisar).
