"""Lógica de expedición de documentos electrónicos."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict


def expedir(documento: Dict[str, Any]) -> Dict[str, Any]:
    """Devuelve una copia del documento con el estado marcado como expedido.

    La función no muta el diccionario de entrada para preservar el valor original
    y facilitar su uso en la aplicación y en pruebas unitarias.
    """

    resultado = deepcopy(documento)
    resultado["estado"] = "expedido"
    return resultado
