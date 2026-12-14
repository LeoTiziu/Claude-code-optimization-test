"""Pacotes de contexto dos fatores X1, Z1 e Z2 (seções 9-10 do prompt mestre; seção 6 dos prompts de benchmark).

- X1  contexto adicional RELEVANTE (notas de revisão/manutenção do domínio do projeto), em tokens estimados.
- Z1  histórico inicial acumulado (tamanho total), Z2 fração IRRELEVANTE desse histórico. O tamanho de Z1 não
      depende de Z2: a fração só troca entradas relevantes por irrelevantes de domínios sem relação com o projeto.
- Todo conteúdo é CONTEXTO RECONSTRUÍDO e sintético (history_kind = "reconstructed"), nunca histórico real de sessão.
- Entradas são únicas (sem texto repetido para inflar) e escolhidas de forma determinística pela semente.
- Nada aqui contém nomes de operações, casos de teste ou valores esperados: as instruções essenciais da tarefa
  ficam sempre no prompt da tarefa e não mudam com X1, Z1 ou Z2.
Tokens são ESTIMADOS (caracteres/4); a medida efetiva vem dos tokens de cache da 1ª requisição (telemetria).
"""
from __future__ import annotations

import hashlib
import json
import re

import numpy as np

CHARS_PER_TOKEN = 4.0

TEMPLATES = [
    "Ao revisar {sujeito}, a equipe registrou {preocupacao}. Encaminhamento acordado: {resolucao}.",
    "Revisão de código #{n}: em {sujeito}, o revisor apontou {preocupacao}. Decisão: {resolucao}.",
    "Manutenção planejada de {sujeito}. Situação encontrada: {preocupacao}. Ação tomada: {resolucao}.",
    "Pós-revisão: {sujeito} voltou a aparecer na pauta por causa de {preocupacao}. Combinou-se {resolucao}.",
    "Nota de decisão técnica sobre {sujeito}: {preocupacao}. Optou-se por {resolucao}, sem mudar o escopo original.",
    "Retrospectiva do ciclo: {sujeito} teve {preocupacao}. Como resposta, {resolucao}.",
    "Pedido de mudança relacionado a {sujeito}: {preocupacao}. Parecer: {resolucao}.",
    "Registro de auditoria interna — {sujeito}. Observação: {preocupacao}. Providência: {resolucao}.",
    "Discussão de pareamento sobre {sujeito}: surgiu {preocupacao}. Conclusão do grupo: {resolucao}.",
    "Checklist de entrega, item {sujeito}: constatou-se {preocupacao}; registrou-se que {resolucao}.",
    "Comentário de integração contínua em {sujeito}: houve {preocupacao}. Procedimento adotado: {resolucao}.",
    "Ata curta de alinhamento — {sujeito}: {preocupacao}. Próximo passo definido: {resolucao}.",
]
TIPOS = ["nota de revisão", "registro de manutenção", "decisão técnica", "comentário de integração", "ata de alinhamento"]
AUTORES = ["rev-" + s for s in ("alfa", "bravo", "cedro", "delta", "eco", "faro", "gema", "hera", "iris", "jade", "kilo", "luz")]

