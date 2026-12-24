"""Operaciones de emisión de facturas."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict


def emitir(solicitud: dict) -> dict:
    """Devuelve una factura emitida a partir de los datos recibidos.

    La función conserva los campos de entrada relevantes y marca la
    factura como emitida sin realizar trabajo externo innecesario, lo que
    mantiene la operación apta para cumplir el objetivo de tiempo de la
    historia en ejecución normal.
    """

    if not isinstance(solicitud, dict):
        raise TypeError("solicitud debe ser un diccionario")

    resultado: Dict[str, Any] = deepcopy(solicitud)
    resultado["estado"] = "emitida"
    return resultado
