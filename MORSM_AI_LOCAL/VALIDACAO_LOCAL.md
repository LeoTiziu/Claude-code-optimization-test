# Validação do pacote de migração

- 27 testes unitários aprovados (`python -m pytest -q tests_local.py`).
- Contagens dos planos verificadas: 24, 84, 504, 780, 144; pilotos 24, 84, 72, 156, 48.
- Fixture de integração dos cinco passos concluída em diretório temporário, incluindo precompute, 6000 sequências simuladas, relatórios, consolidação, PCA/CV e bootstrap. O backend artificial não representa o Qwen e não produziu evidência experimental. A pasta temporária foi descartada.
- As verdades teóricas de entropia condicional do Markov simétrico (diag 0,7) correspondem aos valores dos relatórios históricos, dentro da precisão textual.
- Não foi realizado download de modelo, inferência real, execução Windows, teste da GPU do usuário ou teste de fallback com o dispositivo real nesta sessão. Transformers não estava instalado no ambiente de testes. Consultadas as documentações oficiais de instalação PyTorch e chat template 4.57.1 para orientar a execução.
- A reconstrução de corpora/planos usa o relatório Markdown, não JSON bruto nem notebooks originais. O starter deve ser complementado pelo Claude conforme os prompts antes da aprovação científica. Fixtures e resultados reais não podem ser misturados.
