

from dataclasses import dataclass


@dataclass
class ClientesDTO:
    ruc: str
    razonSocial:str
    direccion:str
    diasCredito:str
        
    @classmethod
    def desde_sql(cls, data:dict):
        return cls(
            ruc=data['ruc'],
            razonSocial=data['razonSocial'],
            direccion = data['direccion'],
            diasCredito = data['diasCredito'],
     )

