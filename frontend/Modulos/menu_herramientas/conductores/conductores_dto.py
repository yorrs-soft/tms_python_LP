from dataclasses import dataclass
from datetime import date


@dataclass
class ConductoresDTO:
    dni_conductor: str
    tipo_documento: str
    nombres: str
    apellidos: str
    licencia: str
    categoria_licencia: str
    vcto_licencia: str
    estado_disponibilidad: str

    @classmethod
    def desde_sql(cls, data: dict):
        return cls(
            dni_conductor=data['dni_conductor'],
            tipo_documento=data['tipo_documento'],
            nombres=data['nombres'],
            apellidos=data['apellidos'],
            licencia=data['licencia'],
            categoria_licencia=data['categoria_licencia'],
            vcto_licencia=data['vcto_licencia'],
            estado_disponibilidad=data['estado_disponibilidad'],
        )

    def licencia_vencida(self):
        return date.fromisoformat(self.vcto_licencia) < date.today()
