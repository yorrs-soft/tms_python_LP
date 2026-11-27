from PyQt5 import  QtWidgets, uic
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QColor, QPainter
from PyQt5.QtWidgets import ( QDialog, QComboBox, QLineEdit, QCompleter,
	QStyledItemDelegate)

from generales.funcionesFormato import colores

class DelegateUsuariosWeb(QStyledItemDelegate):
	def paint(self, painter, option, index):
		self.set_cell_colors(painter, option)

		if index.column() == 3:
			if index.data().strip() == 'OK': 
				icono = ":/icons/check_svg"
			else:
				icono = ":/icons/check_pendiente"
			self.paint_check_icon(painter, index, option.rect, icono)
		else:
			super().paint(painter, option, index)

	def set_cell_colors(self, painter, option):
		colores(self)
		painter.fillRect(option.rect, QColor(self.color_celdas_tb))

	def paint_check_icon(self, painter, index, rect, icon_path):
		painter.save()
		icon = QIcon(icon_path)
		pixmap = icon.pixmap(16, 16)
		painter.setRenderHint(QPainter.SmoothPixmapTransform)
		painter.drawPixmap(rect.center() - pixmap.rect().center(), pixmap)
		painter.restore()
		
	def paint_content(self, painter, rect, text):
		painter.setPen(QColor('#2C3E50'))  
		painter.drawText(rect, Qt.AlignCenter, text)