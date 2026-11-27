import json
import os

from PyQt5 import uic
from PyQt5.QtCore import (Qt, QPropertyAnimation)
from PyQt5.QtWidgets import (QDialog, QMainWindow)
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv 
from .procesa_vista_detalle import ProcesaVistaDetalle

qtCreatorFile = rtv("UI/herramientas/contenedor_general.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

# -- Contenedor princiapl - detalle - imagenes ...............

class UiMasterVistaFlotante(QMainWindow, ui_form):
	def __init__(self, parent=None):  
		QMainWindow.__init__(self, parent) 	
		ui_form.__init__(self) 
		
		self.parent = parent
		self.setupUi(self) 
		self.setWindowTitle('- -')
		self.barra_titulo()	

		self.variable_resetear_ancho = 'NO'
		self.variable_anchos = 0
		self.variable_image = ''

		self.datos_json = self.anchos_json()[1]
		self.tipo_visual =  self.parent.tipo_vista()
		
	# ....................................................................
	def barra_titulo(self):
		self.setWindowFlag(Qt.WindowCloseButtonHint, False)
		self.setWindowFlag(Qt.WindowMaximizeButtonHint, False)
		self.setWindowFlag(Qt.WindowMinimizeButtonHint, False)

	def inicia_app(self, valor):
		self.mov_relativo()		
		self.establece_altura()
		self.ancho_frame_tabla()

	def resizeEvent(self, event):
		if self.isVisible():
			ancho = str(self.width())
		
			if self.parent.barra_t.vista_detalle.isChecked():
				self.datos_json['anchos']['ancho_detalle'] = 509
			if self.parent.barra_t.vista_pdf.isChecked():
				self.datos_json['anchos']['ancho_pdf'] = 770
			if self.variable_image == 'VISTA_IMAGE':
				self.datos_json['anchos']['ancho_image'] = ancho
			
			with open(rtv('resources/anchos_flotante.json'), 'w') as file:
				json.dump(self.datos_json, file)
			self.variable_anchos += 1

	def showEvent(self, event):
		# self.fadeInAnimation()
		pass

	def fadeInAnimation(self):
		self.anim = QPropertyAnimation(self, b"windowOpacity")
		self.anim.setDuration(00)  
		self.anim.setStartValue(0)   
		self.anim.setEndValue(1) 
		self.anim.start()

	def cierra_subwindow_opens(self):
		sub_window = self.mdi_detalle.findChild(QDialog, 'UiVistaMaster')
		lista_sub = self.mdi_detalle.subWindowList()

		for x in lista_sub:
			x.setVisible(False)
			if x.widget() == sub_window:
				if self.parent.barra_t.vista_pdf.isChecked():
					x.setVisible(True)
					self.mdi_detalle.setActiveSubWindow(x)

			if self.parent.barra_t.vista_detalle.isChecked():
				activa = self.parent.mdi.activeSubWindow()
				x.setVisible(True)	

	def abre_subwindows_open(self):
		sub_window = self.mdi_detalle.findChild(QDialog, 'UiVistaMaster')
		lista_sub = self.mdi_detalle.subWindowList()
		
		for x in lista_sub:
			x.setVisible(False)
			if x.widget() == sub_window:
				x.setVisible(True)
				self.mdi_detalle.setActiveSubWindow(x)
				self.parent.barra_t.vista_detalle.setChecked(False)

				
	def abre(self):
		lista_sub = self.mdi_detalle.subWindowList()
		for x in lista_sub:
			x.setVisible(True)

	def keyPressEvent(self , event):
		if event.key()==Qt.Key_Escape :
			event.ignore()
			# self.close()
			# if self.parent.vista_detalle.isChecked() :
			# 	self.parent.vista_detalle.setCheckable(False)
			# else:
			# 	self.parent.vista_pdf.setCheckable(False)
		QMainWindow.keyPressEvent(self, event)
		
	def cierra_ventana(self):
		self.close()

	# .......................................
	def reasignar_valores_posicion(self):
		self.mov_relativo()
		self.establece_altura()

	def asignar_variable_image(self, valor):
		self.variable_image = valor

	def anchos_json(self):
		with open(rtv('resources/anchos_flotante.json'), 'r') as file:
			datos = json.load(file)
		
			anchos = 509
			if self.parent.barra_t.vista_detalle.isChecked():
				anchos = datos.get('anchos').get('ancho_detalle')
			if self.parent.barra_t.vista_pdf.isChecked():
				anchos = datos.get('anchos').get('ancho_pdf')

			if self.variable_image == 'VISTA_IMAGE':
				anchos = datos.get('anchos').get('ancho_image')

		return int(anchos), datos

	def mov_relativo(self):
		posx = int(self.parent.x())
		posy = int(self.parent.y())
		# ancho = self.parent.size().width()* self.parent.valor_ancho + 10

		if self.tipo_visual == 'NM':
			v_ancho = 10
		else:
			v_ancho = 5

		ancho = self.anchos_json()[0] + v_ancho
		tama_x = int(self.parent.size().width()- ancho)
		self.move(posx+tama_x, posy+89)

	def establece_altura(self):
		# ancho = self.parent.width() * self.parent.valor_ancho
		if self.tipo_visual == 'NM':
			v_altura = 40
		else:
			v_altura = 12

		ancho = self.anchos_json()[0]
		altura = self.parent.mdi.height() - v_altura
		self.resize(ancho, altura)

	def ancho_frame_tabla(self):
		variable_ancho = 38 
		if self.tipo_visual == 'NM':
			self.setWindowFlag(Qt.FramelessWindowHint, False)
			return
		else:
			variable_ancho = 30 
			self.setWindowFlag(Qt.FramelessWindowHint, True)

		self.establecer_ancho_tablas(variable_ancho)
			
	def establecer_ancho_tablas(self, variable_ancho):
		activa = self.parent.mdi.activeSubWindow()
		if activa == None:
			return
		sw_activa =activa.widget()
		ancho_json = self.anchos_json()[0] + variable_ancho
		
		ancho_mdi = self.parent.mdi.width()	
		ancho_final = ancho_mdi - 33
	
		if self.isVisible():
			ancho_final = ancho_mdi - ancho_json

		try:
			sw_activa.frame_tabla.setFixedWidth(ancho_final)
		except:
			pass

	def resetea_anchos(self):
		if self.tipo_visual == 'NM':
			activa = self.parent.mdi.activeSubWindow()
			if activa == None:
				return
			sw_activa =activa.widget()
			ancho_mdi = self.parent.mdi.width()	
	
			if self.parent.barra_t.menu_expanse.isChecked():
				valor =  213
			else:
	 	 		valor = 0
	
			ancho_final = ancho_mdi - 33 + valor
			try:
				sw_activa.frame_tabla.setFixedWidth(ancho_final)
			except:
				pass

















	# activa = self.parent.mdi.activeSubWindow()
	# if activa == None:
	# 	return
	# sw_activa =activa.widget()
	# ancho_json = self.anchos_json()[0] + 40
	
	# ancho_mdi = self.parent.mdi.width()	
	# # ancho_f = self.width()
	# ancho_final = ancho_mdi - 25

	
	
	# if self.isVisible():
	# 	### ancho_final = ancho_mdi - ancho_f - 40  
	# 	# if self.parent.barra_t.menu_expanse.isChecked():
	# 	# 	valor =  42
	# 	# else:
	# 	# 	if self.parent.barra_t.vista_detalle.isChecked():
	# 	# 		valor = 40
	# 	# 	else:
	# 			# valor = 60
	# 	### ancho_final = ancho_mdi - ancho_mdi* self.parent.valor_ancho - valor
	# 	ancho_final = ancho_mdi - ancho_json
	# try:
	# 	sw_activa.frame_tabla.setFixedWidth(ancho_final)
	# except:
	# 	pass