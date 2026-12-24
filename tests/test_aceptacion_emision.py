from facturacion.emision import emitir


def test_C1_al_emitir_devuelve_factura_emitida_y_conserva_datos_de_entrada():
    solicitud = {
        "numero": "F-001",
        "cliente": "ACME S.A.",
        "total": 1500.0,
        "moneda": "COP",
    }

    resultado = emitir(solicitud)

    assert resultado["estado"] == "emitida"
    assert resultado["numero"] == solicitud["numero"]
    assert resultado["cliente"] == solicitud["cliente"]
    assert resultado["total"] == solicitud["total"]
    assert resultado["moneda"] == solicitud["moneda"]
