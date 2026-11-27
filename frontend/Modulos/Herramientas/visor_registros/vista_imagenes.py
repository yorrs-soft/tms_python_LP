from datetime import datetime
import os
from PIL import Image

from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QFont, QDrag, QPixmap, QImage
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv 

qtCreatorFile = rtv("UI/herramientas/vista_imagenes.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class UiVistaImagenes(QDialog, ui_form):
	def __init__(self, parent=None):  
		QDialog.__init__(self, parent) 	
		ui_form.__init__(self) 
		
		self.parent = parent
		self.setupUi(self)  
		self.setWindowTitle('Visor Imagenes')
		self.setWindowIcon(QIcon(":/icons/verguia"))
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, False)

		self.setObjectName("UiVistaImagenes")
		self.eventos()
		self.iconos()
		self.zoom_mas_factor = 590
	# .....................................
	def keyPressEvent(self , event):
		if event.key()==Qt.Key_Escape :
			# event.ignore()
			pass
		QDialog.keyPressEvent(self, event)

	def eventos(self):
		self.bt_mas.clicked.connect(self.zoom_mas)

	def iconos(self):
		self.bt_mas.setIcon(QIcon(':/icons/zoom_mas'))
		self.bt_menos.setIcon(QIcon(':/icons/zoom_menos'))
		self.bt_descarga.setIcon(QIcon(':/icons/descargas'))

	def build_nombre(self):
		return self.ruta + '/' + self.name_file

	def add_ruta_imagen(self, ruta, name_file):
		self.ruta = ruta
		self.name_file = name_file
		self.carga_imagen()
		self.activateWindow()

	def tamano_imagen(self, ruta):
		imagen = Image.open(ruta)
		tamano = imagen.size
		imagen.close()
		return tamano

	def carga_imagenDDDDDD(self):
		fileLoad = self.build_nombre()
		self.fileLoad_ = fileLoad
		if not self.existsFile(fileLoad):
			ruta_efectivo =  self.ruta + '/' + 'EFECTIVO.jpeg'
			imagen_load = QPixmap(ruta_efectivo)
		else:
			try:
				if self.tamano_imagen(fileLoad)[0] > 600:
					imagen_load = QPixmap(fileLoad).scaled(590, 590, Qt.KeepAspectRatio , Qt.SmoothTransformation)
				else:
					imagen_load = QPixmap(fileLoad)
			except:
				QMessageBox.warning(self, 'Advertencia', 'Archivo dañado  :\n'
					'La imagen no puede ser reconocida.')
				return

		self.label_oc.setPixmap(imagen_load)

	def existsFile(self, ruta_file):
		return os.path.exists(ruta_file) 

	# .............................
	def zoom_mas(self):
		print(self.fileLoad_)
		self.zoom_mas_factor += 10
		imagen_load = QPixmap(self.fileLoad_).scaled(self.zoom_mas_factor, 590, Qt.KeepAspectRatio , Qt.SmoothTransformation)
		self.label_oc.setPixmap(imagen_load)

