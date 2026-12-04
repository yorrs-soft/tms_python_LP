from contextlib import contextmanager
from decimal import Decimal

from fastapi import Depends
from mysql.connector import IntegrityError, errorcode

from app.core.db import BaseRepository, obtener_conexion_bd

from .excepciones import FacturaDuplicada
from .schemas import AplicacionCobro, EstadoCobro, NuevaFactura, NuevoAbono, NuevoCobro, ViajeFactura


class FinanzasRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)


    @contextmanager
    def transaccion(self):
        self.db.start_transaction(isolation_level="READ COMMITTED")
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

    def asociar_viajes(self, id_factura: int, viajes: list[ViajeFactura]) -> None:
        query = """
            INSERT INTO facturas_programacion (id_factura, codigo_viaje, importe)
            VALUES (%s, %s, %s)
        """
        params = [(id_factura, viaje.codigo_viaje, viaje.importe) for viaje in viajes]
        self.execute_many_transaction(query, params, hacer_commit=False)

    def listar_facturas(self):
        # SELECT f.id_factura, f.numero_factura, f.ruc,  c.razon_social, 
        #     f.fecha_emision,
        #     f.monto_total, f.detraccion, f.id_usuario,
        #     f.fecha_registro,
        #     COALESCE((
        #         SELECT SUM(a.monto_cobrado)
        #         FROM finanzas a
        #         WHERE a.id_factura = f.id_factura
        #         AND a.estado_cobro IN ('PARCIAL', 'COBRADO', 'PENDIENTE')
        #     ), 0.00) AS total_cobrado
        # FROM facturas f
        # INNER JOIN clientes c on c.ruc = f.ruc
        # ORDER BY f.id_factura DESC
        # LIMIT 25 
        query = """
            SELECT
                factura.*,
                CASE
                    WHEN factura.total_cobrado = 0 THEN 'PENDIENTE'
                    WHEN factura.total_cobrado >= factura.monto_total THEN 'COBRADO'
                    ELSE 'PARCIAL'
                END AS estado_cobro
            FROM (
                SELECT
                    f.id_factura,
                    f.numero_factura,
                    f.ruc,
                    c.razon_social,
                    f.fecha_emision,
                    f.monto_total,
                    f.detraccion,
                    f.id_usuario,
                    f.fecha_registro,
                    COALESCE((
                        SELECT SUM(a.monto_cobrado)
                        FROM finanzas AS a
                        WHERE a.id_factura = f.id_factura
                          AND a.estado_cobro IN ('PARCIAL', 'COBRADO')
                    ), 0.00) AS total_cobrado
                FROM facturas AS f
                INNER JOIN clientes AS c ON c.ruc = f.ruc
                ORDER BY f.id_factura DESC
                LIMIT 25
            ) AS factura
            ORDER BY factura.id_factura DESC;
        """
        return self.execute_query(query)

    def obtener_factura(self, id_factura: int):
        query = """
            SELECT f.id_factura, f.numero_factura, f.ruc, c.razon_social,
                   f.fecha_emision, f.fecha_vcto,
                   CAST(f.monto_total AS CHAR) AS monto_total,
                   f.detraccion, f.id_usuario, f.fecha_registro
            FROM facturas AS f
            INNER JOIN clientes AS c ON c.ruc = f.ruc
            WHERE f.id_factura = %s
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
            SELECT fn.id_finanzas, fn.fecha_abono,
               CAST(fn.monto_cobrado AS CHAR) AS monto_cobrado,
               fn.estado_cobro, fn.id_usuario, fn.fecha_registro,
               fn.id_cobro,
               CAST(fn.monto_detraccion AS CHAR) AS monto_detraccion,
               CAST(fn.ajuste AS CHAR) AS ajuste,
               fn.concepto_ajuste,
               cb.medio_pago, cb.moneda, cb.id_banco,
               b.nombre AS banco,
               cb.numero_operacion, cb.referencia_voucher
            FROM finanzas AS fn
            LEFT JOIN cobros AS cb ON cb.id_cobro = fn.id_cobro
            LEFT JOIN bancos AS b ON b.id_banco = cb.id_banco
            WHERE fn.id_factura = %s
            ORDER BY fn.fecha_abono, fn.id_finanzas
        """
        return self.execute_query(query, (id_factura,))

    def bloquear_factura_para_abono(self, id_factura: int):
        query = """
            SELECT ruc, CAST(monto_total AS CHAR) AS monto_total
            FROM facturas
            WHERE id_factura = %s
            FOR UPDATE
        """
        factura = self.execute_query(query, (id_factura,), fetch_one=True)
        if factura is not None:
            factura["monto_total"] = Decimal(factura["monto_total"])
        return factura


    # -- FINANZAS --------------------------
    def listar_facturas_finanzas(self):
        query = """
            SELECT id_finanzas, ft.id_factura, ft.numero_factura,
            ft.fecha_emision, ft.fecha_vcto, ft.ruc, 
            c.razon_social, 
            ft.monto_total AS total_factura,
            COALESCE(cobros.total_cobrado, 0.00) AS total_cobrado,
            ft.monto_total - COALESCE(cobros.total_cobrado, 0.00) AS saldo,
            (COALESCE(cobros.total_cobrado, 0.00) >= ft.monto_total) AS status_factura,
            
            CASE
                WHEN COALESCE(cobros.total_cobrado, 0.00) = 0.00 THEN 'PENDIENTE'
                WHEN cobros.total_cobrado >= ft.monto_total THEN 'COBRADO'
                ELSE 'PARCIAL'
            END AS estado_cobro,

            DATEDIFF(ft.fecha_vcto, CURDATE()) AS dias_vcto
            from facturas ft
            inner join clientes c on c.ruc = ft.ruc
            LEFT JOIN (
                SELECT
                    id_factura,
                    MAX(id_finanzas) AS id_finanzas,
                    SUM(
                        CASE
                            WHEN estado_cobro IN ('PARCIAL', 'COBRADO') THEN monto_cobrado
                            ELSE 0.00
                        END
                    ) AS total_cobrado
                FROM finanzas
                GROUP BY id_factura
            ) AS cobros ON cobros.id_factura = ft.id_factura
            ORDER BY ft.fecha_emision DESC, ft.id_factura DESC;
        """
        return self.execute_query(query)


    def listar_facturas_finanzas_pendientes(self, ruc):
        query = """
            SELECT id_finanzas, ft.id_factura, ft.numero_factura,
            ft.monto_total AS total_factura, ft.detraccion, 
            COALESCE(cobros.monto_detraccion, 0) as monto_detraccion, 
            COALESCE(cobros.ajuste, 0) as ajuste,
            COALESCE(cobros.total_cobrado, 0.00) AS total_cobrado,
            ft.monto_total - COALESCE(cobros.total_cobrado, 0.00) AS saldo
            from facturas ft
            inner join clientes c on c.ruc = ft.ruc
            LEFT JOIN (
                SELECT
                    id_factura,
                    MAX(id_finanzas) AS id_finanzas,
                    monto_detraccion,
                    ajuste,
                    SUM(
                        CASE
                            WHEN estado_cobro IN ('PARCIAL', 'COBRADO') THEN monto_cobrado
                            ELSE 0.00
                        END
                    ) AS total_cobrado
                FROM finanzas
                GROUP BY id_factura
            ) AS cobros ON cobros.id_factura = ft.id_factura
            WHERE COALESCE(cobros.total_cobrado, 0.00) < ft.monto_total
            and ft.ruc = %s
            ORDER BY ft.fecha_emision DESC, ft.id_factura DESC;
    
        """
        return self.execute_query(query, (ruc,))


    def total_abonado(self, id_factura: int):
        query = """
            SELECT CAST(COALESCE(SUM(monto_cobrado), 0.00) AS CHAR) AS total_cobrado
            FROM finanzas
            WHERE id_factura = %s
              AND estado_cobro IN ('PARCIAL', 'COBRADO')
        """
        fila = self.execute_query(query, (id_factura,), fetch_one=True)
        return Decimal(fila["total_cobrado"])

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


    def listar_bancos_activos(self):
        query = """
            SELECT id_banco, nombre
            FROM bancos
            WHERE activo = 1
            ORDER BY nombre
        """
        return self.execute_query(query)

    def existe_banco_activo(self, id_banco: int) -> bool:
        query = "SELECT id_banco FROM bancos WHERE id_banco = %s AND activo = 1 FOR SHARE"
        return self.execute_query(query, (id_banco,), fetch_one=True) is not None

    def insertar_cobro(self, datos: NuevoCobro) -> int:
        query = """
            INSERT INTO cobros (
                ruc, fecha_operacion, moneda, medio_pago, id_banco,
                numero_operacion, monto_recibido, referencia_voucher, id_usuario
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        moneda = "PEN" if datos.moneda == "SOL" else datos.moneda
        params = (
            datos.ruc, datos.fecha_operacion, moneda, datos.medio_pago,
            datos.id_banco, datos.numero_operacion, datos.monto_recibido,
            datos.referencia_voucher, datos.id_usuario,
        )
        return self.execute_transaction(query, params, hacer_commit=False, row_count=False)

    def insertar_aplicacion_cobro(
        self,
        id_cobro: int,
        datos: NuevoCobro,
        aplicacion: AplicacionCobro,
        estado: EstadoCobro,
    ) -> int:
        query = """
            INSERT INTO finanzas (
                id_cobro, id_factura, fecha_abono, monto_cobrado, estado_cobro,
                id_usuario, monto_detraccion, ajuste, concepto_ajuste
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            id_cobro, aplicacion.id_factura, datos.fecha_operacion,
            aplicacion.monto_cobrado, estado, datos.id_usuario,
            aplicacion.monto_detraccion, aplicacion.ajuste, aplicacion.concepto_ajuste,
        )
        return self.execute_transaction(query, params, hacer_commit=False, row_count=False)


    # -- consultas al momento de asociar Factura -----
    # ------------------------------------------------
    # -- ok
    def listar_viajes_pendientes(self, ruc: str):
        query = """
            SELECT p.codigo_viaje, p.fecha_programacion, p.tracto, p.acoplado,
                p.origen, p.destino, p.detalle, p.monto_flete,
                group_concat(concat(g.serie, '-', g.correlativa) ORDER BY g.id_guia separator '\n') as n_guias, 
                g.ruta_imagen, c.razon_social
            FROM programacion_unidades AS p
            INNER JOIN guias AS g ON g.codigo_viaje = p.codigo_viaje and tipo_guia = "31"
            inner join clientes c on c.ruc = p.ruc
            WHERE p.ruc = %s
                AND NOT EXISTS (
                    SELECT 1
                    FROM facturas_programacion AS fp
                    WHERE fp.codigo_viaje = p.codigo_viaje
                )
            group by p.codigo_viaje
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
