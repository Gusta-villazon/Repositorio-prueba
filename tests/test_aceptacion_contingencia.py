import pytest

from facturacion.emision import emitir, sincronizar_contingencia


class VentaValida:
    def __init__(self, identificador="V-001", total=150.0):
        self.id = identificador
        self.total = total
        self.items = [{"sku": "ABC", "cantidad": 1, "precio": total}]


class FacturaEsperada:
    def __init__(self, estado, origen):
        self.estado = estado
        self.origen = origen


class TimbradorDobleExcepcion:
    def __init__(self, error):
        self.error = error
        self.llamadas = []

    def timbrar(self, venta):
        self.llamadas.append(venta)
        raise self.error


class TimbradorDobleExitoso:
    def __init__(self):
        self.llamadas = []

    def timbrar(self, venta):
        self.llamadas.append(venta)
        return {
            "folio": "F-12345",
            "datos_fiscales": {"uuid": "UUID-999", "sello": "SELLO-ABC"},
            "pdf": b"pdf-legales",
            "xml": b"xml-legales",
        }


class VerificadorConectividadDisponible:
    def __init__(self):
        self.llamadas = 0

    def hay_conexion(self):
        self.llamadas += 1
        return True


class VerificadorConectividadSinRed:
    def __init__(self):
        self.llamadas = 0

    def hay_conexion(self):
        self.llamadas += 1
        return False


class ColaContingenciaDoble:
    def __init__(self, pendientes=None):
        self.agregados = []
        self.pendientes = list(pendientes or [])

    def add(self, factura):
        self.agregados.append(factura)
        self.pendientes.append(factura)

    def __iter__(self):
        return iter(list(self.pendientes))

    def vaciar_confirmadas(self, confirmadas):
        self.pendientes = [factura for factura in self.pendientes if factura not in confirmadas]


class SincronizadorAzureExitoso:
    def __init__(self):
        self.llamadas = []

    def sincronizar(self, factura):
        self.llamadas.append(factura)
        return True


class SincronizadorAzureFallaEnSegunda:
    def __init__(self):
        self.llamadas = []

    def sincronizar(self, factura):
        self.llamadas.append(factura)
        if len(self.llamadas) == 2:
            raise RuntimeError("azure no disponible")
        return True


def test_C1_si_falla_el_servicio_de_impuestos_emitir_devuelve_factura_en_contingencia_y_la_registra_en_cola():
    venta = VentaValida()
    timbrador = TimbradorDobleExcepcion(RuntimeError("timbrador caido"))
    verificador = VerificadorConectividadDisponible()
    cola = ColaContingenciaDoble()

    factura = emitir(
        venta,
        timbrador=timbrador,
        verificador_conectividad=verificador,
        cola_contingencia=cola,
    )

    assert factura is not None
    assert factura.estado in {"contingencia", "modo_contingencia"}
    assert cola.agregados == [factura]
    assert timbrador.llamadas == [venta]
    assert verificador.llamadas == 1


def test_C2_si_no_hay_conexion_emitir_devuelve_factura_offline_o_contingencia_y_no_invoca_timbrador():
    venta = VentaValida()
    timbrador = TimbradorDobleExitoso()
    verificador = VerificadorConectividadSinRed()
    cola = ColaContingenciaDoble()

    factura = emitir(
        venta,
        timbrador=timbrador,
        verificador_conectividad=verificador,
        cola_contingencia=cola,
    )

    assert factura is not None
    assert factura.estado in {"offline", "contingencia", "modo_offline", "modo_contingencia"}
    assert cola.agregados == [factura]
    assert timbrador.llamadas == []
    assert verificador.llamadas == 1


def test_C3_si_hay_facturas_en_cola_y_vuelve_la_red_sincronizar_contingencia_envia_cada_factura_a_azure_y_vacia_la_cola():
    factura1 = FacturaEsperada("contingencia", "cola-1")
    factura2 = FacturaEsperada("contingencia", "cola-2")
    cola = ColaContingenciaDoble(pendientes=[factura1, factura2])
    sincronizador = SincronizadorAzureExitoso()

    sincronizadas = sincronizar_contingencia(
        cola_contingencia=cola,
        sincronizador_azure=sincronizador,
    )

    assert sincronizadas == 2
    assert sincronizador.llamadas == [factura1, factura2]
    assert cola.pendientes == []


def test_C4_si_azure_falla_a_mitad_de_sincronizar_solo_se_conservan_las_pendientes_no_confirmadas():
    factura1 = FacturaEsperada("contingencia", "cola-1")
    factura2 = FacturaEsperada("contingencia", "cola-2")
    factura3 = FacturaEsperada("contingencia", "cola-3")
    cola = ColaContingenciaDoble(pendientes=[factura1, factura2, factura3])
    sincronizador = SincronizadorAzureFallaEnSegunda()

    with pytest.raises(RuntimeError, match="azure no disponible"):
        sincronizar_contingencia(
            cola_contingencia=cola,
            sincronizador_azure=sincronizador,
        )

    assert sincronizador.llamadas == [factura1, factura2]
    assert cola.pendientes == [factura2, factura3] or cola.pendientes == [factura3]
