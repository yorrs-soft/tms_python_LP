from fastapi import Depends
from mysql.connector import IntegrityError

from app.api.conductores.excepciones import DniConProgramacion, DniDuplicado, DniNoExiste
from app.api.conductores.repository import ConductoresRepository
from app.api.conductores.schemas import ConductorDatos, ConductorIn


class ConductoresService:
    def __init__(self, repo: ConductoresRepository = Depends()):
        self.conductor_repo = repo

    def listar(self, filtro: str = ""):
        return self.conductor_repo.listar(filtro)

    def obtener(self, dni: str):
        conductor = self.conductor_repo.buscar_por_dni(dni)
        if not conductor:
            raise DniNoExiste("El conductor no existe en la BD")
        return conductor

    def crear(self, datos: ConductorIn):
        if self.conductor_repo.buscar_por_dni(datos.dni_conductor):
            raise DniDuplicado("El documento ya está registrado")

        try:
            self.conductor_repo.crear(datos)
        except IntegrityError as exc:
            if exc.errno == 1062:
                raise DniDuplicado("El documento ya está registrado") from exc
            raise

        return {
            "message": "Conductor registrado correctamente",
            "data": self.obtener(datos.dni_conductor),
        }

    def actualizar(self, dni: str, datos: ConductorDatos):
        self.obtener(dni)
        self.conductor_repo.actualizar(dni, datos)
        return self.obtener(dni)

    def eliminar(self, dni: str):
        self.obtener(dni)
        if self.conductor_repo.dni_tiene_programacion(dni):
            raise DniConProgramacion("El conductor tiene viajes asociados")

        # La clave foránea también protege si se asigna un viaje durante la operación.
        try:
            eliminado = self.conductor_repo.eliminar(dni)
        except IntegrityError as exc:
            if exc.errno == 1451:
                raise DniConProgramacion("El conductor tiene viajes asociados") from exc
            raise

        if eliminado == 0:
            raise DniNoExiste("El conductor no existe en la BD")
        return {"message": "Conductor eliminado correctamente"}
