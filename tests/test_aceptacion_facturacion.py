from facturacion.emision import emitir_y_timbrar_factura


class TimbradorDoble:
    def __init__(self, resultado_timbrado):
        self.resultado_timbrado = resultado_timbrado
        self.llamadas = []

    def timbrar(self, factura):
        self.llamadas.append(factura)
        return self.resultado_timbrado


def test_C1_emite_factura_y_llama_una_sola_vez_al_timbrador_inyectado():
    venta = {
        "id": "V-001",
        "lineas": [
            {"sku": "SKU-1", "cantidad": 2, "precio_unitario": 15000},
            {"sku": "SKU-2", "cantidad": 1, "precio_unitario": 5000},
        ],
    }
    factura_timbrada = {"estado": "timbrada", "folio": "F-999"}
    timbrador = TimbradorDoble(resultado_timbrado=factura_timbrada)

    resultado = emitir_y_timbrar_factura(venta, timbrador=timbrador)

    assert resultado is factura_timbrada
    assert len(timbrador.llamadas) == 1
    factura_construida = timbrador.llamadas[0]
    assert factura_construida is not venta
    assert factura_construida["venta_id"] == "V-001"
    assert factura_construida["lineas"] == venta["lineas"]
