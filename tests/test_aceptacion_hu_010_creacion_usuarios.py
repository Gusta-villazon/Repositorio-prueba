from usuarios.creacion import crear_usuario


class DobleAlmacen:
    def __init__(self):
        self.llamadas = []
        self.resultado_a_devolver = object()

    def guardar(self, usuario):
        self.llamadas.append(usuario)
        return self.resultado_a_devolver


def test_C1_crear_usuario_delega_en_almacen_y_devuelve_exactamente_su_resultado():
    usuario = {
        "id": "U-001",
        "nombre": "Ana",
        "rol": "administrador",
    }
    almacen = DobleAlmacen()

    resultado = crear_usuario(usuario, almacen=almacen)

    assert almacen.llamadas == [usuario]
    assert resultado is almacen.resultado_a_devolver
