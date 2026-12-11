import pytest

from facturacion.emision import guardar_documentacion


def test_C1_guardar_documentacion_entrega_exactamente_lo_generado_al_almacenador():
    venta = {
        "id": "V-3001",
        "total": 89.90,
        "cliente": "Comercial Delta",
    }
    llamadas = []

    def generador_documentacion(venta_recibida):
        llamadas.append(("generador", venta_recibida))
        return "DOC-123"

    def almacen_documentacion(contenido):
        llamadas.append(("almacenador", contenido))
        return "OK-ALMACENADO"

    resultado = guardar_documentacion(
        venta,
        generador_documentacion=generador_documentacion,
        almacen_documentacion=almacen_documentacion,
    )

    assert llamadas == [
        ("generador", venta),
        ("almacenador", "DOC-123"),
    ]
    assert resultado == "OK-ALMACENADO"


def test_C2_guardar_documentacion_propaga_el_error_del_generador_y_no_llama_al_almacenador():
    def generador_documentacion(_venta):
        raise ValueError("fallo al generar")

    almacen_llamado = []

    def almacen_documentacion(contenido):
        almacen_llamado.append(contenido)
        return "NO-DEBERIA-LLEGAR"

    with pytest.raises(ValueError, match="fallo al generar"):
        guardar_documentacion(
            {"id": "V-3002"},
            generador_documentacion=generador_documentacion,
            almacen_documentacion=almacen_documentacion,
        )

    assert almacen_llamado == []


def test_C3_guardar_documentacion_propaga_el_error_del_almacenador():
    def generador_documentacion(_venta):
        return "DOC-123"

    def almacen_documentacion(_contenido):
        raise RuntimeError("no se pudo guardar")

    with pytest.raises(RuntimeError, match="no se pudo guardar"):
        guardar_documentacion(
            {"id": "V-3003"},
            generador_documentacion=generador_documentacion,
            almacen_documentacion=almacen_documentacion,
        )
