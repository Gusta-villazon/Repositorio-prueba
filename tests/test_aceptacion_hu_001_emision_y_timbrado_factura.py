import pytest

from facturacion.emision import emitir_y_timbrar_factura


def test_C1_emitir_y_timbrar_factura_entrega_la_venta_al_generador_y_la_factura_base_al_timbrador_exactamente_una_vez():
    venta = {
        "id": "V-5001",
        "total": 150.0,
        "cliente": "ACME S.A.",
    }
    llamadas = []

    factura_base = {
        "numero": "F-8001",
        "venta_origen": venta,
        "subtotal": 150.0,
        "estado": "emitida",
    }

    factura_timbrada = {
        "numero": "F-8001",
        "venta_origen": venta,
        "subtotal": 150.0,
        "estado": "timbrada",
        "sello": "ABC123",
    }

    def generador_factura(venta_recibida):
        llamadas.append(("generador_factura", venta_recibida))
        return factura_base

    def timbrador_factura(factura_recibida):
        llamadas.append(("timbrador_factura", factura_recibida))
        return factura_timbrada

    resultado = emitir_y_timbrar_factura(
        venta,
        generador_factura=generador_factura,
        timbrador_factura=timbrador_factura,
    )

    assert llamadas == [
        ("generador_factura", venta),
        ("timbrador_factura", factura_base),
    ]
    assert resultado == factura_timbrada


def test_C2_emitir_y_timbrar_factura_devuelve_exactamente_la_factura_timbrada_con_venta_de_origen_y_estado_timbrada():
    venta = {
        "id": "V-5002",
        "total": 275.5,
        "cliente": "Beta S.L.",
    }

    factura_base = {
        "numero": "F-8002",
        "venta_origen": venta,
        "subtotal": 275.5,
        "estado": "emitida",
    }

    factura_timbrada = {
        "numero": "F-8002",
        "venta_origen": venta,
        "subtotal": 275.5,
        "estado": "timbrada",
        "uuid": "UUID-1234",
    }

    def generador_factura(venta_recibida):
        return factura_base

    def timbrador_factura(factura_recibida):
        return factura_timbrada

    resultado = emitir_y_timbrar_factura(
        venta,
        generador_factura=generador_factura,
        timbrador_factura=timbrador_factura,
    )

    assert resultado is factura_timbrada
    assert resultado["venta_origen"] is venta
    assert resultado["estado"] == "timbrada"
    assert resultado["numero"] == "F-8002"
    assert resultado["uuid"] == "UUID-1234"


def test_C3_emitir_y_timbrar_factura_propagara_el_error_del_generador_o_del_timbrador_sin_ocultarlo():
    venta = {"id": "V-5003"}

    def generador_factura_que_falla(_venta_recibida):
        raise RuntimeError("no se pudo generar la factura")

    def timbrador_factura(_factura_recibida):
        raise AssertionError("no deberia llamarse")

    with pytest.raises(RuntimeError, match="no se pudo generar la factura"):
        emitir_y_timbrar_factura(
            venta,
            generador_factura=generador_factura_que_falla,
            timbrador_factura=timbrador_factura,
        )

    factura_base = {"numero": "F-8003", "venta_origen": venta, "estado": "emitida"}

    def generador_factura(venta_recibida):
        return factura_base

    def timbrador_factura_que_falla(_factura_recibida):
        raise ValueError("fallo al timbrar")

    with pytest.raises(ValueError, match="fallo al timbrar"):
        emitir_y_timbrar_factura(
            venta,
            generador_factura=generador_factura,
            timbrador_factura=timbrador_factura_que_falla,
        )
