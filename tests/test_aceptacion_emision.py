from facturacion.emision import emitir


def test_C1_emite_pdf_y_xml_firmado_para_una_venta_valida():
    venta = {"id": "V-001", "total": 15000, "cliente": "ACME"}

    def generador_pdf(venta_recibida):
        assert venta_recibida == venta
        return b"PDF-OK"

    def generador_xml(venta_recibida):
        assert venta_recibida == venta
        return "XML-BASE"

    def firmante_xml(xml_recibido):
        assert xml_recibido == "XML-BASE"
        return "XML-FIRMADO"

    resultado = emitir(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        firmante_xml=firmante_xml,
    )

    assert resultado["pdf"] == b"PDF-OK"
    assert resultado["xml_firmado"] == "XML-FIRMADO"
    assert resultado["pdf"] is not None
    assert resultado["xml_firmado"] is not None


def test_C2_usa_los_colaboradores_inyectados_y_firma_el_xml_previo():
    venta = {"id": "V-002", "total": 25000, "cliente": "XYZ"}
    llamadas = []

    def generador_pdf(venta_recibida):
        llamadas.append(("pdf", venta_recibida))
        return "PDF-OK"

    def generador_xml(venta_recibida):
        llamadas.append(("xml", venta_recibida))
        return "XML-BASE"

    def firmante_xml(xml_recibido):
        llamadas.append(("firma", xml_recibido))
        return "XML-FIRMADO"

    resultado = emitir(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        firmante_xml=firmante_xml,
    )

    assert llamadas == [
        ("pdf", venta),
        ("xml", venta),
        ("firma", "XML-BASE"),
    ]
    assert resultado["xml_firmado"] == "XML-FIRMADO"
