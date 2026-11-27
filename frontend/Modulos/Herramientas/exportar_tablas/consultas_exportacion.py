from accesdatabase.sql_statement import ExecuteSqlStatement


class sentenciasExportaciones():
	def __init__(self):
		super().__init__()
		self.consultas_exe = ExecuteSqlStatement()

	# reportes por filtro ...........................
	# ...............................................
	def report_cotizaciones(self, param, extras=None):	
		query = " SELECT id_cotizacion, fecha, cotizaciones.ruc, clientes.razonsocial, moneda, cd.origen, cd.destino,"
		query += " cd.detalle, cd.tipo_unidad, concat(cd.volumen , ' ' , cd.medida), cd.cantidad, cd.costo_unit, coalesce(cd.cantidad*cd.costo_unit, 0), "
		query += " tempresas.ncomercial"
		query += " from cotizaciones"
		query += " inner join cotiz_detalle cd on cd.ref_cotizacion = cotizaciones.id_cotizacion"
		query += " inner join clientes on clientes.ruc = cotizaciones.ruc "
		query += " inner join tempresas on tempresas.codigo = cotizaciones.empresa "
		query += " INNER JOIN control_reg_cotizaciones crc on crc.nameid = cotizaciones.id_cotizacion"
		query += " where crc.tipo_reg = 'INSERTAR' and "
		query += self.consultas_exe.generate_parameters_select(param)
		query += " order by fecha desc, id_cotizacion desc"
		return self.consultas_exe.execute_sql(query, param)

	
	def report_cotizaciones_rapida(self, param, extras=None):
		query = " SELECT id_cotizacion, fecha, cotizaciones.ruc, clientes.razonsocial, moneda, cd.origen, cd.destino,"
		query += " cd.detalle, cd.tipo_unidad, concat(cd.volumen , ' ' , cd.medida), cd.cantidad, cd.costo_unit, coalesce(cd.cantidad*cd.costo_unit, 0), "
		query += " tempresas.ncomercial"
		query += " from cotizaciones"
		query += " inner join cotiz_detalle cd on cd.ref_cotizacion = cotizaciones.id_cotizacion"
		query += " inner join clientes on clientes.ruc = cotizaciones.ruc "
		query += " inner join tempresas on tempresas.codigo = cotizaciones.empresa "
		query += " INNER JOIN control_reg_cotizaciones crc on crc.nameid = cotizaciones.id_cotizacion"
		query += " where crc.tipo_reg = 'INSERTAR' "
		query += " and (id_cotizacion like %s or clientes.razonsocial like %s)"
		# query += " GROUP by id_cotizacion order by fecha desc, id_cotizacion desc"
		return self.consultas_exe.execute_sql(query, param)
	
	def report_master_fletes(self, param, extras=None):
		query = " SELECT te.ncomercial, "
		query += " CASE when mf.st_ft = 'NO' and ref_factura  <> 'SNUMERO' then id_factura"
		query += " when mf.st_ft = 'NO' then 'Pendiente' ELSE"
		query += " case when tfp.ref_factura is null then id_factura else" 
		query += " group_concat(distinct tfp.ref_factura separator '\n ') end end as factura,"
		query += " tipo_registro, " #" COALESCE(mfr.tipo_registro, '- -'), "
		query += " fechac, clientes.razonsocial, "
		query += " group_concat(distinct concat(gf1.gserie, '-', gf1.gcorrel) SEPARATOR ', '), "
		query += " coalesce(group_concat(distinct concat(gf2.gserie, '-', gf2.gcorrel) SEPARATOR ', '), '- -') as Guias_fletes, "
		query += " mf.pcarga, mf.pdescarga, mf.detalle, mf.tracto, "
		query += " case when mf.acoplado = 'NO APLICA' THEN '-' else mf.acoplado end as acop, mf.cambio, "
		query += " caSE WHEN acoplado = 'NO APLICA' THEN cu1.tipo ELSE cu2.tipo end as tipounidad,"
		query += " concat(cd1.apellidos, ' ', cd1.nombres),  concat(cd2.apellidos, ' ', cd2.nombres),"
		query += " mf.flete, mf.estiba, mf.desestiba, mf.falso_flete, "
		query += " mf.flete + mf.estiba + mf.desestiba + mf.falso_flete,"
		query += " round((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete)*1.18, 2) as total_con_igv, "

		# -- Calcular monto atendido una vez
		query += " CASE "
		query += " WHEN IFNULL(SUM(DISTINCT tfp.monto_atendido), 0) = 0 "
		query += " THEN CASE WHEN mf.st_ft = 'NO' THEN 0"
		query += "	ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
		query += " ELSE IFNULL(SUM(DISTINCT tfp.monto_atendido), 0)"
		query += " END AS monto_atendido_tfp,"

		# -- Calcular saldo pendiente 
		query += " ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) - "
		query += " CASE "
		query += " WHEN IFNULL(SUM(DISTINCT tfp.monto_atendido), 0) = 0 "
		query += " THEN CASE WHEN mf.st_ft = 'NO' THEN 0"
		query += " ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
		query += " ELSE IFNULL(SUM(DISTINCT tfp.monto_atendido), 0)"
		query += " END AS saldo_pendiente"

		query += " from master_fletes mf"
		query += " inner join guias gf1 on gf1.id_reg_guias = mf.id_reg and gf1.tipoguia = 'GUIA TRANSPORTISTA'"
		query += " left join guias gf2 on gf2.id_reg_guias = mf.id_reg and gf2.tipoguia = 'GUIA REMITENTE'"
		query += " inner join clientes on clientes.ruc = mf.rucr"
		query += " inner join conductores cd1 on cd1.nlicencia = mf.conductor "
		query += " inner join conductores cd2 on cd2.nlicencia = mf.reemplazo "
		query += " inner join catalogo_unidades cu1 on cu1.placa = mf.tracto "
		query += " inner join catalogo_unidades cu2 on cu2.placa = mf.acoplado "
		query += " INNER JOIN tempresas te on te.codigo = mf.empresa"
		query += " left join tb_flete_parcial tfp on tfp.id_registro = mf.id_reg"
		query += " where mf.st_ft in ('OK', 'NO', 'OKP') and "
		query += self.consultas_exe.generate_parameters_select(param)
		query += " GROUP BY mf.id_reg ORDER BY mf.fechac desc"
		return self.consultas_exe.execute_sql(query, param)

	# -- Consulta con movimiento mas detallado ....
	def report_master_guias(self, param, extras=None):
		query = " SELECT STRAIGHT_JOIN te.ncomercial,"
		query += " case when st_ft = 'ANU' THEN 'Anulada' "
		query += " when st_ft = 'SFT' THEN 'Sin Factura'"

		query += " when mf.st_ft = 'NO' and ref_factura  <> 'SNUMERO' then id_factura"
		query += " when mf.st_ft = 'NO' then 'Pendiente' ELSE"

		query += " case when tfp.ref_factura is null then id_factura else"
		query += " group_concat(distinct tfp.ref_factura separator '\n') end end as factura,"
		query += " mf.tipo_registro, "
		query += " fechac, clientes.razonsocial, "
		query += " group_concat(distinct concat(gf1.gserie, '-', gf1.gcorrel) SEPARATOR '\n') as guias_transp, "
		query += " coalesce(group_concat(distinct concat(gf2.gserie, '-', gf2.gcorrel) SEPARATOR ',\n'), '- -') as Guias_remit, "
		query += " mf.pcarga, mf.pdescarga, mf.detalle, mf.tracto, "
		query += " case when mf.acoplado = 'NO APLICA' THEN '-' else mf.acoplado end as acop, "
		# query += " caSE WHEN acoplado = 'NO APLICA' THEN cu1.tipo ELSE cu2.tipo end as tipounidad,"		
		query += " concat(cd1.apellidos, ' ', cd1.nombres) as conductor,"
		query += " COALESCE(me.cantidad, '-'), COALESCE(round(me.precio, 4), '-'),"
		query += " mf.moneda_mf, mf.flete, mf.estiba, mf.desestiba, mf.falso_flete, "
		query += " mf.flete + mf.estiba + mf.desestiba + mf.falso_flete as sub_total,"
		query += " round((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete)*1.18, 2) as total_con_igv, "
		# query += " group_concat(distinct gf.gestado) as estado, "

		# -- Calcular monto atendido una vez
		query += " CASE "
		query += " WHEN IFNULL(SUM(DISTINCT tfp.monto_atendido), 0) = 0 "
		query += " THEN CASE WHEN mf.st_ft = 'NO' THEN 0"
		query += " ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
		query += " ELSE IFNULL(SUM(DISTINCT tfp.monto_atendido), 0)"
		query += " END AS monto_atendido_tfp,"

		# -- Calcular saldo pendiente 
		query += " ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) - "
		query += " CASE "
		query += " WHEN IFNULL(SUM(DISTINCT tfp.monto_atendido), 0) = 0 "
		query += " THEN CASE WHEN mf.st_ft = 'NO' THEN 0"
		query += " ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
		query += " ELSE IFNULL(SUM(DISTINCT tfp.monto_atendido), 0)"
		query += " END AS saldo_pendiente"
		
		query += " from master_fletes mf"
		# query += " INNER join guias gf on gf.id_reg_guias = mf.id_reg"
		query += " left join master_extras me on me.id_reg_tn = mf.id_reg"
		query += " inner join guias gf1 on gf1.id_reg_guias = mf.id_reg and gf1.tipoguia = 'GUIA TRANSPORTISTA'"
		query += " LEFT join guias gf2 on gf2.id_reg_guias = mf.id_reg and gf2.tipoguia = 'GUIA REMITENTE'"
		query += " inner join clientes on clientes.ruc = mf.rucr"
		query += " inner join conductores cd1 on cd1.nlicencia = mf.conductor "
		# query += " INNER JOIN catalogo_unidades cu1 on cu1.placa = mf.tracto"
		# query += " INNER JOIN catalogo_unidades cu2 on cu2.placa = mf.acoplado"
		query += " INNER JOIN tempresas te on te.codigo = mf.empresa"
		query += " left join tb_flete_parcial tfp on tfp.id_registro = mf.id_reg"
		query += " where mf.st_ft <> 'VNUL' AND "
		query += self.consultas_exe.generate_parameters_select(param)
		query += " GROUP BY mf.id_reg "
		# query += " having estado LIKE '{}'".format("%"+extras+"%")
		query += " ORDER BY mf.fechac desc"
		return self.consultas_exe.execute_sql(query, param)


	def report_master_guias_simplificado(self, param, extras=None):
		query = " SELECT STRAIGHT_JOIN te.ncomercial,"
		query += " case when st_ft = 'ANU' THEN 'Anulada' "
		query += " when st_ft = 'SFT' THEN 'Sin Factura'"

		query += " when mf.st_ft = 'NO' and ref_factura  <> 'SNUMERO' then id_factura"
		query += " when mf.st_ft = 'NO' then 'Pendiente' ELSE"

		query += " case when tfp.ref_factura is null then id_factura else"
		query += " group_concat(distinct tfp.ref_factura separator '\n ') end end as factura,"
		query += " mf.tipo_registro, "
		query += " fechac, clientes.razonsocial, "
		query += " group_concat(distinct concat(gf1.gserie, '-', gf1.gcorrel) SEPARATOR ', ') as nguias, "
		query += " coalesce(group_concat(distinct concat(gf2.gserie, '-', gf2.gcorrel) SEPARATOR ', '), '- -') as Guias_remit, "
		query += " concat(mf.pcarga, ' - ', mf.pdescarga), mf.detalle,"
		query += " case when acoplado = 'NO APLICA' then mf.tracto else concat(tracto, ' / ', acoplado) end as nplacas, "
		query += " concat(cd1.apellidos, ' ', cd1.nombres), mf.moneda_mf, "
		query += " round(mf.flete + mf.estiba + mf.desestiba + mf.falso_flete, 2) as sub_total,"
		query += " round((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete)*1.18, 2) as total_con_igv, "
		# query += " group_concat(distinct gf1.gestado) as estado, "
		query += " gf1.gestado as estado, "

		# -- Calcular monto atendido una vez
		query += " CASE "
		query += " WHEN IFNULL(SUM(DISTINCT tfp.monto_atendido), 0) = 0 "
		query += " THEN CASE WHEN mf.st_ft = 'NO' THEN 0"
		query += "	ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
		query += " ELSE IFNULL(SUM(DISTINCT tfp.monto_atendido), 0)"
		query += " END AS monto_atendido_tfp,"

		# -- Calcular saldo pendiente 
		query += " ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) - "
		query += " CASE "
		query += " WHEN IFNULL(SUM(DISTINCT tfp.monto_atendido), 0) = 0 "
		query += " THEN CASE WHEN mf.st_ft = 'NO' THEN 0"
		query += " ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
		query += " ELSE IFNULL(SUM(DISTINCT tfp.monto_atendido), 0)"
		query += " END AS saldo_pendiente"
		
		query += " from master_fletes mf"
		# query += " INNER join guias gf on gf.id_reg_guias = mf.id_reg"
		query += " inner join guias gf1 on gf1.id_reg_guias = mf.id_reg and gf1.tipoguia = 'GUIA TRANSPORTISTA'"
		query += " LEFT join guias gf2 on gf2.id_reg_guias = mf.id_reg and gf2.tipoguia = 'GUIA REMITENTE'"
		query += " inner join clientes on clientes.ruc = mf.rucr"
		query += " inner join conductores cd1 on cd1.nlicencia = mf.conductor "
		# query += " INNER JOIN catalogo_unidades cu1 on cu1.placa = mf.tracto"
		# query += " INNER JOIN catalogo_unidades cu2 on cu2.placa = mf.acoplado"
		query += " INNER JOIN tempresas te on te.codigo = mf.empresa"
		query += " left join tb_flete_parcial tfp on tfp.id_registro = mf.id_reg"
		query += " where mf.st_ft <> 'VNUL' AND "
		query += self.consultas_exe.generate_parameters_select(param)
		query += " GROUP BY mf.id_reg "
		# query += " having estado LIKE '{}'".format("%"+extras+"%")
		query += " ORDER BY mf.fechac desc"
		return self.consultas_exe.execute_sql(query, param)


	def report_cuentas_por_cobrar(self, param, param_extras):
		query = " SELECT te.ncomercial, nfactura, "
		query += " case when forma_pago = '0' then 'Contado' else 'Credito' end as fpago,"
		query += " fv.fecha, DATE_ADD(fv.fecha, INTERVAL forma_pago DAY),"
		query += " clientes.razonsocial, fv.moneda, fv.facturado, coalesce(fv.fletereal - fv.facturado, 0)," 
		query += " coalesce(sum(fc.mpago), 0)  as pagoft,  coalesce(sum(fc.mpago_p), 0) as pagossft, "
		query += " coalesce(sum(fc.monto_detraccion*-1), 0)  as detra,  coalesce(sum(fc.descuentos*-1), 0) as descto, "
		query += " case "
		query += " when round(sum(fc.mpago + fc.mpago_p) - sum(fc.monto_detraccion + fc.descuentos), 2) = fv.fletereal then 'FN' "
		query += " when sum(fc.mpago + fc.mpago_p) - sum(fc.descuentos + fc.monto_detraccion) < fv.fletereal  then 'PR'"
		query += " when forma_pago - DATEDIFF(CURDATE(), fv.fecha) > 0 and forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 7  then 'PV'"
		query += " when DATE_ADD(fv.fecha, INTERVAL forma_pago DAY) <= now() then 'VC' "
		query += " else 'PD' end as estado, "
		query += " case when round(sum(fc.mpago + fc.mpago_p) - sum(fc.monto_detraccion + fc.descuentos), 2) = fv.fletereal then 0 "
		query += " when forma_pago - DATEDIFF(CURDATE(), fv.fecha) > 0 and forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 7 then (forma_pago - DATEDIFF(CURDATE(), fv.fecha))*-1 "
		query += " when forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 0 then (forma_pago - DATEDIFF(CURDATE(), fv.fecha))*-1 else 0 end as dias_rest"
		query += " from factura_ventas fv "
		query += " left join tb_finanzas_cobros fc on fc.ref_factura = fv.nfactura and fc.empresa = fv.empresa "
		query += " INNER JOIN tempresas te on te.codigo = fv.empresa "
		query += " inner join clientes on clientes.ruc = fv.ruc "
		query += " where fv.fecha > '2022-01-01'"
		query += " and tipo_factura <> 'ANUL' and "
		query += self.consultas_exe.generate_parameters_select(param)
		query += " group by fv.nfactura, fv.empresa"
		query += " HAVING estado in {} and fpago like '{}'".format(param_extras[0], param_extras[1])
		query += " ORDER BY fv.fecha asc "
		return self.consultas_exe.execute_sql(query, param)


	def report_cuentas_por_cobrar_simple(self, param, param_extras):
		query = " SELECT te.ncomercial, nfactura, "
		query += " case when forma_pago = '0' then 'Contado' else 'Credito' end as fpago,"
		query += " fv.fecha, DATE_ADD(fv.fecha, INTERVAL forma_pago DAY),"
		query += " clientes.razonsocial, fv.moneda, coalesce(fv.fletereal, 0), "
		query += " coalesce(sum(fc.mpago + fc.mpago_p) - sum(fc.monto_detraccion + fc.descuentos),0)," 
		query += " coalesce(fv.fletereal, 0) - coalesce(sum(fc.mpago + fc.mpago_p), 0) + coalesce(sum(fc.monto_detraccion + fc.descuentos),0) as saldoft,"
		query += " case "
		query += " when round(sum(fc.mpago + fc.mpago_p) - sum(fc.monto_detraccion + fc.descuentos), 2) = fv.fletereal then 'FN' "
		query += " when sum(fc.mpago + fc.mpago_p) - sum(fc.descuentos + fc.monto_detraccion) < fv.fletereal  then 'PR'"
		query += " when forma_pago - DATEDIFF(CURDATE(), fv.fecha) > 0 and forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 7  then 'PV'"
		query += " when DATE_ADD(fv.fecha, INTERVAL forma_pago DAY) <= now() then 'VC' "
		query += " else 'PD' end as estado, "
		query += " case when round(sum(fc.mpago + fc.mpago_p) - sum(fc.monto_detraccion + fc.descuentos), 2) = fv.fletereal then 0 "
		query += " when forma_pago - DATEDIFF(CURDATE(), fv.fecha) > 0 and forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 7 then (forma_pago - DATEDIFF(CURDATE(), fv.fecha))*-1 "
		query += " when forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 0 then (forma_pago - DATEDIFF(CURDATE(), fv.fecha))*-1 else 0 end as dias_rest"
		query += " from factura_ventas fv "
		query += " left join tb_finanzas_cobros fc on fc.ref_factura = fv.nfactura and fc.empresa = fv.empresa "
		query += " INNER JOIN tempresas te on te.codigo = fv.empresa "
		query += " inner join clientes on clientes.ruc = fv.ruc "
		query += " where fv.fecha > '2022-01-01'"
		query += " and tipo_factura <> 'ANUL' and "
		query += self.consultas_exe.generate_parameters_select(param)
		query += " group by fv.nfactura, fv.empresa"
		query += " HAVING estado in {} and fpago like '{}'".format(param_extras[0], param_extras[1])
		query += " ORDER BY fv.fecha asc "
		return self.consultas_exe.execute_sql(query, param)

	def report_cuentas_por_cobrar_join(self, param, param_extras):
		return "jajajajaaj perrra malparida"

		
	def total_registros_consulta(self):
		query = " SELECT count(id_reg) from master_fletes where st_ft in ('OK', 'NO')"
		return self.consultas_exe.execute_sqlone(query)


	def report_guias_x_cobrar(self, param, extras=None):
		query = " SELECT te.ncomercial, mf.fechac,"
		query += " group_concat(distinct concat(gserie, '-', gcorrel) separator '\n') as nguia, "
		query += " clientes.razonsocial, '- -',"
		query += " case when acoplado = 'NO APLICA' THEN tracto else concat(tracto, '/', acoplado) end as placas, "
		query += " concat(cd.apellidos, ' ', cd.nombres), mf.detalle,"

		query += " round(coalesce(mf.flete*1.18, 0), 2) as total, coalesce(pagos_unicos.total_pago, 0) + coalesce(sum(descuentos),0) as t_cobrado_guia, "
		query += " round(coalesce(mf.flete*1.18, 0), 2) - coalesce(pagos_unicos.total_pago, 0) , "
		query += " case "
		query += " when round(coalesce(pagos_unicos.total_pago, 0), 2) = round(mf.flete*1.18,2) then 'FN' "
		query += " when pagos_unicos.total_pago < round(mf.flete*1.18,2) then 'PR'"
		query += " else 'PD' end as estado "
		query += " from master_fletes mf "
		query += " inner join guias on guias.id_reg_guias = mf.id_reg and tipoguia = 'GUIA TRANSPORTISTA'"		

		query += " LEFT JOIN (SELECT id_guia, SUM(mpago - descuentos) AS total_pago FROM tb_finanzas_guias "
		query += " GROUP BY id_guia ) AS pagos_unicos ON pagos_unicos.id_guia = mf.id_reg"

		query += " left join tb_finanzas_guias tfg on tfg.id_guia = mf.id_reg "
		query += " inner join clientes on clientes.ruc = mf.rucr"
		query += " inner join tempresas te on te.codigo = mf.empresa"
		query += " inner join conductores cd on cd.nlicencia = mf.conductor"
		query += " where mf.st_ft = 'SFT' AND  mf.fechac >= '2024-01-01' and "
		query += self.consultas_exe.generate_parameters_select(param)
		query += " group by mf.id_reg "
		query += " HAVING estado in {} ".format(extras[0])
		query += " order by fechac asc"
		return self.consultas_exe.execute_sql(query, param)


	# REPORTES JOIN ESPECIALES .........................................
	# ..................................................................
	def report_join_facturas_guias(self, param, param2, extras=None):
		query_facturas = """
			SELECT te.ncomercial, 
			fv.nfactura, 
			CASE WHEN fv.forma_pago = '0' THEN 'Contado' ELSE 'Credito' END AS fpago,
			case when fv.tipo_dcto = 'PRV' THEN mf.fechac ELSE fv.fecha end as v_fechas,
			CASE when fv.tipo_dcto = 'PRV' THEN '--' ELSE DATE_ADD(fv.fecha, INTERVAL fv.forma_pago DAY) end as v_fecha_vcto,
			-- fv.fecha
			-- DATE_ADD(fv.fecha, INTERVAL fv.forma_pago DAY) as fvcto,
			clientes.razonsocial, clientes.alias,  

			concat(mf.pcarga, ' - ', mf.pdescarga),
			case when acoplado = 'NO APLICA' then group_concat(distinct tracto SEPARATOR ', \n') else group_concat(distinct concat(tracto, ' / ', acoplado) SEPARATOR ', \n')  end as nplacas,
			group_concat(distinct concat(cnd.apellidos, ' ', cnd.nombres) SEPARATOR ', \n') as nconductor,
			case when mf.detalle = '--' then fv.detalle_especial else mf.detalle end as fv_detalles, 
		 	fv.moneda,
			COALESCE(fv.fletereal, 0) AS fletereal,
			COALESCE(SUM(fc.mpago + fc.mpago_p), 0) as cobrado , # - SUM(fc.monto_detraccion + fc.descuentos), 0) AS cobrado,
			COALESCE(fv.fletereal, 0) - COALESCE(SUM(fc.mpago + fc.mpago_p), 0) + COALESCE(SUM(fc.monto_detraccion + fc.descuentos), 0) AS saldo_flete,
			CASE
			WHEN ROUND(SUM(fc.mpago + fc.mpago_p) - SUM(fc.monto_detraccion + fc.descuentos), 2) = fv.fletereal THEN 'FN'
			WHEN SUM(fc.mpago + fc.mpago_p) - SUM(fc.monto_detraccion + fc.descuentos) < fv.fletereal THEN 'PR'
			WHEN fv.forma_pago - DATEDIFF(CURDATE(), fv.fecha) > 0 AND fv.forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 7 THEN 'PV'
			WHEN DATE_ADD(fv.fecha, INTERVAL fv.forma_pago DAY) <= NOW() THEN 'VC'
			ELSE 'PD'
			END AS estado,
			CASE
			WHEN ROUND(SUM(fc.mpago + fc.mpago_p) - SUM(fc.monto_detraccion + fc.descuentos), 2) = fv.fletereal THEN 0
			WHEN fv.forma_pago - DATEDIFF(CURDATE(), fv.fecha) > 0 AND fv.forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 7 THEN (fv.forma_pago - DATEDIFF(CURDATE(), fv.fecha)) * -1
			WHEN fv.forma_pago - DATEDIFF(CURDATE(), fv.fecha) < 0 THEN (fv.forma_pago - DATEDIFF(CURDATE(), fv.fecha)) * -1
			ELSE 0 END AS dias_rest
			FROM factura_ventas fv
			LEFT JOIN tb_finanzas_cobros fc ON fc.ref_factura = fv.nfactura AND fc.empresa = fv.empresa
			INNER JOIN tempresas te ON te.codigo = fv.empresa
			INNER JOIN clientes ON clientes.ruc = fv.ruc
			LEFT JOIN master_fletes mf on mf.id_factura = fv.nfactura and mf.empresa = fv.empresa
			LEFT JOIN conductores cnd on cnd.nlicencia = mf.conductor
			WHERE fv.fecha > '2022-01-01'
			AND fv.tipo_factura <> 'ANUL'
			AND {}
			GROUP BY fv.nfactura, fv.empresa
			HAVING estado IN {} AND fpago LIKE '{}'
			and saldo_flete >= 0
		""".format(self.consultas_exe.generate_parameters_select(param), extras[0], extras[1])

		query_guias = """
			SELECT te.ncomercial,
			GROUP_CONCAT(DISTINCT CONCAT(gserie, '-', gcorrel) SEPARATOR '\n') AS nguia,
			'--', mf.fechac AS v_fechas, '--', clientes.razonsocial, clientes.alias,
				
			concat(mf.pcarga, ' - ', mf.pdescarga),
			CASE WHEN mf.acoplado = 'NO APLICA' THEN mf.tracto ELSE CONCAT(mf.tracto, '/', mf.acoplado) END AS placas,
			CONCAT(cd.apellidos, ' ', cd.nombres) AS name_chofer,
			mf.detalle, mf.moneda_mf,
			ROUND(COALESCE(mf.flete * 1.18, 0), 2) AS total,
			COALESCE(pagos_unicos.total_pago, 0) + COALESCE(SUM(descuentos), 0) AS t_cobrado_guia,
			ROUND(COALESCE(mf.flete * 1.18, 0), 2) - COALESCE(pagos_unicos.total_pago, 0) AS saldoflete,
			CASE
			WHEN ROUND(COALESCE(pagos_unicos.total_pago, 0), 2) = ROUND(mf.flete * 1.18, 2) THEN 'FN'
			WHEN pagos_unicos.total_pago < ROUND(mf.flete * 1.18, 2) THEN 'PR'
			ELSE 'PD'
			END AS estado,
			CASE
			WHEN ROUND(SUM(tfg.mpago), 2) = ROUND(COALESCE(mf.flete * 1.18, 0), 2) THEN 0
			WHEN 0 - DATEDIFF(CURDATE(), mf.fechac) > 0 AND 0 - DATEDIFF(CURDATE(), mf.fechac) < 7 THEN (0 - DATEDIFF(CURDATE(), mf.fechac)) * -1
			WHEN 0 - DATEDIFF(CURDATE(), mf.fechac) < 0 THEN (0 - DATEDIFF(CURDATE(), mf.fechac)) * -1
			ELSE 0 END AS dias_rest
			FROM master_fletes mf
			INNER JOIN guias ON guias.id_reg_guias = mf.id_reg AND guias.tipoguia = 'GUIA TRANSPORTISTA'
			LEFT JOIN (SELECT id_guia, SUM(mpago - descuentos) AS total_pago FROM tb_finanzas_guias GROUP BY id_guia) AS pagos_unicos ON pagos_unicos.id_guia = mf.id_reg
			LEFT JOIN tb_finanzas_guias tfg ON tfg.id_guia = mf.id_reg
			INNER JOIN clientes ON clientes.ruc = mf.rucr
			INNER JOIN tempresas te ON te.codigo = mf.empresa
			INNER JOIN conductores cd ON cd.nlicencia = mf.conductor
			WHERE mf.st_ft = 'SFT'
			AND mf.fechac >= '2024-01-01'
			AND {}
			GROUP BY mf.id_reg
			HAVING estado IN {}
		""".format(self.consultas_exe.generate_parameters_select(param2), extras[0])

		query_union = f"{query_facturas} UNION {query_guias} ORDER BY v_fechas ASC"
		return self.consultas_exe.execute_sql(query_union)


	def report_masterguias_finanzas(self, param, extras=None):
		query = (
			" SELECT STRAIGHT_JOIN te.ncomercial, "
			" mf.fechac, clientes.razonsocial,  "
			" CASE WHEN mf.st_ft = 'ANU' THEN 'Anulada'  "
			" WHEN mf.st_ft = 'SFT' THEN 'Sin Factura' "
			" WHEN mf.st_ft = 'NO' AND IFNULL(tfp.group_facturas, 'SNUMERO') <> 'SNUMERO' THEN mf.id_factura "
			" WHEN mf.st_ft = 'NO' THEN 'Pendiente'  "
			" ELSE CASE WHEN tfp.group_facturas IS NULL THEN mf.id_factura  "
			" ELSE tfp.group_facturas END  "
			" END as factura, "
			" group_concat(distinct concat(gf1.gserie, '-', gf1.gcorrel) SEPARATOR ', ') as nguias,  "
			" concat(mf.pcarga, ' - ', mf.pdescarga) as ruta, "
			" mf.detalle,   "
			" CASE WHEN mf.acoplado = 'NO APLICA' THEN mf.tracto else concat(mf.tracto, ' / ', mf.acoplado) end as nplacas , "
			" concat(cd1.apellidos, ' ', cd1.nombres) as conductor, mf.moneda_mf,  "
			" round((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete)*1.18,2) as total_con_igv,  "
			# group_concat(distinct gf.gestado) as estado, 

			# -- MONTO FACTURADO (Optimizado)
			" CASE "
			" WHEN IFNULL(tfp.sum_monto, 0) = 0 THEN "
			" CASE WHEN mf.st_ft = 'NO' THEN 0"
			" ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
			" ELSE IFNULL(tfp.sum_monto, 0)"
			" END AS monto_atendido_tfp,"

			# -- SALDO PENDIENTE (Optimizado)
			" ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) -  "
			" CASE  "
			" WHEN IFNULL(tfp.sum_monto, 0) = 0 THEN  "
			" CASE WHEN mf.st_ft = 'NO' THEN 0 "
			" ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END  "
			" ELSE ROUND(IFNULL(tfp.sum_monto, 0), 2) "
			" END AS saldo_pendiente,  "

			# -- INFO FINANCIERA
			" CASE WHEN tfc2.detalle_banco IS NOT NULL then coalesce(tfc2.detalle_banco, '') "
			" WHEN tfg.detalle_banco_guias IS NOT NULL THEN coalesce(tfg.detalle_banco_guias, '')  "
			" ELSE coalesce(tfc.detalle_banco, '')   "
			" END AS info_bancos,  "

			" CASE WHEN tfc2.detalle_banco IS NOT NULL then IFNULL(tfc2.monto_total_cobrado, 0)  "
			" WHEN tfc.monto_total_cobrado IS NOT NULL THEN IFNULL(tfc.monto_total_cobrado, 0)  "
			" ELSE IFNULL(tfg.monto_total_cobrado, 0)   "
			" END AS totales_cobrado,  "

			" case when tfc2.monto_real > 0 THEN IFNULL(tfc2.monto_real, 0) + IFNULL(tfg.monto_real, 0)   "
			" ELSE IFNULL(tfc.monto_real, 0) + IFNULL(tfg.monto_real, 0)  "
			" END AS flete_pactado   "

			" from master_fletes mf "
			# INNER join guias gf on gf.id_reg_guias = mf.id_reg
			" inner join guias gf1 on gf1.id_reg_guias = mf.id_reg and gf1.tipoguia = 'GUIA TRANSPORTISTA' "
			" inner join clientes on clientes.ruc = mf.rucr "
			" inner join conductores cd1 on cd1.nlicencia = mf.conductor "
			# INNER JOIN conductores cd2 on cd2.nlicencia = mf.reemplazo
			" INNER JOIN tempresas te on te.codigo = mf.empresa "

			# -- 1. PARCIALES (Optimizado: Pre-agrupado para evitar duplicidad)
			" LEFT JOIN ( "
			" SELECT id_registro,  "
			" SUM(monto_atendido) as sum_monto, "
			" GROUP_CONCAT(DISTINCT ref_factura SEPARATOR '\n ') as group_facturas "
			" FROM tb_flete_parcial "
			" GROUP BY id_registro "
			" ) tfp on tfp.id_registro = mf.id_reg  "

			# -- 2. FINANZAS FACTURA (Optimizado: ORDER BY movido adentro)
			" LEFT JOIN (  "
			" SELECT tfc.ref_factura, tfc.empresa, "
			" SUM(tfc.mpago + tfc.mpago_p) - sum(tfc.monto_detraccion + tfc.descuentos) AS monto_total_cobrado,  "
			" group_concat(concat(date_format(db.fecha, '%d-%m-%Y'), ' - ', cbg.nbanco , '  :  ', format((tfc.mpago + tfc.mpago_p)  - (tfc.monto_detraccion + tfc.descuentos), 2) ) ORDER BY db.fecha ASC separator ', \n')  as detalle_banco,  "
			" max(fv.fletereal) as monto_real  "
			" FROM tb_finanzas_cobros tfc "
			" inner join detalle_bancos db on db.id_detalle = ref_banco and db.cod_banco = tfc.codigo_banco  "
			" inner join catalogo_bancos_gral cbg on cbg.cod_banco = db.cod_banco  "
			" inner join factura_ventas fv on fv.nfactura = tfc.ref_factura and fv.empresa = tfc.empresa "
			f" where db.fecha >= {param['mf.fechac between'][0]}"
			" GROUP BY tfc.ref_factura, tfc.empresa  "
			" ) tfc ON tfc.ref_factura = mf.id_factura AND tfc.empresa = mf.empresa  "

			# -- 3. FINANZAS PAGOS PARCIALES (Optimizado)
			" LEFT JOIN ( "
			" SELECT tpp.id_registro,   "
			" SUM(tfc2.mpago + tfc2.mpago_p) - sum(tfc2.monto_detraccion + tfc2.descuentos) AS monto_total_cobrado,   "
			" group_concat(distinct CONCAT(tfc2.ref_factura , '  -  ',  DATE_FORMAT(db.fecha, '%d-%m-%Y'), ' - ', cbg.nbanco , ' : ',  "
			" format(tfc2.mpago + tfc2.mpago_p - (tfc2.monto_detraccion + tfc2.descuentos), 2)) ORDER BY db.fecha ASC separator '\n')  as detalle_banco,   "
			" round(sum(fv.fletereal), 2) as monto_real   "
			" FROM tb_finanzas_cobros tfc2  "
			" inner join detalle_bancos db on db.id_detalle = ref_banco and db.cod_banco = tfc2.codigo_banco   "
			" inner join catalogo_bancos_gral cbg on cbg.cod_banco = db.cod_banco   "
			" inner join factura_ventas fv on fv.nfactura = tfc2.ref_factura and fv.empresa = tfc2.empresa  "
			" INNER JOIN tb_flete_parcial tpp on tpp.ref_factura= tfc2.ref_factura AND tpp.empresa = tfc2.empresa  "
			f" where db.fecha >= {param['mf.fechac between'][0]}"
			" group by tpp.id_registro  "
			" ) tfc2 ON tfc2.id_registro = mf.id_reg  "

			# -- 4. FINANZAS GUIAS (Optimizado: ORDER BY movido adentro)
			" LEFT JOIN (  "
			" SELECT id_guia, tfg.empresa, sum(tfg.mpago) as monto_total_cobrado,  "
			" group_concat(concat(date_format(db.fecha,'%d-%m-%Y'), ' - ', cbg.nbanco , '  : ',  format(tfg.mpago,2)) ORDER BY db.fecha ASC separator ', \n')  as detalle_banco_guias,  "
			" sum(tfg.mpago) - sum(tfg.descuentos) as monto_real  "
			" FROM tb_finanzas_guias tfg  "
			" inner join detalle_bancos db on db.id_detalle = ref_banco and db.cod_banco = tfg.codigo_banco  "
			" inner join catalogo_bancos_gral cbg on cbg.cod_banco = db.cod_banco  "
			f" where db.fecha >= {param['mf.fechac between'][0]}"
			" GROUP BY id_guia, tfg.empresa  "
			" ) tfg on tfg.id_guia = mf.id_reg and tfg.empresa = mf.empresa  "

			" where mf.st_ft <> 'VNUL' and "
			# " where mf.st_ft NOT in ('VNUL', 'ANU') and "
			f" {self.consultas_exe.generate_parameters_select(param)} "
			" GROUP BY mf.id_reg "
			" ORDER BY mf.fechac desc"
		)
		return self.consultas_exe.execute_sql(query, param)
		# query = (
		# 	" SELECT te.ncomercial,"
		# 	" fechac, clientes.razonsocial, "
		# 	" case when st_ft = 'ANU' THEN 'Anulada' "
		# 	" when st_ft = 'SFT' THEN 'Sin Factura'"
		# 	" when mf.st_ft = 'NO' and tfp.ref_factura  <> 'SNUMERO' then id_factura"
		# 	" when mf.st_ft = 'NO' then 'Pendiente' ELSE"
		# 	" case when tfp.ref_factura is null then id_factura else"
		# 	" group_concat(distinct tfp.ref_factura separator '\n ') end end as factura,"
		# 	" group_concat(distinct concat(gf1.gserie, '-', gf1.gcorrel) SEPARATOR ', ') as nguias, "
		# 	" concat(mf.pcarga, ' - ', mf.pdescarga), mf.detalle,  "
		# 	" case when acoplado = 'NO APLICA' THEN tracto else concat(tracto, ' / ', acoplado) end as nplacas ,"
		# 	" concat(cd1.apellidos, ' ', cd1.nombres), mf.moneda_mf, "
		# 	" round((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete)*1.18,2) as total_con_igv, group_concat(distinct gf.gestado) as estado, "

		# 	# -- Calcular monto Facturado una vez
		# 	" CASE "
		# 	" WHEN IFNULL(SUM(DISTINCT tfp.monto_atendido), 0) = 0 "
		# 	" THEN CASE WHEN mf.st_ft = 'NO' THEN 0"
		# 	" ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
		# 	" ELSE IFNULL(SUM(DISTINCT tfp.monto_atendido), 0)"
		# 	" END AS monto_atendido_tfp,"

		# 	# -- Calcular saldo pendiente 
		# 	" ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) - "
		# 	" CASE "
		# 	" WHEN IFNULL(SUM(DISTINCT tfp.monto_atendido), 0) = 0 "
		# 	" THEN CASE WHEN mf.st_ft = 'NO' THEN 0"
		# 	" ELSE ROUND((mf.flete + mf.estiba + mf.desestiba + mf.falso_flete) * 1.18, 2) END "
		# 	" ELSE ROUND(IFNULL(SUM(DISTINCT tfp.monto_atendido), 0), 2)"
		# 	" END AS saldo_pendiente, "

		# 	# -- Informacion financiera
		# 	" CASE WHEN tfc2.detalle_banco <> '' then  "
		# 		" coalesce(tfc2.detalle_banco, '')   "
		# 		" when tfg.detalle_banco_guias <> '' THEN  "
		# 		" coalesce(tfg.detalle_banco_guias, '') ELSE  "
		# 		" coalesce(tfc.detalle_banco, '')  "
		# 	" END AS info_bancos, "
			
		# 	" CASE WHEN tfc2.detalle_banco <> '' then "
		# 		" IFNULL(tfc2.monto_total_cobrado, 0) "
		# 		" when tfc.monto_total_cobrado <> '' THEN "
		# 		" IFNULL(tfc.monto_total_cobrado, 0) ELSE "
		# 		" IFNULL(tfg.monto_total_cobrado, 0)  "

		# 		# " IFNULL(tfc.monto_total_cobrado, 0) + IFNULL(tfg.monto_total_cobrado, 0)  "
		# 	" END AS totales_cobrado, "
			
		# 	" case when tfc2.monto_real > 0 THEN "
		# 		" IFNULL(tfc2.monto_real, 0) + IFNULL(tfg.monto_real, 0)  ELSE "
		# 		" IFNULL(tfc.monto_real, 0) + IFNULL(tfg.monto_real, 0) "
		# 	" END AS flete_pactado  "

		# 	" from master_fletes mf"
		# 	" INNER join guias gf on gf.id_reg_guias = mf.id_reg"
		# 	" inner join guias gf1 on gf1.id_reg_guias = mf.id_reg and gf1.tipoguia = 'GUIA TRANSPORTISTA'"
		# 	" LEFT join guias gf2 on gf2.id_reg_guias = mf.id_reg and gf2.tipoguia = 'GUIA REMITENTE'"
		# 	" inner join clientes on clientes.ruc = mf.rucr"
		# 	" inner join conductores cd1 on cd1.nlicencia = mf.conductor "
		# 	" INNER JOIN conductores cd2 on cd2.nlicencia = mf.reemplazo"
		# 	" INNER JOIN tempresas te on te.codigo = mf.empresa"
		# 	" left join tb_flete_parcial tfp on tfp.id_registro = mf.id_reg "

		# 	# ---- DETALLE BANCOS FINANZAS SOLO FACTURA MF 
		# 	" LEFT JOIN ( "
		# 	" SELECT tfc.ref_factura, tfc.empresa,"
		# 	" SUM(tfc.mpago + tfc.mpago_p) - sum(tfc.monto_detraccion + tfc.descuentos) AS monto_total_cobrado, "
		# 	" group_concat(concat(date_format(db.fecha, '%d-%m-%Y'), ' - ', cbg.nbanco , '  :  ', format((tfc.mpago + tfc.mpago_p)  - (tfc.monto_detraccion + tfc.descuentos), 2) ) separator ', \n')  as detalle_banco, "
		# 	" fv.fletereal as monto_real "
		# 	" FROM tb_finanzas_cobros tfc"
		# 	" inner join detalle_bancos db on db.id_detalle = ref_banco and db.cod_banco = tfc.codigo_banco "
		# 	" inner join catalogo_bancos_gral cbg on cbg.cod_banco = db.cod_banco "
		# 	" inner join factura_ventas fv on fv.nfactura = tfc.ref_factura and fv.empresa = tfc.empresa"
		# 	f" where db.fecha >= {param['mf.fechac between'][0]}"
		# 	" GROUP BY tfc.ref_factura, tfc.empresa "
		# 	" order by db.fecha asc"
		# 	" ) tfc ON tfc.ref_factura = mf.id_factura AND tfc.empresa = mf.empresa "
					
		# 	# ---- DETALLE BANCOS FINANZAS PAGOS PARCIALES
		# 	" LEFT JOIN ("
		# 	" SELECT tfc2.ref_factura, tfc2.empresa,  "
		# 	" SUM(tfc2.mpago + tfc2.mpago_p) - sum(tfc2.monto_detraccion + tfc2.descuentos) AS monto_total_cobrado,  "
		# 	" group_concat(distinct CONCAT(tfc2.ref_factura , '  -  ',  DATE_FORMAT(db.fecha, '%d-%m-%Y'), ' - ', cbg.nbanco , ' : ', "
		# 	" format(tfc2.mpago + tfc2.mpago_p - (tfc2.monto_detraccion + tfc2.descuentos), 2)) separator '\n')  as detalle_banco,  "
		# 	" round(sum(fv.fletereal), 2) as monto_real  "
		# 	" FROM tb_finanzas_cobros tfc2 "
		# 	" inner join detalle_bancos db on db.id_detalle = ref_banco and db.cod_banco = tfc2.codigo_banco  "
		# 	" inner join catalogo_bancos_gral cbg on cbg.cod_banco = db.cod_banco  "
		# 	" inner join factura_ventas fv on fv.nfactura = tfc2.ref_factura and fv.empresa = tfc2.empresa "
		# 	" INNER JOIN tb_flete_parcial tpp on tpp.ref_factura= tfc2.ref_factura AND tpp.empresa = tfc2.empresa "
		# 	f" where db.fecha >= {param['mf.fechac between'][0]}"
		# 	" group by tpp.id_registro "
		# 	" ) tfc2 ON tfc2.ref_factura = mf.id_factura AND tfc2.empresa = mf.empresa " 

		# 	# ---- DETALLE BANCOS COBRO SOLO GUIAS 
		# 	" LEFT JOIN ( "
		# 	" SELECT id_guia, tfg.empresa, sum(tfg.mpago) as monto_total_cobrado, "
		# 	" group_concat(concat(date_format(db.fecha,'%d-%m-%Y'), ' - ', cbg.nbanco , '  : ',  format(tfg.mpago,2))  separator ', \n')  as detalle_banco_guias, "
		# 	" sum(tfg.mpago) - sum(tfg.descuentos) as monto_real "
		# 	" FROM tb_finanzas_guias tfg "
		# 	" inner join detalle_bancos db on db.id_detalle = ref_banco and db.cod_banco = tfg.codigo_banco "
		# 	" inner join catalogo_bancos_gral cbg on cbg.cod_banco = db.cod_banco "
		# 	f" where db.fecha >= {param['mf.fechac between'][0]}"
		# 	" GROUP BY id_guia, tfg.empresa "
		# 	" order by db.fecha asc"
		# 	" ) tfg on tfg.id_guia = mf.id_reg and tfg.empresa = mf.empresa "

		# 	" where mf.st_ft <> 'VNUL' AND "
		# 	f" {self.consultas_exe.generate_parameters_select(param)} "
		# 	" GROUP BY mf.id_reg "
		# 	f" having estado LIKE '%{extras}%' "
		# 	" ORDER BY mf.fechac desc "
		# )
		# return self.consultas_exe.execute_sql(query, param)


	# CONULTAS FACTURAS VENTAS - COMPRAS ..........................	
	def report_compras_movimientos_finanzas(self, param, extras=None):
		query = (
		" SELECT te.ncomercial, "
		" CASE WHEN fd.tipo_registro = 'ALM' THEN 'Mod. Almacen'"
		" when fd.tipo_registro = 'CMB' THEN 'Mod. Combustible'"
		" when fd.tipo_registro = 'TRC' then 'Mod. Terceros'"
		" else 'Mod. Directo' end as v_tiporegistro,"
		"fd.tipo_doc, fd.fecha,"
		" concat(fd.serie, '-', numero) as vfactura, "
		" clientes.razonsocial, fd.detalle, fd.moneda, fd.importe,"
		" tfp.detalle_banco, "
		" IFNULL(tfp.total_pagado, 0) as vtotalpagado "

		" from flujo_documentario fd  "
		" INNER JOIN clientes on clientes.ruc = fd.ruc  "
		" inner join tempresas te on te.codigo = fd.empresa  "

		# tabla con datos financieros para hacer el join .....
		" LEFT JOIN ( "
		" SELECT ref_factura, sum(tfp.mpago) - sum(tfp.monto_detraccion + tfp.retencion + tfp.descuentos) as total_pagado, "
		" group_concat(concat(date_format(db.fecha, '%d-%m-%Y'), ' - ', cbg.nbanco , '  :  ', format(tfp.mpago  - (tfp.monto_detraccion + tfp.descuentos + tfp.retencion), 2) ) separator ', \n')  as detalle_banco " 
		" from tb_finanzas_pagos tfp  " 
		" inner join detalle_bancos db on db.id_detalle = ref_banco and db.cod_banco = tfp.codigo_banco  " 
		" inner join catalogo_bancos_gral cbg on cbg.cod_banco = db.cod_banco  " 
		" GROUP BY tfp.ref_factura " 
		" ) tfp on tfp.ref_factura = fd.id_factura"

		" where "
		f" {self.consultas_exe.generate_parameters_select(param)} "
		" GROUP BY fd.id_factura "
		" ORDER BY fd.fecha desc, concat(serie, '-', numero) desc"
		)

		return self.consultas_exe.execute_sql(query, param)



