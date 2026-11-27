import sqlite3
import os
import os.path



from PyQt5 import QtCore, QtGui, QtWidgets, uic

from PyQt5.QtGui import (QFont, QIcon, QPalette, QBrush, QColor, QPixmap, QRegion, QClipboard,
						 QRegExpValidator)
from PyQt5.QtCore import (Qt, pyqtSignal, QFile, QDate, QTime, QSize, QTimer, QRect, QRegExp, QTranslator,
						  QLocale, QLibraryInfo)


from PyQt5.QtWidgets import (QApplication, QRadioButton,QMainWindow, QWidget, QDialog, QTableWidget, QMenu,
							 QTableWidgetItem, QAbstractItemView, QLineEdit, QPushButton,
							 QActionGroup, QAction, QMessageBox, QFrame, QStyle, QGridLayout,
							 QVBoxLayout, QHBoxLayout, QLabel, QToolButton, QGroupBox,
							 QDateEdit, QComboBox,QMessageBox, QFileDialog, QProgressBar)

# modulos carpetas
import generales.funcionesGenerales as fc
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
import generales.funcionesFormato as fmt
import Entidades.conexion as cnx


qtCreatorFile = rtv("UI/H-manteplacas.ui") 

ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class ui_manteplacas(QDialog, ui_form):
	def __init__(self , parametro,  nboton , dd, yy,  parent= None):  

		QtWidgets.QDialog.__init__(self, parent) 
		ui_form.__init__(self) 
		
		self.parent = parent
		self.listap = parametro
		self.nboton = nboton
		self.dd = dd 
		self.yy = yy
	

		self.setupUi(self) 

		self.setWindowTitle("Mantenimiento  ")
		self.move(self.dd, self.yy)
			
		# self.setWindowModality(QtCore.Qt.ApplicationModal)
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

		# funciones de inicio .............................
		self.llenacombo()

		if nboton == "addplaca":
			self.listaw = [self.placar, self.combounidad, self.btguardar]
			self.tab_Activo(0, 1, 2)
			self.placar.setFocus()
		if nboton == "btagrega": # asignar conductor
			self.listaw = [self.nlicencia, self.qchofer, self.btasignar]
			self.carga_elementos(self.placasearch, self.nlicencia)
			self.nlicencia.setFocus()
			self.tab_Activo(2, 0, 1)
		if nboton == "editaplaca":
			self.listaw = [self.placaedita, self.comboedita, self.bteditaplaca]
			self.tab_Activo(1, 0, 2)
			self.carga_elementos(self.placaedita, self.placaedita)
			ltipo = {
				'Tracto'	:	0,
				'Acoplado'	:	1,
			}
			# self.placaedita.setSelection (0,1)
			self.comboedita.setCurrentIndex(int(ltipo[self.listap[1]]))

		# eventos ........................................
		self.placar.textChanged.connect(self.mayusculas)
		self.placasearch.textChanged.connect(self.mayusculas)
		self.nlicencia.textChanged.connect(self.mayusculas)

		self.btguardar.clicked.connect(self.guardarplaca)
		self.nlicencia.editingFinished.connect(self.valida_licencia)
		self.btasignar.clicked.connect(self.asigna_conductor)
		self.bteditaplaca.clicked.connect(self.editaPlaca)

	#=========================  FUNCIONES  =====================================

	def keyPressEvent(self , event):

		wfocus = QApplication.focusWidget()

		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :

			if wfocus in self.listaw: 
				ix = self.listaw.index(wfocus)
				if ix != len(self.listaw)-1:
					self.listaw[ix+1].setFocus()
				else:
					if wfocus.objectName() == "btguardar":
						self.guardarplaca()
					if wfocus.objectName() == "btasignar":
						self.asigna_conductor()
					if wfocus.objectName() == "bteditaplaca":
						self.editaPlaca()
					
		QDialog.keyPressEvent(self, event)


	def tab_Activo (self, activo, enableed, enableed2):

		self.tabWidget.setCurrentIndex(activo)
		self.tabWidget.setTabEnabled(enableed, False)
		self.tabWidget.setTabEnabled(enableed2, False)
		
		return
		posicion = self.tabWidget.currentIndex()

		if posicion == 0:
			self.tabWidget.setTabVisible(2, False)


	def mayusculas (self, event):

		fc.texto_mayusculas(self, event)

	def llenacombo(self):

		self.combounidad.addItems(["Tracto", "Acoplado"])
		self.combounidad.setCurrentIndex(-1)

		self.comboedita.addItems(["Tracto", "Acoplado"])
		self.comboedita.setCurrentIndex(-1)

	def opciones_seleccionTba(self):

		posicion = self.tabWidgetbt.currentIndex()

		if posicion == 0:
			self.tabWidgetbt.setTabVisible(2, False)

	def enabled_box(self, valorBool):

		self.placar.setEnabled(valorBool)
		self.combounidad.setEnabled(valorBool)
		self.qlicencia.setEnabled(valorBool)
		# self.qconductor.setEnabled(valorBool)
		

	def carga_elementos (self, Nelemento, elementoFocus = None):

		Nelemento.setText(self.listap[0])
		elementoFocus.setFocus()
	
	# .......................................................................................................
	# .......................................................................................................
	# Procesos de botones diversos. 

	def valida_licencia (self):
			
		self.qchofer.setText("")
		self.qchofer.setPlaceholderText("")

		if len(self.nlicencia.text().strip()) < 10 :
			fc.alerta(self, self.nlicencia)
			return
		else:
			fc.sinalerta(self, self.nlicencia)

		# ...............................

		cnx.fnconexionBd(self)
		cnx.fncursor(self)
		self.cursor.execute("SELECT nlicencia, nombres, apellidos FROM conductores where nlicencia = '{}' ".format(self.nlicencia.text()))
		rst = self.cursor.fetchone()

		if rst :
			self.qchofer.setText(str(rst[1] + " "+ rst[2]) )
		else:
			self.qchofer.setPlaceholderText("Sin Resultados")
		
		self.cursor.close()
		self.conMysql.close()

	def guardarplaca (self):

		# validamos datos vacios
		if fc.validaCamposVacios(self, self.frame_7) :
			return

		if self.combounidad.currentText() == "":
			QMessageBox.critical(self, "Advertencia", "Información Incompleta - verifique")
			return


		cnx.fnconexionBd(self)
		cnx.fncursor(self)

		try:
			self.cursor.execute("INSERT INTO placas (nplaca, numero) VALUES ('{}' , '{}')".format( self.combounidad.currentText().lower(), self.placar.text() ))
			self.conMysql.commit()
		except:
			QMessageBox.warning(self, 'Advertencia', f'Placa {self.placar.text()}\nYa existe en la Base de Datos.')
			return
		finally:
			self.cursor.close()
			self.conMysql.close()

		QMessageBox.information(self, 'Informe', 'Numero de Placa ingresada correctamente')

		# actualiza tabla 
		self.actualizamos_tb_elementos()
		self.parent.btquitar.setEnabled(False)
		self.parent.btagrega.setEnabled(True)
		
	def actualizamos_tb_elementos (self):

		ufila = self.parent.tbplacas.rowCount() 
		# self.parent.tbplacas.insertRow(5)
		ncolumas = self.parent.tbplacas.columnCount()

		datatb = QTableWidgetItem(str(self.placar.text().strip()))
		datatb.setTextAlignment(Qt.AlignVCenter | Qt.AlignCenter)
		datatb.setBackground(QBrush(QColor("#fff")))

		tipounidad = QTableWidgetItem(str(self.combounidad.currentText()))
		tipounidad.setTextAlignment(Qt.AlignVCenter | Qt.AlignCenter)
		tipounidad.setBackground(QBrush(QColor("#fff")))
		
		conductor = QTableWidgetItem(str("   No Aplica"))
		if self.combounidad.currentIndex() == 0 :
			conductor = QTableWidgetItem(str("   No Asignado"))
		conductor.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
		conductor.setBackground(QBrush(QColor("#fff")))
		conductor.setForeground(QBrush(QColor("#FF4B4B")))
		
		self.parent.tbplacas.setItem(5, 0 , datatb)
		self.parent.tbplacas.setItem(5, 1 , tipounidad)
		self.parent.tbplacas.setItem(5, 2 , conductor)

		# self.parent.tbplacas.setCurrentCell(5,0)
		
		self.parent.SqlTabla()
		fc.filtrar_Varios_Datos(self, self.placar, self.parent.tbplacas)
		self.placar.setText("")
		self.combounidad.setCurrentIndex(-1)
		self.placar.setFocus()

	# .......................................................................................................
	# .......................................................................................................
	#  edita placa

	def tipoPLaca_conflete(self):

		# funcion paara validar si podemos camiar el tipo de unidad siempre y cuando no este fleteado, porque generaria error al momento de
		# hacer la consulta
		
		if self.comboedita.currentText() !=  self.listap[1]:

			cnx.fnconexionBd(self)
			cnx.fncursor(self)
			resultado = False
			try:
				self.cursor.execute("SELECT tracto FROM master where `"+ self.listap[1].lower() +"` = '{}'".format( self.placaedita.text()))
				rst = self.cursor.fetchall()

				if rst:
					resultado = True
					QMessageBox.warning(self,'Advertencia', 'Proceso Detenido:\n* Imposible cambiar el Tipo de Unidad.\n* Placa con Fletes Asignados.')
			
				return resultado

			except:
				QMessageBox.critical(self, 'Advertencia', 'Error Inesperado : contacte a su distribuidor del Sistema')
				return
			finally:
				self.cursor.close()
				self.conMysql.close()

	def cambioPlaca_conconductor (self):

		if self.comboedita.currentText() != self.listap[1]:

			resultado= False
		
			if self.listap[2] != "No Asignado" : 
				QMessageBox.warning(self, 'Advertencia', 'Proceso asasaDetenido: \n* Cambio de Tipo de Unidad No Procede. \n'\
										'* Conductor ya Asignado\n\nSi desea cambiar el tipo\nprimero elimine la Asignación dada')
				resultado = True
				return resultado

	
	def cambioll (self):


		if self.listap[2] != "No Aplica" :
			QMessageBox.warning(self, 'Advertencia', 'Proceso Detenido: \n* Cambio de Tipo de Unidad No Procede. \n'\
									'* Conductor ya Asignado\n\nSi desea cambiar el tipo\nprimero elimine la Asignación dada')
			resultado = True
			return resultado

	

	def editaPlaca (self):

		if fc.validaCamposVacios(self, self.frame_9):
			return
		
		if self.tipoPLaca_conflete() :
			return

		#if self.cambioPlaca_conconductor() :
		#	return

		#if self.cambioll() :
		#	return
		# ............................................

		cnx.fnconexionBd(self)
		cnx.fncursor(self)

		try:
			self.cursor.execute("UPDATE placas SET numero = '{}', nplaca = '{}' where numero  = '{}'".format(self.placaedita.text().strip(), self.comboedita.currentText().lower() , self.listap[0]))
			self.conMysql.commit()
		except : 
			QMessageBox.critical(self, 'Advertencia', 'Error Inesperado : contacte a su distribuidor del Sistema')
			return
		finally:
			self.cursor.close()
			self.conMysql.close()	

		QMessageBox.information(self, 'Informe', 'Registro Actualizado correctamente')
		# actualizamos tabla.
		fila = self.parent.tbplacas.currentRow()
		self.parent.tbplacas.item(fila, 0).setText(self.placaedita.text().strip())
		self.parent.tbplacas.item(fila, 1).setText(self.comboedita.currentText())
		# self.parent.tbplacas.item(fila, 0).setForeground(QBrush(QColor("#2C3E50")))
		
		self.close()


	# .......................................................................................................
	# .......................................................................................................
	# agregamos conductor  

	def conductor_existe (self):

		cnx.fnconexionBd(self)
		cnx.fncursor(self)
		self.cursor.execute("SELECT numero, licencia FROM placas where licencia = '{}'".format(self.nlicencia.text().strip()))
		rst = self.cursor.fetchone()

		resultado = False
		if rst:
			QMessageBox.warning(self, 'Advertencia',f"¡ Conductor ya se encuentra Asignado a la placa {rst[0]} !\nElimine la asignación anterior para Ejecutar este Proceso.  ")
			resultado= True
			return resultado

		self.cursor.close()
		self.conMysql.close()
			
	def asigna_conductor(self):

		if fc.validaCamposVacios(self, self.groupBox) :
			return

		if self.conductor_existe():
			return

		cnx.fnconexionBd(self)
		cnx.fncursor(self)
		try:
			# self.cursor.execute("UPDATE placas SET licencia  = null where licencia = '{}'".format(self.nlicencia.text()))
			self.cursor.execute("UPDATE placas SET licencia  = '{}' where numero = '{}'".format(self.nlicencia.text(), self.placasearch.text()))
			self.conMysql.commit()
		except:
			QMessageBox.critical(self, 'Advertencia', 'Error Inesperado : contacte a su distribuidor del Sistema')
			return
		finally:
			self.cursor.close()
			self.conMysql.close()

		QMessageBox.information(self, 'Informe', f'Se asigno correctamente el conductor\na la placa {self.placasearch.text()} ')

		# actualizamos tabla.
		fila = self.parent.tbplacas.currentRow()
		self.parent.tbplacas.item(fila, 2).setText(str("   " + self.qchofer.text()))
		self.parent.tbplacas.item(fila, 2).setForeground(QBrush(QColor("#2C3E50")))
		self.parent.btquitar.setEnabled(True)
		self.parent.btagrega.setEnabled(False)

		self.close()


	def fila_chofernull (seld, ntabla,Nelemento, filaselect):

		ntabla.setCurrentItem(None)
		textob = "   " + Nelemento.text()
		if textob :
			items = ntabla.findItems(textob, Qt.MatchExactly)
		
			if items:  
				item = items[0] 
				ntabla.setCurrentItem(item)
				valor = QTableWidgetItem("   No Asignado")
				# valor.setBackground(QBrush(QColor("#fff")))
				valor.setForeground(QBrush(QColor("red")))
				ntabla.setItem(ntabla.currentRow() , 2, valor)

				# ntabla.item(ntabla.currentRow() ,2).setText("   No Asignado")
				# ntabla.item(ntabla.currentRow() ,2).setForeground(QBrush(QColor("red")))
				ntabla.setCurrentCell(filaselect, 0)


if __name__ == '__main__':
	
	import sys
	
	aplicacion = QApplication(sys.argv)
	
	ventana = ui_manteplacas()
	ventana.show()
  
	
	sys.exit(aplicacion.exec_())

#    sys.exit(app.exec_())
   
