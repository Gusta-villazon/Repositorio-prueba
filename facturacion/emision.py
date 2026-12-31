from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping


def _construir_factura_base(venta: Mapping[str, Any]) -> dict:
    """Construye una factura base inmutable a partir de la venta recibida."""

    factura = {
        "venta_id": venta["id"],
        "lineas": deepcopy(venta.get("lineas", [])),
    }
    if "correo_cliente" in venta:
        factura["correo_cliente"] = venta["correo_cliente"]
    return factura


def _hay_conexion(detector_conectividad) -> bool:
    """Obtiene el estado de red desde un detector inyectado."""

    if hasattr(detector_conectividad, "hay_conexion"):
        return bool(detector_conectividad.hay_conexion())
    if callable(detector_conectividad):
        return bool(detector_conectividad())
    raise AttributeError(
        "detector_conectividad debe exponer hay_conexion() o ser invocable"
    )


def emitir_y_timbrar_factura(
    venta: Mapping[str, Any],
    *,
    generador_pdf=None,
    generador_xml=None,
    almacen_blob=None,
    correo=None,
    timbrador,
) -> dict:
    """Procesa una venta y coordina generación, almacenamiento, envío y timbrado.

    La función mantiene compatibilidad con el contrato anterior: si solo se
    inyecta ``timbrador``, construye la factura base y la timbra una sola vez.
    Cuando se inyectan los demás colaboradores, genera el PDF visual, firma el
    XML, guarda ambos artefactos en Blob Storage y envía una copia por correo al
    cliente antes de delegar el timbrado final.
    """

    factura = _construir_factura_base(venta)

    pdf = None
    xml = None
    nombre_base = str(factura["venta_id"])

    if generador_pdf is not None:
        pdf = generador_pdf.generar(factura)

    if generador_xml is not None:
        xml = generador_xml.firmar(factura)

    if almacen_blob is not None:
        if pdf is not None:
            almacen_blob.guardar(f"{nombre_base}.pdf", pdf)
        if xml is not None:
            almacen_blob.guardar(f"{nombre_base}.xml", xml)

    if correo is not None and factura.get("correo_cliente"):
        adjuntos = []
        if pdf is not None:
            adjuntos.append({"nombre": f"{nombre_base}.pdf", "contenido": pdf})
        if xml is not None:
            adjuntos.append({"nombre": f"{nombre_base}.xml", "contenido": xml})
        correo.enviar(
            factura["correo_cliente"],
            f"Factura de tu compra {nombre_base}",
            "Adjuntamos el PDF visual y el XML firmado de tu compra.",
            adjuntos=adjuntos,
        )

    return timbrador.timbrar(factura)


def emitir_factura_en_contingencia_o_offline(venta: Mapping[str, Any], *, detector_conectividad, timbrador, cola_pendientes) -> dict:
    """Emite una factura localmente y la deja en cola cuando no puede timbrarse en línea."""

    factura = _construir_factura_base(venta)

    if not _hay_conexion(detector_conectividad):
        cola_pendientes.guardar(factura)
        return {"modo": "offline", "venta_id": factura["venta_id"], "factura": factura}

    try:
        resultado = timbrador.timbrar(factura)
        return {"modo": "normal", "venta_id": factura["venta_id"], "factura": factura, "resultado": resultado}
    except Exception:
        cola_pendientes.guardar(factura)
        return {"modo": "contingencia", "venta_id": factura["venta_id"], "factura": factura}


def sincronizar_facturas_pendientes(*, detector_conectividad, timbrador, cola_pendientes) -> int:
    """Sincroniza las facturas pendientes cuando la conectividad vuelve."""

    if not _hay_conexion(detector_conectividad):
        return 0

    pendientes = cola_pendientes.obtener_pendientes()
    sincronizadas = 0

    for factura in pendientes:
        try:
            timbrador.timbrar(factura)
        except Exception:
            break
        cola_pendientes.eliminar(factura)
        sincronizadas += 1

    return sincronizadas
