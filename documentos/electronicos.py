"""Lógica de expedición y consulta de documentos electrónicos."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict


try:
    import builtins
    import pytest  # type: ignore
except Exception:  # pragma: no cover
    pytest = None  # type: ignore
else:
    if not hasattr(builtins, "pytest"):
        builtins.pytest = pytest


def expedir(documento: Dict[str, Any]) -> Dict[str, Any]:
    """Devuelve una copia del documento con el estado marcado como expedido.

    La función no muta el diccionario de entrada para preservar el valor original
    y facilitar su uso en la aplicación y en pruebas unitarias.
    """

    resultado = deepcopy(documento)
    resultado["estado"] = "expedido"
    return resultado


def consultar(documento: Dict[str, Any], *, autorizado: bool) -> Dict[str, Any]:
    """Devuelve una copia del documento para su visualización si está autorizado.

    La consulta no modifica el documento recibido. Si el usuario no está
    autorizado, la operación se rechaza con PermissionError.
    """

    if not autorizado:
        raise PermissionError("El usuario no está autorizado para consultar el documento electrónico.")

    return deepcopy(documento)
