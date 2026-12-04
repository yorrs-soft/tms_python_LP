
from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_finanzas import ApiFinanzas
from Modulos.consumo_apis_servidor.controlador_base import ControladorBase
from Modulos.contentablas.contenido_facturas import ContenidoFacturacion
from Modulos.finanzas.delegate_finanzas import DelegateFinanzasEstilos
from Modulos.finanzas.finanzas_model import FinanzasModel

from PyQt5 import uic
from PyQt5.QtGui import (QCloseEvent, QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QCheckBox, QDialog, QMessageBox, QTableWidget)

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

    check_banco :QCheckBox
    check_efectivo :QCheckBox

    def __init__(self, modelo, parent:'FinanzasView'):
        super().__init__(parent)
        self.setup_controlador()
     
        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Registro de Movimientos")
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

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
        formatoTabla(self.get_tabla(), (100, 80, 80, 80, 180, 90), self)

        self.check_banco.stateChanged.connect(self.activar_numero_operacion)

        validatorNumero(self.ruc, "[1234567890]+")
        fecha_actual(self.fecha)

        self.iconos()
        self.configurar_spinner(self.label_spinner, self.frame_spinner)

    def iconos(self):
        self.bt_lista.setIcon(QIcon(':/icons/lista'))
        self.bt_guardar.setIcon(QIcon(':/icons/guardar'))

        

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

    def mostrar_advertencia(self, mensaje):
        QMessageBox.warning(self, "Advertencia", mensaje)


    def get_data_formulario(self):
        medio_pago = "BANCO" if self.check_banco.isChecked() else "EFECTIVO"
        id_banco = self.combo_banco.currentData() if medio_pago == 'BANCO' else None

        return {
            "ruc": self.ruc.text().strip(),
            "fecha_operacion": self.fecha.date().toPyDate().isoformat(),
            "moneda": "SOL",
            "medio_pago": medio_pago,
            "id_banco": id_banco,
            "numero_operacion": self.operacion.text().strip(),
            "monto_recibido": self.importe_cobrado.text().strip(),
        }


    # -- FUNCIONES GENERALES ----------------------
    def activar_numero_operacion(self, event):
        self.operacion.setReadOnly(True)
        if event == 2:
            self.operacion.setReadOnly(False)
            self.operacion.clear()


    # # -- MOSTRAR INFORMACION --------------------
    # # -------------------------------------------
    def llenar_tabla(self, data):
        self.get_tabla().setRowCount(0)
        if not data: return

        self.tabla.tabla_registro_movimientos(self.get_tabla(), data, 0)

    def cargar_bancos(self):
        self.ejecutar_api_con_modal(
            funcion_api=ApiFinanzas().listar_bancos,
            callback_exito=self.procesar_bancos,
            mostrar_alerta_exito=False,
        )

    def procesar_bancos(self, data):
        self.combo_banco.clear()

        for banco in data or []:
            self.combo_banco.addItem(banco["nombre"], banco["id_banco"])

        self.combo_banco.setCurrentIndex(-1)


    def closeEvent(self, a0:QCloseEvent):
        self.modelo.limpiar_listas()
        super().closeEvent(a0)


