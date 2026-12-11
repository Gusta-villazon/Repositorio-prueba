import pytest

from auth import CredencialesInvalidas, SesionAcceso, autenticar


class VerificadorCapturador:
    def __init__(self, resultado):
        self.resultado = resultado
        self.llamadas = []

    def __call__(self, credenciales):
        self.llamadas.append(credenciales)
        return self.resultado


class CredencialesConAtributo:
    def __init__(self, usuario=None):
        self.usuario = usuario


@pytest.mark.parametrize("verificador", [None, 123, object()])
def test_autenticar_rechaza_verificador_no_invocable(verificador):
    with pytest.raises(TypeError, match="verificador_credenciales debe ser invocable"):
        autenticar({"usuario": "ana"}, verificador_credenciales=verificador)


def test_autenticar_con_credenciales_invalidas_devuelve_sesion_no_autenticada_y_sin_identidad():
    credenciales = {"usuario": "ana.corporativo", "clave": "incorrecta"}
    verificador = VerificadorCapturador(False)

    sesion = autenticar(credenciales, verificador_credenciales=verificador)

    assert isinstance(sesion, SesionAcceso)
    assert sesion.autenticada is False
    assert sesion.identidad is None
    assert verificador.llamadas == [credenciales]


def test_autenticar_extrae_identidad_desde_objeto_con_atributo_usuario():
    credenciales = CredencialesConAtributo(usuario="maria.corporativo")
    verificador = VerificadorCapturador(True)

    sesion = autenticar(credenciales, verificador_credenciales=verificador)

    assert isinstance(sesion, SesionAcceso)
    assert sesion.autenticada is True
    assert sesion.identidad == "maria.corporativo"
    assert verificador.llamadas == [credenciales]


def test_autenticar_permite_identidad_nula_cuando_no_hay_usuario_en_las_credenciales():
    credenciales = {}
    verificador = VerificadorCapturador(True)

    sesion = autenticar(credenciales, verificador_credenciales=verificador)

    assert sesion.autenticada is True
    assert sesion.identidad is None
    assert verificador.llamadas == [credenciales]


def test_credenciales_invalidas_es_exportada_por_el_paquete_publico():
    assert CredencialesInvalidas.__name__ == "CredencialesInvalidas"
    assert issubclass(CredencialesInvalidas, Exception)
