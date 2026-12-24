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


def _en_modo_contingencia(verificador_conexion: Any, servicio_impuestos: Any, solicitud: Dict[str, Any], identidad: Dict[str, Any]) -> bool:
    if verificador_conexion is not None:
        esta_conectado = getattr(verificador_conexion, "esta_conectado", None)
        if callable(esta_conectado):
            try:
                if not esta_conectado():
                    return True
            except Exception:
                return True

    if servicio_impuestos is not None:
        timbrar = getattr(servicio_impuestos, "timbrar", None)
        if callable(timbrar):
            try:
                timbrar(solicitud, identidad)
            except Exception:
                return True

    return False


def emitir_factura(
    solicitud,
    *,
    identidad,
    verificador_conexion: Optional[Any] = None,
    servicio_impuestos: Optional[Any] = None,
    trazador: Optional[Any] = None,
) -> ResultadoFactura:
    """Emite una factura y, si falla internet o el servicio fiscal, vuelve a contingencia."""

    _notificar_trazador(trazador, "inicio")
    solicitud_validada = _validar_solicitud(solicitud)
    identidad_validada = _validar_identidad(identidad)

    contingencia = _en_modo_contingencia(
        verificador_conexion,
        servicio_impuestos,
        solicitud_validada,
        identidad_validada,
    )

    if contingencia:
        resultado = ResultadoFactura(
            estado="contingencia",
            emitida=True,
            timbrada=False,
            folio=str(solicitud_validada["folio"]),
            total=float(solicitud_validada["total"]),
            moneda=str(solicitud_validada["moneda"]),
            cliente=dict(solicitud_validada["cliente"]),
            identidad=dict(identidad_validada),
        )
        _notificar_trazador(trazador, "contingencia")
        return resultado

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
