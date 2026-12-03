
from dataclasses import dataclass
from datetime import date, datetime


@dataclass
class MonitoreoDTO:
    id_viaje: str
    ruc: str
    razon_social: str
    fecha_programacion: date
    tracto:str
    acoplado:str
    origen: str
    destino: str
    detalle:str
    flete: float
    conductor: str
    dni_conductor:str
    estado_flete: str
    id_estados:int
    recibida: str
    asignada: str
    nro_guias: str
    facturado: str
    incidencias: int
        
    @classmethod
    def desde_sql(cls, data:dict):
        return cls(
            id_viaje=data['codigo_viaje'],
            ruc= data['ruc'],
            razon_social = data['razon_social'],
            fecha_programacion=data['fecha_programacion'],
            tracto = data['tracto'],
            acoplado = data['acoplado'],
            origen= data['origen'],
            destino= data['destino'],
            detalle= data['detalle'],
            flete= float(data['flete']),
            conductor= data['nombre_conductor'],
            dni_conductor= data['dni_conductor'],
            estado_flete= data['estado'],
            id_estados= data['id_estados'],
            recibida= data['recibida'],
            asignada= data['asignada'],
            nro_guias= data['nro_guias'],
            facturado= data['id_factura'],
            incidencias= int(data['cantidad_incidencias']),
     )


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
    def get_recibida(self):
        return self.recibida if self.recibida else 'NO'

    @property
    def get_asignada(self):
        return 'OK' if self.asignada else 'NO'


