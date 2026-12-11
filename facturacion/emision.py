"""Casos de uso de facturación.

Incluye el procesamiento de ventas y la sincronización de facturas pendientes
cuando la red vuelve a estar disponible.
"""

from typing import Any, Callable, Iterable, Sequence


GeneradorXML = Callable[[Any], str]
FirmadorXML = Callable[[str], str]
SincronizadorFactura = Callable[[Any], Any]
DeteccionRed = Callable[[], bool]


def procesar_venta(venta, *, generador_xml: GeneradorXML, firmador_xml: FirmadorXML) -> str:
    """Genera el XML de una venta y devuelve el XML firmado.

    El generador y el firmador se inyectan para permitir pruebas unitarias
    con dobles y para desacoplar este caso de uso de la implementación real.
    """

    xml_base = generador_xml(venta)
    xml_firmado = firmador_xml(xml_base)
    return xml_firmado


def sincronizar_facturas(
    facturas_en_cola,
    *,
    red_disponible: DeteccionRed,
    sincronizador: SincronizadorFactura,
) -> tuple[list, list]:
    """Intenta sincronizar facturas pendientes cuando la red está disponible.

    Devuelve una tupla ``(facturas_sincronizadas, facturas_pendientes)`` manteniendo
    el orden FIFO de entrada. Si no hay red, no intenta sincronizar nada y devuelve
    una copia de la cola original como pendientes. Si una factura falla, se detiene
    el proceso y esa factura junto con las restantes quedan pendientes.
    """

    cola = list(facturas_en_cola)

    if not red_disponible():
        return [], cola

    facturas_sincronizadas = []
    facturas_pendientes = []

    for indice, factura in enumerate(cola):
        try:
            resultado = sincronizador(factura)
        except Exception:
            facturas_pendientes = cola[indice:]
            break
        else:
            facturas_sincronizadas.append(resultado)
    else:
        facturas_pendientes = []

    return facturas_sincronizadas, facturas_pendientes
