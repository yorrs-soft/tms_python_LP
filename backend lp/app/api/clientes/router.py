from app.api.clientes.excepciones import RucConProgramacion, RucDuplicado, RucNoExiste
from app.api.clientes.schemas import ClienteIn
from app.api.clientes.service import ClientesService
from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(prefix="/api/clientes", tags=["clientes"])


@router.get("")
@router.get("/")
def listar_clientes(servicio: ClientesService = Depends()):
    return servicio.listar()


@router.get("/buscar")
def buscar_clientes(filtro: str = "", servicio: ClientesService = Depends()):
    return servicio.listar(filtro)


@router.get("/{ruc}")
def buscar_razon_social(ruc: str, servicio: ClientesService = Depends()):
    try:
        return servicio.buscar_razon_social(ruc)
    except RucNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("")
@router.post("/")
def crear_cliente(datos: ClienteIn, servicio: ClientesService = Depends()):
    try:
        return servicio.crear(datos)
    except RucDuplicado as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.put("/{ruc}")
def actualizar_cliente(ruc: str, datos: ClienteIn, servicio: ClientesService = Depends()):
    try:
        return servicio.actualizar(ruc, datos)
    except RucNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.delete("/{ruc}")
def eliminar_cliente(ruc: str, servicio: ClientesService = Depends()):
    try:
        return servicio.eliminar_cliente(ruc)
    except RucNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except RucConProgramacion as exc:
        raise HTTPException(status_code=409, detail=str(exc))
