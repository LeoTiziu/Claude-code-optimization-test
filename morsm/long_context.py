"""Extensão de contexto longo (seção 7 do prompt mestre; seção 6 dos prompts de benchmark).

Atividades legítimas de manutenção, evolução e revisão do software já produzido (nunca repetição de texto para
inflar contexto). São tarefas ADICIONAIS (T11+) fora do denominador de produtividade (10 etapas fixas) e entram
no ensaio só no cenário de contexto longo atribuído. O avaliador congelado roda no snapshot final e a regressão
(grupos que passavam e deixaram de passar) é registrada. Os textos são idênticos para todos os tratamentos.
"""
from __future__ import annotations

EXT = [
    ("revisao_geral", "Revise todo o domínio implementado e liste, em no máximo 10 itens, riscos de correção ou manutenção que você encontrar. Não altere código nesta etapa."),
    ("testes_proprios", "Escreva testes de unidade próprios para cada requisito F do contrato (em `test/` ou `tests/`) e execute-os. Corrija defeitos que eles revelarem, sem mudar o contrato."),
    ("refatoracao", "Refatore o domínio para reduzir duplicação e funções longas, mantendo exatamente o comportamento público. Execute as verificações antes e depois."),
    ("documentacao", "Atualize o README com a descrição de cada operação, um exemplo de solicitação por operação e os códigos de erro possíveis."),
    ("revisao_final", "Faça uma nova revisão do conjunto: confirme que todas as regras informadas nas tarefas anteriores continuam valendo e corrija qualquer regressão encontrada."),
]


def extension_tasks(first_id: int = 11) -> list[dict]:
    return [{"id": f"T{first_id + i}", "kind": "maintenance", "slug": name, "request": text, "in_productivity_denominator": False}
            for i, (name, text) in enumerate(EXT)]
