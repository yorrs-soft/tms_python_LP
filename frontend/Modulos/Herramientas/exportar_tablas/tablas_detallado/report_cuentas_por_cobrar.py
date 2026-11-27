from Modulos.Herramientas.excel_report_factory import MyExcelReportFactory
from Modulos.Herramientas.progress_manager import progressManager


class reportTablaCxC():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra

	# def crea_reporte(self):
	# 	array_anchos = [13, 12, 12, 12, 12, 38, 9, 13, 13, 13, 13, 13, 13, 12, 9]
	# 	lista_print= [70, 0.32, 0.32, 0.35, 0.35, 0.32]
	# 	factory = MyExcelReportFactory('CUENTAS POR COBRAR - Report. General', array_anchos, lista_print, '1', self.parent)
	# 	factory.run_contenido_libro()
	# 	libro = factory.libro
	# 	hoja = factory.hoja

	# 	# Titulo Principal ***********************************************************
	# 	# ****************************************************************************
	# 	# factory.agregar_image('paucar_manif.jpg')

	# 	hoja['A1'] = 'REPORTE GENERAL CUENTAS POR COBRAR   :'
	# 	hoja['A1'].font = factory.letraBold('Calibri', '000000', 12)
	# 	hoja['A1'].alignment = factory.centrar_left_ajustado_sangria
	# 	hoja.row_dimensions[1].height = 22
	# 	hoja['A1'].border = factory.border_bottom
	# 	hoja.merge_cells("A1:D1")		
		
	# 	# .........................................
	# 	columnas = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'N', 'O']
	# 	for colum in columnas:
	# 		hoja.merge_cells(f"{colum}3:{colum}4")		
	

	# 	# .........................................
	# 	cabecera_tabla = ('Empresa', 'Nro Factura', 'Tipo de Pago', 'Fecha FT.', 'Fecha Vcto.', 'Cliente', 'Moneda', 'Total Flete', '',
	# 	 'Total Cobrado', '', 'Total Descuentos', '', 'Status', 'Dias Vcto') 
	# 	for columna, dato in enumerate(cabecera_tabla, start=1):
	# 		hoja.cell(3, columna).value = dato
	# 		hoja.cell(3, columna).border = factory.border
	# 		hoja.cell(4, columna).border = factory.border
	# 		hoja.cell(3, columna).alignment = factory.centrarTexto
	# 		hoja.cell(3, columna).font = factory.letraBold('CalibrI', '232323', 9)
	# 		hoja.cell(3, columna).fill = factory.color_fondo('BDD7EE')				
	# 	hoja.row_dimensions[3].height = float(20)

	# 	hoja.cell(3, 10).fill = factory.color_fondo('58D68D')				
	# 	datos_ft = ('Facturado', 'Sin Factura', 'Facturado', 'Sin Factura') 
	# 	for columna, dato in enumerate(datos_ft, start=8):
	# 		hoja.cell(4, columna).value = dato
	# 		hoja.cell(4, columna).alignment = factory.centrarTexto
	# 		hoja.cell(4, columna).font = factory.letraBold('CalibrI', '232323', 9)
	# 		hoja.cell(4, columna).fill = factory.color_fondo('BDD7EE')				
	# 		hoja.cell(4, 10).fill = factory.color_fondo('58D68D')				
	# 		hoja.cell(4, 11).fill = factory.color_fondo('58D68D')				
	# 	hoja.row_dimensions[4].height = float(18)
		
	# 	datos_dcto = ('Detraccion %', 'Otros Dsctos') 
	# 	for columna, dato in enumerate(datos_dcto, start=12):
	# 		hoja.cell(4, columna).value = dato
	# 		hoja.cell(4, columna).alignment = factory.centrarTexto
	# 		hoja.cell(4, columna).font = factory.letraBold('CalibrI', '232323', 9)
	# 		hoja.cell(4, 12).fill = factory.color_fondo('CCC0DA')				
	# 		hoja.cell(4, 13).fill = factory.color_fondo('CCC0DA')				
	# 	hoja.row_dimensions[4].height = float(18)
	# 	hoja.cell(3, 12).fill = factory.color_fondo('CCC0DA')				
		
	# 	hoja.merge_cells("H3:I3")		
	# 	hoja.merge_cells("J3:K3")					
	# 	hoja.merge_cells("L3:M3")					

	# 	# DETALLE ............................
	# 	tfilas = len(self.rst_detalle)
	# 	tfilas2 = 5
	# 	for fila, data in enumerate(self.rst_detalle, start=5):
	# 		avanza = (float(fila-3)/tfilas)*100
	# 		self.barra.emit(avanza)
		
	# 		for columna, dato in enumerate(data, start=1):
	# 			hoja.cell(fila, columna).value = dato
	# 			hoja.cell(fila, columna).border = factory.border
	# 			hoja.cell(fila, columna).font = factory.letra('Calibri', '232323', 8)
	# 			hoja.cell(fila, columna).alignment = factory.centrar_centro_ajustado
	# 			hoja.cell(fila, 1).alignment = factory.centrar_left_ajustado_sangria
	# 			hoja.cell(fila, 2).alignment = factory.centrar_left_ajustado_sangria
	# 			hoja.cell(fila, 6).alignment = factory.centrar_left_ajustado_sangria
	# 			hoja.cell(fila, 14).alignment = factory.centrar_left_ajustado_sangria
	# 			hoja.cell(fila,8).alignment= factory.centrar_right_sangria
	# 			hoja.cell(fila,9).alignment= factory.centrar_right_sangria
	# 			hoja.cell(fila,10).alignment= factory.centrar_right_sangria
	# 			hoja.cell(fila,11).alignment= factory.centrar_right_sangria
	# 			hoja.cell(fila,12).alignment= factory.centrar_right_sangria
	# 			hoja.cell(fila,13).alignment= factory.centrar_right_sangria
	# 			hoja.cell(fila, 8).number_format = '#,##0.00'
	# 			hoja.cell(fila, 9).number_format = '#,##0.00'
	# 			hoja.cell(fila, 10).number_format = '#,##0.00'
	# 			hoja.cell(fila, 11).number_format = '#,##0.00'
	# 			hoja.cell(fila, 12).number_format = '#,##0.00'
	# 			hoja.cell(fila, 13).number_format = '#,##0.00'
	# 			hoja.cell(fila, 4).number_format = 'dd-mm-yyyy'
	# 			hoja.cell(fila, 5).number_format = 'dd-mm-yyyy'

	# 		# color empresas ..........
	# 		if data[0] == 'Lotransa':
	# 			hoja.cell(fila, 1).fill = factory.color_fondo('FFFF8F')	
	# 		elif data[0] == 'Translogistic':
	# 			hoja.cell(fila, 1).fill = factory.color_fondo('B7DEE8')	
	# 		elif data[0] == 'Paucar Inter':
	# 			hoja.cell(fila, 1).fill = factory.color_fondo('BCE292')	

	# 		color = '229954'
	# 		if data[13] == 'VC':
	# 			valor = 'Vencida'
	# 			color = 'E74C3C'
	# 		elif data[13] == 'PV':
	# 			valor = 'Por Vencer'
	# 			color = '206594'
	# 		elif data[13] == 'PD':
	# 			valor = 'Pendiente'
	# 			color = 'D4AC0D'
	# 		elif data[13] == 'PR':
	# 			valor = 'Parcial'
	# 			color = '00A1DA'
	# 		else:
	# 			valor = 'Finalizado'
	# 			color = '229954'
	# 		hoja.cell(fila, 14).font = factory.letra('Calibri', color, 8)
	# 		hoja.cell(fila, 14).value = valor


	# 		if data[14] > 0:
	# 			hoja.cell(fila, 15).font = factory.letra('Calibri', 'FF0000', 8)
	# 			hoja.cell(fila, 15).number_format = '0'

	# 		if data[8] == 0:
	# 			hoja.cell(fila, 9).value = '-'
	# 		if data[9] == 0:
	# 			hoja.cell(fila, 10).value = '-'
	# 		if data[10] == 0:
	# 			hoja.cell(fila, 11).value = '-'
	# 		if data[11] == 0:
	# 			hoja.cell(fila, 12).value = '-'
	# 		if data[12] == 0:
	# 			hoja.cell(fila, 13).value = '-'
	
	# 		if data[14] == 0:
	# 			hoja.cell(fila, 15).value = ''

	# 	# ocultar columnas y poner total general report clientes :
	# 	# if self.tipo_registro == 'CHECKED':
	# 	# 	hoja.column_dimensions.group(start='J', end='M', hidden=True)
		
	# 	hoja.freeze_panes = 'F5'
	# 	hoja.auto_filter.ref = "A4:P4"

	# 	# suma de filtro :
	# 	hoja['G1'] = 'Total Filtro   :   '
	# 	hoja['H1'] = f'=SUBTOTAL(109, H5:I{fila})'
		
	# 	hoja.cell(1, 7).font = factory.letraBold('Calibri', '000000', 9)
	# 	hoja.cell(1, 8).font = factory.letraBold('Calibri', 'FFFFFF', 10)
	# 	hoja.cell(1, 7).alignment = factory.centrar_right
	# 	hoja.cell(1, 8).alignment = factory.centrar_right_sangria
	# 	hoja.cell(1, 8).number_format = '#,##0.00'
	# 	hoja.cell(1, 8).fill = factory.color_fondo('244062')				

	# 	return factory.guardar_libro(libro, 'file_reports/list_downloads/')


	def crea_reporte(self):
		array_anchos = [13, 12, 12, 12, 12, 35, 9, 13, 13, 13, 12, 10]
		lista_print= [82, 0.32, 0.32, 0.35, 0.35, 0.32]
		factory = MyExcelReportFactory('CUENTAS POR COBRAR - Report. General Resumido', array_anchos, lista_print, '1', self.parent)
		factory.run_contenido_libro()
		libro = factory.libro
		hoja = factory.hoja

		# Titulo Principal ***********************************************************
		# ****************************************************************************
		hoja['A1'] = 'REPORTE GENERAL RESUMIDO - CUENTAS POR COBRAR   :'
		hoja['A1'].font = factory.letraBold('Calibri', '232323', 12)
		hoja['A1'].alignment = factory.centrar_left_ajustado_sangria
		hoja.row_dimensions[1].height = 22
		hoja['A1'].border = factory.border_bottom
		hoja.merge_cells("A1:E1")		
	
		# .........................................
		cabecera_tabla = ('Empresa', 'Nro Factura', 'Tipo de Pago', 'Fecha FT.', 'Fecha Vcto.', 'Cliente', 'Moneda', 'Total Factura',
		 'Cobrado', 'Saldo', 'Status', 'Dias Vcto') 
		for columna, dato in enumerate(cabecera_tabla, start=1):
			hoja.cell(3, columna).value = dato
			hoja.cell(3, columna).border = factory.border
			hoja.cell(4, columna).border = factory.border
			hoja.cell(3, columna).alignment = factory.centrarTexto
			hoja.cell(3, columna).font = factory.letraBold('CalibrI', '232323', 9)
			hoja.cell(3, columna).fill = factory.color_fondo('BDD7EE')				
		hoja.row_dimensions[3].height = float(20)

		# DETALLE ............................
		tfilas = len(self.rst_detalle)
		tfilas2 = 5
		for fila, data in enumerate(self.rst_detalle, start=4):
			avanza = (float(fila-3)/tfilas)*100
			self.barra.emit(avanza)
		
			for columna, dato in enumerate(data, start=1):
				hoja.cell(fila, columna).value = dato
				hoja.cell(fila, columna).border = factory.border
				hoja.cell(fila, columna).font = factory.letra('Calibri', '232323', 8)
				hoja.cell(fila, columna).alignment = factory.centrar_centro_ajustado
				hoja.cell(fila, 1).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 2).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 6).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 11).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila,8).alignment= factory.centrar_right_sangria
				hoja.cell(fila,9).alignment= factory.centrar_right_sangria
				hoja.cell(fila,10).alignment= factory.centrar_right_sangria
				hoja.cell(fila, 8).number_format = '#,##0.00'
				hoja.cell(fila, 9).number_format = '#,##0.00'
				hoja.cell(fila, 10).number_format = '#,##0.00'
				hoja.cell(fila, 4).number_format = 'dd-mm-yyyy;@'
				hoja.cell(fila, 5).number_format = 'dd-mm-yyyy;@'

			# color empresas ..........
			if data[0] == 'Lotransa':
				hoja.cell(fila, 1).fill = factory.color_fondo('FFFF8F')	
			elif data[0] == 'Translogistic':
				hoja.cell(fila, 1).fill = factory.color_fondo('B7DEE8')	
			elif data[0] == 'Paucar Inter':
				hoja.cell(fila, 1).fill = factory.color_fondo('BCE292')	

			# color de estatus ..................
			color = '229954'
			if data[10] == 'VC':
				valor = 'Vencida'
				color = 'E74C3C'
			elif data[10] == 'PV':
				valor = 'Por Vencer'
				color = '206594'
			elif data[10] == 'PD':
				valor = 'Pendiente'
				color = 'D4AC0D'
			elif data[10] == 'PR':
				valor = 'Parcial'
				color = '00A1DA'
			else:
				valor = 'Finalizado'
				color = '229954'
			hoja.cell(fila,11).font = factory.letra('Calibri', color, 8)
			hoja.cell(fila, 11).value = valor

			# ...................................
			if int(data[9]) == 0:
				hoja.cell(fila, 10).value = '-'
			if data[8] == 0:
				hoja.cell(fila, 9).value = '-'
	
			# color de dias vcto .................
			if data[11] > 0:
				hoja.cell(fila, 12).font = factory.letra('Calibri', 'FF0000', 8)
				hoja.cell(fila, 12).number_format = '0'

			if data[11] == 0:
				# hoja.cell(fila, 10).font = factory.letra('Calibri', 'FF0000', 8)
				hoja.cell(fila, 12).value = ''

		hoja.freeze_panes = 'F4'
		hoja.auto_filter.ref = "A3:L3"

		# suma de filtro :
		hoja['G1'] = 'Total x Cobrar   :   '
		hoja['H1'] = f'=SUBTOTAL(109, J4:J{fila})'
		
		hoja.cell(1, 7).font = factory.letraBold('Calibri', '000000', 9)
		hoja.cell(1, 8).font = factory.letraBold('Calibri', 'FFFFFF', 10)
		hoja.cell(1, 7).alignment = factory.centrar_right
		hoja.cell(1, 8).alignment = factory.centrar_right_sangria
		hoja.cell(1, 8).number_format = '#,##0.00'
		hoja.cell(1, 8).fill = factory.color_fondo('244062')				


		return factory.guardar_libro(libro, 'file_reports/list_downloads/')
