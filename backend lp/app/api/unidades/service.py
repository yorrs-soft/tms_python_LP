from app.api.unidades.excepciones import PlacaDuplicada, PlacaEnProgramacion, PlacaNoExiste
from app.api.unidades.repository import UnidadesRepository
from app.api.unidades.schemas import UnidadDatos, UnidadIn
from app.helpers import convertir_placa_formato_estandar
from fastapi import Depends


class UnidadesService:
    def __init__(self, repo: UnidadesRepository = Depends()):
        self.unidades_repo = repo

    def listar(self):
        return self.unidades_repo.listar()

    def obtener(self, placa: str):
        return [self._buscar(placa)]

    def crear(self, datos: UnidadIn):
        placa = self._placa(datos.placa)
        if self.unidades_repo.buscar_por_placa(placa):
            raise PlacaDuplicada("La placa ya está registrada")

        datos.placa = placa
        self.unidades_repo.crear(datos)
        return {
            "message": "Unidad registrada correctamente",
            "data": self._buscar(placa),
        }

    def actualizar(self, placa: str, datos: UnidadDatos):
        placa = self._placa(placa)
        self._buscar(placa)
        self.unidades_repo.actualizar(placa, datos)
        return self._buscar(placa)

    def eliminar(self, placa: str):
        placa = self._placa(placa)
        self._buscar(placa)

        if self.unidades_repo.placa_en_programacion(placa):
            raise PlacaEnProgramacion("La placa está asignada a una programación")

        eliminada = self.unidades_repo.eliminar(placa)
        if eliminada == 0:
            raise PlacaNoExiste("La placa no existe en la BD")

        return {"message": "Unidad eliminada correctamente"}

    def _buscar(self, placa: str):
        unidad = self.unidades_repo.buscar_por_placa(self._placa(placa))
        if not unidad:
            raise PlacaNoExiste("La placa no existe en la BD")
        return unidad

    def _placa(self, placa: str) -> str:
        return convertir_placa_formato_estandar(placa.strip().upper())
