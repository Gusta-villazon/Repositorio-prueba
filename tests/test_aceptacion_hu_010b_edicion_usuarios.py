import pytest

from usuarios.edicion import editar_usuario


class DobleAlmacen:
    def __init__(self, resultado=None, error=None):
        self.llamadas = []
        self.resultado = resultado
        self.error = error

    def actualizar(self, usuario):
        self.llamadas.append(usuario)
        if self.error is not None:
            raise self.error
        return self.resultado


def test_C1_editar_usuario_delega_en_almacen_y_devuelve_exactamente_su_resultado():
    usuario = {"id": "U-100", "nombre": "Ana", "rol": "administrador"}
    esperado = {"id": "U-100", "nombre": "Ana", "rol": "administrador", "estado": "actualizado"}
    almacen = DobleAlmacen(resultado=esperado)

    resultado = editar_usuario(usuario, almacen=almacen)

    assert almacen.llamadas == [usuario]
    assert resultado is esperado


def test_C2_si_el_almacen_falla_la_excepcion_se_propaga_sin_convertirse():
    usuario = {"id": "U-101", "nombre": "Luis", "rol": "editor"}
    error = RuntimeError("no se pudo actualizar")
    almacen = DobleAlmacen(error=error)

    with pytest.raises(RuntimeError, match="no se pudo actualizar"):
        editar_usuario(usuario, almacen=almacen)

    assert almacen.llamadas == [usuario]