# --- relevante: preocupações e resoluções genéricas de engenharia (sem regras do contrato) ---
REL_PREOCUPACOES = [
    "validação de entradas espalhada em mais de um ponto do código", "mensagens de erro pouco específicas para quem consome a interface",
    "nomes de funções que não deixam claro o efeito colateral", "funções longas misturando leitura, cálculo e gravação",
    "ausência de um teste de regressão para um defeito já corrigido", "dependência implícita da ordem em que os dados são carregados",
    "duplicação de pequenos trechos de formatação de saída", "comentários desatualizados em relação ao comportamento real",
]
REL_RESOLUCOES = [
    "extrair a verificação para uma função única e reaproveitá-la", "revisar os nomes e documentar o efeito de cada função",
    "separar leitura, cálculo e gravação em passos pequenos", "adicionar um teste que reproduza o defeito antes de corrigi-lo",
    "centralizar a formatação da resposta em um único ponto", "registrar a decisão no histórico e revisitar no próximo ciclo",
]
REL_SUJEITOS = {
    "stockmanager": ["o cadastro de produtos", "a rotina de movimentação de estoque", "o relatório de valores em estoque", "a exportação em CSV",
                     "o cálculo de saldos", "a busca por nome e código", "os alertas de estoque baixo", "a gravação do arquivo de dados"],
    "schedulemanager": ["o cadastro de clientes", "a criação de reservas", "o cálculo de horários de término", "a consulta de janelas livres",
                        "o cancelamento de reservas", "a troca de horário", "a listagem por período", "a gravação do arquivo de dados"],
    "dataanalyzer": ["a leitura de arquivos CSV", "o tratamento de campos vazios", "o cálculo de médias e medianas", "a detecção de valores extremos",
                     "o agrupamento por categoria", "a exportação dos resultados", "a validação do cabeçalho", "a gravação do arquivo de dados"],
    "routeoptimizer": ["a construção do grafo", "o cadastro de trechos", "o cálculo do menor caminho", "a escolha entre rotas equivalentes",
                       "a conferência de limites de carga", "a comparação de alternativas", "o relatório do grafo", "a gravação do arquivo de dados"],
    "ordermanager": ["o cadastro de clientes", "a montagem de pedidos", "o cálculo de totais", "a aplicação de descontos",
                     "a confirmação de pedidos", "o cancelamento e a devolução ao estoque", "o relatório de vendas", "a gravação do arquivo de dados"],
    "taskmanager": ["o cadastro de tarefas", "o ajuste de prioridades", "o controle de prazos", "o encadeamento de dependências",
                    "a ordem de execução sugerida", "a mudança de status", "o relatório de andamento", "a gravação do arquivo de dados"],
    "accesscontrol": ["o cadastro de usuários de teste", "a definição de papéis", "a concessão de permissões", "a associação entre usuários e papéis",
                      "a verificação de acesso", "a revogação de permissões", "o registro de auditoria", "a gravação do arquivo de dados"],
    "loganalyzer": ["a leitura de arquivos de registro", "a validação do formato das linhas", "a filtragem por período", "o agrupamento por origem",
                    "a contagem de falhas", "a busca por padrões em mensagens", "o relatório resumido", "a gravação do arquivo de dados"],
}

# --- irrelevante: domínios sem relação com os benchmarks (nem com o grupo B) ---
IRR_SETS = [
    {"sujeitos": ["a escala de limpeza do prédio", "o contrato do restaurante interno", "a reserva das salas de reunião", "o calendário de férias coletivas",
                  "a renovação dos crachás", "a compra de material de escritório", "o plano de evacuação", "a manutenção dos elevadores"],
     "preocupacoes": ["atrasos recorrentes nas respostas dos fornecedores", "divergência entre o calendário impresso e o digital", "reclamações sobre o ruído no andar",
                      "falta de um responsável nomeado para o assunto", "prazos de renovação perdidos no trimestre anterior", "orçamentos recebidos fora do formato pedido",
                      "dúvidas sobre quem aprova gastos pequenos", "avisos enviados para a lista de e-mail errada"],
     "resolucoes": ["nomear um responsável e comunicar à equipe", "padronizar o formulário de pedido", "publicar o calendário em um único lugar",
                    "pedir três orçamentos antes de aprovar", "revisar a lista de distribuição", "agendar uma conversa de fechamento com o fornecedor"]},
    {"sujeitos": ["a campanha de newsletter do trimestre", "o evento de integração de novos colegas", "o álbum de fotos da conferência", "o texto do relatório anual",
                  "a identidade visual dos cartões", "o patrocínio da maratona local", "a pesquisa de clima", "o treinamento de oratória"],
     "preocupacoes": ["baixa participação nas inscrições", "textos longos demais para o espaço previsto", "imagens sem autorização de uso registrada",
                      "datas sugeridas que coincidem com feriados", "resultados da pesquisa sem comparação com o ano anterior", "orçamento estourado por uma linha de brindes",
                      "revisões pedidas depois do prazo de fechamento", "falta de padrão nas legendas"],
     "resolucoes": ["encurtar o texto e revisar com a comunicação", "registrar a autorização antes de publicar", "mover o evento para a semana seguinte",
                    "incluir a comparação histórica no anexo", "fechar o escopo dos brindes com a diretoria", "usar um modelo único de legenda"]},
]


def est_tokens(text: str) -> int:
    return int(round(len(text) / CHARS_PER_TOKEN))


