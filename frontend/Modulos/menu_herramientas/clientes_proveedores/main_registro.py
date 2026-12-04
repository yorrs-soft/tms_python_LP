
from typing import TYPE_CHECKING

from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import (QApplication, QDialog, QLineEdit, QToolButton)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.consumo_apis_servidor.api_tms.api_clientes import ApiClientes
from Modulos.menu_herramientas.clientes_proveedores.cliente_model import ClienteModel
from Modulos.menu_herramientas.clientes_proveedores.clientes_dto import ClientesDTO
from generales.funcionesGenerales import clear_form_vacio, conectar_mayusculas, manejar_tecla_enter, valida_campos_vacios, validatorNumero


if TYPE_CHECKING:   
    from Modulos.menu_herramientas.clientes_proveedores.main_clientes import MainClientes
    

qtCreatorFile = rtv("UI/clientes_proveedores/registro.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class MainRegistroView(QDialog, ui_form):
    razonsocial: QLineEdit
    ruc:QLineEdit
    bt_guardar:QToolButton
    
    def __init__(self, modelo, tipo, parent:'MainClientes'):
        super().__init__(parent)

        self.parent_main = parent
        self.setupUi(self)

        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)
        self.setWindowModality(Qt.WindowModal)

        titulo = "Nuevo Registro" if tipo == 'NUEVO' else "Editar Registro"
        self.setWindowTitle(titulo)
        self.tipo = tipo
        self.modelo:ClienteModel = modelo
        
        self.api = ApiClientes

        self.eventos()
    
        self.listaw = [self.ruc, self.razonsocial, self.direccion, self.dias, self.bt_guardar]

    # funciones generales .....................................
    # .........................................................
    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            manejar_tecla_enter(self, self.listaw, wfocus)

        else:
            super().keyPressEvent(event)
    

    def eventos(self):
        self.bt_guardar.clicked.connect(self.guardar_operacion)

        conectar_mayusculas(self.razonsocial)
        conectar_mayusculas(self.direccion)

        validatorNumero(self.ruc, "[1234567890]+")
        validatorNumero(self.dias, "[1234567890]+")

        self.cargar_informacion()
        
    def set_icono(self, icono):
        self.bt_guardar.setIcon(QIcon(f':/icons/{icono}'))


    # -- Funciones --------------------
    # ---------------------------------
    def cargar_informacion(self):
        if self.tipo == 'NUEVO':
            self.set_icono('guardar')
            self.bt_guardar.setText(' Guardar')
            clear_form_vacio(self.frame_3)

        else:
            # -- configuramos formulario --
            self.ruc.setReadOnly(True)
            self.bt_guardar.clicked.disconnect(self.guardar_operacion)
            self.bt_guardar.setText(' Actualizar Cliente')
            self.set_icono('guardaredit')

            self.bt_guardar.clicked.connect(self.actualizar_operacion)
            self.get_registro_ruc()

    def get_registro_ruc(self):
        item = self.modelo.get_objeto_seleccionado()
        if not item: return

        valor_ruc = item.ruc

        self.parent_main.ejecutar_api_con_modal(
            funcion_api= self.api.get_informacion_por_ruc,
            callback_exito=self.procesar_info_ruc,
            mostrar_alerta_exito=False,
            ruc = valor_ruc
        )

    def procesar_info_ruc(self, data):
        self.ruc.setText(str(data['ruc']))
        self.razonsocial.setText(str(data['razon_social']))
        self.direccion.setText(str(data['direccion']))
        self.dias.setText(str(data['diasCredito']))


    # -- PROCESAR OPERACION ---
    # -------------------------
    def guardar_operacion(self):
        if valida_campos_vacios(self, self.frame_3): return

        payload = {
            "ruc": self.ruc.text(),
            "razonSocial": self.razonsocial.text().strip(),
            "direccion": self.direccion.text().strip(),
            "diasCredito": int(self.dias.text()),
        }

        api = ApiClientes

        self.parent_main.ejecutar_api_con_modal(
            funcion_api= api.crear_cliente,
            callback_exito=self.procesar_respuesta,
            datos_json= payload
        )

    def procesar_respuesta(self, data):
        self.close()
        self.parent_main.proceso_limpiar_filtro()

        
    # -- EDICION CLIENTE -----------
    # ------------------------------
    def actualizar_operacion(self):
        if valida_campos_vacios(self, self.frame_3): return

        payload = {
            "ruc": self.ruc.text(),
            "razonSocial": self.razonsocial.text().strip(),
            "direccion": self.direccion.text().strip(),
            "diasCredito": int(self.dias.text()),
        }

        self.parent_main.ejecutar_api_con_modal(
            funcion_api= self.api.editar_cliente,
            callback_exito=self.procesar_actualizacion,
            mostrar_alerta_exito=False,
            datos_json= payload
        )

    def procesar_actualizacion(self, data):
        self.parent_main.mostrar_mensaje('Cliente actualizado Correctamente')
        self.repintar_fila_seleccionada(data)
        self.close()

    
    def repintar_fila_seleccionada(self, data):
            tabla = self.parent_main.get_tabla()
            fila = self.parent_main.getFila()

            if fila == -1: return

            # -- actualizamos dto ---
            item_principal = tabla.item(fila, 0)
            if item_principal is None: return
            self.actualizar_dto(data, item_principal)

            try:
                tabla.item(fila, 1).setText(str(data.get('razon_social', '')))
                tabla.item(fila, 2).setText(str(data.get('direccion', '')))
                tabla.item(fila, 3).setText(str(data.get('diasCredito', '')))
            except AttributeError:
                print("Error: No se pudo actualizar la fila. Quizás los índices son diferentes.")


    def actualizar_dto(self, data, item):
        nuevo_dto = ClientesDTO(
            ruc=data.get('ruc'),
            razon_social=data.get('razon_social'),
            direccion=data.get('direccion'),
            diasCredito=data.get('diasCredito')
        )
        item.setData(Qt.UserRole, nuevo_dto) 