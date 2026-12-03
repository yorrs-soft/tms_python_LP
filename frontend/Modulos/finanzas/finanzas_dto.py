from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Literal


EstadoCobro = Literal["PENDIENTE", "PARCIAL", "COBRADO"]


@dataclass
class FinanzasDTO:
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
    estado_cobro: EstadoCobro
    
    @classmethod
    def desde_sql(cls, data: dict):
        id_finanzas = data["id_finanzas"]
    
        return cls(
            id_finanzas=int(id_finanzas) if id_finanzas is not None else None,
            id_factura=int(data["id_factura"]),
            numero_factura=data["numero_factura"],
            fecha_emision=date.fromisoformat(data["fecha_emision"]),
            fecha_vcto=date.fromisoformat(data["fecha_vcto"]),
            ruc=data["ruc"],
            razon_social=data["razon_social"],
            total_factura=Decimal(str(data["total_factura"])),
            total_cobrado=Decimal(str(data["total_cobrado"])),
            saldo=Decimal(str(data["saldo"])),
            status_factura= Decimal(data['status_factura']),
            dias_vcto= data['dias_vcto'],
            estado_cobro=data["estado_cobro"]
        )

    @property
    def fecha_formateada_emision(self):
        return format(self.fecha_emision, '%d-%m-%Y')

    @property
    def fecha_formateada_vcto(self):
        return format(self.fecha_vcto, '%d-%m-%Y')

    @property
    def total_factura_visual(self):
        return format(self.total_factura, '0,.2f')

    @property
    def total_cobrado_visual(self):
        return format(self.total_cobrado, '0,.2f')

    @property
    def total_saldo_visual(self):
        return format(self.saldo, '0,.2f')


@dataclass
class FacturasPendientesDTO:
    id_finanzas: int | None
    id_factura:int
    numero_factura: str
    total_factura: Decimal
    total_cobrado: Decimal
    saldo: Decimal
    detraccion:int
    monto_detraccion:Decimal
    # ajuste: Decimal
    descuentos: Decimal = Decimal('0.0')  

    @classmethod
    def desde_sql(cls, data: dict):
        id_finanzas = data["id_finanzas"]

        return cls(
            id_factura=int(data["id_factura"]),
            id_finanzas=int(id_finanzas) if id_finanzas is not None else None,
            numero_factura=data["numero_factura"],
            total_factura=Decimal(str(data["total_factura"])),
            total_cobrado=Decimal(str(data["total_cobrado"])),
            saldo=Decimal(str(data["saldo"])),
            monto_detraccion=Decimal(str(data["monto_detraccion"])),
            detraccion= int(data['detraccion'])
        )

    @property
    def fecha_formateada_emision(self):
        return format(self.fecha_emision, '%d-%m-%Y')

    @property
    def fecha_formateada_vcto(self):
        return format(self.fecha_vcto, '%d-%m-%Y')

    @property
    def total_factura_visual(self):
        return format(self.total_factura, '0,.2f')

    @property
    def total_cobrado_visual(self):
        return format(self.total_cobrado, '0,.2f')

    @property
    def total_saldo_visual(self):
        return format(self.saldo, '0,.2f')

# @dataclass
# class NuevoAbonoDTO:
#     fecha_abono: date
#     monto_cobrado: Decimal
#     id_usuario: int

#     def a_json(self) -> dict:
#         return {
#             "fecha_abono": self.fecha_abono.isoformat(),
#             "monto_cobrado": format(self.monto_cobrado, "f"),
#             "id_usuario": self.id_usuario,
#         }


# @dataclass
# class AbonoRegistradoDTO:
#     id_finanzas: int
#     fecha_abono: date
#     monto_cobrado: Decimal
#     estado_cobro: EstadoCobro
#     id_usuario: int
#     fecha_registro: datetime

#     @classmethod
#     def desde_sql(cls, data: dict):
#         return cls(
#             id_finanzas=int(data["id_finanzas"]),
#             fecha_abono=date.fromisoformat(data["fecha_abono"]),
#             monto_cobrado=Decimal(str(data["monto_cobrado"])),
#             estado_cobro=data["estado_cobro"],
#             id_usuario=int(data["id_usuario"]),
#             fecha_registro=datetime.fromisoformat(data["fecha_registro"]),
#         )


# @dataclass
# class AbonoCreadoDTO:
#     id_finanzas: int
#     id_factura: int
#     total_cobrado: Decimal
#     saldo_pendiente: Decimal
#     estado_cobro: EstadoCobro
#     message: str

#     @classmethod
#     def desde_sql(cls, data: dict):
#         return cls(
#             id_finanzas=int(data["id_finanzas"]),
#             id_factura=int(data["id_factura"]),
#             total_cobrado=Decimal(str(data["total_cobrado"])),
#             saldo_pendiente=Decimal(str(data["saldo_pendiente"])),
#             estado_cobro=data["estado_cobro"],
#             message=data["message"],
#         )
