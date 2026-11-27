
class Utilitarios:
	def parsear_rst_to_modelo(self, resultados, modelo):

		lista = []
		for fila in resultados:
			try:
				# Ahora usamos el método inteligente del modelo, no el *fila a ciegas
				if hasattr(modelo, 'desde_sql'):
					valor_modelo = modelo.desde_sql(fila)
				else:
					# para modelo antiguo que no necesita dic de forma explicita
					valor_modelo = modelo(*fila) 
					
				lista.append(valor_modelo)
			except Exception as e:
				print(f"Error mapeando fila {fila}: {e}")
		
		return lista
			

	def filtrar_datos_para_tabla(self, datos_completos: dict, columnas_validas: list) -> dict:
		"""
		Recibe un diccionario gigante y retorna uno nuevo SOLO con las llaves
		que coincidan con la lista de 'columnas_validas'.
		"""	
		return {k: v for k, v in datos_completos.items() if k in columnas_validas}