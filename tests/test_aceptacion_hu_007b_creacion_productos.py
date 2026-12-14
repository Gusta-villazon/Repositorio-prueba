import pytest

from productos.creacion import crear_producto


def test_C1_crear_producto_con_datos_minimos_validos_guarda_y_devuelve_lo_guardado():
    datos = {"nombre": "Papel A4", "precio": 3.5}
    llamadas = []

    class AlmacenDoble:
        def guardar(self, producto):
            llamadas.append(producto)
            return {"id": "P-001", **producto}

    resultado = crear_producto(datos, almacen=AlmacenDoble())

    assert llamadas == [{"nombre": "Papel A4", "precio": 3.5}]
    assert resultado == {"id": "P-001", "nombre": "Papel A4", "precio": 3.5}


def test_C2_crear_producto_con_datos_invalidos_lanza_valueerror_y_no_llama_al_almacen():
    casos_invalidos = [
        {},
        {"precio": 3.5},
        {"nombre": "", "precio": 3.5},
        {"nombre": "Papel A4"},
        {"nombre": "Papel A4", "precio": 0},
        {"nombre": "Papel A4", "precio": -1},
    ]

    class AlmacenDoble:
        def __init__(self):
            self.llamadas = []

        def guardar(self, producto):
            self.llamadas.append(producto)
            return producto

    for datos in casos_invalidos:
        almacen = AlmacenDoble()

        with pytest.raises(ValueError):
            crear_producto(datos, almacen=almacen)

        assert almacen.llamadas == []
