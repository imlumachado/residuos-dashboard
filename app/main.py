"""Ponto de entrada do pipeline de processamento.

Uso:
    python -m app.main
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from .extractors.pdf_reader import texto_completo
from .extractors.ocr import precisa_ocr
from .services.consolidator import processar_lote
from .services.normalizer import normalizar_registro_para_base
from .services.validator import ResultadoValidacao

RAIZ = Path(__file__).resolve().parent.parent
PASTA_PDFS = RAIZ / "data" / "pdfs"
PASTA_OUTPUT = RAIZ / "data" / "output"


def salvar_base(resultado: dict) -> None:
    PASTA_OUTPUT.mkdir(parents=True, exist_ok=True)
    registros = [normalizar_registro_para_base(r) for r in resultado["registros"]]

    df = pd.DataFrame(registros)

    parquet = PASTA_OUTPUT / "residuos.parquet"
    if parquet.exists():
        base_anterior = pd.read_parquet(parquet)
        df = pd.concat([base_anterior, df], ignore_index=True)

    if not df.empty and "id_registro" in df.columns:
        df = df.drop_duplicates(subset=["id_registro"], keep="last")

    df = df.sort_values(["arquivo_origem", "data_coleta"]).reset_index(drop=True)

    df.to_parquet(parquet, index=False)
    df.to_csv(PASTA_OUTPUT / "residuos.csv", index=False, encoding="utf-8-sig")
    with pd.ExcelWriter(PASTA_OUTPUT / "residuos.xlsx", engine="openpyxl") as xw:
        df.to_excel(xw, sheet_name="residuos", index=False)
        if resultado["erros"]:
            pd.DataFrame(resultado["erros"]).to_excel(
                xw, sheet_name="erros_extracao", index=False
            )
    print(f"Base consolidada gerada em {PASTA_OUTPUT}")
    print(f"  residuos.parquet ({len(df)} registros) | residuos.csv | residuos.xlsx")


def relatorio(resultado: dict) -> None:
    print("\nProcessamento concluído")
    print(f"  PDFs encontrados:        {resultado['pdfs_encontrados']}")
    print(f"  Processados com sucesso: {resultado['pdfs_processados']}")
    print(f"  Com inconsistências:     {resultado['pdfs_com_erro']}")
    print(f"  Registros extraídos:     {resultado['registros_extraidos']}")
    print(f"  Registros válidos:       {resultado['registros_validos']}")
    print(f"  Registros para revisão:  {resultado['registros_para_revisao']}")
    print(f"  Duplicados:              {resultado['duplicados']}")
    if resultado.get("erros"):
        print("\nProblemas identificados:")
        for e in resultado["erros"][:10]:
            print(f"  - [{e.get('arquivo')}] {e.get('tipo')}: {e.get('mensagem')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline de extração de resíduos")
    parser.add_argument("--pasta-pdfs", type=Path, default=PASTA_PDFS)
    parser.add_argument("--sem-incremental", action="store_true",
                        help="Reprocessa todos os PDFs, ignorando o controle")
    args = parser.parse_args()

    pasta = args.pasta_pdfs
    if not pasta.exists():
        sys.exit(f"Pasta de PDFs não encontrada: {pasta}")

    # aviso de OCR quando houver PDFs escaneados
    for pdf in sorted(pasta.glob("*.pdf")):
        try:
            texto = texto_completo(pdf)
            if precisa_ocr(pdf, texto):
                print(f"[aviso] {pdf.name} parece ser escaneado (sem texto selecionável).")
        except Exception:
            pass

    resultado = processar_lote(pasta, incremental=not args.sem_incremental)
    relatorio(resultado)
    if resultado.get("registros"):
        salvar_base(resultado)


if __name__ == "__main__":
    main()
