"""Domínio do projeto. Registre aqui as operações ("nome.da.operacao") em `handlers`.

Cada handler recebe o estado (dict mutável, persistido pelo CLI) e os args; devolve os dados de sucesso ou
levanta AppError com o código padronizado. O estado só é gravado se o handler terminar sem erro.
"""
from .errors import AppError  # noqa: F401


def initial_state():
    return {}


handlers = {}
