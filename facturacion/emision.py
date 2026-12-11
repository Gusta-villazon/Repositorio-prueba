"""Caso de uso para procesar una venta y devolver su XML firmado."""

from typing import Any, Callable


GeneradorXML = Callable[[Any], str]
FirmadorXML = Callable[[str], str]


def procesar_venta(venta, *, generador_xml: GeneradorXML, firmador_xml: FirmadorXML) -> str:
    """Genera el XML de una venta y devuelve el XML firmado.

    El generador y el firmador se inyectan para permitir pruebas unitarias
    con dobles y para desacoplar este caso de uso de la implementación real.
    """

    xml_base = generador_xml(venta)
    xml_firmado = firmador_xml(xml_base)
    return xml_firmado
