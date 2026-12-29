"""Lógica de emisión de documentos de venta."""

from __future__ import annotations

from typing import Any, Callable, Dict


PDFGenerator = Callable[[Any], Any]
XMLGenerator = Callable[[Any], Any]
XMLSigner = Callable[[Any], Any]


def emitir(venta, *, generador_pdf, generador_xml, firmante_xml) -> Dict[str, Any]:
    """Genera el PDF visual y el XML firmado de una venta.

    La función delega la producción de artefactos en colaboradores inyectables
    para mantener la operación desacoplada y fácilmente testeable.
    """
    pdf = generador_pdf(venta)
    xml_base = generador_xml(venta)
    xml_firmado = firmante_xml(xml_base)

    return {
        "pdf": pdf,
        "xml_firmado": xml_firmado,
    }
