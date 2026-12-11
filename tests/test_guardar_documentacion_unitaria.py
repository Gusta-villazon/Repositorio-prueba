import pytest

from facturacion import guardar_documentacion


def test_guardar_documentacion_pide_la_documentacion_y_pasa_exactamente_el_contenido_al_almacenador():
    venta = {"id": "V-9001", "total": 42.5}
    llamadas = []

    def generador_documentacion(venta_recibida):
        llamadas.append(("generador", venta_recibida))
        return "DOC-123"

    def almacen_documentacion(contenido):
        llamadas.append(("almacenador", contenido))
        return {"estado": "ok", "contenido": contenido}

    resultado = guardar_documentacion(
        venta,
        generador_documentacion=generador_documentacion,
        almacen_documentacion=almacen_documentacion,
    )

    assert llamadas == [
        ("generador", venta),
        ("almacenador", "DOC-123"),
    ]
    assert resultado == {"estado": "ok", "contenido": "DOC-123"}


@pytest.mark.parametrize("venta", [None, {}, []])
def test_guardar_documentacion_admite_valores_borde_y_los_entrega_al_generador(venta):
    recibidos = []

    def generador_documentacion(venta_recibida):
        recibidos.append(venta_recibida)
        return "DOC-BORDE"

    def almacen_documentacion(contenido):
        assert contenido == "DOC-BORDE"
        return "OK"

    resultado = guardar_documentacion(
        venta,
        generador_documentacion=generador_documentacion,
        almacen_documentacion=almacen_documentacion,
    )

    assert recibidos == [venta]
    assert resultado == "OK"


def test_guardar_documentacion_propaga_el_error_del_generador_y_no_invoca_al_almacenador():
    llamadas = []

    def generador_documentacion(_venta):
        raise ValueError("no se pudo generar")

    def almacen_documentacion(contenido):
        llamadas.append(contenido)
        return "NO-DEBERIA-LLEGAR"

    with pytest.raises(ValueError, match="no se pudo generar"):
        guardar_documentacion(
            {"id": "V-9002"},
            generador_documentacion=generador_documentacion,
            almacen_documentacion=almacen_documentacion,
        )

    assert llamadas == []


def test_guardar_documentacion_propaga_el_error_del_almacenador():
    def generador_documentacion(_venta):
        return "DOC-123"

    def almacen_documentacion(_contenido):
        raise RuntimeError("almacenamiento fallido")

    with pytest.raises(RuntimeError, match="almacenamiento fallido"):
        guardar_documentacion(
            {"id": "V-9003"},
            generador_documentacion=generador_documentacion,
            almacen_documentacion=almacen_documentacion,
        )
