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
from .mant_placas import *
from ..conductores.conductores import *
import Modulos.Reportes.exportar_excel.placas_export as rexc 
import Entidades.conexion as cnx


qtCreatorFile = rtv("UI/H-placas.ui") 

ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class ui_placas(QDialog, ui_form):
	def __init__(self , ancho, alto,  parent= None):  

		QtWidgets.QDialog.__init__(self, parent) 
		ui_form.__init__(self) 
		
		self.parent = parent
		self.ancho = ancho
		self.alto = alto

		self.setupUi(self) 

		self.setWindowTitle("Control de Placas")

		if self.ancho >= 1200 and self.ancho <= 1900 :
			self.setFixedSize(self.ancho*0.365 , self.alto*0.625)
		else:
			self.setFixedSize(self.ancho*0.265 , self.alto*0.552)
			
	
		self.anchoFrame = self.frameGeometry().width()
		self.altoFrame = self.frameGeometry().height()


		calculoposicion = (ancho - self.anchoFrame)/2
		calculoposiciony = (alto - self.altoFrame)/2
		self.posy = calculoposiciony + 60
		self.posx = calculoposicion + self.anchoFrame +20

		# self.ladoizquierdo = calculoposicion - self.anchoFrame

		qRect = self.frameGeometry()
		
		self.setWindowModality(QtCore.Qt.ApplicationModal)
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

		# funciones de inicio. 
		self.placagral.setFocus()
		fmt.formatoTabla(self.tbplacas , (70,80,240), self)
		self.SqlTabla()

		# EVENTOS ................................................

		self.placagral.textChanged.connect(self.mayusculas)	
		self.placagral.editingFinished.connect(self.buscaPlaca)
	
		self.tbplacas.itemClicked.connect(self.bloqueo_botones)
		self.tbplacas.currentItemChanged.connect(self.bloqueo_botones)
	
		self.btagrega.clicked.connect(self.ventanaMaestra)
		self.addplaca.clicked.connect(self.ventanaMaestra)
		self.btquitar.clicked.connect(self.quitaConductor)
		self.editaplaca.clicked.connect(self.ventanaMaestra)
		self.btconductor.clicked.connect(self.ventana_conductor)
		self.btelimina.clicked.connect(self.elimina_placa)
		self.btexcel.clicked.connect(self.exporta_excel)
	
		#iconos de botones
		self.addplaca.setIcon(QIcon(":/icons/addplaca"))
		self.editaplaca.setIcon(QIcon(":/icons/editaguias"))
		self.btelimina.setIcon(QIcon(":/icons/eliminaplaca"))
		self.btagrega.setIcon(QIcon(":/icons/fleten"))
		self.btquitar.setIcon(QIcon(":/icons/quitarsel"))
		self.btconductor.setIcon(QIcon(":/icons/agregachofer"))
		self.btexcel.setIcon(QIcon(":/icons/excelsvg"))

		# self.btconductor.setIcon(QIcon(":/icons/agregachofer"))
		
	
	#=========================  FUNCIONES  =====================================


	def keyPressEvent(self , event):

		wfocus = QApplication.focusWidget()

		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :

			# if wfocus in self.listaw: 
			# 	ix = self.listaw.index(wfocus)
			# 	if ix != len(self.listaw)-1:
			# 		self.listaw[ix+1].setFocus()
			# 	else:
			# 		if wfocus.objectName() == "btguardar":
			# 			self.guardarplaca()
			pass

		if event.key() == Qt.Key_Escape :
			try:
				self.ventanach.close()
			except:
				pass
			try:
				self.ventanap.close()
			except:
				pass
					
		QDialog.keyPressEvent(self, event)


	def mayusculas (self, event):

		fc.texto_mayusculas(self, event)


	def opciones_seleccionTba(self):

		posicion = self.tabWidgetbt.currentIndex()

		if posicion == 0:
			self.tabWidgetbt.setTabVisible(2, False)

	# ............................................................................

	def exporta_excel(self):

		cnx.fnconexionBd(self)
		cnx.fncursor(self)
		try:
			self.cursor.execute("SELECT  numero, nplaca, conductores.nombres, conductores.apellidos, conductores.nlicencia FROM placas LEFT JOIN conductores "\
								 " ON conductores.nlicencia = placas.licencia WHERE numero <> 'NO APLICA' and numero <> 'NO' ORDER BY nplaca desc, numero asc" ) 
			rst = self.cursor.fetchall()
		except:
			fc.error_sistema(self)
			return
		finally:
			self.cursor.close()
			self.conMysql.close()

		if rst:
			listarst = []
			for x in rst:

				nomrec = str(x[2]) + " " + str(x[3])
				if x[2] == None:
					nomrec = '-'
				if x[3] == None:
					nomrec = '-'
				vlice = x[4]
				if x[4] == None:
					vlice = '-'

				ldatos = x[0], x[1], nomrec , vlice
				listarst.append(ldatos)

			rexc.placas_report(self, listarst)
	
	# ............................................................................
	# ventana maestra

	def valorfila (self, ntabla):

		fila = ntabla.selectedItems()
		if fila :
			indice= fila[0].row()
			vplaca = str(ntabla.item(indice, 0).text())
			vtipo = str(ntabla.item(indice, 1).text())
			vchofer = str(ntabla.item(indice, 2).text()).strip()
			# seleccion = [dato.text() for dato in ntabla.selectedItems()]
			# selezip = zip(*[iter(seleccion)]*3)
			# selelista = list(selezip)

			selelista= [vplaca, vtipo, vchofer]
			return selelista


	def ventanaMaestra(self):

		# validamos la ocpion escogida para pasar parametros.
		try:
			self.ventanap.close()
		except:
			pass
			
		botonPresionado = self.sender()
		nboton = botonPresionado.objectName() 

		parametro = self.valorfila(self.tbplacas)
		if nboton == "btagrega":
			self.ventanap = ui_manteplacas(parametro, nboton, self.posx, self.posy, self)
	
		if nboton == "addplaca":
			self.ventanap = ui_manteplacas("", nboton, self.posx, self.posy, self)

		if nboton == "editaplaca":
			if self.valorfila(self.tbplacas) :
				self.ventanap = ui_manteplacas(parametro, nboton, self.posx, self.posy, self)
			else:
				return

		self.ventanap.show()


	# ............................................................................
	# Elimina Registro placa. 

	def elimina_placa(self):

		fila = self.tbplacas.currentRow()
		nplaca = self.tbplacas.item(fila, 0).text()
		nchofer = self.tbplacas.item(fila, 2).text().strip()

		if nchofer == 'No Asignado' or nchofer == 'No Aplica':
			pass
		else:
			QMessageBox.warning(self, 'Advertencia', 'Permiso Denegado\nElimine primero la asignación del Conductor')
			return

		if fc.question_elimina(self, 'Eliminar Placa', f'¿ Seguro que desea Eliminar la Placa N° : {nplaca} ?'):

			cnx.fnconexionBd(self)
			cnx.fncursor(self)
			try:
				self.cursor.execute("DELETE from placas where numero = '{}'".format(nplaca))
				self.conMysql.commit()
			except:
				fc.error_sistema(self)
			finally:
				self.cursor.close()
				self.conMysql.close()

			QMessageBox.information(self, 'Informe', 'Placa Eliminada Correctamente')
			self.tbplacas.removeRow(fila)

	# ............................................................................
	# tabs tabla choferes. 

	def enabletabs(self, boleano = False):

		self.tabWidgetbt.setTabVisible(2, boleano)


	def quitaConductor(self):

		vplaca = self.valorfila(self.tbplacas)
		if self.valorfila(self.tbplacas) == None :
			return
		
		# validamos si queremos eliminar el registro:
		elegir = QMessageBox(self)
		elegir.setWindowTitle("Quitar Asignación")
		elegir.setIcon(QMessageBox.Question)
		elegir.setText(f"¿ Seguro que desea eliminar el conductor a esta Placa ? ")
		botonSi = elegir.addButton("Si", QMessageBox.YesRole)
		botonCancelar = elegir.addButton("No", QMessageBox.NoRole)
			
		elegir.exec_()
		if elegir.clickedButton() == botonSi:
			cnx.fnconexionBd(self)
			cnx.fncursor(self)
			try:
				self.cursor.execute("UPDATE placas SET licencia = null where numero = '{}'".format(vplaca[0]))
				self.conMysql.commit()
			except:
				QMessageBox.critical(self, 'Advertencia', 'Error Inesperado:\nContacte a su distribuidor del Sistema')
				return
			finally:
				self.cursor.close()
				self.conMysql.close()

			QMessageBox.information(self, 'Informe', 'Asignación Quitada Correctamente')
			self.tbplacas.item(self.tbplacas.currentRow(), 2).setText("   No Asignado")
			self.tbplacas.item(self.tbplacas.currentRow(), 2).setForeground(QBrush(QColor("red")))
			self.btagrega.setEnabled(True)
			self.btquitar.setEnabled(False)

	def ventana_conductor(self):

		self.ventanach = ui_conductores(self.anchoFrame, self.altoFrame,self)
		self.ventanach.show()


	def bloqueo_botones (self):

		fila = self.tbplacas.selectedItems()
		if fila:

			self.btagrega.setEnabled(False)
			self.btquitar.setEnabled(False)

			indice = fila[0].row()
			estadochofer = str(self.tbplacas.item(indice, 2).text()).strip()

			if estadochofer == "No Asignado" :
				self.btagrega.setEnabled(True)

			if estadochofer != "No Asignado" :
				self.btquitar.setEnabled(True)

			if estadochofer == "No Aplica" :
				self.btquitar.setEnabled(False)
						
		#	self.tbplacas.clearContents()
		#	self.tbplacas.setRowCount(0)


	# ............................................................................
	# tabs agregar choferes . 

	def sinalerta (self):

		fc.sinalerta(self, self.qlicencia)

	def buscaconductor (self):

		cnx.fnconexionBd(self)
		cnx.fncursor(self)

		self.cursor.execute("SELECT nlicencia, nombres, apellidos FROM conductores where  nlicencia = '{}' LIMIT 1".format(self.qlicencia.text().strip()))
		rst = self.cursor.fetchone()

		fc.sinalerta(self, self.qlicencia)
		if rst :
			self.qchofer.setText(str(rst[1] + " " + rst[2]))
		
		else:
			self.qchofer.setText("")
			fc.alerta(self, self.qlicencia)

		self.cursor.close()
		self.conMysql.close()

	
	def asignarPlaca(self):

		cnx.fnconexionBd(self)
		cnx.fncursor(self)
		try:
			self.cursor.execute("UPDATE placas SET licencia = '{}' where numero = '{}'".format(self.qlicencia.text(), self.placasearch.text()))
			self.conMysql.commit()
		except:
			QMessageBox.critical(self, '"Advertencia', "Error Inesperado - Contactese con su distribuidor del Sistema")
		finally:
			self.cursor.close()
			self.conMysql.close()


	# ............................................................................

	def formato_placa (self):

		# extraemos parametos de placas
		valorplaca 	= self.placar.text().strip()
		campouno 	= len(valorplaca[:3])
		separador 	= valorplaca[3:4]
		campodos 	= len(valorplaca[4:])
			
		if campouno != 3 :
			QMessageBox.warning(self, "Advertencia", "El Formato de la Placa ingresado \nes Incorrecto")
			return
		if separador != "-" :
			QMessageBox.warning(self, "Advertencia", "El Formato de la Placa ingresado \nes Incorrecto")
			return
		if campodos != 3 :
			QMessageBox.warning(self, "Advertencia", "El Formato de la Placa ingresado \nes Incorrecto")
			return
		

	# ............................................................................
	# filtro de placa. 

	def buscaPlaca (self):

		# fc.filtrar_Varios_Datos(self, self.placagral, self.tbplacas)
		valortexto = self.placagral.text().strip()
		cnx.fnconexionBd(self)
		cnx.fncursor(self)
		try:
			self.cursor.execute("SELECT numero, nplaca, conductores.nombres, conductores.apellidos FROM placas"
								" LEFT JOIN conductores ON conductores.nlicencia = placas.licencia"
								" WHERE placas.numero LIKE '{}' "
								" or conductores.nombres like '{}'"
								" or conductores.apellidos like '{}' ORDER BY nplaca desc, numero asc".format("%" + valortexto +"%", "%" + valortexto +"%", "%" + valortexto +"%")
								)
			rst = self.cursor.fetchall()		
		except:
			fc.error_sistema(self)
			return
		finally:
			self.cursor.close()
			self.conMysql.close()

		self.cargatabla(rst)


	def SqlTabla (self):	

		cnx.fnconexionBd(self)
		cnx.fncursor(self)
		try:
			self.cursor.execute("SELECT  numero, nplaca, conductores.nombres, conductores.apellidos FROM placas LEFT JOIN conductores "\
								 " ON conductores.nlicencia = placas.licencia WHERE numero <> 'NO APLICA' and numero <> 'NO' ORDER BY nplaca desc, numero asc" ) #" where numero = '{}' GROUP BY placas.licencia".format(self.placagral.text()))
			rst = self.cursor.fetchall()
		except:
			fc.error_sistema(self)
			return
		finally:
			self.cursor.close()
			self.conMysql.close()

		self.cargatabla(rst)
	

	def cargatabla (self , rstsql):

		ncolumas = self.tbplacas.columnCount()
		#reseteamos contenido
		self.tbplacas.clearContents()
		self.tbplacas.setRowCount(0)

		fila = 0
		for x in rstsql:
	
			for q in range(3):
		
				self.tbplacas.setRowCount(fila+1)	
				datab = QTableWidgetItem(str(x[q]))
				datab.setBackground(QBrush(QColor("#fff")))
				datab.setTextAlignment(Qt.AlignVCenter | Qt.AlignCenter)
				
				if x[1] == "acoplado" and x[2] == None :
					nombrechofer = QTableWidgetItem("   No Aplica")
				elif x[1] =="camioneta" and x[2] == None:
					nombrechofer = QTableWidgetItem("   No Aplica")
				elif x[1] == "tracto" and x[2] == None :
					nombrechofer = QTableWidgetItem("   No Asignado")
					nombrechofer.setForeground(QBrush(QColor("#FF4B4B")))
				elif x[2] != None:
					nombrechofer = QTableWidgetItem(str( "   " + x[2] + " " + x[3]))
					# self.labelcheck.setPixmap(QPixmap(":/icons/edita"))
				
				if x[1] == "tracto":
					tipop = QTableWidgetItem("Tracto")
				else:
					tipop = QTableWidgetItem("Acoplado")
				tipop.setBackground(QBrush(QColor("#fff")))
				tipop.setTextAlignment(Qt.AlignVCenter | Qt.AlignCenter)

				nombrechofer.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
				nombrechofer.setBackground(QBrush(QColor("#fff")))

				self.tbplacas.setItem(fila, q, datab)
				self.tbplacas.setItem(fila, 2, nombrechofer)
				self.tbplacas.setItem(fila, 1, tipop)

			fila +=1

		
	def closeEvent(self, event):
	    
	        event.accept()
	        try:
	        	self.ventanach.close()
	        except:
	        	pass
	        try:
	        	self.ventanap.close()
	        except:
	        	pass

class QLabelClickable(QLabel):

    clicked = pyqtSignal()
    
    def __init__(self, *args):
        QLabel.__init__(self, *args)
   
    def mouseReleaseEvent(self, ev):
        self.clicked.emit()
		

if __name__ == '__main__':
	
	import sys
	
	aplicacion = QApplication(sys.argv)
	
	ventana = ui_placas()
	ventana.show()
  
	
	sys.exit(aplicacion.exec_())

#    sys.exit(app.exec_())
   