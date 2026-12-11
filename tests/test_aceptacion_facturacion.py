from facturacion.emision import emitir


def test_C1_al_procesar_una_venta_valida_devuelve_una_factura_emitida():
    venta = {
        "id": "V-001",
        "total": 125.50,
        "items": [
            {"sku": "A123", "cantidad": 2, "precio": 50.0},
            {"sku": "B456", "cantidad": 1, "precio": 25.5},
        ],
    }

    factura = emitir(venta)

    assert factura is not None
    assert factura != venta
    assert getattr(factura, "emitida", False) is True
