from Modulos.Herramientas.excel_report_factory import MyExcelReportFactory
from Modulos.Herramientas.progress_manager import progressManager


class reportTablaMasterGuiasFinanzas():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra

	def crea_reporte(self):
		array_anchos = [12, 11, 28, 13, 20, 24, 24, 17, 23, 8, 12.5, 12.5, 12.5, 34.5, 12]
		lista_print= [53, 0.31, 0.30, 0.32, 0.35, 0.32]
		factory = MyExcelReportFactory('MASTER GUIAS - INFO FINANZAS - Report.', array_anchos, lista_print, '1', self.parent)
		factory.run_contenido_libro()
		libro = factory.libro
		hoja = factory.hoja

		# Titulo Principal ***********************************************************
		# ****************************************************************************
		# factory.agregar_image('paucar_manif.jpg')

		hoja['A1'] = 'REPORTE GENERAL MASTER - GUIAS CON MOVIMIENTO FINANZAS  :'
		hoja['A1'].font = factory.letraBold('Calibri', '000000', 12)
		hoja['A1'].alignment = factory.centrar_left_ajustado_sangria
		hoja.row_dimensions[4].height = 22
		hoja.row_dimensions[1].height = 17.5
		hoja.row_dimensions[2].height = 17.5
		hoja.row_dimensions[3].height = 17.5

		hoja.merge_cells("A1:C3")		
		hoja['A3'].border = factory.border_bottom
		hoja['B3'].border = factory.border_bottom
		hoja['C3'].border = factory.border_bottom
		# hoja['D3'].border = factory.border_bottom
		
		# .........................................
		# columnas = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
		# 			'N','O', 'P','Q','R', 'S', 'T', 'U','V','W', 'X']
		# for colum in columnas:
		# 	hoja.merge_cells(f"{colum}3:{colum}4")		

		# .........................................
		cabecera_tabla = ('Empresa', 'Fecha C.', 'Cliente', 'Nro. factura', 'Guias Transp.', 'Ruta', 
			'Detalle', 'Placas', 'Conductor', 'Moneda', 'Total Inc. Igv', '', 'Total Facturado', 
			'Saldo Pendiente', 'Info Finanzas', 'Estatus Cobro') 
		for columna, dato in enumerate(cabecera_tabla, start=1):
			hoja.cell(5, columna).value = dato
			hoja.cell(5, columna).border = factory.border
			hoja.cell(5, columna).border = factory.border
			hoja.cell(5, columna).alignment = factory.centrarTexto
			hoja.cell(5, columna).font = factory.letraBold('CalibrI', '000000', 8)
			hoja.cell(5, columna).fill = factory.color_fondo('BDD7EE')				
			
		hoja.cell(5, 13).fill = factory.color_fondo('00B050')				
		hoja.cell(5, 14).fill = factory.color_fondo('0070C0')				
		hoja.cell(5, 14).font = factory.letraBold('CalibrI', 'FFFFFF', 8)				
		hoja.row_dimensions[5].height = float(28)
		
		# DETALLE ............................
		tfilas = len(self.rst_detalle)
		for fila, data in enumerate(self.rst_detalle, start=6):
			avanza = (float(fila-3)/tfilas)*100
			self.barra.emit(avanza)
		
			for columna, dato in enumerate(data, start=1):
				hoja.cell(fila, columna).value = dato
				hoja.cell(fila, columna).border = factory.border
				hoja.cell(fila, columna).font = factory.letra('Calibri', '000000', 8)
				hoja.cell(fila, columna).alignment = factory.centrar_centro_ajustado
				
				hoja.cell(fila, 1).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 3).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 4).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 6).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 7).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 9).alignment = factory.centrar_left_ajustado_sangria	
				hoja.cell(fila, 15).alignment = factory.centrar_left_ajustado_sangria	
				hoja.cell(fila, 16).alignment = factory.centrar_left_ajustado_sangria	

				hoja.cell(fila,11).alignment= factory.centrar_right_sangria
				hoja.cell(fila,13).alignment= factory.centrar_right_sangria
				hoja.cell(fila,14).alignment= factory.centrar_right_sangria
				hoja.cell(fila, 11).number_format = '#,##0.00'
				hoja.cell(fila, 13).number_format = '#,##0.00'
				hoja.cell(fila, 14).number_format = '#,##0.00'
				hoja.cell(fila, 2).number_format = 'dd-mm-yyyy;@'

			# color estados ...........
			if data[3] == 'Pendiente':
				hoja.cell(fila, 4).font = factory.letraBold('Calibri', 'FF2121', 8)
			elif data[3] == 'Sin Factura':
				hoja.cell(fila, 4).font = factory.letraBold('Calibri', '0070C0', 8)
			elif data[3] == 'Anulada':
				hoja.cell(fila, 4).font = factory.letraBold('Calibri', '7030A0', 8)
			
			# color empresas ..........
			if data[0] == 'Lotransa':
				hoja.cell(fila, 1).fill = factory.color_fondo('FFFF8F')	
			elif data[0] == 'Translogistic':
				hoja.cell(fila, 1).fill = factory.color_fondo('B7DEE8')	
			elif data[0] == 'Paucar Inter':
				hoja.cell(fila, 1).fill = factory.color_fondo('BCE292')	
			
			# MONTOS CON VALOR CERO ............
			if data[12] == 0:
				hoja.cell(fila, 13).value = '-'	
			if data[13] == 0:
				hoja.cell(fila, 14).value = '-'	

			# INFORMACION FINANZAS .............
			hoja.cell(fila, 15).font = factory.letra('Calibri', '963634', 8)
			if data[14].strip() == '':
				hoja.cell(fila, 15).value = '- -'

			# CALCULO DEl ESTADO DEL COBRO : PARCIAL O ATENDIDO ............
			cobrado = float(data[15]) if data[15]  else float('0.0')
			flete_facturado_sinft = float(data[16])

			color = '000000'
			valor = '-'
			# print('cobrado', cobrado, 'facturado' , flete_facturado_sinft , 'dcto', data[4])
			if data[14].strip() != "":
				if flete_facturado_sinft == cobrado: 
					valor = 'Finalizado'
					color = '00863D'
				else:
					valor = 'Parcial'
					color = '0077D0'
					if data[3] == 'Pendiente':
						valor = '-'	
			
			hoja.cell(fila, 16).value = valor
			hoja.cell(fila, 16).font = factory.letraBold('Calibri', color, 8)

		# ......................................
		hoja.delete_cols(12)
		hoja.delete_cols(16)
		hoja.freeze_panes = 'G6'
		hoja.auto_filter.ref = "A5:O5"
		
		# suma de Reporte :
		hoja['E1'] = 'Total Fletes  :'
		hoja['E2'] = 'Total Facturado  :'
		hoja['E3'] = 'Total Saldo Pendiente  :'
		
		hoja['F1'] = f'=SUBTOTAL(109, K6:K{fila})'
		hoja['F2'] = f'=SUBTOTAL(109, L6:L{fila})'
		hoja['F3'] = f'=SUBTOTAL(109, M6:M{fila})'
		# hoja['G1'] = f'=SUMPRODUCT(SUBTOTAL(109, OFFSET(K6:K{fila}, ROW(K6:K{fila})-ROW(K6), 0, 1)), --(J6:J{fila}="USD"))'
			
		for x in range(1, 4):
			hoja.cell(x, 5).font = factory.letraBold('Calibri', '000000', 9)
			hoja.cell(x, 6).font = factory.letraBold('Courier', 'F2F2F2', 8)
			
			hoja.cell(x, 5).alignment = factory.centrar_right_sangria
			hoja.cell(x, 6).alignment = factory.centrar_right_sangria
			# hoja.cell(x, 7).alignment = factory.centrar_right_sangria
			hoja.cell(x, 6).number_format = '#,##0.00'

		hoja.cell(2, 6).font = factory.letraBold('Courier', '000000', 8)	
		
		hoja.cell(1, 6).fill = factory.color_fondo('000000')				
		hoja.cell(2, 6).fill = factory.color_fondo('00B050')				
		hoja.cell(3, 6).fill = factory.color_fondo('0070C0')				
		
		# hoja.cell(1, 7).fill = factory.color_fondo('595959')				
		# hoja.cell(2, 7).fill = factory.color_fondo('92D050')				
		# hoja.cell(3, 7).fill = factory.color_fondo('00B0F0')				

		return factory.guardar_libro(libro, 'file_reports/list_downloads/')
		 
