"""Fase 1 - Diagnóstico dos PDFs."""
import sys
from pathlib import Path
import fitz

PDFS_DIR = Path(__file__).resolve().parent.parent / "data" / "pdfs"


def diagnosticar(pdf_path: Path) -> None:
    print("=" * 80)
    print(f"ARQUIVO: {pdf_path.name}")
    doc = fitz.open(pdf_path)
    print(f"Páginas: {doc.page_count} | Tamanho: {pdf_path.stat().st_size} bytes")
    texto_total = ""
    for i, page in enumerate(doc):
        texto = page.get_text().strip()
        texto_total += texto
        print(f"  - Página {i+1}: {len(texto)} chars de texto selecionável")
    if len(texto_total) < 50:
        print("  >>> ATENÇÃO: PDF possivelmente escaneado (sem texto selecionável)")
    else:
        print(">>> PRIMEIRAS 1500 CHARS DO TEXTO:")
        print(texto_total[:1500])
    doc.close()


def main() -> None:
    pdfs = sorted(PDFS_DIR.glob("*.pdf"))
    print(f"Total de PDFs: {len(pdfs)}\n")
    for p in pdfs:
        try:
            diagnosticar(p)
        except Exception as e:
            print(f"ERRO ao abrir {p.name}: {e}")
        print()


if __name__ == "__main__":
    sys.exit(main())
