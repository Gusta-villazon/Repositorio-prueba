import pytest

from facturacion.emision import procesar_venta


def test_procesar_venta_llama_generador_y_firmador_en_orden_y_devuelve_xml_firmado():
    venta = {
        "id": "V-1001",
        "total": 125.5,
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


@pytest.mark.parametrize(
    "venta",
    [None, {}, []],
)
def test_procesar_venta_admite_valores_borde_y_los_entrega_al_generador(venta):
    recibidos = []

    def generador_xml(venta_recibida):
        recibidos.append(venta_recibida)
        return "<xml-base />"

    def firmador_xml(xml_recibido):
        assert xml_recibido == "<xml-base />"
        return "<xml-firmado />"

    resultado = procesar_venta(
        venta,
        generador_xml=generador_xml,
        firmador_xml=firmador_xml,
    )

    assert recibidos == [venta]
    assert resultado == "<xml-firmado />"


def test_procesar_venta_propaga_el_error_del_generador_y_no_firma_si_falla():
    def generador_xml(_venta):
        raise ValueError("venta invalida")

    def firmador_xml(_xml):
        raise AssertionError("no deberia llamarse")

    with pytest.raises(ValueError, match="venta invalida"):
        procesar_venta(
            {"id": "V-errores"},
            generador_xml=generador_xml,
            firmador_xml=firmador_xml,
        )


def test_procesar_venta_propaga_el_error_del_firmador():
    def generador_xml(_venta):
        return "<xml-base />"

    def firmador_xml(_xml):
        raise RuntimeError("firma fallida")

    with pytest.raises(RuntimeError, match="firma fallida"):
        procesar_venta(
            {"id": "V-2002"},
            generador_xml=generador_xml,
            firmador_xml=firmador_xml,
        )
