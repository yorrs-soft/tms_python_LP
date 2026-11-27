import math


class MainPagination():
	def __init__(self):
		self.valor_sgte = 0    # El OFFSET para SQL
		self.contador = 1      # La página actual
		self.limit_busqueda = 100 # esto es para limit dinamico en consultas anidadas con union ..

	def avanzar_registro(self):
		self.valor_sgte += 100
		self.contador += 1
		self.limit_busqueda += 100 

	def regresar_registro(self):
		if self.valor_sgte >= 100:
			self.valor_sgte -= 100
			self.contador -= 1
			self.limit_busqueda -= 100 

	def resetear(self):
		self.valor_sgte = 0
		self.contador = 1
		self.limit_busqueda = 100

	def calcular_estado_ui(self, total_registros):
		"""
		Recibe el total de registros de SQL y devuelve cómo debe verse la UI.
		"""
		cantidad_paginas = math.ceil(total_registros / 100)
		paginas_totales = max(cantidad_paginas, 1)

		# La página actual es self.contador
		activar_prev = self.contador > 1
		activar_next = self.contador < paginas_totales

		return {
			"pagina_actual": str(self.contador).zfill(2),
			"total_paginas": str(paginas_totales).zfill(2),
			"btn_prev_activo": activar_prev,
			"btn_next_activo": activar_next
		}
