"""Testes de extração nos PDFs reais (integração)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

from app.extractors.extractor import detectar_formato, extrair_pdf
from app.services.cleaner import limpar_registro
from app.services.validator import validar_registros

PDFS_DIR = Path(__file__).resolve().parent.parent / "data" / "pdfs"

PDF_FORMATO_A = "01122025 até 31122025.pdf"
PDF_FORMATO_B = "01072025 até 31072025.pdf"


def test_detectar_formato_a():
    assert detectar_formato(PDFS_DIR / PDF_FORMATO_A) == "A"


def test_detectar_formato_b():
    assert detectar_formato(PDFS_DIR / PDF_FORMATO_B) == "B"


def test_detectar_formato_a_titulo_variante():
    # março/2026 usa "Relatório de Serviços" mas estrutura A
    assert detectar_formato(PDFS_DIR / "01032026 até 31032026.pdf") == "A"


@pytest.mark.parametrize("arquivo,esperado", [
    (PDF_FORMATO_A, 22),   # 14 orgânicos + 4 papel + 4 plástico
    (PDF_FORMATO_B, 21),   # 13 orgânicos + 4 papel + 4 plástico
])
def test_total_registros(arquivo, esperado):
    res = extrair_pdf(PDFS_DIR / arquivo)
    assert len(res["registros"]) == esperado


def test_registros_validos_apos_limpeza():
    res = extrair_pdf(PDFS_DIR / PDF_FORMATO_A)
    limpos = [limpar_registro(r) for r in res["registros"]]
    validacao = validar_registros(limpos)
    assert len(validacao.validos) == len(limpos)


def test_campos_preenchidos_formato_a():
    res = extrair_pdf(PDFS_DIR / PDF_FORMATO_A)
    r = limpar_registro(res["registros"][0])
    assert r["data_coleta"] is not None
    assert r["quantidade"] is not None
    assert r["unidade_medida"] in ("KG", "EQ", "T")
    assert r["tipo_residuo"] is not None
    assert r["destinacao"] is not None


def test_campos_preenchidos_formato_b():
    res = extrair_pdf(PDFS_DIR / PDF_FORMATO_B)
    r = limpar_registro(res["registros"][0])
    assert r["data_coleta"] is not None
    assert r["quantidade"] is not None
    assert r["unidade_medida"] in ("KG", "EQ", "T")
    assert r["tipo_residuo"] is not None
    assert r["destinacao"] is not None


def test_todos_pdfs_processam():
    pdfs = sorted(PDFS_DIR.glob("*.pdf"))
    assert len(pdfs) == 12
    for pdf in pdfs:
        res = extrair_pdf(pdf)
        assert res["formato"] in ("A", "B"), f"{pdf.name}: {res['formato']}"
        assert len(res["registros"]) > 0, f"{pdf.name}: sem registros"
