import pytest

from facturacion.emision import ResultadoFactura, emitir_factura


class VerificadorConexionSinInternet:
    def esta_conectado(self):
        return False


class ServicioImpuestosFalla:
    def timbrar(self, solicitud, identidad):
        raise RuntimeError("Fallo del servicio de impuestos")


@pytest.fixture
def solicitud_valida():
    return {
        "folio": "F-2001",
        "total": 150.0,
        "moneda": "MXN",
        "cliente": {
            "rfc": "XAXX010101000",
            "nombre": "Cliente contingencia",
        },
    }


@pytest.fixture
def identidad_corporativa():
    return {
        "usuario": "cajero_contingencia",
        "es_corporativa": True,
        "nombre": "Caja Principal",
    }


def test_C1_cuando_falla_internet_emite_factura_en_modo_contingencia(solicitud_valida, identidad_corporativa):
    resultado = emitir_factura(
        solicitud_valida,
        identidad=identidad_corporativa,
        verificador_conexion=VerificadorConexionSinInternet(),
    )

    assert isinstance(resultado, ResultadoFactura)
    assert resultado.estado == "contingencia"
    assert resultado.emitida is True


def test_C2_cuando_falla_el_servicio_de_impuestos_emite_factura_en_modo_contingencia(solicitud_valida, identidad_corporativa):
    resultado = emitir_factura(
        solicitud_valida,
        identidad=identidad_corporativa,
        servicio_impuestos=ServicioImpuestosFalla(),
    )

    assert isinstance(resultado, ResultadoFactura)
    assert resultado.estado == "contingencia"
    assert resultado.timbrada is False


def test_C3_devuelve_un_resultado_publico_inspeccionable_en_modo_contingencia(solicitud_valida, identidad_corporativa):
    resultado = emitir_factura(
        solicitud_valida,
        identidad=identidad_corporativa,
        verificador_conexion=VerificadorConexionSinInternet(),
    )

    assert isinstance(resultado, ResultadoFactura)
    assert hasattr(resultado, "estado")
    assert hasattr(resultado, "emitida")
    assert hasattr(resultado, "timbrada")
    assert hasattr(resultado, "folio")
    assert hasattr(resultado, "total")
    assert hasattr(resultado, "moneda")
    assert hasattr(resultado, "cliente")
    assert hasattr(resultado, "identidad")
