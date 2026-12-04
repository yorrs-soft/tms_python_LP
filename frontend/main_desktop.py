
# -*- coding: utf-8 -*-77
# ----------------------------------------------------------------------------
# Nombre:       Transcargo Paucbars
# Autor:        Yorrs Rivera Hernandez
# Creado:       20 de Junio 2021
# Modificado:   ---------------------
# ----------------------------------------------------------------------------


__version__ = "2.0" 

# import ctypes
from dotenv import load_dotenv
import json
import os
load_dotenv()

from Modulos.finanzas.views.finanzas_view import FinanzasView
from Modulos.facturacion.facturas.views.facturas_view import FacturasVIew

from Modulos.operaciones.monitoreo.main_monitoreo_viaje import MainMonitoreoViaje

from PyQt5 import uic
from PyQt5.QtGui import QCloseEvent, QIcon, QMovie, QPixmapCache
from PyQt5.QtCore import (QSize, Qt,  QThread,  pyqtSignal, pyqtSlot, QTimer)
from PyQt5.QtWidgets import (QAction, QApplication, QDialog, QMainWindow, QMessageBox, QStyle,  QToolButton)

# from Modulos.operaciones.monitoreo.main_monitoreo import MainmonitoreoView
from Modulos.menu_herramientas.clientes_proveedores.main_clientes import MainClientes
from Modulos.menu_herramientas.conductores.main_conductores import MainConductores
from Modulos.menu_herramientas.unidades.main_unidades_view import MainUnidadesView

# Carga variables del archivo .env al entorno

from Modulos.consumo_apis_servidor.api_task_general import ApiManager
from Modulos.operaciones.programacion_fletes.views.main_programacion_flete import MainProgramacionFlete


# from Modulos.Almacen.inventario.views.historial_consolidado.main_consolidado_view import MainConsolidadoView
# from Modulos.Almacen.inventario.views.mantenimiento.gastos_mantenimiento_view import GastosMantenimientoView
# from Modulos.Almacen.inventario.views.mantenimiento.gestion_flota.main_gestion_flota import MainGestionDeFlota
# from Modulos.Almacen.inventario.views.productos_almacen.productos_almacen_view import ProductosAlmacenView
# from Modulos.Almacen.inventario.views.salidas.salidas_main_view import SalidasMainView
# from Modulos.Almacen.inventario.views.stock.main_stock_view import MainStockView
# from Modulos.Almacen.inventario.views.transferencias.main_transferencias import MainTransferenciasView
# from Modulos.Finanzas.movimientos_varios.views.main_movimientos_varios import UiMovimientosVarios
# from Modulos.Herramientas.exportar_tablas.report_thread import  GenerateReportsThreadGlobal
# from Modulos.combustible.views.main_combustible import MainCombustible
import qrc.images

import gc

# from Entidades.referencias_globales import *
import generales.funcionesFormato as fmt
from generales.funcionesGenerales import limpiar_directorio, combinacion_teclas
from Modulos.Herramientas.progress_manager import progressManager
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

# -- Inventarios ......................................


# from Modulos.Herramientas.conductores.conductores import *
from Modulos.Herramientas.barra_estado import valoresBarraManager, SingletonMainWindow
# # from Modulos.Herramientas.totales_ventas.totalesVentas import *
# from Modulos.Herramientas.usuarios.user_permits import gestionUserPermits
from Modulos.Herramientas.descargas.ventana_descarga_manager import ventanasDescargasManager, VentanasDescargaPrincipal
# from Modulos.Herramientas.descargas.main_descargas_ind import uiMainDescargasIndi
# from Modulos.Herramientas.descargas.main_descargas import uiMainDescargas

# from Modulos.Herramientas.historiales_varios.historial_registros import MainHistoriales
# from Modulos.Herramientas.hide_show_columns.main_hide_show import MainHideShowColumns

from Modulos.Herramientas.visor_registros.visor_manager import VentanasVisorPrincipal
from Modulos.Herramientas.visor_registros import vista_documentos as vd,  contenedor_flotante as cf
from Modulos.Herramientas.visor_registros.contenedor_flotante import UiMasterVistaFlotante 
from Modulos.Herramientas.visor_registros import procesa_vista_pdf

# from Modulos.Herramientas.exportar_tablas.tablas_detallado.exportar_tabla import exportarTablaDetallado

# from Modulos.Logistica.masterfletes.main_master import uiMainMaster
# from Modulos.Logistica.master_guias.master_guias import *
# from Modulos.Logistica.liquidacion_viajes.main_liquidaciones import UiMainLiquidacionViajes
# from Modulos.Logistica.liquidacion_viajes.registros.sueldos_conductor import UiSueldosConductor

# # from Modulos.solpedservice.main_solped import UiMainSolpedService

# from Modulos.Logistica.guiaselectronicas.main_guias_transportistas import UiMainGuiasElectronicasTransp
# # from Modulos.Logistica.guiaselectronicas.modelo.modelo_ge import ModeloGuiasElectronicas

# from Modulos.menu_herramientas.clientes_proveedores.main_clientes_proveedores import uiClienteProveedores
# from Modulos.menu_herramientas.unidades.main_unidades import uiCatalogoUnidades
# from Modulos.menu_herramientas.conductores.main_conductores import ui_conductores
# from Modulos.menu_herramientas.usuarios.usuarios_web import UiUsuariosWeb
# # from Modulos.Herramientas.placas.placas import ui_placas

# from Modulos.Finanzas.cuentasporcobrar.main_cuentas_por_cobrar import UiMainCuentasPorCobrar
# from Modulos.Finanzas.cuentasporpagar.main_ctas_x_pagar import UiMainCuentasPorPagar
# from Modulos.Finanzas.movimiento_de_bancos.main_bancos import UiMainBancos
# from Modulos.Finanzas.movimiento_de_bancos.registros_x_flujodoc.main_mov_flujo import UiCobrosPagos
# from Modulos.Finanzas.guiasporcobrar.main_guias_x_cobrar import UiMainGuiasPorCobrar


