from dataclasses import dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class Factura:
    """Representa la factura emitida a partir de una venta."""

    venta: Dict[str, Any]
    emitida: bool = True


def emitir(venta) -> Factura:
    """Procesa una venta válida y devuelve la factura emitida.

    La implementación es intencionalmente liviana para cumplir el objetivo
    funcional y minimizar la latencia de ejecución.
    """

    if venta is None:
        raise ValueError("La venta no puede ser None")
    if not isinstance(venta, dict):
        raise TypeError("La venta debe ser un diccionario")

    return Factura(venta=dict(venta), emitida=True)
