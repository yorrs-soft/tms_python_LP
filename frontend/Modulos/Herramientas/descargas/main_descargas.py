from datetime import datetime
from time import time, sleep
import os
# import win32api
import webbrowser
from urllib.request import pathname2url

from PyQt5 import uic
from PyQt5.QtCore import (Qt, QPropertyAnimation, QMimeData, QUrl)
from PyQt5.QtGui import QIcon, QFont, QDrag
from PyQt5.QtWidgets import (QDialog, QMessageBox, QMdiSubWindow, QToolButton,
						 QFrame, QSizePolicy, QFileDialog, QVBoxLayout)

from generales.funcionesGenerales import dividir_texto
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv 

qtCreatorFile = rtv("UI/frame_descargas.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class uiMainDescargas(QDialog, ui_form):
	def __init__(self, folder_path, parent=None):  
		QDialog.__init__(self, parent) 	
		ui_form.__init__(self) 
		
		self.parent = parent
		self.setupUi(self) 
		# self.setWindowModality(Qt.WindowModal)  
		self.setWindowFlag(Qt.FramelessWindowHint, True)
		
		self.eventos()
		self.createBoton = createQtoolButton
		self.folder_path = rtv(folder_path)

	# .....................................
	# .....................................
	def keyPressEvent(self , event):
		if event.key()==Qt.Key_Escape :
			self.parent.setEnabled(True)
		QDialog.keyPressEvent(self, event)

	def inicia_app(self):
		# self.parent.setEnabled(False)
		self.show()
		self.mov_relativo()		
		self.crear_total_butons()
		self.establece_altura()
		# self.setEnabled(True)
		self.reactiva_subwindow()

	def reactiva_subwindow(self):
		# self.raise_()
		self.activateWindow()
		

	def mov_relativo(self):
		posx = self.parent.x()
		posy = self.parent.y()

		tama_x = self.parent.size().width()-315
		self.move(posx+tama_x, posy+83)

	def establece_altura(self):
		pass
		# altura = self.parent.mdi.height()-1
		# self.setFixedSize(309, altura)

	def showEvent(self, event):
		self.fadeInAnimation()

	def fadeInAnimation(self):
		self.anim = QPropertyAnimation(self, b"windowOpacity")
		self.anim.setDuration(300)  
		self.anim.setStartValue(0)   
		self.anim.setEndValue(1) 
		self.anim.start()

	def eventos(self):
		self.bt_close.clicked.connect(lambda : self.close())
		# self.bt_carpeta.clicked.connect(self.abrir_carpeta)

		self.bt_close.setIcon(QIcon(':/icons/close'))
		self.bt_carpeta.setIcon(QIcon(':/icons/agregaFile'))

	def crear_total_butons(self):
		for filename in self.lista_files_carpeta(self.folder_path):
			file_button = self.createBoton(filename, self)
			file_button.clicked.connect(self.abrir_archivo)
			self.frame_lista.layout().addWidget(file_button)

	def abrir_archivo(self):
		button_select = self.sender().text().strip()
		parts = button_select.splitlines()
		todo = parts[:-1]

		name = ''
		for x in todo:
		    name += x.strip() + " "
	    
		ruta_file = (self.folder_path + str(name)).strip()
		# url_file = "file:///" + pathname2url(ruta_file)
		
		sleep(0.300)
		self.close()
		webbrowser.open(ruta_file)


	def abrir_carpeta(self):
		options = QFileDialog.Options()
		options |= QFileDialog.ReadOnly
		folder_path = QFileDialog.getExistingDirectory(self, "Seleccionar Carpeta", options=options)

		if folder_path:
			print("Carpeta seleccionada:", folder_path)

	# .............................................
	def clear_frame(self):
		while self.frame_lista.layout().count():
			widget = self.frame_lista.layout().itemAt(0).widget()
			self.frame_lista.layout().removeWidget(widget)
			widget.deleteLater()

	def lista_files_carpeta(self, folder_path):
		self.clear_frame()
		file_list = os.listdir(folder_path)
		archivos_normales = [archivo for archivo in file_list if not archivo.startswith("~$")]
		return sorted(archivos_normales, key=lambda x: os.path.getmtime(os.path.join(folder_path, x)), reverse=True)

	def closeEvent(self, event):
		event.accept()
		self.parent.setEnabled(True)
	# .............................................

class createQtoolButton(QToolButton):
	def __init__(self, filename, parent=None):
		super().__init__()
		self.parent = parent
		self.setAcceptDrops(True)
		
		font = QFont()
		font.setFamily("calibri")
		font.setPointSize(10)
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

	def crear_boton(self):
		name_ = dividir_texto(str(self.filename), 35, '')
		icono = self.file_extension(self.filename)	

		ruta_file = self.folder_path + str(self.filename)
		info_file = self.info_file(ruta_file)
	
		name_completo = "    " + name_ + f'\n    Hace {info_file[1]}'

		self.setIcon(QIcon(':/icons/' + icono))
		self.setText(name_completo)
		
		xn = name_.count('\n')
		incremento = 50 + xn*12.5
		self.setFixedHeight(int(incremento))

	# .............................................S
	def info_file(self, filename):
		tamano = os.path.getsize(filename) / 1024
		ultima_hora_modificacion = os.path.getmtime(filename)
		diferencia = datetime.now() - datetime.fromtimestamp(ultima_hora_modificacion)
		minutos_pasados = int(diferencia.total_seconds() / 60)

		hours = minutos_pasados // 60
		minutos = minutos_pasados % 60

		if hours == 0:
			tiempo = str(minutos) + ' minutos'
		else:
			if hours > 1:
				tiempo = str(hours) + ' horas'
			else:
				tiempo = str(hours) + ' hora'
		return round(tamano, 2) , tiempo
	
	def file_extension(self, filename):
		file_extension = os.path.splitext(filename)[1]
		if file_extension == '.xlsx':
			icono = 'importar_excel'
		if file_extension == '.pdf':
			icono = 'verpdf'
		if file_extension == '.zip':
			icono = 'winrar'
		if file_extension in  ['.jpeg', '.jpg', '.png']:
			icono = 'verguia'
		if file_extension == '.txt':
			icono = 'texto'
		return icono


class TransparentFrame(QFrame):
	def __init__(self):
		super().__init__()
		self.setAutoFillBackground(True)
		palette = self.palette()
		palette.setColor(self.backgroundRole(), self.palette().color(self.palette().Background))
		self.setPalette(palette)
		self.setWindowOpacity(0.7)  # 


