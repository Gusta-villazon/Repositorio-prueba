import pytest

from facturacion.emision import ResultadoFactura, emitir_factura


class TrazadorSinRegistrar:
    pass


@pytest.fixture
def solicitud_base():
    return {
        "folio": 12345,
        "total": "99.90",
        "moneda": "mxn",
        "cliente": {
            "rfc": "XAXX010101000",
            "nombre": "Cliente base",
        },
    }


@pytest.fixture
def identidad_corporativa():
    return {
        "usuario": "cajero_99",
        "es_corporativa": True,
        "area": "caja",
    }


@pytest.mark.parametrize(
    "campo_faltante, mensaje",
    [
        ("folio", "Falta el campo requerido: folio."),
        ("total", "Falta el campo requerido: total."),
        ("moneda", "Falta el campo requerido: moneda."),
        ("cliente", "Falta el campo requerido: cliente."),
    ],
)
def test_emitir_factura_rechaza_campos_requeridos_faltantes(solicitud_base, identidad_corporativa, campo_faltante, mensaje):
    solicitud = dict(solicitud_base)
    solicitud.pop(campo_faltante)

    with pytest.raises(ValueError, match=mensaje):
        emitir_factura(solicitud, identidad=identidad_corporativa)


def test_emitir_factura_rechaza_solicitud_que_no_es_diccionario(identidad_corporativa):
    with pytest.raises(ValueError, match="La solicitud debe ser un diccionario."):
        emitir_factura(["no", "es", "diccionario"], identidad=identidad_corporativa)


@pytest.mark.parametrize("cliente_invalido", [None, "cliente", 123, []])
def test_emitir_factura_rechaza_cliente_que_no_es_diccionario(solicitud_base, identidad_corporativa, cliente_invalido):
    solicitud = dict(solicitud_base)
    solicitud["cliente"] = cliente_invalido

    with pytest.raises(ValueError, match="El campo cliente debe ser un diccionario."):
        emitir_factura(solicitud, identidad=identidad_corporativa)


@pytest.mark.parametrize("identidad_invalida", [None, "identidad", 3.14, []])
def test_emitir_factura_rechaza_identidad_que_no_es_diccionario(solicitud_base, identidad_invalida):
    with pytest.raises(ValueError, match="La identidad debe ser un diccionario."):
        emitir_factura(solicitud_base, identidad=identidad_invalida)


@pytest.mark.parametrize("es_corporativa", [False, None])
def test_emitir_factura_rechaza_identidad_no_corporativa(solicitud_base, es_corporativa):
    identidad = {"es_corporativa": es_corporativa}

    with pytest.raises(PermissionError, match="La identidad no es corporativa."):
        emitir_factura(solicitud_base, identidad=identidad)


def test_emitir_factura_normaliza_tipos_y_copia_diccionarios(solicitud_base, identidad_corporativa):
    trazador = TrazadorSinRegistrar()

    resultado = emitir_factura(solicitud_base, identidad=identidad_corporativa, trazador=trazador)

    assert isinstance(resultado, ResultadoFactura)
    assert resultado.folio == "12345"
    assert resultado.total == 99.9
    assert resultado.moneda == "mxn"
    assert resultado.cliente == solicitud_base["cliente"]
    assert resultado.identidad == identidad_corporativa
    assert resultado.cliente is not solicitud_base["cliente"]
    assert resultado.identidad is not identidad_corporativa
    assert resultado.estado == "exito"
    assert resultado.emitida is True
    assert resultado.timbrada is True
