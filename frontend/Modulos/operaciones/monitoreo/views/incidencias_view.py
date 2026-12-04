
from datetime import datetime
from typing import TYPE_CHECKING

from Modulos.operaciones.monitoreo.monitoreo_model import MonitoreoModel
from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox)


from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.consumo_apis_servidor.api_tms.api_programacion import ApiProgramacion
from generales.funcionesGenerales import seleccion_proceso

if TYPE_CHECKING:   
    from Modulos.operaciones.monitoreo.main_monitoreo_viaje import MainMonitoreoViaje
    

qtCreatorFile = rtv("UI/operaciones/monitoreo/incidencias.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class IncidenciasView(QDialog, ui_form):
    signal_guardar_incidencias = pyqtSignal(dict)
    
    def __init__(self, modelo, tipo, parent:'MainMonitoreoViaje'):
        super().__init__(parent)

        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Registro - Incidencias")

        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)
        
        self.setWindowModality(Qt.WindowModal)

        self.tipo = tipo
        self.modelo:MonitoreoModel = modelo
        self.api = ApiProgramacion
      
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
        self.bt_guardar.clicked.connect(self.procesar_guardado) 
        self.iconos()

    def iconos(self):
        self.bt_guardar.setIcon(QIcon(':/icons/guardar')) 
      

    def procesar_guardado(self):
        if seleccion_proceso(self, 'Agregar', '¿ Desea agregar esta incidencia al viaje seleccionado ?'):
            texto = self.incidencia.toPlainText()
            if texto.strip() == "":
                QMessageBox.warning(self, 'Incidencia', 'No se ha agregado ninguna incidencia')
                return

            data = {
                "mensaje": texto
            }
            
            self.signal_guardar_incidencias.emit(data)