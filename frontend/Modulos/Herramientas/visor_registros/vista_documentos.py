from datetime import datetime

import os
import fitz
import shutil

from PyQt5 import uic
from PyQt5.QtCore import (Qt)
from PyQt5.QtGui import QIcon, QPixmap, QImage
from PyQt5.QtWidgets import ( QDialog, QScrollArea)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv 

qtCreatorFile = rtv("UI/herramientas/vista_master.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class UiVistaMasterPdf(QDialog, ui_form):
	def __init__(self,  parent=None):  
		QDialog.__init__(self) 	
		ui_form.__init__(self) 
		
		self.parent = parent
		self.setupUi(self)  
		
		self.doc = None
		self.eventos()
		self.setObjectName("UiVistaMaster")
		self.iconos()
		self.centro_previo = False
		self.windowd_maximized = None
		self.posiciona_visor()
		
		self.zoom_factor_guia_t = 100
		self.zoom_factor_2 = 120
		self.zoom_factor_boucher = 120
		self.zoom_factor_image = 89
		self.zoom_factor_guias = 115
		self.zoom_factor_orden = 115
		self.open_close = False
		self.numero_pagina = 0
		self.tipo_vista = ''
		self.label_5.setFixedWidth(0)
		self.frame_nav.setVisible(False)
		# self.resize(775, 690)
		
	# .....................................
	# .....................................
	def keyPressEvent(self , event):
		if event.key()==Qt.Key_Escape :
			event.ignore()
		# QDialog.keyPressEvent(self, event)

	def tamanio_original(self):
		self.setWindowState(Qt.WindowNoState)	
		# self.resize(775, 690)
		self.resize(825, 690)

	def eventos(self):
		self.bt_pdf.clicked.connect(self.mostrar_descarga)
		# self.bt_print.clicked.connect(self.imprimir_pdf)
		self.bt_mas.clicked.connect(self.zomm_mas_oc)
		self.bt_menos.clicked.connect(self.zomm_menos_oc)
		self.slider_zoom.valueChanged.connect(self.actualizar_valor_slider)

		self.bt_derecha.clicked.connect(self.avanza_pagina)
		self.bt_izquierda.clicked.connect(self.retrocede_pagina)
		self.inicio_variables()

	def iconos(self):
		self.bt_print.setIcon(QIcon(':/icons/print'))
		self.bt_pdf.setIcon(QIcon(':/icons/exportapdf'))
		self.bt_izquierda.setIcon(QIcon(':/icons/izquierda'))
		self.bt_derecha.setIcon(QIcon(':/icons/derecha'))

	def inicio_variables(self):
		self.label_ruta.setVisible(False)
		self.label_razon.setVisible(False)
		self.zoom_factor = 115
		self.value_zoom.setText(str(self.zoom_factor)+ '%')
		self.slider_zoom.setValue(self.zoom_factor)
		self.bt_mas.setIcon(QIcon(':/icons/zoom_mas'))
		self.bt_menos.setIcon(QIcon(':/icons/zoom_menos'))

	def habilita_asociados(self):
		self.bt_asociados.setEnabled(True)

	# ....................................
	def visualizacion_flotante(self):
		self.setWindowTitle("Vista Renderizada ")
		self.setWindowIcon(QIcon(":/icons/iconopdf"))	
		self.label_5.setFixedWidth(165)
		self.frame_nav.setVisible(True)
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, False)
		
		# Configurar como ventana independiente
		# self.setWindowFlags(Qt.Window | Qt.WindowMaximizeButtonHint)
		self.setWindowFlags(self.windowFlags() | Qt.WindowMaximizeButtonHint)
		
		# --- Solución a la persistencia del estado ---
		self.tamanio_original() 
	  # ---------------------------------------------
		self.posiciona_visor_especial()

		self.show()
		self.activateWindow()
		self.cierra_indiv()

	def cargar_valores_image(self):
		self.tipo_vista = 'GASTOS_VIATICOS'
		self.zoom_factor = self.zoom_factor_image
		self.llena_silder(self.zoom_factor)

	def carga_valores_guias_electronicas(self):
		self.tipo_vista = 'GUIA_ELECTRONICA'
		self.zoom_factor = self.zoom_factor_guia_t
		self.llena_silder(self.zoom_factor)

	def carga_valores(self):
		self.tipo_vista = 'FACTURA'
		self.zoom_factor = self.zoom_factor_2
		self.llena_silder(self.zoom_factor)
		
	def carga_valores_boucher(self):
		self.tipo_vista = 'BOUCHER'
		self.zoom_factor = self.zoom_factor_boucher
		self.llena_silder(self.zoom_factor)

	def carga_valores_guias(self):
		self.tipo_vista = 'GUIAS'
		self.zoom_factor = self.zoom_factor_guias
		self.llena_silder(self.zoom_factor)

	def carga_valores_ordenes(self):
		self.tipo_vista = 'ORDEN'
		self.zoom_factor = self.zoom_factor_orden
		self.llena_silder(self.zoom_factor)

	def llena_silder(self, valor):
		self.value_zoom.setText(str(valor)+ '%')
		self.slider_zoom.setValue(valor)

	def posiciona_barra_top(self):
		scroll_area = self.findChild(QScrollArea)
		if scroll_area:
			vertical_scrollbar = scroll_area.verticalScrollBar()
			vertical_scrollbar.setValue(vertical_scrollbar.minimum())
		
	def posiciona_visor(self):
		if not self.centro_previo: 
			x = int(self.parent.x() + (self.parent.width() - self.width()) / 2)
			y = int(self.parent.y() + (self.parent.height() - self.height()) / 2)
			self.move(x, y)
			self.centro_previo = True 
	
	def posiciona_visor_especial(self):
		if self.windowd_maximized:
			self.move(311, 81)


	def max_maximized(self):
		ancho = self.parent.width()*0.85
		alto = self.parent.height()*0.88
		# self.setFixedSize(ancho, alto)
		
	# ....................................
	def liberar_file_pdf(self):
		if self.doc is not None:
			try:
				self.doc.close()
			except:
				pass

	def cierra_indiv(self):
		try:
			self.parent.cerrar_ventana_ind()
			self.parent.cerrar_ventana_gral()
		except:
			pass

	def sin_resultados(self):
		self.label_oc.clear()

	def carga_imagen(self, ruta_seleccion, valor):
		try:
			self.numero_pagina = 0
			self.label_oc.clear()
			self.doc = fitz.open(ruta_seleccion)
			self.display_pdf()
			self.label_ruta.setText(str(ruta_seleccion))
			self.label_razon.setText(str(valor))
			self.habilita_zoom()	
			self.habilita_navegacion()
		except:
			self.label_ruta.setText('None')
			self.label_razon.setText('None')
			self.label_oc.setText('Sin Resultados que Mostrar')
			self.habilita_zoom()	
			self.habilita_navegacion() 

	def carga_miniatura(self, ruta_seleccion):
		try:
			self.numero_pagina = 0
			self.zoom_factor = 60
			self.doc = fitz.open(ruta_seleccion)
			imagen_renderizada = self.display_pdf_miniatura()
			return imagen_renderizada
		except:
			return 'not_found'


	def carga_vista_label(self, ruta_seleccion, valor_zoom):
		try:
			self.numero_pagina = 0
			self.zoom_factor = valor_zoom
			self.doc = fitz.open(ruta_seleccion)
			imagen_renderizada = self.display_pdf_miniatura()
			return imagen_renderizada
		except:
			return 'not_found'

	def habilita_zoom(self):
		if self.label_ruta.text() == 'None':
			self.bt_mas.setEnabled(False)
			self.bt_menos.setEnabled(False)
			self.slider_zoom.setEnabled(False)
			# self.bt_print.setEnabled(False)
			self.bt_pdf.setEnabled(False)
		else:
			self.bt_mas.setEnabled(True)
			self.bt_menos.setEnabled(True)	
			self.slider_zoom.setEnabled(True)		
			self.bt_pdf.setEnabled(True)
			# self.bt_print.setEnabled(True)

	def resetea_content_ordenes(self):
		self.label_oc.clear()
		self.label_oc.setText('Sin Resultados que Mostrar')
		self.label_ruta.setText('None')
		self.label_razon.setText('None')
		self.habilita_zoom()


	# Pdf Renderizado ........................................
	# ........................................................
	def display_pdf_miniatura(self):
		if self.doc is not None:
			pixamp =  self.render_page_as_pixmap(0) 
			return pixamp

	def display_pdf_miniatura_update(self):
		if self.doc is not None:
			pixamp =  self.render_page_as_pixmap_update(0) 
			return pixamp
	
	def display_pdf(self):
		if self.doc is not None:
			self.posiciona_barra_top()
			pixamp =  self.render_page_as_pixmap(0) 
			self.label_oc.setPixmap(pixamp)
			self.open_close = True

	def render_page_as_pixmap(self, page_number):
		if self.doc is not None and 0 <= page_number < self.doc.page_count:
			page = self.doc.load_page(self.numero_pagina)		
			page_height = page.rect.height
			# crop_box = fitz.Rect(0, 0, page.rect.width  , page_height * 0.45)
			# page.set_cropbox(crop_box)
			valor = round(float(self.zoom_factor/100), 2)
			image = page.get_pixmap(matrix=fitz.Matrix(valor, valor))
			image_qt = QImage(image.samples, image.width, image.height, image.stride, QImage.Format_RGB888)
			pixmap = QPixmap.fromImage(image_qt)
			return pixmap

	def render_page_as_pixmap_update(self, page_number):
		if self.doc is not None and 0 <= page_number < self.doc.page_count:
			page = self.doc.load_page(page_number)
			
			# Calcular el factor de zoom
			valor = float(self.zoom_factor / 100)
			
			# Obtener el pixmap de la página con el factor de zoom
			image = page.get_pixmap(matrix=fitz.Matrix(valor, valor))
			
			# Convertir el pixmap de PyMuPDF a QImage
			# Usamos QImage.Format_RGBX8888 para la compatibilidad con el stride
			# y los datos (samples) de PyMuPDF
			image_qt = QImage(
				image.samples, 
				image.width, 
				image.height, 
				image.stride, 
				QImage.Format_RGBX8888
			)
			
			pixmap = QPixmap.fromImage(image_qt)
			return pixmap


	# opiones botones ...........................
	# ...........................................
	def mostrar_descarga(self):		
		ruta_file = self.label_ruta.text()
		segmentos = ruta_file.split('/')
		nombre_archivo = self.label_razon.text().strip() + ' - ' + str(segmentos[-1])
		self.save_file_descargas(ruta_file, nombre_archivo)
		self.parent.abrir_descarga_individual_sinextension(nombre_archivo)
		self.parent.ventana_descargas()

	def save_file_descargas(self, file_original, nombre_archivo):
		ruta_dowloands = os.path.join(os.path.expanduser("~"), "Downloads")
		ruta_descargas = ruta_dowloands + "/" + str(nombre_archivo)
	
		file_copiado = rtv('file_reports/list_downloads/') + str(nombre_archivo)
		try:
			shutil.copy(file_original,  file_copiado)
			shutil.copy(file_original,  ruta_descargas)
		except:
			pass
		# self.elimina_file(file_copiado)

	def elimina_file(self, ruta_file):
		try:
			os.remove(ruta_file)
		except:
			pass

	def dic_tipo_zoom(self):
		dic_tipo = {
			'FACTURA' : 'zoom_factor_2',
			'BOUCHER' : 'zoom_factor_boucher',
			'GUIAS' : 'zoom_factor_guias',
			'ORDEN' : 'zoom_factor_orden',
			'GASTOS_VIATICOS' : 'zoom_factor_image',
		}
		return dic_tipo

	def zomm_mas_oc(self):
		self.zoom_factor += 10
		if self.tipo_vista in self.dic_tipo_zoom():
			attr_name = self.dic_tipo_zoom()[self.tipo_vista]
			
			zoom_factor_attr = getattr(self, attr_name)
			setattr(self, attr_name, zoom_factor_attr + 10)
		self.updateZoom()

	def zomm_menos_oc(self):
		self.zoom_factor -= 10
		if self.tipo_vista in self.dic_tipo_zoom():
			attr_name = self.dic_tipo_zoom()[self.tipo_vista]

			zoom_factor_attr = getattr(self, attr_name)
			setattr(self, attr_name, zoom_factor_attr - 10)
			zoom_factor_attr += 10	
		self.updateZoom()

	def updateZoom(self):
		if self.zoom_factor/100 <= 0.4:
			self.zoom_factor = 50

		if self.zoom_factor/100 >= 2.1:
			self.zoom_factor = 200
		
		self.slider_zoom.setValue(self.zoom_factor)
		# self.ejecutar_zoom(self.zoom_factor)

	def actualizar_valor_slider(self):
		valor = self.slider_zoom.value()
		self.value_zoom.setText(str(valor) + '%')

		self.zoom_factor = valor
		try:
			self.ejecutar_zoom(self.zoom_factor)
		except:
			pass

	def ejecutar_zoom(self, valor):
		self.doc = fitz.open(self.label_ruta.text().strip())	
		self.display_pdf() 

	# ver asociados ............
	def generar_variables_asociados(self, objeto, valores):
		pass
		# self.objeto = objeto(valores, self)

	def ventana_asociados(self):
		# self.objeto.show()
		pass
		
	# impresion ................
	def imprimir_pdf(self):
		name_file = r"{}".format(self.label_ruta.text())
		print_pdf_windows(name_file)

	# navegacion ...................
	def habilita_navegacion(self):
		count_pag = self.doc.page_count
		self.bt_izquierda.setEnabled(False)
		if count_pag > 1:
			self.bt_derecha.setEnabled(True)
		else:
			self.bt_derecha.setEnabled(False)
		self.pag_izq.setText('01')
		self.pag_dere.setText(str(count_pag).zfill(2))

	def avanza_pagina(self):
		self.numero_pagina += 1
		self.doc = fitz.open(self.label_ruta.text().strip())	
		self.display_pdf() 
		self.bt_izquierda.setEnabled(True)

		self.pag_izq.setText(str(self.numero_pagina+1).zfill(2))
		if self.numero_pagina == self.doc.page_count -1:
			self.bt_derecha.setEnabled(False)

	def retrocede_pagina(self):
		self.numero_pagina -= 1
		self.doc = fitz.open(self.label_ruta.text().strip())	
		self.display_pdf() 

		self.pag_izq.setText(str(self.numero_pagina+1).zfill(2))
		if self.doc.page_count > 1:
			self.bt_derecha.setEnabled(True)
		if self.numero_pagina == 0:
			self.bt_izquierda.setEnabled(False)
			# 	self.bt_derecha.setEnabled(True)

	def closeEvent(self, event):
		event.accept()
		self.open_close = False
		self.windowd_maximized = self.windowState() & Qt.WindowMaximized
