import pytest

from facturacion.emision import (
    emitir_factura_en_contingencia_o_offline,
    sincronizar_facturas_pendientes,
)


class DetectorConectividadDoble:
    def __init__(self, hay_red: bool):
        self.hay_red = hay_red
        self.llamadas = 0

    def hay_conexion(self):
        self.llamadas += 1
        return self.hay_red


class TimbradorQueFalla:
    def __init__(self, error):
        self.error = error
        self.llamadas = []

    def timbrar(self, factura):
        self.llamadas.append(factura)
        raise self.error


class TimbradorDoble:
    def __init__(self, resultado=None):
        self.resultado = resultado if resultado is not None else {"estado": "ok"}
        self.llamadas = []

    def timbrar(self, factura):
        self.llamadas.append(factura)
        return self.resultado


class ColaPendientesDoble:
    def __init__(self, pendientes=None):
        self.pendientes = list(pendientes or [])
        self.guardadas = []
        self.extraidas = 0
        self.eliminadas = []

    def guardar(self, factura):
        self.guardadas.append(factura)
        self.pendientes.append(factura)

    def obtener_pendientes(self):
        self.extraidas += 1
        return list(self.pendientes)

    def eliminar(self, factura):
        self.eliminadas.append(factura)
        self.pendientes.remove(factura)


def test_C1_si_falla_el_servicio_de_impuestos_se_emite_en_contingencia_y_se_cola_la_factura():
    venta = {"id": "V-100", "lineas": [{"sku": "SKU-1", "cantidad": 2}]}
    detector_conectividad = DetectorConectividadDoble(hay_red=True)
    error = RuntimeError("servicio de impuestos no disponible")
    timbrador = TimbradorQueFalla(error)
    cola_pendientes = ColaPendientesDoble()

    resultado = emitir_factura_en_contingencia_o_offline(
        venta,
        detector_conectividad=detector_conectividad,
        timbrador=timbrador,
        cola_pendientes=cola_pendientes,
    )

    assert resultado["modo"] == "contingencia"
    assert resultado["venta_id"] == "V-100"
    assert len(cola_pendientes.guardadas) == 1
    assert cola_pendientes.guardadas[0]["venta_id"] == "V-100"
    assert timbrador.llamadas == [cola_pendientes.guardadas[0]]


def test_C2_si_falla_la_conexion_a_internet_se_emite_en_modo_offline_y_se_cola_la_factura():
    venta = {"id": "V-200", "lineas": [{"sku": "SKU-2", "cantidad": 1}]}
    detector_conectividad = DetectorConectividadDoble(hay_red=False)
    timbrador = TimbradorDoble()
    cola_pendientes = ColaPendientesDoble()

    resultado = emitir_factura_en_contingencia_o_offline(
        venta,
        detector_conectividad=detector_conectividad,
        timbrador=timbrador,
        cola_pendientes=cola_pendientes,
    )

    assert resultado["modo"] == "offline"
    assert resultado["venta_id"] == "V-200"
    assert len(cola_pendientes.guardadas) == 1
    assert cola_pendientes.guardadas[0]["venta_id"] == "V-200"
    assert timbrador.llamadas == []
    assert detector_conectividad.llamadas == 1


def test_C3_cuando_vuelve_la_red_sincroniza_las_facturas_pendientes_en_orden_y_vacia_la_cola():
    factura_1 = {"venta_id": "V-001", "modo": "offline"}
    factura_2 = {"venta_id": "V-002", "modo": "contingencia"}
    cola_pendientes = ColaPendientesDoble(pendientes=[factura_1, factura_2])
    detector_conectividad = DetectorConectividadDoble(hay_red=True)
    timbrador = TimbradorDoble(resultado={"estado": "sincronizada"})

    sincronizadas = sincronizar_facturas_pendientes(
        detector_conectividad=detector_conectividad,
        timbrador=timbrador,
        cola_pendientes=cola_pendientes,
    )

    assert sincronizadas == 2
    assert timbrador.llamadas == [factura_1, factura_2]
    assert cola_pendientes.pendientes == []
    assert cola_pendientes.eliminadas == [factura_1, factura_2]


def test_C4_si_una_factura_falla_en_sincronizacion_se_detiene_y_permanece_en_cola():
    factura_1 = {"venta_id": "V-010", "modo": "offline"}
    factura_2 = {"venta_id": "V-011", "modo": "offline"}
    cola_pendientes = ColaPendientesDoble(pendientes=[factura_1, factura_2])
    detector_conectividad = DetectorConectividadDoble(hay_red=True)
    error = RuntimeError("timbrado fallido")

    class TimbradorQueFallaPrimera:
        def __init__(self):
            self.llamadas = []

        def timbrar(self, factura):
            self.llamadas.append(factura)
            raise error

    timbrador = TimbradorQueFallaPrimera()

    resultado = sincronizar_facturas_pendientes(
        detector_conectividad=detector_conectividad,
        timbrador=timbrador,
        cola_pendientes=cola_pendientes,
    )

    assert resultado == 0
    assert timbrador.llamadas == [factura_1]
    assert cola_pendientes.pendientes == [factura_1, factura_2]
    assert cola_pendientes.eliminadas == []
