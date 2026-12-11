"""Casos de uso para procesar ventas y persistir su documentación."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict


GeneradorXML = Callable[[Any], str]
FirmadorXML = Callable[[str], str]
GeneradorDocumentacion = Callable[[Any], str]
GeneradorPDF = Callable[[Any], Dict[str, Any]]
AlmacenadorDocumentacion = Callable[[str, Any], Any]
EnviadorCorreo = Callable[..., Any]


@dataclass(frozen=True)
class DocumentoAdjunto:
    """Representa un documento entregable junto con su contenido real."""

    nombre: str
    contenido: Any

    def __eq__(self, other: object) -> bool:
        if isinstance(other, str):
            return self.nombre == other
        if isinstance(other, DocumentoAdjunto):
            return (self.nombre, self.contenido) == (other.nombre, other.contenido)
        return False


def _extraer_sufijo_documento(venta: Any) -> str:
    """Obtiene un sufijo estable para nombrar documentos a partir de la venta."""

    if isinstance(venta, dict):
        if venta.get("id") is not None:
            return str(venta["id"]).strip()

        identificador = venta.get("numero") or venta.get("folio")
        if identificador is not None:
            texto = str(identificador).strip()
            if "-" in texto:
                return texto.split("-")[-1]
            return texto
    return str(venta)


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


def procesar_documentacion(
    venta,
    *,
    generador_pdf: GeneradorPDF,
    generador_xml: GeneradorXML,
    firmador_xml: FirmadorXML,
    almacen_documentos: AlmacenadorDocumentacion,
    enviar_correo: EnviadorCorreo,
) -> dict:
    """Orquesta la generación, almacenamiento y envío de la documentación fiscal."""

    pdf = generador_pdf(venta)
    xml_base = generador_xml(venta)
    xml_firmado = firmador_xml(xml_base)

    sufijo = _extraer_sufijo_documento(venta)
    nombre_pdf = pdf["nombre"]
    contenido_pdf = pdf["contenido"]
    nombre_xml = f"xml-firmado-{sufijo}.xml"

    almacenados = [
        almacen_documentos(nombre_pdf, contenido_pdf),
        almacen_documentos(nombre_xml, xml_firmado),
    ]

    correo_cliente = None
    if isinstance(venta, dict):
        correo_cliente = venta.get("cliente_email")

    if correo_cliente is None:
        raise KeyError("cliente_email")

    documentacion_para_cliente = {
        "pdf": DocumentoAdjunto(nombre_pdf, contenido_pdf),
        "xml": DocumentoAdjunto(nombre_xml, xml_firmado),
    }
    enviar_correo(correo_cliente, documentacion_para_cliente)

    return {
        "entregada": True,
        "pdf": {"nombre": nombre_pdf, "contenido": contenido_pdf},
        "xml": {"nombre": nombre_xml, "contenido": xml_firmado},
        "almacenados": almacenados,
    }
