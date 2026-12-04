
from datetime import datetime
from typing import TYPE_CHECKING

from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import (QApplication, QDateEdit, QDialog, QLineEdit)


from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.consumo_apis_servidor.api_tms.api_programacion import ApiProgramacion
from Modulos.operaciones.programacion_fletes.models.programacion_flete_models import ProgramacionFleteModel

if TYPE_CHECKING:   
    from Modulos.operaciones.programacion_fletes.views.main_programacion_flete import MainProgramacionFlete
    

qtCreatorFile = rtv("UI/operaciones/programacion/detalle_viajes.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class DetalleViajesProgramadosView(QDialog, ui_form):
  
    def __init__(self, modelo, parent:'MainProgramacionFlete'):
        super().__init__(parent)

        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Detalle viajes programados")
        self.setWindowFlag(Qt.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)

      
        self.eventos()
      
       
    # funciones generales .....................................
    # .........................................................

    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            pass
        
        else:
            super().keyPressEvent(event)
    

    def eventos(self):
        pass

    def set_icono(self, icono):
        self.bt_guardar.setIcon(QIcon(f':/icons/{icono}'))

