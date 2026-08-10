"""Parser do Formato B — Relatório de Serviços (SATOM/TCI)."""
from __future__ import annotations

import re
from pathlib import Path

from ..extractors.pdf_reader import obter_linhas
from ..models import registro_vazio

RE_TICKET = re.compile(r"^(\d{4}) - (\d{6})")
RE_DATA = re.compile(r"^(\d{2}/\d{2}/\d{2})$")
RE_MTR_E = re.compile(r"Num\.?\s*MTR-e?:\s*(\d+)")
RE_CLIENTE = re.compile(r"Cliente:\s*ID\s*(\d+)\s*-\s*([^/]+?)\s*/\s*Gerador:\s*([^-]+?)\s*-\s*CPF/CNPJ:\s*([\d./-]+)")
RE_CONTRATO = re.compile(r"Contrato:\s*(\d+)")
RE_GRUPO = re.compile(r"Grupo\s+de\s+Contrato:\s*([A-ZÁÉÍÓÚÇ/0-9 ]+)")
RE_DESTINACAO = re.compile(r"Destina[çc][ãa]o:\s*([A-ZÁÉÍÓÚÇ.0-9 -]+)")
RE_EQUIPAMENTO = re.compile(r"Tipo\s+de\s+Equipamento:\s*([A-Z0-9,.\u00b3 ]+)")
RE_ENDERECO = re.compile(r"End\.?\s*de\s*Coleta:\s*([A-ZÁÉÍÓÚÇ0-9.,-]+\s+[A-ZÁÉÍÓÚÇ0-9.,-]+(?:\s+[A-ZÁÉÍÓÚÇ0-9.,-]+)*)")
RE_SERVICO = re.compile(r"SERVICO\s+POR\s+(EQUIPAM|COLETA)\s+(\d+,\d+)\s+R\$([\d.,]+)\s+R\$([\d.,]+)")
RE_DESTINO_LINHA = re.compile(r"DESTINACAO\s+POR\s+(EQUI|KG)\s+(\d+,\d+)\s+R\$([\d.,]+)\s+R\$([\d.,]+)\s+R\$([\d.,]+)")

UNIDADE_SUBTIPO = {"EQUI": "EQ", "KG": "KG"}


def _limpar(texto: str) -> str:
    return " ".join(texto.split())


def _parse_cabecalho(linha: str, dados: dict) -> None:
    m = RE_CLIENTE.search(linha)
    if m:
        dados["cliente"] = _limpar(m.group(2))
        dados["cnpj"] = m.group(4)
    m = RE_CONTRATO.search(linha)
    if m:
        dados["contrato"] = m.group(1)
    m = RE_GRUPO.search(linha)
    if m:
        dados["tipo_residuo"] = _limpar(m.group(1))
    m = RE_DESTINACAO.search(linha)
    if m:
        dados["destinacao"] = _limpar(m.group(1))
    m = RE_EQUIPAMENTO.search(linha)
    if m:
        dados["descricao_item"] = _limpar(m.group(1))
    m = RE_ENDERECO.search(linha)
    if m:
        dados["endereco"] = _limpar(m.group(1))


def _parse_linha(linha: str) -> dict | None:
    """Converte uma linha de dados em componentes serviço/destinação."""
    mt = RE_TICKET.match(linha)
    if not mt:
        return None
    ticket = f"{mt.group(1)} - {mt.group(2)}"
    resto = linha[mt.end():].strip()
    partes = resto.split(maxsplit=3)
    if not partes:
        return None
    data = partes[0]
    if not RE_DATA.match(data):
        return None
    status = partes[1] if len(partes) > 1 else ""
    out: dict = {
        "ticket": ticket,
        "data": data,
        "status": status,
        "servico": None,
        "destinacao": None,
        "mtr_e": None,
    }
    linha_sem_data = resto
    ms = RE_SERVICO.search(linha_sem_data)
    if ms:
        out["servico"] = {
            "tipo": ms.group(1),
            "qtde": ms.group(2),
            "preco": ms.group(3),
            "valor": ms.group(4),
        }
    md = RE_DESTINO_LINHA.search(linha_sem_data)
    if md:
        out["destinacao"] = {
            "tipo": md.group(1),
            "qtde": md.group(2),
            "preco": md.group(3),
            "valor": md.group(4),
            "total": md.group(5),
        }
    mm = RE_MTR_E.search(linha_sem_data)
    if mm:
        out["mtr_e"] = mm.group(1)
    return out


