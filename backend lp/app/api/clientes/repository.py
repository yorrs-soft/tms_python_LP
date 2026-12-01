from fastapi import Depends

from app.core.db import BaseRepository, obtener_conexion_bd


class ClientesRepository(BaseRepository):
    _COLUMNAS = """
        ruc,
        razon_social AS razonSocial,
        direccion,
        dias_credito AS diasCredito
    """

    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)

    def listar(self, filtro: str = ""):
        texto = filtro.strip()
        like = f"%{texto}%"
        query = f"""
            SELECT {self._COLUMNAS}
            FROM clientes
            WHERE %s = ''
               OR ruc LIKE %s
               OR razon_social LIKE %s
               OR direccion LIKE %s
            ORDER BY razon_social
        """
        return self.execute_query(query, (texto, like, like, like))

    def existe_ruc(self, ruc):
        query = """
            SELECT ruc
            FROM clientes
            WHERE ruc = %s
            LIMIT 1
        """
        return self.execute_query(query, (ruc,), fetch_one=True)

    def buscar_por_ruc(self, ruc: str):
        query = f"""
            SELECT {self._COLUMNAS}
            FROM clientes
            WHERE ruc = %s
        """
        return self.execute_query(query, (ruc,), fetch_one=True)

    def ruc_tiene_programacion(self, ruc: str):
        query = """
            SELECT 1
            FROM programacion_unidades
            WHERE ruc = %s
            LIMIT 1
        """
        return self.execute_query(query, (ruc,), fetch_one=True)

    def ruc_tiene_facturas(self, ruc: str):
        query = """
            SELECT 1
            FROM facturas
            WHERE ruc = %s
            LIMIT 1
        """
        return self.execute_query(query, (ruc,), fetch_one=True)

    def crear(self, datos):
        query = """
            INSERT INTO clientes (ruc, razon_social, direccion, dias_credito)
            VALUES (%s, %s, %s, %s)
        """
        params = (datos.ruc, datos.razonSocial, datos.direccion, datos.diasCredito)
        return self.execute_transaction(query, params)

    def actualizar(self, ruc: str, datos):
        query = """
            UPDATE clientes
            SET razon_social = %s,
                direccion = %s,
                dias_credito = %s
            WHERE ruc = %s
        """
        params = (datos.razonSocial, datos.direccion, datos.diasCredito, ruc)
        return self.execute_transaction(query, params)

    def eliminar(self, ruc: str):
        query = """
            DELETE FROM clientes
            WHERE ruc = %s
        """
        return self.execute_transaction(query, (ruc,))
