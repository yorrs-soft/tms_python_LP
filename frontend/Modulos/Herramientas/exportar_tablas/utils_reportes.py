from typing import Optional
from Modulos.Herramientas.exportar_tablas.tablas_detallado.exportar_tabla import ProxyBarra


def construir_tarea_excel(
		funcion_consulta, 
		clase_reporte, 
		args_consulta = None or [],  # valores como una tupla
		kwargs_reporte:Optional[dict]=None,  # valores adicionales
		funcion_ordenar=None
	):

	"""
	Funcion para procesar una tarea pesada : reportes excel:
	Prametros : La funcion consulta
		El nombre de la clase reporte
		Argumentos para pasarle a la consulta como tupla
	"""

	if kwargs_reporte is None:
		kwargs_reporte = {}

	def tarea_pesada(barra_progreso):
		# 1. Inicio
		barra_progreso.emit(0)

		# 2. Ejecutar la consulta SQL genérica con los argumentos que nos pasen
		# El *args_consulta desempaqueta la tupla (placa, parametros)
		if args_consulta is None:
			rst = funcion_consulta() or []
		else:
			rst = funcion_consulta(*args_consulta) or []

		# 3. Procesamiento extra opcional (como tu sorted por fecha)
		if funcion_ordenar and rst:
			rst = funcion_ordenar(rst)

		# 4. Transición al motor Excel (tiempo de consulta en la base de datos ) antes de aplicar rust ---
		barra_progreso.emit(50)
		barra_adaptada = ProxyBarra(barra_progreso, inicio=50)
		
		# 5. Instanciar y ejecutar la clase del reporte que nos pasaron
		reporte = clase_reporte(rst, barra_adaptada, **kwargs_reporte)
		return reporte.crea_reporte()

	return tarea_pesada