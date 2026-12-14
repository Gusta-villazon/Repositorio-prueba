from documentos.electronicos import expedir


def test_C1_al_expedir_documento_valido_queda_marcado_como_expedido():
    documento = {
        "id": "DOC-001",
        "tipo": "electrónico",
        "estado": "borrador",
        "contenido": "factura de prueba",
    }

    resultado = expedir(documento)

    assert resultado == {
        "id": "DOC-001",
        "tipo": "electrónico",
        "estado": "expedido",
        "contenido": "factura de prueba",
    }
