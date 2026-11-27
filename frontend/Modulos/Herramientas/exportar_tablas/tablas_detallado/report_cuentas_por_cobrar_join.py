from Modulos.Herramientas.excel_report_factory import MyExcelReportFactory
from Modulos.Herramientas.progress_manager import progressManager


class reportTablaCxcJoin():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra

	def crea_reporte(self):
		array_anchos = [13, 15, 11, 11, 11, 28, 18, 24, 16, 25, 20, 9, 13, 13, 13, 12, 7]
		lista_print= [55, 0.22, 0.22, 0.35, 0.35, 0.32]
		factory = MyExcelReportFactory('REPORTE UNIFICADO - CUENTAS POR COBRAR', array_anchos, lista_print, '1', self.parent)
		factory.run_contenido_libro()
		libro = factory.libro
		hoja = factory.hoja

		# Titulo Principal ***********************************************************
		# ****************************************************************************
		# factory.agregar_image('paucar_manif.jpg')

		hoja['A1'] = 'REPORTE GENERAL UNIFICADO - CUENTAS POR COBRAR :'
		hoja['A1'].font = factory.letraBold('Calibri', '000000', 12)
		hoja['A1'].alignment = factory.centrar_left_ajustado_sangria
		hoja.row_dimensions[1].height = 22
		hoja.merge_cells("A1:E2")		
		for row in hoja['A1:E2']:
			for cell in row:
				cell.border = factory.border_bottom
	# hoja['A2'].border = factory.border_bottom

		# .........................................
		cabecera_tabla = ('Empresa', 'Nro Documento', 'Tipo de Pago', 'Fecha FT.', 'Fecha Vcto.', 'Cliente', 'Alias', 'Ruta', 'Placas', 'Conductor', 
			'Detalle', 'Moneda', 'Total Flete', 'Total Cobrado', 'Saldo', 'Status', 'D. Vcto') 
		for columna, dato in enumerate(cabecera_tabla, start=1):
			hoja.cell(4, columna).value = dato
			hoja.cell(4, columna).border = factory.border
			hoja.cell(4, columna).border = factory.border
			hoja.cell(4, columna).alignment = factory.centrarTexto
			hoja.cell(4, columna).font = factory.letraBold('CalibrI', '232323', 9)
			hoja.cell(4, columna).fill = factory.color_fondo('BDD7EE')				
		hoja.row_dimensions[4].height = float(25)

		# DETALLE ............................
		tfilas = len(self.rst_detalle)
		tfilas2 = 5
		for fila, data in enumerate(self.rst_detalle, start=5):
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
				hoja.cell(fila, 7).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 8).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 10).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 11).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila, 16).alignment = factory.centrar_left_ajustado_sangria
				hoja.cell(fila,13).alignment= factory.centrar_right_sangria
				hoja.cell(fila,14).alignment= factory.centrar_right_sangria
				hoja.cell(fila,15).alignment= factory.centrar_right_sangria
				hoja.cell(fila, 13).number_format = '#,##0.00'
				hoja.cell(fila, 14).number_format = '#,##0.00'
				hoja.cell(fila, 15).number_format = '#,##0.00'
				hoja.cell(fila, 4).number_format = 'dd-mm-yyyy'
				hoja.cell(fila, 5).number_format = 'dd-mm-yyyy'

			# color empresas ..........
			if data[0] == 'Lotransa':
				hoja.cell(fila, 1).fill = factory.color_fondo('FFFF8F')	
			elif data[0] == 'Translogistic':
				hoja.cell(fila, 1).fill = factory.color_fondo('B7DEE8')	
			elif data[0] == 'Paucar Inter':
				hoja.cell(fila, 1).fill = factory.color_fondo('BCE292')	

			color = '229954'
			if data[15] == 'VC':
				valor = 'Vencida'
				color = 'E74C3C'
			elif data[15] == 'PV':
				valor = 'Por Vencer'
				color = '206594'
			elif data[15] == 'PD':
				valor = 'Pendiente'
				color = 'D4AC0D'
			elif data[15] == 'PR':
				valor = 'Parcial'
				color = '00A1DA'
			else:
				valor = 'Finalizado'
				color = '229954'			
			hoja.cell(fila, 16).font = factory.letraBold('Calibri', color, 8)
			hoja.cell(fila, 16).value = valor

			# total cobrado valor cero 
			if data[13] == 0:
				hoja.cell(fila, 14).value = '-'

			# color de dias vcto .................
			if data[16] > 0:
				hoja.cell(fila, 17).font = factory.letra('Calibri', 'FF0000', 8)
				hoja.cell(fila, 17).number_format = '0'

			if data[16] == 0:
				# hoja.cell(fila, 10).font = factory.letra('Calibri', 'FF0000', 8)
				hoja.cell(fila, 17).value = ''

			
		# ocultar columnas y poner total general report clientes :
		# if self.tipo_registro == 'CHECKED':
		# 	hoja.column_dimensions.group(start='J', end='M', hidden=True)
		
		hoja.freeze_panes = 'G5'
		hoja.auto_filter.ref = "A4:Q4"

		# suma de filtro :
		hoja['G1'] = 'Total Soles   :   '
		hoja['H1'] = f'=SUMPRODUCT(SUBTOTAL(109, OFFSET(O5:O{fila}, ROW(O5:O{fila})-ROW(O5), 0, 1)), --(L5:L{fila}="SOL"))'
		hoja['G2'] = 'Total Dolares   :   '
		hoja['H2'] = f'=SUMPRODUCT(SUBTOTAL(109, OFFSET(O5:O{fila}, ROW(O5:O{fila})-ROW(O5), 0, 1)), --(L5:L{fila}="USD"))'
		# hoja['H1'] = f'=SUBTOTAL(109, N4:N{fila})'
		hoja["H1"].style = factory.estilo_soles
		hoja["H2"].style = factory.estilo_dolares
		
		hoja.cell(1, 7).font = factory.letraBold('Calibri', '000000', 9)
		hoja.cell(1, 8).font = factory.letraBold('Courier New', 'F2F2F2', 8)
		hoja.cell(2, 7).font = factory.letraBold('Calibri', '000000', 9)
		hoja.cell(2, 8).font = factory.letraBold('Courier New', 'F2F2F2', 8)
		
		hoja.cell(1, 7).alignment = factory.centrar_right
		hoja.cell(2, 7).alignment = factory.centrar_right
		# hoja.cell(1, 8).number_format = '#,##0.00'

		hoja.cell(1, 8).fill = factory.color_fondo('244062')				
		hoja.cell(1, 8).alignment = factory.centrar_right
		hoja.cell(2, 8).fill = factory.color_fondo('0070C0')				
		hoja.cell(2, 8).alignment = factory.centrar_right

		return factory.guardar_libro(libro, 'file_reports/list_downloads/')

