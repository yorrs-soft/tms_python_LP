from PyQt5.QtGui import QIcon, QFont
from PyQt5.QtCore import (Qt, QSize, pyqtSignal)
from PyQt5.QtWidgets import (QWidget,QToolButton,  QToolBar, QAction, QSizePolicy)

class MenuToolbar():
	def __init__(self, parent=None):
		self.parent = parent

	def carga_botones_barra(self):
		stylo_toolbar = '''
		QToolBar {
			border-bottom:1px solid #ABB2B9;
			}
		'''
		# tb = self.addToolBar('File')
		self.tb = QToolBar("Barra de herramientas", self.parent)
		self.parent.addToolBar(self.tb)
		self.tb.setStyleSheet(stylo_toolbar)
		self.tb.setIconSize(QSize(22,25))

		tipo_font = QFont('calibri', 8)
		# tipo_font.setFamily()

		# navegator 01 ............................................
		# .........................................................
		navegador = QAction(" Opciones Generales  :   ", self.parent)
		navegador.setFont(tipo_font)
		navegador.setEnabled(False)
		self.tb.addAction(navegador)	
		
		self.menu_expanse = QAction(QIcon(":/icons/lista_menu"), f'', self.parent)
		self.menu_expanse.setFont(tipo_font)
		self.menu_expanse.setIconText(f'\u0020 Mostrar - Ocultar Menu ')
		# self.menu_expanse.triggered.connect(self.parent.mostrar_ocultar_menu)
		self.menu_expanse.setCheckable(True)
		self.tb.addAction(self.menu_expanse)
		
		self.update_tabla = QAction(QIcon(":/icons/update_negro"), ' Update Tabla', self.parent)
		self.update_tabla.setFont(tipo_font)
		self.update_tabla.setIconText('\u0020 Update Tabla ')
		self.update_tabla.setEnabled(False)
		self.tb.addAction(self.update_tabla)
				
		self.tb.addSeparator()


		# navegator 02 ............................................
		# .........................................................
		navegadorh = QAction(" ", self.parent)
		navegadorh.setFont(tipo_font)
		navegadorh.setIconText('\u0020 Historial - Registro  :  ')
		navegadorh.setEnabled(False)
		self.tb.addAction(navegadorh)	

		self.vista_historial = QAction(QIcon(":/icons/historial"), 'Ver Historial Registro', self.parent)
		# self.vista_historial.triggered.connect(self.parent.mostrar_vista_historial)
		# self.vista_historial.setCheckable(True)
		self.tb.addAction(self.vista_historial)
		self.vista_historial.setEnabled(False)

		self.users = QAction(QIcon(":/icons/users2"), f'', self.parent)
		self.users.setFont(tipo_font)
		self.users.setIconText(f'\u0020 Usuarios Activos ')
		self.users.setEnabled(False)
		self.tb.addAction(self.users)
		

		# navegator 03 ............................................
		# .........................................................
		navegador3 = QAction(" Opciones Modulo   :   ", self.parent)
		navegador3.setFont(tipo_font)
		navegador3.setIconText('\u0020 Opciones Modulo   :   ')
		navegador3.setEnabled(False)
		self.tb.addAction(navegador3)	

		self.ocultar_mostrar = QAction(QIcon(":/icons/mostrar_ocultar"), ' Exporta detalle de Consulta', self.parent)
		# self.ocultar_mostrar.triggered.connect(self.mostrar_ocultar_columnas)
		self.ocultar_mostrar.setEnabled(False)

		# self.tb.addAction(self.ocultar_mostrar)

		self.filter_master = QAction(QIcon(":/icons/filtro_master"), ' Filtros Modulo Activo', self.parent)
		# self.filter_master.triggered.connect(self.parent.filtro_modulos)
		self.filter_master.setEnabled(False)
		self.tb.addAction(self.filter_master)
		
		self.tb.addSeparator()

		self.excel_tabla = QAction(QIcon(":/icons/exportatable"), ' Exporta Solo tabla Actual', self.parent)
		self.excel_tabla.setEnabled(False)
		self.tb.addAction(self.excel_tabla)

		# self.bt_mov_detallado = QAction(QIcon(":/icons/excel20"), ' Exporta detalle de Consulta', self.parent)
		# # self.bt_mov_detallado.triggered.connect(self.parent.exportar_tabla_por_filtro)
		# self.bt_mov_detallado.setEnabled(False)
		# self.bt_mov_detallado.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
		# self.tb.addAction(self.bt_mov_detallado)

		self.bt_mov_detallado = QToolButton(self.parent)
		self.bt_mov_detallado.setIcon(QIcon(":/icons/excel20"))
		# self.bt_mov_detallado.setText('Exporta detalle de Consulta')
		self.bt_mov_detallado.setToolButtonStyle(Qt.ToolButtonIconOnly)
		self.bt_mov_detallado.setEnabled(False)
		# self.bt_mov_detallado.clicked.connect(self.parent.exportar_tabla_por_filtro)
		self.tb.addWidget(self.bt_mov_detallado)

		# navegator 04 ............................................
		# .........................................................
		navegador4 = QAction(" Visualizacion Registro  :   ", self.parent)
		navegador4.setFont(tipo_font)
		navegador4.setIconText('\u0020   Visualizacion Registro  :  ')
		navegador4.setEnabled(False)
		self.tb.addAction(navegador4)	

		self.vista_detalle = QAction(QIcon(":/icons/open_view"), 'Visualizar Detalle Lateral', self.parent)
		# self.vista_detalle.triggered.connect(self.parent.mostrar_vista_detalle)
		self.vista_detalle.setCheckable(True)
		self.vista_detalle.setEnabled(False)
		self.tb.addAction(self.vista_detalle)

		self.vista_pdf = QAction(QIcon(":/icons/vista_flotante"), 'Visualizar Preliminar PDF', self.parent)
		# self.vista_pdf.triggered.connect(self.parent.mostrar_vista_documentos_pdf)
		self.vista_pdf.setCheckable(True)
		self.vista_pdf.setEnabled(False)
		self.tb.addAction(self.vista_pdf)

		# ..............................................
		# ..............................................
		spacer = QWidget()
		spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
		self.tb.addWidget(spacer)

		# navegator 05 ............................................
		# .........................................................
		navegador5 = QAction(" Opciones File  :   ", self.parent)
		navegador5.setFont(tipo_font)
		navegador5.setIconText('\u0020 Opciones File  :  ')
		navegador5.setEnabled(False)
		self.tb.addAction(navegador5)	

		self.descarga = QAction(QIcon(":/icons/descargas"), 'Descargas Realizadas por sesión', self.parent)
		# self.descarga.triggered.connect(self.parent.ventana_descargas)
		self.tb.addAction(self.descarga)

		navegador5 = QAction(" ", self.parent)
		navegador5.setIconText('\u0020   ')
		navegador5.setEnabled(False)
		self.tb.addAction(navegador5)	

		return self.tb