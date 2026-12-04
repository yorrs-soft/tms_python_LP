from PyQt5 import uic
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QCloseEvent, QIcon, QKeyEvent
from PyQt5.QtWidgets import QApplication, QDialog

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.consumo_apis_servidor.api_tms.api_conductores import ApiConductores
from generales.funcionesGenerales import (conectar_mayusculas, fecha_actual, manejar_tecla_enter, search_index_combo, valida_campos_vacios)


qtCreatorFile = rtv("UI/conductores/registro.ui")
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile)


class MainRegistroView(QDialog, ui_form):
    def __init__(self, modelo, tipo, parent):
        super().__init__(parent)
        self.parent_main = parent
        self.modelo = modelo
        self.tipo = tipo
        self.api = ApiConductores
        self.dni_original = None
        self.guardando = False

        self.setupUi(self)
        self.setWindowModality(Qt.WindowModal)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowTitle("Nuevo Conductor" if tipo == 'NUEVO' else "Editar Conductor")

        self.listaw = [self.dni_conductor, self.nombres, self.apellidos, self.licencia, 
            self.categoria_licencia, self.vcto_licencia]

        self.eventos()

    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            manejar_tecla_enter(self, self.listaw, wfocus)
        else:
            super().keyPressEvent(event)
    

    def eventos(self):
        self.bt_guardar.clicked.connect(self.guardar_operacion)
        self.bt_cancelar.clicked.connect(self.reject)

        campos_mayusculas = [self.nombres,self.apellidos, self.licencia, self.categoria_licencia]
        for campo in campos_mayusculas:
            conectar_mayusculas(campo)

        fecha_actual(self.vcto_licencia)
        self.set_iconos('GUARDAR')

        if self.tipo == 'EDICION':
            item = self.modelo.get_objeto_seleccionado()
            self.dni_original = item.dni_conductor
            self.dni_conductor.setReadOnly(True)

            self.bt_guardar.setText(" Actualizar Conductor")
            self.set_iconos('guardaredit')
            self.cargar_informacion(item)


    def set_iconos(self, icono):
        self.bt_guardar.setIcon(QIcon(f":/icons/{icono}"))


    def guardar_operacion(self):
        if self.guardando:  return
        if valida_campos_vacios(self, self.frame_3): return

        payload = {
            "tipo_documento": self.tipo_documento.text().strip(),
            "nombres": self.nombres.text().strip(),
            "apellidos": self.apellidos.text().strip(),
            "licencia": self.licencia.text().strip(),
            "categoria_licencia": self.categoria_licencia.text().strip(),
            "vcto_licencia": self.vcto_licencia.date().toString("yyyy-MM-dd"),
            "estado_disponibilidad": self.estado_disponibilidad.currentText(),
        }

        self.set_guardando(True)

        if self.tipo == 'NUEVO':
            payload['dni_conductor'] = self.dni_conductor.text().strip()
            self.parent_main.ejecutar_api_con_modal(
                funcion_api=self.api.crear_conductor,
                callback_exito=self.procesar_respuesta,
                callback_error=self.procesar_error,
                datos_json=payload
            )
        else:
            self.parent_main.ejecutar_api_con_modal(
                funcion_api=self.api.editar_conductor,
                callback_exito=self.procesar_respuesta,
                callback_error=self.procesar_error,
                dni=self.dni_original,
                datos_json=payload
            )

    def set_guardando(self, guardando):
        self.guardando = guardando
        self.frame_datos.setEnabled(not guardando)
        self.bt_guardar.setEnabled(not guardando)
        self.bt_cancelar.setEnabled(not guardando)
     
    def procesar_respuesta(self, datos):
        self.set_guardando(False)
        self.accept()
        self.parent_main.proceso_limpiar_filtro()

    def procesar_error(self, mensaje):
        self.set_guardando(False)

    def reject(self):
        if not self.guardando:
            super().reject()


    # EDICION REGISTRO ----------------------
    # ---------------------------------------
    def cargar_informacion(self, item):
        self.dni_conductor.setText(item.dni_conductor)
        self.tipo_documento.setText(item.tipo_documento)
        self.nombres.setText(item.nombres)
        self.apellidos.setText(item.apellidos)
        self.licencia.setText(item.licencia)
        self.categoria_licencia.setText(item.categoria_licencia)
        self.vcto_licencia.setDate(QDate.fromString(item.vcto_licencia, "yyyy-MM-dd")) 

        search_index_combo(self, self.estado_disponibilidad, item.estado_disponibilidad)
        

    def closeEvent(self, a0:QCloseEvent):
        if self.guardando:
            a0.ignore()
        else:
            super().closeEvent(a0)
