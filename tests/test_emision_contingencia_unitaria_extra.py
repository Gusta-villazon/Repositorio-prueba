import pytest

from facturacion.emision import Factura, emitir


class VerificadorRedOK:
    def __call__(self):
        return True


class VerificadorRedQueFalla:
    def __call__(self):
        raise RuntimeError("sin red")


class ServicioImpuestosExitoso:
    def __init__(self):
        self.llamadas = []

    def __call__(self, venta):
        self.llamadas.append(dict(venta))
        return {"estado": "ok"}


class ServicioImpuestosQueFalla:
    def __call__(self, venta):
        raise RuntimeError("fallo del servicio")


def test_emitir_en_modo_normal_cuando_hay_red_y_el_servicio_de_impuestos_responde():
    venta = {"id": "V-200", "total": 10.0}
    servicio = ServicioImpuestosExitoso()

    factura = emitir(
        venta,
        verificar_red=VerificadorRedOK(),
        servicio_impuestos=servicio,
    )

    assert isinstance(factura, Factura)
    assert factura.emitida is True
    assert factura.modo_contingencia is False
    assert factura.venta == venta
    assert servicio.llamadas == [venta]


def test_emitir_marca_contingencia_cuando_la_verificacion_de_red_lanza_excepcion():
    venta = {"id": "V-201", "total": 15.0}
    servicio = ServicioImpuestosExitoso()

    factura = emitir(
        venta,
        verificar_red=VerificadorRedQueFalla(),
        servicio_impuestos=servicio,
    )

    assert isinstance(factura, Factura)
    assert factura.modo_contingencia is True
    assert factura.emitida is True
    assert factura.venta == venta
    assert servicio.llamadas == []


def test_emitir_marca_contingencia_cuando_el_servicio_de_impuestos_lanza_excepcion():
    venta = {"id": "V-202", "total": 20.0}

    factura = emitir(
        venta,
        verificar_red=VerificadorRedOK(),
        servicio_impuestos=ServicioImpuestosQueFalla(),
    )

    assert isinstance(factura, Factura)
    assert factura.emitida is True
    assert factura.modo_contingencia is True
    assert factura.venta == venta


def test_emitir_sin_colaboradores_mantiene_emision_normal():
    venta = {"id": "V-203", "total": 21.0}

    factura = emitir(venta)

    assert isinstance(factura, Factura)
    assert factura.emitida is True
    assert factura.modo_contingencia is False
    assert factura.venta == venta


def test_emitir_sigue_lanzando_valueerror_cuando_venta_es_none():
    with pytest.raises(ValueError, match="La venta no puede ser None"):
        emitir(None, verificar_red=VerificadorRedOK())
