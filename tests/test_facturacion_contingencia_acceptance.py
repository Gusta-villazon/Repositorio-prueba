from facturacion.emision import Factura, emitir


class DobleServicioImpuestosQueFalla:
    def __call__(self, venta):
        raise RuntimeError("servicio de impuestos no disponible")


class DobleVerificacionRedSinConexion:
    def __call__(self):
        return False


class DobleVerificacionRedSinConexionYServicioImpuestosQueFalla:
    def __call__(self):
        return False


class DobleServicioImpuestosQueFallaSiempre:
    def __call__(self, venta):
        raise RuntimeError("fallo fiscal")



def test_C1_si_no_hay_red_emitir_devuelve_factura_en_modo_contingencia():
    venta = {
        "id": "V-001",
        "total": 125.50,
        "items": [
            {"sku": "A123", "cantidad": 2, "precio": 50.0},
            {"sku": "B456", "cantidad": 1, "precio": 25.5},
        ],
    }

    factura = emitir(venta, verificar_red=DobleVerificacionRedSinConexion())

    assert isinstance(factura, Factura)
    assert factura.venta == venta
    assert factura.modo_contingencia is True



def test_C2_si_falla_el_servicio_de_impuestos_emitir_devuelve_factura_en_modo_contingencia():
    venta = {
        "id": "V-002",
        "total": 80.00,
        "items": [{"sku": "C789", "cantidad": 1, "precio": 80.0}],
    }

    factura = emitir(venta, servicio_impuestos=DobleServicioImpuestosQueFalla())

    assert isinstance(factura, Factura)
    assert factura.venta == venta
    assert factura.modo_contingencia is True



def test_C3_si_fallan_red_y_servicio_de_impuestos_emitir_sigue_devolviendo_una_factura_utilizable():
    venta = {
        "id": "V-003",
        "total": 42.00,
        "items": [{"sku": "D012", "cantidad": 2, "precio": 21.0}],
    }

    factura = emitir(
        venta,
        verificar_red=DobleVerificacionRedSinConexion(),
        servicio_impuestos=DobleServicioImpuestosQueFallaSiempre(),
    )

    assert isinstance(factura, Factura)
    assert factura.venta == venta
    assert factura.modo_contingencia is True
