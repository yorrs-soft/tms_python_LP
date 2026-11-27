from Modulos.Herramientas.excel_report_factory import MyExcelReportFactory
from Modulos.Herramientas.progress_manager import progressManager


class reportTablaMasterGuias():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra

	def crea_reporte(self):
		array_anchos = [12, 12, 12, 30, 15, 26, 20, 20, 25, 10, 10, 10, 14, 21, 
						21, 13, 9, 9, 10, 13, 13, 13, 13, 13]
		lista_print= [55, 0.32, 0.32, 0.35, 0.35, 0.32]
		factory = MyExcelReportFactory('MASTER GUIAS - Report. General', array_anchos, lista_print, '1', self.parent)
		factory.run_contenido_libro()
		libro = factory.libro
		hoja = factory.hoja

		# Titulo Principal ***********************************************************
		# ****************************************************************************
		# factory.agregar_image('paucar_manif.jpg')

		hoja['A1'] = 'REPORTE GENERAL MASTER - GUIAS   :'
		hoja['A1'].font = factory.letraBold('Calibri', '000000', 12)
		hoja['A1'].alignment = factory.centrar_left_ajustado_sangria
		hoja.row_dimensions[1].height = 22
		hoja['A1'].border = factory.border_bottom
		hoja.merge_cells("A1:D1")		
		
		# .........................................
		columnas = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
					'N','O', 'P','Q','R', 'S', 'T', 'U','V','W', 'X']
		for colum in columnas:
			hoja.merge_cells(f"{colum}3:{colum}4")		

		# .........................................
		cabecera_tabla = ('Empresa', 'Nro. factura', 'Fecha C.', 'Cliente', 'Guias Transp.', 'Guias Remit.',
		 'Punto de Carga', 'Punto de Descarga', 'Detalle', 'Tracto', 'Acoplado', 'Cambio T.', 'Tipo Unidad', 'Conductor', 'Reemplazo',
		  'Flete Pactado', 'Estiba', 'Desestiba', 'Falso Flete', 'Sub Total', 'Total Inc. Igv', '', 'Total Facturado', 'Saldo Pendiente') 
		for columna, dato in enumerate(cabecera_tabla, start=1):
			hoja.cell(3, columna).value = dato
			hoja.cell(3, columna).border = factory.border
			hoja.cell(4, columna).border = factory.border
			hoja.cell(3, columna).alignment = factory.centrarTexto
			hoja.cell(3, columna).font = factory.letraBold('CalibrI', '000000', 9)
			hoja.cell(3, columna).fill = factory.color_fondo('BDD7EE')				
			
		hoja.cell(3, 24).fill = factory.color_fondo('0070C0')				
		hoja.cell(3, 23).fill = factory.color_fondo('00B050')				
		hoja.cell(3, 24).font = factory.letraBold('CalibrI', 'FFFFFF', 9)				
		hoja.row_dimensions[3].height = float(20)
		
		# DETALLE ............................
		tfilas = len(self.rst_detalle)
		tfilas2 = 5

		for fila, data in enumerate(self.rst_detalle, start=5):
			avanza = (float(fila-3)/tfilas)*100
			self.barra.emit(avanza)
			
			for columna, dato in enumerate(data, start=1):
				hoja.cell(fila, columna).value = dato
				hoja.cell(fila, columna).border = factory.border
				hoja.cell(fila, columna).font = factory.letra('Calibri', '000000', 8)
				hoja.cell(fila, columna).alignment = factory.centrar_centro_ajustado
				hoja.cell(fila, 1).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 2).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 4).alignment = factory.centrar_left_ajustado_sangria
				# hoja.cell(fila, 8).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 9).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 14).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 15).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila,16).alignment= factory.centrar_right_sangria
				hoja.cell(fila,17).alignment= factory.centrar_right_sangria
				hoja.cell(fila,18).alignment= factory.centrar_right_sangria
				hoja.cell(fila,19).alignment= factory.centrar_right_sangria
				hoja.cell(fila,20).alignment= factory.centrar_right_sangria
				hoja.cell(fila,21).alignment= factory.centrar_right_sangria
				hoja.cell(fila,23).alignment= factory.centrar_right_sangria
				hoja.cell(fila,24).alignment= factory.centrar_right_sangria
				hoja.cell(fila, 16).number_format = '#,##0.00'
				hoja.cell(fila, 20).number_format = '#,##0.00'
				hoja.cell(fila, 21).number_format = '#,##0.00'
				hoja.cell(fila, 23).number_format = '#,##0.00'
				hoja.cell(fila, 24).number_format = '#,##0.00'
				hoja.cell(fila, 3).number_format = 'dd-mm-yyyy;@'

			# color estados ...........
			if data[1] == 'Pendiente':
				hoja.cell(fila, 2).font = factory.letraBold('Calibri', 'FF2121', 8)
			elif data[1] == 'Sin Factura':
				hoja.cell(fila, 2).font = factory.letraBold('Calibri', '0070C0', 8)
			elif data[1] == 'Anulada':
				hoja.cell(fila, 2).font = factory.letraBold('Calibri', '7030A0', 8)
			
			# color empresas ..........
			if data[0] == 'Lotransa':
				hoja.cell(fila, 1).fill = factory.color_fondo('FFFF8F')	
			elif data[0] == 'Translogistic':
				hoja.cell(fila, 1).fill = factory.color_fondo('B7DEE8')	
			elif data[0] == 'Paucar Inter':
				hoja.cell(fila, 1).fill = factory.color_fondo('BCE292')	
				
			if data[22] == 0:
				hoja.cell(fila, 23).value = '-'	
			if data[23] == 0:
				hoja.cell(fila, 24).value = '-'	
		
		hoja.column_dimensions['L'].hidden = True
		hoja.column_dimensions['M'].hidden = True
		hoja.column_dimensions['O'].hidden = True
		hoja.delete_cols(22)
		
		hoja.freeze_panes = 'H5'
		hoja.auto_filter.ref = "A4:w4"
		# suma de filtro :
		hoja['F1'] = 'Total Filtro - Totales   :   '
		# hoja['G1'] = f"=SUM(T5:T{fila})"
		hoja['G1'] = f'=SUBTOTAL(109, W5:W{fila})'
		
		hoja.cell(1, 6).font = factory.letraBold('Calibri', '000000', 9)
		hoja.cell(1, 7).font = factory.letraBold('Calibri', 'FFFFFF', 11)
		hoja.cell(1, 6).alignment = factory.centrar_right
		hoja.cell(1, 7).alignment = factory.centrar_centro_ajustado
		hoja.cell(1, 7).number_format = '#,##0.00'
		hoja.cell(1, 7).fill = factory.color_fondo('000000')				

		return factory.guardar_libro(libro, 'file_reports/list_downloads/')
		 
