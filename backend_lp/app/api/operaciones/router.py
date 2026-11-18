
from app.api.operaciones.excepciones import ConductorNoExiste, PlacaNoExiste
from app.api.operaciones.schemas import NuevaProgramacion
from fastapi import APIRouter, Depends, HTTPException

from app.api.operaciones.services.programacion_service import ProgramacionService


router = APIRouter(prefix="/api/operaciones", tags=["operaciones"])


@router.get("/programaciones")
def get_lista_programaciones(servicio: ProgramacionService = Depends()):
    return servicio.lista_flota_programada()


@router.post("/programaciones")
def post_nueva_programacion(
    datos: NuevaProgramacion,
    servicio: ProgramacionService = Depends()
):
    try:
        return servicio.registrar_nueva_programacion(datos)

    except (PlacaNoExiste, ConductorNoExiste) as e:
        raise HTTPException(status_code=400, detail=str(e))

    

@router.get("/programaciones/{placa}")
def get_nueva_programacion(
    placa: str,
    servicio: ProgramacionService = Depends()
):
    return servicio.registrar_nueva_programacion(placa)
    