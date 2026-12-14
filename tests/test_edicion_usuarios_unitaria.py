import pytest

from usuarios import editar_usuario


class AlmacenDoble:
    def __init__(self, resultado=None, error=None):
        self.llamadas = []
        self.resultado = resultado
        self.error = error

    def actualizar(self, usuario):
        self.llamadas.append(usuario)
        if self.error is not None:
            raise self.error
        return self.resultado


def test_editar_usuario_delega_en_almacen_y_devuelve_exactamente_su_resultado():
    usuario = {"id": "U-100", "nombre": "Ana", "rol": "administrador"}
    esperado = {"id": "U-100", "nombre": "Ana", "rol": "administrador", "estado": "actualizado"}
    almacen = AlmacenDoble(resultado=esperado)

    resultado = editar_usuario(usuario, almacen=almacen)

    assert almacen.llamadas == [usuario]
    assert resultado is esperado


@pytest.mark.parametrize("usuario", [None, {}, [], {"id": "U-101"}])
def test_editar_usuario_entrega_el_usuario_recibido_sin_transformarlo(usuario):
    almacen = AlmacenDoble(resultado="ok")

    resultado = editar_usuario(usuario, almacen=almacen)

    assert almacen.llamadas == [usuario]
    assert resultado == "ok"


def test_editar_usuario_propaga_la_excepcion_del_almacen_sin_convertirla():
    usuario = {"id": "U-102", "nombre": "Luis", "rol": "editor"}
    error = RuntimeError("no se pudo actualizar")
    almacen = AlmacenDoble(error=error)

    with pytest.raises(RuntimeError, match="no se pudo actualizar"):
        editar_usuario(usuario, almacen=almacen)

    assert almacen.llamadas == [usuario]


def test_editar_usuario_falla_si_el_almacen_no_implementa_actualizar():
    class AlmacenInvalido:
        pass

    with pytest.raises(AttributeError):
        editar_usuario({"id": "U-103"}, almacen=AlmacenInvalido())
