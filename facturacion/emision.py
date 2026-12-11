from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional


@dataclass(frozen=True)
class Factura:
    """Representa la factura emitida a partir de una venta."""

    venta: Dict[str, Any]
    emitida: bool = True
    modo_contingencia: bool = False


def emitir(
    venta,
    *,
    verificar_red: Optional[Callable[[], bool]] = None,
    servicio_impuestos: Optional[Callable[[Dict[str, Any]], Any]] = None,
) -> Factura:
    """Procesa una venta válida y devuelve la factura emitida.

    Si no hay conectividad o el servicio de impuestos falla, devuelve una
    factura en modo contingencia para no bloquear la venta.
    """

    if venta is None:
        raise ValueError("La venta no puede ser None")
    if not isinstance(venta, dict):
        raise TypeError("La venta debe ser un diccionario")

    venta_copiada = dict(venta)
    en_contingencia = False

    if verificar_red is not None:
        try:
            if not verificar_red():
                en_contingencia = True
        except Exception:
            en_contingencia = True

    if servicio_impuestos is not None and not en_contingencia:
        try:
            servicio_impuestos(venta_copiada)
        except Exception:
            en_contingencia = True

    return Factura(venta=venta_copiada, emitida=True, modo_contingencia=en_contingencia)
