
import os
import sys

import requests
from xml.dom import minidom
from dotenv import load_dotenv

from PyQt5 import uic #type:ignore
from PyQt5.QtGui import (QIcon)
from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox  )

from principal import Principal
from accesdatabase.conexionBD import conexionData 
from generales.funcionesFormato import estiloQframe
import generales.funcionesGenerales as  fc
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

# import qrc.images 
from werkzeug.security import  check_password_hash

qtCreatorFile = rtv("UI/loginUsuario.ui") 	
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class ui_login(QDialog, ui_form):
	def __init__(self, parent= None):  
		# Carga variables del archivo .env al entorno
		load_dotenv()
		
		QDialog.__init__(self) 
		ui_form.__init__(self)
		# super(ui_login, self).__init__(parent) 
		self.setupUi(self) 
	
		self.setWindowTitle("Login de Usuarios")
		self.setWindowIcon(QIcon(":/icons/usulogin")) 
		
		self.setWindowModality(Qt.NonModal)
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

		# self.labelicono.setPixmap(QPixmap(":/icons/sisgep"))
		
		estiloQframe(self)
		self.setStyleSheet(self.estiloFrame)
		self.llenacombo()

		# lista para evento press .........................
		self.listaw = [self.combotipo, self.usuario, self.contrasena, self.combo_conexion, self.btiniciar]

		#------------------- eventos ----------------------
		# self.usuario.textChanged.connect(self.mayusculas)
		fc.conectar_mayusculas(self.usuario)
		self.btiniciar.clicked.connect(self.inicioSesion)

		self.contrasena.setStyleSheet("background-image : url(':/icons/editclave'); background-repeat:no-repeat; background-position:right")
		self.usuario.setStyleSheet("background-image : url(':/icons/validausuario'); background-repeat:no-repeat; background-position:right")


	#=========================  FUNCIONES  =====================================

	def keyPressEvent(self, event):
		wfocus = QApplication.focusWidget()
		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :
			if wfocus in self.listaw: 
				ix = self.listaw.index(wfocus)
				if ix != len(self.listaw)-1:
					self.listaw[ix+1].setFocus()		
				else:
					self.inicioSesion()
		QDialog.keyPressEvent(self, event)

	# def mayusculas (self, event):
	# 	wfocus = self.sender()
	# 	try:
	# 		wfocus.setText(event.upper())
	# 	except:
	# 		pass

	def llenacombo(self):
		self.combotipo.addItems(["Usuario", "Administrador"])
		self.combotipo.setCurrentIndex(0)

		self.combo_conexion.addItems(["Local", "Internet"])
		self.combo_conexion.setCurrentIndex(0)


	# GENERAMOS ARCHIVO DE CONEXION ...........................................
	# .........................................................................
	def reemplazaTexto (self, nodo, textonuevo):
		if nodo.firstChild.nodeType != nodo.TEXT_NODE:
			raise Exception("Error")
		nodo.firstChild.replaceWholeText(textonuevo)

	def modifica_xml (self, nusu):
		doc = minidom.parse(rtv("resources/inicializacion.xml"))
		listaconexion = doc.getElementsByTagName('usuario')

		for nodo in listaconexion:
			self.reemplazaTexto(nodo, nusu)

		fichero = open(rtv("resources/inicializacion.xml"), 'w')
		fichero.write(doc.toxml())
		fichero.close()
	
	# ........................................................................

	# VALIDAMOS USUARIO CONECTADO ............................................
	def usuario_conectado (self , nusu):
		# cnx.crear_conexion(self)
		# cnx.fncursor(self)


		# self._conexion = cnx().crear_conexion()
		# cursor = self._conexion.cursor()
		# try:
		# 	cursor.execute("SELECT USER, HOST from INFORMATION_SCHEMA.PROCESSLIST where db = 'paucars' order by TIME desc")
		# 	rst = cursor.fetchall()
		# except:
		# 	fc.error_sistema(self)
		# 	return
		# finally:
		# 	cursor.close()
		# 	self._conexion.close()

		query = (
			"SELECT USER, HOST from INFORMATION_SCHEMA.PROCESSLIST where db = 'paucars' order by TIME desc"
		)
		response  = requests.post("http://192.168.10.29:8080/consulta_api", json={'query': query, 'param': param})
		if response.status_code == 200:
			rst = response.json()
		# return []

		lista_users = []
		lista_host = []
		for x in rst:
			lista_users.append(x[0])
			if x[0] == nusu:
				lista_host.append(x[1])

		# pc sesion
		pc_sessioin = lista_host[0]
		find_host = pc_sessioin.find(':')
		extrae_session = pc_sessioin[0:find_host]
		# .......................................
		return lista_users, extrae_session, lista_host


	def inicioSesion(self):
		nusu = self.usuario.text().strip()
		ncontra = self.contrasena.text().strip()
		tipoacc = self.combotipo.currentText().lower()

		# validaciones ...............................
		if fc.validaCamposVacios(self, self.frameLogin) :
			return
		self.modifica_xml(nusu)
		
		# if cnx.fnconexionBd(self) :
		self._conexion = conexionData().crear_conexion()
		cursor = None
		# if not self._conexion :
		# 	self.usuario.setFocus()
		# 	return

		try:
			cursor = self._conexion.cursor()
			cursor.execute("SELECT contrasena, tipo FROM usuarios where nusuario  = %s" ,(nusu,))
			rst = cursor.fetchone()	
		except:
			fc.error_sistema(self)
			return
		finally:
			if cursor:
				cursor.close()
				self._conexion.close()


		# query = (
		# 	"SELECT contrasena, tipo FROM usuarios where nusuario  = %s limit 1"
		# )
		
		
		# param = (nusu,)
		# response  = requests.post("http://192.168.10.29:8080/consulta_api_one", json={'query': query, 'param': param})
		# if response.status_code == 200:
		# 	rst = response.json()
		if rst:
			if tipoacc != rst[1]:
				QMessageBox.warning(self, 'Advertencia','Tipo de Acceso no corresponde a este Usuario')
				self.combotipo.setFocus()
				return
			if not check_password_hash(rst[0], ncontra ):
				QMessageBox.warning(self, 'Advertencia','Contraseña Incorrecta')
				self.contrasena.setFocus()	
				return

			valor_conexion = "CONEXION_INTERNET"
			if self.combo_conexion.currentIndex() == 0:
				valor_conexion = "CONEXION_LOCAL"
			
			QMessageBox.information(self, 'Informe', 'Acceso correcto a la Data')
			ventana2 = Principal(nusu, valor_conexion)
			ventana2.showMaximized()
			ventana.close()

		else:
			QMessageBox.warning(self, "Informe", "Conexion a API REST - no disponible")


if __name__ == '__main__':
	import sys
	aplicacion = QApplication(sys.argv)
	ventana = ui_login()
	ventana.show()
	sys.exit(aplicacion.exec_())
