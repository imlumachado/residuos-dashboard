"""Testes do pipeline de consolidação e casos de borda."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.consolidator import hash_arquivo, processar_lote

PDFS_DIR = Path(__file__).resolve().parent.parent / "data" / "pdfs"
PDF_A = "01122025 até 31122025.pdf"


def test_hash_arquivo_estavel():
    p1 = PDFS_DIR / PDF_A
    h1 = hash_arquivo(p1)
    h2 = hash_arquivo(p1)
    assert h1 == h2
    assert len(h1) == 64


def test_processar_lote_completo():
    res = processar_lote(PDFS_DIR, incremental=False)
    assert res["pdfs_encontrados"] == 12
    assert res["pdfs_processados"] == 12
    assert res["registros_extraidos"] == 261
    assert res["registros_validos"] == 261


def test_processar_lote_pdf_corrompido():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_pdf = Path(tmp) / "corrompido.pdf"
        tmp_pdf.write_bytes(b"%PDF-1.4 this is not a real pdf")
        res = processar_lote(Path(tmp), incremental=False)
        assert res["pdfs_com_erro"] == 1
        assert res["registros_extraidos"] == 0


def test_processar_lote_pdf_vazio():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_pdf = Path(tmp) / "vazio.pdf"
        # PDF mínimo sem texto
        tmp_pdf.write_bytes(
            b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
            b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
            b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\n"
            b"trailer<</Root 1 0 R>>\n%%EOF"
        )
        res = processar_lote(Path(tmp), incremental=False)
        # sem registros: não é erro fatal, mas arquivo é reportado como sem dados
        assert res["registros_extraidos"] == 0


def test_incremental_processa_uma_vez():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        controle = tmp_dir / "controle.json"
        pdf = tmp_dir / PDF_A
        pdf.write_bytes((PDFS_DIR / PDF_A).read_bytes())
        res1 = processar_lote(tmp_dir, arquivo_controle=controle, incremental=True)
        assert res1["pdfs_processados"] == 1
        res2 = processar_lote(tmp_dir, arquivo_controle=controle, incremental=True)
        assert res2["pdfs_processados"] == 0
        # novo arquivo é detectado
        novo = tmp_dir / "novo_mes.pdf"
        novo.write_bytes((PDFS_DIR / PDF_A).read_bytes())
        res3 = processar_lote(tmp_dir, arquivo_controle=controle, incremental=True)
        assert res3["pdfs_processados"] == 1
