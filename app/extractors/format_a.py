"""Parser do Formato A — Certificado de Destinação de Resíduos (ARS)."""
from __future__ import annotations

import re
from pathlib import Path

from ..extractors.pdf_reader import obter_linhas
from ..models import registro_vazio

CODIGO_RESIDUO_PARA_UNIDADE = {
    "4084": "EQ",
    "4035": "KG",
    "4576": "KG",
}

RE_DATA = re.compile(r"^\d{2}/\d{2}/\d{4}$")
RE_MTR_SINIR = re.compile(r"^\d{12}$")
RE_ITEM = re.compile(r"^(\d{4})\s+(.+?)\s+(\d{4})\s+(.+?)\s+Qtde")


def _limpar(texto: str) -> str:
    return " ".join(texto.split())


def _is_data(token: str) -> bool:
    return bool(RE_DATA.match(token))


def _parse_bloco(dados: dict, linha: str) -> dict | None:
    """Captura o item/filial/resíduo de um cabeçalho de bloco."""
    m = RE_ITEM.match(linha)
    if not m:
        return None
    dados["codigo_item"] = m.group(1)
    dados["descricao_item"] = _limpar(m.group(2))
    dados["codigo_residuo"] = m.group(3)
    dados["tipo_residuo"] = _limpar(m.group(4))
    dados["unidade_medida"] = CODIGO_RESIDUO_PARA_UNIDADE.get(
        m.group(3), "KG"
    )
    return dados


def _parse_linha_dados(dados: dict, linha: str) -> dict | None:
    """Converte uma linha de dados do bloco em registro."""
    tokens = _limpar(linha).split()
    if len(tokens) < 12 or not _is_data(tokens[0]):
        return None
    reg = registro_vazio()
    reg.update(dados)
    reg["data_coleta"] = tokens[0]
    reg["numero_ticket"] = tokens[1]
    reg["numero_mtr"] = tokens[2]
    # Grupo SERVIÇOS\TRANSPORTE: Qtde, Excesso, Valor UN, Valor Total
    reg["quantidade_servico"] = tokens[3]
    reg["valor_unitario_servico"] = tokens[5]
    reg["valor_total_servico"] = tokens[6]
    # Grupo RESÍDUO: Qtde, Excesso, Valor UN, Valor Total
    reg["quantidade"] = tokens[7]
    reg["valor_unitario"] = tokens[9]
    reg["valor_total"] = tokens[10]
    mtr = tokens[11]
    if RE_MTR_SINIR.match(mtr):
        reg["mtr_sinir"] = mtr
        reg["destinacao"] = " ".join(tokens[12:])
    else:
        reg["destinacao"] = " ".join(tokens[11:])
    return reg


def extrair(pdf_path: Path, arquivo_origem: str, formato: str) -> list[dict]:
    """Extrai registros de um PDF no formato A."""
    paginas = obter_linhas(pdf_path)
    registros: list[dict] = []
    dados = registro_vazio()
    dados["arquivo_origem"] = arquivo_origem
    dados["formato"] = formato

    for idx, pagina in enumerate(paginas, start=1):
        linhas = [" ".join(t for _, t in l) for l in pagina]
        for linha in linhas:
            limpa = _limpar(linha)
            if not limpa:
                continue
            if _parse_bloco(dados, limpa):
                continue
            if "RESUMO" in limpa or "Total" in limpa or "Faturamento" in limpa:
                continue
            reg = _parse_linha_dados(dados, limpa)
            if reg:
                reg["pagina_origem"] = idx
                registros.append(reg)
    return registros
