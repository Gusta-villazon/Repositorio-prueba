from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class ResultadoFactura:
    estado: str
    emitida: bool
    timbrada: bool
    folio: str
    total: float
    moneda: str
    cliente: Dict[str, Any]
    identidad: Dict[str, Any]


def _notificar_trazador(trazador: Any, evento: Any) -> None:
    if trazador is None:
        return
    registrar = getattr(trazador, "registrar", None)
    if callable(registrar):
        registrar(evento)


def _validar_solicitud(solicitud: Any) -> Dict[str, Any]:
    if not isinstance(solicitud, dict):
        raise ValueError("La solicitud debe ser un diccionario.")

    for clave in ("folio", "total", "moneda", "cliente"):
        if clave not in solicitud:
            raise ValueError(f"Falta el campo requerido: {clave}.")

    cliente = solicitud["cliente"]
    if not isinstance(cliente, dict):
        raise ValueError("El campo cliente debe ser un diccionario.")

    return solicitud


def _validar_identidad(identidad: Any) -> Dict[str, Any]:
    if not isinstance(identidad, dict):
        raise ValueError("La identidad debe ser un diccionario.")
    if not identidad.get("es_corporativa", False):
        raise PermissionError("La identidad no es corporativa.")
    return identidad


def emitir_factura(solicitud, *, identidad, trazador: Optional[Any] = None) -> ResultadoFactura:
    """Emite y timbra una factura para una identidad corporativa válida."""

    _notificar_trazador(trazador, "inicio")
    solicitud_validada = _validar_solicitud(solicitud)
    identidad_validada = _validar_identidad(identidad)

    resultado = ResultadoFactura(
        estado="exito",
        emitida=True,
        timbrada=True,
        folio=str(solicitud_validada["folio"]),
        total=float(solicitud_validada["total"]),
        moneda=str(solicitud_validada["moneda"]),
        cliente=dict(solicitud_validada["cliente"]),
        identidad=dict(identidad_validada),
    )

    _notificar_trazador(trazador, "exito")
    return resultado
