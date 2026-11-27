
import os
from datetime import datetime, date
# import bcrypt

from PyQt5 import QtCore, QtGui, QtWidgets, uic

from PyQt5.QtGui import (QFont, QIcon, QPalette, QBrush, QColor, QPixmap, QRegion, QClipboard,
						 QRegExpValidator)
from PyQt5.QtCore import (Qt, QFile, QDate, QTime, QSize, QTimer, QRect, QRegExp, QTranslator,
						  QLocale, QLibraryInfo)
from PyQt5.QtWidgets import  (QApplication, QDialog, QMessageBox)

# modulos carpetas

from werkzeug.security import generate_password_hash, check_password_hash

import generales.funcionesGenerales as fc
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.Administracion.users.cambio_password import *
import Entidades.conexion as cnx

qtCreatorFile = rtv("UI/usuarios/usuarios.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class ui_cambiopassword(QDialog, ui_form):
	def __init__(self ,  parent= None):  

		QtWidgets.QDialog.__init__(self, parent) 
		ui_form.__init__(self) 
		
		self.parent = parent
	
		self.setupUi(self) 
		self.setWindowIcon(QIcon(":/icons/password"))
		self.setWindowTitle(" Cambio Password")
		
		self.setWindowModality(QtCore.Qt.ApplicationModal)
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)
			
		self.listaw= [self.nclave, self.rclave, self.btmodifica]
	
		#iconos de botones
		self.btmodifica.setIcon(QIcon(":/icons/editaguia"))
		
		#funciones de inicio
		self.nameusers.setText("  " + self.parent.lusuario.text())

		# eventó de botones
		self.btmodifica.clicked.connect(self.modifica)
		
	#=========================  FUNCIONES  =====================================

	def keyPressEvent(self , event):

		wfocus = QApplication.focusWidget()
	
		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :

			if wfocus in self.listaw:
				ix = self.listaw.index(wfocus)
				if ix != len(self.listaw)-1:
					self.listaw[ix+1].setFocus()	
				else:
					if wfocus.objectName()=="btmodifica":
						self.modifica()
		
	
		QDialog.keyPressEvent(self, event)

	# modifica clave ...............................................................
	# ..............................................................................

	def modifica (self):

		if fc.validaCamposVacios(self, self.frame_4):
			return

		# validamos passowrd iguales
		clave1 = self.nclave.text().strip()
		clave2 = self.rclave.text().strip()
		if clave2 != clave1 :
			QMessageBox.warning(self,'Advertencia', 'Operacion Denegada :\n'
									'-----------------------'
									'\nClaves no Coinciden')
			return

		# pass_text = self.nclave.text().strip()
		# pass_text = pass_text.encode()

		# salt = bcrypt.gensalt()
		# pass_segura = bcrypt.hashpw(pass_text, salt)
		
		texto = self.nclave.text().strip()
		texto_encriptado = generate_password_hash(texto)
		lpassword = [(texto_encriptado , self.nameusers.text().strip())]

		cnx.fnconexionBd(self)
		cnx.fncursor(self)
		try:
			# self.cursor.execute(" CREATE USER 'PAUL'@'%' IDENTIFIED VIA mysql_native_password " \
			# " USING '***';GRANT ALL PRIVILEGES ON *.* TO 'PAUL'@'%' " \
			# " REQUIRE NONE WITH GRANT OPTION MAX_QUERIES_PER_HOUR 0 MAX_CONNECTIONS_PER_HOUR 0 "\
			# " MAX_UPDATES_PER_HOUR 0 MAX_USER_CONNECTIONS 0"\
			# # " GRANT ALL PRIVILEGES ON `paucars`.* TO 'YRIVERA'@'%' WITH GRANT OPTION"
			# )

			self.cursor.executemany("UPDATE usuarios set contrasena =%s where nusuario = %s", lpassword)
			self.conMysql.commit()
		except:
			fc.error_sistema(self)
			return
		finally:
			self.cursor.close()
			self.conMysql.close()

		QMessageBox.information(self,'Informe', 'Password actualizado OK')
		self.close()


	   
if __name__ == '__main__':
	
	import sys
	
	aplicacion = QApplication(sys.argv)

	
	ventana = ui_cambiopassword()
	ventana.show()
	
	sys.exit(aplicacion.exec_())