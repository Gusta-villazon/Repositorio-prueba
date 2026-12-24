import pytest

from facturacion.emision import emitir_factura


class TrazadorFalso:
    def __init__(self):
        self.eventos = []

    def registrar(self, evento):
        self.eventos.append(evento)


@pytest.fixture
def solicitud_valida():
    return {
        "folio": "F-1001",
        "total": 1250.75,
        "moneda": "MXN",
        "cliente": {
            "rfc": "XAXX010101000",
            "nombre": "Cliente de prueba",
        },
    }


@pytest.fixture
def identidad_corporativa():
    return {
        "usuario": "cajero_01",
        "es_corporativa": True,
        "nombre": "Caja Matriz",
    }


@pytest.fixture
def identidad_no_corporativa():
    return {
        "usuario": "cajero_externo",
        "es_corporativa": False,
        "nombre": "Cuenta externa",
    }


def test_C1_emite_y_timbrada_factura_con_estado_final_de_exito(solicitud_valida, identidad_corporativa):
    resultado = emitir_factura(solicitud_valida, identidad=identidad_corporativa)

    assert resultado is not None
    assert resultado.estado == "exito"
    assert resultado.emitida is True
    assert resultado.timbrada is True


def test_C2_rechaza_identidad_no_corporativa_sin_emitir_ni_timbrar(solicitud_valida, identidad_no_corporativa):
    with pytest.raises(PermissionError):
        emitir_factura(solicitud_valida, identidad=identidad_no_corporativa)


def test_C3_registra_trazabilidad_con_trazador_inyectable_y_mantiene_exito(solicitud_valida, identidad_corporativa):
    trazador = TrazadorFalso()

    resultado = emitir_factura(solicitud_valida, identidad=identidad_corporativa, trazador=trazador)

    assert resultado.estado == "exito"
    assert resultado.emitida is True
    assert resultado.timbrada is True
    assert len(trazador.eventos) >= 1
    assert any(
        evento in ("inicio", "exito") or getattr(evento, "tipo", None) in ("inicio", "exito")
        for evento in trazador.eventos
    )
