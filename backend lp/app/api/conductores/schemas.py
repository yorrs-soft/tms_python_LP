from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class ConductorDatos(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    tipo_documento: str = Field(min_length=1, max_length=2)
    nombres: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    licencia: str = Field(min_length=1, max_length=15)
    categoria_licencia: str = Field(min_length=1, max_length=15)
    vcto_licencia: date = Field(ge=date(1000, 1, 1))
    estado_disponibilidad: str = Field(min_length=1, max_length=45)


class ConductorIn(ConductorDatos):
    dni_conductor: str = Field(min_length=1, max_length=10, pattern=r"^[A-Za-z0-9-]+$")