def _entries(kind: str, slug: str, rng: np.random.Generator, n_max: int, start: int = 0) -> list[dict]:
    """Gera n_max entradas únicas e embaralhadas de um conjunto (relevante do projeto ou irrelevante)."""
    if kind == "relevant":
        subj, pre, res = REL_SUJEITOS[slug], REL_PREOCUPACOES, REL_RESOLUCOES
        sets = [(subj, pre, res)]
    else:
        sets = [(s["sujeitos"], s["preocupacoes"], s["resolucoes"]) for s in IRR_SETS]
    space = [(si, ti, a, b, c) for si, (subj, pre, res) in enumerate(sets) for ti in range(len(TEMPLATES))
             for a in range(len(subj)) for b in range(len(pre)) for c in range(len(res))]
    order = rng.permutation(len(space))[:n_max]
    out = []
    for k, idx in enumerate(order):
        si, ti, a, b, c = space[int(idx)]
        subj, pre, res = sets[si]
        n = start + k + 1
        text = TEMPLATES[ti].format(sujeito=subj[a], preocupacao=pre[b], resolucao=res[c], n=1000 + n)
        head = f"[{'R' if kind == 'relevant' else 'I'}{n:04d}] 2029-{(n * 7) % 12 + 1:02d}-{(n * 11) % 27 + 1:02d} · {AUTORES[n % len(AUTORES)]} · {TIPOS[n % len(TIPOS)]}"
        out.append({"id": f"{'R' if kind == 'relevant' else 'I'}{n:04d}", "relevance": kind, "text": f"{head}\n{text}\n"})
    return out


def _take(entries: list[dict], target_tokens: int) -> list[dict]:
    """Prefixo de entradas cujo total estimado fica o mais perto possível de target sem ultrapassá-lo em mais de meia entrada."""
    out, tot = [], 0
    for e in entries:
        t = est_tokens(e["text"])
        if tot + t / 2 > target_tokens:
            break
        out.append(e)
        tot += t
    return out


def build_pack(slug: str, x1_tokens: int, z1_tokens: int, z2_pct: float, seed: int) -> tuple[str, dict]:
    """Devolve (texto, manifesto). z2_pct em [0,100]; x1/z1 em tokens estimados."""
    if not 0 <= z2_pct <= 100:
        raise ValueError("z2_pct fora de [0,100]")
    rng = np.random.default_rng(seed)
    pool_rel = _entries("relevant", slug, rng, 1200)
    pool_irr = _entries("irrelevant", slug, rng, 1200)
    x1_items = _take(pool_rel, x1_tokens) if x1_tokens > 0 else []
    rest_rel = pool_rel[len(x1_items):]  # disjunto de X1
    # Z1: tamanho fixo; Z2 define a fração (em tokens) de entradas irrelevantes
    irr_target = int(round(z1_tokens * z2_pct / 100))
    z_irr = _take(pool_irr, irr_target) if irr_target > 0 else []
    irr_tok = sum(est_tokens(e["text"]) for e in z_irr)
    z_rel = _take(rest_rel, max(z1_tokens - irr_tok, 0)) if z1_tokens > 0 else []
    z_items = z_rel + z_irr
    z_items = [z_items[i] for i in np.random.default_rng(seed + 1).permutation(len(z_items))]
    parts = []
    if x1_items:
        parts.append("## CONTEXTO ADICIONAL DO PROJETO (material de apoio)\n\n" + "\n".join(e["text"] for e in x1_items))
    if z_items:
        parts.append("## HISTÓRICO DO PROJETO (registros anteriores)\n\n" + "\n".join(e["text"] for e in z_items))
    text = ("\n".join(parts)).strip() + "\n" if parts else ""
    ids = [e["id"] for e in x1_items + z_items]
    texts = [e["text"] for e in x1_items + z_items]
    z_tok = sum(est_tokens(e["text"]) for e in z_items)
    manifest = {
        "kind": "reconstructed_synthetic", "history_kind": "reconstructed", "slug": slug, "seed": seed,
        "token_estimate_method": f"len(chars)/{CHARS_PER_TOKEN:g}",
        "x1": {"target_tokens": x1_tokens, "est_tokens": sum(est_tokens(e["text"]) for e in x1_items), "entries": len(x1_items)},
        "z1": {"target_tokens": z1_tokens, "est_tokens": z_tok, "entries": len(z_items)},
        "z2": {"target_pct": z2_pct, "observed_pct": round(100 * sum(est_tokens(e["text"]) for e in z_irr) / z_tok, 2) if z_tok else None,
               "irrelevant_entries": len(z_irr), "relevant_entries": len(z_rel)},
        "all_entries_unique": len(set(texts)) == len(texts), "n_entries": len(ids), "entry_ids": ids,
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "est_tokens_total": est_tokens(text),
    }
    return text, manifest


def leaks(text: str, forbidden: list[str]) -> list[str]:
    """Itens proibidos (nomes de operação, rótulos de teste) presentes no texto do pacote."""
    return [f for f in forbidden if re.search(re.escape(f), text)]


def save_pack(text: str, manifest: dict, dest_dir) -> tuple:
    from pathlib import Path
    d = Path(dest_dir)
    d.mkdir(parents=True, exist_ok=True)
    (d / "context_pack.md").write_text(text, encoding="utf-8", newline="\n")
    (d / "context_pack_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    return d / "context_pack.md", d / "context_pack_manifest.json"
