import pytest

from facturacion.emision import DocumentoAdjunto, procesar_documentacion


def test_procesar_documentacion_usa_el_sufijo_del_numero_cuando_la_venta_no_tiene_id():
    venta = {"numero": "FAC-2026-001", "cliente_email": "cliente@example.com"}
    llamadas = []

    def generador_pdf(venta_recibida):
        llamadas.append(("pdf", venta_recibida))
        return {"nombre": "factura-001.pdf", "contenido": b"PDF"}

    def generador_xml(venta_recibida):
        llamadas.append(("xml", venta_recibida))
        return "<xml-base />"

    def firmador_xml(xml_base):
        llamadas.append(("firmar", xml_base))
        return "<xml-firmado />"

    def almacen_documentos(nombre, contenido):
        llamadas.append(("almacenar", nombre, contenido))
        return nombre

    def enviar_correo(destino, documentos):
        llamadas.append(("correo", destino, documentos))
        return True

    resultado = procesar_documentacion(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        firmador_xml=firmador_xml,
        almacen_documentos=almacen_documentos,
        enviar_correo=enviar_correo,
    )

    assert [llamada[0] for llamada in llamadas] == ["pdf", "xml", "firmar", "almacenar", "almacenar", "correo"]
    assert llamadas[3] == ("almacenar", "factura-001.pdf", b"PDF")
    assert llamadas[4] == ("almacenar", "xml-firmado-001.xml", "<xml-firmado />")
    assert resultado["xml"]["nombre"] == "xml-firmado-001.xml"


def test_procesar_documentacion_lanza_keyerror_si_falta_el_correo_del_cliente():
    venta = {"id": "V-5001"}
    llamadas = []

    def generador_pdf(_venta_recibida):
        llamadas.append("pdf")
        return {"nombre": "factura-5001.pdf", "contenido": b"PDF"}

    def generador_xml(_venta_recibida):
        llamadas.append("xml")
        return "<xml-base />"

    def firmador_xml(_xml_base):
        llamadas.append("firmar")
        return "<xml-firmado />"

    def almacen_documentos(nombre, contenido):
        llamadas.append(("almacenar", nombre, contenido))
        return nombre

    def enviar_correo(*_args, **_kwargs):
        llamadas.append("correo")
        return True

    with pytest.raises(KeyError, match="cliente_email"):
        procesar_documentacion(
            venta,
            generador_pdf=generador_pdf,
            generador_xml=generador_xml,
            firmador_xml=firmador_xml,
            almacen_documentos=almacen_documentos,
            enviar_correo=enviar_correo,
        )

    assert llamadas == [
        "pdf",
        "xml",
        "firmar",
        ("almacenar", "factura-5001.pdf", b"PDF"),
        ("almacenar", "xml-firmado-V-5001.xml", "<xml-firmado />"),
    ]


def test_documento_adjunto_compara_por_nombre_con_cadenas_y_por_contenido_con_otro_adjunto():
    adjunto = DocumentoAdjunto("factura-1.pdf", b"contenido")

    assert adjunto == "factura-1.pdf"
    assert adjunto == DocumentoAdjunto("factura-1.pdf", b"contenido")
    assert adjunto != DocumentoAdjunto("factura-1.pdf", b"otro")
