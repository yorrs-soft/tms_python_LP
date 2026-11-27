import time
import os

from PyQt5.QtWidgets import QApplication

# from Modulos.Herramientas.excel_report_factory import MyExcelReportFactory
from mi_motor_excel import ExcelRapido, Estilo #type:ignore
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

class reportTablaMasterGuiasFinanzas():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra

	def crea_reporte(self):
		try:
			color_border = "#808080"
			# RUTA DE GUARDADO
			nombre_archivo = "MASTER GUIAS - INFO FINANZAS - Report.xlsx"
			# ruta_default = os.path.join("file_reports/list_downloads/", nombre_archivo)
			ruta_default = rtv(f"file_reports/list_downloads/{nombre_archivo}" )
			
			# INICIO MOTOR RUST
			ini = time.time()
			excel = ExcelRapido("Reporte General")
			excel.configurar_hoja(53)  # Zoom al 53%
			
			# 1. CONFIGURACIÓN DE COLUMNAS (Indices 0-based)
			anchos = [11.29, 10.29, 27.29, 12.29, 19.29, 23.29, 23.29, 16.29, 22.29, 7.29, 11.71, 11.71, 11.71, 33.71, 11.29]
			excel.set_anchos(anchos)

			# -- alturas especiales ...
			excel.set_altura_fila(0, 18)
			excel.set_altura_fila(1, 18)
			excel.set_altura_fila(2, 18)
			excel.set_altura_fila(3, 22)
			excel.set_altura_fila(4, 28) # Inicio de cabecera


			# 2. DEFINICIÓN DE ESTILOS BASE (Para clonar después)
			st_base = Estilo().fuente("Calibri").borde(color_border).tamano(8)
			
			# Cabeceras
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

			st_std_fecha  = st_derecha.clone().formato(fmt_fecha)
			st_std_moneda = st_derecha.clone().formato(fmt_moneda)

			# Estilos Totales.
			st_total_label = Estilo().negrita().tamano(8).derecha().sangria(1)
			st_total_valor = st_total_label.clone().formato("#,##0.00").fondo("#000000").color("#F2F2F2").tamano(10)
			st_facturado = st_total_label.clone().fondo("#00B050").formato("#,##0.00").tamano(10)
			st_saldo = st_total_label.clone().fondo("#0070C0").color("#FFFFFF").formato("#,##0.00").tamano(10)

			# 3. CONSTRUCCIÓN DE LA CABECERA
			# ----------------------------------------------------------------
			st_titulo_grande = Estilo().negrita().tamano(12).borde_inferior(color_border).sangria(1).ajuste()
			excel.merge_rango(0, 0, 2, 3, "REPORTE GENERAL MASTER - GUIAS CON MOVIMIENTO FINANZAS:", st_titulo_grande)

			# Tabla Cabeceras :::
			cabeceras = ['Empresa', 'Fecha C.', 'Cliente', 'Nro. factura', 'Guias Transp.', 'Ruta', 'Detalle', 'Placas', 
				'Conductor', "Moneda", 'Total Inc. Igv', 'Total Facturado', 'Saldo Pendiente', 'Info Finanzas', 'Status Cobro']
			
			for col, texto in enumerate(cabeceras):
				estilo_uso = st_header_base
				if col == 11: estilo_uso = st_header_green
				if col == 12: estilo_uso = st_header_blue

				excel.escribir_celda(4, col, texto, estilo_uso)
			
			
			# MAPA DE ESTILOS (OPTIMIZACIÓN CLAVE)
			# ----------------------------------------------------------------
			estilos_col0 = {}
			for empresa, color_hex in [('Lotransa', 'FFFF8F'), ('Translogistic', 'B7DEE8'), ('Paucar Inter', 'BCE292')]:
				estilos_col0[empresa] = st_izquierda_ajustado.clone().fondo(color_hex)

			# Estilos Exclusivos para Columna 3 (Estados)
			st_rojo   = st_izquierda_ajustado.clone().color("FF0000") # Pendiente
			st_azul   = st_izquierda_ajustado.clone().color("0070C0") # Sin Factura
			st_morado = st_izquierda_ajustado.clone().color("7030A0") # Anulada 

			# ESTILOS ESPECIALES PARA FINANZAS
			# Así no creamos el objeto color 5000 veces
			st_finanz_ok = st_izquierda_ajustado.clone().negrita().color("00863D") # Verde Oscuro
			st_finanzas_parcial = st_izquierda_ajustado.clone().negrita().color("0077D0") # Azul
			st_detalle_finanzas = st_izquierda_ajustado.clone().negrita().color("963634") # Rojo apagado
			
			# Conjuntos de columnas para búsqueda rápida
			cols_izq = {0, 2, 3, 5, 6, 8, 13} # Textos largos
			cols_centro_ajustado = {4} # centra ajutado 
			cols_der = {10, 11, 12} # Montos


			# BUCLE DE DATOS HÍBRIDO
			# ----------------------------------------------------------------
			fila_ini_datos = 5 # Fila 6 en Excel
			total_filas = len(self.rst_detalle)
			fila_final_excel = 5 + total_filas

			for i, data in enumerate(self.rst_detalle):
				fila = fila_ini_datos + i

				progreso = ((i + 1) / total_filas) * 100
				if i % 50 == 0 or i == total_filas - 1:  # Un pequeño filtro para no saturar la GUI
					self.barra.emit(progreso)
					QApplication.processEvents()
				
				# Datos clave para logica 
				empresa = str(data[0]) if data[0] else ""
				estado = str(data[3]) if data[3] else ""
				
				for col, valor in enumerate(data):
					val_final = valor
					
					# 1. SELECCIÓN DEL ESTILO BASE (Por tipo de dato)
					# ------------------------------------------------
					st_final = st_centro # Default Centro

					if col in cols_izq: 
						st_final = st_izquierda_ajustado
					elif col in cols_der: 
						st_final = st_std_moneda
						# Lógica del guion '-' para ceros
						if valor == 0 or valor == 0.0:
							val_final = '-'
					elif col in cols_centro_ajustado:
						st_final = st_centro_ajustado 
					elif col == 1: 
						st_final = st_std_fecha

					# CASO A: COLUMNA 0 (Solo pintamos fondo aquí)
					# ------------------------------------------------
					if col == 0:
						st_final = estilos_col0.get(empresa, st_izquierda_ajustado)

					# CASO B: COLUMNA 1 (Estados con colores de letra)
					elif col == 3:
						if estado == 'Pendiente':
							st_final = st_rojo
						elif estado == 'Sin Factura':
							st_final = st_azul
						elif estado == 'Anulada':
							st_final = st_morado

					# CASO C: COLUMNA 13 (Info Finanzas)
					elif col == 13:
						val_final = '--'

						info_finanzas = str(data[13]).strip() if data[13] else "--"
						if info_finanzas != "--":
							val_final = info_finanzas
							st_final = st_detalle_finanzas
			
					# ------------------------------------------------
					# CASO D: COLUMNA 14 (Status Cobro - Finanzas)
					# ------------------------------------------------
					elif col == 14:
						val_final = '-' 
						
						# Datos necesarios (asegúrate que data tenga índice 15)
						info_finanzas = str(data[13]).strip() if data[13] else ""
						
						if info_finanzas != "":
							try:
								cobrado = float(data[14]) if data[14] else 0.0
								flete_sin_ft = float(data[15]) if len(data) > 15 and data[15] else 0.0
								
								if flete_sin_ft == cobrado:
									val_final = 'Finalizado'
									st_final = st_finanz_ok
								else:
									val_final = 'Parcial'
									st_final = st_finanzas_parcial 
							except:
								val_final = 'Error' # Por seguridad si falla float()

							# Override si está pendiente
							if estado == 'Pendiente':
								val_final = '-'
								st_final = st_centro 

					# ESCRIBIR CELDAS
					# ------------------------------------------------
					excel.escribir_celda(fila, col, val_final, st_final)


			excel.inmovilizar_paneles(5, 6)
			fila_fin = fila_ini_datos + total_filas - 1
			excel.autofiltro(4, 0, fila_fin, 15)
			
			# 6. FINALIZACIÓN Y FORMULAS
			# ----------------------------------------------------------------
			excel.escribir_celda(0, 4, "Total Fletes :", st_total_label)
			excel.escribir_celda(1, 4, "Total Facturado :", st_total_label)
			excel.escribir_celda(2, 4, "Total Saldo Pendiente :", st_total_label)

			# Para fórmulas necesitaríamos agregar un método 'write_formula' a Rust,
			form_fletes = f"=SUBTOTAL(109, K6:K{fila_final_excel})"
			excel.escribir_formula(0, 5, form_fletes, st_total_valor)

			# Fórmula 2: Suma de Total Facturado (Columna O -> índice 14)
			form_facturado = f"=SUBTOTAL(109, L6:L{fila_final_excel})"
			excel.escribir_formula(1, 5, form_facturado, st_facturado)

			# Fórmula 3: Suma de Saldo Pendiente (Columna P -> índice 15)
			form_saldo = f"=SUBTOTAL(109, M6:M{fila_final_excel})"
			excel.escribir_formula(2, 5, form_saldo, st_saldo)
			
			excel.ocultar_columna(15)

			print('Report. excel Rust :', time.time() - ini, 'Segundos')
			
			res = excel.guardar(ruta_default)
			return True, res

		except Exception as e:
			print(f"Error Rust: {e}")
			import traceback
			traceback.print_exc()
			return False, str(e)