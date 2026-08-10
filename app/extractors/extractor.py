"""Detecção de formato e orquestração da extração."""
from __future__ import annotations

from pathlib import Path

from ..extractors import format_a, format_b
from ..extractors.pdf_reader import texto_completo

MARCA_FORMATO_A = "CERTIFICADO DE DESTINA"
MARCA_TABELA_A = "NR.TICKET"
MARCA_FORMATO_B = "REL. DE SERVI"
MARCA_MTR_E = "NUM. MTR-E"


def detectar_formato(pdf_path: Path) -> str:
    """Retorna 'A', 'B' ou 'desconhecido'.

    A detecção é estrutural (colunas e marcadores), pois alguns PDFs do
    formato A usam o título "Relatório de Serviços" e outros
    "Certificado de Destinação de Resíduos".
    """
    texto = texto_completo(pdf_path).upper()
    if MARCA_TABELA_A in texto and "MTR SINIR" in texto:
        return "A"
    if MARCA_FORMATO_B in texto and MARCA_MTR_E in texto:
        return "B"
    if MARCA_FORMATO_A in texto:
        return "A"
    if MARCA_FORMATO_B in texto:
        return "B"
    return "desconhecido"


def extrair_pdf(pdf_path: Path) -> dict:
    """Extrai registros de um PDF, detectando o formato automaticamente."""
    arquivo_origem = pdf_path.name
    formato = detectar_formato(pdf_path)
    if formato == "A":
        registros = format_a.extrair(pdf_path, arquivo_origem, formato)
    elif formato == "B":
        registros = format_b.extrair(pdf_path, arquivo_origem, formato)
    else:
        registros = []
    return {"arquivo": arquivo_origem, "formato": formato, "registros": registros}
