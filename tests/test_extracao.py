"""Teste rápido da extração nos PDFs de amostra."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.extractors.extractor import extrair_pdf

PDFS_DIR = Path(__file__).resolve().parent.parent / "data" / "pdfs"


def main() -> None:
    for nome in ["01122025 até 31122025.pdf", "01072025 até 31072025.pdf"]:
        pdf = PDFS_DIR / nome
        res = extrair_pdf(pdf)
        print(f"\n=== {nome} — formato {res['formato']}: {len(res['registros'])} registros")
        for r in res["registros"][:4]:
            print({k: v for k, v in r.items() if v is not None})


if __name__ == "__main__":
    main()
