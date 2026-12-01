

from fastapi import Depends
from app.core.db import BaseRepository, obtener_conexion_bd

class ClientesRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)


    def existe_ruc(self, ruc):
        query = """
            SELECT ruc 
            from clientes 
            where ruc=%s
            limit 1
        """
        return self.execute_query(query, (ruc,), fetch_one=True)

    def buscar_razon_social(self, ruc:str):
        query = """
            SELECT razonsocial
            FROM clientes cu 
            where ruc=%s
        """
        return self.execute_query(query, (ruc, ), fetch_one=True)

    def ruc_tiene_liquidaciones(self, ruc:str):
        query = """
            SELECT 1
            from programacion_flota
            where ruc_cliente = %s limit 1
        """
        return self.execute_query(query, (ruc, ))


    def eliminar_ruc(self, ruc:str):
        query = """
            DELETE FROM clientes
                where ruc=%s
        """
        return self.execute_transaction(query, (ruc, ))
 