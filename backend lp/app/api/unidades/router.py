from app.api.unidades.excepciones import PlacaDuplicada, PlacaEnProgramacion, PlacaNoExiste
from app.api.unidades.schemas import UnidadDatos, UnidadIn
from app.api.unidades.service import UnidadesService
from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(prefix="/api/unidades", tags=["unidades"])


@router.get("")
@router.get("/")
def listar_unidades(servicio: UnidadesService = Depends()):
    return servicio.listar()


@router.get("/{placa}")
def obtener_unidad(placa: str, servicio: UnidadesService = Depends()):
    try:
        return servicio.obtener(placa)
    except PlacaNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("")
@router.post("/")
def crear_unidad(datos: UnidadIn, servicio: UnidadesService = Depends()):
    try:
        return servicio.crear(datos)
    except PlacaDuplicada as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.put("/{placa}")
def actualizar_unidad(placa: str, datos: UnidadDatos, servicio: UnidadesService = Depends()):
    try:
        return servicio.actualizar(placa, datos)
    except PlacaNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.delete("/{placa}")
def eliminar_unidad(placa: str, servicio: UnidadesService = Depends()):
    try:
        return servicio.eliminar(placa)
    except PlacaNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except PlacaEnProgramacion as exc:
        raise HTTPException(status_code=409, detail=str(exc))
