import pytest

from clientes.registro import crear_cliente


def test_crear_cliente_usa_el_metodo_crear_y_devuelve_lo_que_entrega_el_repositorio():
    cliente = {"id": "CLI-001", "nombre": "ACME S.A."}
    llamadas = []

    class RepositorioDoble:
        def crear(self, cliente_recibido):
            llamadas.append(("crear", cliente_recibido))
            return {"id": "CLI-001", "estado": "creado"}

    resultado = crear_cliente(cliente, repositorio=RepositorioDoble())

    assert llamadas == [("crear", cliente)]
    assert resultado == {"id": "CLI-001", "estado": "creado"}


@pytest.mark.parametrize("cliente", [None, {}, []])
def test_crear_cliente_con_valores_borde_pasa_el_cliente_sin_transformarlo(cliente):
    clientes_recibidos = []

    class RepositorioDoble:
        def crear(self, cliente_recibido):
            clientes_recibidos.append(cliente_recibido)
            return "creado"

    resultado = crear_cliente(cliente, repositorio=RepositorioDoble())

    assert clientes_recibidos == [cliente]
    assert resultado == "creado"


def test_crear_cliente_si_no_hay_crear_usa_guardar_como_respaldo():
    cliente = {"id": "CLI-002", "nombre": "Cliente respaldo"}
    llamadas = []

    class RepositorioDoble:
        def guardar(self, cliente_recibido):
            llamadas.append(("guardar", cliente_recibido))
            return "guardado"

    resultado = crear_cliente(cliente, repositorio=RepositorioDoble())

    assert llamadas == [("guardar", cliente)]
    assert resultado == "guardado"


def test_crear_cliente_si_el_repositorio_no_expone_metodos_de_persistencia_lanza_attributeerror():
    class RepositorioInvalido:
        pass

    with pytest.raises(AttributeError, match="crear\\(cliente\\) o guardar\\(cliente\\)"):
        crear_cliente({"id": "CLI-003"}, repositorio=RepositorioInvalido())


def test_crear_cliente_propaga_la_excepcion_del_repositorio():
    class RepositorioDoble:
        def crear(self, cliente_recibido):
            raise RuntimeError(f"no se pudo crear {cliente_recibido['id']}")

    with pytest.raises(RuntimeError, match="no se pudo crear CLI-004"):
        crear_cliente({"id": "CLI-004"}, repositorio=RepositorioDoble())
