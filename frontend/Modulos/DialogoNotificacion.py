from PyQt5.QtGui import (QIcon)
from PyQt5.QtWidgets import (QMessageBox,  QDialog)

class Dialogo(QDialog):
	def __init__(self):
		super().__init__()
		self.setWindowIcon(QIcon(":/icons/mensaje"))

