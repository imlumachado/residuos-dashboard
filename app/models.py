"""Configuração do modelo de dados e padronizações (Fase 2)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

CAMPOS = [
    "id_registro",
    "arquivo_origem",
    "pagina_origem",
    "formato",
    "periodo",
    "data_coleta",
    "cliente",
    "cnpj",
    "contrato",
    "id_fechamento",
    "endereco",
    "codigo_item",
    "descricao_item",
    "tipo_residuo",
    "quantidade",
    "unidade_medida",
    "valor_unitario",
    "valor_total",
    "quantidade_servico",
    "valor_unitario_servico",
    "valor_total_servico",
    "transportador",
    "destinacao",
    "numero_ticket",
    "numero_mtr",
    "mtr_sinir",
    "status",
    "observacao",
    "data_processamento",
]

CAMPOS_NUMERICOS = {
    "quantidade",
    "valor_unitario",
    "valor_total",
    "quantidade_servico",
    "valor_unitario_servico",
    "valor_total_servico",
}
CAMPOS_DATA = {"periodo", "data_coleta"}

TIPOS_RESIDUO = {
    "ORGANICOS E REJEITOS": [
        "ORGANICOS E REJEITOS",
        "ORGANICOS",
        "ORGANICOS E REJEITOS",
        "ORGANICOS E RESIDUOS",
        "ORGÂNICOS E REJEITOS",
        "ORGANICOS/REJEITOS",
    ],
    "PAPEL E PAPELAO": [
        "PAPEL/PAPELAO",
        "PAPEL E PAPELÃO",
        "PAPEL E PAPELAO",
        "PAPEL",
        "PAPELAO",
        "PAPELÃO",
    ],
    "PLASTICO MISTO": ["PLASTICO MISTO", "PLÁSTICO MISTO", "PLASTICO", "PLÁSTICO"],
    "SUCATA ELETRONICA": [
        "SUCATA ELETRONICA",
        "SUCATA ELETRÔNICA",
        "SUCATA ELETRONICOS",
        "ELETRONICOS",
        "E-WASTE",
    ],
    "REJEITOS": ["REJEITOS", "REJEITO"],
    "VIDRO": ["VIDRO", "VIDROS"],
    "METAL": ["METAL", "METAIS", "SUCATA METALICA"],
    "MADEIRA": ["MADEIRA", "MADEIRAS"],
}

UNIDADES = {
    "KG": ["KG", "KG.", "KILOGRAMA", "KILOGRAMAS", "KG "],
    "T": ["T", "TON", "TONELADA", "TONELADAS", "TON.",
          "TONELADAS "],
    "EQ": ["EQ", "EQUIP", "EQUIPAMENTO", "EQUIPAMENTOS", "UN", "M3", "M²"],
}

DESTINADORES = {
    "ARS COLETA DE RESIDUOS": ["ARS COLETA DE RESIDUOS LTDA", "ARS COLETA DE RESIDUOS", "ARS"],
    "ARES DO PARANA": ["ARES DO PARANA - COLETA DE RESIDUOS LTDA", "ARES DO PARANA"],
    "ESTRE AMBIENTAL": ["ESTRE AMBIENTAL S.A", "ESTRE AMBIENTAL", "ESTRE"],
    "TCI AMBIENTAL": ["TCI AMBIENTAL - TCI SISTEMAS INTEGRADOS LTDA.", "TCI AMBIENTAL", "TCI"],
}

FATORES_PARA_KG = {"KG": 1.0, "T": 1000.0, "EQ": 1.0}

PADRÃO = {c: None for c in CAMPOS}


@dataclass
class Registro:
    """Um registro de coleta."""

    dados: dict

    def __post_init__(self) -> None:
        for c in CAMPOS:
            self.dados.setdefault(c, None)

    def as_dict(self) -> dict:
        d = dict(self.dados)
        d["data_processamento"] = d.get("data_processamento") or datetime.now().isoformat(
            sep=" ", timespec="seconds"
        )
        return d


def registro_vazio() -> dict:
    return dict(PADRÃO)
