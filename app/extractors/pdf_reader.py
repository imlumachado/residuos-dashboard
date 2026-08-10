"""Leitura de PDFs e extração de linhas por coordenadas."""
from __future__ import annotations

from pathlib import Path

import pdfplumber


def obter_linhas(pdf_path: Path, top_round: int = 0) -> list[list[tuple[float, str]]]:
    """Retorna as linhas de cada página, agrupadas por coordenada vertical.

    Cada linha é uma lista de (x0, texto) ordenada horizontalmente.
    """
    paginas = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        for page in pdf.pages:
            words = page.extract_words()
            agrupadas: dict[float, list[tuple[float, str]]] = {}
            for w in words:
                key = round(w["top"], top_round)
                agrupadas.setdefault(key, []).append((w["x0"], w["text"]))
            linhas = [sorted(v) for _, v in sorted(agrupadas.items())]
            paginas.append(linhas)
    return paginas


def linhas_texto(pdf_path: Path) -> list[list[str]]:
    """Retorna o texto de cada linha, por página, sem coordenadas."""
    return [
        [" ".join(t for _, t in linha) for linha in pagina]
        for pagina in obter_linhas(pdf_path)
    ]


def texto_completo(pdf_path: Path) -> str:
    """Retorna todo o texto do PDF concatenado."""
    return "\n".join(
        linha for pagina in linhas_texto(pdf_path) for linha in pagina
    )
