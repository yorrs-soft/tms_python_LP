from PyQt5 import uic
from PyQt5.QtGui import (QFont, QIcon)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox)

from generales.funcionesFormato import formatoTabla
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.contentablas.contenido_liquidaciones import ContenidoLiquidaciones
from Modulos.menu_herramientas.conductores.lista_conductores import uiListaConductores

from .consultas_usuarios import SentenciasUsuariosWeb
from .delegate_usuarios import DelegateUsuariosWeb

qtCreatorFile = rtv("UI/usuarios/create_users.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class UiUsuariosWeb(QDialog, ui_form):
	def __init__(self,  parent= None):  
		QDialog.__init__(self, parent) 	
		ui_form.__init__(self) 
		
		self.parent = parent
		self.setupUi(self) 
		self.setWindowTitle("Usuarios Web")
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

		self.consultas = SentenciasUsuariosWeb()
		self.tabla = ContenidoLiquidaciones
		self.listaw = [self.filter]
		self.eventos()
	
	def eventos(self):
		formatoTabla(self.getTabla(), (70, 170, 200, 60), self)
		self.cargar_tabla()

		self.getTabla().setItemDelegate(DelegateUsuariosWeb())

	def keyPressEvent(self , event):
		wfocus = QApplication.focusWidget()
		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :
			if wfocus in self.listaw: 
				ix = self.listaw.index(wfocus)
				if ix != len(self.listaw)-1:
					self.listaw[ix+1].setFocus()

		if event.key() == Qt.Key_F2:
			self.ventana_conductores()

		QDialog.keyPressEvent(self, event)
	
	def getTabla(self):
		return self.tb_users

	# -- Funciones varias ...............................
	def ventana_conductores(self):
		qfocus = QApplication.focusWidget()
		if qfocus.objectName() == 'dni' :
			ventana = uiListaConductores(self)
			ventana.signal_conductor.connect(lambda valor: self.asignar_conductor(qfocus, valor))
			ventana.show()

	def asignar_conductor(self, qfocus, valor):
		self.nombres.setText(str(valor[1]))
		self.ruc_dni.setText(str(valor[0][-8:]))


	# -- Informacion de ventana .........................
	def cargar_tabla(self):
		rst = self.consultas.lista_usuarios_web()
		self.consultas.cerrar_conexion()

		self.getTabla().setRowCount(0)
		if not rst:
			return

		self.tabla().tabla_usuarios_web(self.getTabla(), rst, 0)
