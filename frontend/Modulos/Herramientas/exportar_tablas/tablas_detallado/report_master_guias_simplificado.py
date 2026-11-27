from Modulos.Herramientas.excel_report_factory import MyExcelReportFactory
from Modulos.Herramientas.progress_manager import progressManager
import time


class reportTablaMasterGuiasSimplificado():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra

	def crea_reporte(self):
		ini = time.time()

		array_anchos = [12, 12, 10, 11, 30, 16, 26, 25, 25, 18, 23, 8, 12.5, 12.5, 12.5, 12.5, 12.5]
		lista_print= [53, 0.30, 0.30, 0.35, 0.35, 0.32]
		factory = MyExcelReportFactory('MASTER GUIAS SIMPLIFICADO - Report. General', array_anchos, lista_print, '1', self.parent)
		factory.run_contenido_libro()
		libro = factory.libro
		hoja = factory.hoja

		# Titulo Principal ***********************************************************
		# ****************************************************************************
		# factory.agregar_image('paucar_manif.jpg')

		hoja['A1'] = 'REPORTE GENERAL MASTER - GUIAS SIMPLIFICADO  :'
		hoja['A1'].font = factory.letraBold('Calibri', '000000', 12)
		hoja['A1'].alignment = factory.centrar_left_ajustado_sangria
		hoja.row_dimensions[4].height = 22
		hoja.row_dimensions[1].height = 18
		hoja.row_dimensions[2].height = 18
		hoja.row_dimensions[3].height = 18

		hoja.merge_cells("A1:D3")		
		hoja['A3'].border = factory.border_bottom
		hoja['B3'].border = factory.border_bottom
		hoja['C3'].border = factory.border_bottom
		hoja['D3'].border = factory.border_bottom
	
		# .........................................
		cabecera_tabla = ('Empresa', 'Nro. factura', 'Tipo Registro', 'Fecha C.', 'Cliente', 'Guias Transp.', 'Guias Remit.',
		 'Ruta', 'Detalle', 'Placas', 'Conductor', 'Moneda', 'Sub Total', 'Total Inc. Igv', '', 'Total Facturado', 'Saldo Pendiente') 
		for columna, dato in enumerate(cabecera_tabla, start=1):
			hoja.cell(5, columna).value = dato
			hoja.cell(5, columna).border = factory.border
			hoja.cell(5, columna).border = factory.border
			hoja.cell(5, columna).alignment = factory.centrarTexto
			hoja.cell(5, columna).font = factory.letraBold('CalibrI', '000000', 8)
			hoja.cell(5, columna).fill = factory.color_fondo('BDD7EE')				
			
		hoja.cell(5, 16).fill = factory.color_fondo('00B050')				
		hoja.cell(5, 17).fill = factory.color_fondo('0070C0')				
		hoja.cell(5, 17).font = factory.letraBold('CalibrI', 'FFFFFF', 8)				
		hoja.row_dimensions[5].height = float(28)

		# Cacheamos estilos de cabecera
		borde_comun = factory.border
		# font_cabecera = factory.letraBold('Calibri', '000000', 8)
		# relleno_cabecera = factory.color_fondo('BDD7EE')
		# align_centro = factory.centrarTexto

		# DETALLE ....................................
		# ............................................

		font_normal = factory.letra('Calibri', '000000', 8)
		font_roja = factory.letraBold('Calibri', 'FF2121', 8)
		font_azul = factory.letraBold('Calibri', '0070C0', 8)
		font_morada = factory.letraBold('Calibri', '7030A0', 8)
		
		relleno_amarillo = factory.color_fondo('FFFF8F')
		relleno_celeste = factory.color_fondo('B7DEE8')
		relleno_verde = factory.color_fondo('BCE292')
		
		align_left_sangria = factory.centrar_left_ajustado_sangria
		align_center_wrap = factory.centrar_centro_ajustado
		align_right_sangria = factory.centrar_right_sangria
		
		fmt_numero = '#,##0.00'
		fmt_fecha = 'dd-mm-yyyy;@'



		tfilas = len(self.rst_detalle)
		for fila_idx, data in enumerate(self.rst_detalle, start=6):
			# OPTIMIZACIÓN: Solo emitir señal a la barra cada 50 filas
			avanza = (float(fila_idx-3)/tfilas)*100
			# if fila_idx % 50 == 0 or fila_idx == tfilas + 5:
			self.barra.emit(avanza)

			# Variables de control para lógica condicional
			empresa = data[0]
			estado = data[1]
			total_fact = data[15] # Indice original antes de borrar columna
			saldo_pend = data[16]

			for columna, dato in enumerate(data, start=1):
				cell = hoja.cell(fila_idx, columna)
				cell.value = dato
				cell.border = borde_comun
				cell.font = font_normal
				
				# Lógica de alineación y formato agrupada por columnas
				# Izquierda (Default en tu código original para la mayoria, pero especificamos)
				if columna in [1, 2, 3, 5, 8, 9, 11, 15]: 
					cell.alignment = align_left_sangria
					
				# Centro
				elif columna in [4, 6, 7, 10, 12]:
					cell.alignment = align_center_wrap
					if columna == 4:
						cell.number_format = fmt_fecha
						
				# Derecha (Numericos)
				elif columna in [13, 14, 16, 17]:
					cell.alignment = align_right_sangria
					cell.number_format = fmt_numero

			# --- Estilos Condicionales (Usando objetos cacheados) ---
			
			# Color Estados
			if estado == 'Pendiente':
				hoja.cell(fila_idx, 2).font = font_roja
			elif estado == 'Sin Factura':
				hoja.cell(fila_idx, 2).font = font_azul
			elif estado == 'Anulada':
				hoja.cell(fila_idx, 2).font = font_morada
			
			# Color Empresas
			if empresa == 'Lotransa':
				hoja.cell(fila_idx, 1).fill = relleno_amarillo
			elif empresa == 'Translogistic':
				hoja.cell(fila_idx, 1).fill = relleno_celeste
			elif empresa == 'Paucar Inter':
				hoja.cell(fila_idx, 1).fill = relleno_verde
			
			# Datos con valor cero
			if total_fact == 0:
				hoja.cell(fila_idx, 16).value = '-'    
			if saldo_pend == 0:
				hoja.cell(fila_idx, 17).value = '-'
			
			# for columna, dato in enumerate(data, start=1):
			# 	hoja.cell(fila, columna).value = dato
			# 	hoja.cell(fila, columna).border = factory.border
			# 	hoja.cell(fila, columna).font = factory.letra('Calibri', '000000', 8)
			# 	hoja.cell(fila, columna).alignment = factory.centrar_left_ajustado_sangria
			# 	hoja.cell(fila, 4).alignment= factory.centrar_centro_ajustado
			# 	hoja.cell(fila, 6).alignment= factory.centrar_centro_ajustado
			# 	hoja.cell(fila, 7).alignment= factory.centrar_centro_ajustado
			# 	hoja.cell(fila, 10).alignment= factory.centrar_centro_ajustado
			# 	hoja.cell(fila, 12).alignment= factory.centrar_centro_ajustado
				
			# 	hoja.cell(fila, 13).alignment= factory.centrar_right_sangria
			# 	hoja.cell(fila, 14).alignment= factory.centrar_right_sangria
			# 	hoja.cell(fila, 16).alignment= factory.centrar_right_sangria
			# 	hoja.cell(fila, 17).alignment= factory.centrar_right_sangria
			# 	hoja.cell(fila, 13).number_format = '#,##0.00'
			# 	hoja.cell(fila, 14).number_format = '#,##0.00'
			# 	hoja.cell(fila, 16).number_format = '#,##0.00'
			# 	hoja.cell(fila, 17).number_format = '#,##0.00'
			# 	hoja.cell(fila, 4).number_format = 'dd-mm-yyyy;@'

			# # color estados ...........
			# if data[1] == 'Pendiente':
			# 	hoja.cell(fila, 2).font = factory.letraBold('Calibri', 'FF2121', 8)
			# elif data[1] == 'Sin Factura':
			# 	hoja.cell(fila, 2).font = factory.letraBold('Calibri', '0070C0', 8)
			# elif data[1] == 'Anulada':
			# 	hoja.cell(fila, 2).font = factory.letraBold('Calibri', '7030A0', 8)
			
			# # color empresas ..........
			# if data[0] == 'Lotransa':
			# 	hoja.cell(fila, 1).fill = factory.color_fondo('FFFF8F')	
			# elif data[0] == 'Translogistic':
			# 	hoja.cell(fila, 1).fill = factory.color_fondo('B7DEE8')	
			# elif data[0] == 'Paucar Inter':
			# 	hoja.cell(fila, 1).fill = factory.color_fondo('BCE292')	
			
			# # datos con valor cero	
			# if data[15] == 0:
			# 	hoja.cell(fila, 16).value = '-'	
			# if data[16] == 0:
			# 	hoja.cell(fila, 17).value = '-'	

		
		hoja.delete_cols(15)
		hoja.freeze_panes = 'H6'
		hoja.auto_filter.ref = "A5:P5"
		
		# suma de filtro :
		hoja['E1'] = 'Total Fletes  :'
		hoja['E2'] = 'Total Facturado  :'
		hoja['E3'] = 'Total Saldo Pendiente  :'
		
		hoja['F1'] = f'=SUBTOTAL(109, N6:N{fila_idx})'
		hoja['F2'] = f'=SUBTOTAL(109, O6:O{fila_idx})'
		hoja['F3'] = f'=SUBTOTAL(109, P6:P{fila_idx})'
		
		for x in range(1, 4):
			hoja.cell(x, 5).font = factory.letraBold('Calibri', '000000', 8)
			hoja.cell(x, 6).font = factory.letraBold('Courier', 'F2F2F2', 8)
			
			hoja.cell(x, 5).alignment = factory.centrar_right_sangria
			hoja.cell(x, 6).alignment = factory.centrar_right_sangria
			hoja.cell(x, 6).number_format = '#,##0.00'
		
		hoja.cell(2, 6).font = factory.letraBold('Courier', '000000', 8)				
		
		hoja.cell(1, 6).fill = factory.color_fondo('000000')				
		hoja.cell(2, 6).fill = factory.color_fondo('00B050')				
		hoja.cell(3, 6).fill = factory.color_fondo('0070C0')				

		print(time.time() - ini, 'segundos reporte normal')

		return factory.guardar_libro(libro, 'file_reports/list_downloads/')
		 
