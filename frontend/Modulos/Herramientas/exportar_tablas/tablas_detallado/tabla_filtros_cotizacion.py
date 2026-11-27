from time import sleep

from Modulos.Herramientas.excel_report_factory import MyExcelReportFactory
from Modulos.Herramientas.progress_manager import progressManager

class reportTablaCotizaciones():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra

	def crea_reporte(self):
		array_anchos = [15, 12, 14, 32, 9, 19, 19, 28, 12, 10, 10, 13, 13, 14]
		lista_print= [63, 0.32, 0.32, 0.35, 0.35, 0.32]
		factory = MyExcelReportFactory('COTIZACION - Report_Mov. Detallado', array_anchos, lista_print, '1', self.parent)
		factory.run_contenido_libro()
		libro = factory.libro
		hoja = factory.hoja

		# Titulo Principal ***********************************************************
		# ****************************************************************************
		# factory.agregar_image('paucar_manif.jpg')

		hoja['A1'] = 'REPORTE DETALLADO - COTIZACION'
		hoja['A1'].font = factory.letraBold('Calibri', '000000', 12)
		hoja['A1'].alignment = factory.centrar_centro_ajustado
		hoja.row_dimensions[1].height = 22
		hoja['A1'].border = factory.border_bottom
		hoja.merge_cells("A1:N1")		
		
		# .........................................
		cabecera_tabla = ('Id. Registro.', 'Fecha', 'Ruc', 'Razon Social Cliente', 'Mon.', 'Origen',
		 'Destino' , 'Detalle', 'T. Unidad', 'Capacidad', 'Cantidad', 'P. Unitario', 'Total', 'Empresa') 
		for columna, dato in enumerate(cabecera_tabla, start=1):
			hoja.cell(3, columna).value = dato
			hoja.cell(3, columna).border = factory.border
			hoja.cell(3, columna).alignment = factory.centrarTexto
			hoja.cell(3, columna).font = factory.letraBold('CalibrI', 'FFFFFF', 9)
			hoja.cell(3, columna).fill = factory.color_fondo('0070C0')				
		hoja.row_dimensions[3].height = float(20)
		
		# DETALLE ............................
		tfilas = len(self.rst_detalle)
		for fila, data in enumerate(self.rst_detalle, start=4):
			# self.barra.update_progress(tfilas, fila-3)
			avanza = (float(fila-3)/tfilas)*100
			self.barra.emit(avanza)

			for columna, dato in enumerate(data, start=1):
				hoja.cell(fila, columna).value = dato
				hoja.cell(fila, columna).border = factory.border
				hoja.cell(fila, columna).font = factory.letra('Calibri', '000000', 8)
				hoja.cell(fila, columna).alignment = factory.centrarTexto
				hoja.cell(fila, 4).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 6).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 7).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 8).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 14).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila,12).alignment= factory.centrar_right_sangria
				hoja.cell(fila,13).alignment= factory.centrar_right_sangria
				hoja.cell(fila, 12).number_format = '#,##0.00'
				hoja.cell(fila, 13).number_format = '#,##0.00'
				hoja.cell(fila, 2).number_format = 'dd-mm-yyyy'
		
		return factory.guardar_libro(libro, 'file_reports/list_downloads/')
		 