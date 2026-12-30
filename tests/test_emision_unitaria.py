import pytest

from facturacion import emitir
from facturacion.emision import Factura


class VentaMinima:
    def __init__(self, identificador="V-001", total=0.0):
        self.id = identificador
        self.total = total
        self.items = []


class TimbradorDoble:
    def __init__(self, respuesta=None, error=None):
        self.respuesta = respuesta or {
            "folio": "F-12345",
            "datos_fiscales": {"uuid": "UUID-999", "sello": "SELLO-ABC"},
            "pdf": b"pdf-legales",
            "xml": b"xml-legales",
        }
        self.error = error
        self.llamadas = []

    def timbrar(self, venta):
        self.llamadas.append(venta)
        if self.error is not None:
            raise self.error
        return self.respuesta


class AlmacenDoble:
    def __init__(self, error=None):
        self.error = error
        self.guardados = []

    def guardar(self, pdf, xml):
        self.guardados.append((pdf, xml))
        if self.error is not None:
            raise self.error


def test_emitir_con_venta_valida_devuelve_factura_emitida_y_timbrada():
    venta = VentaMinima(total=150.0)
    timbrador = TimbradorDoble()
    almacen = AlmacenDoble()

    factura = emitir(venta, timbrador=timbrador, almacen=almacen)

    assert isinstance(factura, Factura)
    assert factura.estado == "emitida/timbrada"
    assert factura.folio == "F-12345"
    assert factura.datos_fiscales == {"uuid": "UUID-999", "sello": "SELLO-ABC"}
    assert factura.pdf == b"pdf-legales"
    assert factura.xml == b"xml-legales"
    assert timbrador.llamadas == [venta]
    assert almacen.guardados == [(b"pdf-legales", b"xml-legales")]


def test_emitir_con_venta_minima_sin_items_sigue_timbrando_y_guardando():
    venta = VentaMinima(total=0.0)
    timbrador = TimbradorDoble()
    almacen = AlmacenDoble()

    factura = emitir(venta, timbrador=timbrador, almacen=almacen)

    assert factura.folio == "F-12345"
    assert timbrador.llamadas == [venta]
    assert almacen.guardados == [(factura.pdf, factura.xml)]


def test_emitir_delega_el_timbrado_y_usa_exactamente_la_respuesta_del_timbrador():
    venta = VentaMinima(identificador="V-XYZ", total=1.0)
    respuesta = {
        "folio": "F-777",
        "datos_fiscales": {"uuid": "UUID-777", "sello": "SELLO-777"},
        "pdf": b"pdf-777",
        "xml": b"xml-777",
    }
    timbrador = TimbradorDoble(respuesta=respuesta)
    almacen = AlmacenDoble()

    factura = emitir(venta, timbrador=timbrador, almacen=almacen)

    assert timbrador.llamadas == [venta]
    assert factura.folio == respuesta["folio"]
    assert factura.datos_fiscales == respuesta["datos_fiscales"]
    assert factura.pdf == respuesta["pdf"]
    assert factura.xml == respuesta["xml"]


def test_emitir_si_el_timbrador_falla_propaga_la_excepcion_y_no_guarda_nada():
    venta = VentaMinima()
    timbrador = TimbradorDoble(error=RuntimeError("timbrado no disponible"))
    almacen = AlmacenDoble()

    with pytest.raises(RuntimeError, match="timbrado no disponible"):
        emitir(venta, timbrador=timbrador, almacen=almacen)

    assert timbrador.llamadas == [venta]
    assert almacen.guardados == []


def test_emitir_si_el_almacen_falla_propaga_la_excepcion_despues_de_timbrar():
    venta = VentaMinima()
    timbrador = TimbradorDoble()
    almacen = AlmacenDoble(error=IOError("no se pudo guardar"))

    with pytest.raises(IOError, match="no se pudo guardar"):
        emitir(venta, timbrador=timbrador, almacen=almacen)

    assert timbrador.llamadas == [venta]
    assert almacen.guardados == [(b"pdf-legales", b"xml-legales")]


def test_emitir_si_faltan_campos_en_la_respuesta_del_timbrador_levanta_keyerror():
    venta = VentaMinima()
    timbrador = TimbradorDoble(respuesta={"folio": "F-1", "pdf": b"pdf", "xml": b"xml"})
    almacen = AlmacenDoble()

    with pytest.raises(KeyError):
        emitir(venta, timbrador=timbrador, almacen=almacen)

    assert timbrador.llamadas == [venta]
    assert almacen.guardados == []
