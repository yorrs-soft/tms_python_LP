
# -*- coding: utf-8 -*-77
# ----------------------------------------------------------------------------
# Nombre:       Transcargo Paucbars
# Autor:        Yorrs Rivera Hernandez
# Creado:       20 de Junio 2021
# Modificado:   ---------------------
# ----------------------------------------------------------------------------


__version__ = "1.0" 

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

from Modulos.menu_herramientas.clientes_proveedores.main_clientes import MainClientes
from Modulos.menu_herramientas.conductores.main_conductores import MainConductores
from Modulos.menu_herramientas.unidades.main_unidades_view import MainUnidadesView


from Modulos.consumo_apis_servidor.api_task_general import ApiManager
from Modulos.operaciones.programacion_fletes.views.main_programacion_flete import MainProgramacionFlete

import qrc.images

import gc

import generales.funcionesFormato as fmt
from generales.funcionesGenerales import limpiar_directorio, combinacion_teclas
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.Herramientas.barra_estado import  SingletonMainWindow
from generales.barra_and_menu.menu_toolbar import MenuToolbar


qtCreatorFile = rtv("UI/principal.ui")
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile)


class Principal(QMainWindow, ui_form):
    def __init__(self, tusuario="YRIVERA", tipo_conexion='', parent=None):
        QMainWindow.__init__(self)
        ui_form.__init__(self)
        self.tusuario = tusuario
        self.tipo_conexion = tipo_conexion
        self.setupUi(self)

        self.setWindowIcon(QIcon(":/icons/logoInicio"))
        self.setWindowTitle("   Sistema - Gestion de Procesos")
       
        self.lista_items_parents = []
        self.lista_items_parents_flt = []
        self.iconos()

        fmt.estiloQframe(self)
        self.setStyleSheet(self.estiloFrame)
        self.dialogos_abiertos = []

        SingletonMainWindow().create_instance(self)
        self.llenar_txt_conexion()

        self.initUI()
        self.ref_modulo.setVisible(False)
        self.previousSelectedItems = []
        self.allSelectedItems = []
        self.tipo_descarga = '01'

        # -- Limpiar memoria ram ...
        timer = QTimer()
        timer.timeout.connect(lambda: (gc.collect(), QPixmapCache.clear()))
        timer.start(600000) 

        combinacion_teclas(self, 'ctrl+F', self.filtro_modulos)

        self.api_manager = ApiManager()
        self.api_manager.loading_started.connect(self.mostrar_spinner)
        self.api_manager.loading_finished.connect(self.ocultar_spinner)

        self.cargar_spinner()
        self.frame_api.setVisible(False)

    def iconos(self):
        dict_iconos = {
            'Facturacion': 'factura',
            'Operaciones': 'fleten',
            'Finanzas': 'pagos',
            'Almacen': 'productos',
            'Mantenimiento': 'herramientas',
            # 'Herramientas': 'mantenimiento'
            'Herramientas': 'opciones',
        }

        items_no_deshabilitar =  [('administrador', 'TOTAL')] or []

        self.lista_permisos = []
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
                item.setIcon(0, QIcon(":/icons/flecha"))
                # item.setStyleSheet("padding:5px")
                identificador = item.text(0)

                if items_no_deshabilitar[0][0] == 'administrador':
                    for x in range(item.childCount()):
                        item_nieto = item.child(x)
                        item_nieto.setIcon(0, QIcon(":/icons/flecha"))
                else:
                    if identificador not in self.lista_permisos:
                        if item.text(0) not in ['Flujo Documentario', 'Solicitud Terceros',
                                                'Guias Electronicas', 'Gestion de Fletes', 'Liquidacion Viajes', 
                                                'Combustible', 'Gestion de Inventario', 'Mantenimiento']:
                            item.setFlags(Qt.NoItemFlags)
                    for x in range(item.childCount()):
                        item_nieto = item.child(x)
                        item_nieto.setIcon(0, QIcon(":/icons/flecha"))
                        if item_nieto.text(0) not in self.lista_permisos:
                            item_nieto.setFlags(Qt.NoItemFlags)
                            pass

    def llenar_txt_conexion(self):
        archivo_txt = rtv("resources/variable_conexion.txt")
        with open(archivo_txt, 'w') as archivo:
            archivo.write(self.tipo_conexion)

    def initUI(self):
        self.report_thread = None
       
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
        # self.lusuario.setText(self.tusuario)

  # ============================================================= BARRA DE ESTADO (STATUSBAR) =========================================================================
        acercaDe = QAction(self.style().standardIcon(QStyle.SP_MessageBoxInformation),
                           " Acerca de", self)
        acercaDe.setShortcut("Ctrl+D")
        acercaDe.triggered.connect(
            lambda: Acerca(self).exec_())  # type: ignore

        self.lista_txt = []
        self.valor_tabla_por_filtro = ''
        self.eventos()
        self.limpiar_file_descargas()

        self.valor_ancho = 0.53
        self.valor_para_detalle = 0.41
        self.valor_para_pdf = 0.53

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
        pass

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


    def moveEvent(self, event):  # type: ignore
        pass
  
    def eventos(self):
        self.treemenu.itemClicked.connect(self.acceso_treewidget)

    def mostrar_ocultar_menu(self, event):
        ventanamd = self.ventana_vista_general.get_ventana_vista()
        if event:
            self.frame_6.setVisible(False)
        else:
            self.frame_6.setVisible(True)
       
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
                            'IngresoView',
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
    
        }

        valor_item = items_values.get(index.text(0))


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

    def ventana_param_vista(self):
        self.ventana_flotante.tipo_visual = self.tipo_vista()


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
        # self.ventana_flotante.ancho_frame_tabla()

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

    def ventanaconductores(self):
        ventana = getattr(self, "ventana_conductores", None)
        if ventana is not None and ventana.isVisible():
            ventana.raise_()
            ventana.activateWindow()
            return
        self.ventana_conductores = MainConductores(self)
        self.ventana_conductores.show()

    def ventana_password(self):
        pass

    def ventana_totales_ventas(self):
        pass
        
    
    def activa_desactiva_flotante(self, buton, action, boleano):
        values_action = {
            'Visualizar Detalle Lateral': 'VISTA_DETALLE',
            'Visualizar Preliminar PDF': 'VISTA_PDF',
        }
        if action.isChecked():
            buton.setChecked(False)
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
        pass
            
    def mostrar_ocultar_columnas(self):
        pass
        
    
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


class GenerateReportThread(QThread):
    pass
   


# ===============================================================  '

if __name__ == "__main__":
    import sys
    from Modulos.login_tms import LoginTMS
    from Modulos.consumo_apis_servidor.api_tms.sesion_tms import limpiar_sesion

    aplicacion = QApplication(sys.argv)
    login = LoginTMS()
    if login.exec_() != QDialog.Accepted:
        sys.exit(0)

    ventana = Principal(login.perfil["username"], login.tipo_conexion) #type:ignore
    
    id_usuario = login.perfil["id_usuario"] #type:ignore 
    username = login.perfil["username"] #type:ignore 
    ventana.id_usuario = str(id_usuario)
    ventana.lusuario.setText(str(username))

    aplicacion.aboutToQuit.connect(limpiar_sesion)
    ventana.showMaximized()
    sys.exit(aplicacion.exec_())
