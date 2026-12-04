
from datetime import timedelta
from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_factura import ApiFactura
from Modulos.contentablas.contenido_facturas import ContenidoFacturacion
from Modulos.facturacion.facturas.facturas_dto import ViajesPendientesFacturaDTO
from Modulos.facturacion.facturas.facturas_model import FacturasModel

from PyQt5 import uic
from PyQt5.QtGui import (QColor, QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox, QTableWidget)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from generales.colores_app import ColoresApp
from generales.funcionesFormato import formatoTabla
from generales.funcionesGenerales import alerta, conectar_mayusculas, fecha_actual, formato_moneda, manejar_tecla_enter, sinalerta, valida_campos_vacios, validatorNumero


if TYPE_CHECKING:   
    from Modulos.facturacion.facturas.views.facturas_view import FacturasVIew
    

qtCreatorFile = rtv("UI/facturacion/ventas/nueva_ft.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class RegistroFacturaView(QDialog, ui_form):
    signal_procesa_factura = pyqtSignal(dict)

    def __init__(self, modelo, parent:'FacturasVIew'):
        super().__init__(parent)
       
        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Registro Factura")

        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

        self.setWindowModality(Qt.WindowModal)

        self.colores = ColoresApp()
        self.modelo:FacturasModel = modelo
        self.api = ApiFactura
        self.tabla = ContenidoFacturacion()

        self.eventos()

        self.listaw = [self.fecha, self.combo_tipo, self.serie, self.correlativa, 
        self.ruc, self.razon_social, self.detalle, self.importe, self.combo_orden, self.nro_orden, 
        self.combo_pago, self.line_dias, self.combo_detra ]
    
    
    def keyPressEvent(self, a0=QKeyEvent):
        event = a0
        wfocus = QApplication.focusWidget()

        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            manejar_tecla_enter(self, self.listaw, wfocus )

            if wfocus == self.ruc:
                self.cargar_viajes_pendienes()

        else:
            super().keyPressEvent(event)

    # -- getters y setters ------
    def get_tabla(self)-> QTableWidget:
        return self.tb_viajes

    def get_fila(self):
            return self.get_tabla().currentRow()

    def get_objeto_fila_actual(self, row):
        item = self.get_tabla().item(row, 0)
        if item is None: return None

        objeto_modelo = item.data(Qt.UserRole)
        return objeto_modelo

    def eventos(self):
        formatoTabla(self.get_tabla(), (100, 100, 90), self)

        self.get_tabla().cellClicked.connect(self.activar_casillas)
        self.bt_guardar.clicked.connect(self.guardar_factura)
        conectar_mayusculas(self.detalle)
        conectar_mayusculas(self.serie)

        validatorNumero(self.ruc, "[1234567890]+")
        validatorNumero(self.correlativa, "[1234567890]+")
        validatorNumero(self.importe, "[1234567890.]+")
        validatorNumero(self.line_dias, "[1234567890.]+")

        fecha_actual(self.fecha)    

        # self.llenar_combos()
        self.fecha.setFocus()
        self.iconos()

    def iconos(self):
        self.bt_guardar.setIcon(QIcon(':/icons/guardar'))
    
    # -- PROCESAR VIAJES SELECCIONADOS ------

    def repintar_check(self, row, color):
        tabla = self.get_tabla()
        
        item = tabla.item(row, 0)    
        if item:
            item.setBackground(QColor(color))
            
    def activar_casillas(self, row, columna):
        if columna != 0: return
        tabla = self.get_tabla()
        item_click = tabla.item(row, 0)

        if not item_click: return

        color_check = self.colores.color_default if item_click.checkState() else self.colores.color_floral
        
        if item_click.checkState() == Qt.Checked:
            item_click.setCheckState(Qt.Unchecked)
        else:
            item_click.setCheckState(Qt.Checked)
        
        self.repintar_check(row, color_check)

        item_check = self.get_objeto_fila_actual(row)
        if not item_check: return

        self.modelo.toggle_seleccionado(item_check)
        self.calculo_total_seleccionado()

        habilita = len(self.modelo.lista_seleccionados) > 0
        self.bt_guardar.setEnabled(habilita)

    def calculo_total_seleccionado(self):
        suma_seleccion = self.modelo.get_total_seleccionado()
        self.label_total.setText(str(suma_seleccion))
        formato_moneda(self.label_total)


    # -- MOSTRAR INFORMACION ---------
    def llenar_combos(self):
        self.parent_main.ejecutar_api_con_modal(
            funcion_api=self.api.obtener_viajes_pendientes,
            callback_exito=self.procesar_listado,
            mostrar_alerta_exito=False,
            params={"ruc": self.ruc.text().strip()},
        )


    def cargar_viajes_pendienes(self):
        self.get_tabla().setRowCount(0)

        self.parent_main.ejecutar_api_con_modal(
            funcion_api=self.api.obtener_viajes_pendientes,
            callback_exito=self.procesar_listado,
            callback_error=self.procesar_error,
            mostrar_alerta_exito=False,
            mostrar_alerta_error=False,
            params={"ruc": self.ruc.text().strip()},
        )

    def procesar_error(self, data):
        alerta(self.ruc)
        self.razon_social.setText('')

    def procesar_listado(self, data):
        sinalerta(self.ruc)
        informacion_ruc = data['valor_ruc']
        informacion_viajes = data['viajes']
        
        parseada = self.modelo.parsea_sql_to_modelo(informacion_viajes, modelo=ViajesPendientesFacturaDTO)
        self.modelo.set_lista_completa(parseada)

        self.llenar_tabla()

        self.razon_social.setText(informacion_ruc['razon_social'])

    def llenar_tabla(self):
        self.get_tabla().setRowCount(0)
        data = self.modelo.get_lista_completa()
        if not data: return

        self.tabla.tabla_viajes_pendientes(self.get_tabla(), data, 0)


    # -- PRICESO GUARDADO ------------
    def guardar_factura(self):
        if valida_campos_vacios(self, self.frame_10): return

        viajes_seleccionados = [
            {
                "codigo_viaje": viaje.codigo_viaje,
                "importe": str(viaje.flete),
            }
            for viaje in self.modelo.lista_seleccionados
        ]

        if not viajes_seleccionados:
            QMessageBox.warning(self, "Factura", "Selecciona al menos un viaje.")
            return

        fecha_emision = self.fecha.date().toPyDate()
        dias_credito = int(self.line_dias.text().strip())
        fecha_vcto = fecha_emision + timedelta(days=dias_credito)

        data_json = {
            "fecha_emision": fecha_emision.isoformat(),
            "fecha_vcto": fecha_vcto.isoformat(),
            "numero_factura": f"{self.serie.text()}-{self.correlativa.text()}",
            "ruc": self.ruc.text().strip(),
            "monto_total": self.importe.text().strip().replace(',', ''),
            "detraccion": 4,
            "id_usuario": self.modelo.get_usuario_connect(),
            "viajes": viajes_seleccionados
        }

        self.signal_procesa_factura.emit(data_json)
        self.modelo.get_limpiar_listas()

