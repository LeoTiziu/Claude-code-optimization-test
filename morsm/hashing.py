"""SHA-256 estável entre sistemas operacionais.

Arquivos de texto têm CRLF normalizado para LF antes do hash: o git do
repositório fixa LF (.gitattributes), mas o Python no Windows grava CRLF por
padrão. Assim um manifesto gerado no Windows confere num clone Linux e
vice-versa. Arquivos binários (com byte NUL) são hasheados sem alteração.
"""
from __future__ import annotations

import hashlib
from pathlib import Path


def content_sha256(path: Path | str) -> str:
    data = Path(path).read_bytes()
    if b"\x00" not in data[:8192]:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()
