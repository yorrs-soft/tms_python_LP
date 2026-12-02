from contextlib import contextmanager

from fastapi import Depends
from mysql.connector import IntegrityError, errorcode

from app.core.db import BaseRepository, obtener_conexion_bd

from .excepciones import FacturaDuplicada
from .schemas import EstadoCobro, NuevaFactura, NuevoAbono, ViajeFactura


class FinanzasRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)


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


    # -- FINANZAS --------------------------
    def listar_facturas_finanzas(self):
        query = """
            SELECT id_finanzas, ft.id_factura, ft.numero_factura,
            ft.fecha_emision, ft.fecha_vcto,
            c.razon_social, 
            ft.monto_total AS total_factura,
            COALESCE(cobros.total_cobrado, 0.00) AS total_cobrado,
            ft.monto_total - COALESCE(cobros.total_cobrado, 0.00) AS saldo,
            (COALESCE(cobros.total_cobrado, 0.00) >= ft.monto_total) AS status_factura,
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
            ft.fecha_emision, ft.fecha_vcto,
            c.razon_social, 
            ft.monto_total AS total_factura,
            COALESCE(cobros.total_cobrado, 0.00) AS total_cobrado,
            ft.monto_total - COALESCE(cobros.total_cobrado, 0.00) AS saldo,
            (COALESCE(cobros.total_cobrado, 0.00) >= ft.monto_total) AS status_factura,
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
            WHERE COALESCE(cobros.total_cobrado, 0.00) < ft.monto_total
            and ft.ruc = %s
            ORDER BY ft.fecha_emision DESC, ft.id_factura DESC;
        
        """
        return self.execute_query(query, (ruc,))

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
    
