from facturacion.emision import procesar_documentacion


def test_C1_C2_C3_C4_C5_C6_procesar_documentacion_genera_almacena_envia_y_marca_entregada():
    venta = {
        "id": "V-1001",
        "cliente_email": "cliente@example.com",
        "cliente": "ACME S.A.",
        "total": 125.50,
    }
    llamadas = []

    def generador_pdf(venta_recibida):
        llamadas.append(("generador_pdf", venta_recibida))
        return {"nombre": "factura-1001.pdf", "contenido": b"PDF-VISUAL"}

    def generador_xml(venta_recibida):
        llamadas.append(("generador_xml", venta_recibida))
        return "<xml-base>1001</xml-base>"

    def firmador_xml(xml_base_recibido):
        llamadas.append(("firmador_xml", xml_base_recibido))
        return "<xml-firmado>1001</xml-firmado>"

    def almacen_documentos(nombre, contenido):
        llamadas.append(("almacen_documentos", nombre, contenido))
        return {"repositorio": "docs", "nombre": nombre}

    def enviar_correo(*args, **kwargs):
        llamadas.append(("enviar_correo", args, kwargs))
        return {"enviado": True}

    resultado = procesar_documentacion(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        firmador_xml=firmador_xml,
        almacen_documentos=almacen_documentos,
        enviar_correo=enviar_correo,
    )

    assert llamadas == [
        ("generador_pdf", venta),
        ("generador_xml", venta),
        ("firmador_xml", "<xml-base>1001</xml-base>"),
        ("almacen_documentos", "factura-1001.pdf", b"PDF-VISUAL"),
        ("almacen_documentos", "xml-firmado-1001.xml", "<xml-firmado>1001</xml-firmado>"),
        ("enviar_correo", ("cliente@example.com", {"pdf": "factura-1001.pdf", "xml": "xml-firmado-1001.xml"}), {}),
    ]
    assert resultado["entregada"] is True


def test_C3_C4_procesar_documentacion_propaga_lo_que_devuelve_el_almacenamiento():
    venta = {"id": "V-2001", "cliente_email": "cliente@example.com"}
    llamadas = []

    def generador_pdf(_venta_recibida):
        return {"nombre": "factura-2001.pdf", "contenido": b"PDF"}

    def generador_xml(_venta_recibida):
        return "<xml-base>2001</xml-base>"

    def firmador_xml(xml_base_recibido):
        return "<xml-firmado>2001</xml-firmado>"

    def almacen_documentos(nombre, contenido):
        llamadas.append((nombre, contenido))
        return {"guardado": nombre}

    def enviar_correo(*_args, **_kwargs):
        return {"enviado": True}

    resultado = procesar_documentacion(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        firmador_xml=firmador_xml,
        almacen_documentos=almacen_documentos,
        enviar_correo=enviar_correo,
    )

    assert llamadas == [
        ("factura-2001.pdf", b"PDF"),
        ("xml-firmado-2001.xml", "<xml-firmado>2001</xml-firmado>"),
    ]
    assert resultado["almacenados"] == [
        {"guardado": "factura-2001.pdf"},
        {"guardado": "xml-firmado-2001.xml"},
    ]


def test_C5_C6_procesar_documentacion_envia_al_correo_del_cliente_y_marca_entregada_al_final():
    venta = {"id": "V-3001", "cliente_email": "destino@cliente.com"}
    llamados = []

    def generador_pdf(_venta_recibida):
        return {"nombre": "factura-3001.pdf", "contenido": b"PDF-3001"}

    def generador_xml(_venta_recibida):
        return "<xml-base>3001</xml-base>"

    def firmador_xml(xml_base_recibido):
        return "<xml-firmado>3001</xml-firmado>"

    def almacen_documentos(_nombre, _contenido):
        return None

    def enviar_correo(destino, documentos):
        llamados.append((destino, documentos))
        return "correo-enviado"

    resultado = procesar_documentacion(
        venta,
        generador_pdf=generador_pdf,
        generador_xml=generador_xml,
        firmador_xml=firmador_xml,
        almacen_documentos=almacen_documentos,
        enviar_correo=enviar_correo,
    )

    assert llamados == [
        ("destino@cliente.com", {"pdf": "factura-3001.pdf", "xml": "xml-firmado-3001.xml"}),
    ]
    assert resultado["entregada"] is True


def test_C7_procesar_documentacion_propaga_el_error_y_no_marca_entregada_si_falla_un_colaborador():
    venta = {"id": "V-4001", "cliente_email": "cliente@example.com"}

    def generador_pdf(_venta_recibida):
        return {"nombre": "factura-4001.pdf", "contenido": b"PDF"}

    def generador_xml(_venta_recibida):
        return "<xml-base>4001</xml-base>"

    def firmador_xml(_xml_base_recibido):
        return "<xml-firmado>4001</xml-firmado>"

    def almacen_documentos(nombre, contenido):
        if nombre == "xml-firmado-4001.xml":
            raise RuntimeError("fallo al guardar xml")
        return {"guardado": nombre}

    def enviar_correo(*_args, **_kwargs):
        return {"enviado": True}

    try:
        procesar_documentacion(
            venta,
            generador_pdf=generador_pdf,
            generador_xml=generador_xml,
            firmador_xml=firmador_xml,
            almacen_documentos=almacen_documentos,
            enviar_correo=enviar_correo,
        )
        assert False, "se esperaba la propagacion del error"
    except RuntimeError as exc:
        assert str(exc) == "fallo al guardar xml"
