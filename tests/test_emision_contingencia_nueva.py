import pytest

from facturacion.emision import ResultadoFactura, emitir_factura


class VerificadorConexionSinInternet:
    def esta_conectado(self):
        return False


class VerificadorConexionExplota:
    def esta_conectado(self):
        raise RuntimeError("no se pudo verificar la conexión")


class ServicioImpuestosExplota:
    def __init__(self):
        self.llamadas = []

    def timbrar(self, solicitud, identidad):
        self.llamadas.append((solicitud, identidad))
        raise RuntimeError("falla del servicio de impuestos")


class ServicioImpuestosOk:
    def __init__(self):
        self.llamadas = []

    def timbrar(self, solicitud, identidad):
        self.llamadas.append((solicitud, identidad))
        return {"timbrado": True}


@pytest.fixture
def solicitud_valida():
    return {
        "folio": "F-3001",
        "total": 250.5,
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


def test_emitir_factura_devuelve_contingencia_cuando_no_hay_internet(solicitud_valida, identidad_corporativa):
    servicio = ServicioImpuestosOk()

    resultado = emitir_factura(
        solicitud_valida,
        identidad=identidad_corporativa,
        verificador_conexion=VerificadorConexionSinInternet(),
        servicio_impuestos=servicio,
    )

    assert isinstance(resultado, ResultadoFactura)
    assert resultado.estado == "contingencia"
    assert resultado.emitida is True
    assert resultado.timbrada is False
    assert servicio.llamadas == []


def test_emitir_factura_devuelve_contingencia_cuando_falla_el_servicio_de_impuestos(solicitud_valida, identidad_corporativa):
    servicio = ServicioImpuestosExplota()

    resultado = emitir_factura(
        solicitud_valida,
        identidad=identidad_corporativa,
        servicio_impuestos=servicio,
    )

    assert isinstance(resultado, ResultadoFactura)
    assert resultado.estado == "contingencia"
    assert resultado.emitida is True
    assert resultado.timbrada is False
    assert len(servicio.llamadas) == 1
    assert servicio.llamadas[0][0] == solicitud_valida
    assert servicio.llamadas[0][1] == identidad_corporativa


def test_emitir_factura_devuelve_contingencia_cuando_el_verificador_de_conexion_falla(solicitud_valida, identidad_corporativa):
    resultado = emitir_factura(
        solicitud_valida,
        identidad=identidad_corporativa,
        verificador_conexion=VerificadorConexionExplota(),
    )

    assert isinstance(resultado, ResultadoFactura)
    assert resultado.estado == "contingencia"
    assert resultado.emitida is True
    assert resultado.timbrada is False
