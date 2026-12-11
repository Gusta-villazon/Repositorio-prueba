"""Casos de uso para procesar ventas y persistir su documentación."""

from typing import Any, Callable


GeneradorXML = Callable[[Any], str]
FirmadorXML = Callable[[str], str]
GeneradorDocumentacion = Callable[[Any], str]
AlmacenadorDocumentacion = Callable[[str], Any]


def procesar_venta(venta, *, generador_xml: GeneradorXML, firmador_xml: FirmadorXML) -> str:
    """Genera el XML de una venta y devuelve el XML firmado."""

    xml_base = generador_xml(venta)
    xml_firmado = firmador_xml(xml_base)
    return xml_firmado


def guardar_documentacion(
    venta,
    *,
    generador_documentacion: GeneradorDocumentacion,
    almacen_documentacion: AlmacenadorDocumentacion,
):
    """Genera la documentación de una venta y la entrega al almacenador."""

    contenido = generador_documentacion(venta)
    return almacen_documentacion(contenido)
