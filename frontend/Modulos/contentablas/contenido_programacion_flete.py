
from PyQt5.QtCore import (Qt)

from Modulos.operaciones.monitoreo.monitoreo_dto import MonitoreoDTO
from Modulos.operaciones.programacion_fletes.dto.programacion_fletes_dto import ProgramacionFletesDTO
from generales.colores_app import ColoresApp
from generales.funcionesGenerales import (setitemTabla)

class ContenidoProgramacionFlete():
	def __init__(self):
		self.colores = ColoresApp()
		self.empresa_colores = self.colores.get_empresa_colores()

	def tabla_lista_programacion(self, tabla, rst, referencia):
		fila = referencia
		for x in rst:
			x:ProgramacionFletesDTO = x

			placas = f"{x.tracto} / {x.acoplado}"
			ruta = f"{x.origen} - {x.destino}"
			
			tabla.insertRow(fila)
			tabla.setItem(fila, 0, setitemTabla(self, 'colum', x.id_viaje, 'C', colorB=self.colores.color_asientos, data_obj=x))
			tabla.setItem(fila, 1, setitemTabla(self, 'colum', x.fecha_programacion , 'C'))
			tabla.setItem(fila, 2, setitemTabla(self, 'colum', ' ' + str(x.razon_social) , 'I'))
			tabla.setItem(fila, 3, setitemTabla(self, 'colum', placas , 'C'))
			tabla.setItem(fila, 4, setitemTabla(self, 'colum', ' ' + str(x.conductor) , 'I'))
			tabla.setItem(fila, 5, setitemTabla(self, 'colum', ' ' + ruta , 'I'))
			tabla.setItem(fila, 6, setitemTabla(self, 'colum', ' ' + x.detalle , 'I'))
			tabla.setItem(fila, 7, setitemTabla(self, 'colum', x.importe_visual, 'D', colorF=self.colores.color_azul_monto))
			tabla.setItem(fila, 8, setitemTabla(self, 'colum', x.estado_flete, 'I'))
			tabla.setItem(fila, 9, setitemTabla(self, 'colum', x.get_facturado, 'C'))
			tabla.setItem(fila, 10, setitemTabla(self, 'colum', x.get_numero_documento, 'C'))
			tabla.item(fila,0).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,7).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,8).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,9).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,10	).setFlags(Qt.ItemIsEnabled)
		
			fila +=1
		tabla.resizeRowsToContents()

	

	def tabla_lista_monitoreo(self, tabla, rst, referencia):
		fila = referencia
		for x in rst:
			x:MonitoreoDTO = x

			placas = f"{x.tracto} / {x.acoplado}"
			ruta = f"{x.origen} - {x.destino}"

			tabla.insertRow(fila)
			tabla.setItem(fila, 0, setitemTabla(self, 'colum', x.id_viaje, 'C', colorB=self.colores.color_asientos, data_obj=x))
			tabla.setItem(fila, 1, setitemTabla(self, 'colum', x.fecha_programacion , 'C'))
			tabla.setItem(fila, 2, setitemTabla(self, 'colum', ' ' + str(x.razon_social) , 'I'))
			tabla.setItem(fila, 3, setitemTabla(self, 'colum', placas , 'C'))
			tabla.setItem(fila, 4, setitemTabla(self, 'colum', ' ' + str(x.conductor) , 'I'))
			tabla.setItem(fila, 5, setitemTabla(self, 'colum', ' ' + ruta , 'I'))
			tabla.setItem(fila, 6, setitemTabla(self, 'colum', ' ' + x.detalle , 'I'))
			tabla.setItem(fila, 7, setitemTabla(self, 'colum', ' ' + x.estado_flete, 'I'))
			tabla.setItem(fila, 8, setitemTabla(self, 'colum', x.get_recibida, 'C'))
			tabla.setItem(fila, 9, setitemTabla(self, 'colum', x.get_asignada, 'C'))
			tabla.setItem(fila, 10, setitemTabla(self, 'colum', x.nro_guias , 'C'))
			tabla.setItem(fila, 11, setitemTabla(self, 'colum', x.incidencias, 'C'))
			tabla.item(fila,0).setFlags(Qt.ItemIsEnabled)
			# tabla.item(fila,6).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,7).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,8).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,9).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,10).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,11).setFlags(Qt.ItemIsEnabled)
		
			fila +=1
		tabla.resizeRowsToContents()

	

	def llenar_tabla_asociar_guias(self, tabla, rst, referencia):
		fila = referencia
		for x in rst:
			dict_tipos = {
				"31":'Transportista',
				"09":'Remitente',
			}

			tipo_guia = dict_tipos.get(x['tipo_guia'], 'No encontrada')

			tabla.insertRow(fila)
			tabla.setItem(fila, 0, setitemTabla(self, 'colum', tipo_guia, 'I', colorB=self.colores.color_floral))
			tabla.setItem(fila, 1, setitemTabla(self, 'colum', x['serie'] , 'C'))
			tabla.setItem(fila, 2, setitemTabla(self, 'colum', x['correlativa'] , 'C'))
			tabla.item(fila,0).setFlags(Qt.ItemIsEnabled)	
			fila +=1

		tabla.resizeRowsToContents()



	def agregar_ultima_fila_guia(self, tabla, rst, referencia):
		fila = referencia
		for x in rst:
			dict_tipos = {
				"31":'Transportista',
				"09":'Remitente',
			}

			tipo_guia = dict_tipos.get(x['tipo_guia'], 'No encontrada')

			tabla.insertRow(fila)
			tabla.setItem(fila, 0, setitemTabla(self, 'colum', tipo_guia, 'I', colorB=self.colores.color_floral))
			tabla.setItem(fila, 1, setitemTabla(self, 'colum', x['serie'] , 'C'))
			tabla.setItem(fila, 2, setitemTabla(self, 'colum', x['correlativa'] , 'C'))
			tabla.item(fila,0).setFlags(Qt.ItemIsEnabled)	
			fila +=1

		tabla.resizeRowsToContents()