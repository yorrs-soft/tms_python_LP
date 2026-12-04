
from typing import TYPE_CHECKING

from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QMessageBox, QTableWidget)

from Modulos.consumo_apis_servidor.controlador_base import ControladorBase
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.contentablas.contenido_programacion_flete import ContenidoProgramacionFlete
from Modulos.operaciones.programacion_fletes.controller.programacion_flete_controller import ProgramacionFleteController
from Modulos.operaciones.programacion_fletes.delegate_programacion import DelegateProgramacionFletes
from Modulos.operaciones.programacion_fletes.models.programacion_flete_models import ProgramacionFleteModel
from Modulos.Herramientas.menu_contextual.menu_contextual_update import MenuContextualTablas, runMenuContextual

from Modulos.operaciones.programacion_fletes.views.registro_viaje_view import RegistroViajeView
from generales.funcionesFormato import formatoTabla
from generales.funcionesGenerales import manejar_tecla_escape, ordenar_columna_tabla
from generales.toolsutils.spinner_api.dialogo_base import DialogoBase

if TYPE_CHECKING:   
    from main_desktop import Principal

qtCreatorFile = rtv("UI/programacion_flota.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class MainProgramacionFlete(DialogoBase, ui_form, ControladorBase):
    filtro_signal = pyqtSignal()
    signal_detalles = pyqtSignal()
    signal_historial = pyqtSignal()

    def __init__(self, parent:'Principal'):
        super().__init__(parent)
        self.setup_controlador()

        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Gestion de Flota")
        self.setWindowFlag(Qt.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)

        self.modelo = ProgramacionFleteModel()
        self.controller = ProgramacionFleteController( self.modelo, self)
        self.tabla = ContenidoProgramacionFlete()

        self.modelo.set_usuario_connect(self.parent_main.id_usuario)


    # funciones generales .....................................
    # .........................................................
    def resizeEvent(self, event):  # type: ignore
        self.parent_main.resetear_ancho_tabla_modulo()

    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            pass

        elif event.key() == Qt.Key_F5:
            self.proceso_limpiar_filtro()

        elif event.key() == Qt.Key_Escape:
            manejar_tecla_escape(self, self.parent_main)
        else:
            super().keyPressEvent(event)
    
    def inicio_app(self):
        self.setObjectName("MainProgramacionFlete")
        self.eventos()

        # -- Reglas del negocio ...
        self.controller.iniciar_logica()

    def eventos(self):
        formatoTabla(self.get_tabla(), (60, 80, 190, 110, 180, 150, 150, 85, 100, 50), self)

        self.get_tabla().setItemDelegate(DelegateProgramacionFletes())
        self.get_tabla().horizontalHeader().sectionClicked.connect(lambda x: ordenar_columna_tabla(self.get_tabla(), x))

        self.bt_nuevo.clicked.connect(lambda : self.abrir_nuevo_registro('NUEVO'))

        self.iconos()
        self.configurar_spinner(self.label_spinner, self.frame_spinner)
        self.inicia_menu()

    def iconos(self):
        self.bt_nuevo.setIcon(QIcon(':/icons/addguias'))
        self.bt_importar_excel.setIcon(QIcon(':/icons/excel'))
        self.bt_previus.setIcon(QIcon(':/icons/izquierda'))
        self.bt_next.setIcon(QIcon(':/icons/derecha'))


    # .....................................
    def inicia_menu(self):
        runMenuContextual(self.get_tabla(), self.show_menu)

    def show_menu(self, posicion):
        if self.get_fila() == -1:
            return
        
        item = self.get_objeto_fila_actual(self.get_fila())
        self.modelo.set_objeto_seleccionado(item)

        select = self.modelo.get_objeto_seleccionado()
        if not select : return

        has_eliminar = select.estado_flete == "PROGRAMADO" 

        menu = MenuContextualTablas(self)
        menu.createItemMenu(['edita', 'Editar'], ).menu_enabled(False)
        menu.createItemMenu(['elimina', 'Eliminar viaje Programado'], self.controller.eliminar_viaje).menu_enabled(has_eliminar)
        menu.add_separator()
        # menu.createItemMenu(['mas_detalle', ''], '')
        menu.createItemMenu(['mas_detalle', 'Ver detalle lateral'], '')

        menu.view_menu(self.get_tabla(), posicion)


    # -- getters y setters ---
    def get_tabla(self)-> QTableWidget:
        return self.tabla_programacion

    def get_fila(self):
        return self.get_tabla().currentRow()

    def get_objeto_fila_actual(self, row):
        item = self.get_tabla().item(row, 0)
        if item is None: return None

        objeto_modelo = item.data(Qt.UserRole)
        return objeto_modelo

    def mostrar_mensaje(self, mensaje):
        QMessageBox.information(self, 'Informe', mensaje)


    # -- MOSTRAR INFORMACION --------------------
    # -------------------------------------------
    def llenar_tabla(self):
        data = self.modelo.get_lista_completa()
        self.get_tabla().setRowCount(0)
        if not data: return

        self.tabla.tabla_lista_programacion(self.get_tabla(), data, 0 )
        self.get_tabla().setCurrentCell(0, 0)

    # -- VENTANAS MODALES -------------
    def abrir_nuevo_registro(self, tipo):
        self.vista_nueva = RegistroViajeView(self.modelo, tipo, self)
        self.vista_nueva.show()


    def proceso_limpiar_filtro(self):
        # -- recargamos tabla ---
        self.controller.cargar_datos_tabla()

