from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class Factura:
    estado: str
    folio: str
    datos_fiscales: dict[str, Any]
    pdf: bytes
    xml: bytes


def emitir(venta, *, timbrador, almacen) -> Factura:
    """Emite y timbra una venta usando colaboradores inyectados.

    La implementación es deliberadamente ligera para mantener la operación
    acotada y facilitar que el tiempo extremo a extremo dependa casi por
    completo de los colaboradores proporcionados.
    """
    resultado = timbrador.timbrar(venta)

    factura = Factura(
        estado="emitida/timbrada",
        folio=resultado["folio"],
        datos_fiscales=resultado["datos_fiscales"],
        pdf=resultado["pdf"],
        xml=resultado["xml"],
    )

    almacen.guardar(factura.pdf, factura.xml)
    return factura
