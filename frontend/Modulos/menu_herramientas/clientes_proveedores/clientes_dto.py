

from dataclasses import dataclass


@dataclass
class ClientesDTO:
    ruc: str
    razon_social:str
    direccion:str
    diasCredito:int
        
    @classmethod
    def desde_sql(cls, data:dict):
        return cls(
            ruc=data['ruc'],
            razon_social=data['razon_social'],
            direccion = data['direccion'],
            diasCredito = int(data['diasCredito']),
     )

