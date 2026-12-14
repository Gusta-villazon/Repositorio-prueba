"""Caso de uso para la creación de usuarios."""

from typing import Any


def crear_usuario(usuario, *, almacen) -> Any:
    """Delegar el alta de un usuario en el almacén inyectado.

    Recibe los datos del usuario y un colaborador ``almacen`` que debe
    implementar ``guardar(usuario)``. La función delega la persistencia en ese
    colaborador y devuelve exactamente lo que este retorne.
    """

    return almacen.guardar(usuario)
