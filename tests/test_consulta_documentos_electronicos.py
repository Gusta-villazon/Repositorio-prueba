from copy import deepcopy

import pytest

from documentos.electronicos import consultar


def test_C1_consultar_documento_autorizado_devuelve_una_copia_con_el_mismo_contenido():
    documento = {
        "id": "DOC-001",
        "tipo": "electrónico",
        "estado": "borrador",
        "contenido": "factura de prueba",
        "metadatos": {"folios": [1, 2, 3]},
    }
    documento_esperado = deepcopy(documento)

    resultado = consultar(documento, autorizado=True)

    assert resultado == documento_esperado
    assert resultado is not documento


def test_C2_consultar_documento_no_autorizado_lanza_permission_error():
    documento = {
        "id": "DOC-002",
        "tipo": "electrónico",
        "estado": "borrador",
        "contenido": "contenido sensible",
    }

    with pytest.raises(PermissionError):
        consultar(documento, autorizado=False)


def test_C3_consultar_documento_autorizado_no_modifica_el_diccionario_de_entrada():
    documento = {
        "id": "DOC-003",
        "tipo": "electrónico",
        "estado": "en_revision",
        "contenido": "texto original",
        "metadatos": {"folios": [10, 20]},
    }
    documento_antes = deepcopy(documento)

    consultar(documento, autorizado=True)

    assert documento == documento_antes
