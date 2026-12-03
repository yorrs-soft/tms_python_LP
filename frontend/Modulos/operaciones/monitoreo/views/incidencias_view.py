
from datetime import datetime
from typing import TYPE_CHECKING

from Modulos.operaciones.monitoreo.monitoreo_model import MonitoreoModel
from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QComboBox, QDialog, QMessageBox, QTextEdit)


from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.consumo_apis_servidor.api_tms.api_programacion import ApiProgramacion
from generales.funcionesGenerales import conectar_mayusculas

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
    
        
    def llenar_combo(self):
        self.parent_main.ejecutar_api_con_modal(
            funcion_api= self.api.cargar_estados,
            callback_exito=self.procesar_lista_estados,
            mostrar_alerta_exito=False
        )


    def procesar_guardado(self):
        texto = self.incidencia.toPlainText()
        if texto.strip() == "":
            QMessageBox.warning(self, 'Incidencia', 'No se ha agregado ninguna incidencia')
            return

        data = {
            "mensaje": texto
        }
        self.signal_guardar_incidencias.emit(data)