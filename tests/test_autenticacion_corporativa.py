import pytest

from auth.autenticacion import SesionAcceso, autenticar


class VerificadorCredencialesExitoso:
    def __init__(self, resultado=True):
        self.resultado = resultado
        self.llamadas = []

    def __call__(self, credenciales):
        self.llamadas.append(credenciales)
        return self.resultado


class VerificadorCredencialesRechaza:
    def __init__(self):
        self.llamadas = []

    def __call__(self, credenciales):
        self.llamadas.append(credenciales)
        return False


def test_C1_autenticar_con_credenciales_validas_devuelve_sesion_autenticada_con_identidad():
    credenciales_validas = {
        "usuario": "ana.corporativo",
        "clave": "secreta-123",
        "dominio": "corporativo",
    }
    verificador = VerificadorCredencialesExitoso(resultado=True)

    sesion = autenticar(credenciales_validas, verificador_credenciales=verificador)

    assert isinstance(sesion, SesionAcceso)
    assert sesion.autenticada is True
    assert verificador.llamadas == [credenciales_validas]
    assert any(valor == credenciales_validas["usuario"] for valor in vars(sesion).values())


def test_C2_autenticar_con_credenciales_invalidas_no_concede_acceso():
    credenciales_invalidas = {
        "usuario": "ana.corporativo",
        "clave": "incorrecta",
        "dominio": "corporativo",
    }
    verificador = VerificadorCredencialesRechaza()

    sesion = autenticar(credenciales_invalidas, verificador_credenciales=verificador)

    assert isinstance(sesion, SesionAcceso)
    assert sesion.autenticada is False
    assert verificador.llamadas == [credenciales_invalidas]


def test_C3_autenticar_inyecta_el_verificador_y_usa_solo_su_respuesta():
    credenciales = {
        "usuario": "maria.corporativo",
        "clave": "cualquier-clave",
        "dominio": "corporativo",
    }
    verificador = VerificadorCredencialesExitoso(resultado=True)

    sesion = autenticar(credenciales, verificador_credenciales=verificador)

    assert verificador.llamadas == [credenciales]
    assert isinstance(sesion, SesionAcceso)
    assert sesion.autenticada is True
    assert any(valor == credenciales["usuario"] for valor in vars(sesion).values())
