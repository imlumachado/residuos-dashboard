"""Testes de validação de registros."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.validator import detectar_duplicados, validar_registros


def _reg(quantidade=100.0, unidade="KG", data="2025-12-02", residuo="PAPEL E PAPELAO",
         destinacao="ESTRE AMBIENTAL", arquivo="x.pdf", ticket="1", mtr="2"):
    return {
        "arquivo_origem": arquivo, "pagina_origem": 1, "formato": "A",
        "data_coleta": data, "tipo_residuo": residuo, "quantidade": quantidade,
        "unidade_medida": unidade, "valor_total": 1.0, "destinacao": destinacao,
        "numero_ticket": ticket, "numero_mtr": mtr, "mtr_sinir": "123456789012",
    }


def test_registro_valido():
    res = validar_registros([_reg()])
    assert len(res.validos) == 1
    assert res.registros[0]["observacao"] is None


def test_data_invalida():
    res = validar_registros([_reg(data=None)])
    assert len(res.validos) == 0
    assert any("Data" in e["tipo"] for e in res.erros)


def test_quantidade_negativa():
    res = validar_registros([_reg(quantidade=-5.0)])
    assert len(res.validos) == 0
    assert any("Quantidade" in e["tipo"] for e in res.erros)


def test_tipo_residuo_desconhecido():
    res = validar_registros([_reg(residuo="ALGO ESTRANHO")])
    assert len(res.validos) == 0
    assert any("desconhecido" in e["tipo"].lower() for e in res.erros)


def test_unidade_desconhecida():
    res = validar_registros([_reg(unidade="XK")])
    assert len(res.validos) == 0
    assert any("Unidade" in e["tipo"] for e in res.erros)


def test_destinacao_ausente():
    res = validar_registros([_reg(destinacao=None)])
    assert len(res.validos) == 0
    assert any("Destinação" in e["tipo"] for e in res.erros)


def test_duplicados_detectados():
    registros = [_reg(), _reg(), _reg(ticket="999")]
    duplicados = detectar_duplicados(registros)
    assert len(duplicados) == 1
