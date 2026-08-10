"""Suporte a OCR para PDFs escaneados (reserva para evolução futura)."""
from __future__ import annotations

from pathlib import Path


def precisa_ocr(pdf_path: Path, texto: str, limite: int = 50) -> bool:
    """Heurística simples: PDF com pouco texto selecionável provavelmente é escaneado."""
    return len(texto.strip()) < limite


def ocr_pdf(pdf_path: Path) -> str:
    """Placeholder — ainda não implementado (depende de Tesseract)."""
    raise NotImplementedError(
        "OCR ainda não habilitado. Para PDFs escaneados, instale pytesseract "
        "e Tesseract OCR e implemente app/extractors/ocr.py."
    )
