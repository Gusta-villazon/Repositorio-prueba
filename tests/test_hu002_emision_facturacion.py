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


class GeneradorQueFalla:
    def __init__(self, error):
        self.error = error
        self.llamadas = []

    def generar(self, factura):
        self.llamadas.append(factura)
        raise self.error


class GeneradorXMLQueFalla:
    def __init__(self, error):
        self.error = error
        self.llamadas = []

    def firmar(self, factura):
        self.llamadas.append(factura)
        raise self.error


class AlmacenQueFalla:
    def __init__(self, error):
        self.error = error
        self.llamadas = []

    def guardar(self, nombre, contenido):
        self.llamadas.append((nombre, contenido))
        raise self.error


class CorreoQueFalla:
    def __init__(self, error):
        self.error = error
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
        raise self.error


class TimbradorQueFalla:
    def __init__(self, error):
        self.error = error
        self.llamadas = []

    def timbrar(self, factura):
        self.llamadas.append(factura)
        raise self.error


def test_C1_genera_pdf_y_xml_una_sola_vez_con_la_factura_construida():
    venta = {
        "id": "V-001",
        "correo_cliente": "cliente@ejemplo.com",
        "lineas": [
            {"sku": "SKU-1", "cantidad": 2, "precio_unitario": 15000},
            {"sku": "SKU-2", "cantidad": 1, "precio_unitario": 5000},
        ],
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

    assert resultado == {"estado": "timbrada", "venta_id": "V-001"}
    assert generador_pdf.llamadas == [
        {"venta_id": "V-001", "correo_cliente": "cliente@ejemplo.com", "lineas": venta["lineas"]}
    ]
    assert generador_xml.llamadas == [
        {"venta_id": "V-001", "correo_cliente": "cliente@ejemplo.com", "lineas": venta["lineas"]}
    ]
    assert venta["lineas"][0]["cantidad"] == 2


def test_C2_guarda_pdf_y_xml_en_blob_storage_con_nombres_derivados_de_la_venta():
    venta = {
        "id": "V-002",
        "correo_cliente": "cliente2@ejemplo.com",
        "lineas": [{"sku": "SKU-9", "cantidad": 1, "precio_unitario": 30000}],
    }
    generador_pdf = GeneradorPDFDoble()
    generador_xml = GeneradorXMLDoble()
    almacen_blob = AlmacenBlobDoble()
    correo = CorreoDoble()
    timbrador = TimbradorDoble()

    emitir_y_timbrar_factura(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        almacen_blob=almacen_blob,
        correo=correo,
        timbrador=timbrador,
    )

    assert almacen_blob.llamadas == [
        ("V-002.pdf", b"PDF-VISUAL"),
        ("V-002.xml", b"XML-FIRMADO"),
    ]


def test_C3_envia_correo_al_cliente_con_ambos_adjuntos_sin_intervencion_humana():
    venta = {
        "id": "V-003",
        "correo_cliente": "cliente3@ejemplo.com",
        "lineas": [{"sku": "SKU-7", "cantidad": 3, "precio_unitario": 1000}],
    }
    generador_pdf = GeneradorPDFDoble()
    generador_xml = GeneradorXMLDoble()
    almacen_blob = AlmacenBlobDoble()
    correo = CorreoDoble()
    timbrador = TimbradorDoble()

    emitir_y_timbrar_factura(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        almacen_blob=almacen_blob,
        correo=correo,
        timbrador=timbrador,
    )

    assert correo.llamadas == [
        {
            "destinatario": "cliente3@ejemplo.com",
            "asunto": "Factura de tu compra V-003",
            "cuerpo": "Adjuntamos el PDF visual y el XML firmado de tu compra.",
            "adjuntos": [
                {"nombre": "V-003.pdf", "contenido": b"PDF-VISUAL"},
                {"nombre": "V-003.xml", "contenido": b"XML-FIRMADO"},
            ],
        }
    ]


def test_C4_si_falla_un_colaborador_se_propaga_el_error_y_no_continua_el_proceso():
    venta = {
        "id": "V-004",
        "correo_cliente": "cliente4@ejemplo.com",
        "lineas": [{"sku": "SKU-8", "cantidad": 1, "precio_unitario": 2000}],
    }
    error = RuntimeError("pdf no disponible")
    generador_pdf = GeneradorQueFalla(error)
    generador_xml = GeneradorXMLDoble()
    almacen_blob = AlmacenBlobDoble()
    correo = CorreoDoble()
    timbrador = TimbradorDoble()

    try:
        emitir_y_timbrar_factura(
            venta,
            generador_pdf=generador_pdf,
            generador_xml=generador_xml,
            almacen_blob=almacen_blob,
            correo=correo,
            timbrador=timbrador,
        )
        assert False, "Se esperaba que la excepción del colaborador se propagara"
    except RuntimeError as exc:
        assert str(exc) == "pdf no disponible"

    assert generador_pdf.llamadas == [
        {"venta_id": "V-004", "correo_cliente": "cliente4@ejemplo.com", "lineas": venta["lineas"]}
    ]
    assert generador_xml.llamadas == []
    assert almacen_blob.llamadas == []
    assert correo.llamadas == []
    assert timbrador.llamadas == []
