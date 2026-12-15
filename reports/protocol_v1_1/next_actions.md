# Próximas ações do protocolo v1.1

## Locais (sem IA, podem avançar sem autorização de orçamento)

1. Portaria de modelos por resposta e finalidade (seção 14): `fit_for_exploration` / `fit_for_optimization` / `insufficient_evidence`, validação por projeto excluído com seleção dentro das partições, integrada ao `analise_estatistica.py`. Ainda não implementada.
2. Extensões de manutenção versionadas de 2 benchmarks A (seção 6.1: defeitos preexistentes, mudança legítima de requisito, alteração entre módulos, casos extremos, refatoração) e novos mutantes (falsos positivos/negativos, prontidão). Não tocar P05–P08.
3. Revisão do DOE na região inteira (Z extremos, c = ±1) e redistribuição das replicações com o bloco na identidade (L22), como proposta; matriz nova só depois do minipiloto.
4. Gerador do manuscrito: substituir no texto de métodos a restrição normal de Q pela restrição de sucesso e V_T,total (D28–D30), sem resultados.
5. Testes negativos de isolamento com fixture, assim que o mecanismo (L06) for decidido.

## Dependem do usuário

- **[usuário]** Isolamento: Docker (daemon ativo) ou usuário Windows dedicado, e como a CLI se autentica dentro dele (L06).
- **[usuário]** Autorização por bloco do minipiloto (B1–B5), com tetos por ensaio e por projeto (`minipilot_proposal.md`).
- **[usuário]** L20: aceitar a taxa de abstenção, aumentar a informação perto da fronteira ou rever p_min, antes de qualquer dado confirmatório.
- **[usuário]** Congelar WS-v1, Δ de não inferioridade, perfil de ruído do Static e regra de escolha (λ ou ε-restrito).
- **[usuário]** Busca em Scopus/WoS e textos completos pendentes (seção 19).
