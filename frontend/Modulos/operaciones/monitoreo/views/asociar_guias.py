from decimal import Decimal
from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_programacion import ApiProgramacion
from Modulos.operaciones.monitoreo.monitoreo_model import MonitoreoModel
from PyQt5 import uic
from PyQt5.QtCore import (Qt)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.contentablas.contenido_programacion_flete import ContenidoProgramacionFlete
from PyQt5.QtGui import QIcon, QKeyEvent
from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox, QTableWidget
from generales.funcionesFormato import formatoTabla
from generales.funcionesGenerales import conectar_mayusculas, manejar_tecla_enter, valida_campos_vacios, validatorNumero

if TYPE_CHECKING:   
    from Modulos.operaciones.monitoreo.main_monitoreo_viaje import MainMonitoreoViaje
    

qtCreatorFile = rtv("UI/operaciones/monitoreo/asociar_guia.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class AsociarGuiasView(QDialog, ui_form):

    def __init__(self, modelo, parent:'MainMonitoreoViaje'):
        super().__init__(parent)

        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Asociar guia a viaje")
        self.setWindowFlag(Qt.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowModality(Qt.WindowModal)

        self.modelo:MonitoreoModel = modelo
        self.tabla = ContenidoProgramacionFlete()

        self.listaw = [self.combo_tipo, self.serie, self.correlativa]
        self.api = ApiProgramacion
        
        self.eventos()

    # funciones generales .....................................
    # .........................................................
    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            manejar_tecla_enter(self, self.listaw, wfocus )

            if wfocus.objectName() == "correlativa":
                self.add_guia_to_tabla()

        else:
            super().keyPressEvent(event)


    def eventos(self):
        formatoTabla(self.get_tabla(), (110, 80, 100), self )

        self.bt_guardar.clicked.connect(self.guardar_guias)

        conectar_mayusculas(self.serie)
        validatorNumero(self.correlativa, "[1234567890]+")
        self.iconos()

        self.combo_tipo.addItem("Transportista", "31")
        self.combo_tipo.addItem("Remitente", "09")

    def iconos(self):
        self.bt_guardar.setIcon(QIcon(':/icons/guardar'))


    def get_tabla(self)-> QTableWidget:
        return self.tb_guias

    def get_fila(self):
        return self.get_tabla().currentRow()

    def mostrar_mensaje(self, mensaje):
        QMessageBox.information(self, 'Informe', mensaje)


    # --MOSTRAR INFORMACION  -------
    def cargar_guias(self, guias):
        self.lista_guias = list(guias)

        self.llenar_tabla_guias(self.lista_guias)

    def llenar_tabla_guias(self, data):
        if not data: return

        self.tabla.llenar_tabla_asociar_guias(self.get_tabla(), data, 0)


    # -- PROCESAR GUIAS ----------------
    # ----------------------------------
    def verificar_guia_existe_tabla(self, guia):
        return any(
            actual["tipo_guia"] == guia["tipo_guia"]
            and actual["serie"].strip().upper() == guia["serie"]
            and actual["correlativa"].strip() == guia["correlativa"]
            for actual in self.lista_guias
        )

    def add_guia_to_tabla(self):
        if valida_campos_vacios(self, self.frame_6):
            return

        guia = {
            "tipo_guia": self.combo_tipo.currentData(),
            "serie": self.serie.text().strip().upper(),
            "correlativa": self.correlativa.text().strip().zfill(8),
        }

        if self.verificar_guia_existe_tabla(guia):
            QMessageBox.warning(self, "Guías", "Esta guía ya está en la lista.")
            return

        self.llenar_tabla_guias([guia])
        self.lista_guias.insert(0, guia)

        self.serie.clear()
        self.correlativa.clear()
        self.serie.setFocus()

        self.get_tabla().setCurrentCell(0,0)
        self.bt_guardar.setEnabled(True)


    def guardar_guias(self):
        pendientes = [
            guia for guia in self.lista_guias
            if guia.get("id_guia") is None
        ]

        if not pendientes: return

        datos_json = {
            "usuario": 43665349,
            "guias": pendientes,
        }


        viaje = self.modelo.get_objeto_seleccionado()
        if not viaje: return

        self.parent_main.ejecutar_api_con_modal(
            funcion_api=self.api.asociar_guias_a_viaje,
            callback_exito=self._procesar_asociacion,
            mostrar_alerta_exito=False,
            data_json= datos_json,
            codigo_viaje=viaje.id_viaje
        )

    def _procesar_asociacion(self, data):
        texto_guias = "\n".join(
            f"{guia['serie']}-{guia['correlativa']}" 
            for guia in self.lista_guias
            if guia["tipo_guia"] == "31"
        )
        self.mostrar_mensaje('Guias agregadas correctamente')
        self.parent_main.agregar_texto_Celda(9, 'OK')
        self.parent_main.agregar_texto_Celda(10,  texto_guias)

        self.close()



