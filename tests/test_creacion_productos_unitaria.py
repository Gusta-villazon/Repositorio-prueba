import pytest

from productos.creacion import crear_producto


class AlmacenDoble:
    def __init__(self):
        self.llamadas = []

    def guardar(self, producto):
        self.llamadas.append(producto)
        return {"id": "P-001", **producto}


def test_crear_producto_con_datos_validos_guarda_un_producto_nuevo_y_devuelve_lo_persistido():
    datos = {"nombre": "Papel A4", "precio": 3.5}
    almacen = AlmacenDoble()

    resultado = crear_producto(datos, almacen=almacen)

    assert almacen.llamadas == [{"nombre": "Papel A4", "precio": 3.5}]
    assert resultado == {"id": "P-001", "nombre": "Papel A4", "precio": 3.5}


@pytest.mark.parametrize(
    "datos",
    [
        {"nombre": "   ", "precio": 3.5},
        {"nombre": "Papel A4", "precio": 0},
        {"nombre": "Papel A4", "precio": -1},
        {"nombre": "Papel A4", "precio": "3.5"},
    ],
)
def test_crear_producto_rechaza_datos_invalidos_y_no_llama_al_almacen(datos):
    almacen = AlmacenDoble()

    with pytest.raises(ValueError):
        crear_producto(datos, almacen=almacen)

    assert almacen.llamadas == []


@pytest.mark.parametrize(
    "datos",
    [
        {},
        {"precio": 3.5},
        {"nombre": "Papel A4"},
        None,
        [],
    ],
)
def test_crear_producto_con_datos_incompletos_o_no_mapeables_lanza_valueerror(datos):
    almacen = AlmacenDoble()

    with pytest.raises(ValueError):
        crear_producto(datos, almacen=almacen)

    assert almacen.llamadas == []


def test_crear_producto_acepta_un_mapping_no_diccionario_y_lo_convierte_en_producto():
    from collections import UserDict

    datos = UserDict({"nombre": "Toner", "precio": 12})
    almacen = AlmacenDoble()

    resultado = crear_producto(datos, almacen=almacen)

    assert almacen.llamadas == [{"nombre": "Toner", "precio": 12}]
    assert resultado == {"id": "P-001", "nombre": "Toner", "precio": 12}
