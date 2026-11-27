# funcion_consulta=lambda limit, offset: self.consultas.get_detalle_gasto_mantenimiento_filtro(
# 	self.modelo.get_placa(), self.modelo.get_valores_filtro(), limit, offset
# ),
	

from typing import Optional, Union
import time

class TablaPaginadaFacade:
	"""
	Fachada genérica para manejar la carga de datos, paginación y actualización de UI 
	en cualquier módulo del sistema.
	"""
	def __init__(self, vista_parent, modelo, paginacion, funcion_consulta, funcion_pintar_tabla,
		 modelDto=None, columna_orden:Optional[int]=None):
	
		self.vista = vista_parent
		self.modelo = modelo # Modelo de filtro ...
		self.paginacion = paginacion

		# Le pasamos las funciones específicas de cada módulo
		self.funcion_consulta = funcion_consulta
		self.funcion_pintar_tabla = funcion_pintar_tabla

		self.modelDto = modelDto
		self.columna_orden = columna_orden

	def cargar_datos(self):
		ini = time.time()
		"""La lógica repetitiva que tenías en todos los módulos, ahora vive aquí"""
		limit = self.paginacion.limit_busqueda
		offset = self.paginacion.valor_sgte

		# Ejecuta la consulta específica que le pasaron en el constructor
		rst = self.funcion_consulta(limit=limit, offset=offset)
		self.vista.getTabla().setRowCount(0)

		if rst:
			# El modelo parsea y asigna a lista completa
			if self.modelDto == None:
				self.modelo.parsea_sql_to_modelo(rst, self.columna_orden)
			else:
				# -- cuadno se usa el mismo parseo para diferentes dto ...
				datos = self.modelo.parsea_sql_to_modelo(rst, self.columna_orden, self.modelDto)
				self.modelo.set_lista_completa(datos)

			self.funcion_pintar_tabla()
			
			# Actualizamos UI de paginación mágicamente
			data = self.modelo.get_lista_completa()
			primer_elemento = data[0]

			if hasattr(primer_elemento, 'total_paginacion'):
				total = primer_elemento.total_paginacion
				self.actualizar_ui_paginacion(total)
		
			print(f"Tiempo de ejecucion  {self.vista.objectName()} : {time.time() - ini }, segundos ")
			return True
		else:
			self.modelo.set_lista_completa([])
			try:
				self.actualizar_ui_paginacion(0)
			except:
				pass
			return False


	def pagina_siguiente(self):
		self.paginacion.avanzar_registro()  
		self.cargar_datos()          

	def pagina_anterior(self):
		self.paginacion.regresar_registro() 
		self.cargar_datos()             

	def actualizar_ui_paginacion(self, total_registros):
		estado = self.paginacion.calcular_estado_ui(total_registros)
		
		# Actualiza los botones y labels de la vista original
		self.vista.pagina_ini.setText(estado["pagina_actual"])
		self.vista.pagina_fin.setText(estado["total_paginas"])
		self.vista.bt_previus.setEnabled(estado["btn_prev_activo"])
		self.vista.bt_next.setEnabled(estado["btn_next_activo"])

	def resetea_paginacion(self):
		if self.vista is not None:
			self.vista.bt_previus.setEnabled(False)
			self.vista.bt_next.setEnabled(False)
			self.vista.pagina_ini.setText('01')
			self.vista.pagina_fin.setText('01')

