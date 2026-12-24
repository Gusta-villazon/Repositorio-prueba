import pytest

from facturacion.emision import emitir


def test_emitir_con_dict_vacio_agrega_estado_emitida():
    resultado = emitir({})

    assert resultado == {"estado": "emitida"}


def test_emitir_no_modifica_la_solicitud_original():
    solicitud = {
        "numero": "F-001",
        "cliente": {"nombre": "ACME S.A."},
        "lineas": [{"descripcion": "Servicio", "cantidad": 1}],
    }

    resultado = emitir(solicitud)
    resultado["cliente"]["nombre"] = "Otra empresa"
    resultado["lineas"][0]["cantidad"] = 99

    assert solicitud["cliente"]["nombre"] == "ACME S.A."
    assert solicitud["lineas"][0]["cantidad"] == 1


def test_emitir_rechaza_entrada_que_no_es_diccionario():
    with pytest.raises(TypeError, match="solicitud debe ser un diccionario"):
        emitir(["no", "es", "un", "diccionario"])
