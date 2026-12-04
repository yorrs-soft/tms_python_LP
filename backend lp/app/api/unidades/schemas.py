from datetime import date

from pydantic import BaseModel, Field


class UnidadIn(BaseModel):
    placa: str = Field(min_length=1, max_length=15)
    tipo: str = Field(min_length=1, max_length=25)
    capacidad_carga: int = Field(ge=0)
    configuracion_vehicular: str = Field(min_length=1, max_length=15)
    certificado_vehicular: str = Field(min_length=1, max_length=25)
    fecha_soat: date | None = None
    fecha_revision_tecnica: date | None = None
    usuario:int

class UnidadDatos(BaseModel):
    tipo: str = Field(min_length=1, max_length=25)
    capacidad_carga: int = Field(ge=0)
    configuracion_vehicular: str = Field(min_length=1, max_length=15)
    certificado_vehicular: str = Field(min_length=1, max_length=25)
    fecha_soat: date | None = None
    fecha_revision_tecnica: date | None = None
