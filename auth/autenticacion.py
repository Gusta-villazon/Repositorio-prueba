from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Mapping, Optional


class CredencialesInvalidas(Exception):
    """Señala que las credenciales corporativas fueron rechazadas."""


@dataclass(frozen=True)
class SesionAcceso:
    """Resultado inmutable de una autenticación corporativa."""

    autenticada: bool
    identidad: Optional[str] = None


def autenticar(credenciales, *, verificador_credenciales) -> SesionAcceso:
    """Autentica credenciales corporativas mediante un verificador inyectable.

    El verificador recibe exactamente las credenciales proporcionadas. Si las
    valida, se devuelve una SesionAcceso autenticada con la identidad del usuario
    corporativo. Si no, se devuelve una sesión no autenticada.
    """

    if verificador_credenciales is None or not callable(verificador_credenciales):
        raise TypeError("verificador_credenciales debe ser invocable")

    resultado = verificador_credenciales(credenciales)
    if not resultado:
        return SesionAcceso(autenticada=False, identidad=None)

    identidad = _extraer_identidad(credenciales)
    return SesionAcceso(autenticada=True, identidad=identidad)


def _extraer_identidad(credenciales: Any) -> Optional[str]:
    if isinstance(credenciales, Mapping):
        usuario = credenciales.get("usuario")
        return None if usuario is None else str(usuario)

    usuario = getattr(credenciales, "usuario", None)
    return None if usuario is None else str(usuario)