# from Modulos.solped_services.main_solped import UiMainSolpedServices
# from Modulos.solped_services.procesos_liquidacion.main_liquidacion_detalle import UiMainProcesosSolped

# menu y toolbar
from generales.barra_and_menu.menu_toolbar import MenuToolbar

# -- iniciamos conexion global en el servidor socket node js ----
# from Modulos.consumo_apis_servidor.api_socket.api_socket import SocketServer
# from Modulos.consumo_apis_servidor.api_socket.service_locator import ServiceLocator

# -- Iniciamos conexion a fasta api ...
# from Modulos.consumo_apis_servidor.api_fastApi_iis.DesktopApiClient import WarmupWorker, DesktopApiClient
# from Modulos.Herramientas.exportar_tablas.report_thread import GenerateReporstThread

qtCreatorFile = rtv("UI/principal.ui")
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile)


class Principal(QMainWindow, ui_form):
    def __init__(self, tusuario="YRIVERA", tipo_conexion='', parent=None):
        QMainWindow.__init__(self)
        ui_form.__init__(self)

        # super(Principal, self).__init__(parent

        self.tusuario = tusuario
        self.tipo_conexion = tipo_conexion
        self.setupUi(self)

        self.setWindowIcon(QIcon(":/icons/logoInicio"))
        self.setWindowTitle("   Sistema - Gestion de Procesos")
        # self.setWindowModality(Qt.NonModal)

        self.lista_items_parents = []
        self.lista_items_parents_flt = []
        self.iconos()

        fmt.estiloQframe(self)
        self.setStyleSheet(self.estiloFrame)
        self.dialogos_abiertos = []

        # progressManager().set_progress_bar(self.progress)
        # valoresBarraManager().set_barra_estado(self.frame_3)
        SingletonMainWindow().create_instance(self)
        # ModeloGuiasElectronicas().carga_inicial_array_ubigeos()
        self.llenar_txt_conexion()

        self.initUI()
        self.ref_modulo.setVisible(False)
        self.previousSelectedItems = []
        self.allSelectedItems = []
        # self.filtro_has_contecoalesce(fd.id_factura , '-') as nro_documentont = []
        self.tipo_descarga = '01'

        # -- Tiempo simulado con qtimer para consultas bd ---
        # ---------------------------------------------------
        self.timer_fake = QTimer()
        self.timer_fake.timeout.connect(self.mover_barra_fake)
        self.progreso_fake = 0


        # -- Limpiar memoria ram ...
        timer = QTimer()
        timer.timeout.connect(lambda: (gc.collect(), QPixmapCache.clear()))
        timer.start(600000) 


        combinacion_teclas(self, 'ctrl+F', self.filtro_modulos)

        # Crear una sola instancia del socket
        # socket_server = SocketServer()
        # socket_server.connect()
        # ServiceLocator.register("socket_server", socket_server)
        # # self.estado_socket(socket_server)

        # -- LLAMAMOS A CONEXION FASTAPI PARA GUARDAR SESSION ....
        # self.api_client = DesktopApiClient()
        # self.start_warmup()


        # Api servidor - en segundo plano ...
        self.api_manager = ApiManager()
        self.api_manager.loading_started.connect(self.mostrar_spinner)
        self.api_manager.loading_finished.connect(self.ocultar_spinner)

        self.cargar_spinner()
        self.frame_api.setVisible(False)

        # -- ASIGNAR VARIABLE PARA TIPO DE USUARIO ---

    # def start_warmup(self):
    #     self.warmup_thread = WarmupWorker(self.api_client)
    #     # Conectar la señal finished a una función que actualice el estado
    #     self.warmup_thread.finished.connect(self.on_warmup_finished)
    #     self.warmup_thread.start()  # Inicia el hilo

    def on_warmup_finished(self):
        print("esta listo -- las llamadas seran rapidas ....")
        # self.status_label.setText("ESTADO: Listo. ¡Las llamadas serán rápidas!")

    def estado_socket(self, socket):
        if socket.connected:
            self.label_socket.setStyleSheet(
                "background-color: #2EA355; border-radius: 5px")
        else:
            self.label_socket.setStyleSheet(
                "background-color: #E65017; border-radius: 5px")

    def iconos(self):
        # self.bt_exportar_tabla.setIcon(QIcon(":/icons/excel"))
        # self.bt_mov_detallado.setIcon(QIcon(":/icons/importar_excel"))
        # self.bt_mov_detallado.setIcon(QIcon(":/icons/excel"))

        dict_iconos = {
            'Facturacion': 'factura',
            'Operaciones': 'fleten',
            'Finanzas': 'pagos',
            'Almacen': 'productos',
            'Mantenimiento': 'herramientas',
            # 'Herramientas': 'mantenimiento'
            'Herramientas': 'opciones',
        }

        # items_no_deshabilitar = gestionUserPermits().lista_permisos() or []
        items_no_deshabilitar =  [('administrador', 'TOTAL')] or []

        self.lista_permisos = []
        # acceso_gestion_mtto = False

        for x in items_no_deshabilitar:
            self.lista_permisos.append(x[1])

            if x[1] == "mantenimiento":
                acceso_gestion_mtto = True

                
        self.treemenu.setHeaderLabels(["Modulos  :"])

        for i in range(self.treemenu.topLevelItemCount()):
            parent_item = self.treemenu.topLevelItem(i)
            parent_text = parent_item.text(0)
            child_items = self.treemenu.findItems(
                parent_text, Qt.MatchExactly, 0)
            parent_item.setIcon(
                0, QIcon(f':/icons/' + dict_iconos.get(parent_text)))  # type: ignore
            parent_item.setFlags(Qt.ItemIsEnabled)
            self.lista_items_parents.append(parent_text)

            for j in range(parent_item.childCount()):
                item = parent_item.child(j)
                # if item.text(0) in ['Gestion de Fletes', 'Solicitud Terceros', 'Guias Electronicas', 'Flujo Documentario']:
                #     item.setIcon(0, QIcon(":/icons/check2"))
                #     identificador = item.text(0)
                #     pass
                # else:
                item.setIcon(0, QIcon(":/icons/flecha"))
                # item.setStyleSheet("padding:5px")
                identificador = item.text(0)

                if items_no_deshabilitar[0][0] == 'administrador':
                    for x in range(item.childCount()):
                        item_nieto = item.child(x)
                        item_nieto.setIcon(0, QIcon(":/icons/flecha"))
                else:
                    if identificador not in self.lista_permisos:
                        # if item.text(0) == 'Flujo Documentario':
                        # item.setFlags(Qt.ItemIsEnabledsetCurrentIndex)
                        if item.text(0) not in ['Flujo Documentario', 'Solicitud Terceros',
                                                'Guias Electronicas', 'Gestion de Fletes', 'Liquidacion Viajes', 
                                                'Combustible', 'Gestion de Inventario', 'Mantenimiento']:
                            item.setFlags(Qt.NoItemFlags)
                    for x in range(item.childCount()):
                        item_nieto = item.child(x)
                        item_nieto.setIcon(0, QIcon(":/icons/flecha"))
                        # item_nieto.setFlags(Qt.ItemIsSelectable | Qt.ItemIsUserCheckable)
                        # if item_nieto.text(0) == 'Cuentas por Pagar':
                        if item_nieto.text(0) not in self.lista_permisos:
                            item_nieto.setFlags(Qt.NoItemFlags)
                            pass

    def llenar_txt_conexion(self):
        archivo_txt = rtv("resources/variable_conexion.txt")
        with open(archivo_txt, 'w') as archivo:
            archivo.write(self.tipo_conexion)

    def initUI(self):
        self.report_thread = None
        # self.mdi = QMdiArea

        # self.setCentralWidges(self.mdi)

        self.resize(1366, 768)

        self.barra_t = MenuToolbar(self)
        self.barra_t.carga_botones_barra()

        self.regconductores = QAction(
            QIcon(":/icons/menus"), "Lista Conductores", self)
        self.regconductores.triggered.connect(self.ventanaconductores)

        # ADMINISTRACION.........................................................................
        self.mdashboard = QAction(QIcon(":/icons/menus"), "DashBoard", self)
        self.mdashboard.setEnabled(False)
        self.newusers = QAction(QIcon(":/icons/addusu"), "Nuevo Usuario", self)
        self.newusers.setEnabled(False)
        self.edit_password = QAction(
            QIcon(":/icons/editclave"), "Cambiar Clave", self)
        self.edit_password.triggered.connect(self.ventana_password)

        menu = self.menuBar()
        menuprog = menu.addMenu("&Herramientas")
        menuprog.addAction(self.regconductores)

        menuprog = menu.addMenu("&Administración")
        menuprog.addAction(self.mdashboard)
        confUsuario = menuprog.addMenu("&Mant. Usuarios")
        confUsuario.addAction(self.newusers)
        confUsuario.addAction(self.edit_password)
        self.menu_confUsuario = confUsuario

        # # BARRA DE ESTADO .....................................
        # self.progress = QProgressBar()
        # self.progress.setFixedSize(150, 16)
        # self.progress.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)

            # margin-right:7px;
            # margin-left: 3px;
        ff = """
        QProgressBar {
            border: solid #f0f0f0;
            border-radius: 2px;
            text-align: center;
            background: #f0f0f0;
            color: #fff;
        }
        QProgressBar::chunk {
            border-radius: 2px;
            background-color: #05B8CC;
            background-color: #595959;
            color: #fff;
        }      
        """
        # self.progress.setStyleSheet(ff)
        # self.progress.setFixedHeight(14)
        self.lusuario.setText(self.tusuario)
        # self.statusBar.addPermanentWidget(self.lvacio, 1)

  # ============================================================= BARRA DE ESTADO (STATUSBAR) =========================================================================
        acercaDe = QAction(self.style().standardIcon(QStyle.SP_MessageBoxInformation),
                           " Acerca de", self)
        acercaDe.setShortcut("Ctrl+D")
        acercaDe.triggered.connect(
            lambda: Acerca(self).exec_())  # type: ignore

        self.lista_txt = []
        self.valor_tabla_por_filtro = ''
        self.eventos()

        # variable de ventanas ..............
        # self.ventana_dw = uiMainDescargas('file_reports/list_downloads/', self)
        # self.ventana_ind = uiMainDescargasIndi(
        #     'file_reports/list_downloads/', self)
        self.ventana_vista_documentos_pdf = vd.UiVistaMasterPdf(self)

        # self.ventana_sin_detalle = vsd.UiVistaSinDetalle(self)

        self.limpiar_file_descargas()

        # ..............................................................
        self.ventana_descarga_gral = VentanasDescargaPrincipal()
        # self.ventana_descarga_gral.set_ventana_descarga_gral(self.ventana_dw)

        # self.ventana_descarga_ind = ventanasDescargasManager()
        # self.ventana_descarga_ind.set_ventana_descarga(self.ventana_ind)

        # -- Contenedor General - lateral : Detalles - imagenes
        self.ventana_flotante = cf.UiMasterVistaFlotante(self)
        # -- asignamos variable singleton del con- general ...
        self.ventana_vista_general = VentanasVisorPrincipal()
        self.ventana_vista_general.set_ventana_vista(self.ventana_flotante)

        # --  Procesa todas imagenes laterales (PDF - JPG) ...
        self.ventana_vista_pdf = procesa_vista_pdf.ProcesaVistaPdf(self)
        
        # ..............................................................

        self.valor_ancho = 0.53
        self.valor_para_detalle = 0.41
        self.valor_para_pdf = 0.53
        # self.ventana_param_vista()

        self.mdi.subWindowActivated.connect(self.actualizar_barra_al_cambiar_ventana)


    # -- Funciones de uso general entro diferentes modulos ....................
    # -------------------------------------------------------------------------
    def actualizar_barra_al_cambiar_ventana(self, sub_window):
        if sub_window:
            # Extraemos el QDialog (tu vista) que está dentro de la sub-ventana
            widget_modulo = sub_window.widget()
            try:
                widget_modulo.calculos()
            except Exception as e:
                pass

    def isChecked_vista_detalle(self):
        return self.barra_t.vista_detalle.isChecked()

    def isChecked_vista_pdf(self):
        return self.barra_t.vista_pdf.isChecked()

    def resetear_ancho_tabla_modulo(self):
        self.ventana_vista_general.get_ventana_vista().ancho_frame_tabla()

    def resetea_valores(self):
        self.barra_t.bt_mov_detallado.setEnabled(False)
        self.calculos_filtrados([0,0,0])

        
    def calculos_filtrados(self, valores):
        count_registro, total_soles, total_usd = valores 

        self.total_registros.setText(str(count_registro))
        self.label_montos.setText('S/ ' + str(format(total_soles, '0,.2f')))
        self.label_montos_usd.setText('$ ' + str(format(total_usd, '0,.2f')))

        self.label_seleccion.setText('0.00')


    # FUNCIONES .........................................................................
    # ....................................................................................
    
    def keyPressEvent(self, event):  # type: ignore
        try:
            if event.key() == Qt.Key_Escape:
                self.ventana_dw.close()
            QMainWindow.keyPressEvent(self, event)
        except:
            pass

    def resizeEvent(self, event):  # type: ignore
        pass
        # if self.ventana_dw.isVisible():
        #     ventana = self.ventana_descarga_gral.get_ventana_descarga_gral()

        #     ventana.mov_relativo()
        #     ventana.establece_altura()
        #     # super().resizeEvent(event)
 
        # if self.ventana_ind.isVisible():
        #     ventana = ventanasDescargasManager().get_ventana_descarga()
        #     ventana.mov_relativo()
        #     # super().resizeEvent(event)

        # if self.ventana_flotante.isVisible():
        #     ventanamd = self.ventana_vista_general.get_ventana_vista()
        #     ventanamd.mov_relativo()
        #     ventanamd.establece_altura()
        # self.ventana_flotante.resetea_anchos()

    def moveEvent(self, event):  # type: ignore
        pass
        # if self.ventana_dw.isVisible():
        #     self.ventana_descarga_gral.get_ventana_descarga_gral().mov_relativo()
        #     # super().moveEvent(event)

        # if self.ventana_ind.isVisible():
        #     # self.ventana_ind.close()
        #     ventana = ventanasDescargasManager().get_ventana_descarga()
        #     ventana.mov_relativo()
        #     # ventana.resetea_anchos()
        #     # super().moveEvent(event)

        # if self.ventana_flotante.isVisible():
        #     ventanavm = self.ventana_vista_general.get_ventana_vista()
        #     ventanavm.mov_relativo()
        #     ventanavm.establece_altura()

    def eventos(self):
        # self.treemenu.itemPressed.connect(self.handleItemPress)
        self.treemenu.itemClicked.connect(self.acceso_treewidget)

    def mostrar_ocultar_menu(self, event):
        ventanamd = self.ventana_vista_general.get_ventana_vista()
        if event:
            self.frame_6.setVisible(False)
            # if self.barra_t.vista_detalle.isChecked() :
            #   # self.valor_ancho = self.valor_para_detalle
            #   return
        else:
            self.frame_6.setVisible(True)
            # if self.barra_t.vista_detalle.isChecked() :
            #   # self.valor_ancho = self.valor_para_detalle
            #   return

        self.ventana_flotante.resetea_anchos()
        # self.valor_ancho = self.valor_para_pdf

    def limpiar_file_descargas(self):
        ruta = "file_reports\\list_downloads\\"
        limpiar_directorio(rtv(ruta))

    def borrar_files_descargas(self, path):
        file_directorio = os.listdir(rtv(path))
        for file in file_directorio:
            try:
                os.remove(rtv(path + file))
                self.limpiar_contenedor_descargas()
            except:
                pass

    def limpiar_contenedor_descargas(self):
        for x in self.frame_contenedor.findChildren(QToolButton):
            index = self.verticalLayout_2.indexOf(x)
            try:
                self.verticalLayout_2.takeAt(index).widget().deleteLater()
            except:
                pass

    def validar_sub_ventana(self, name_ventana):
        ventanas_detalle = ['uiMainMaster', 'uiMasterGuias', 'uiMainOrdenesView',
                            'UiMainCuentasPorCobrar', 'UiMainCuentasPorPagar', 'UiMainGuiasPorCobrar',
                            'UiMainSolpedServices', 'uiFacturasCompras', 
                            'UiMainLiquidacionViajes',
                            # 'UiMainCombustible',
                            
                            'IngresoView',
                            # 'SalidasMainView', 
                            # 'MainStockView', 
                            # 'MainTransferenciasView',
                            'GastosMantenimientoView'
                            ]

        ventanas_vista_pdf = ['uiMainOrdenesView',
                              'ui_facturasVentas', 'uiFacturasCompras']

        self.barra_t.filter_master.setEnabled(True)
        self.barra_t.bt_mov_detallado.setEnabled(False)

        boleano = False
        if name_ventana in ventanas_detalle:
            boleano = True
        boleano_2 = False
        if name_ventana in ventanas_vista_pdf:
            boleano_2 = True

        self.barra_t.vista_detalle.setEnabled(boleano)
        self.barra_t.vista_pdf.setEnabled(boleano_2)

        # .....................................
        sub_window = self.mdi.findChild(QDialog, name_ventana)
        if sub_window is None:
            return
        return True

    def seleccion_ventana(self, objeto):
        sub_window = self.mdi.findChild(QDialog, objeto)
        lista_sub = self.mdi.subWindowList()
        for x in lista_sub:
            if sub_window == x.widget():
                self.mdi.setActiveSubWindow(x)
                break

    def muestra_ventana(self, objeto):
        subwindow = self.mdi.addSubWindow(objeto)
        subwindow.showMaximized()

    # Acceso a medulos principales .............................
    # ..........................................................

    def acceso_treewidget(self, index, column):
        # if self.ventana_dw.isVisible():
        #     self.ventana_dw.close()

        # if self.ventana_ind.isVisible():
        #     self.ventana_ind.close()

        if len(self.dialogos_abiertos) > 0:
            try:
                for x in self.dialogos_abiertos:
                    x.close()
                self.dialogos_abiertos = []
            except:
                pass

        if 'HISTORIAL' in self.lista_permisos:
            self.barra_t.vista_historial.setEnabled(True)

        # habilitar algunos items .........................
        self.lista_items_parents_flt = ['Asignar Sueldos', 'Clientes - Proveedores', 'Catalogo Unidades',
                                        'Registro Movimientos', 'Usuarios Web', 'Mant. Productos']

        if index.text(0) not in self.lista_items_parents_flt:

            
            if index.flags() == Qt.NoItemFlags:
                return
            self.previousSelectedItems = index
            if index.parent() is not None:
                if index not in self.allSelectedItems:
                    self.allSelectedItems.append(index)

        # Operaciones ......................................
        # ..................................................
        items_values = {
            'Programacion Flota': [MainProgramacionFlete, 'MainProgramacionFlete'],
            'Monitoreo': [MainMonitoreoViaje, 'MainMonitoreoViaje'],

            'Facturas - Ventas': [FacturasVIew, 'FacturasVIew'],
            'Cuentas por Cobrar': [FinanzasView, 'FinanzasView'],
            # 'Facturas - Compras': [uiFacturasCompras, 'uiFacturasCompras'], 
            # 'Sub - Contratados': [ui_facturasVentas, 'ui_facturasVentas'],
            # 'Detracciones': [uiMainDetracciones, 'uiMainDetracciones'],
            # 'Gestion Ordenes': [uiMainOrdenesView, 'uiMainOrdenesView'],
            # 'Master Fletes': [uiMainMaster, 'uiMainMaster'],
            # 'Master Guias': [uiMasterGuias, 'uiMasterGuias'],
            # 'Guia Transportista': [UiMainGuiasElectronicasTransp, 'UiMainGuiasElectronicasTransp'],
            # 'Lista Solped': [UiMainSolpedServices, 'UiMainSolpedServices'],
            # 'Proceso Liquidacion': [UiMainProcesosSolped, 'UiMainProcesosSolped'],

            # 'Lista General': [UiMainLiquidacionViajes, 'UiMainLiquidacionViajes'],
            # 'Info. Principal': [MainCombustible, 'MainCombustible'],

            # 'Cuentas por Cobrar': [UiMainCuentasPorCobrar, 'UiMainCuentasPorCobrar'],
            # 'Cuentas por Pagar': [UiMainCuentasPorPagar, 'UiMainCuentasPorPagar'],
            # 'Guias Sin Factura': [UiMainGuiasPorCobrar, 'UiMainGuiasPorCobrar'],
            # 'Bancos': [UiMainBancos, 'UiMainBancos'],
            # 'Movimientos Varios': [UiMovimientosVarios, 'UiMovimientosVarios'],
            # # 'Con Documentos' : [UiCobrosPagos, 'UiCobrosPagos'],s

            # 'Cotizaciones': [UiMainCotizacion, 'UiMainCotizacion'],
            # # 'Clientes - Proveedores' : [uiClienteProveedores, 'uiClienteProveedores'],
            # # 'Catalogo Unidades' : [uiCatalogoUnidades, 'uiCatalogoUnidades'],

            # # 'Histoial Consolidado': [MainConsolidadoView, 'MainConsolidadoView'],
            # 'Ingresos': [IngresoView, 'IngresoView'],
            # 'Salidas': [SalidasMainView, 'SalidasMainView'],
            # 'Acumulado Placas': [GastosMantenimientoView, 'GastosMantenimientoView'],
            # 'Stock': [MainStockView, 'MainStockView'],
            # 'Transferencias': [MainTransferenciasView, 'MainTransferenciasView'],
            # 'Gestion de Flota': [MainGestionDeFlota, 'MainGestionDeFlota'],
        }

        valor_item = items_values.get(index.text(0))
        # # Referencia: Iterando sobre el dataframe actual
        # for row in data.itertuples():
        #     # Accedes a los campos con punto: row.TIPO_ESTACION, row.GALONES
        #     if row.TIPO_ESTACION == 'Propia' and row.GALONES > 100: #type:ignore
        #         nueva_clasificacion.append('ALTO CONSUMO')
        #     else:
        #         nueva_clasificacion.append('CONSUMO REGULAR')

        # # NUEVO: Asignar la lista como una nueva columna al final de la iteración
        # data['CLASIFICACION'] = nueva_clasificacion

        if valor_item:
            if index.flags() != Qt.NoItemFlags:
                self.ventana_a_ejecutarse(valor_item)

        if index.flags() != Qt.NoItemFlags:
            if index.text(0) == 'Clientes':
                self.abrir_ventana_clientes()

            if index.text(0) == 'Conductores':
                self.ventanaconductores()

            if index.text(0) == 'Unidades':
                self.ventana_unidades()

        # ................................
        try:
            self.previousSelectedItems.setSelected(True)
        except:
            pass

    # Ventanas de mdi-iarea .......................
    # .............................................

    def abrir_ventana_clientes(self):
        try:
            self.ventana_p.close()
        except:
            pass
        self.ventana_p = MainClientes(self)
        self.ventana_p.show()

    def ventana_unidades(self):
        try:
            self.ventana_u.close()
        except:
            pass
        self.ventana_u = MainUnidadesView(self)
        self.ventana_u.show()

    def ventana_movimientos(self):
        try:
            self.ventana_movi.close()
        except:
            pass
        self.ventana_movi = UiCobrosPagos(self)
        self.ventana_movi.show()

    def ventana_usuarios_web(self):
        try:
            self.ventana_users.close()
        except:
            pass
        self.ventana_users = UiUsuariosWeb(self)
        self.ventana_users.show()

    def ventana_param_vista(self):
        self.ventana_flotante.tipo_visual = self.tipo_vista()

    def ventana_asignar_sueldos(self):
        try:
            self.ventana_sueldo.close()
        except:
            pass

        self.ventana_sueldo = UiSueldosConductor(self)
        self.ventana_sueldo.show()

    def ventana_productos_almacen(self):
        try:
            self.ventana_productos.close()
        except:
            pass

        self.ventana_productos = ProductosAlmacenView(self)
        self.ventana_productos.show()

    # *********************************************************

    def tipo_vista(self):
        with open(rtv("resources/vista_pdf.json"), 'r') as file:
            datos = json.load(file)
            tipo = datos.get("tipo_vista").get("V_F")
        return tipo

    def ventana_modo_modal(self, valor):
        self.ventana_x = valor[0](self)
        self.ventana_x.show()

    def ventana_a_ejecutarse(self, valor):
        if self.validar_sub_ventana(valor[1]) is None:
            objeto = valor[0](self)
            self.muestra_ventana(objeto)
            objeto.inicio_app()
        else:
            self.seleccion_ventana(valor[1])

        self.valida_reactiva_visor(valor[1])
        self.ventana_flotante.ancho_frame_tabla()

    def valida_reactiva_visor(self, objeto):
        sub_window = self.mdi.findChild(QDialog, objeto)
        try:
            if self.barra_t.vista_detalle.isEnabled() == False:
                if self.barra_t.vista_pdf.isEnabled() == False:
                    self.ventana_vista_general.get_ventana_vista().setVisible(False)
                    # return
            if self.barra_t.vista_detalle.isEnabled() == False:
                if not self.barra_t.vista_pdf.isChecked():
                    self.ventana_vista_general.get_ventana_vista().setVisible(False)
            if self.barra_t.vista_pdf.isEnabled() == False:
                if not self.barra_t.vista_detalle.isChecked():
                    self.ventana_vista_general.get_ventana_vista().setVisible(False)

            if self.barra_t.vista_detalle.isChecked():
                if self.barra_t.vista_detalle.isEnabled():
                    self.ventana_vista_general.get_ventana_vista().setVisible(True)
                    sub_window.reactivar_ventana()

            if self.barra_t.vista_pdf.isChecked():
                if self.barra_t.vista_pdf.isEnabled():
                    self.ventana_vista_general.get_ventana_vista().setVisible(True)
                    sub_window.reactivar_ventana_pdf()

            sub_window.getTabla().setFocus()
        except:
            pass

    # ..........................................
    # ..........................................
    def ventana_ordenes(self):
        if self.validar_sub_ventana('ui_ListaOrdenes') is None:
            objeto = uiListaOrdenes(self)
            objeto.inicio_app()
            self.muestra_ventana(objeto)
        else:
            self.seleccion_ventana('ui_ListaOrdenes')

    def ventana_inventario(self):
        if self.validar_sub_ventana('uiMainInventario') is None:
            objeto = uiMainInventario(self)
            objeto.inicio_app()
            self.muestra_ventana(objeto)
        else:
            self.seleccion_ventana('uiMainInventario')
    # ............................................

    def ventanaconductores(self):
        ventana = getattr(self, "ventana_conductores", None)
        if ventana is not None and ventana.isVisible():
            ventana.raise_()
            ventana.activateWindow()
            return
        self.ventana_conductores = MainConductores(self)
        self.ventana_conductores.show()

    def ventana_password(self):
        ventanapsw = ui_cambiopassword(self)
        ventanapsw.show()

    def ventana_totales_ventas(self):
        try:
            self.ventanatv.close()
        except:
            pass
        self.ventanatv = ui_totales_ventas(self)
        self.ventanatv.show()

    # Butons Visualizacion ....................................
    # .........................................................
    def activa_desactiva_flotante(self, buton, action, boleano):
        values_action = {
            'Visualizar Detalle Lateral': 'VISTA_DETALLE',
            'Visualizar Preliminar PDF': 'VISTA_PDF',
        }
        if action.isChecked():
            buton.setChecked(False)
            # self.ventana_flotante.frame_2.setVisible(False)
            # self.ventana_flotante.label_etiqueta.setText('Detalle Registro Seleccionado : ')
            self.ventana_vista_general.get_ventana_vista().ancho_frame_tabla()

            if self.ventana_flotante.isVisible():
                self.ventana_vista_general.get_ventana_vista(
                ).inicia_app(values_action.get(action.text()))
                self.ventana_flotante.cierra_subwindow_opens()
            else:
                self.ventana_vista_general.get_ventana_vista().setVisible(True)
                self.ventana_flotante.cierra_subwindow_opens()
                self.ventana_vista_general.get_ventana_vista(
                ).inicia_app(values_action.get(action.text()))
        else:
            self.ventana_vista_general.get_ventana_vista().setVisible(False)
            self.ventana_vista_general.get_ventana_vista().ancho_frame_tabla()

    def mostrar_vista_detalle(self):
        self.valor_ancho = self.valor_para_detalle
        action = self.sender()
        self.activa_desactiva_flotante(self.barra_t.vista_pdf, action, True)
        self.active_subventana('signal_detalles')

    def mostrar_vista_documentos_pdf(self):
        self.valor_ancho = self.valor_para_pdf
        action = self.sender()
        self.activa_desactiva_flotante(
            self.barra_t.vista_detalle, action, False)
        self.active_subventana('signal_pdf')

    def active_subventana(self, signal:str):
        # activa = self.mdi.activeSubWindow()
        # if activa == None:
        #     return
        # activa = activa.widget()

        # try:
        #     values_signals = {
        #         'signal_detalles': activa.signal_detalles,
        #         'signal_pdf': activa.signal_pdf,
        #     }
        #     values_signals.get(signal).emit()
        # except:
        #     pass


        activa = self.mdi.activeSubWindow()
        if activa == None:
            return

        widget_activo = activa.widget()
        # buscamos la señal que se emitio ...
        senal_encontrada = getattr(widget_activo, signal, None) 
        if senal_encontrada is not None:
            senal_encontrada.emit()


    def active_subventana_sin_señal(self):
        activa = self.mdi.activeSubWindow() 
        if activa == None:
            return
        activa = activa.widget()

    def mostrar_vista_historial(self):
        modulos_historial_update = [  
            'IngresoView',  
            'MainStockView',
            'SalidasMainView',
            'MainStockView',
            'GastosMantenimientoView',
            'MainGestionDeFlota',
            'uiFacturasCompras',
            'MainCombustible'
        ]

        activa = self.mdi.activeSubWindow()
        if activa is None:
            return

        widget_activo = activa.widget()
        nombre_clase_activa = widget_activo.__class__.__name__

        if nombre_clase_activa in modulos_historial_update:
            # -- verificamos si el modulo activo tiene esa señal ---
            if hasattr(widget_activo, 'signal_historial'):
                widget_activo.signal_historial.emit()
        else:
            self.ventana_historial = MainHistoriales(parent=self)
            self.ventana_historial.inicia_app()

    def mostrar_ocultar_columnas(self):
        self.ventana_show_hide = MainHideShowColumns(self)
        self.ventana_show_hide.inicia_app()

    # ......................................
    # ......................................
    def actualizar_tablas(self):
        activa = self.mdi.activeSubWindow()
        if activa == None:
            return

    def filtro_modulos(self):
        activa = self.mdi.activeSubWindow()
        if activa == None:
            return
        try:
            activa.widget().filtro_signal.emit()
        except:
            pass

    # botones exportar tablas .................................
    # .........................................................
    def habilitar_boton_exportar(self, boleano:bool):
        boton = self.barra_t.bt_mov_detallado
        boton.setEnabled(boleano)
        
    def configurar_boton_exportar(self, vista_activa, hay_sub_menu:bool):
        boton = self.barra_t.bt_mov_detallado
        boton.setEnabled(True)
        
        if not hay_sub_menu:
            # Reiniciamos el sub menu de exportar
            boton.setMenu(None)
            boton.setPopupMode(QToolButton.InstantPopup)
            # boton.clicked.connect(vista_activa.generar_excel)
            return

        try:
            boton.clicked.disconnect()
        except TypeError:
            pass

        # PREGUNTA CLAVE: ¿Este módulo tiene un submenú de exportación?
        if hasattr(vista_activa, 'obtener_menu_exportacion'):
            menu_personalizado = vista_activa.obtener_menu_exportacion()
            boton.setMenu(menu_personalizado)
            boton.setPopupMode(QToolButton.MenuButtonPopup)
        
        else:
            boton.setMenu(None)
            boton.setPopupMode(QToolButton.InstantPopup)
            boton.clicked.connect(vista_activa.generar_excel)

    def exportar_tabla_por_filtro(self):
        # -- modulos nuevos con reactualizacion de reporte global ---
        modulos_refactorizados = [
            'GastosMantenimientoView',
            'IngresoView'
        ]

        activa = self.mdi.activeSubWindow()
        if activa is None:
            return

        widget_activo = activa.widget()
        if widget_activo.objectName() in modulos_refactorizados:
            if hasattr(widget_activo, 'exporta_signal'):
                widget_activo.exporta_signal.emit()
            else:
                pass
        else:
            # TODO : -Pendiente de refactorizar a nueva logica -----
            self.cerrar_ventana_ind()
            # self.cerrar_ventana_gral()
            if self.report_thread is not None:
                self.report_thread.quit()
                self.report_thread.wait()
            self.genera_report_excel()

    # TODO : -Pendiente de refactorizar a nueva logica -----
    def genera_report_excel(self):
        self.report_thread = GenerateReportThread(self)
        self.report_thread.progress_update.connect(self.update_progress)
        self.report_thread.resultReport.connect(self.resultado_reporte)
        self.report_thread.finished.connect(self.finish_generating)
        self.report_thread.start()


    def ejecutar_reporte_en_hilo(self, tarea_pesada):
        """
        Recibe una función pesada de cualquier módulo y la ejecuta en un hilo,
        gestionando la barra de progreso global automáticamente.
        """
        # 1. Limpiamos cualquier hilo que se haya quedado colgado
        if hasattr(self, 'report_thread') and self.report_thread is not None:
            self.report_thread.quit()
            self.report_thread.wait()

        # 2. Iniciamos el efecto visual de "Cargando..." (Timer Falso)
        self.progreso_fake = 0
        self.progress.setValue(0)
        # if hasattr(self, 'timer_fake'):
        self.timer_fake.start(50) 

        # 3. Creamos el hilo genérico pasándole la tarea del módulo
        self.report_thread = GenerateReportsThreadGlobal(tarea_pesada, self)
        self.report_thread.progress_update.connect(self.update_progress_updated)
        self.report_thread.finished.connect(self.finish_generating)
        self.report_thread.resultReport.connect(self.resultado_reporte)
        self.report_thread.start()


    def update_progress_updated(self, valor):
        # ¡TRUCO MAGISTRAL! Si el Excel ya empezó a emitir progreso real (ej: 50%),
        # matamos el timer falso inmediatamente para que la barra real tome el control.

        if hasattr(self, 'timer_fake') and self.timer_fake.isActive() and valor > 0:
            self.timer_fake.stop()
            self.progress.setRange(0, 100)
       
        self.progress.setValue(valor)


    # tODO: por refactorizar o eliminar ----
    def update_progress(self, valor):
        if valor == -2:
            # --- MODO SIMULACIÓN ACTIVADO ---
            self.progreso_fake = 0
            self.progress.setValue(0)
            self.timer_fake.start(7) # Mueve la progress cada 50ms (ajusta velocidad aquí)
            
        elif valor == -1:
            # Modo Indeterminado (el que no te gustaba, lo dejamos por si acaso)
            self.timer_fake.stop()
            self.progress.setRange(0, 0)
            self.timer_fake.start(7) 

        else:
            # --- MODO REAL ---
            self.timer_fake.stop() # ¡IMPORTANTE! Matar el simulador
            self.progress.setRange(0, 100)
            self.progress.setValue(valor)

    def mover_barra_fake(self):
        # Avanzamos 1% cada vez que el timer suena
        if self.progreso_fake < 45:  # Tope en 45% para que no parezca que terminó
            self.progreso_fake += 1
            self.progress.setValue(self.progreso_fake)


    # -- NUEVOS SPINNER PARA CONSULTAS API SERVIDOR -------
    # -----------------------------------------------------
    def mostrar_spinner(self):       
        """Muestra el GIF y arranca la animación"""
        self.label_spinner_api.show()
        self.movie_api.start()
        self.frame_api.setVisible(True)

    def ocultar_spinner(self):
        """Detiene la animación y oculta el GIF"""
        self.movie_api.stop()
        self.label_spinner_api.hide()
        
        self.frame_api.setVisible(False)

    def cargar_spinner(self):
        self.movie_api = QMovie(rtv("qrc/imagenes/spinner.gif") )
        self.movie_api.setScaledSize(QSize(60, 60))
        
        self.label_spinner_api.setMovie(self.movie_api)
        self.label_spinner_api.hide()


    def finish_generating(self):
        pass
       
    def resultado_reporte(self, tupla):
        if tupla[0]:
            QMessageBox.information(
                self, 'Informe', 'Reporte generado con Exito')
        else:
            QMessageBox.warning(
                self, 'Advertencia', 'El Proceso no tiene acceso al Documento.\n* Favor Cierre el archivo excel')

            # QMessageBox.warning(self, 'Advertencia', str(tupla[2]))
            ventana = ventanasDescargasManager().get_ventana_descarga()
            ventana.close()
            progressManager().reset_progress()
            return

        progressManager().reset_progress()

        nombre_extension = os.path.basename(str(tupla[1]))
        nombre_solo = os.path.splitext(nombre_extension)[0]
        # self.abrir_descarga_individual(str(tupla[1]) + '.xlsx')
        self.abrir_descarga_individual(str(nombre_solo.strip() + '.xlsx'))
        self.ventana_descargas()


    # ventanas de reportes generados .........................
    # ........................................................
    def set_tipo_descarga(self, valor):
        self.tipo_descarga = valor

    def get_tipo_descarga(self):
        return self.tipo_descarga

    def abrir_descarga_individual(self, name_file):
        self.set_tipo_descarga('01')
        self.ventana_descarga_ind.get_ventana_descarga().inicia_app(str(name_file))

    def abrir_descarga_individual_sinextension(self, name_file):
        self.set_tipo_descarga('01')
        self.ventana_descarga_ind.get_ventana_descarga().inicia_app(str(name_file))

    def ventana_descargas(self):
        self.ventana_descarga_gral.get_ventana_descarga_gral().inicia_app()

    def cerrar_ventana_ind(self):
        self.ventana_descarga_ind.get_ventana_descarga().close()

    def cerrar_ventana_gral(self):
        self.ventana_descarga_gral.get_ventana_descarga_gral().close()

    def closeEvent(self, a0: QCloseEvent):
        a0.accept()
        try:
            self.ventana_vista_documentos_pdf.close()
        except:
            pass


