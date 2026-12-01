# router.py


from app.api.unidades.service import UnidadesService
from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(prefix="/api/unidades", tags=["unidades"])

@router.get("/")
def lista_total_unidades(servicio: UnidadesService = Depends()):
    return servicio.lista_total_unidades()

