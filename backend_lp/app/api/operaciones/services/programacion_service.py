
from app.api.operaciones.excepciones import ConductorNoExiste, PlacaNoExiste
from app.api.operaciones.repository import OperacionesRepository
from app.api.operaciones.schemas import NuevaProgramacion
from fastapi import Depends


class ProgramacionService:
    def __init__(self, repo:OperacionesRepository=Depends()):
        self.programacion_repo = repo


    def lista_flota_programada(self):
        return self.programacion_repo.listar_flota_programada()


    def registrar_nueva_programacion(self, datos_progr:NuevaProgramacion):
        if not self.programacion_repo.existe_placa(datos_progr.placa):
            raise PlacaNoExiste("La placa ingresada no existe")

        if not self.programacion_repo.existe_conductor(datos_progr.licencia):
            raise ConductorNoExiste("La licencia ingresada no existe")

        # nuevo_id = self.programacion_repo.guardar_flete(datos_flete)
        return {"mensaje": "Viaje programado con éxito", "id": "0001"}
