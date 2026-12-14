import pytest

from facturacion import emitir_factura


def test_emitir_factura_sin_generador_crea_factura_base_con_venta_origen_y_estado_emitida():
    venta = {
        "id": "V-4001",
        "total": 250.0,
        "cliente": "ACME S.A.",
    }

    factura = emitir_factura(venta)

    assert factura == {
        "venta_origen": venta,
        "estado": "emitida",
    }
    assert factura["venta_origen"] is venta


def test_emitir_factura_con_generador_preserva_campos_base_y_sobrescribe_estado_y_venta_origen():
    venta = {
        "id": "V-4002",
        "total": 80.0,
        "cliente": "Beta S.L.",
    }
    llamadas = []

    def generador_factura(venta_recibida):
        llamadas.append(venta_recibida)
        return {
            "numero": "F-1000",
            "venta_origen": {"id": "otra-venta"},
            "subtotal": 80.0,
            "estado": "borrador",
        }

    factura = emitir_factura(venta, generador_factura=generador_factura)

    assert llamadas == [venta]
    assert factura == {
        "numero": "F-1000",
        "venta_origen": venta,
        "subtotal": 80.0,
        "estado": "emitida",
    }


def test_emitir_factura_con_generador_que_devuelve_factura_vacia_mantiene_la_venta_y_marca_emitida():
    venta = {"id": "V-4003"}

    def generador_factura(_venta_recibida):
        return {}

    factura = emitir_factura(venta, generador_factura=generador_factura)

    assert factura == {
        "venta_origen": venta,
        "estado": "emitida",
    }


def test_emitir_factura_propagara_el_error_del_generador_de_factura():
    venta = {"id": "V-4004"}

    def generador_factura(_venta_recibida):
        raise RuntimeError("no se pudo construir la factura")

    with pytest.raises(RuntimeError, match="no se pudo construir la factura"):
        emitir_factura(venta, generador_factura=generador_factura)
