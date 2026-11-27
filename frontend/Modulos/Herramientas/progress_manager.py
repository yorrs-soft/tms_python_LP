from time import time, sleep

class progressManager():
	_instance = None	

	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.progress_bar = None
		return cls._instance
	
	def set_progress_bar(self, progress_bar):
		self.progress_bar = progress_bar
		
	def update_progress(self, total_filas, ini):
		if self.progress_bar is not None:
			montoprogreso = float(ini)
			avanza = int(montoprogreso/total_filas)
			self.progress_bar.setValue(avanza*100)
			# sleep(0.000001)		

	def update_progress_time(self, total_filas, ini):
		if self.progress_bar is not None:
			montoprogreso = float(ini)
			avanza = montoprogreso/total_filas
			self.progress_bar.setValue(avanza*100)
			sleep(0.00001)		

	def reset_progress(self):
		self.progress_bar.reset()


	def actualizar_barra(self, valor):
		if valor == -1:
		# CÓDIGO SECRETO: Activar modo "Auto Fantástico" (Ida y vuelta)
			self.progress_bar.setRange(0, 0) 
		else:
		# Valor normal: Restaurar rango 0-100 y poner valor
			self.progress_bar.setRange(0, 100)
			self.progress_bar.setValue(valor)
