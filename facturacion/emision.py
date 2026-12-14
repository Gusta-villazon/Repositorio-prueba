"""Casos de uso de facturación.

Incluye el procesamiento de ventas, la emisión de facturas, la emisión y
posterior timbrado de facturas, y la sincronización cuando la red vuelve a
estar disponible.
"""

from typing import Any, Callable


GeneradorXML = Callable[[Any], str]
FirmadorXML = Callable[[str], str]
SincronizadorFactura = Callable[[Any], Any]
DeteccionRed = Callable[[], bool]
GeneradorFactura = Callable[[Any], dict]
TimbradorFactura = Callable[[dict], dict]


def procesar_venta(venta, *, generador_xml: GeneradorXML, firmador_xml: FirmadorXML) -> str:
    """Genera el XML de una venta y devuelve el XML firmado.

    El generador y el firmador se inyectan para permitir pruebas unitarias
    con dobles y para desacoplar este caso de uso de la implementación real.
    """

    xml_base = generador_xml(venta)
    xml_firmado = firmador_xml(xml_base)
    return xml_firmado


def emitir_factura(venta, *, generador_factura: GeneradorFactura | None = None) -> dict:
    """Convierte una venta en una factura emitida.

    Si se proporciona un generador de factura, se le delega la creación de la
    factura base. En cualquier caso, el resultado conserva la referencia a la
    venta de origen y se marca con estado final ``emitida``.
    """

    if generador_factura is None:
        factura = {"venta_origen": venta}
    else:
        factura = generador_factura(venta)

    factura_emitida = dict(factura)
    factura_emitida["venta_origen"] = venta
    factura_emitida["estado"] = "emitida"
    return factura_emitida


def emitir_y_timbrar_factura(venta, *, generador_factura: GeneradorFactura, timbrador_factura: TimbradorFactura) -> dict:
    """Convierte una venta en factura y la timbra devolviendo el resultado final.

    El caso de uso delega primero en ``generador_factura(venta)`` para obtener
    la factura base y después en ``timbrador_factura(factura_base)`` para
    obtener la factura timbrada. Las excepciones de cualquiera de los dos
    colaboradores se propagan sin alteración.
    """

    factura_base = generador_factura(venta)
    factura_timbrada = timbrador_factura(factura_base)
    return factura_timbrada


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
