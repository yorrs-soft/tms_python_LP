

class ModeloFiltroBase():
	def __init__(self, parent=None):
		self._count_registros = 0
		self._total_registros = 0
		self._total_registros_usd = 0
		self._valores_filtro = {}
		self._variable_rango_fechas = []

		self._nuevo_asiento = ''
		self._usuario_connect:str = ''


	def get_usuario_connect(self):
		return self._usuario_connect

	def set_usuario_connect(self, valor:str):
		self._usuario_connect = valor

	def get_nuevo_asiento(self):
		return self._nuevo_asiento

	def set_nuevo_asiento(self, valor):
		self._nuevo_asiento = valor

	def set_count_registros(self, valor):
		self._count_registros = valor

	def get_count_registros(self):
		return self._count_registros

	def set_total_registros(self, valor):
		self._total_registros = valor

	def get_total_registros(self):
		return float(self._total_registros)

	def set_total_registros_usd(self, valor):
		self._total_registros_usd = valor

	def get_total_registros_usd(self):
		return float(self._total_registros_usd)

	def set_valores_filtro(self, valor):
		self._valores_filtro = valor

	def get_valores_filtro(self):
		return self._valores_filtro
		
	def set_rango_fechas(self, valor):
		self._variable_rango_fechas.append(valor)

	def get_rango_fechas(self):
		return self._variable_rango_fechas

	def resetea_rango_fechas(self):
		self._variable_rango_fechas = []

	# -- Funciones de actualizacion de datos ...
	def actualizar_totales(self, count=0, total_soles=0.0, total_usd=0.0):
		self._count_registros = count
		self._total_registros = float(total_soles)
		self._total_registros_usd = float(total_usd)

	def get_valores_totales(self):
		return [self._count_registros, self._total_registros, self._total_registros_usd]

	