"""Consolidação da base de dados (Fase 7) e controle incremental (Fase 9)."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from ..extractors.extractor import extrair_pdf
from ..services.cleaner import limpar_registro
from ..services.validator import detectar_duplicados, validar_registros


def hash_arquivo(pdf_path: Path) -> str:
    h = hashlib.sha256()
    with open(pdf_path, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def _carregar_controle(caminho: Path) -> dict:
    if caminho.exists():
        try:
            return json.loads(caminho.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def _salvar_controle(caminho: Path, controle: dict) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(
        json.dumps(controle, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def encontrar_novos_pdfs(pasta_pdfs: Path, controle: dict) -> list[Path]:
    """Lista PDFs ainda não processados (por nome + hash)."""
    novos = []
    for pdf in sorted(pasta_pdfs.glob("*.pdf")):
        chave = pdf.name
        if chave in controle:
            continue
        novos.append(pdf)
    return novos


def processar_lote(
    pasta_pdfs: Path,
    arquivo_controle: Path | None = None,
    incremental: bool = True,
) -> dict:
    """Processa os PDFs, limpa, valida e consolida a base."""
    controle_path = arquivo_controle or (
        pasta_pdfs.parent / "processed" / "controle_processamento.json"
    )
    controle = _carregar_controle(controle_path) if incremental else {}

    pdfs = encontrar_novos_pdfs(pasta_pdfs, controle) if incremental else sorted(
        pasta_pdfs.glob("*.pdf")
    )
    if not pdfs:
        return {
            "pdfs_encontrados": 0,
            "pdfs_processados": 0,
            "pdfs_com_erro": 0,
            "registros_extraidos": 0,
            "registros_validos": 0,
            "registros_para_revisao": 0,
            "duplicados": 0,
        }

    todos: list[dict] = []
    erros_pdf: list[dict] = []
    pdfs_processados = 0
    pdfs_com_erro = 0

    for pdf in pdfs:
        try:
            res = extrair_pdf(pdf)
            if res["formato"] == "desconhecido":
                pdfs_com_erro += 1
                erros_pdf.append({"arquivo": pdf.name, "tipo": "Formato desconhecido",
                                  "mensagem": "Estrutura não reconhecida"})
                continue
            registros = res["registros"]
            if not registros:
                erros_pdf.append({"arquivo": pdf.name, "tipo": "PDF sem dados",
                                  "mensagem": "Nenhum registro extraído"})
            for reg in registros:
                limpo = limpar_registro(reg)
                limpo["id_registro"] = f"{pdf.name}::{reg.get('data_coleta')}::{reg.get('numero_ticket')}"
                todos.append(limpo)
            pdfs_processados += 1
            if incremental:
                controle[pdf.name] = {
                    "hash": hash_arquivo(pdf),
                    "data_processamento": datetime.now().isoformat(sep=" ", timespec="seconds"),
                    "registros": len(registros),
                }
        except Exception as e:  # PDF corrompido etc.
            pdfs_com_erro += 1
            erros_pdf.append({"arquivo": pdf.name, "tipo": "Erro de processamento",
                              "mensagem": str(e)})

    if incremental and pdfs_processados:
        _salvar_controle(controle_path, controle)

    validacao = validar_registros(todos)
    duplicados = detectar_duplicados(validacao.registros)

    return {
        "pdfs_encontrados": len(pdfs),
        "pdfs_processados": pdfs_processados,
        "pdfs_com_erro": pdfs_com_erro,
        "registros_extraidos": len(todos),
        "registros_validos": len(validacao.validos),
        "registros_para_revisao": len(validacao.registros) - len(validacao.validos),
        "duplicados": len(duplicados),
        "registros": validacao.registros,
        "erros": validacao.erros + erros_pdf,
        "duplicados_lista": duplicados,
    }
