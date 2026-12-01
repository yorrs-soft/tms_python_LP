
from typing import TYPE_CHECKING

from Modulos.facturacion.facturas.facturas_model import FacturasModel

from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import (QApplication, QDialog)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv


if TYPE_CHECKING:   
    from Modulos.facturacion.facturas.views.facturas_view import FacturasVIew
    

qtCreatorFile = rtv("UI/facturacion/ventas/nueva_ft.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class RegistroView(QDialog, ui_form):
    def __init__(self, modelo, parent:'FacturasVIew'):
        super().__init__(parent)
       
        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Registro Factura")
        self.setWindowFlag(Qt.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)

        self.setWindowModality(Qt.WindowModal)

        self.modelo = FacturasModel()
        

    
    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            pass

        else:
            super().keyPressEvent(event)
    
    # def inicio_app(self):
    #     self.setObjectName("FacturasVIew")
    #     self.eventos()
