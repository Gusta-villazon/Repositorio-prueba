import pytest

from facturacion.emision import sincronizar_facturas


def test_C1_si_no_hay_red_no_se_intenta_sincronizar_y_la_cola_queda_igual():
    facturas_en_cola = ["F-001", "F-002"]
    llamadas = []

    def red_disponible():
        return False

    def sincronizador(factura):
        llamadas.append(factura)
        raise AssertionError("no deberia llamarse sin red")

    sincronizadas, pendientes = sincronizar_facturas(
        facturas_en_cola,
        red_disponible=red_disponible,
        sincronizador=sincronizador,
    )

    assert llamadas == []
    assert sincronizadas == []
    assert pendientes == facturas_en_cola
    assert pendientes is not facturas_en_cola


def test_C2_si_vuelve_la_red_se_sincronizan_en_orden_fifo_y_se_registra_el_orden_de_procesadas():
    facturas_en_cola = ["F-001", "F-002", "F-003"]
    llamadas = []

    def red_disponible():
        return True

    def sincronizador(factura):
        llamadas.append(factura)
        return f"sincronizada:{factura}"

    sincronizadas, pendientes = sincronizar_facturas(
        facturas_en_cola,
        red_disponible=red_disponible,
        sincronizador=sincronizador,
    )

    assert llamadas == ["F-001", "F-002", "F-003"]
    assert sincronizadas == [
        "sincronizada:F-001",
        "sincronizada:F-002",
        "sincronizada:F-003",
    ]
    assert pendientes == []


def test_C3_las_facturas_sincronizadas_con_exito_dejan_de_estar_pendientes():
    facturas_en_cola = ["F-010", "F-011"]

    def red_disponible():
        return True

    def sincronizador(factura):
        return {"factura": factura, "estado": "sincronizada"}

    sincronizadas, pendientes = sincronizar_facturas(
        facturas_en_cola,
        red_disponible=red_disponible,
        sincronizador=sincronizador,
    )

    assert sincronizadas == [
        {"factura": "F-010", "estado": "sincronizada"},
        {"factura": "F-011", "estado": "sincronizada"},
    ]
    assert pendientes == []


def test_C4_si_falla_una_factura_esa_factura_permanece_pendiente_para_intento_posterior():
    facturas_en_cola = ["F-020", "F-021"]
    llamadas = []

    def red_disponible():
        return True

    def sincronizador(factura):
        llamadas.append(factura)
        if factura == "F-020":
            raise RuntimeError("fallo temporal")
        return f"sincronizada:{factura}"

    sincronizadas, pendientes = sincronizar_facturas(
        facturas_en_cola,
        red_disponible=red_disponible,
        sincronizador=sincronizador,
    )

    assert llamadas == ["F-020"]
    assert sincronizadas == []
    assert pendientes == ["F-020", "F-021"]
