

from Modulos.Herramientas.barra_estado import SingletonMainWindow


class AccesoMainPadre():
	def __init__(self, parent=None, valor='1'):
		self.mainParent = SingletonMainWindow.get_instance()
		
	def get_main_padre(self):
		return self.mainParent
		
	def asignar_modal_to_principal(self, ventana_modal):
		if self.mainParent is not None:
			self.mainParent.dialogos_abiertos.append(ventana_modal) 

	