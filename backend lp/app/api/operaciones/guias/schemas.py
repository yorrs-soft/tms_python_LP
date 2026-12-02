from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints


TipoGuia = Literal["09", "31"]
Serie = Annotated[
    str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1, max_length=10),
]
Correlativa = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=15),
]
RutaImagen = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]


class DatosGuia(BaseModel):
    tipo_guia: TipoGuia
    serie: Serie
    correlativa: Correlativa
    ruta_imagen: RutaImagen | None = None


class NuevaGuia(DatosGuia):
    usuario: Annotated[int, Field(gt=0)]


class NuevasGuias(BaseModel):
    usuario: Annotated[int, Field(gt=0)]
    guias: Annotated[list[DatosGuia], Field(min_length=1)]


class GuiaRegistrada(BaseModel):
    id_guia: int
    codigo_viaje: int
    tipo_guia: TipoGuia
    serie: str
    correlativa: str
    ruta_imagen: str | None
    recibida: str
    fecha_recibida: datetime | None
    usuario: int
