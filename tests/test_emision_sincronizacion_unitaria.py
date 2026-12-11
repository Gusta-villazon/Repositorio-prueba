import pytest

from facturacion.emision import sincronizar_facturas


def test_sincronizar_facturas_con_cola_vacia_devuelve_listas_vacias_y_consulta_la_red():
    llamadas_red = []
    llamadas_sincronizador = []

    def red_disponible():
        llamadas_red.append(True)
        return True

    def sincronizador(factura):
        llamadas_sincronizador.append(factura)
        return f"sincronizada:{factura}"

    sincronizadas, pendientes = sincronizar_facturas(
        [],
        red_disponible=red_disponible,
        sincronizador=sincronizador,
    )

    assert llamadas_red == [True]
    assert llamadas_sincronizador == []
    assert sincronizadas == []
    assert pendientes == []


def test_sincronizar_facturas_con_iterable_no_lista_y_sin_red_no_intenta_sincronizar_y_conserva_el_orden():
    llamadas_sincronizador = []

    def facturas_en_cola():
        yield "F-001"
        yield "F-002"
        yield "F-003"

    def red_disponible():
        return False

    def sincronizador(factura):
        llamadas_sincronizador.append(factura)
        raise AssertionError("no deberia sincronizar sin red")

    sincronizadas, pendientes = sincronizar_facturas(
        facturas_en_cola(),
        red_disponible=red_disponible,
        sincronizador=sincronizador,
    )

    assert llamadas_sincronizador == []
    assert sincronizadas == []
    assert pendientes == ["F-001", "F-002", "F-003"]


def test_sincronizar_facturas_si_falla_una_factura_detiene_el_proceso_y_deja_restantes_pendientes():
    llamadas = []

    def red_disponible():
        return True

    def sincronizador(factura):
        llamadas.append(factura)
        if factura == "F-002":
            raise RuntimeError("fallo temporal")
        return f"sincronizada:{factura}"

    sincronizadas, pendientes = sincronizar_facturas(
        ["F-001", "F-002", "F-003"],
        red_disponible=red_disponible,
        sincronizador=sincronizador,
    )

    assert llamadas == ["F-001", "F-002"]
    assert sincronizadas == ["sincronizada:F-001"]
    assert pendientes == ["F-002", "F-003"]


def test_sincronizar_facturas_si_todas_ok_las_pendientes_quedan_vacias_y_el_resultado_es_fifo():
    llamadas = []

    def red_disponible():
        return True

    def sincronizador(factura):
        llamadas.append(factura)
        return {"factura": factura, "estado": "ok"}

    sincronizadas, pendientes = sincronizar_facturas(
        ["F-010", "F-011"],
        red_disponible=red_disponible,
        sincronizador=sincronizador,
    )

    assert llamadas == ["F-010", "F-011"]
    assert sincronizadas == [
        {"factura": "F-010", "estado": "ok"},
        {"factura": "F-011", "estado": "ok"},
    ]
    assert pendientes == []
