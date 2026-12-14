import pytest

from usuarios.creacion import crear_usuario


class AlmacenDoble:
    def __init__(self, resultado=None, error=None):
        self.llamadas = []
        self.resultado = resultado
        self.error = error

    def guardar(self, usuario):
        self.llamadas.append(usuario)
        if self.error is not None:
            raise self.error
        return self.resultado


def test_crear_usuario_delega_en_almacen_y_devuelve_exactamente_su_resultado():
    usuario = {"id": "U-001", "nombre": "Ana", "rol": "administrador"}
    esperado = {"id": "U-001", "estado": "creado"}
    almacen = AlmacenDoble(resultado=esperado)

    resultado = crear_usuario(usuario, almacen=almacen)

    assert almacen.llamadas == [usuario]
    assert resultado is esperado


@pytest.mark.parametrize("usuario", [None, {}, [], {"id": "U-002"}])
def test_crear_usuario_entrega_el_usuario_recibido_sin_transformarlo(usuario):
    almacen = AlmacenDoble(resultado="ok")

    resultado = crear_usuario(usuario, almacen=almacen)

    assert almacen.llamadas == [usuario]
    assert resultado == "ok"


def test_crear_usuario_propaga_la_excepcion_del_almacen():
    almacen = AlmacenDoble(error=RuntimeError("no se pudo guardar"))

    with pytest.raises(RuntimeError, match="no se pudo guardar"):
        crear_usuario({"id": "U-003"}, almacen=almacen)

    assert almacen.llamadas == [{"id": "U-003"}]


def test_crear_usuario_falla_si_el_almacen_no_implementa_guardar():
    class AlmacenInvalido:
        pass

    with pytest.raises(AttributeError):
        crear_usuario({"id": "U-004"}, almacen=AlmacenInvalido())
