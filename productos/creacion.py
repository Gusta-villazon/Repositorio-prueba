"""Caso de uso para crear productos.

La función valida los datos mínimos de entrada, construye el producto y lo
persiste mediante un almacén inyectado para facilitar pruebas unitarias.
"""

from __future__ import annotations

from typing import Any, Mapping


def crear_producto(datos: dict, *, almacen) -> dict:
    """Crea un producto a partir de datos mínimos y lo guarda en el almacén.

    Se esperan, como mínimo, las claves ``nombre`` y ``precio``. El nombre debe
    ser una cadena no vacía y el precio debe ser numérico y mayor que cero.
    Si la validación falla, se lanza ``ValueError`` y no se llama al almacén.
    """

    if not isinstance(datos, Mapping):
        raise ValueError("Los datos del producto deben ser un diccionario")

    nombre = datos.get("nombre")
    precio = datos.get("precio")

    if not isinstance(nombre, str) or not nombre.strip():
        raise ValueError("El nombre del producto es obligatorio")

    if not isinstance(precio, (int, float)) or precio <= 0:
        raise ValueError("El precio del producto debe ser mayor que cero")

    producto = {"nombre": nombre, "precio": precio}
    return almacen.guardar(producto)
