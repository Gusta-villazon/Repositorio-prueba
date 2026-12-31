from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping


def emitir_y_timbrar_factura(venta: Mapping[str, Any], *, timbrador) -> dict:
    """Construye una factura a partir de una venta y la timbra una sola vez.

    La función mantiene la lógica mínima y síncrona para no introducir
    sobrecarga innecesaria en el flujo de facturación.
    """

    factura = {
        "venta_id": venta["id"],
        "lineas": deepcopy(venta.get("lineas", [])),
    }
    return timbrador.timbrar(factura)
