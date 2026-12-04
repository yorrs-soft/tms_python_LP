from fastapi import Depends

from app.core.db import BaseRepository, obtener_conexion_bd


class ConductoresRepository(BaseRepository):
    _COLUMNAS = """
        dni_conductor, tipo_documento, nombres, apellidos,
        licencia, categoria_licencia, vcto_licencia, estado_disponibilidad
    """

    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)

    def listar(self, filtro: str = ""):
        texto = filtro.strip()
        like = f"%{texto}%"
        query = f"""
            SELECT {self._COLUMNAS}
            FROM conductores
            WHERE %s = ''
               OR dni_conductor LIKE %s
               OR CONCAT(nombres, ' ', apellidos) LIKE %s
               OR CONCAT(apellidos, ' ', nombres) LIKE %s
               OR licencia LIKE %s
            ORDER BY apellidos, nombres
        """
        return self.execute_query(query, (texto, like, like, like, like))

    def buscar_por_dni(self, dni: str):
        query = f"""
            SELECT {self._COLUMNAS}
            FROM conductores
            WHERE dni_conductor = %s
        """
        return self.execute_query(query, (dni,), fetch_one=True)

    def dni_tiene_programacion(self, dni: str):
        query = """
            SELECT 1
            FROM programacion_unidades
            WHERE id_conductor = %s
            LIMIT 1
        """
        return self.execute_query(query, (dni,), fetch_one=True)

    def crear(self, datos):
        query = """
            INSERT INTO conductores (
                dni_conductor, tipo_documento, nombres, apellidos,
                licencia, categoria_licencia, vcto_licencia, estado_disponibilidad
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            datos.dni_conductor, datos.tipo_documento, datos.nombres,
            datos.apellidos, datos.licencia, datos.categoria_licencia,
            datos.vcto_licencia, datos.estado_disponibilidad,
        )
        return self.execute_transaction(query, params)

    def actualizar(self, dni: str, datos):
        query = """
            UPDATE conductores
            SET tipo_documento = %s,
                nombres = %s,
                apellidos = %s,
                licencia = %s,
                categoria_licencia = %s,
                vcto_licencia = %s,
                estado_disponibilidad = %s
            WHERE dni_conductor = %s
        """
        params = (
            datos.tipo_documento, datos.nombres, datos.apellidos,
            datos.licencia, datos.categoria_licencia, datos.vcto_licencia,
            datos.estado_disponibilidad, dni,
        )
        return self.execute_transaction(query, params)

    def eliminar(self, dni: str):
        query = "DELETE FROM conductores WHERE dni_conductor = %s"
        return self.execute_transaction(query, (dni,))
