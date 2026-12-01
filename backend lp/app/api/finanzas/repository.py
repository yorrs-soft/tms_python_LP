from contextlib import contextmanager

from fastapi import Depends
from mysql.connector import IntegrityError, errorcode

from app.core.db import BaseRepository, obtener_conexion_bd

from .excepciones import FacturaDuplicada
from .schemas import EstadoCobro, NuevaFactura, NuevoAbono, ViajeFactura


class FinanzasRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)

    @contextmanager
    def transaccion(self):
        self.db.start_transaction()
        try:
            yield
            self.confirmar_transaccion()
        except Exception:
            if self.db.in_transaction:
                self.db.rollback()
            raise

    def obtener_viajes_para_facturar(self, codigos: list[int]):
        marcadores = ", ".join(["%s"] * len(codigos))
        query = f"""
            SELECT codigo_viaje, ruc
            FROM programacion_unidades
            WHERE codigo_viaje IN ({marcadores})
            ORDER BY codigo_viaje
            FOR UPDATE
        """
        return self.execute_query(query, tuple(codigos))

    def existe_usuario(self, id_usuario: int) -> bool:
        query = "SELECT 1 FROM usuarios WHERE id_usuario = %s FOR SHARE"
        return self.execute_query(query, (id_usuario,), fetch_one=True) is not None

    def insertar_factura(self, datos: NuevaFactura) -> int:
        query = """
            INSERT INTO facturas (
                fecha_emision, fecha_vcto, numero_factura, ruc,
                monto_total, detraccion, id_usuario, fecha_registro
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
        """
        params = (
            datos.fecha_emision, datos.fecha_vcto, datos.numero_factura, datos.ruc,
            datos.monto_total, datos.detraccion, datos.id_usuario,
        )
        return self.execute_transaction(query, params, hacer_commit=False, row_count=False)
        # try:
        #     return self.execute_transaction(
        #         query, params, hacer_commit=False, row_count=False
        #     )
        # except IntegrityError as exc:
        #     if exc.errno == errorcode.ER_DUP_ENTRY:
        #         raise FacturaDuplicada("El número de factura ya existe.") from exc
        #     raise

    def asociar_viajes(self, id_factura: int, viajes: list[ViajeFactura]) -> None:
        query = """
            INSERT INTO facturas_programacion (id_factura, codigo_viaje, importe)
            VALUES (%s, %s, %s)
        """
        params = [(id_factura, viaje.codigo_viaje, viaje.importe) for viaje in viajes]
        self.execute_many_transaction(query, params, hacer_commit=False)

    def listar_facturas(self):
        query = """
            SELECT f.id_factura, f.numero_factura, f.ruc,  c.razon_social, 
                f.fecha_emision,
                f.monto_total, f.detraccion, f.id_usuario,
                f.fecha_registro,
                COALESCE((
                    SELECT SUM(a.monto_cobrado)
                    FROM finanzas a
                    WHERE a.id_factura = f.id_factura
                    AND a.estado_cobro IN ('PARCIAL', 'COBRADO', 'PENDIENTE')
                ), 0.00) AS total_cobrado
            FROM facturas f
            INNER JOIN clientes c on c.ruc = f.ruc
            ORDER BY f.id_factura DESC
            LIMIT 25 

        """
        return self.execute_query(query)

    def obtener_factura(self, id_factura: int):
        query = """
            SELECT id_factura, numero_factura, ruc, fecha_emision, fecha_vcto,
                   monto_total, detraccion, id_usuario, fecha_registro
            FROM facturas
            WHERE id_factura = %s
        """
        return self.execute_query(query, (id_factura,), fetch_one=True)

    def factura_existe(self, numero:str):
        query = """
            SELECT numero_factura
            FROM facturas
            WHERE numero_factura = %s
        """
        return self.execute_query(query, (numero, ))

    def obtener_viajes_factura(self, id_factura: int):
        query = """
            SELECT codigo_viaje, importe
            FROM facturas_programacion
            WHERE id_factura = %s
            ORDER BY codigo_viaje
        """
        return self.execute_query(query, (id_factura,))

    def listar_abonos(self, id_factura: int):
        query = """
            SELECT id_finanzas, fecha_abono, monto_cobrado,
                   estado_cobro, id_usuario, fecha_registro
            FROM finanzas
            WHERE id_factura = %s
            ORDER BY fecha_abono, id_finanzas
        """
        return self.execute_query(query, (id_factura,))

    def bloquear_factura_para_abono(self, id_factura: int):
        query = "SELECT monto_total FROM facturas WHERE id_factura = %s FOR UPDATE"
        return self.execute_query(query, (id_factura,), fetch_one=True)

    def total_abonado(self, id_factura: int):
        query = """
            SELECT COALESCE(SUM(monto_cobrado), 0.00) AS total_cobrado
            FROM finanzas
            WHERE id_factura = %s
              AND estado_cobro IN ('PARCIAL', 'COBRADO')
        """
        return self.execute_query(query, (id_factura,), fetch_one=True)["total_cobrado"]

    def insertar_abono(
        self, id_factura: int, datos: NuevoAbono, estado: EstadoCobro
    ) -> int:
        query = """
            INSERT INTO finanzas (
                id_factura, fecha_abono, monto_cobrado, estado_cobro, id_usuario
            )
            VALUES (%s, %s, %s, %s, %s)
        """
        params = (id_factura, datos.fecha_abono, datos.monto_cobrado, estado, datos.id_usuario)
        return self.execute_transaction(query, params, hacer_commit=False, row_count=False)




    # -- consultas al momento de asociar Factura -----
    def listar_viajes_pendientes(self, ruc: str):
        query = """
            SELECT p.codigo_viaje, p.fecha_programacion, p.tracto, p.acoplado,
                   p.origen, p.destino, p.detalle, p.monto_flete,
                   g.id_guia, g.tipo_guia, g.serie, g.correlativa, g.ruta_imagen
            FROM programacion_unidades AS p
            INNER JOIN guias AS g ON g.codigo_viaje = p.codigo_viaje
            WHERE p.ruc = %s
              AND NOT EXISTS (
                  SELECT 1
                  FROM facturas_programacion AS fp
                  WHERE fp.codigo_viaje = p.codigo_viaje
              )
            ORDER BY p.fecha_programacion DESC, p.codigo_viaje DESC, g.id_guia
        """
        return self.execute_query(query, (ruc,))

    def obtener_codigos_con_guias(self, codigos: list[int]) -> set[int]:
        if not codigos:
            return set()

        marcadores = ", ".join(["%s"] * len(codigos))
        query = f"""
            SELECT codigo_viaje
            FROM guias
            WHERE codigo_viaje IN ({marcadores})
            FOR SHARE
        """
        filas = self.execute_query(query, tuple(codigos))
        return {int(fila["codigo_viaje"]) for fila in filas}

    def obtener_codigos_facturados(self, codigos: list[int]) -> set[int]:
        if not codigos:
            return set()

        marcadores = ", ".join(["%s"] * len(codigos))
        query = f"""
            SELECT codigo_viaje
            FROM facturas_programacion
            WHERE codigo_viaje IN ({marcadores})
            FOR SHARE
        """
        filas = self.execute_query(query, tuple(codigos))
        return {int(fila["codigo_viaje"]) for fila in filas}
    
