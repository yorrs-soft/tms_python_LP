
from datetime import datetime
from typing import TYPE_CHECKING

from Modulos.operaciones.monitoreo.monitoreo_model import MonitoreoModel
from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import (QApplication, QComboBox, QDateEdit, QDialog, QLineEdit)


from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.consumo_apis_servidor.api_tms.api_clientes import ApiClientes
from Modulos.consumo_apis_servidor.api_tms.api_programacion import ApiProgramacion
from Modulos.operaciones.programacion_fletes.models.programacion_flete_models import ProgramacionFleteModel
from generales.funcionesGenerales import alerta, clear_form_vacio, conectar_mayusculas, fecha_actual, formato_moneda, manejar_tecla_enter, sinalerta, valida_campos_vacios, valida_input_autocompletado, validatorNumero
from generales.toolsutils.fecha_utils import FechaUtils
from generales.toolsutils.placas_autocompletado import PlacasAutoCompletado

if TYPE_CHECKING:   
    from Modulos.operaciones.monitoreo.main_monitoreo_viaje import MainMonitoreoViaje
    

qtCreatorFile = rtv("UI/operaciones/monitoreo/cambiar_estado.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class AsignarRutaView(QDialog, ui_form):
    combo_estado: QComboBox
    
    def __init__(self, modelo, tipo, parent:'MainMonitoreoViaje'):
        super().__init__(parent)

        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Registro - edicion")

        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)
        
        self.setWindowModality(Qt.WindowModal)

        self.tipo = tipo
        self.modelo:MonitoreoModel = modelo

        self.api = ApiProgramacion
      
        self.eventos()
      
        # self.listaw = [self.fecha, self.ruc, self.razonsocial, self.tracto, self.acoplado,
        #     self.dni, self.origen, self.destino, self.detalle, self.importe, self.bt_guardar]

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
        self.id_estado = None
        self.llenar_combo()

        self.combo_estado.currentIndexChanged.connect(self.ver_valor_codigo)
        self.bt_guardar.clicked.connect(self.guardar_cambio_ruta)

        
    def llenar_combo(self):
        self.parent_main.ejecutar_api_con_modal(
            funcion_api= self.api.cargar_estados,
            callback_exito=self.procesar_lista_estados,
            mostrar_alerta_exito=False
        )

    def procesar_lista_estados(self, data):
        self.combo_estado.clear()

        for estado in data or []:
            self.combo_estado.addItem(estado["nombre"], estado["id_estados"])

        self.combo_estado.setCurrentIndex(-1)

    def ver_valor_codigo(self, indice):
        if indice == -1:
            self.id_estado = None
            self.valor_estado.clear()
            return

        self.id_estado = self.combo_estado.itemData(indice)


    def set_icono(self, icono):
        self.bt_guardar.setIcon(QIcon(f':/icons/{icono}'))



    # PROCESAR OPERACION ---------------------------
    def guardar_cambio_ruta(self):
        if valida_campos_vacios(self, self.frame_3): return
        
        item = self.modelo.get_objeto_seleccionado()
        if not item: return

        data_json = {
            "codigo_viaje": item.id_viaje,
            "estado_anterior": item.estado_flete,
            "estado": self.id_estado
        }
        self.parent_main.ejecutar_api_con_modal(
            funcion_api= self.api.guardar_cambio_estado,
            callback_exito=self.procesar_cambio_estado,
            datos_json = data_json
        )


    def procesar_cambio_estado(self, data):
        pass
