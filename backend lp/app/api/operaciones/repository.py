from fastapi import Depends

from app.core.db import BaseRepository, obtener_conexion_bd


class OperacionesRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)

    def listar_flota_programada(self):
        query = """
            SELECT
                p.codigo_viaje,
                p.ruc,
                c.razon_social,
                p.fecha_programacion,
                p.tracto,
                p.acoplado,
                p.origen,
                p.destino,
                p.detalle,
                p.monto_flete AS flete,
                ce.nombre AS estado,
                CONCAT(cnd.nombres, ' ', cnd.apellidos) AS nombre_conductor,
                cnd.dni_conductor,
                fp.id_factura
            FROM programacion_unidades p
            INNER JOIN clientes c ON c.ruc = p.ruc
            INNER JOIN conductores cnd ON cnd.dni_conductor = p.id_conductor
            INNER JOIN catalogo_estados_programacion ce
                ON ce.id_estados = p.estado_programacion
            LEFT JOIN (
                SELECT codigo_viaje, MIN(id_factura) AS id_factura
                FROM facturas_programacion
                GROUP BY codigo_viaje
            ) fp ON fp.codigo_viaje = p.codigo_viaje
            ORDER BY p.fecha_programacion DESC, p.codigo_viaje DESC
        """
        return self.execute_query(query)

    def listar_monitoreo(self):
        query = """
            SELECT
                p.codigo_viaje,
                p.ruc,
                c.razon_social,
                p.fecha_programacion,
                p.tracto,
                p.acoplado,
                p.origen,
                p.destino,
                p.detalle,
                p.monto_flete AS flete,
                CONCAT(cnd.nombres, ' ', cnd.apellidos) AS nombre_conductor,
                cnd.dni_conductor,
                ce.nombre AS estado,
                COALESCE(g.recibida, 'NO') AS recibida,
                CASE WHEN COALESCE(g.nro_guias, 0) > 0 THEN 'SI' ELSE 'NO' END AS asignada,
                CAST(COALESCE(g.nro_guias, 0) AS CHAR) AS nro_guias,
                fp.id_factura,
                COALESCE(p.cantidad_incidencias, 0) AS cantidad_incidencias
            FROM programacion_unidades p
            INNER JOIN clientes c ON c.ruc = p.ruc
            INNER JOIN conductores cnd ON cnd.dni_conductor = p.id_conductor
            INNER JOIN catalogo_estados_programacion ce
                ON ce.id_estados = p.estado_programacion
            LEFT JOIN (
                SELECT
                    codigo_viaje,
                    COUNT(*) AS nro_guias,
                    MAX(recibida) AS recibida
                FROM guias
                GROUP BY codigo_viaje
            ) g ON g.codigo_viaje = p.codigo_viaje
            LEFT JOIN (
                SELECT codigo_viaje, MIN(id_factura) AS id_factura
                FROM facturas_programacion
                GROUP BY codigo_viaje
            ) fp ON fp.codigo_viaje = p.codigo_viaje
            ORDER BY p.fecha_programacion DESC, p.codigo_viaje DESC
        """
        return self.execute_query(query)

    def listar_estados(self):
        query = """
            SELECT id_estados, nombre
            FROM catalogo_estados_programacion
            ORDER BY id_estados
        """
        return self.execute_query(query)

    def existe_placa(self, placa: str):
        query = """
            SELECT placa
            FROM unidades
            WHERE placa = %s
        """
        return self.execute_query(query, (placa,), fetch_one=True)

    def existe_conductor(self, dni: str):
        query = """
            SELECT dni_conductor
            FROM conductores
            WHERE dni_conductor = %s
        """
        return self.execute_query(query, (dni,), fetch_one=True)

    def existe_usuario(self, id_usuario: int):
        query = """
            SELECT id_usuario
            FROM usuarios
            WHERE id_usuario = %s
        """
        return self.execute_query(query, (id_usuario,), fetch_one=True)

    def existe_estado(self, id_estado: int):
        query = """
            SELECT id_estados, nombre
            FROM catalogo_estados_programacion
            WHERE id_estados = %s
        """
        return self.execute_query(query, (id_estado,), fetch_one=True)

    def guardar_flete(self, datos, tracto: str, acoplado: str):
        query = """
            INSERT INTO programacion_unidades (
                ruc, fecha_programacion, tracto, acoplado, id_conductor,
                origen, destino, detalle, monto_flete, id_usuario
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            datos.ruc,
            datos.fechaProgramacion,
            tracto,
            acoplado,
            datos.idConductor,
            datos.origen,
            datos.destino,
            datos.detalle,
            datos.montoFlete,
            datos.usuario,
        )
        return self.execute_transaction(query, params, row_count=False)

    def obtener_viaje(self, id_viaje: int):
        query = """
            SELECT
                p.codigo_viaje,
                p.ruc,
                p.fecha_programacion AS fechaProgramacion,
                p.tracto,
                p.acoplado,
                p.id_conductor AS idConductor,
                p.origen,
                p.destino,
                p.detalle,
                p.monto_flete AS montoFlete,
                p.estado_programacion,
                p.id_usuario,
                ce.nombre AS estado
            FROM programacion_unidades p
            INNER JOIN catalogo_estados_programacion ce
                ON ce.id_estados = p.estado_programacion
            WHERE p.codigo_viaje = %s
        """
        return self.execute_query(query, (id_viaje,), fetch_one=True)

    def actualizar_flete(self, id_viaje: int, datos, tracto: str, acoplado: str):
        query = """
            UPDATE programacion_unidades
            SET ruc = %s,
                fecha_programacion = %s,
                tracto = %s,
                acoplado = %s,
                id_conductor = %s,
                origen = %s,
                destino = %s,
                detalle = %s,
                monto_flete = %s
            WHERE codigo_viaje = %s
        """
        params = (
            datos.ruc,
            datos.fechaProgramacion,
            tracto,
            acoplado,
            datos.idConductor,
            datos.origen,
            datos.destino,
            datos.detalle,
            datos.montoFlete,
            id_viaje,
        )
        return self.execute_transaction(query, params)

    def eliminar_viaje(self, id_viaje: int):
        self.execute_transaction(
            "DELETE FROM historial_programacion WHERE codigo_viaje = %s",
            (id_viaje,),
            hacer_commit=False,
        )
        self.execute_transaction(
            "DELETE FROM guias WHERE codigo_viaje = %s",
            (id_viaje,),
            hacer_commit=False,
        )
        borrados = self.execute_transaction(
            "DELETE FROM programacion_unidades WHERE codigo_viaje = %s",
            (id_viaje,),
            hacer_commit=False,
        )
        self.confirmar_transaccion()
        return borrados

    def viaje_esta_facturado(self, id_viaje: int):
        query = """
            SELECT id_factura
            FROM facturas_programacion
            WHERE codigo_viaje = %s
            LIMIT 1
        """
        return self.execute_query(query, (id_viaje,), fetch_one=True)

    def cambiar_estado(self, id_viaje: int, id_estado: int, nombre_anterior: str, nombre_nuevo: str, id_usuario: int):
        self.execute_transaction(
            """
            UPDATE programacion_unidades
            SET estado_programacion = %s
            WHERE codigo_viaje = %s
            """,
            (id_estado, id_viaje),
            hacer_commit=False,
        )
        self.execute_transaction(
            """
            INSERT INTO historial_programacion
                (codigo_viaje, estado, incidencias, fecha_hora, id_usuario)
            VALUES (%s, %s, %s, NOW(), %s)
            """,
            (id_viaje, str(id_estado), f"{nombre_anterior} -> {nombre_nuevo}"[:255], id_usuario),
            hacer_commit=False,
        )
        self.confirmar_transaccion()
