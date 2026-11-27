from Modulos.Herramientas.excel_report_factory import MyExcelReportFactory
from Modulos.Herramientas.progress_manager import progressManager

class reportTablaGuiasXc():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra

	def crea_reporte(self):
		array_anchos = [13, 12, 16, 28, 17, 17, 32, 32, 13, 13, 13, 12]
		lista_print= [65, 0.32, 0.32, 0.35, 0.35, 0.32]
		factory = MyExcelReportFactory('GUIAS SIN FACTURA - POR COBRAR - Report. General', array_anchos, lista_print, '1', self.parent)
		factory.run_contenido_libro()
		libro = factory.libro
		hoja = factory.hoja

		# Titulo Principal ***********************************************************
		# ****************************************************************************
		hoja['A1'] = 'REPORTE GENERAL - GUIAS SIN FACTURA POR COBRAR   :'
		hoja['A1'].font = factory.letraBold('Calibri', '000000', 12)
		hoja['A1'].alignment = factory.centrar_left_ajustado_sangria
		hoja.row_dimensions[1].height = 22
		hoja['A1'].border = factory.border_bottom
		hoja.merge_cells("A1:H1")		
		
		# .........................................
		cabecera_tabla = ('Empresa','Fecha', 'Nro Guias', 'Cliente', 'Alias', 'Placas', 'Conductor', 
				'Detalle', 'Total Flete', 'T. Cobrado', 'Saldo', 'Status') 
		for columna, dato in enumerate(cabecera_tabla, start=1):
			hoja.cell(4, columna).value = dato
			hoja.cell(4, columna).border = factory.border
			hoja.cell(4, columna).border = factory.border
			hoja.cell(4, columna).alignment = factory.centrarTexto
			hoja.cell(4, columna).font = factory.letraBold('CalibrI', '232323', 9)
			hoja.cell(4, columna).fill = factory.color_fondo('BDD7EE')				
		hoja.row_dimensions[4].height = float(22)

		# DETALLE ............................
		tfilas = len(self.rst_detalle)
		tfilas2 = 5
		for fila, data in enumerate(self.rst_detalle, start=5):
			avanza = (float(fila-4)/tfilas)*100
			self.barra.emit(avanza)
		
			for columna, dato in enumerate(data, start=1):
				hoja.cell(fila, columna).value = dato
				hoja.cell(fila, columna).border = factory.border
				hoja.cell(fila, columna).font = factory.letra('Calibri', '232323', 8)
				hoja.cell(fila, columna).alignment = factory.centrar_centro_ajustado
				hoja.cell(fila, 1).alignment = factory.centrar_left_Sangria
				hoja.cell(fila, 4).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 5).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 7).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 8).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 9).alignment= factory.centrar_right_sangria
				hoja.cell(fila, 10).alignment= factory.centrar_right_sangria
				hoja.cell(fila, 11).alignment= factory.centrar_right_sangria
				hoja.cell(fila, 12).alignment= factory.centrar_left_Sangria
				hoja.cell(fila, 9).number_format = '#,##0.00'
				hoja.cell(fila, 10).number_format = '#,##0.00'
				hoja.cell(fila, 11).number_format = '#,##0.00'
				hoja.cell(fila, 2).number_format = 'dd-mm-yyyy;@'
			
			# color empresas ..........
			if data[0] == 'Lotransa':
				hoja.cell(fila, 1).fill = factory.color_fondo('FFFF8F')	
			elif data[0] == 'Translogistic':
				hoja.cell(fila, 1).fill = factory.color_fondo('B7DEE8')	
			elif data[0] == 'Paucar Inter':
				hoja.cell(fila, 1).fill = factory.color_fondo('BCE292')	

			color = '229954'
			if data[11] == 'PD':
				valor = 'Pendiente'
				color = 'E74C3C'
			elif data[11] == 'PR':
				valor = 'Parcial'
				color : '00A1DA'
			else:
				valor = 'Finalizado'
				color = '229954'
			hoja.cell(fila, 12).font = factory.letraBold('Calibri', color, 8)
			hoja.cell(fila, 12).value = valor

		
		hoja.freeze_panes = 'G5'
		hoja.auto_filter.ref = "A4:L4"

		# suma de filtro :
		hoja['G2'] = 'Total Guias   :   '
		hoja['H2'] = f'=SUBTOTAL(109, k5:k{fila})'
		
		hoja.cell(2, 7).font = factory.letraBold('Calibri', '000000', 9)
		hoja.cell(2, 8).font = factory.letraBold('Calibri', 'FFFFFF', 10)
		hoja.cell(2, 7).alignment = factory.centrar_right
		hoja.cell(2, 8).alignment = factory.centrar_right_sangria
		hoja.cell(2, 8).number_format = '#,##0.00'
		hoja.cell(2, 8).fill = factory.color_fondo('244062')				

		return factory.guardar_libro(libro, 'file_reports/list_downloads/')
