
from datetime import date

from pydantic import BaseModel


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



