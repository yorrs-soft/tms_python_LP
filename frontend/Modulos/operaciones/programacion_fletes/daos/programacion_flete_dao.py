from accesdatabase.sql_statement import DatabaseManager, DatabaseFacade

class ProgramacionFleteDao():
    def __init__(self, facade_compartido=None):
        db_manager = DatabaseManager()

        if facade_compartido:
            self.consultas_exe = facade_compartido 
        else:
            self.consultas_exe = DatabaseFacade(db_manager)  

    def cerrar_conexion(self):
        self.consultas_exe.close_connection()

    def fin_conexion(self):
        self.consultas_exe.update_conex()

    def last_rowId(self):
        return self.consultas_exe.get_last_row()

    def row_count(self):
        return self.consultas_exe.get_row_count()

    def fin_conexion_not_close(self):
        self.consultas_exe.update_conex_not_close()


    def lista_data_reporte_por_factura(self, param):
        marcadores = ','.join(['%s'] * len(param))

        query = f"""
            SELECT
            tcm.fecha, tcm.placa, 
            concat(cnd.nombres, ' ' , cnd.apellidos) as conductor,
            tcm.lugar, tcm.numero_dcto, tcm.galones, tcm.precio, 
            tcm.galones * tcm.precio as total, fd.numero_documento,
            coalesce(ajc.importe,0) as ajuste_centimo

            from tb_combustible tcm 
            inner join tb_asociados_compras tac on tac.id_registro = tcm.id_combustible
            inner join flujo_documentario fd on fd.id_factura = tac.n_factura
            left join fd_ajuste_centimos ajc on ajc.id_factura = fd.id_factura
            inner join liquidacion_viajes lv on lv.id_registro = tcm.ref_liqui
            inner join conductores cnd on cnd.nlicencia_corta = lv.conductor
            where tac.n_factura in ({marcadores})
            order by tcm.fecha asc
        """
        return self.consultas_exe.execute_query_dict(query, param)

    def lista_facturas_combustible(self):
        query = """
            SELECT
            fd.numero_documento as factura,
            c.razonsocial, fd.importe, fd.id_factura, tac.status, 
            fd.ruc, fd.empresa, fd.fecha as fecha_ft, tfp.ref_factura as pagada,
            MIN(tc.fecha) AS fecha_min,
            MAX(tc.fecha) AS fecha_max
            from flujo_documentario fd
            left join tb_asociados_compras tac on tac.n_factura = fd.id_factura
            left join tb_combustible tc on tc.id_combustible = tac.id_registro
            left join tb_finanzas_pagos tfp on tfp.ref_factura = fd.id_factura
            inner join clientes c on c.ruc = fd.ruc
            where fd.tipo_registro = "CMB"
            and fd.fecha >= date_sub(curdate() , interval 90 day)
            group by fd.id_factura
            having pagada is null
            ORDER BY fd.fecha desc, c.razonsocial desc
            limit 25
        """
        return self.consultas_exe.execute_query_dict(query)

    def lista_facturas_combustible_busqueda(self, param):
        query = """
            SELECT
            fd.numero_documento as factura,
            c.razonsocial, fd.importe, fd.id_factura, tac.status,
            fd.ruc, fd.empresa, fd.fecha as fecha_ft, tfp.ref_factura as pagada,
            MIN(tc.fecha) AS fecha_min,
            MAX(tc.fecha) AS fecha_max
            from flujo_documentario fd
            left join tb_asociados_compras tac on tac.n_factura = fd.id_factura
            left join tb_combustible tc on tc.id_combustible = tac.id_registro
            left join tb_finanzas_pagos tfp on tfp.ref_factura = fd.id_factura
            inner join clientes c on c.ruc = fd.ruc
            where fd.tipo_registro = "CMB"
            and fd.fecha >= date_sub(curdate() , interval 60 day)
            and c.razonsocial like %s
            group by fd.id_factura
            having  pagada is null
            ORDER BY fd.fecha desc,  c.razonsocial desc
            limit 100
        """
        return self.consultas_exe.execute_query_dict(query, param)


