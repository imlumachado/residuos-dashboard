"""Tratamento e padronização dos dados extraídos (Fase 5)."""
from __future__ import annotations

import re
import unicodedata
from datetime import datetime

from ..models import (
    CAMPOS_NUMERICOS,
    DESTINADORES,
    FATORES_PARA_KG,
    TIPOS_RESIDUO,
    UNIDADES,
    registro_vazio,
)

RE_NUMERO = re.compile(r"^-?\d{1,3}(?:\.\d{3})*,\d+$")
RE_NUMERO_PONTO = re.compile(r"^-?\d+(?:\.\d+)?$")


def normalizar_texto(valor: str | None) -> str | None:
    """Remove acentos, espaços extras e normaliza para maiúsculas."""
    if valor is None:
        return None
    v = " ".join(str(valor).upper().split())
    return unicodedata.normalize("NFKD", v)


def converter_numero(valor: str | None) -> float | None:
    """Converte '1.250,50', '1250.50', '1 250,50' para 1250.50."""
    if valor is None:
        return None
    v = str(valor).strip().replace(" ", "").replace("R$", "")
    if RE_NUMERO.match(v):  # pt-BR: 1.250,50
        v = v.replace(".", "").replace(",", ".")
        try:
            return float(v)
        except ValueError:
            return None
    if RE_NUMERO_PONTO.match(v):
        try:
            return float(v)
        except ValueError:
            return None
    # tentativa mais tolerante
    v2 = v.replace(".", "").replace(",", ".")
    try:
        return float(v2)
    except ValueError:
        return None


def converter_data(valor: str | None) -> str | None:
    """Converte datas para ISO (AAAA-MM-DD). Suporta dd/mm/aaaa e dd/mm/aa."""
    if valor is None:
        return None
    v = str(valor).strip()
    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(v, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def padronizar_unidade(valor: str | None) -> str | None:
    """Mapa alias de unidades para o padrão canônico."""
    if valor is None:
        return None
    v = normalizar_texto(valor) or ""
    for can, aliases in UNIDADES.items():
        for alias in aliases:
            if v == normalizar_texto(alias):
                return can
            if v.startswith(normalizar_texto(alias)):
                return can
    return v


def padronizar_tipo_residuo(valor: str | None) -> str | None:
    """Mapa aliases de tipos de resíduo para canônico."""
    if valor is None:
        return None
    v = normalizar_texto(valor) or ""
    for can, aliases in TIPOS_RESIDUO.items():
        for alias in aliases:
            a = normalizar_texto(alias)
            if a and (v == a or a in v or v in a):
                return can
    return v


def padronizar_destinador(valor: str | None) -> str | None:
    """Mapa aliases de empresas para o nome canônico."""
    if valor is None:
        return None
    v = normalizar_texto(valor) or ""
    for can, aliases in DESTINADORES.items():
        for alias in aliases:
            a = normalizar_texto(alias)
            if a and (v == a or a in v or v in a):
                return can
    return v


def converter_para_kg(quantidade: float | None, unidade: str | None) -> float | None:
    """Converte quantidade para quilogramas quando possível."""
    if quantidade is None or unidade is None:
        return None
    fator = FATORES_PARA_KG.get(unidade)
    if fator is None:
        return None
    return round(quantidade * fator, 4)


def limpar_registro(reg: dict) -> dict:
    """Aplica todas as padronizações a um registro bruto."""
    out = registro_vazio()
    for campo, valor in reg.items():
        if campo in CAMPOS_NUMERICOS:
            out[campo] = converter_numero(valor)
        elif campo in {"data_coleta", "periodo"}:
            out[campo] = converter_data(valor)
        else:
            out[campo] = valor
    out["tipo_residuo"] = padronizar_tipo_residuo(reg.get("tipo_residuo"))
    out["unidade_medida"] = padronizar_unidade(reg.get("unidade_medida"))
    out["destinacao"] = padronizar_destinador(reg.get("destinacao"))
    out["transportador"] = padronizar_destinador(reg.get("transportador"))
    if out.get("destinacao") is None and reg.get("transportador"):
        out["destinacao"] = padronizar_destinador(reg.get("transportador"))
    return out
