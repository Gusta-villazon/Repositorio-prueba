import pytest

from facturacion import emitir_y_timbrar_factura
from facturacion.emision import emitir_y_timbrar_factura as emitir_y_timbrar_factura_modulo


def test_emitir_y_timbrar_factura_llama_al_generador_con_la_venta_y_pasa_su_salida_al_timbrador():
    venta = {
        "id": "V-7001",
        "total": 320.0,
        "cliente": "ACME S.A.",
    }
    llamadas = []

    factura_base = {
        "numero": "F-7001",
        "venta_origen": venta,
        "estado": "emitida",
        "subtotal": 320.0,
    }
    factura_timbrada = {
        "numero": "F-7001",
        "venta_origen": venta,
        "estado": "timbrada",
        "subtotal": 320.0,
        "uuid": "UUID-7001",
    }

    def generador_factura(venta_recibida):
        llamadas.append(("generador", venta_recibida))
        return factura_base

    def timbrador_factura(factura_recibida):
        llamadas.append(("timbrador", factura_recibida))
        return factura_timbrada

    resultado = emitir_y_timbrar_factura_modulo(
        venta,
        generador_factura=generador_factura,
        timbrador_factura=timbrador_factura,
    )

    assert llamadas == [
        ("generador", venta),
        ("timbrador", factura_base),
    ]
    assert resultado is factura_timbrada


def test_emitir_y_timbrar_factura_con_venta_vacia_sigue_delegando_al_generador_y_al_timbrador():
    venta = {}
    llamadas = []

    factura_base = {"venta_origen": venta, "estado": "emitida"}
    factura_timbrada = {"venta_origen": venta, "estado": "timbrada"}

    def generador_factura(venta_recibida):
        llamadas.append(venta_recibida)
        return factura_base

    def timbrador_factura(factura_recibida):
        assert factura_recibida is factura_base
        return factura_timbrada

    resultado = emitir_y_timbrar_factura_modulo(
        venta,
        generador_factura=generador_factura,
        timbrador_factura=timbrador_factura,
    )

    assert llamadas == [venta]
    assert resultado == factura_timbrada


def test_emitir_y_timbrar_factura_propagara_el_error_del_timbrador_sin_transformarlo():
    venta = {"id": "V-7002"}
    factura_base = {"venta_origen": venta, "estado": "emitida"}

    def generador_factura(venta_recibida):
        return factura_base

    def timbrador_factura(_factura_recibida):
        raise TimeoutError("timbrado demasiado lento")

    with pytest.raises(TimeoutError, match="timbrado demasiado lento"):
        emitir_y_timbrar_factura_modulo(
            venta,
            generador_factura=generador_factura,
            timbrador_factura=timbrador_factura,
        )


def test_emitir_y_timbrar_factura_se_exporta_desde_el_paquete_facturacion():
    assert emitir_y_timbrar_factura is emitir_y_timbrar_factura_modulo
