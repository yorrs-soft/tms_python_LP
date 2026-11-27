

class VentanasVisorDetalles():
	_instance = None	

	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.visor_detalle = None
		return cls._instance
	
	def set_ventasna_vista(self, visor_detalle):
		self.visor_detalle = visor_detalle
		
	def get_ventansa_vista(self):
		return self.visor_detalle


class VentanasVisorPrincipal():
	_instance = None	
	_instance_sub = None	

	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.visor_general = None

		return cls._instance
	
	def set_ventana_vista(self, visor_general):
		self.visor_general = visor_general
		 
	def get_ventana_vista(self):
		return self.visor_general




