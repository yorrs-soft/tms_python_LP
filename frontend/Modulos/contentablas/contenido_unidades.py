from PyQt5.QtCore import (Qt)

from Modulos.menu_herramientas.unidades.unidades_dto import UnidadesDTO

from generales.colores_app import ColoresApp
from generales.funcionesGenerales import (setitemTabla)

class contenidoUnidades():
	def __init__(self):
		self.colores = ColoresApp()
	
	def tabla_unidades(self, ntabla, rst, referencia:int):
		fila = referencia
		for x in rst:
			x: UnidadesDTO = x

			ntabla.insertRow(fila)
			ntabla.setItem(fila, 0, setitemTabla(self, 'colum', str(x.placa), 'C' , colorB=self.colores.color_marfil_100, data_obj=x))
			ntabla.setItem(fila, 1, setitemTabla(self, 'colum', " " + str(x.tipo),  'I'))
			ntabla.setItem(fila, 2, setitemTabla(self, 'colum', str(x.capacidad_carga),  'C'))
			ntabla.setItem(fila, 3, setitemTabla(self, 'colum', str(x.configuracion_vehicular),  'C'))
			ntabla.setItem(fila, 4, setitemTabla(self, 'colum', ' ' + str(x.certificado_vehicular),  'I'))
			ntabla.setItem(fila, 5, setitemTabla(self, 'colum', x.get_fecha_soat_formateada,  'C'))
			ntabla.setItem(fila, 6, setitemTabla(self, 'colum', x.estado_soat,  'C'))
			ntabla.setItem(fila, 7, setitemTabla(self, 'colum', x.get_fecha_soat_revision_formateada,  'C'))
			ntabla.setItem(fila, 8, setitemTabla(self, 'colum', x.estado_revision_tecnica,  'C'))
			ntabla.item(fila, 0).setFlags(Qt.ItemIsEnabled)
			ntabla.item(fila, 5).setFlags(Qt.ItemIsEnabled)
			ntabla.item(fila, 7).setFlags(Qt.ItemIsEnabled)
			fila += 1
		ntabla.resizeRowsToContents()

	