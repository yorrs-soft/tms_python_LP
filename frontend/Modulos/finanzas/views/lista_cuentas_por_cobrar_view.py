
from decimal import Decimal, InvalidOperation
from typing import TYPE_CHECKING, List

from Modulos.consumo_apis_servidor.api_tms.api_finanzas import ApiFinanzas
from Modulos.contentablas.contenido_facturas import ContenidoFacturacion
from Modulos.finanzas.delegate_finanzas import DelegateFinanzas
from Modulos.finanzas.finanzas_dto import FacturasPendientesDTO
from Modulos.finanzas.finanzas_model import FinanzasModel

from PyQt5 import uic
from PyQt5.QtGui import (QColor, QIcon, QKeyEvent)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QAbstractItemView, QApplication, QDialog, QMessageBox, QTableWidget)

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

from generales.colores_app import ColoresApp
from generales.funcionesFormato import formatoTabla
from generales.funcionesGenerales import formato_moneda

if TYPE_CHECKING:   
    from Modulos.finanzas.views.registro_movimientos import RegistroMovimientosView
    

qtCreatorFile = rtv("UI/finanzas/cuentas_por_cobrar/lista_cuentas_cobrar.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class ListaCuentasPorCobrarView(QDialog, ui_form):
    signal_procesar_seleccionados = pyqtSignal(list, str)

    def __init__(self, modelo, parent:'RegistroMovimientosView'):
        super().__init__(parent)
     
        self.parent_main = parent
        self.setupUi(self)
        self.setWindowTitle("Lista de facturas pendientes de cobro")
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

        self.colores = ColoresApp()
        self.modelo:FinanzasModel = modelo
        self.tabla = ContenidoFacturacion()

        self.api_finanzas = ApiFinanzas()

        self.eventos()
    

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
        formatoTabla(self.get_tabla(), (100, 55, 90, 50, 70, 80, 90), self)

        self.get_tabla().setEditTriggers(QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed)
        self.get_tabla().setItemDelegate(DelegateFinanzas(self))

        self.get_tabla().cellClicked.connect(self.activar_casillas)
        self.get_tabla().itemChanged.connect(self._on_item_changed)

        self.bt_aplica.clicked.connect(self.procesar_facturas_seleccionadas)

        self.cargar_lista_facturas_pendientes()
        self.iconos()

    def iconos(self):
        self.bt_aplica.setIcon(QIcon(':/icons/recibida'))
        

    # -- getters y setters ---
    def get_tabla(self)-> QTableWidget:
        return self.tb_facturas_pdtes

    def get_fila(self):
        return self.get_tabla().currentRow()

    def get_objeto_fila_actual(self, row):
        item = self.get_tabla().item(row, 0)
        if item is None: return None

        objeto_modelo = item.data(Qt.UserRole)
        return objeto_modelo

    def mostrar_mensaje(self, mensaje):
        QMessageBox.information(self, 'Informe', mensaje)

    def mostrar_advertencia(self, mensaje):
        QMessageBox.warning(self, 'Informe', mensaje)

    # -------------------------------
    def activar_casillas(self, row, columna):
        if columna != 0: return
        tabla = self.get_tabla()
        item_click = tabla.item(row, 0)

        if not item_click: return

        # color_check = self.colores.color_default if item_click.checkState() else self.colores.color_floral
        
        if item_click.checkState() == Qt.Checked:
            item_click.setCheckState(Qt.Unchecked)
        else:
            item_click.setCheckState(Qt.Checked)
        
        # self.repintar_check(row, color_check)

        item_check = self.get_objeto_fila_actual(row)
        if not item_check: return

        self.modelo.toggle_seleccionado(item_check)


    def _on_item_changed(self, item):
        tabla = self.get_tabla()
        row = item.row()
        col = item.column()

        if col not in (1, 2, 5): return

        item_check = tabla.item(row, 0)
        if not item_check or item_check.checkState() != Qt.Checked:    return

        dto = self.get_objeto_fila_actual(row)
       
        if not dto: return

        def get_valor_celda(columna):
            celda = tabla.item(row, columna)
            if not celda or not celda.text().strip():
                return Decimal('0.0')
            try:
                # Limpiamos posibles comas (ej: 8,500.00 -> 8500.00)
                texto_limpio = celda.text().strip().replace(',', '')
                return Decimal(texto_limpio)
            except InvalidOperation:
                return Decimal('0.0')

        # -- Valores ingresados ---
        monto_cobrar = get_valor_celda(2)
        otros_descuentos = get_valor_celda(5)

        item_sn = tabla.item(row, 1)
        aplica_detraccion = False
        if item_sn and item_sn.text().strip().upper() == 'S':
            aplica_detraccion = True

        # -- Calculamos ---
        dto.total_cobrado = monto_cobrar
        dto.descuentos = otros_descuentos

        if aplica_detraccion:
            tasa_detraccion = Decimal(str(dto.detraccion)) / Decimal('100') 
            monto_detraccion = round((monto_cobrar * tasa_detraccion), 2) 
        else:
            monto_detraccion = Decimal('0.0')
           
        dto.monto_detraccion = monto_detraccion

        nuevo_saldo = monto_cobrar - monto_detraccion + otros_descuentos
        dto.saldo = round(nuevo_saldo,2)

        tabla.blockSignals(True)
        try:
            # detraccion ---
            item_detra = tabla.item(row, 4)
            if item_detra:
                if aplica_detraccion:
                    item_detra.setText(str(monto_detraccion))
                    item_detra.setForeground(QColor(self.colores.color_rojo_200))
                else:
                    item_detra.setText("0.00")
                    item_detra.setForeground(QColor(self.colores.color_letra))
        
            # -- otros descuentos ---
            item_descuentos = tabla.item(row, 5)
            if item_descuentos:
                item_descuentos.setForeground(QColor(self.colores.color_letra))
                if otros_descuentos < 0:    
                    item_descuentos.setForeground(QColor(self.colores.color_rojo_200))

            item_saldo = tabla.item(row, 6)
            if item_saldo:       
                item_saldo.setText(str(dto.saldo))
                
        finally:
            tabla.blockSignals(False)

        suma_seleccionados = sum([x.saldo for x in self.modelo.lista_seleccionados])
        self.label_seleccion.setText(str(suma_seleccionados))
        formato_moneda(self.label_seleccion)


    # -- MOSTRAR INFORMACION ---------------
    # --------------------------------------
    def cargar_lista_facturas_pendientes(self):
        self.parent_main.ejecutar_api_con_modal(
           funcion_api=self.api_finanzas.listar_facturas_pendientes,
           callback_exito=self.procesar_lista_pendientes,
           mostrar_alerta_exito=False,
           ruc= self.modelo.get_ruc()
        )   


    def procesar_lista_pendientes(self, data):
       if not data: return
       
       data_parseada =self.modelo.parsea_sql_to_modelo(data, modelo=FacturasPendientesDTO)
       self.modelo.set_lista_completa_pendientes(data_parseada)
       self.llenar_tabla()

       seleccionados = self.modelo.lista_seleccionados
       if len(seleccionados) > 0:
           for x in seleccionados:
               items = self.get_tabla().findItems(x.numero_factura, Qt.MatchContains)
               
               fila = items[0].row()
               # # self.activaSeleccionVisual_recarga(fila, '#D35400')
               self.get_tabla().item(fila, 0).setCheckState(Qt.Checked)
           #     self.getTabla().item(fila, 1).setText(str(x[1]))
           #     self.getTabla().item(fila, 2).setText(str(x[2]))
           #     self.getTabla().item(fila, 3).setText(str(x[3]))
           #     self.getTabla().item(fila, 4).setText(str(x[4]))
           #     self.getTabla().item(fila, 6).setText(str(x[5]))
           #     self.getTabla().item(fila, 7).setText(str(x[6]))
           #     self.getTabla().item(fila, 8).setText(str(x[7]))
           #     self.color_detraccion(fila)
           #     self.color_otros(fila)
           # self.reactiva_edicion_cell_recarga(fila)

    def llenar_tabla(self):
        data = self.modelo.get_lista_completa_pendientes()
        self.get_tabla().setRowCount(0)
        self.tabla.tabla_lista_facturas_cobrar(self.get_tabla(), data, 0 )


    # -- PROCESAR FACTURAS SELECCIONADAS ---------------------
    def procesar_facturas_seleccionadas(self):
        seleccionados = self.modelo.lista_seleccionados
        if len(seleccionados) == 0:
            self.mostrar_advertencia("No se ha seleccionado ninguna Factura")
            return

        self.mostrar_mensaje("Facturas agregadas correctamente")

        total_seleccionadas = self.label_seleccion.text().strip()
        self.signal_procesar_seleccionados.emit(self.modelo.lista_seleccionados, total_seleccionadas)
        self.close()
