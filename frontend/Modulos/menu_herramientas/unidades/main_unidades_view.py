from typing import TYPE_CHECKING

from Modulos.contentablas.contenido_unidades import contenidoUnidades
from Modulos.menu_herramientas.unidades.delegate_unidades import DelegateUnidades
from Modulos.menu_herramientas.unidades.registro_view import RegistroUnidadesView
from Modulos.menu_herramientas.unidades.unidades_controller import UnidadesController
from Modulos.menu_herramientas.unidades.unidades_model import UnidadesModel
from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import (QApplication, QMessageBox,  QTableWidget )

from Modulos.consumo_apis_servidor.controlador_base import ControladorBase
from Modulos.menu_herramientas.clientes_proveedores.main_registro import MainRegistroView
from generales.funcionesFormato import formatoTabla
from generales.funcionesGenerales import conectar_mayusculas, manejar_tecla_enter, ordenar_columna_tabla
from Modulos.Herramientas.menu_contextual.menu_contextual_update import MenuContextualTablas, runMenuContextual
from Modulos.contentablas.contenido_clientes import contenidoClientes
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from generales.toolsutils.acceso_main_padre import AccesoMainPadre
from generales.toolsutils.spinner_api.dialogo_base import DialogoBase

if TYPE_CHECKING:
    from main_desktop import Principal


qtCreatorFile = rtv("UI/unidades/main_unidades.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class MainUnidadesView(DialogoBase, ui_form, ControladorBase):
    def __init__(self, parent:"Principal"):  
        super().__init__(parent)
        self.setup_controlador()

        self.parent_main = parent
        self.tabla = contenidoUnidades()
        self.modelo = UnidadesModel()
        self.controller = UnidadesController(self.modelo, self)

        self.setupUi(self) 
        self.setWindowTitle("Lista Unidades General")
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)
        
        self.listaw = [self.search]
        self.eventos()

   
    # Funciones Generales ..............................................
    def eventos(self):
        formatoTabla(self.get_tabla() , (90, 90, 90, 70, 120, 80, 55, 100, 55), self)

        self.get_tabla().horizontalHeader().sectionClicked.connect(lambda x: ordenar_columna_tabla(self.get_tabla(), x))
        self.get_tabla().setItemDelegate(DelegateUnidades())
        self.search.textChanged.connect(self.reinicia_tabla)

        self.iconos()
        self.inicia_menu()

        AccesoMainPadre().asignar_modal_to_principal(self)
        self.configurar_spinner(self.parent_main.label_spinner, self.parent_main.frame_spinner)
        self.controller.iniciar_logica()

    def iconos(self):
        self.bt_nuevo.setIcon(QIcon(":/icons/agrega"))
    
    
    def keyPressEvent(self, a0:QKeyEvent ):
        wfocus = QApplication.focusWidget()
        event = a0

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            manejar_tecla_enter(self, self.listaw, wfocus)

            if wfocus.objectName() == 'search':
                self.controller.filtrar_unidad()

        elif event.key() == Qt.Key_F5:
            self.controller.cargar_datos_tabla()

        else:
            super().keyPressEvent(event)


    # getters y setters ----------------
    def get_tabla(self)-> QTableWidget:
        return self.tb_unidades

    def getFila(self):
        return self.get_tabla().currentRow()

    def get_objeto_fila_actual(self, row):
        item = self.get_tabla().item(row, 0)
        if item is None: return None

        objeto_modelo = item.data(Qt.UserRole)
        return objeto_modelo

    def mostrar_mensaje(self, mensaje):
        QMessageBox.information(self, 'Informe', mensaje)

    def mostrar_advertencia(self, mensaje):
        QMessageBox.information(self, 'Informe', mensaje)

    # .....................................
    def inicia_menu(self):
        runMenuContextual(self.get_tabla(), self.show_menu)

    def show_menu(self, posicion):
        if self.getFila() == -1:
            return
        
        item = self.get_objeto_fila_actual(self.getFila())
        self.modelo.set_objeto_seleccionado(item)

        menu = MenuContextualTablas(self)
        menu.createItemMenu(['', 'Opciones :'], '').menu_enabled(False)
        menu.createItemMenu(['edita', 'Editar'], lambda : self.abrir_ventana_registro('EDICION'))
        menu.createItemMenu(['elimina', 'Eliminar unidad'], self.controller.eliminar_registro)
        menu.view_menu(self.get_tabla(), posicion)

  
    # contenido de tabla -...........................................
    # ...............................................................
    def llenar_tabla(self):
        rst = self.modelo.get_lista_completa()
        self.get_tabla().setRowCount(0)
        
        if not rst:  return

        self.tabla.tabla_unidades(self.get_tabla(), rst, 0)
        self.get_tabla().setCurrentCell(0, 0)
        

    def proceso_limpiar_filtro(self):
        self.controller.cargar_datos_tabla()

    def reinicia_tabla(self):
        texto = self.search.text().strip()
        if texto == "": 
            self.proceso_limpiar_filtro()
        

    # -- Ventanas varias ---------
    def abrir_ventana_registro(self, tipo='NUEVO'):
        try:
            self.ventana_registro.close()
        except:
            pass

        self.ventana_registro = RegistroUnidadesView("EDICION", self)
        self.ventana_registro.show()