from documentos import consultar


def test_consultar_documento_autorizado_con_documento_vacio_devuelve_copia_vacia():
    documento = {}

    resultado = consultar(documento, autorizado=True)

    assert resultado == {}
    assert resultado is not documento
    assert documento == {}


def test_consultar_se_exporta_desde_el_paquete_documentos():
    from documentos import consultar as consultar_importado

    assert consultar_importado is consultar
