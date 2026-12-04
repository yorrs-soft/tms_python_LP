from fastapi import APIRouter, Depends, HTTPException

from app.api.conductores.excepciones import DniConProgramacion, DniDuplicado, DniNoExiste
from app.api.conductores.schemas import ConductorDatos, ConductorIn
from app.api.conductores.service import ConductoresService


router = APIRouter(prefix="/api/conductores", tags=["conductores"])


@router.get("/")
def listar_conductores(servicio: ConductoresService = Depends()):
    return servicio.listar()


@router.get("/buscar")
def buscar_conductores(filtro: str = "", servicio: ConductoresService = Depends()):
    return servicio.listar(filtro)


@router.get("/{dni}")
def obtener_conductor(dni: str, servicio: ConductoresService = Depends()):
    try:
        return servicio.obtener(dni)
    except DniNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/")
def crear_conductor(datos: ConductorIn, servicio: ConductoresService = Depends()):
    try:
        return servicio.crear(datos)
    except DniDuplicado as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.put("/{dni}")
def actualizar_conductor(dni: str, datos: ConductorDatos, servicio: ConductoresService = Depends()):
    try:
        return servicio.actualizar(dni, datos)
    except DniNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.delete("/{dni}")
def eliminar_conductor(dni: str, servicio: ConductoresService = Depends()):
    try:
        return servicio.eliminar(dni)
    except DniNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except DniConProgramacion as exc:
        raise HTTPException(status_code=409, detail=str(exc))
