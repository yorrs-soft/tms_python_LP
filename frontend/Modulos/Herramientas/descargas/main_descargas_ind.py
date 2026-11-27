import os
import shutil
# import win32api

from PyQt5 import uic
from PyQt5.QtCore import (Qt, QPropertyAnimation, QMimeData, QUrl)
from PyQt5.QtGui import QIcon, QFont, QDrag
from PyQt5.QtWidgets import (QDialog, QToolButton, QSizePolicy)

from generales.funcionesGenerales import dividir_texto
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv 

qtCreatorFile = rtv("UI/frame_descargas_ind.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class uiMainDescargasIndi(QDialog, ui_form):
	def __init__(self, folder_path, parent=None):  
		QDialog.__init__(self, parent) 	
		ui_form.__init__(self) 
		
		self.parent = parent
		self.setupUi(self) 
		self.setWindowFlag(Qt.FramelessWindowHint, True)

		self.folder_path = rtv(folder_path)
		self.createBoton = createQtoolButton

	def inicia_app(self, filename):
		self.show()
		self.mov_relativo()		
		self.crear_total_butons(filename)
		self.frame_vacio.mousePressEvent = self.mi_funcion
	# ...........................................
	# ...........................................
	def mi_funcion(self, event):
		self.close()

	def mov_relativo(self):
		posx = self.parent.x()
		posy = self.parent.y()
		tama_y = self.parent.size().height() - 140
		tama_x =  12
		self.move(posx+tama_x, posy+tama_y)

	def showEvent(self, event):
		self.fadeInAnimation()

	def fadeInAnimation(self):
		self.anim = QPropertyAnimation(self, b"windowOpacity")
		self.anim.setDuration(400)  
		self.anim.setStartValue(0)   
		self.anim.setEndValue(1)   
		self.anim.start()

	def crear_total_butons(self, filename):
		self.clear_frame()
		filename = filename
		file_button = self.createBoton(filename, self)
		self.frame_2.layout().addWidget(file_button)
		
	# .............................................
	def clear_frame(self):
		while self.frame_2.layout().count():
			widget = self.frame_2.layout().itemAt(0).widget()
			self.frame_2.layout().removeWidget(widget)
			widget.deleteLater()

	def copy_dowloands(self, name_file, xtn):
		name_extension = str(name_file) + xtn
		ruta_dowloands = os.path.join(os.path.expanduser("~"), "Downloads")
		ruta_descargas = ruta_dowloands + "/" + name_extension 

		shutil.copy(self.folder_path + name_extension , ruta_descargas)
		ruta_descargas_2 = rtv('file_reports/list_downloads/') + name_extension
		shutil.copy(self.folder_path + name_extension, ruta_descargas_2)

class createQtoolButton(QToolButton):
	def __init__(self, filename, parent=None):
		super().__init__()
		self.parent = parent
		self.setAcceptDrops(True)
		
		font = QFont()
		font.setFamily("calibri")
		font.setPointSize(8)
		size_policy = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

		self.setFont(font)
		self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
		self.setAutoRaise(True)
		self.setSizePolicy(size_policy)
		self.setMaximumSize(400,1500)
		
		self.folder_path = rtv(self.parent.folder_path)
		self.filename = str(filename)		
		self.crear_boton()
		self.setStyleSheet("color: #2C3E50")

	# ........................................................
	def crear_boton(self):
		name_ = dividir_texto(str(self.filename), 30, 'IND')
		icono = self.file_extension(self.filename)	

		ruta_file = self.folder_path + str(self.filename)
		
		self.setIcon(QIcon(':/icons/' + icono))
		self.setText("  " + name_)
		
		xn = name_.count('\n')
		incremento = 40 + xn*10
		self.setFixedHeight(incremento)
			
	def mousePressEvent(self, event):
		if event.button() == Qt.LeftButton:
			file_path = self.folder_path + self.filename
			
			if self.parent.parent.get_tipo_descarga() == '02':
				ruta_dowloands = os.path.join(os.path.expanduser("~"), "Downloads")
				file_path = ruta_dowloands + "/" + self.filename
			
			mimeData = QMimeData()
			url = QUrl.fromLocalFile(file_path)
			mimeData.setUrls([url])

			drag = QDrag(self)
			drag.setMimeData(mimeData)
			drag.exec_(Qt.CopyAction)
	
	# .............................................	
	def file_extension(self, filename):
		file_extension = os.path.splitext(filename)[1]
		if file_extension == '.xlsx':
			# icono = 'importar_excel'
			icono = 'excel'
		if file_extension == '.pdf':
			icono = 'verpdf'
		if file_extension == '.zip':
			icono = 'winrar'
		if file_extension in  ['.jpeg', '.jpg', '.png']:
			icono = 'verguia'
		if file_extension == '.txt':
			icono = 'texto'
		return icono

