
from fastapi import Depends
from app.core.db import BaseRepository, obtener_conexion_bd

class UnidadesRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)

    def total_unidades(self):
        query = """
            SELECT placa, tipo, id_empresa
            FROM catalogo_unidades cu 
            where id_empresa <> '0'
        """
        return self.execute_query(query)

 