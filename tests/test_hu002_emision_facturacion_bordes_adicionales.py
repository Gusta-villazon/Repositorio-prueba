from facturacion.emision import emitir_y_timbrar_factura


class GeneradorPDFDoble:
    def __init__(self):
        self.llamadas = []

    def generar(self, factura):
        self.llamadas.append(factura)
        return b"PDF-VISUAL"


class GeneradorXMLDoble:
    def __init__(self):
        self.llamadas = []

    def firmar(self, factura):
        self.llamadas.append(factura)
        return b"XML-FIRMADO"


class AlmacenBlobDoble:
    def __init__(self):
        self.llamadas = []

    def guardar(self, nombre, contenido):
        self.llamadas.append((nombre, contenido))


class CorreoDoble:
    def __init__(self):
        self.llamadas = []

    def enviar(self, destinatario, asunto, cuerpo, adjuntos=None):
        self.llamadas.append(
            {
                "destinatario": destinatario,
                "asunto": asunto,
                "cuerpo": cuerpo,
                "adjuntos": adjuntos,
            }
        )


class TimbradorDoble:
    def __init__(self):
        self.llamadas = []

    def timbrar(self, factura):
        self.llamadas.append(factura)
        return {"estado": "timbrada", "venta_id": factura["venta_id"]}


def test_emitir_y_timbrar_factura_no_envia_correo_si_no_hay_correo_cliente():
    venta = {
        "id": "V-010",
        "lineas": [{"sku": "SKU-1", "cantidad": 1, "precio_unitario": 1000}],
    }
    generador_pdf = GeneradorPDFDoble()
    generador_xml = GeneradorXMLDoble()
    almacen_blob = AlmacenBlobDoble()
    correo = CorreoDoble()
    timbrador = TimbradorDoble()

    resultado = emitir_y_timbrar_factura(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        almacen_blob=almacen_blob,
        correo=correo,
        timbrador=timbrador,
    )

    assert resultado == {"estado": "timbrada", "venta_id": "V-010"}
    assert generador_pdf.llamadas == [{"venta_id": "V-010", "lineas": venta["lineas"]}]
    assert generador_xml.llamadas == [{"venta_id": "V-010", "lineas": venta["lineas"]}]
    assert almacen_blob.llamadas == [("V-010.pdf", b"PDF-VISUAL"), ("V-010.xml", b"XML-FIRMADO")]
    assert correo.llamadas == []
    assert timbrador.llamadas == [{"venta_id": "V-010", "lineas": venta["lineas"]}]


def test_emitir_y_timbrar_factura_convierte_el_id_numérico_en_nombre_de_archivo_y_asunto():
    venta = {
        "id": 12345,
        "correo_cliente": "cliente@ejemplo.com",
        "lineas": [{"sku": "SKU-2", "cantidad": 2, "precio_unitario": 2500}],
    }
    generador_pdf = GeneradorPDFDoble()
    generador_xml = GeneradorXMLDoble()
    almacen_blob = AlmacenBlobDoble()
    correo = CorreoDoble()
    timbrador = TimbradorDoble()

    resultado = emitir_y_timbrar_factura(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        almacen_blob=almacen_blob,
        correo=correo,
        timbrador=timbrador,
    )

    assert resultado == {"estado": "timbrada", "venta_id": 12345}
    assert almacen_blob.llamadas == [("12345.pdf", b"PDF-VISUAL"), ("12345.xml", b"XML-FIRMADO")]
    assert correo.llamadas == [
        {
            "destinatario": "cliente@ejemplo.com",
            "asunto": "Factura de tu compra 12345",
            "cuerpo": "Adjuntamos el PDF visual y el XML firmado de tu compra.",
            "adjuntos": [
                {"nombre": "12345.pdf", "contenido": b"PDF-VISUAL"},
                {"nombre": "12345.xml", "contenido": b"XML-FIRMADO"},
            ],
        }
    ]
