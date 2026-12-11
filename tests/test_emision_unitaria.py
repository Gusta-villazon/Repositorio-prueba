import pytest

from facturacion import emitir
from facturacion.emision import Factura


def test_emitir_devuelve_factura_emitida_y_copia_de_la_venta():
    venta = {
        "id": "V-100",
        "total": 99.99,
        "items": [{"sku": "X1", "cantidad": 1, "precio": 99.99}],
    }

    factura = emitir(venta)

    assert isinstance(factura, Factura)
    assert factura.emitida is True
    assert factura.venta == venta
    assert factura.venta is not venta


def test_emitir_acepta_venta_vacia_como_caso_borde_valido():
    factura = emitir({})

    assert isinstance(factura, Factura)
    assert factura.emitida is True
    assert factura.venta == {}


def test_emitir_rechaza_none_con_valueerror():
    with pytest.raises(ValueError, match="La venta no puede ser None"):
        emitir(None)


def test_emitir_rechaza_tipo_invalido_con_typeerror():
    with pytest.raises(TypeError, match="La venta debe ser un diccionario"):
        emitir(["venta", 1])
