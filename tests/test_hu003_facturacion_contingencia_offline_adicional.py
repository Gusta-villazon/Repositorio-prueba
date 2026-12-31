import pytest

from facturacion.emision import (
    emitir_factura_en_contingencia_o_offline,
    sincronizar_facturas_pendientes,
)


class DetectorConectividadCallable:
    def __init__(self, hay_red):
        self.hay_red = hay_red
        self.llamadas = 0

    def __call__(self):
        self.llamadas += 1
        return self.hay_red


class DetectorConectividadInvalido:
    pass


class TimbradorDoble:
    def __init__(self):
        self.llamadas = []

    def timbrar(self, factura):
        self.llamadas.append(factura)
        return {"estado": "ok", "venta_id": factura["venta_id"]}


class ColaPendientesEspia:
    def __init__(self):
        self.guardadas = []
        self.obtener_llamado = 0
        self.eliminar_llamado = 0

    def guardar(self, factura):
        self.guardadas.append(factura)

    def obtener_pendientes(self):
        self.obtener_llamado += 1
        return []

    def eliminar(self, factura):
        self.eliminar_llamado += 1


def test_emitir_factura_acepta_detector_de_conectividad_callable_y_devuelve_modo_normal():
    venta = {"id": "V-500", "lineas": [{"sku": "SKU-1", "cantidad": 1}]}
    detector = DetectorConectividadCallable(hay_red=True)
    timbrador = TimbradorDoble()
    cola = ColaPendientesEspia()

    resultado = emitir_factura_en_contingencia_o_offline(
        venta,
        detector_conectividad=detector,
        timbrador=timbrador,
        cola_pendientes=cola,
    )

    assert resultado["modo"] == "normal"
    assert resultado["venta_id"] == "V-500"
    assert resultado["factura"] == {"venta_id": "V-500", "lineas": [{"sku": "SKU-1", "cantidad": 1}]}
    assert resultado["resultado"] == {"estado": "ok", "venta_id": "V-500"}
    assert detector.llamadas == 1
    assert timbrador.llamadas == [resultado["factura"]]
    assert cola.guardadas == []
    venta["lineas"][0]["cantidad"] = 99
    assert resultado["factura"]["lineas"][0]["cantidad"] == 1


def test_emitir_factura_lanza_attributeerror_si_el_detector_no_expone_api_valida():
    venta = {"id": "V-501", "lineas": []}
    timbrador = TimbradorDoble()
    cola = ColaPendientesEspia()

    with pytest.raises(AttributeError, match="detector_conectividad debe exponer hay_conexion\(\) o ser invocable"):
        emitir_factura_en_contingencia_o_offline(
            venta,
            detector_conectividad=DetectorConectividadInvalido(),
            timbrador=timbrador,
            cola_pendientes=cola,
        )

    assert timbrador.llamadas == []
    assert cola.guardadas == []


def test_sincronizar_facturas_no_consulta_cola_si_no_hay_conexion_y_devuelve_cero():
    detector = DetectorConectividadCallable(hay_red=False)
    timbrador = TimbradorDoble()
    cola = ColaPendientesEspia()

    resultado = sincronizar_facturas_pendientes(
        detector_conectividad=detector,
        timbrador=timbrador,
        cola_pendientes=cola,
    )

    assert resultado == 0
    assert detector.llamadas == 1
    assert timbrador.llamadas == []
    assert cola.obtener_llamado == 0
    assert cola.eliminar_llamado == 0


def test_sincronizar_facturas_con_cola_vacia_devuelve_cero_y_no_intenta_timbrar():
    detector = DetectorConectividadCallable(hay_red=True)
    timbrador = TimbradorDoble()
    cola = ColaPendientesEspia()

    resultado = sincronizar_facturas_pendientes(
        detector_conectividad=detector,
        timbrador=timbrador,
        cola_pendientes=cola,
    )

    assert resultado == 0
    assert detector.llamadas == 1
    assert cola.obtener_llamado == 1
    assert cola.eliminar_llamado == 0
    assert timbrador.llamadas == []
