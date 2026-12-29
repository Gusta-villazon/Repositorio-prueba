import pytest

from facturacion import emitir


def test_emitir_devuelve_pdf_y_xml_firmado_con_colaboradores_inyectados():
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

    assert resultado == {"pdf": b"PDF-OK", "xml_firmado": "XML-FIRMADO"}


def test_emitir_con_venta_vacia_aun_delega_en_los_colaboradores():
    venta = {}
    llamadas = []

    def generador_pdf(venta_recibida):
        llamadas.append(("pdf", venta_recibida))
        return "PDF-VACIO"

    def generador_xml(venta_recibida):
        llamadas.append(("xml", venta_recibida))
        return "XML-VACIO"

    def firmante_xml(xml_recibido):
        llamadas.append(("firma", xml_recibido))
        return "XML-FIRMADO-VACIO"

    resultado = emitir(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        firmante_xml=firmante_xml,
    )

    assert llamadas == [("pdf", {}), ("xml", {}), ("firma", "XML-VACIO")]
    assert resultado["pdf"] == "PDF-VACIO"
    assert resultado["xml_firmado"] == "XML-FIRMADO-VACIO"


@pytest.mark.parametrize(
    "fallo_colaborador, mensaje_esperado",
    [
        ("generador_pdf", "no se puede generar pdf"),
        ("generador_xml", "no se puede generar xml"),
        ("firmante_xml", "no se puede firmar xml"),
    ],
)
def test_emitir_propaga_excepciones_de_los_colaboradores(fallo_colaborador, mensaje_esperado):
    venta = {"id": "V-002"}

    def generador_pdf(venta_recibida):
        if fallo_colaborador == "generador_pdf":
            raise RuntimeError(mensaje_esperado)
        return "PDF-OK"

    def generador_xml(venta_recibida):
        if fallo_colaborador == "generador_xml":
            raise RuntimeError(mensaje_esperado)
        return "XML-BASE"

    def firmante_xml(xml_recibido):
        if fallo_colaborador == "firmante_xml":
            raise RuntimeError(mensaje_esperado)
        return "XML-FIRMADO"

    with pytest.raises(RuntimeError, match=mensaje_esperado):
        emitir(
            venta,
            generador_pdf=generador_pdf,
            generador_xml=generador_xml,
            firmante_xml=firmante_xml,
        )
