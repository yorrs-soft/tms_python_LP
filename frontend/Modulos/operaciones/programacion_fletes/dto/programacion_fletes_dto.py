

from dataclasses import dataclass
from datetime import date, datetime


@dataclass
class ProgramacionFletesDTO:
    id_viaje: str
    fecha_programacion: date
    razon_social:str
    tracto:str
    acoplado:str
    conductor: str
    dni_conductor:str
    origen: str
    destino: str
    flete: float
    estado_flete: str
    ruc: str
    facturado: str
    numero_factura:str
    detalle: str

    @classmethod
    def desde_sql(cls, data:dict):
        return cls(
            id_viaje=data['codigo_viaje'],
            fecha_programacion=data['fecha_programacion'],
            razon_social = data['razon_social'],
            tracto = data['tracto'],
            acoplado = data['acoplado'],
            conductor= data['nombre_conductor'],
            dni_conductor= data['dni_conductor'],
            origen= data['origen'],
            destino= data['destino'],
            flete= float(data['flete']),
            estado_flete= data['estado'],
            facturado= data['id_factura'],
            numero_factura= data['numero_factura'],
            ruc= data['ruc'],
            detalle=data['detalle']
     )

    @property
    def fecha_programacion_formateada(self):
        return format(self.fecha_programacion, '%d-%m-%Y')

    @property
    def importe_visual(self):
        return format(self.flete, '0,.2f')

    @property
    def get_facturado(self):
        if self.estado_flete == 'CANCELADO':
           return 'CN'
           
        # 2. Si la guía no ha sido recibida (viene nulo o vacío de la BD)
        if not self.facturado:
           return 'NO'
           
        # 3. Si tiene un valor válido (ej. 'SI'), lo devolvemos
        return 'OK'
        

    @property
    def get_numero_factura(self):
        return self.facturado if self.facturado else '--'


    @property
    def get_numero_documento(self):
        return self.numero_factura if self.numero_factura else '-'




