"""Caso de uso para la edición de usuarios."""

from typing import Any


def editar_usuario(usuario, *, almacen) -> Any:
    """Delegar la actualización de un usuario en el almacén inyectado.

    Recibe los datos del usuario y un colaborador ``almacen`` que debe
    implementar ``actualizar(usuario)``. La función no transforma el usuario,
    delega la actualización en ese colaborador y devuelve exactamente lo que
    este retorne.
    """

    return almacen.actualizar(usuario)
