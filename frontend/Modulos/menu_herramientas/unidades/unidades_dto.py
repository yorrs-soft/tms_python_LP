from datetime import datetime, date

from dataclasses import dataclass


@dataclass
class UnidadesDTO:
    placa: str
    tipo:str
    capacidad_carga:int
    configuracion_vehicular:str
    certificado_vehicular:str
    fecha_soat: date
    fecha_revision_tecnica:date
    estado_soat:str
    estado_revision_tecnica:str
        
    @classmethod
    def desde_sql(cls, data:dict):
        return cls(
            placa=data['placa'],
            tipo=data['tipo'],
            capacidad_carga = int(data['capacidad_carga']),
            configuracion_vehicular = data['configuracion_vehicular'],
            certificado_vehicular = data['certificado_vehicular'],
            fecha_soat = date.fromisoformat(data['fecha_soat']),
            fecha_revision_tecnica = date.fromisoformat(data['fecha_revision_tecnica']),
            estado_soat= data['estado_soat'],
            estado_revision_tecnica= data['estado_revision_tecnica'],
     )


    @property
    def get_fecha_soat_formateada(self):
        return format(self.fecha_soat, '%d-%m-%Y')

    @property
    def get_fecha_soat_revision_formateada(self):
        return format(self.fecha_revision_tecnica, '%d-%m-%Y')

