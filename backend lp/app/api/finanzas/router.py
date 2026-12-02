from fastapi import APIRouter, Depends, HTTPException, Path, Query, status

from app.api.clientes.excepciones import RucNoExiste

from .excepciones import (
    AbonoSuperaSaldo,
    FacturaDuplicada,
    FacturaNoExiste,
    MontoFacturaNoCoincide,
    UsuarioNoExiste,
    ViajesDeOtroCliente,
    ViajesNoExisten,
    ViajesYaFacturados,
)
from .schemas import (
    AbonoCreado,
    FacturaCreada,
    FacturaDetalle,
    FacturaListado,
    FinanzasListado,
    NuevaFactura,
    NuevoAbono,
    ViajePendienteFactura,
)
from .service import FinanzasService

router = APIRouter(prefix="/api/finanzas", tags=["finanzas"])


# FINANZAS ----------------------------
# -------------------------------------
# ok --
@router.get("/", response_model=list[FinanzasListado])
def listar_facturas_finanzas( servicio: FinanzasService = Depends()):
    return servicio.listar_facturas_finanzas()

# ok --
@router.get("/facturas-pendientes/{ruc}", response_model=list[FinanzasListado])
def listar_facturas_finanzas_pendientes( 
    ruc:str, 
    servicio: FinanzasService = Depends()
    ):
    return servicio.listar_facturas_finanzas_pendientes(ruc)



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



 # FACTURAS VENTAS ---------------------
 # -------------------------------------

# ok --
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
    except MontoFacturaNoCoincide as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ViajesYaFacturados as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
   

# ok --
@router.get("/facturas", response_model=list[FacturaListado])
def listar_facturas( servicio: FinanzasService = Depends()):
    return servicio.listar_facturas()


@router.get("/facturas/{id_factura}", response_model=FacturaDetalle)
def obtener_factura(
    id_factura: int = Path(gt=0),
    servicio: FinanzasService = Depends(),
):
    try:
        return servicio.obtener_factura(id_factura)
    except FacturaNoExiste as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


# ok ---
@router.get("/viajes-pendientes", 
    response_model=list[ViajePendienteFactura]
    )
def listar_viajes_pendientes(
    ruc: str = Query(pattern=r"^[0-9]{11}$"),
    servicio: FinanzasService = Depends(),
):  
    try:
        return servicio.listar_viajes_pendientes(ruc)
    except (RucNoExiste) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
