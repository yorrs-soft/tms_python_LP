from datetime import date
from typing import TYPE_CHECKING

from Modulos.menu_herramientas.unidades.unidades_dto import UnidadesDTO
from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)

from PyQt5.QtWidgets import QApplication, QDialog
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from generales.funcionesGenerales import conectar_mayusculas, fecha_actual, manejar_tecla_enter, valida_campos_vacios, validatorNumero

if TYPE_CHECKING:
    from Modulos.menu_herramientas.unidades.main_unidades_view import MainUnidadesView


qtCreatorFile = rtv("UI/unidades/registro_unidad.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class RegistroUnidadesView(QDialog, ui_form):
    signal_guardado = pyqtSignal(dict)

    def __init__(self, tipo, parent:"MainUnidadesView"):  
        super().__init__(parent)
        
        self.parent_main = parent
      
        self.setupUi(self) 
        titulo = "Nuevo Registro" if tipo == 'NUEVO' else "Editar Registro"
        self.setWindowTitle(titulo)
        
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)
        self.setWindowModality(Qt.WindowModal)
        
        self.tipo = tipo

        self.listaw = [self.placa, self.combo_tipo, self.capacidad, self.config_vehicular, self.certificado,
            self.fecha_soat, self.fecha_revision]

        self.eventos()

   
    # Funciones Generales ----------------------
    def keyPressEvent(self, a0:QKeyEvent ):
        wfocus = QApplication.focusWidget()
        event = a0

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            manejar_tecla_enter(self, self.listaw, wfocus)

            # if wfocus.objectName() == 'search':
            #     self.controller.filtrar_clientes()

        else:
            super().keyPressEvent(event)


    def eventos(self):
        fecha_actual(self.fecha_soat)
        fecha_actual(self.fecha_revision)
        
        validatorNumero(self.placa, "[A-Za-z0-9]+")
        validatorNumero(self.capacidad, "[0-9]+")

        conectar_mayusculas(self.placa)
        conectar_mayusculas(self.certificado)

        self.bt_guardar.clicked.connect(self.guardar_operacion)

        self.iconos()

    def iconos(self):
        self.bt_guardar.setIcon(QIcon(":/icons/guardar"))
        

    def guardar_operacion(self):
        if valida_campos_vacios(self, self.frame_5): return

        data = {
            "placa": self.placa.text(),
            "tipo": self.combo_tipo.currentText(),
            "capacidad_carga": self.capacidad.text(),
            "configuracion_vehicular": self.config_vehicular.text(),
            "certificado_vehicular": self.certificado.text(),
            "fecha_soat": self.fecha_soat.date().toPyDate().isoformat(),
            "fecha_revision_tecnica": self.fecha_revision.date().toPyDate().isoformat(),
        }

        self.signal_guardado.emit(data)


    def repintar_fila_seleccionada(self, data):
        data = data['data']
        print(data)
        tabla = self.parent_main.get_tabla()
        fila = self.parent_main.getFila()

        if fila == -1: return

        # -- actualizamos dto ---
        item_principal = tabla.item(fila, 0)
        if item_principal is None: return
        self.actualizar_dto(data, item_principal)

        fecha_soat = data.get('fecha_soat', '')
        fecha_revision = data.get('fecha_revision_tecnica', '')
        print(fecha_soat)
        print(fecha_revision)

        try:
            tabla.item(fila, 0).setText(str(data.get('placa', '')))
            tabla.item(fila, 1).setText(str(data.get('tipo', '')))
            tabla.item(fila, 2).setText(str(data.get('capacidad_carga', '')))
            tabla.item(fila, 3).setText(str(data.get('configuracion_vehicular', '')))
            tabla.item(fila, 4).setText(str(data.get('certificado_vehicular', '')))
            tabla.item(fila, 5).setText(str(data.get('fecha_soat', '')))
            tabla.item(fila, 6).setText(str(data.get('fecha_revision_tecnica', '')))
            tabla.item(fila, 7).setText(str(data.get('estado_soat', '')))
            tabla.item(fila, 8).setText(str(data.get('estado_revision_tecnica', '')))

        except AttributeError:
            print("Error: No se pudo actualizar la fila. Quizás los índices son diferentes.")


    def actualizar_dto(self, data, item):
        nuevo_dto = UnidadesDTO(
            placa=data.get('placa'),
            tipo=data.get('tipo'),
            capacidad_carga=data.get('capacidad_carga'),
            configuracion_vehicular=data.get('configuracion_vehicular'),
            certificado_vehicular=data.get('certificado_vehicular'),
            fecha_soat=data.get('fecha_soat'),
            fecha_revision_tecnica=data.get('fecha_revision_tecnica'),
            estado_soat= data['estado_soat'],
            estado_revision_tecnica=data['estado_revision_tecnica'],
        )
        item.setData(Qt.UserRole, nuevo_dto) 