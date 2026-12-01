from datetime import date

from pydantic import BaseModel, Field


class NuevaProgramacion(BaseModel):
    ruc: str = Field(min_length=1, max_length=15)
    fechaProgramacion: date
    tracto: str = Field(min_length=1, max_length=15)
    acoplado: str = Field(min_length=1, max_length=15)
    idConductor: str = Field(min_length=1, max_length=10)
    origen: str = Field(min_length=1, max_length=100)
    destino: str = Field(min_length=1, max_length=100)
    detalle: str = Field(min_length=1, max_length=155)
    montoFlete: float = Field(ge=0)
    usuario: int


class CambioEstado(BaseModel):
    codigo_viaje: int
    estado_anterior: str = Field(min_length=1, max_length=45)
    estado: int
