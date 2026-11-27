import os

from PyQt5.QtCore import (Qt)

from Modulos.Herramientas.visor_registros.visor_manager import VentanasVisorPrincipal
from Modulos.Herramientas.visor_registros.vista_documentos import UiVistaMasterPdf

from generales.funcionesGenerales import ruta_por_modulo

class ProcesaVistaPdf():
	def __init__(self,  parent=None):	
		self.parent = parent
		
		self.contenedor = VentanasVisorPrincipal().get_ventana_vista()
		self.objeto = UiVistaMasterPdf(self.parent)
		self.subwindow = self.contenedor.mdi_detalle.addSubWindow(self.objeto)
		self.variable_modulo = ''

	def liberar_pdf(self):
		self.objeto.liberar_file_pdf()
	
	def reactiva_subwindow(self):
		if not self.subwindow.isActiveWindow():
			# self.subwindow.setVisible(True)
			self.contenedor.mdi_detalle.setActiveSubWindow(self.subwindow)

	def valor_ruta_modulo(self, variable_ruta):
		if self.variable_modulo != variable_ruta :
			self.ruta_modulo = ruta_por_modulo(self, variable_ruta)
			if not self.ruta_modulo :
				return
			self.variable_modulo = variable_ruta
			return self.ruta_modulo

	def reactiva_pdf(self, name_file, variable_ruta):
		self.reactiva_subwindow()
		self.valor_ruta_modulo(variable_ruta)
		self.objeto.resetea_content_ordenes()
		
		# self.subwindow.setVisible(True)
		if self.subwindow.isVisible():
			self.crear_ventana_detalle()
			if self.subwindow_activo().getFila() < 0:
				return
			ruta_file = self.ruta_modulo[0] + '/' + name_file
			extension = self.obtener_extension_file(ruta_file)
			self.objeto.carga_imagen(ruta_file + extension, self.subwindow_activo().razon_social())
		else:
			if self.subwindow_activo().getFila() < 0:
				self.objeto.resetea_content_ordenes()
				return
			ruta_file = self.ruta_modulo[0] + '/' + name_file
			self.objeto.carga_imagen(ruta_file, self.subwindow_activo().razon_social())

	def crear_ventana_detalle(self):
		self.subwindow.showMaximized()
		self.subwindow.setWindowFlag(Qt.FramelessWindowHint, True)
	
	def subwindow_activo(self):
		return self.parent.mdi.activeSubWindow().widget()

	def update_vista_detalle(self, name_file, variable_ruta):
		self.reactiva_subwindow()
		self.valor_ruta_modulo(variable_ruta)
		
		if self.subwindow.isVisible():
			ruta_file = self.ruta_modulo[0] + '/' + name_file
			extension = self.obtener_extension_file(ruta_file)
		
			self.objeto.carga_imagen(ruta_file + extension, self.subwindow_activo().razon_social())	

			window_indi = self.parent.ventana_descarga_ind.get_ventana_descarga()
			window_gral = self.parent.ventana_descarga_gral.get_ventana_descarga_gral()
			if window_indi.isVisible():
				window_indi.close()

			if window_gral.isVisible():
				window_gral.close()

	def obtener_extension_file(self, nombre_archivo):
		# No se conoce el tipo de archivo
		lista_extensiones = ['.jpeg', '.jpg', '.png', '.pdf']
		for tipo in lista_extensiones:
			archivo_completo = nombre_archivo + str(tipo)
			if os.path.exists(archivo_completo):
				extension = os.path.splitext(archivo_completo)[1]
				return extension
		return '.pdf'
