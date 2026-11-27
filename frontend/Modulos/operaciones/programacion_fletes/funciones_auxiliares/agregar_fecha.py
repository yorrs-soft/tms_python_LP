from datetime import datetime

from PyQt5 import uic
from PyQt5.QtGui import (QFont, QIcon)
from PyQt5.QtCore import (Qt, QFile)
from PyQt5.QtWidgets import (QApplication, QMessageBox, QDialog)

from  generales.funcionesGenerales import (fecha_actual)
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

qtCreatorFile = rtv("UI/operaciones/fletes/fecha_carga.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class uiAgregarFecha(QDialog, ui_form):
	def __init__(self , idselectos, parent= None):  
		QDialog.__init__(self, parent) 
		ui_form.__init__(self) 
		
		self.parent = parent
		self.idselectos = idselectos
		self.consultas = parent.consultas
		
		self.setupUi(self) 
		self.setWindowTitle("Edicion - Fecha")
		self.setWindowModality(Qt.ApplicationModal)
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

		self.label_2.setFocus()
		self.listaw = [self.label_2, self.fechad, self.btguarda]
		
		# eventos .....................
		self.btguarda.clicked.connect(self.guardafecha)
		self.coloca_fecha()
		self.btguarda.setIcon(QIcon(":/icons/guardar"))
	
	# Funciones Generales ....................................
	def keyPressEvent(self, event ):
		wfocus = QApplication.focusWidget()
		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :
			if wfocus in self.listaw:
				ix = self.listaw.index(wfocus)
				if ix != len(self.listaw)-1:
					self.listaw[ix+1].setFocus()
				else:
					if wfocus.objectName() =="btguarda":
						self.guardafecha()
		QDialog.keyPressEvent(self, event)
	
	def coloca_fecha(self):
		if self.parent.getCampo(2) == '':
			fecha_actual(self, self.fechad)
		else:
			fecha = datetime.strptime(self.parent.getCampo(2), '%d-%m-%Y')
			vfecha = datetime.strftime(fecha, '%d/%m/%Y')
			self.fechad.setDate(fecha)

	# guardamos registro ------------------------------------------
	def guardafecha(self):
		fecha = datetime.strptime(self.fechad.text(), '%d/%m/%Y')
		Fmtfecha = datetime.strftime(fecha ,'%d-%m-%Y')
	
		QMessageBox.information(self, 'Informe', 'Registro Actualizado OK')
		listaFechas = []
		for x in self.idselectos:
			listaFechas.append((fecha, x[0]))
			self.parent.getTabla().item(x[1], 2).setText(str(Fmtfecha))

		if not self.consultas().update_fecha(listaFechas):
			return
		self.parent.getTabla().setCurrentCell(self.idselectos[0][1], 1)
		# self.parent.getTabla().setCurrentItem(None)
		self.close()
