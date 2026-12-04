
from app.api.clientes.excepciones import RucNoExiste
from app.api.operaciones.excepciones import (
        ConductorNoExiste,
        GuiasNoCargadas, 
        IdNoExiste,
        PlacaNoExiste, 
        RevisionTecnicaVencida, 
        SoatVencido, ViajeConEstado, ViajeFacturado)
from app.api.operaciones.schemas import (
    CambioEstado,
    ImportarProgramaciones,
    NuevaIncidencia,
    NuevaProgramacion,
)
from fastapi import APIRouter, Depends, HTTPException
from app.api.operaciones.guias.router import router as router_guias

from app.api.operaciones.programacion_service import ProgramacionService

router = APIRouter(prefix="/api/operaciones", tags=["operaciones"])
router.include_router(router_guias)


@router.get("/programacion")
def get_lista_programaciones(servicio: ProgramacionService = Depends()):
    return servicio.lista_flota_programada()


@router.get("/monitoreo")
def get_lista_monitoreo(servicio: ProgramacionService = Depends()):
    return servicio.lista_flota_monitoreo()


@router.post("/programacion")
def post_nueva_programacion(
    datos: NuevaProgramacion,
    servicio: ProgramacionService = Depends()
):
    try:
        return servicio.registrar_nueva_programacion(datos)
    
    except (PlacaNoExiste, ConductorNoExiste, RucNoExiste) as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    except (SoatVencido, RevisionTecnicaVencida) as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/programacion/importar", status_code=201)
def importar_programaciones(
    datos: ImportarProgramaciones,
    servicio: ProgramacionService = Depends(),
):
    try:
        return servicio.importar_programaciones(datos)
    except (PlacaNoExiste, ConductorNoExiste, RucNoExiste) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except (SoatVencido, RevisionTecnicaVencida) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.delete("/programacion/{id_viaje}")
async def eliminar_viaje_programacion(id_viaje:int, servicio: ProgramacionService=Depends()):
    try:
        return servicio.eliminar_viaje(id_viaje)

    except IdNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except (ViajeConEstado, ViajeFacturado) as exc:
        raise HTTPException(status_code=409, detail=str(exc))



@router.get("/estados")
def get_lista_estados(servicio: ProgramacionService = Depends()):
    return servicio.lista_estados_programacion()



@router.put("/estados")
def cambio_de_estado_programacion(
    datos:CambioEstado,
    servicio: ProgramacionService = Depends()):
    try:
        return servicio.guardar_cambio_estado(datos)
    
    except (IdNoExiste) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    except (ViajeConEstado, GuiasNoCargadas) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc



@router.post("/incidencias")
def agregar_incidencia_viaje(
    datos:NuevaIncidencia,
    servicio: ProgramacionService = Depends()):
    try:
        return servicio.agregar_incidencia(datos)
    
    except (IdNoExiste) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
