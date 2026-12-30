from facturacion.emision import emitir


class VentaValida:
    def __init__(self):
        self.id = "V-001"
        self.total = 150.0
        self.items = [{"sku": "ABC", "cantidad": 1, "precio": 150.0}]


class TimbradorDoble:
    def __init__(self):
        self.llamadas = []

    def timbrar(self, venta):
        self.llamadas.append(venta)
        return {
            "estado": "timbrada",
            "folio": "F-12345",
            "datos_fiscales": {
                "uuid": "UUID-999",
                "sello": "SELLO-ABC",
            },
            "pdf": b"pdf-legales",
            "xml": b"xml-legales",
        }


class AlmacenDoble:
    def __init__(self):
        self.guardados = []

    def guardar(self, pdf, xml):
        self.guardados.append((pdf, xml))


def test_C1_emitir_devuelve_factura_emitida_y_timbrada_con_folio():
    venta = VentaValida()
    timbrador = TimbradorDoble()
    almacen = AlmacenDoble()

    factura = emitir(venta, timbrador=timbrador, almacen=almacen)

    assert factura.estado == "emitida/timbrada"
    assert factura.folio == "F-12345"


def test_C2_emitir_delega_el_timbrado_y_propaga_los_datos_fiscales():
    venta = VentaValida()
    timbrador = TimbradorDoble()
    almacen = AlmacenDoble()

    factura = emitir(venta, timbrador=timbrador, almacen=almacen)

    assert timbrador.llamadas == [venta]
    assert factura.datos_fiscales == {
        "uuid": "UUID-999",
        "sello": "SELLO-ABC",
    }


def test_C3_emitir_solicita_al_almacen_guardar_pdf_y_xml_legales():
    venta = VentaValida()
    timbrador = TimbradorDoble()
    almacen = AlmacenDoble()

    factura = emitir(venta, timbrador=timbrador, almacen=almacen)

    assert almacen.guardados == [(factura.pdf, factura.xml)]
