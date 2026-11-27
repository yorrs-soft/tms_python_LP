
class ventanasDescargasManager():
	_instance = None	

	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.ventana_indi = None
		return cls._instance
	
	def set_ventana_descarga(self, ventana_indi):
		self.ventana_indi = ventana_indi
		
	def get_ventana_descarga(self):
		return self.ventana_indi


class VentanasDescargaPrincipal():
	_instance = None	

	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.ventana_gral = None
		return cls._instance
	
	def set_ventana_descarga_gral(self, ventana_gral):
		self.ventana_gral = ventana_gral
		
	def get_ventana_descarga_gral(self):
		return self.ventana_gral







# class dragButton(QToolButton):
# 	def __init__(self, name_file, ruta,  parent=None):
# 		super().__init__()

# 		self.parent = parent
# 		self.name_file = str(name_file)

# 		self.setAcceptDrops(True)
# 		self.setText(name_file + '.pdf')
# 		self.setIcon(QIcon(':/icons/verpdf'))
# 		self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
# 		self.setAutoRaise(True)
# 		self.file_path = rtv(ruta + name_file + ".pdf")

	

# 	def add_to_frame(self):
# 		ventana = uiMainDescargasInd(self)
# 		ventana.show()
# 		ventana.mov_relativo()		
# 		ventana.crear_total_butons()

# 		return
# 		frame_descargas = DescargaManager().get_frame_contenedor()
# 		for x in frame_descargas.findChildren(QVBoxLayout):
# 			QMessageBox.information(self.parent, 'Informe', 'PDF generado correctamente')
# 			# ................................................
# 			# l_qtb = 0
# 			for q in frame_descargas.findChildren(QToolButton):
# 				# l_qtb += 1
# 				index = x.indexOf(q)
# 				if self.name_file + '.pdf' == q.text():
# 					return

# 			# x.insertWidget(2, self)
# 			x.addWidget(self)		
# 			# ................................................
# 			if index == 6:
# 				x.takeAt(2).widget().deleteLater()

# 	def mouseDoubleClickEvent(self, event):
# 		if event.button() == Qt.LeftButton:
# 			win32api.ShellExecute(0, "open", self.file_path, None, "", 1)

# 	def mousePressEvent(self, event):
# 		if event.button() == Qt.LeftButton:
# 			mimeData = QMimeData()
# 			url = QUrl.fromLocalFile(self.file_path)
# 			mimeData.setUrls([url])

# 			drag = QDrag(self)
# 			drag.setMimeData(mimeData)
# 			drag.exec_(Qt.CopyAction)

# 	def copy_dowloands(self):
# 		ruta_dowloands = os.path.join(os.path.expanduser("~"), "Downloads")
# 		ruta_descargas = ruta_dowloands + "/" + self.name_file
		
# 		# username = getpass.getuser()
# 		# ruta_descargas = f"C:/Users/{username}/Downloads/" + self.name_file
# 		shutil.copy(self.file_path, ruta_descargas  + ".pdf")

# 		ruta_descargas_2 = rtv('file_reports/list_downloads/') + self.name_file
# 		shutil.copy(self.file_path, ruta_descargas_2  + ".pdf")
# 		# .......................
# 		# self.limpiar_directorio()
	
