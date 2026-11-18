
from app.core.db import BaseRepository, obtener_conexion_bd
from fastapi import Depends


class OperacionesRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)


    def listar_flota_programada(self):
        query = """
            SELECT id_programacion, c.razonsocial, p.fecha,
            tracto, acoplado, origen, destino,flete, estado
            from programacion_flota p
            inner join clientes c on c.ruc = p.ruc_cliente
            limit 25 
            """
        return self.execute_query(query)


    def existe_placa(self, param):
        query = """
            SELECT placa
            from catalogo_unidades cu 
            where placa=%s
        """
        return self.execute_query(query, (param, ), fetch_one=True)

    def existe_conductor(self, licencia):
        query = """
            SELECT nlicencia
            from conductores c 
            where nlicencia_corta=%s
        """
        return self.execute_query(query, (licencia, ), fetch_one=True)
