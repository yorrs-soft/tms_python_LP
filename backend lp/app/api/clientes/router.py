
from app.api.clientes.excepciones import RucConProgramacion, RucNoExiste
from fastapi import APIRouter, Depends, HTTPException
from app.api.clientes.service import ClientesService
from app.api.operaciones.programacion_service import ProgramacionService


router = APIRouter(prefix="/api/clientes", tags=["clientes"])

@router.get("/")
def get_lista_programaciones(servicio: ProgramacionService = Depends()):
    return servicio.lista_flota_programada()


@router.get("/{ruc}")
def buscar_razon_social(
    ruc:str,
    servicio: ClientesService = Depends()
):
    try:
        return servicio.buscar_razon_social(ruc)

    except RucNoExiste as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{ruc}")
def eliminar_ruc(
    ruc:str,
    servicio: ClientesService = Depends()
):
    try:
        return servicio.eliminar_cliente(ruc)

    except RucNoExiste as e:
        raise HTTPException(status_code=400, detail=str(e))

    except RucConProgramacion as e:
        raise HTTPException(status_code=409, detail=str(e))








