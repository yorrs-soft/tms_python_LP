import time
import os


from PyQt5.QtWidgets import QApplication
from mi_motor_excel import ExcelRapido, Estilo #type:ignore
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

class reporteGastosManteAcumuladoPlaca():
	# def __init__(self, rst_detalle, barra, parent=None, **kwargs):
	def __init__(self, rst_detalle, barra, placa=None, parent=None):
		self.parent = parent
		self.rst_detalle = rst_detalle
		self.barra = barra
		self.placa = placa
			
		# self.placa = kwargs.get('placa', '-')

	def crea_reporte(self):
		try:
			color_border = "#808080"
			nombre_archivo = "GASTOS DETALLADO PLACA.xlsx"
			# ruta_default = os.path.join("file_reports/list_downloads/", nombre_archivo)
			ruta_default = rtv(f"file_reports/list_downloads/{nombre_archivo}" )
						
			# INICIO MOTOR RUST
			ini = time.time()
			excel = ExcelRapido("Reporte General")
			excel.configurar_hoja(69)  # Zoom al 53%
			
			# 1. CONFIGURACIÓN DE COLUMNAS (Indices 0-based)
			anchos = [12.29, 11.29, 11.29, 30, 40, 9.50, 11, 11.71, 7.5, 11.71, 15, 12]
			excel.set_anchos(anchos)

			# -- alturas especiales ...
			excel.set_altura_fila(0, 18)
			excel.set_altura_fila(1, 18)
			excel.set_altura_fila(2, 18)
			excel.set_altura_fila(3, 12)
			# excel.set_altura_fila(4, 22) # PLACA
			excel.set_altura_fila(4, 12)

			excel.set_altura_fila(5, 28) # Inicio de cabecera


			# 2. DEFINICIÓN DE ESTILOS BASE (Para clonar después)
			st_base = Estilo().fuente("Calibri").borde(color_border).tamano(8)
			
			# Cabeceras de montos especiales
			st_header_base = st_base.clone().negrita().fondo("#BDD7EE").centro()
			st_header_green = st_header_base.clone().fondo("00B050")
			st_header_blue = st_header_base.clone().fondo("0070C0").color("FFFFFF") 
			
			# Alineamiento
			st_centro  = st_base.clone().centro()
			st_centro_ajustado = st_base.clone().ajuste().centro()
			st_izquierda  = st_base.clone().izquierda().sangria(1)
			st_izquierda_ajustado = st_izquierda.clone().ajuste()
			st_derecha = st_base.clone().derecha().sangria(1)
			
			# Formatos
			fmt_fecha = "dd-mm-yyyy;@"
			fmt_moneda = "#,##0.00"

			st_std_fecha  = st_derecha.clone().formato(fmt_fecha).centro()
			st_std_moneda = st_derecha.clone().formato(fmt_moneda)

			st_label = Estilo().tamano(8)
			# Estilos Totales.
			st_total_label = st_label.clone().negrita().derecha().sangria(1)
			st_total_valor = st_total_label.clone().formato("#,##0.00").fondo("#000000").color("#F2F2F2").tamano(9)
			# st_facturado = st_total_label.clone().fondo("#00B050").formato("#,##0.00").tamano(10)
			# st_saldo = st_total_label.clone().fondo("#0070C0").color("#FFFFFF").formato("#,##0.00").tamano(10)

			# 3. CONSTRUCCIÓN DE LA CABECERA
			# ----------------------------------------------------------------
			excel.set_altura_fila(0, 22)
			st_titulo_grande = Estilo().negrita().tamano(12).borde_inferior(color_border).sangria(1).ajuste()
			excel.merge_rango(0, 0, 2, 3, "REPORTE GENERAL : MOVIMIENTO DETALLADO - GASTOS POR PLACA:", st_titulo_grande)


			# -- AGREGAR PLACA ........
			# excel.escribir_celda(4, 0, "N° Placa :", st_label.clone().negrita().centro())
			# excel.escribir_celda(4, 1, self.placa, st_centro.clone().negrita().tamano(9).fondo('FAEC8E'))


			# Tabla Titulos Tabla ...................
			# .......................................
			cabeceras = ['Id Registro', 'Placa', 'Fecha Mant.', 'Razon Social', 'Detalle', "Moneda", 'Cantidad', 
			'Precio Inc. IGV', 'Tipo C.', 'Total soles',  'Tipo de Servicio', 'Kilometraje']
			
			for col, texto in enumerate(cabeceras):
				estilo_total_soles = st_header_base
				# if col == 8: estilo_total_soles = st_header_green
				excel.escribir_celda(5, col, texto, estilo_total_soles)
			

			# Estilos Exclusivos para Columna 1 Tipo de Registro
			# Creamos los estilos de colores de letra
			# st_ingreso   = st_centro.clone().fondo("DAEEF3") 
			st_ingreso   = st_centro.clone().fondo("F8FAFC") 
			st_salida   = st_centro.clone().fondo("D6EDBD") 
			st_liqui = st_centro.clone().fondo("FCDDC4") 

			# Conjuntos de columnas para búsqueda rápida
			cols_izq = {3, 4, 10, 11} # Textos largos
			# cols_centro_ajustado = {5, 6} 
			cols_der = { 7, 9} # Montos


			# -- BUCLE DE DATOS HÍBRIDO
			# ---------------------------------------------------------------
			fila_ini_datos = 6 # Fila 5 en Excel
			total_filas = len(self.rst_detalle)
			fila_final_excel = fila_ini_datos + total_filas

			for i, data in enumerate(self.rst_detalle):
				fila = fila_ini_datos + i

				progreso = ((i + 1) / total_filas) * 100
				if i % 50 == 0 or i == total_filas - 1:  # Un pequeño filtro para no saturar la GUI
					self.barra.emit(progreso)
					
				# Datos clave para logica 
				# empresa = str(data[0]) if data[0] else ""
				tipo_registro = str(data[0][:2])
				
				# mis_estilos = mapa_estilos.get(empresa, mapa_estilos['Default'])

				for col, valor in enumerate(data):
					val_final = valor

					# ------------------------------------------------
					# 1. SELECCIÓN DEL ESTILO BASE (Por tipo de dato)
					# ------------------------------------------------
					st_final = st_centro # Default Centro
					
					if col in cols_izq: 
						st_final = st_izquierda_ajustado
						
						# -- Poner guion en lugar de cero KIlometrajes .
						if col == 11:
							if valor.strip() == '0':
								val_final = '-'

					elif col in cols_der: 
						st_final = st_std_moneda
					elif col == 2:
						st_final = st_std_fecha
									

					# # CASO B: COLUMNA 1 (Estados con colores de letra)
					elif col == 0:
						if tipo_registro == 'IN':
							st_final = st_ingreso
						elif tipo_registro == 'SA':
							st_final = st_salida
						elif tipo_registro == 'LQ':
							st_final = st_liqui
			
					# ------------------------------------------------
					# 3. ESCRIBIR
					# ------------------------------------------------
					excel.escribir_celda(fila, col, val_final, st_final)


			excel.inmovilizar_paneles(8, 5)
			# # Autofiltro
			fila_fin = fila_final_excel - 1
			excel.autofiltro(5, 0, fila_fin, 11)
			
			# # 6. FINALIZACIÓN Y FORMULAS6
			# # ----------------------------------------------------------------
			excel.escribir_celda(0, 5, "Total Soles :", st_total_label)
			
			# # Para fórmulas necesitaríamos agregar un método 'write_formula' a Rust,
			form_fletes = f"=SUBTOTAL(109, J7:J{fila_final_excel})"
			excel.escribir_formula(0, 6, form_fletes, st_total_valor)

			print('Report. excel Rust :', time.time() - ini, 'Segundos')
			
			res = excel.guardar(ruta_default)
			return True, res

		except Exception as e:
			print(f"Error Rust: {e}")
			import traceback
			traceback.print_exc()
			return False, str(e)