# clase para generar los reportes en segundo plano ............
class GenerateReportThread(QThread):
    pass
    # progress_update = pyqtSignal(int)
    # resultReport = pyqtSignal(tuple)

    # def __init__(self, parent=None):
    #     super().__init__()
    #     self.parent = parent

    # # def run(self):s
    # @pyqtSlot()
    # def run(self):
    #     QThread.currentThread().setPriority(QThread.LowPriority)
    #     result = self.ejecuta_consulta()
    #     self.resultReport.emit(result)

    # def ejecuta_consulta(self):
    #     return exportarTablaDetallado(self.parent).exporta_report_excel(self.progress_update)


# ===============================================================  '

if __name__ == "__main__":
    import sys
    from Modulos.login_tms import LoginTMS
    from Modulos.consumo_apis_servidor.api_tms.sesion_tms import limpiar_sesion

    aplicacion = QApplication(sys.argv)
    login = LoginTMS()
    if login.exec_() != QDialog.Accepted:
        sys.exit(0)

    ventana = Principal(login.perfil["username"], login.tipo_conexion)  #type:ignore
    aplicacion.aboutToQuit.connect(limpiar_sesion)
    ventana.showMaximized()
    sys.exit(aplicacion.exec_())


    # aplicacion = QApplication(sys.argv)
    # ventana = Principal()
    # ventana.showMaximized()
    # sys.exit(aplicacion.exec_())



