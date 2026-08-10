"""Validação dos registros extraídos (Fase 6)."""
from __future__ import annotations

from dataclasses import dataclass, field

from ..models import FATORES_PARA_KG, TIPOS_RESIDUO, UNIDADES


@dataclass
class ResultadoValidacao:
    registros: list[dict] = field(default_factory=list)
    erros: list[dict] = field(default_factory=list)
    avisos: list[dict] = field(default_factory=list)

    @property
    def validos(self) -> list[dict]:
        return [r for r in self.registros if not r["observacao"]]


def _validar_data(reg: dict, erros: list[dict]) -> bool:
    if not reg.get("data_coleta"):
        erros.append({"arquivo": reg["arquivo_origem"], "tipo": "Data inválida",
                      "mensagem": "Data de coleta ausente ou inválida", "registro": reg})
        return False
    return True


def _validar_quantidade(reg: dict, erros: list[dict]) -> bool:
    q = reg.get("quantidade")
    if q is None or (isinstance(q, float) and q < 0):
        erros.append({"arquivo": reg["arquivo_origem"], "tipo": "Quantidade inválida",
                      "mensagem": f"Quantidade ausente ou negativa: {q}", "registro": reg})
        return False
    if isinstance(q, float) and q == 0:
        return False
    return True


def _unidade_valida(u) -> bool:
    if u is None:
        return False
    uu = str(u).upper()
    if uu in FATORES_PARA_KG:
        return True
    for aliases in UNIDADES.values():
        if uu in {a.upper() for a in aliases}:
            return True
    return False


def _validar_unidade(reg: dict, erros: list[dict]) -> bool:
    u = reg.get("unidade_medida")
    if not _unidade_valida(u):
        erros.append({"arquivo": reg["arquivo_origem"], "tipo": "Unidade desconhecida",
                      "mensagem": f"Unidade de medida não reconhecida: {u}", "registro": reg})
        return False
    return True


def _validar_residuo(reg: dict, erros: list[dict]) -> bool:
    t = reg.get("tipo_residuo")
    if not t:
        erros.append({"arquivo": reg["arquivo_origem"], "tipo": "Tipo de resíduo ausente",
                      "mensagem": "Tipo de resíduo não preenchido", "registro": reg})
        return False
    if str(t).upper() not in TIPOS_RESIDUO:
        erros.append({"arquivo": reg["arquivo_origem"], "tipo": "Tipo de resíduo desconhecido",
                      "mensagem": f"Tipo de resíduo fora do catálogo: {t}", "registro": reg})
        return False
    return True


def _validar_destinacao(reg: dict, erros: list[dict]) -> bool:
    if not reg.get("destinacao"):
        erros.append({"arquivo": reg["arquivo_origem"], "tipo": "Destinação ausente",
                      "mensagem": "Destinação não preenchida", "registro": reg})
        return False
    return True


def validar_registros(registros: list[dict]) -> ResultadoValidacao:
    """Valida cada registro e anexa observações."""
    resultado = ResultadoValidacao()
    for reg in registros:
        erros_locais: list[str] = []
        problemas = []

        for fn, tipo in [
            (_validar_data, "data"),
            (_validar_quantidade, "quantidade"),
            (_validar_unidade, "unidade"),
            (_validar_residuo, "residuo"),
            (_validar_destinacao, "destinacao"),
        ]:
            if not fn(reg, problemas):
                erros_locais.append(tipo)

        if problemas:
            reg["observacao"] = "; ".join(p["tipo"] for p in problemas)
            resultado.erros.extend(problemas)
        else:
            reg["observacao"] = None
        resultado.registros.append(reg)
    return resultado


def detectar_duplicados(registros: list[dict]) -> list[dict]:
    """Identifica registros duplicados pela chave composta."""
    vistos: dict[tuple, int] = {}
    duplicados = []
    for reg in registros:
        chave = (reg.get("arquivo_origem"), reg.get("numero_ticket"),
                 reg.get("numero_mtr"), reg.get("data_coleta"))
        if chave in vistos:
            duplicados.append(reg)
        else:
            vistos[chave] = 1
    return duplicados
