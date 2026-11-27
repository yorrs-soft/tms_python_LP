from PyQt5.QtCore import (Qt)

from generales.funcionesFormato import colores
from generales.funcionesGenerales import (setitemTabla, setitemTabla_color)

class contenidoConductores():
	def __init__(self):
		colores(self)
	
	def tabla_lista_conductores(self, ntabla, rst, referencia:int):
		fila = referencia
		for x in rst:
			ntabla.insertRow(fila)
			ntabla.setItem(fila, 0, setitemTabla_color(self, 'colum', " " + str(x[0]), 'I', '#ffffdc', self.colorLetra))
			ntabla.setItem(fila, 1, setitemTabla(self, 'colum', " " + str(x[1]),  'I'))
			ntabla.item(fila,0).setFlags(Qt.ItemIsEnabled)
			fila += 1
