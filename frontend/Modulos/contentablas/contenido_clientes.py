from PyQt5.QtCore import (Qt)

from Modulos.menu_herramientas.clientes_proveedores.clientes_dto import ClientesDTO
from generales.colores_app import ColoresApp
from generales.funcionesGenerales import (setitemTabla)

class contenidoClientes():
	def __init__(self):
		self.colores = ColoresApp()
	
	def tabla_clientes(self, ntabla, rst, referencia:int):
		fila = referencia
		for x in rst:
			x: ClientesDTO = x

			ntabla.insertRow(fila)
			ntabla.setItem(fila, 0, setitemTabla(self, 'colum', str(x.ruc), 'C' , colorB=self.colores.color_floral, data_obj=x))
			ntabla.setItem(fila, 1, setitemTabla(self, 'colum', " " + str(x.razon_social),  'I'))
			ntabla.setItem(fila, 2, setitemTabla(self, 'colum', " "  + str(x.direccion),  'I'))
			ntabla.setItem(fila, 3, setitemTabla(self, 'colum', str(x.diasCredito),  'C'))
			ntabla.item(fila, 0).setFlags(Qt.ItemIsEnabled)
			fila += 1
		ntabla.resizeRowsToContents()

	