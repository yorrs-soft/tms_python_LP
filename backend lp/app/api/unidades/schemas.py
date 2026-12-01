

from pydantic import BaseModel


class DataUnidades(BaseModel):
	placa:str
	tipo:str
	id_empresa:int
	