from typing import List

from fastapi import Depends

from .excepciones import GuiaNoExiste, UltimaGuiaDeViajeFacturado, ViajeNoExiste
from .repository import GuiasRepository
from .schemas import DatosGuia, NuevaGuia, NuevasGuias


class GuiasService:
    def __init__(self, repo: GuiasRepository = Depends()):
        self.repo = repo

    def listar_guias(self, codigo_viaje: int):
        if not self.repo.existe_viaje(codigo_viaje):
            raise ViajeNoExiste("El viaje indicado no existe.")
        return self.repo.listar_guias(codigo_viaje)

    def obtener_guia(self, codigo_viaje: int, id_guia: int):
        guia = self.repo.obtener_guia(codigo_viaje, id_guia)
        if guia is None:
            raise GuiaNoExiste("La guía indicada no existe en este viaje.")
        return guia

    def registrar_guia(self, codigo_viaje: int, datos: NuevasGuias):
        # self._valida_existencia_guia(codigo_viaje, datos)

        registradas = []
        try:
            id_guia = self.repo.insertar_guias(codigo_viaje, datos)
            for guia in datos.guias:
                nueva_guia = NuevaGuia(usuario=datos.usuario, **guia.model_dump())
                registradas.append(nueva_guia)

            self.repo.confirmar_transaccion()
            return registradas
        except Exception:
            if self.repo.db.in_transaction:
                self.repo.db.rollback()
            raise

    # def registrar_guias(self, codigo_viaje: int, datos: NuevasGuias) -> list[GuiaRegistrada]:
    #     registradas: list[GuiaRegistrada] = []
    #     try:
    #         for guia in datos.guias:
    #             nueva_guia = NuevaGuia(usuario=datos.usuario, **guia.model_dump())
    #             registrada = self.registrar_guia(codigo_viaje, nueva_guia, hacer_commit=False)
    #             registradas.append(registrada)

    #         self.repo.confirmar_transaccion()
    #         return registradas
    #     except Exception:
    #         if self.repo.db.in_transaction:
    #             self.repo.db.rollback()
    #         raise

    def actualizar_guia(self, codigo_viaje: int, id_guia: int, datos: DatosGuia) -> None:
        filas = self.repo.actualizar_guia(codigo_viaje, id_guia, datos)
        if filas == 0:
            # MySQL también devuelve cero si el UPDATE deja los mismos valores.
            self.obtener_guia(codigo_viaje, id_guia)

    def eliminar_guia(self, codigo_viaje: int, id_guia: int) -> None:
        try:
            if not self.repo.existe_viaje(codigo_viaje, bloquear=True):
                raise ViajeNoExiste("El viaje indicado no existe.")

            self.obtener_guia(codigo_viaje, id_guia)
            if self.repo.es_ultima_guia_de_viaje_facturado(codigo_viaje, id_guia):
                raise UltimaGuiaDeViajeFacturado(
                    "El viaje facturado debe conservar al menos una guía."
                )

            filas = self.repo.eliminar_guia(codigo_viaje, id_guia)
            if filas == 0:
                raise GuiaNoExiste("La guía indicada no existe en este viaje.")

            self.repo.confirmar_transaccion()
        except Exception:
            if self.repo.db.in_transaction:
                self.repo.db.rollback()
            raise
