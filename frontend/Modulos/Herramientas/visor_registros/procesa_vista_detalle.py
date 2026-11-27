from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import QDialog

from Modulos.Herramientas.visor_registros.visor_manager import VentanasVisorPrincipal

class ProcesaVistaDetalle():
	def __init__(self, objeto_view, ref_ventana, parent=None):	
		self.parent = parent
		self.objeto_view = objeto_view
		self.ref_ventana =ref_ventana

		# inicia variable de vista detalle ....
		self.contenedor = VentanasVisorPrincipal().get_ventana_vista()
	
	def valida_subwindow(self):
		sub_window = self.contenedor.mdi_detalle.findChild(QDialog, self.ref_ventana)
		if sub_window is None:
			return
		sub_window.setVisible(True)
		return True

	def inicia_subwindow(self):
		# Clase no instanciada : modulos viejos ...
		if isinstance(self.objeto_view, type):
			self.objeto = self.objeto_view(self.parent)
		else:
			# Objeto ya instanciado ...
			self.objeto = self.objeto_view
	
		# Inyectamos la ventana detalle al contenedor flotante ...
		self.subwindow_det = self.contenedor.mdi_detalle.addSubWindow(self.objeto)
	
	def crear_ventana_detalle(self):
		self.subwindow_det.showMaximized()
		self.subwindow_det.setWindowFlag(Qt.FramelessWindowHint, True)

	def mostrar_sin_rst(self):
		if self.valida_subwindow() is None:
			self.inicia_subwindow()
			self.crear_ventana_detalle()
			self.objeto.sin_resultados(False)
		else:
			if self.parent.getFila() > -1:
				pass
			else:
				self.objeto.sin_resultados(False)

	def cerrar_subventana_activa(self):
		try:
			self.subwindow_det.close()
		except:
			pass


	# opciones de reactivacion de ventana segun modulo ...................
	# ....................................................................
	def reactiva_subwindow(self, valor=None):
		sub_window = self.contenedor.mdi_detalle.findChild(QDialog, str(self.ref_ventana))
		lista_sub = self.contenedor.mdi_detalle.subWindowList()
	
		# self.contenedor.mov_relativo()
		# self.contenedor.establece_altura()
	
		for x in lista_sub:
			if sub_window == x.widget():
				self.contenedor.mdi_detalle.setActiveSubWindow(x)
				x.widget().showMaximized()

		if self.valida_subwindow() is None:
			self.inicia_subwindow()
			self.crear_ventana_detalle()

			if self.parent.getFila() == -1 :#or self.parent.getFila() == 0:
				self.objeto.sin_resultados(False)
			else:
				self.update_vista_detalle()
		else:
			if self.parent.getFila() == -1 :#or self.parent.getFila() == 0:
				self.objeto.sin_resultados(False)
			else:
				self.update_vista_detalle()
			
	# ....................................................................
	def mostrar_vista(self):
		if self.valida_subwindow() is None:
			self.inicia_subwindow()
			self.crear_ventana_detalle()

			if self.parent.getFila() > -1:
				self.update_vista_detalle()
			else:
				self.objeto.sin_resultados(False)
		else:
			if self.parent.getFila() > -1:
				self.update_vista_detalle()
			else:
				self.objeto.sin_resultados(False)
	
	def update_vista_detalle(self):
		# self.contenedor.mov_relativo()
		# self.contenedor.establece_altura()
	
		if self.valida_subwindow() is None:
			self.inicia_subwindow()
			self.crear_ventana_detalle()

		# Solo procedemos si la ventana está visible (para no inyectar datos en el aire)
		if self.subwindow_det.isVisible():
			# Preparamos la UI
			self.objeto.sin_resultados(True)

			# # ¡LA INYECCIÓN! (Escrita una sola vez)
			# if hasattr(self.parent, 'get_objeto_fila_actual'):
			# 	# print('Flujo Nuevo: Inyectando objeto')
			# 	self.objeto.llenar_detalle_modulo(objeto)
			# else:
			# 	# print('Flujo Viejo: Extrayendo datos a la antigua')
			# 	self.objeto.llenar_detalle_modulo()
			self.objeto.llenar_detalle_modulo()

			# Cerramos la ventana de carga si quedó abierta
			try:
				window_indi = self.parent.ventana_descarga_ind.get_ventana_descarga()
				if window_indi.isVisible():
					window_indi.close()
			except Exception: # (Mejor poner Exception para no capturar cierres de sistema)
				pass





		# 	self.objeto.sin_resultados(True)

		# 	if hasattr(self.parent, 'get_objeto_fila_actual'):
		# 		print('existe get objeto')
		# 		self.objeto.llenar_detalle_modulo(objeto)
		# 	else:
		# 		self.objeto.llenar_detalle_modulo()

		# else:
		# 	if self.subwindow_det.isVisible():

		# 		if hasattr(self.parent, 'get_objeto_fila_actual'):
		# 			print('existe get objeto')
		# 			self.objeto.llenar_detalle_modulo(objeto)
		# 		else:
		# 			self.objeto.llenar_detalle_modulo()

		# 		self.objeto.sin_resultados(True)

		# 		try:
		# 			window_indi = self.parent.ventana_descarga_ind.get_ventana_descarga()
		# 			if window_indi.isVisible():
		# 				window_indi.close()
		# 		except:
		# 			pass