"""Testes das funções de limpeza e padronização."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.cleaner import (
    converter_data,
    converter_numero,
    padronizar_destinador,
    padronizar_tipo_residuo,
    padronizar_unidade,
)


def test_converter_numero_br():
    assert converter_numero("1.250,50") == 1250.50
    assert converter_numero("1250.50") == 1250.50
    assert converter_numero("1 250,50") == 1250.50
    assert converter_numero("50,46") == 50.46
    assert converter_numero("R$200,00") == 200.00
    assert converter_numero("1") == 1.0
    assert converter_numero("0,00000") == 0.0
    assert converter_numero("abc") is None


def test_converter_data():
    assert converter_data("02/12/2025") == "2025-12-02"
    assert converter_data("02/07/25") == "2025-07-02"
    assert converter_data("31/01/2026") == "2026-01-31"
    assert converter_data("inválido") is None


def test_padronizar_unidade():
    assert padronizar_unidade("KG") == "KG"
    assert padronizar_unidade("kg") == "KG"
    assert padronizar_unidade("T") == "T"
    assert padronizar_unidade("EQ") == "EQ"
    assert padronizar_unidade("Tonelada") == "T"


def test_padronizar_tipo_residuo():
    assert padronizar_tipo_residuo("ORGANICOS E REJEITOS") == "ORGANICOS E REJEITOS"
    assert padronizar_tipo_residuo("PAPEL/PAPELAO") == "PAPEL E PAPELAO"
    assert padronizar_tipo_residuo("papelão") == "PAPEL E PAPELAO"
    assert padronizar_tipo_residuo("PLASTICO MISTO") == "PLASTICO MISTO"
    assert padronizar_tipo_residuo("SUCATA ELETRONICA") == "SUCATA ELETRONICA"
    assert padronizar_tipo_residuo("INEXISTENTE") == "INEXISTENTE"


def test_padronizar_destinador():
    assert padronizar_destinador("ESTRE AMBIENTAL S.A") == "ESTRE AMBIENTAL"
    assert padronizar_destinador("ESTRE") == "ESTRE AMBIENTAL"
    assert padronizar_destinador("ARES DO PARANA - COLETA DE RESIDUOS LTDA") == "ARES DO PARANA"
