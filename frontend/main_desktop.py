
__version__ = "2.0" 


import json
import os
from dotenv import load_dotenv

load_dotenv()

from PyQt5 import uic
from PyQt5.QtGui import QCloseEvent, QIcon, QMovie, QPixmapCache
from PyQt5.QtCore import (QSize, Qt,  QThread,  pyqtSignal, pyqtSlot, QTimer)
from PyQt5.QtWidgets import (QAction, QApplication, QDialog, QMainWindow, QMessageBox, QStyle,  QToolButton)

# from Modulos.operaciones.monitoreo.main_monitoreo import MainmonitoreoView
from Modulos.menu_herramientas.clientes_proveedores.main_clientes import MainClientes

# Carga variables del archivo .env al entorno

from Modulos.consumo_apis_servidor.api_task_general import ApiManager
from Modulos.operaciones.programacion_fletes.main_programacion_flete import MainProgramacionFlete

import qrc.images

import gc

import generales.funcionesFormato as fmt
from generales.funcionesGenerales import limpiar_directorio, combinacion_teclas
from Modulos.Herramientas.progress_manager import progressManager
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

from Modulos.Herramientas.barra_estado import SingletonMainWindow
from generales.barra_and_menu.menu_toolbar import MenuToolbar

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

        SingletonMainWindow().create_instance(self)
        self.llenar_txt_conexion()

        self.initUI()
        self.ref_modulo.setVisible(False)
        self.previousSelectedItems = []
        self.allSelectedItems = []
        self.tipo_descarga = '01'

        # -- Tiempo simulado con qtimer para consultas bd ---
        # ---------------------------------------------------
        self.timer_fake = QTimer()
        self.timer_fake.timeout.connect(self.mover_barra_fake)
        self.progreso_fake = 0


        # -- Limpiar memoria ram ...
        timer = QTimer()
        timer.timeout.connect(lambda: (gc.collect(), QPixmapCache.clear())) #type:ignore
        timer.start(600000) 


        combinacion_teclas(self, 'ctrl+F', self.filtro_modulos)

        # Api servidor - en segundo plano ...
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

        # items_no_deshabilitar = gestionUserPermits().lista_permisos() or []
        items_no_deshabilitar = [('administrador', 'Total'), ('administrador', 'md_boleta_keyfacil'), ('administrador', 'HISTORIAL')]


        self.lista_permisos = []
        for x in items_no_deshabilitar:
            self.lista_permisos.append(x[1])
                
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


        # ADMINISTRACION.........................................................................
        self.mdashboard = QAction(QIcon(":/icons/menus"), "DashBoard", self)
        self.mdashboard.setEnabled(False)
       
     
        # # BARRA DE ESTADO .....................................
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
        self.lusuario.setText(self.tusuario)
    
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
        if event.key() == Qt.Key_Escape:
            self.ventana_dw.close()
        QMainWindow.keyPressEvent(self, event)

 
    def eventos(self):
        # self.treemenu.itemPressed.connect(self.handleItemPress)
        self.treemenu.itemClicked.connect(self.acceso_treewidget)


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
            'Programacion Flota': [MainProgramacionFlete, 'MainProgramacionFlete']
        }

        valor_item = items_values.get(index.text(0))
        
        if valor_item:
            if index.flags() != Qt.NoItemFlags:
                self.ventana_a_ejecutarse(valor_item)

        if index.flags() != Qt.NoItemFlags:
            if index.text(0) == 'Clientes':
                self.abrir_ventana_clientes()

            if index.text(0) == 'Catalogo Unidades':
                self.ventana_unidades()

            if index.text(0) == 'Registro Movimientos':
                self.ventana_movimientos()

            if index.text(0) == 'Usuarios Web':
                self.ventana_usuarios_web()

            if index.text(0) == 'Parametros Vista':
                self.ventana_param_vista()

            if index.text(0) == 'Asignar Sueldos':
                self.ventana_asignar_sueldos()
          
            if index.text(0) == 'Mant. Productos':
                self.ventana_productos_almacen()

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

    def ventana_param_vista(self):
        self.ventana_flotante.tipo_visual = self.tipo_vista()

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
    progress_update = pyqtSignal(int)
    resultReport = pyqtSignal(tuple)

    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

    # def run(self):s
    @pyqtSlot()
    def run(self):
        QThread.currentThread().setPriority(QThread.LowPriority)
        result = self.ejecuta_consulta()
        self.resultReport.emit(result)

    def ejecuta_consulta(self):
        return exportarTablaDetallado(self.parent).exporta_report_excel(self.progress_update)


# ===============================================================  '

if __name__ == "__main__":
    import sys
    aplicacion = QApplication(sys.argv)
    ventana = Principal()
    ventana.showMaximized()
    sys.exit(aplicacion.exec_())



