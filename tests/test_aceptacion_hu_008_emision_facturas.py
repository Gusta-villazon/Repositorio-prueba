from facturacion.emision import emitir_factura


def test_C1_emitir_factura_devuelve_factura_emitida_con_referencia_a_la_venta_de_origen():
    venta = {
        "id": "V-3001",
        "total": 199.99,
        "cliente": "ACME S.A.",
    }

    def generador_factura(venta_recibida):
        return {
            "numero": "F-9001",
            "venta_origen": venta_recibida,
            "subtotal": 199.99,
        }

    factura_emitida = emitir_factura(
        venta,
        generador_factura=generador_factura,
    )

    assert factura_emitida["venta_origen"] is venta
    assert factura_emitida["estado"] == "emitida"
    assert factura_emitida["numero"] == "F-9001"
    assert factura_emitida["subtotal"] == 199.99


def test_C2_emitir_factura_inyecta_la_venta_en_el_colaborador_y_devuelve_su_factura_base_marcada_como_emitida():
    venta = {
        "id": "V-3002",
        "total": 80.0,
        "cliente": "Beta S.L.",
    }
    llamadas = []

    def generador_factura(venta_recibida):
        llamadas.append(venta_recibida)
        return {
            "numero": "F-9002",
            "venta_origen": venta_recibida,
            "lineas": [
                {"concepto": "Servicio", "importe": 80.0},
            ],
        }

    factura_emitida = emitir_factura(
        venta,
        generador_factura=generador_factura,
    )

    assert llamadas == [venta]
    assert factura_emitida == {
        "numero": "F-9002",
        "venta_origen": venta,
        "lineas": [
            {"concepto": "Servicio", "importe": 80.0},
        ],
        "estado": "emitida",
    }
