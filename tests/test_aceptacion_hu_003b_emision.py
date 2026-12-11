from facturacion.emision import procesar_venta


def test_C1_procesar_venta_genera_xml_y_lo_entrega_al_firmador():
    venta = {
        "id": "V-1001",
        "total": 125.50,
        "cliente": "ACME S.A.",
    }

    llamadas = []

    def generador_xml(venta_recibida):
        llamadas.append(("generador_xml", venta_recibida))
        return "<xml-base>venta-v-1001</xml-base>"

    def firmador_xml(xml_recibido):
        llamadas.append(("firmador_xml", xml_recibido))
        return "<xml-firmado>venta-v-1001</xml-firmado>"

    resultado = procesar_venta(
        venta,
        generador_xml=generador_xml,
        firmador_xml=firmador_xml,
    )

    assert llamadas == [
        ("generador_xml", venta),
        ("firmador_xml", "<xml-base>venta-v-1001</xml-base>"),
    ]
    assert resultado == "<xml-firmado>venta-v-1001</xml-firmado>"
