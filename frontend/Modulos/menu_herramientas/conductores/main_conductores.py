from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QKeyEvent
from PyQt5.QtWidgets import QApplication, QTableWidget

from Modulos.consumo_apis_servidor.controlador_base import ControladorBase
from Modulos.menu_herramientas.conductores.conductor_model import ConductorModel
from Modulos.menu_herramientas.conductores.conductores_controller import ConductorController
from Modulos.menu_herramientas.conductores.main_registro import MainRegistroView
from Modulos.Herramientas.menu_contextual.menu_contextual_update import MenuContextualTablas, runMenuContextual
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.contentablas.contenido_conductores import contenidoConductores
from generales.funcionesFormato import formatoTabla
from generales.funcionesGenerales import conectar_mayusculas
from generales.toolsutils.acceso_main_padre import AccesoMainPadre
from generales.toolsutils.spinner_api.dialogo_base import DialogoBase


qtCreatorFile = rtv("UI/conductores/conductores.ui")
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile)


class MainConductores(DialogoBase, ui_form, ControladorBase):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_controlador()
        self.parent_main = parent
        self.tabla = contenidoConductores()
        self.modelo = ConductorModel()
        self.controller = ConductorController(self.modelo, self)
        
        self.ventana_registro = None

        self.setupUi(self)
        self.setWindowTitle("Lista Conductores")
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        
        self.listaw = [self.search]

        self.eventos()

    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            if wfocus == self.search:
                self.controller.filtrar_conductores()
        
        elif event.key() == Qt.Key_F5:
            self.proceso_limpiar_filtro()

        else:
            super().keyPressEvent(event)


    def eventos(self):
        formatoTabla(self.get_tabla(), (90, 55, 220, 100, 80, 100, 82, 110), self)
      
        self.get_tabla().cellDoubleClicked.connect(self.editar_fila)
        self.bt_nuevo.clicked.connect(lambda: self.abrir_ventana_registro('NUEVO'))
        self.search.textChanged.connect(self.reinicia_tabla)
      
        conectar_mayusculas(self.search)
    
        AccesoMainPadre().asignar_modal_to_principal(self)
        
        self.iconos()
        self.controller.iniciar_logica()
        self.configurar_spinner(self.parent_main.label_spinner, self.parent_main.frame_spinner)
        runMenuContextual(self.get_tabla(), self.show_menu)

    def iconos(self):
        self.bt_nuevo.setIcon(QIcon(":/icons/agrega"))


    def get_tabla(self)->QTableWidget:
        return self.tbconductores

    def get_objeto_fila_actual(self, fila):
        item = self.get_tabla().item(fila, 0)
        return item.data(Qt.UserRole) if item else None

    def show_menu(self, posicion):
        fila = self.get_tabla().indexAt(posicion).row()
        
        item = self.get_objeto_fila_actual(fila) if fila >= 0 else None
        if not item: return
        self.modelo.set_objeto_seleccionado(item)

        menu = MenuContextualTablas(self)
        menu.createItemMenu(['', 'Opciones :'], '').menu_enabled(False)
        # menu.createItemMenu(['edita', 'Editar'], lambda: self.abrir_ventana_registro('EDICION'))
        menu.createItemMenu(['edita', 'Editar'], '')
        menu.createItemMenu(['elimina', 'Eliminar conductor'], self.controller.eliminar_registro)
        menu.view_menu(self.get_tabla(), posicion)

    def editar_fila(self, fila, columna):
        self.modelo.set_objeto_seleccionado(self.get_objeto_fila_actual(fila))
        self.abrir_ventana_registro('EDICION')


    def llenar_tabla(self):
        self.get_tabla().setRowCount(0)
        
        rst = self.modelo.get_lista_completa()

        self.tabla.tabla_conductores(self.get_tabla(), rst, 0)
        self.lb_total.setText(f"Cantidad de registros: {len(rst)}")
        
        if rst:
            self.get_tabla().setCurrentCell(0, 0)

    def proceso_limpiar_filtro(self):
        self.controller.cargar_datos_tabla()

    def reinicia_tabla(self):
        if not self.search.text().strip():
            self.proceso_limpiar_filtro()

    def abrir_ventana_registro(self, tipo='NUEVO'):
        if tipo == 'EDICION' and not self.modelo.get_objeto_seleccionado():
            return
      
        if self.ventana_registro and self.ventana_registro.isVisible():
            self.ventana_registro.raise_()
            self.ventana_registro.activateWindow()
            return
    
        self.ventana_registro = MainRegistroView(self.modelo, tipo, self)
        self.ventana_registro.show()
