from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Literal


EstadoCobro = Literal["PENDIENTE", "PARCIAL", "COBRADO"]


@dataclass
class NuevoAbonoDTO:
    fecha_abono: date
    monto_cobrado: Decimal
    id_usuario: int

    def a_json(self) -> dict:
        return {
            "fecha_abono": self.fecha_abono.isoformat(),
            "monto_cobrado": format(self.monto_cobrado, "f"),
            "id_usuario": self.id_usuario,
        }


@dataclass
class AbonoRegistradoDTO:
    id_finanzas: int
    fecha_abono: date
    monto_cobrado: Decimal
    estado_cobro: EstadoCobro
    id_usuario: int
    fecha_registro: datetime

    @classmethod
    def desde_sql(cls, data: dict):
        return cls(
            id_finanzas=int(data["id_finanzas"]),
            fecha_abono=date.fromisoformat(data["fecha_abono"]),
            monto_cobrado=Decimal(str(data["monto_cobrado"])),
            estado_cobro=data["estado_cobro"],
            id_usuario=int(data["id_usuario"]),
            fecha_registro=datetime.fromisoformat(data["fecha_registro"]),
        )


@dataclass
class AbonoCreadoDTO:
    id_finanzas: int
    id_factura: int
    total_cobrado: Decimal
    saldo_pendiente: Decimal
    estado_cobro: EstadoCobro
    message: str

    @classmethod
    def desde_sql(cls, data: dict):
        return cls(
            id_finanzas=int(data["id_finanzas"]),
            id_factura=int(data["id_factura"]),
            total_cobrado=Decimal(str(data["total_cobrado"])),
            saldo_pendiente=Decimal(str(data["saldo_pendiente"])),
            estado_cobro=data["estado_cobro"],
            message=data["message"],
        )
