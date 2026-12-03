from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status

from .excepciones import (
    EstadoNoCorresponde,
    GuiaDuplicada,
    GuiaNoExiste,
    ReferenciaGuiaNoExiste,
    UltimaGuiaDeViajeFacturado,
    ViajeNoExiste,
)
from .schemas import DatosGuia, GuiaRegistrada, NuevaGuia, NuevasGuias
from .service import GuiasService


router = APIRouter(prefix="/programacion/{codigo_viaje}/guias")
IdRuta = Annotated[int, Path(gt=0)]
ServicioGuias = Annotated[GuiasService, Depends()]


@router.get("", response_model=list[GuiaRegistrada])
def listar_guias(codigo_viaje: IdRuta, servicio: ServicioGuias):
    try:
        return servicio.listar_guias(codigo_viaje)
    except ViajeNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{id_guia}", response_model=GuiaRegistrada)
def obtener_guia(codigo_viaje: IdRuta, id_guia: IdRuta, servicio: ServicioGuias):
    try:
        return servicio.obtener_guia(codigo_viaje, id_guia)
    except GuiaNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "", 
    status_code=status.HTTP_201_CREATED,
    # response_model=list[GuiaRegistrada],
)
def registrar_guia(
    # codigo_viaje: IdRuta, datos: NuevasGuias | NuevaGuia, servicio: ServicioGuias,
    codigo_viaje: IdRuta, datos: NuevasGuias, servicio: ServicioGuias,
):
    try:
       return servicio.registrar_guia(codigo_viaje, datos)
    except ReferenciaGuiaNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (GuiaDuplicada, EstadoNoCorresponde ) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.put("/{id_guia}", status_code=status.HTTP_204_NO_CONTENT)
def actualizar_guia(
    codigo_viaje: IdRuta, id_guia: IdRuta, datos: DatosGuia, servicio: ServicioGuias,
) -> None:
    try:
        servicio.actualizar_guia(codigo_viaje, id_guia, datos)
    except GuiaNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except GuiaDuplicada as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.delete("/{id_guia}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_guia(codigo_viaje: IdRuta, id_guia: IdRuta, servicio: ServicioGuias) -> None:
    try:
        servicio.eliminar_guia(codigo_viaje, id_guia)
    except (ViajeNoExiste, GuiaNoExiste) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except UltimaGuiaDeViajeFacturado as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
