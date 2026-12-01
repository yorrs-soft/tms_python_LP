from app.api.clientes.excepciones import RucNoExiste
from app.api.operaciones.excepciones import (
    ConductorNoExiste,
    EstadoDesactualizado,
    EstadoNoExiste,
    IdNoExiste,
    PlacaNoExiste,
    UsuarioNoExiste,
    ViajeConEstado,
    ViajeFacturado,
)
from app.api.operaciones.programacion_service import ProgramacionService
from app.api.operaciones.schemas import CambioEstado, NuevaProgramacion
from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(prefix="/api/operaciones", tags=["operaciones"])


@router.get("/programacion")
def get_lista_programaciones(servicio: ProgramacionService = Depends()):
    return servicio.lista_flota_programada()


@router.post("/programacion")
def post_nueva_programacion(
    datos: NuevaProgramacion,
    servicio: ProgramacionService = Depends(),
):
    try:
        return servicio.registrar_nueva_programacion(datos)
    except (PlacaNoExiste, ConductorNoExiste, RucNoExiste, UsuarioNoExiste) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/programacion/{id_viaje}")
def get_programacion(id_viaje: int, servicio: ProgramacionService = Depends()):
    try:
        return servicio.obtener_viaje(id_viaje)
    except IdNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.put("/programacion/{id_viaje}")
def actualizar_programacion(
    id_viaje: int,
    datos: NuevaProgramacion,
    servicio: ProgramacionService = Depends(),
):
    try:
        return servicio.actualizar_programacion(id_viaje, datos)
    except IdNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except (PlacaNoExiste, ConductorNoExiste, RucNoExiste, UsuarioNoExiste) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except (ViajeConEstado, ViajeFacturado) as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.delete("/programacion/{id_viaje}")
def eliminar_viaje_programacion(id_viaje: int, servicio: ProgramacionService = Depends()):
    try:
        return servicio.eliminar_viaje(id_viaje)
    except IdNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except (ViajeConEstado, ViajeFacturado) as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.get("/monitoreo")
def listar_monitoreo(servicio: ProgramacionService = Depends()):
    return servicio.listar_monitoreo()


@router.get("/estados")
def listar_estados(servicio: ProgramacionService = Depends()):
    return servicio.listar_estados()


@router.put("/estados")
def cambiar_estado(datos: CambioEstado, servicio: ProgramacionService = Depends()):
    try:
        return servicio.cambiar_estado(datos)
    except IdNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except EstadoNoExiste as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except EstadoDesactualizado as exc:
        raise HTTPException(status_code=409, detail=str(exc))
