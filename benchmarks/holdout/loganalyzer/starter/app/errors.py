"""Erro esperado do domínio: o CLI o converte em {"ok":false,"error":{"code","message"}} com exit code 1.

Códigos: ENTRADA_INVALIDA, NAO_ENCONTRADO, DUPLICADO, CONFLITO, DADOS_CORROMPIDOS, SEM_ROTA, OPERACAO_INVALIDA.
"""


class AppError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code
