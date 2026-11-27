from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QMenu, QActionGroup, QAction)


class MenuContextualTablas():
	def __init__(self, parent=None):
		# super().__init__(parent)
		self.view = parent
		self._menu = QMenu()
		self.initUI()

		# 3.9
	def initUI(self):
		# border-color: #a0c4e4;
		# background-color: #FFFFFF;
		
		style_sheet = """
			QMenu {
				border: 1px solid #E0E0E0;
				color: #2C3E50;
				font-family: Calibri; 
				font-size: 11px;
				padding: 8px 6px;
			}
			QMenu::item {
				padding: 6px 20px 6px 10px; /* Espaciado para texto e iconos */
				border: 1px solid transparent;
			}


			/* --- 1. ITEM HABILITADO (NORMAL) --- */
            QMenu::item:enabled {
                color: #2C3E50; 
            }

            /* --- 2. ITEM HABILITADO + MOUSE ENCIMA (HOVER) --- */
            QMenu::item:selected:enabled {
				background-color: rgba(161, 190, 232, 0.40); 
				color: #2C3E50;
				border-radius: 1px;
            }

            /* --- 3. ITEM DESHABILITADO (DISABLED) --- */
            QMenu::item:disabled {
                color: #A9B2B7; 
                background-color: transparent;
            }

            /* Evitar que el deshabilitado se ilumine si pasas el mouse por error */
            QMenu::item:selected:disabled {
                background-color: transparent; 
                border: 1px solid transparent;
            }

			QMenu::icon {
				padding-left: 10px;
			}

			QMenu::separator {
				height: 1px;
				background: #cccccc;
				margin-left: 5px;
				margin-right: 5px;
				margin-top: 6px;
				margin-bottom: 6px;
			}
		"""
		
		# Aplicamos el estilo
		self._menu.setStyleSheet(style_sheet)
		# self._menu.setStyleSheet("color:#2C3E50; font-family: Calibri; font-size:11px")

	def crea_item_menu(self):
		return QActionGroup(self.view)

	def createItemMenu(self, param, objeto=None, fila=None):
		menu = QAction(QIcon(":/icons/"+ param[0]), param[1], self._menu)
		try:
			if fila is not None:
				menu.triggered.connect(lambda checked, f=fila: objeto(f))
			else:
				menu.triggered.connect(objeto)
		except:
			pass
			
		self._menu.addAction(menu)
		self.name_items = param[1]
		return self

	def add_separator(self):
		self._menu.addSeparator()
		return self

	def menu_visible(self, boleano):
		for action in self._menu.actions():
			if action.text() ==  self.name_items:
				action.setVisible(boleano)
	
	def menu_enabled(self, boleano):
		for action in self._menu.actions():
			if action.text() ==  self.name_items:
				action.setEnabled(boleano)		

	def view_menu(self, ntabla, posicion):
		self._menu.exec_(ntabla.viewport().mapToGlobal(posicion))

	def get_menu_button(self):
		return self._menu


class runMenuContextual():
	def __init__(self, ntabla, objeto):
		ntabla.setContextMenuPolicy(Qt.CustomContextMenu)
		ntabla.customContextMenuRequested.connect(objeto)
