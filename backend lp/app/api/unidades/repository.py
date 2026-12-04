from fastapi import Depends

from app.core.db import BaseRepository, obtener_conexion_bd


class UnidadesRepository(BaseRepository):
    _COLUMNAS = """
        placa,
        tipo,
        capacidad_carga,
        configuracion_vehicular,
        certificado_vehicular,
        fecha_soat,
        fecha_revision_tecnica
    """

    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)

    def listar(self):
        query = f"""
            SELECT
            {self._COLUMNAS},
            CASE
                WHEN fecha_soat IS NULL THEN NULL
                WHEN fecha_soat < CURDATE() THEN 'VENCIDA'
                WHEN DATEDIFF(fecha_soat, CURDATE()) <= 30 THEN 'POR VENCER'
                ELSE 'VIGENTE'
            END AS estado_soat,
            CASE
                WHEN fecha_revision_tecnica IS NULL THEN NULL
                WHEN fecha_revision_tecnica < CURDATE() THEN 'VENCIDA'
                WHEN DATEDIFF(fecha_revision_tecnica, CURDATE()) <= 30 THEN 'POR VENCER'
                ELSE 'VIGENTE'
            END AS estado_revision_tecnica
        FROM unidades
        ORDER BY placa
        LIMIT 25
        """
        return self.execute_query(query)

    def buscar_por_placa(self, placa: str):
        query = f"""
            SELECT {self._COLUMNAS},
            CASE
                WHEN fecha_soat IS NULL THEN NULL
                WHEN fecha_soat < CURDATE() THEN 'VENCIDA'
                WHEN DATEDIFF(fecha_soat, CURDATE()) <= 30 THEN 'POR VENCER'
                ELSE 'VIGENTE'
            END AS estado_soat,
            CASE
                WHEN fecha_revision_tecnica IS NULL THEN NULL
                WHEN fecha_revision_tecnica < CURDATE() THEN 'VENCIDA'
                WHEN DATEDIFF(fecha_revision_tecnica, CURDATE()) <= 30 THEN 'POR VENCER'
                ELSE 'VIGENTE'
            END AS estado_revision_tecnica
            FROM unidades
            WHERE placa = %s
            ORDER BY placa
        """
        return self.execute_query(query, (placa,), fetch_one=True)

    def placa_en_programacion(self, placa: str):
        query = """
            SELECT 1
            FROM programacion_unidades
            WHERE tracto = %s OR acoplado = %s
            LIMIT 1
        """
        return self.execute_query(query, (placa, placa), fetch_one=True)

    def crear(self, datos):
        query = """
            INSERT INTO unidades (
                placa, tipo, capacidad_carga, configuracion_vehicular,
                certificado_vehicular, fecha_soat, fecha_revision_tecnica, usuario
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            datos.placa,
            datos.tipo,
            datos.capacidad_carga,
            datos.configuracion_vehicular,
            datos.certificado_vehicular,
            datos.fecha_soat,
            datos.fecha_revision_tecnica,
            datos.usuario
        )
        return self.execute_transaction(query, params)

    def actualizar(self, placa: str, datos):
        query = """
            UPDATE unidades
            SET tipo = %s,
                capacidad_carga = %s,
                configuracion_vehicular = %s,
                certificado_vehicular = %s,
                fecha_soat = %s,
                fecha_revision_tecnica = %s
            WHERE placa = %s
        """
        params = (
            datos.tipo,
            datos.capacidad_carga,
            datos.configuracion_vehicular,
            datos.certificado_vehicular,
            datos.fecha_soat,
            datos.fecha_revision_tecnica,
            placa,
        )
        return self.execute_transaction(query, params)

    def eliminar(self, placa: str):
        query = """
            DELETE FROM unidades
            WHERE placa = %s
        """
        return self.execute_transaction(query, (placa,))
