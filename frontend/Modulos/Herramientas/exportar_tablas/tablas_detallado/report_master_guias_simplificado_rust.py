
# 1. IMPORTAMOS TU NUEVA LIBRERÍA
import time
import os

from PyQt5.QtWidgets import QApplication
from mi_motor_excel import ExcelRapido, Estilo  # type:ignore

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv


class reportTablaMasterGuiasSimplificado():
	def __init__(self, rst_detalle, barra, parent=None):
		self.rst_detalle = rst_detalle
		self.parent = parent
		self.barra = barra


	def crea_reporte(self):
		# self.barra.emit(0)
		# QApplication.processEvents()
			
		color_border = "#808080"
		nombre_archivo = 'MASTER_GUIAS SIMPLIFICADO.xlsx'
		# ruta_default = os.path.join("file_reports/list_downloads/", nombre_archivo)
		ruta_default = rtv(f"file_reports/list_downloads/{nombre_archivo}" )

		ini = time.time()
		try:
			# ---------------------------------------------------------
			# PASO 1: INICIAR EL MOTOR
			# ---------------------------------------------------------
			excel = ExcelRapido("Reporte General")
			excel.configurar_hoja(53)  # Zoom al 53%

			# Definimos los anchos de columna (según tu diseño original)
			anchos = [11.29, 11.29, 9.29, 10.29, 29.29, 15.29, 25.29,
					  24.29, 24.29, 17.29, 22.29, 7, 11.71, 11.71, 11.71, 11.71]
			excel.set_anchos(anchos)

			excel.set_altura_fila(4, 28)
			excel.set_altura_fila(0, 18)
			excel.set_altura_fila(1, 18)
			excel.set_altura_fila(2, 18)
			excel.set_altura_fila(3, 22)

			# ---------------------------------------------------------
			# PASO 2: CREAR TUS ESTILOS (Aquí está la magia del Builder)
			# ---------------------------------------------------------
			# Estilos Base
			st_normal = Estilo().borde(color_border).tamano(8)
			st_centro = st_normal.clone().centro()
			st_derecha = st_normal.clone().derecha().sangria(1)
			st_izquierda = st_normal.clone().izquierda()
			st_ajustado_centro = st_normal.clone().centro().ajuste()

			# Formatos específicos
			st_fecha = st_centro.clone().formato("dd-mm-yyyy;@")
			st_moneda = st_derecha.clone().formato("#,##0.00")

			st_sangria = st_izquierda.clone().ajuste().sangria(1)

			# Estilos para Cabeceras
			st_header_azul = st_normal.clone().negrita().fondo("#BDD7EE").centro()
			st_header_verde = st_normal.clone().negrita().fondo("#00B050").centro()
			st_header_dark = st_normal.clone().negrita().fondo("#0070C0").color("#FFFFFF")

			# Estilos Condicionales (Estados - Color de Texto)
			st_rojo = st_sangria.clone().color("#FF0000")  # Pendiente
			st_azul = st_sangria.clone().color("#0070C0")  # Sin Factura
			st_morado = st_sangria.clone().color("#7030A0")  # Anulada

			# Estilos Condicionales (Empresas - Color de Fondo)
			st_fondo_amarillo = st_sangria.clone().fondo("#FFFF8F")  # Lotransa
			st_fondo_celeste = st_sangria.clone().fondo("#B7DEE8")  # Translogistic
			st_fondo_verde = st_sangria.clone().fondo("#BCE292")  # Paucar

			# Estilos Totales
			st_total_label = Estilo().negrita().tamano(8).derecha().sangria(1)
			st_total_valor = Estilo().negrita().tamano(8).formato("#,##0.00").fondo("#000000").color("#F2F2F2").derecha().fuente('Courier')
			st_facturado = Estilo().negrita().tamano(8).derecha().fuente('Courier').fondo("#00B050").formato("#,##0.00")
			st_saldo = Estilo().negrita().tamano(8).derecha().fuente('Courier').fondo("#0070C0").color("#FFFFFF").formato("#,##0.00")

			# ---------------------------------------------------------
			# PASO 3: DIBUJAR LA ESTRUCTURA
			# ---------------------------------------------------------
			# Título principal fusionado
			st_titulo_grande = Estilo().negrita().tamano(
				12).borde_inferior(color_border).ajuste().sangria(1)
			excel.merge_rango(
				0, 0, 2, 3, "REPORTE GENERAL MASTER - GUIAS SIMPLIFICADO  :", st_titulo_grande)

			# Cabeceras
			cabeceras = ["Empresa", "Nro. factura", "Tipo Registro", "Fecha C.", "Cliente", "Guias Transp.", "Guias Remit.",
						 "Ruta", "Detalle", "Placas", "Conductor", "Moneda", "Sub Total", "Total Inc. Igv", "Total Facturado", "Saldo Pendiente"]

			for i, texto in enumerate(cabeceras):
				# Aplicamos colores diferentes a las últimas columnas
				estilo_actual = st_header_azul
				if i == 14:
					estilo_actual = st_header_verde
				elif i == 15:
					estilo_actual = st_header_dark

				excel.escribir_celda(4, i, texto, estilo_actual)

			excel.inmovilizar_paneles(5, 0)

			# ---------------------------------------------------------
			# PASO 4: BUCLE DE DATOS (Tu lógica Python)
			# ---------------------------------------------------------
			fila_inicial = 5
			total_filas = len(self.rst_detalle)
			fila_final_excel = 5 + total_filas


			for i, data in enumerate(self.rst_detalle):
				fila = fila_inicial + i

				# --- ACTUALIZAR BARRA ---
				# Ahora tienes control total. Actualiza cada 1% para que sea suave
				if total_filas > 0:
					progreso = ((i + 1) / total_filas) * 100
					if i % 50 == 0 or i == total_filas - 1:  # Un pequeño filtro para no saturar la GUI
						self.barra.emit(progreso)
						QApplication.processEvents()
			
				# --- EXTRAER DATOS ---
				empresa = str(data[0]) if data[0] else ""
				estado = str(data[1]) if data[1] else ""

				# --- SELECCIONAR ESTILOS ---
				# 1. Estilo Empresa
				estilo_emp = st_sangria
				if empresa == 'Lotransa':
					estilo_emp = st_fondo_amarillo
				elif empresa == 'Translogistic':
					estilo_emp = st_fondo_celeste
				elif empresa == 'Paucar Inter':
					estilo_emp = st_fondo_verde

				# 2. Estilo Estado
				estilo_est = st_sangria
				if estado == 'Pendiente':
					estilo_est = st_rojo
				elif estado == 'Sin Factura':
					estilo_est = st_azul
				elif estado == 'Anulada':
					estilo_est = st_morado

				# --- ESCRIBIR CELDAS (Una por una, pero Rust es rápido) ---
				excel.escribir_celda(fila, 0, empresa, estilo_emp)
				# Nro Factura con color de estado
				excel.escribir_celda(fila, 1, estado, estilo_est)
				excel.escribir_celda(fila, 2, str(data[2] or ""), st_sangria)
				excel.escribir_celda(fila, 3, data[3] or "", st_fecha)
				excel.escribir_celda(fila, 4, str(data[4] or ""), st_sangria)

				# ... resto de columnas de texto ...
				excel.escribir_celda(fila, 5, str(data[5] or ""), st_ajustado_centro)
				excel.escribir_celda(fila, 6, str(data[6] or ""), st_ajustado_centro)
				excel.escribir_celda(fila, 7, str(data[7] or ""), st_sangria)
				excel.escribir_celda(fila, 8, str(data[8] or ""), st_sangria)
				excel.escribir_celda(fila, 9, str(data[9] or ""), st_centro)
				excel.escribir_celda(fila, 10, str(data[10] or ""), st_sangria)
				excel.escribir_celda(fila, 11, str(data[11] or ""), st_centro)

				# ... columnas numéricas ...
				# Rust detecta números automáticamente, solo pasamos el string y el formato moneda
				excel.escribir_celda(fila, 12, str(data[12] or 0), st_moneda)
				excel.escribir_celda(fila, 13, str(data[13] or 0), st_moneda)

				# Lógica de guiones si es cero (opcional, o dejas que Excel ponga 0.00)
				facturado = float(data[15]) if data[15] else 0.0
				val_fact = "-" if facturado == 0 else str(facturado)
				excel.escribir_celda(fila, 14, val_fact, st_moneda)

				saldo = float(data[16]) if data[16] else 0.0
				val_saldo = "-" if saldo == 0 else str(saldo)
				excel.escribir_celda(fila, 15, val_saldo, st_moneda)

			# ---------------------------------------------------------
			# PASO 5: TOTALES Y GUARDAR
			# ---------------------------------------------------------
			excel.escribir_celda(0, 4, "Total Fletes :", st_total_label)
			excel.escribir_celda(1, 4, "Total Facturado :", st_total_label)
			excel.escribir_celda(2, 4, "Total Saldo Pendiente :", st_total_label)

			# Para fórmulas necesitaríamos agregar un método 'write_formula' a Rust,
			form_fletes = f"=SUBTOTAL(109, N6:N{fila_final_excel})"
			excel.escribir_formula(0, 5, form_fletes, st_total_valor)

			# Fórmula 2: Suma de Total Facturado (Columna O -> índice 14)
			form_facturado = f"=SUBTOTAL(109, O6:O{fila_final_excel})"
			excel.escribir_formula(1, 5, form_facturado, st_facturado)

			# Fórmula 3: Suma de Saldo Pendiente (Columna P -> índice 15)
			form_saldo = f"=SUBTOTAL(109, P6:P{fila_final_excel})"
			excel.escribir_formula(2, 5, form_saldo, st_saldo)

			# (Opcional) Activar Autofiltros para que el usuario pueda filtrar
			excel.autofiltro(4, 0, fila_final_excel, 15)
			# self.barra.emit(100)

			res = excel.guardar(ruta_default)

			print('Report. excel Rust :', time.time() - ini, 'Segundos')
	
			return True, res

		except Exception as e:
			print(f"Error generando reporte: {e}")
			return False, ""
