from dataclasses import dataclass
from typing import Any


@dataclass
class Factura:
    estado: str
    folio: str
    datos_fiscales: dict[str, Any]
    pdf: bytes = b""
    xml: bytes = b""


class ColaContingenciaMemoria:
    """Implementación mínima en memoria para colas de contingencia.

    Se mantiene intencionalmente simple para que los tests puedan inyectar
    dobles con la misma interfaz: add(factura) y __iter__().
    """

    def __init__(self) -> None:
        self._pendientes: list[Factura] = []

    def add(self, factura: Factura) -> None:
        self._pendientes.append(factura)

    def __iter__(self):
        return iter(list(self._pendientes))

    def remover(self, factura: Factura) -> None:
        self._pendientes = [item for item in self._pendientes if item is not factura]


def _hay_conexion(verificador_conectividad: Any) -> bool:
    if verificador_conectividad is None:
        return True
    if hasattr(verificador_conectividad, "hay_conexion"):
        return bool(verificador_conectividad.hay_conexion())
    if callable(verificador_conectividad):
        return bool(verificador_conectividad())
    return bool(verificador_conectividad)


def _registrar_en_cola(cola_contingencia: Any, factura: Factura) -> None:
    if cola_contingencia is None:
        return
    if hasattr(cola_contingencia, "add"):
        cola_contingencia.add(factura)
        return
    raise TypeError("cola_contingencia debe exponer add(factura)")


def emitir(
    venta,
    *,
    timbrador,
    almacen=None,
    verificador_conectividad=None,
    cola_contingencia=None,
) -> Factura:
    """Emite una factura normal o en modo contingencia/offline.

    Compatibilidad mantenida con la interfaz anterior:
    - Si se proporciona `almacen`, se guarda el PDF/XML como antes.
    - Si se proporciona `verificador_conectividad` y `cola_contingencia`,
      se habilita la emisión offline/contingencia.
    """
    if not _hay_conexion(verificador_conectividad):
        factura = Factura(
            estado="offline",
            folio=getattr(venta, "id", "SIN-FOLIO"),
            datos_fiscales={"modo": "offline"},
            pdf=b"",
            xml=b"",
        )
        _registrar_en_cola(cola_contingencia, factura)
        return factura

    try:
        resultado = timbrador.timbrar(venta)
    except Exception:
        factura = Factura(
            estado="contingencia",
            folio=getattr(venta, "id", "SIN-FOLIO"),
            datos_fiscales={"modo": "contingencia"},
            pdf=b"",
            xml=b"",
        )
        _registrar_en_cola(cola_contingencia, factura)
        return factura

    factura = Factura(
        estado=resultado.get("estado", "emitida/timbrada"),
        folio=resultado["folio"],
        datos_fiscales=resultado["datos_fiscales"],
        pdf=resultado["pdf"],
        xml=resultado["xml"],
    )

    if almacen is not None:
        almacen.guardar(factura.pdf, factura.xml)
    return factura


def _vaciar_confirmadas(cola_contingencia: Any, confirmadas: list[Any]) -> None:
    if hasattr(cola_contingencia, "vaciar_confirmadas"):
        cola_contingencia.vaciar_confirmadas(confirmadas)
    elif hasattr(cola_contingencia, "remover"):
        for factura in confirmadas:
            cola_contingencia.remover(factura)
    elif hasattr(cola_contingencia, "pendientes"):
        cola_contingencia.pendientes = [f for f in cola_contingencia.pendientes if f not in confirmadas]


def sincronizar_contingencia(*, cola_contingencia, sincronizador_azure) -> int:
    """Sincroniza facturas pendientes en orden y conserva las no confirmadas.

    Si una sincronización falla, las facturas ya confirmadas se retiran de la cola
    antes de propagar el error, dejando solo las pendientes para reintento.
    """
    pendientes = list(iter(cola_contingencia))
    confirmadas: list[Any] = []

    try:
        for factura in pendientes:
            sincronizador_azure.sincronizar(factura)
            confirmadas.append(factura)
    except Exception:
        _vaciar_confirmadas(cola_contingencia, confirmadas)
        raise

    _vaciar_confirmadas(cola_contingencia, confirmadas)
    return len(confirmadas)
