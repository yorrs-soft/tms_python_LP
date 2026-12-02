from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Literal, Optional

from Modulos.finanzas.finanzas_dto import AbonoRegistradoDTO, EstadoCobro


@dataclass
class FacturaDTO:
    id_factura: int
    numero_factura: str
    ruc: str
    razon_social:str
    fecha_emision: date
    monto_total: Decimal
    detraccion: str
    id_usuario: int
    fecha_registro: Optional[datetime]
    total_cobrado: float
    
    @classmethod
    def desde_sql(cls, data: dict):
        registro = data["fecha_registro"]
        return cls(
            id_factura=int(data["id_factura"]),
            numero_factura=data["numero_factura"],
            ruc=data["ruc"],
            razon_social=data["razon_social"],
            fecha_emision=date.fromisoformat(data["fecha_emision"]),
            monto_total=Decimal(str(data["monto_total"])),
            detraccion=data["detraccion"],
            id_usuario=int(data["id_usuario"]),
            fecha_registro=datetime.fromisoformat(registro) if registro else None,
            total_cobrado= float(data['total_cobrado']),
        )

    @property
    def fecha_formateada(self):
        return format(self.fecha_emision, '%d-%m-%Y')

    @property
    def monto_visual(self):
        return format(self.monto_total, '0,.2f')

    @property
    def status_cobrado(self):
        return 'OK' if self.total_cobrado > 0 else 'NO'


# @dataclass
# class FacturaDetalleDTO:
#     factura: FacturaDTO
#     viajes: list[ViajeFacturaDTO]
#     abonos: list[AbonoRegistradoDTO]

#     @classmethod
#     def desde_sql(cls, data: dict):
#         return cls(
#             factura=FacturaDTO.desde_sql(data),
#             viajes=[ViajeFacturaDTO.desde_sql(viaje) for viaje in data["viajes"]],
#             abonos=[AbonoRegistradoDTO.desde_sql(abono) for abono in data["abonos"]],
#         )




@dataclass
class ViajesPendientesFacturaDTO:
    codigo_viaje: int
    guias: str
    flete: float
    
    @classmethod
    def desde_sql(cls, data: dict):
        return cls(
            codigo_viaje=int(data["codigo_viaje"]),
            flete=float(data["monto_flete"]),
            guias=data["n_guias"],
        )   

    @property
    def get_monto_visual(self):
        return format(self.flete, '0,.2f')