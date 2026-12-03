class ViajeNoExiste(Exception):
    pass


class GuiaNoExiste(Exception):
    pass


class ReferenciaGuiaNoExiste(Exception):
    pass


class GuiaDuplicada(Exception):
    def __init__(self, codigo_viaje: int, tipo_guia: str, serie: str, correlativa: str):
        super().__init__(
            f"La guía {serie}-{correlativa} (tipo {tipo_guia}) "
            f"ya está asociada al viaje {codigo_viaje}."
        )


class UltimaGuiaDeViajeFacturado(Exception):
    pass


class EstadoNoCorresponde(Exception):
    pass