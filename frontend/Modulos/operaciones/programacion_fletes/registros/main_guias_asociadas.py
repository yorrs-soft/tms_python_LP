import sqlite3
import os
import os.path
import pathlib
#from progress.bar import Bar # ChargingBar
from datetime import datetime

from PyQt5 import uic
from PyQt5.QtGui import (QFont, QIcon)
from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import (QApplication, QMainWindow, QDialog, QMessageBox)

from generales.funcionesGenerales import (texto_mayusculas, valida_campos_vacios, clear_form,
										validatorNumero, combinacion_teclas, question_elimina,
									)
from generales.funcionesFormato import formatoTabla
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

qtCreatorFile = rtv("UI/operaciones/fletes/main_guias.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class uiMainGuiasAsociadas(QDialog, ui_form):
	def __init__(self , parent= None):  
		QDialog.__init__(self, parent) 
		ui_form.__init__(self) 
		
		self.parent = parent
		self.setupUi(self) 
		self.setWindowTitle("Guias asociadas al Servicio")
		self.setWindowModality(Qt.ApplicationModal)
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)
	
		self.listaw = [self.comboguias, self.gserie, self.gcorrel, self.bt_agrega]
		self.consultas = parent.consultas
		self.valor_existencia = ''

		self.llenacombo()
		self.personaliza_tabla()
		self.carga_tabla()
		self.eventos()
	
	# Funciones generales ...........................
	def keyPressEvent(self, event):
		wfocus = QApplication.focusWidget() 
		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter:
			if wfocus in self.listaw: 
				ix = self.listaw.index(wfocus) 
				if ix != len(self.listaw)-1: 
					self.listaw[ix+1].setFocus()
				else:
			 		if wfocus.objectName() =="bt_agrega":
			 			self.agregaGuia()
		if event.modifiers() == Qt.ShiftModifier and event.key() == Qt.Key_F8:
			self.open_guides_duplicate()
				
		QDialog.keyPressEvent(self, event)

	def eventos(self):
		self.bt_agrega.clicked.connect(self.agregaGuia)
		self.gserie.textChanged.connect(lambda event: texto_mayusculas(self, event))
		self.bt_delete.clicked.connect(self.eliminaguia)
		self.comboguias.currentTextChanged.connect(self.cambiotipoGuia)

		validatorNumero(self, self.gcorrel, "[0-9]+")
		validatorNumero(self, self.gserie, "[a-zA-Z0-9]*")
			
	def getTabla(self):
		return self.tablaguia

	def getFila(self):
		return self.getTabla().currentRow()

	def getCampo(self, columna):
		return self.getTabla().item(self.getFila(), columna).text().strip()

	def personaliza_tabla(self):
		formatoTabla(self.getTabla() , (130, 70, 90), self)
		self.bt_agrega.setIcon(QIcon(':/icons/guardar'))
		self.bt_delete.setIcon(QIcon(':/icons/delete'))
	# ...............................................
	def llenacombo(self):
		self.comboguias.addItems(["GUIA TRANSPORTISTA", "GUIA REMITENTE"])
		self.comboguias.setCurrentIndex(0)
	
	def cambiotipoGuia (self, event):
		if event == "GUIA REMITENTE":
			self.gserie.clear()

	def eliminaguia(self):
		fila = self.tablaguia.selectedItems()
		if self.getFila() > -1:
			if question_elimina(self, 'Eliminar', 'Desea quitar el elemento Seleccionado'):
				tupla_a_eliminar = [dato.text() for dato in self.getTabla().selectedItems()]
				self.getTabla().removeRow(self.getFila())
				# eliminar de tupla ......
				self.parent.lista_guias.remove(tuple(tupla_a_eliminar))

	# ...........................................
	def open_guides_duplicate(self):
		print('VENTANA ABIERTA , BUSCANDO')

	# insertar guia .............................
	def valida_guia_existe(self):
		if self.comboguias.currentIndex() == 1:
			return
		valor = [(self.gserie.text().strip(), self.gcorrel.text().zfill(8)), ('','')]
		empresa = self.parent.combo_empresa.currentIndex()+1

		rst = self.consultas().list_exists_guia(tuple(valor), empresa)
		if rst == []:
			return
		QMessageBox.warning(self, 'Advertencia', 'Guia ya se encuentra en la Base de Datos\n'
							'* Verifique que el dato ingresado sea el correcto')
		self.gcorrel.setFocus()
		return True

	def valida_guia_remit(self):
		if self.comboguias.currentIndex() == 0:
			return
		valor = [(self.gserie.text().strip(), self.gcorrel.text().zfill(8)), ('','')]
		empresa = self.parent.combo_empresa.currentIndex()+1

		rst = self.consultas().guia_remit_exist(tuple(valor), 
			self.parent.rucr.text(), 
			self.parent.rucd.text(),
			empresa)
		if rst == []:
			return
		QMessageBox.warning(self, 'Advertencia', 'Guia Remitente ya se encuentra en la Base de Datos\n'
							'* Verifique que el dato ingresado sea el correcto')
		self.gcorrel.setFocus()
		return True

	def guia_repeat_on_table(self):
		valores = [self.comboguias.currentText(), 
				self.gserie.text().strip(),
				self.gcorrel.text().strip().zfill(8)]

		for x in range(self.getTabla().rowCount()):
			ntipo = self.getTabla().item(x,0).text().strip()
			nguia = self.getTabla().item(x,1).text().strip()
			nserie = self.getTabla().item(x,2).text().strip()

			if ntipo in valores and nguia in valores and nserie in valores:
				QMessageBox.warning(self, 'Advertencia', 'Guia ya se encuentra agregada a la Tabla')
				self.gcorrel.setFocus()
				return True

	def agregaGuia(self):
		if valida_campos_vacios(self, self.frame_4):
			return
		if len(self.gserie.text()) < 4 :
			QMessageBox.warning(self, "Advertencia", "El Formato de la Serie es Incorrecto")
			self.gserie.setFocus()
			return
		if self.guia_repeat_on_table():
			self.valor_existencia = True
			return
		if self.valida_guia_existe():
			self.valor_existencia = True
			return
		if self.valida_guia_remit():
			return
		# ........................................	
		rst = [(
			self.comboguias.currentText(),
			self.gserie.text(),
			self.gcorrel.text().zfill(8)
		)]
		fila = self.getTabla().rowCount()
		self.parent.tabla().tabla_guias_asociadas(self.getTabla(), rst, fila)
		self.getTabla().setCurrentCell(fila,0)
		self.save_array()
		self.clearDatos()

	def save_array(self):
		self.parent.lista_guias.append((
			self.comboguias.currentText(),	
			self.gserie.text(),
			self.gcorrel.text().zfill(8)
		))

		count_gr = 0
		count_gt = 0
		for x in self.parent.lista_guias:
			if x[0] == 'GUIA REMITENTE':
				count_gr +=1
			if x[0] == 'GUIA TRANSPORTISTA':
				count_gt += 1

		self.parent.label_gt.setText(str(count_gt))
		self.parent.label_gr.setText(str(count_gr))

		lguiat = []
		for q in self.parent.lista_guias:
			if x[0] == 'GUIA TRANSPORTISTA':
				lguiat.append(str(x[1]) + '-'+ str(x[2]))
		
		if len(lguiat) > 0:
			if self.parent.label_guia.text().strip() == '':
				self.parent.label_guia.setText(str(lguiat[0]))

	def clearDatos (self):
		if self.comboguias.currentText() == "GUIA TRANSPORTISTA" : 
			self.gcorrel.clear()
		else:
			self.gcorrel.clear()
		self.comboguias.setFocus()		

	# .........................................
	def carga_tabla(self):
		if self.parent.lista_guias == []:
			return
		self.getTabla().setRowCount(0)
		self.parent.tabla().tabla_guias_asociadas(self.getTabla(), self.parent.lista_guias, 0)

	#..........................................
	def closeEvent(self, event):
		event.accept()
		# self.ubica_index_condicion()

	# def ubica_index_condicion(self):
		# self.parent.tabWidget.setCurrentIndex(2)
		# event = 2
		# self.parent.hoja_adicionales(event)
	# 
	
