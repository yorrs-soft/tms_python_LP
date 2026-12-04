
from datetime import datetime
from typing import TYPE_CHECKING

from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import (QApplication, QDateEdit, QDialog, QLineEdit)


from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.consumo_apis_servidor.api_tms.api_clientes import ApiClientes
from Modulos.consumo_apis_servidor.api_tms.api_programacion import ApiProgramacion
from Modulos.operaciones.programacion_fletes.models.programacion_flete_models import ProgramacionFleteModel
from generales.funcionesGenerales import alerta, clear_form_vacio, conectar_mayusculas, fecha_actual, formato_moneda, manejar_tecla_enter, sinalerta, valida_campos_vacios, valida_input_autocompletado, validatorNumero
from generales.toolsutils.fecha_utils import FechaUtils
from generales.toolsutils.placas_autocompletado import PlacasAutoCompletado

if TYPE_CHECKING:   
    from Modulos.operaciones.programacion_fletes.views.main_programacion_flete import MainProgramacionFlete
    

qtCreatorFile = rtv("UI/operaciones/programacion/registro.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class RegistroViajeView(QDialog, ui_form):
    razonsocial: QLineEdit
    fecha:QDateEdit
    
    def __init__(self, modelo, tipo, parent:'MainProgramacionFlete'):
        super().__init__(parent)

        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Registro - edicion")
        self.setWindowFlag(Qt.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowModality(Qt.WindowModal)

        self.tipo = tipo
        self.modelo:ProgramacionFleteModel = modelo

        self.api = ApiProgramacion
      
        self.eventos()
      
        self.listaw = [self.fecha, self.ruc, self.razonsocial, self.tracto, self.acoplado,
            self.dni, self.origen, self.destino, self.detalle, self.importe, self.bt_guardar]

    # funciones generales .....................................
    # .........................................................

    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            manejar_tecla_enter(self, self.listaw, wfocus)

            if wfocus.objectName() == 'ruc':
                self.buscar_razon_social()

        else:
            super().keyPressEvent(event)
    

    def eventos(self):
        self.llenamos_placas()

        fecha_actual(self.fecha)
        self.bt_guardar.clicked.connect(self.guardar_operacion)
        self.ruc.textChanged.connect(self.reiniciar_razonsocial)

        conectar_mayusculas(self.origen)
        conectar_mayusculas(self.destino)
        conectar_mayusculas(self.tracto)
        conectar_mayusculas(self.acoplado)
        conectar_mayusculas(self.detalle)
        
        validatorNumero(self.importe, "[1234567890]+")
        validatorNumero(self.ruc, "[1234567890]+")
        validatorNumero(self.dni, "[1234567890]+")

        self.cargar_informacion()

    def set_icono(self, icono):
        self.bt_guardar.setIcon(QIcon(f':/icons/{icono}'))


    # -- FUNCIONES -------------
    def llenamos_placas(self):
        # -- llenamos placas ....
        PlacasAutoCompletado().completar_qlines(self.modelo.get_lista_tractos(), self.tracto)
        PlacasAutoCompletado().completar_qlines(self.modelo.get_lista_acoplado(), self.acoplado)
        
        self.tracto.textChanged.connect(
            lambda  : valida_input_autocompletado(self.tracto, [self.bt_guardar]) 
        )
        self.acoplado.textChanged.connect(
            lambda  : valida_input_autocompletado(self.acoplado, [self.bt_guardar]) 
        ) 


    def reiniciar_razonsocial(self):
        ruc = self.ruc.text()
        if ruc == "": return

        self.razonsocial.setText('')
        self.razonsocial.setPlaceholderText('Ninguno')

    def buscar_razon_social(self):
        ruc = self.ruc.text().strip()

        api = ApiClientes
        self.parent_main.ejecutar_api_con_modal(
            funcion_api= api.get_informacion_por_ruc,
            callback_exito=self.mostrar_resultado,
            callback_error=self.ruc_no_encontrado,
            mostrar_alerta_exito=False,
            mostrar_alerta_error=False,
            ruc=ruc
        )

    def mostrar_resultado(self, data):
        try:
            sinalerta(self.ruc)
            self.razonsocial.setText(str(data['razon_social']))
            self.bt_guardar.setEnabled(True)
        except:
            self.razonsocial.setText('-')
            pass

    def ruc_no_encontrado(self, data):
        alerta(self.ruc)
        self.razonsocial.setText("No encontrado")
        self.bt_guardar.setEnabled(False)


    # -- Mostrar Informacion ---------------
    # --------------------------------------
    def cargar_informacion(self):
        if self.tipo == 'NUEVO':
            self.set_icono('guardar')
            self.bt_guardar.setText(' Guardar')
            clear_form_vacio(self.frame_3)

        else:
            # -- configuramos formulario --
            self.bt_guardar.clicked.disconnect(self.guardar_operacion)
            self.bt_guardar.setText(' Actualizar Viaje')
            self.set_icono('guardaredit')

            self.bt_guardar.clicked.connect(self.actualizar_operacion)
            self.get_informacion_viaje()

    def get_informacion_viaje(self):
        item = self.modelo.get_objeto_seleccionado()
        if not item: return

        id_viaje = item.id_viaje

        self.parent_main.ejecutar_api_con_modal(
            funcion_api= self.api.get_informacion_por_viaje,
            callback_exito=self.procesar_info_viaje,
            mostrar_alerta_exito=False,
            id_viaje = id_viaje
        )

    def procesar_info_viaje(self, data):
        item = self.modelo.get_objeto_seleccionado()
        if not item: return
        razonsocial = item.razon_social

        fecha = data['fechaProgramacion']

        fecha_date = FechaUtils.fecha_str_to_qdate(fecha, '%Y-%m-%d')
        self.ruc.setText(str(data['ruc']))
        self.fecha.setDate(fecha_date)
        self.razonsocial.setText(razonsocial)
        self.tracto.setText(str(data['tracto']))
        self.acoplado.setText(str(data['acoplado']))
        self.dni.setText(str(data['idConductor']))
        self.origen.setText(str(data['origen']))
        self.destino.setText(str(data['destino']))
        self.importe.setText(str(data['montoFlete']))

        formato_moneda(self.importe)


    # -- PROCESAR OPERACION ---
    # -------------------------
    def valores_formulario(self):
        fecha = FechaUtils.str_to_date_str(self.fecha.text(), '%d/%m/%Y')
        importe_texto = self.importe.text().replace(",", "") 
        try:
            monto_float = float(importe_texto)
        except ValueError:
            monto_float = 0.0 

        payload = {
            "ruc": self.ruc.text(),
            "fechaProgramacion": fecha,
            "tracto": self.tracto.text().strip(),
            "acoplado": self.acoplado.text(),
            "idConductor": self.dni.text(),
            "origen": self.origen.text(),
            "destino": self.destino.text(),
            "detalle": self.detalle.text(),
            "montoFlete": monto_float,
            "usuario": self.modelo.get_usuario_connect()
        }

        return payload

    def guardar_operacion(self):
        if valida_campos_vacios(self, self.frame_4): return

        payload = self.valores_formulario()
        api = ApiProgramacion

        self.parent_main.ejecutar_api_con_modal(
            funcion_api= api.crear_nueva_programacion,
            callback_exito=self.procesar_guardado,
            datos_json= payload
        )

    def procesar_guardado(self, data):
        self.parent_main.proceso_limpiar_filtro()
        self.close()


    # -- EDICION VIAJE ------
    # -----------------------
    def actualizar_operacion(self):
        if valida_campos_vacios(self, self.frame_4): return

        item = self.modelo.get_objeto_seleccionado()
        if not item: return

        id_viaje = item.id_viaje
        payload = self.valores_formulario()

        self.parent_main.ejecutar_api_con_modal(
            funcion_api= self.api.editar_programacion,
            callback_exito=self.procesar_actualizacion,
            mostrar_alerta_exito=False,
            datos_json= payload,
            id_viaje= id_viaje
        )

    def procesar_actualizacion(self, data):
        self.parent_main.mostrar_mensaje('Programación actualizada Correctamente')
        self.repintar_fila_seleccionada(data)
        self.actualizar_dto(data)

        self.close()

    def repintar_fila_seleccionada(self, data):
        tabla = self.parent_main.get_tabla()
        fila = self.parent_main.get_fila()

        if fila == -1: return

        fecha = data.get('fechaProgramacion', '')
        fecha_fmt = FechaUtils.formatear_str_to_str(fecha, '%Y-%m-%d', '%d-%m-%Y')

        razonsocial = self.razonsocial.text()
        placas = f"{data['tracto']} / {data['acoplado']}"
        ruta = f"{data['origen']} - {data['destino']}"
        monto = float(data.get('montoFlete', 0))
        importe = format(monto, '0,.2f')

        try:
            tabla.item(fila, 1).setText(fecha_fmt)
            tabla.item(fila, 2).setText(" "  + razonsocial)
            tabla.item(fila, 3).setText(placas)
            tabla.item(fila, 4).setText(str(data.get('idConductor', '')))
            tabla.item(fila, 5).setText(ruta)
            tabla.item(fila, 6).setText(importe)
        except AttributeError:
            print("Error: No se pudo actualizar la fila. Quizás los índices son diferentes.")


    def actualizar_dto(self, data:dict):
        item = self.modelo.get_objeto_seleccionado()
        if not item: return

        item.fecha_programacion = data['fechaProgramacion']
        item.ruc = data['ruc']
        item.tracto = data['tracto']
        item.acoplado = data['acoplado']
        item.dni_conductor = data['idConductor']
        item.origen = data['origen']
        item.destino = data['destino']
        item.importe = data['montoFlete']