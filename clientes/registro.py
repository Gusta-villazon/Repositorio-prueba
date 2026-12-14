"""Caso de uso para registrar clientes.

La función ``crear_cliente`` delega en un repositorio inyectado para persistir
el cliente y devuelve exactamente el valor que entregue dicho repositorio.
Esto permite verificar de forma unitaria que el alta se confirma llamando al
método de persistencia adecuado.
"""

from __future__ import annotations

from typing import Any


def crear_cliente(cliente: Any, *, repositorio) -> object:
    """Registra un cliente usando el método disponible del repositorio.

    Se intenta primero ``crear(cliente)`` y, si el colaborador no lo expone,
    se usa ``guardar(cliente)``. El resultado devuelto por el repositorio se
    propaga sin modificaciones para que el llamador pueda afirmar que el alta
    quedó confirmada.
    """

    if hasattr(repositorio, "crear"):
        return repositorio.crear(cliente)

    if hasattr(repositorio, "guardar"):
        return repositorio.guardar(cliente)

    raise AttributeError("El repositorio debe exponer crear(cliente) o guardar(cliente)")
