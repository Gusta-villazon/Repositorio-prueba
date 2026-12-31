import pytest

from facturacion import emitir_y_timbrar_factura


class TimbradorDoble:
    def __init__(self, resultado):
        self.resultado = resultado
        self.llamadas = []

    def timbrar(self, factura):
        self.llamadas.append(factura)
        return self.resultado


class TimbradorQueFalla:
    def __init__(self, error):
        self.error = error
        self.llamadas = []

    def timbrar(self, factura):
        self.llamadas.append(factura)
        raise self.error


def test_emitir_y_timbrar_factura_con_lineas_vacias_devuelve_el_resultado_del_timbrador():
    venta = {"id": "V-100", "lineas": []}
    factura_timbrada = {"estado": "timbrada", "folio": "F-100"}
    timbrador = TimbradorDoble(factura_timbrada)

    resultado = emitir_y_timbrar_factura(venta, timbrador=timbrador)

    assert resultado is factura_timbrada
    assert timbrador.llamadas == [{"venta_id": "V-100", "lineas": []}]


def test_emitir_y_timbrar_factura_no_comparte_la_lista_de_lineas_con_la_venta():
    venta = {"id": "V-200", "lineas": [{"sku": "SKU-9", "cantidad": 1}]}
    timbrador = TimbradorDoble({"estado": "timbrada"})

    emitir_y_timbrar_factura(venta, timbrador=timbrador)

    factura_enviada = timbrador.llamadas[0]
    venta["lineas"][0]["cantidad"] = 99

    assert factura_enviada["lineas"][0]["cantidad"] == 1


def test_emitir_y_timbrar_factura_propaga_la_excepcion_del_timbrador():
    venta = {"id": "V-300", "lineas": [{"sku": "SKU-1", "cantidad": 2}]}
    error = RuntimeError("timbrado no disponible")
    timbrador = TimbradorQueFalla(error)

    with pytest.raises(RuntimeError, match="timbrado no disponible"):
        emitir_y_timbrar_factura(venta, timbrador=timbrador)

    assert timbrador.llamadas == [{"venta_id": "V-300", "lineas": [{"sku": "SKU-1", "cantidad": 2}]}]


def test_emitir_y_timbrar_factura_sin_id_en_la_venta_levanta_keyerror():
    timbrador = TimbradorDoble({"estado": "timbrada"})

    with pytest.raises(KeyError):
        emitir_y_timbrar_factura({"lineas": []}, timbrador=timbrador)

    assert timbrador.llamadas == []
