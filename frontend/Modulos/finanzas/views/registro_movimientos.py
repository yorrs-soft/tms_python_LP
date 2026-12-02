
from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.controlador_base import ControladorBase
from Modulos.contentablas.contenido_facturas import ContenidoFacturacion
from Modulos.finanzas.finanzas_model import FinanzasModel

from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox, QTableWidget)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

from generales.funcionesFormato import formatoTabla
from generales.funcionesGenerales import fecha_actual, validatorNumero
from generales.toolsutils.spinner_api.dialogo_base import DialogoBase

if TYPE_CHECKING:   
    from Modulos.finanzas.views.finanzas_view import FinanzasView
    

qtCreatorFile = rtv("UI/finanzas/cuentas_por_cobrar/main_movimientos.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class RegistroMovimientosView(DialogoBase, ui_form, ControladorBase):
    signal_ruc = pyqtSignal()

    def __init__(self, modelo, parent:'FinanzasView'):
        super().__init__(parent)
        self.setup_controlador()
        
     
        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Registro de Movimientos")
        self.setWindowFlag(Qt.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)

        self.modelo:FinanzasModel = modelo
        self.tabla = ContenidoFacturacion()
        
        self.eventos()

    # funciones generales .....................................
    # .........................................................
    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            if wfocus == self.ruc:
                self.signal_ruc.emit()

        else:
            super().keyPressEvent(event)

    def eventos(self):
        formatoTabla(self.get_tabla(), (100, 80, 80, 180, 90, 90, 90, 55, 65), self)

        validatorNumero(self.ruc, "[1234567890]+")
        fecha_actual(self.fecha)

        self.iconos()
        self.configurar_spinner(self.label_spinner, self.frame_spinner)

    def iconos(self):
        self.bt_lista.setIcon(QIcon(':/icons/lista'))
        

    # -- getters y setters ---
    def get_tabla(self)-> QTableWidget:
        return self.tb_movimientos

    def get_fila(self):
        return self.get_tabla().currentRow()

    def get_objeto_fila_actual(self, row):
        item = self.get_tabla().item(row, 0)
        if item is None: return None

        objeto_modelo = item.data(Qt.UserRole)
        return objeto_modelo

    def mostrar_mensaje(self, mensaje):
        QMessageBox.information(self, 'Informe', mensaje)





    # # -- MOSTRAR INFORMACION --------------------
    # # -------------------------------------------
    # def llenar_tabla(self):
    #     data = self.modelo.get_lista_completa()
    #     self.get_tabla().setRowCount(0)

    #     if not data: return

    #     self.tabla.tabla_finanzas_cuentas_por_cobrar(self.get_tabla(), data, 0 )
    #     self.get_tabla().setCurrentCell(0, 0)
