
from datetime import date
from typing import Literal

from pydantic import BaseModel

EstadoProgramacion = Literal[1, 2, 3, 4]

class NuevaProgramacion(BaseModel):
	ruc:str
	fechaProgramacion:date
	tracto:str
	acoplado:str
	idConductor:str
	origen:str
	destino:str
	detalle:str
	montoFlete:float
	usuario: str


class CambioEstado(BaseModel):
    codigo_viaje: str
    estado_anterior: EstadoProgramacion
    estado: EstadoProgramacion


class NuevaIncidencia(BaseModel):
	codigo_viaje:int
	mensaje:str
	usuario:int