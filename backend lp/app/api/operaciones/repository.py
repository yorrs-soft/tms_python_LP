
from collections.abc import Sequence

from fastapi import Depends
from app.api.operaciones.schemas import CambioEstado, NuevaIncidencia, NuevaProgramacion
from app.core.db import BaseRepository, obtener_conexion_bd

class OperacionesRepository(BaseRepository):
    
    _INSERT_PROGRAMACION = """
        INSERT INTO programacion_unidades
        (ruc, fecha_programacion, tracto, acoplado, id_conductor, origen, destino,
         detalle, monto_flete, id_usuario)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)


    def existe_viaje_por_codigo(self, codigo_viaje: int) -> bool:
        query = """ 
            SELECT 1
            FROM programacion_unidades
            WHERE codigo_viaje = %s
            LIMIT 1
            FOR UPDATE
        """
        return self.execute_query(query, (codigo_viaje,), fetch_one=True) is not None
        
    def buscar_estado_viaje(self, codigo_viaje:int):
        query = """
            SELECT estado_programacion FROM programacion_unidades
            where codigo_viaje = %s
        """
        return self.execute_query(query, (codigo_viaje,), fetch_one=True)


    def existe_guias_por_codigo_viaje(self, codigo_viaje:str)->bool:
        query = """
            SELECT 1 FROM guias
            where codigo_viaje=%s
        """
        return self.execute_query(query, (codigo_viaje,), fetch_one=True) is not None

    def listar_flota_programada(self):
        query = """
            SELECT p.codigo_viaje, p.ruc as ruc, c.razon_social, 
            p.fecha_programacion ,
            tracto, acoplado, origen, destino, detalle, monto_flete as flete, 
            ce.nombre as estado,
            concat(cnd.nombres, ' ', cnd.apellidos) as nombre_conductor,
            dni_conductor, fp.id_factura, ft.numero_factura
            from programacion_unidades p
            inner join clientes c on c.ruc = p.ruc
            INNER JOIN conductores cnd on cnd.dni_conductor = p.id_conductor
            LEFT JOIN facturas_programacion fp on fp.codigo_viaje = p.codigo_viaje
            LEFT JOIN facturas ft on ft.id_factura = fp.id_factura
            INNER JOIN catalogo_estados_programacion ce on ce.id_estados = p.estado_programacion
            ORDER BY p.codigo_viaje DESC
            limit 25 
            """
        return self.execute_query(query)

    def get_lista_monitoreo(self):
        query = """
            SELECT p.codigo_viaje, p.ruc as ruc, c.razon_social, 
            p.fecha_programacion ,
            tracto, acoplado, origen, destino, detalle, monto_flete as flete, 
            p.detalle, ce.nombre as estado, ce.id_estados, g.recibida, 
            g.id_guia as asignada, 
            coalesce(group_concat( concat(g.serie, ' ', g.correlativa) separator '\n'), '-') as nro_guias,
            concat(cnd.nombres, ' ', cnd.apellidos) as nombre_conductor,
            dni_conductor, fp.id_factura, cantidad_incidencias
            from programacion_unidades p
            inner join clientes c on c.ruc = p.ruc
            INNER JOIN conductores cnd on cnd.dni_conductor = p.id_conductor
            LEFT JOIN facturas_programacion fp on fp.codigo_viaje = p.codigo_viaje
            LEFT JOIN guias g on g.codigo_viaje = p.codigo_viaje AND g.tipo_guia = "31"
            LEFT JOIN catalogo_estados_programacion ce on ce.id_estados = p.estado_programacion
            group by p.codigo_viaje
            LIMIT 25
        """
        return self.execute_query(query)

    def get_lista_estados_programacion(self):
        query = """
            SELECT id_estados, nombre
            FROM catalogo_estados_programacion
        """
        return self.execute_query(query)


    def get_documentos_unidad(self, placa):
        query = """
            SELECT fecha_soat, fecha_revision_tecnica
            from unidades 
            where placa = %s
        """
        return self.execute_query(query, (placa,), fetch_one=True)


    def existe_placa(self, param):
        query = """
            SELECT placa
            from unidades cu 
            where placa=%s
        """
        return self.execute_query(query, (param, ), fetch_one=True)

    def existe_conductor(self, licencia):
        query = """
            SELECT dni_conductor
            from conductores c 
            where dni_conductor=%s
        """
        return self.execute_query(query, (licencia, ), fetch_one=True)

        
    @staticmethod
    def _parametros_programacion(datos: NuevaProgramacion) -> tuple:
        return (
            datos.ruc,
            datos.fechaProgramacion,
            datos.tracto,
            datos.acoplado,
            datos.idConductor,
            datos.origen,
            datos.destino,
            datos.detalle,
            datos.montoFlete,
            datos.usuario
        )

    def guardar_flete(self, datos: NuevaProgramacion):
        return self.execute_transaction(
            self._INSERT_PROGRAMACION, self._parametros_programacion(datos), row_count=False
        )

    def guardar_fletes(self, programaciones: Sequence[NuevaProgramacion]) -> int:
        params = [self._parametros_programacion(datos) for datos in programaciones]
        return self.execute_many_transaction(self._INSERT_PROGRAMACION, params, hacer_commit=False)


    def eliminar_viaje(self, id_viaje):
        query = """
            DELETE FROM programacion_unidades
                where codigo_viaje=%s
        """
        return self.execute_transaction(query, (id_viaje,))


    def viaje_esta_programado(self, id_viaje):
        query = """
            SELECT estado_programacion as estado
            from programacion_unidades 
            where codigo_viaje=%s
        """
        return self.execute_query(query, (id_viaje,), fetch_one=True )


    def viaje_esta_facturado(self, id_viaje):
        query = """
            SELECT id_factura
            from facturas_programacion
            where codigo_viaje =%s
        """
        return self.execute_query(query, (id_viaje,) )


    def guardar_cambio_estado(self, datos: CambioEstado):
       query = """
           UPDATE programacion_unidades
           SET estado_programacion = %s
           WHERE codigo_viaje = %s
             AND estado_programacion = %s
       """
       params = (datos.estado, datos.codigo_viaje, datos.estado_anterior)
       return self.execute_transaction(query, params, row_count=True)


    def obtener_estado_programacion(self, codigo_viaje: str):
        query = """
           SELECT estado_programacion
           FROM programacion_unidades
           WHERE codigo_viaje = %s
        """
        return self.execute_query(query, (codigo_viaje,), fetch_one=True)


    def agregar_incidencias(self, datos:NuevaIncidencia):
        query = """
            INSERT INTO historial_programacion
            (codigo_viaje, incidencias, id_usuario)
            values (%s, %s, %s)
        """
        params = (
            datos.codigo_viaje,
            datos.mensaje,
            datos.usuario,
        )
        return self.execute_transaction(query, params, hacer_commit=False)

    def contar_incidencias(self, codigo_viaje: int) -> int:
        query = """
            SELECT COUNT(*) AS cantidad_incidencias
            FROM historial_programacion
            WHERE codigo_viaje = %s
              AND incidencias IS NOT NULL
              AND TRIM(incidencias) <> ''
        """
        fila = self.execute_query(query, (codigo_viaje,), fetch_one=True)
        return int(fila["cantidad_incidencias"]) #type:ignore


    def modificar_cantidad_incidencias(self, codigo_viaje: int, cantidad:int):
        query = """
            UPDATE programacion_unidades 
                set cantidad_incidencias=%s
                where codigo_viaje=%s
        """
        return self.execute_transaction(query, (cantidad, codigo_viaje), hacer_commit=False)
