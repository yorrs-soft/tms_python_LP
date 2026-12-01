from fastapi import APIRouter, Depends, HTTPException, Path, Query, status

from .excepciones import (
    AbonoSuperaSaldo,
    FacturaDuplicada,
    FacturaNoExiste,
    UsuarioNoExiste,
    ViajesDeOtroCliente,
    ViajesNoExisten,
)
from .schemas import (
    AbonoCreado,
    FacturaCreada,
    FacturaDetalle,
    FacturaListado,
    NuevaFactura,
    NuevoAbono,
)
from .service import FinanzasService

router = APIRouter(prefix="/api/finanzas", tags=["finanzas"])


@router.post("/facturas", response_model=FacturaCreada,
     status_code=status.HTTP_201_CREATED,
)
def registrar_factura(
    datos: NuevaFactura,
    servicio: FinanzasService = Depends(),
):
    try:
        return servicio.registrar_factura(datos)
    except (UsuarioNoExiste, ViajesNoExisten) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (FacturaDuplicada, ViajesDeOtroCliente) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/facturas", response_model=list[FacturaListado])
def listar_facturas(
    ruc: str | None = Query(default=None, pattern=r"^[0-9]{11}$"),
    limite: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    servicio: FinanzasService = Depends(),
):
    return servicio.listar_facturas(ruc, limite, offset)


@router.get("/facturas/{id_factura}", response_model=FacturaDetalle)
def obtener_factura(
    id_factura: int = Path(gt=0),
    servicio: FinanzasService = Depends(),
):
    try:
        return servicio.obtener_factura(id_factura)
    except FacturaNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/facturas/{id_factura}/abonos",
    response_model=AbonoCreado,
    status_code=status.HTTP_201_CREATED,
)
def registrar_abono(
    datos: NuevoAbono,
    id_factura: int = Path(gt=0),
    servicio: FinanzasService = Depends(),
):
    try:
        return servicio.registrar_abono(id_factura, datos)
    except (FacturaNoExiste, UsuarioNoExiste) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AbonoSuperaSaldo as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
