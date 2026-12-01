from fastapi import Depends
from mysql.connector import errorcode
from mysql.connector.errors import IntegrityError

from app.core.db import BaseRepository, obtener_conexion_bd

from .excepciones import ReferenciaGuiaNoExiste
from .schemas import DatosGuia, NuevaGuia


class GuiasRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)

    def existe_viaje(self, codigo_viaje: int, *, bloquear: bool = False) -> bool:
        query = "SELECT 1 FROM programacion_unidades WHERE codigo_viaje = %s"
        if bloquear:
            query += " FOR UPDATE"

        return self.execute_query(query, (codigo_viaje,), fetch_one=True) is not None

    def listar_guias(self, codigo_viaje: int):
        query = """
            SELECT id_guia, codigo_viaje, tipo_guia, serie, correlativa,
                   ruta_imagen, recibida, fecha_recibida, usuario
            FROM guias
            WHERE codigo_viaje = %s
            ORDER BY id_guia
        """
        return self.execute_query(query, (codigo_viaje,))

    def obtener_guia(self, codigo_viaje: int, id_guia: int):
        query = """
            SELECT id_guia, codigo_viaje, tipo_guia, serie, correlativa,
                   ruta_imagen, recibida, fecha_recibida, usuario
            FROM guias
            WHERE codigo_viaje = %s AND id_guia = %s
        """
        return self.execute_query(query, (codigo_viaje, id_guia), fetch_one=True)

    def insertar_guia(
        self, codigo_viaje: int, datos: NuevaGuia, *, hacer_commit: bool = True,
    ) -> int:
        query = """
            INSERT INTO guias (
                codigo_viaje, tipo_guia, serie, correlativa, ruta_imagen,
                recibida, fecha_recibida, usuario
            )
            VALUES (%s, %s, %s, %s, %s, 'NO', NULL, %s)
        """
        params = (
            codigo_viaje, datos.tipo_guia, datos.serie,
            datos.correlativa, datos.ruta_imagen, datos.usuario,
        )
        try:
            return self.execute_transaction(
                query, params, hacer_commit=hacer_commit, row_count=False
            )
        except IntegrityError as exc:
            if exc.errno == errorcode.ER_NO_REFERENCED_ROW_2:
                raise ReferenciaGuiaNoExiste("El viaje o el usuario indicado no existe.") from exc
            raise

    def actualizar_guia(self, codigo_viaje: int, id_guia: int, datos: DatosGuia) -> int:
        query = """
            UPDATE guias
            SET tipo_guia = %s, serie = %s, correlativa = %s, ruta_imagen = %s
            WHERE codigo_viaje = %s AND id_guia = %s
        """
        params = (
            datos.tipo_guia, datos.serie, datos.correlativa,
            datos.ruta_imagen, codigo_viaje, id_guia,
        )
        return self.execute_transaction(query, params)

    def es_ultima_guia_de_viaje_facturado(self, codigo_viaje: int, id_guia: int) -> bool:
        query = """
            SELECT 1
            FROM facturas_programacion AS fp
            WHERE fp.codigo_viaje = %s
              AND NOT EXISTS (
                  SELECT 1
                  FROM guias AS g
                  WHERE g.codigo_viaje = fp.codigo_viaje AND g.id_guia <> %s
              )
            LIMIT 1
        """
        return self.execute_query(query, (codigo_viaje, id_guia), fetch_one=True) is not None

    def eliminar_guia(self, codigo_viaje: int, id_guia: int) -> int:
        query = "DELETE FROM guias WHERE codigo_viaje = %s AND id_guia = %s"
        return self.execute_transaction(query, (codigo_viaje, id_guia), hacer_commit=False)
