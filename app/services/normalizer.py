"""Funções de normalização de alto nível reutilizáveis."""
from __future__ import annotations

from ..services.cleaner import (
    converter_numero,
    padronizar_tipo_residuo,
    padronizar_unidade,
)


def normalizar_registro_para_base(reg: dict) -> dict:
    """Garante valores finais consistentes para a base consolidada."""
    reg = dict(reg)
    if isinstance(reg.get("quantidade"), str):
        reg["quantidade"] = converter_numero(reg["quantidade"])
    if reg.get("unidade_medida"):
        reg["unidade_medida"] = padronizar_unidade(reg["unidade_medida"])
    if reg.get("tipo_residuo"):
        reg["tipo_residuo"] = padronizar_tipo_residuo(reg["tipo_residuo"])
    return reg
