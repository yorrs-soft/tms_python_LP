from pydantic import BaseModel, Field


class ClienteIn(BaseModel):
    ruc: str = Field(min_length=1, max_length=15)
    razonSocial: str = Field(min_length=1, max_length=255)
    direccion: str = Field(min_length=1, max_length=255)
    diasCredito: int = Field(ge=0)
