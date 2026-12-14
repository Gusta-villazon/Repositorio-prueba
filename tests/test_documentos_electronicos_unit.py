from documentos.electronicos import expedir


def test_expedir_documento_valido_marca_estado_como_expedido_y_conserva_campo_restantes():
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
    assert documento == {
        "id": "DOC-001",
        "tipo": "electrónico",
        "estado": "borrador",
        "contenido": "factura de prueba",
    }


def test_expedir_documento_vacio_crea_estado_expedido_sin_requerir_otros_campos():
    documento = {}

    resultado = expedir(documento)

    assert resultado == {"estado": "expedido"}
    assert documento == {}


def test_expedir_realiza_copia_profunda_y_no_comparte_estructuras_anidadas():
    documento = {
        "id": "DOC-002",
        "estado": "en_revision",
        "metadatos": {"folios": [1, 2, 3]},
    }

    resultado = expedir(documento)
    resultado["metadatos"]["folios"].append(4)

    assert documento == {
        "id": "DOC-002",
        "estado": "en_revision",
        "metadatos": {"folios": [1, 2, 3]},
    }
    assert resultado["estado"] == "expedido"
    assert resultado["metadatos"]["folios"] == [1, 2, 3, 4]


def test_expedir_rechaza_entrada_no_diccionario_con_typeerror():
    with pytest.raises(TypeError):
        expedir(None)