def extrair(pdf_path: Path, arquivo_origem: str, formato: str) -> list[dict]:
    """Extrai registros de um PDF no formato B.

    Cada coleta gera um par serviço + destinação, que é unificado em um
    único registro.
    """
    paginas = obter_linhas(pdf_path)
    registros: list[dict] = []
    dados = registro_vazio()
    dados["arquivo_origem"] = arquivo_origem
    dados["formato"] = formato

    registros_linha: list[tuple[int, dict, dict]] = []

    for idx, pagina in enumerate(paginas, start=1):
        linhas = [" ".join(t for _, t in l) for l in pagina]
        for linha in linhas:
            limpa = _limpar(linha)
            if not limpa:
                continue
            _parse_cabecalho(limpa, dados)
            if limpa.startswith("Cliente:"):
                dados = registro_vazio()
                dados["arquivo_origem"] = arquivo_origem
                dados["formato"] = formato
                _parse_cabecalho(limpa, dados)
                continue
            if limpa.startswith("Total") or limpa.startswith("Tipo de Cobran"):
                continue
            comp = _parse_linha(limpa)
            if comp:
                registros_linha.append((idx, comp, dict(dados)))
                continue
            mm = RE_MTR_E.match(limpa)
            if mm and registros_linha:
                pag_ant, comp_ant, dados_ant = registros_linha[-1]
                comp_ant["mtr_e"] = mm.group(1)

    # Pareamento serviço + destinação
    i = 0
    n = len(registros_linha)
    while i < n:
        pag, comp, dados_atual = registros_linha[i]
        if comp["servico"] and comp["destinacao"]:
            reg = _montar_registro(dados_atual, comp, comp)
            reg["pagina_origem"] = pag
            registros.append(reg)
            i += 1
            continue
        if comp["servico"] and not comp["destinacao"]:
            if i + 1 < n and registros_linha[i + 1][1].get("destinacao"):
                pag2, comp2, _ = registros_linha[i + 1]
                if comp2["data"] == comp["data"]:
                    reg = _montar_registro(dados_atual, comp, comp2)
                    reg["pagina_origem"] = pag
                    registros.append(reg)
                    i += 2
                    continue
            reg = _montar_registro(dados_atual, comp, {})
            reg["pagina_origem"] = pag
            registros.append(reg)
            i += 1
            continue
        if comp["destinacao"] and not comp["servico"]:
            reg = _montar_registro(dados_atual, {}, comp)
            reg["pagina_origem"] = pag
            registros.append(reg)
            i += 1
            continue
        i += 1
    return registros


def _montar_registro(dados: dict, servico: dict | None, destinacao: dict | None) -> dict:
    reg = registro_vazio()
    reg.update({k: v for k, v in dados.items()})
    if servico:
        reg["numero_ticket"] = servico.get("ticket")
        reg["data_coleta"] = servico.get("data")
        reg["status"] = servico.get("status")
        if servico.get("servico"):
            reg["quantidade_servico"] = servico["servico"]["qtde"]
            reg["valor_unitario_servico"] = servico["servico"]["preco"]
            reg["valor_total_servico"] = servico["servico"]["valor"]
    if destinacao:
        if not reg["numero_ticket"]:
            reg["numero_ticket"] = destinacao.get("ticket")
        if not reg["data_coleta"]:
            reg["data_coleta"] = destinacao.get("data")
        if not reg["status"]:
            reg["status"] = destinacao.get("status")
        reg["mtr_sinir"] = destinacao.get("mtr_e")
        if destinacao.get("destinacao"):
            reg["quantidade"] = destinacao["destinacao"]["qtde"]
            reg["valor_unitario"] = destinacao["destinacao"]["preco"]
            reg["valor_total"] = destinacao["destinacao"]["valor"]
            reg["unidade_medida"] = UNIDADE_SUBTIPO.get(
                destinacao["destinacao"]["tipo"], "KG"
            )
    elif servico and servico.get("mtr_e"):
        reg["mtr_sinir"] = servico["mtr_e"]
    return reg
