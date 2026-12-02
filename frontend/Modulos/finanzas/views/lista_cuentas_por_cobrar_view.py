
from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_finanzas import ApiFinanzas
from Modulos.contentablas.contenido_facturas import ContenidoFacturacion
from Modulos.finanzas.finanzas_model import FinanzasModel

from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox, QTableWidget)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

from generales.funcionesFormato import formatoTabla

if TYPE_CHECKING:   
    from Modulos.finanzas.views.registro_movimientos import RegistroMovimientosView
    

qtCreatorFile = rtv("UI/finanzas/cuentas_por_cobrar/lista_cuentas_cobrar.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class ListaCuentasPorCobrarView(QDialog, ui_form):
    def __init__(self, modelo, parent:'RegistroMovimientosView'):
        super().__init__(parent)
     
        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Lista de facturas pendientes de cobro")
        self.setWindowFlag(Qt.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)

        self.modelo:FinanzasModel = modelo
        self.tabla = ContenidoFacturacion()

        self.api_finanzas = ApiFinanzas()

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
        formatoTabla(self.get_tabla(), (100, 55, 90, 50, 70, 80, 90), self)
        self.cargar_lista_facturas_pendientes()

        self.iconos()

    def iconos(self):
        pass
        # self.bt_lista.setIcon(QIcon(':/icons/lista'))
        

    # -- getters y setters ---
    def get_tabla(self)-> QTableWidget:
        return self.tb_facturas_pdtes

    def get_fila(self):
        return self.get_tabla().currentRow()

    def get_objeto_fila_actual(self, row):
        item = self.get_tabla().item(row, 0)
        if item is None: return None

        objeto_modelo = item.data(Qt.UserRole)
        return objeto_modelo

    def mostrar_mensaje(self, mensaje):
        QMessageBox.information(self, 'Informe', mensaje)


    # -- MOSTRAR INFORMACION ------------
    def cargar_lista_facturas_pendientes(self):
        self.parent_main.ejecutar_api_con_modal(
            funcion_api=self.api_finanzas.listar_facturas_pendientes,
            callback_exito=self.procesar_lista_pendientes,
            mostrar_alerta_exito=False,
            ruc= self.modelo.get_ruc()
        )   

    def procesar_lista_pendientes(self, data):
        print(data)