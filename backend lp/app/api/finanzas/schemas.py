from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator
from typing_extensions import Self

IdPositivo = Annotated[int, Field(gt=0)]
Importe = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]
Ruc = Annotated[str, StringConstraints(pattern=r"^[0-9]{11}$")]
NumeroFactura = Annotated[
    str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1, max_length=15)
]
EstadoCobro = Literal["PENDIENTE", "PARCIAL", "COBRADO"]


class ViajeFactura(BaseModel):
    codigo_viaje: IdPositivo
    importe: Importe


class NuevaFactura(BaseModel):
    fecha_emision: date
    fecha_vcto: date
    numero_factura: NumeroFactura
    ruc: Ruc
    monto_total: Importe
    # detraccion: Literal["SI", "NO"] = "NO"
    detraccion: int=4
    id_usuario: IdPositivo
    viajes: list[ViajeFactura] = Field(min_length=1)

    @model_validator(mode="after")
    def validar_factura(self) -> Self:
        if self.fecha_vcto < self.fecha_emision:
            raise ValueError("El vencimiento no puede ser anterior a la emisión.")

        codigos = {viaje.codigo_viaje for viaje in self.viajes}
        if len(codigos) != len(self.viajes):
            raise ValueError("Los códigos de viaje no pueden repetirse.")

        return self


class FacturaCreada(BaseModel):
    id_factura: int
    numero_factura: str
    viajes: list[ViajeFactura]
    message: str
   
class NuevoAbono(BaseModel):
    fecha_abono: date
    monto_cobrado: Importe
    id_usuario: IdPositivo


class AbonoRegistrado(BaseModel):
    id_finanzas: int
    fecha_abono: date
    monto_cobrado: Decimal
    estado_cobro: EstadoCobro
    id_usuario: int
    fecha_registro: datetime
    id_cobro: int | None = None
    monto_detraccion: Decimal = Decimal("0.00")
    ajuste: Decimal = Decimal("0.00")
    concepto_ajuste: str | None = None
    medio_pago: Literal["BANCO", "EFECTIVO"] | None = None
    moneda: str | None = None
    id_banco: int | None = None
    banco: str | None = None
    numero_operacion: str | None = None
    referencia_voucher: str | None = None


class ResumenCobro(BaseModel):
    total_cobrado: Decimal
    saldo_pendiente: Decimal
    estado_cobro: EstadoCobro


class AbonoCreado(ResumenCobro):
    id_finanzas: int
    id_factura: int
    message: str


class FacturaListado(BaseModel):
    id_factura: int
    numero_factura: str
    ruc: str
    razon_social: str
    fecha_emision: date
    monto_total: Decimal
    detraccion: str
    id_usuario: int
    fecha_registro: datetime | None
    total_cobrado: Decimal
    estado_cobro:str


class FacturaDetalle(FacturaListado):
    viajes: list[ViajeFactura]
    abonos: list[AbonoRegistrado]



class GuiaParaFacturar(BaseModel):
    id_guia: int
    tipo_guia: Literal["09", "31"]
    serie: str
    correlativa: str
    ruta_imagen: str | None


class ViajePendienteFactura(BaseModel):
    codigo_viaje: int
    fecha_programacion: date | None
    tracto: str | None
    acoplado: str | None
    origen: str | None
    destino: str | None
    detalle: str | None
    monto_flete: Decimal
    n_guias: str
    razon_social: str


class FinanzasListado(BaseModel):
    id_finanzas: int | None
    id_factura:int
    numero_factura: str
    fecha_emision: date
    fecha_vcto: date
    ruc: str
    razon_social:str
    total_factura: Decimal
    total_cobrado: Decimal
    saldo: Decimal
    status_factura: Decimal
    dias_vcto:int
    estado_cobro: Literal["PENDIENTE", "PARCIAL", "COBRADO"]


class ClienteParaFactura(BaseModel):
    ruc: str
    razon_social: str
    direccion: str | None
    diasCredito: int | None


class ViajesPendientesRespuesta(BaseModel):
    viajes: list[ViajePendienteFactura]
    valor_ruc: ClienteParaFactura


ImporteCobro = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
ImporteDetraccion = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]
AjusteCobro = Annotated[Decimal, Field(max_digits=10, decimal_places=2)]
NumeroOperacion = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
ReferenciaVoucher = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=512)]
ConceptoAjuste = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]


class BancoListado(BaseModel):
    id_banco: int
    nombre: str


class AplicacionCobro(BaseModel):
    id_factura: IdPositivo
    monto_cobrado: Importe
    monto_detraccion: ImporteDetraccion = Decimal("0.00")
    ajuste: AjusteCobro = Decimal("0.00")
    concepto_ajuste: ConceptoAjuste | None = None


class NuevoCobro(BaseModel):
    ruc: Ruc
    fecha_operacion: date
    moneda: Literal["PEN", "SOL"] = "PEN"
    medio_pago: Literal["BANCO", "EFECTIVO"]
    id_banco: IdPositivo | None = None
    numero_operacion: NumeroOperacion | None = None
    monto_recibido: ImporteCobro
    referencia_voucher: ReferenciaVoucher | None = None
    id_usuario: IdPositivo
    facturas: list[AplicacionCobro] = Field(min_length=1)


class AplicacionCobroCreada(ResumenCobro):
    id_finanzas: int
    id_factura: int
    monto_cobrado: Decimal
    monto_detraccion: Decimal
    ajuste: Decimal
    total_neto: Decimal


class CobroCreado(BaseModel):
    id_cobro: int
    monto_recibido: Decimal
    abonos: list[AplicacionCobroCreada]
    message: str
