from clientes.registro import crear_cliente


def test_C1_al_confirmar_el_alta_crear_cliente_guarda_el_cliente_y_devuelve_el_resultado_del_repositorio():
    cliente = {
        "id": "CLI-001",
        "nombre": "ACME S.A.",
        "correo": "contacto@acme.example",
    }
    llamadas = []

    class RepositorioDoble:
        def crear(self, cliente_recibido):
            llamadas.append(("crear", cliente_recibido))
            return {"id": "CLI-001", "estado": "creado"}

    resultado = crear_cliente(cliente, repositorio=RepositorioDoble())

    assert llamadas == [("crear", cliente)]
    assert resultado == {"id": "CLI-001", "estado": "creado"}
