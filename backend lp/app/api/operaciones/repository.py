
from fastapi import Depends
from app.core.db import BaseRepository, obtener_conexion_bd

class OperacionesRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)


    def listar_flota_programada(self):
        query = """
            SELECT p.id_programacion, p.ruc_cliente as ruc, c.razonsocial, 
            p.fecha as fecha_programacion,
            tracto, acoplado, origen, destino, detalle, flete, ce.nombre as estado,
            concat(cnd.nombres, ' ', cnd.apellidos) as nombre_conductor,
            nlicencia_corta as dni_conductor, 
            pf.id_factura
            from programacion_flota p
            inner join clientes c on c.ruc = p.ruc_cliente
            INNER JOIN conductores cnd on cnd.nlicencia_corta = p.licencia
            LEFT JOIN programacion_flota_facturas pf on pf.id_programacion = p.id_programacion
            INNER JOIN catalogo_estados_programacion ce on ce.id_estados = p.id_programacion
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

        
    def guardar_flete(self, datos):
        params = (
            datos.ruc,
            datos.fechaProgramacion,
            datos.tracto,
            datos.acoplado,
            datos.idConductor,
            datos.origen,
            datos.destino,
            datos.detalle,
            datos.montoFlete,
        )

        query = """
            INSERT INTO programacion_flota
            (ruc_cliente, fecha, tracto, acoplado, licencia, origen, destino, detalle, flete)
            VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """
        return self.execute_transaction(query, params, row_count=False)


    def eliminar_viaje(self, id_viaje):
        query = """
            DELETE FROM programacion_flota
                where id_programacion=%s
        """
        return self.execute_transaction(query, (id_viaje,))


    def viaje_esta_programado(self, id_viaje):
        query = """
            SELECT estado
            from programacion_flota 
            where id_programacion=%s
        """
        return self.execute_query(query, (id_viaje,), fetch_one=True )


    def viaje_esta_facturado(self, id_viaje):
        query = """
            SELECT id_factura
            from programacion_flota_facturas
            where id_programacion =%s
        """
        return self.execute_query(query, (id_viaje,) )