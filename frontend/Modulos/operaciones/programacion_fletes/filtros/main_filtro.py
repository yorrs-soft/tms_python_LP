from datetime import datetime

from PyQt5 import uic
from PyQt5.QtCore import (Qt, QThread, pyqtSignal)
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox, QLineEdit, QComboBox, QDateEdit)

from generales.funcionesGenerales import (search_index_combo, listaMeses, clear_form, fecha_actual,
									 valida_before_filtro, combinacion_teclas, search_index_combo)

from Modulos.Herramientas.barra_estado import opcionesBarraEstado
from Modulos.Herramientas.main_paginacion import mainPaginacion
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv 
from Modulos.menu_herramientas.clientes_proveedores.proveedores_general import uiProveedoresGeneral 

from .param_filtro import datosParaFiltro

qtCreatorFile = rtv("UI/operaciones/fletes/main_filtro.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class MainFiltroMasterFletes(QDialog, ui_form):
	def __init__(self, consultas, parent=None):  
		QDialog.__init__(self, parent) 	
		ui_form.__init__(self) 
		
		self.parent = parent
		self.setupUi(self) 
		self.setWindowTitle("Filtros")
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

		self.consultas = consultas
		self.modelo = parent.modelo
		self.barra_estado = opcionesBarraEstado(self, '0')
		self.paginacion = parent.paginacion
		self.param_filro = datosParaFiltro(self)
		
		self.listaw = [self.combo_empresa, self.fecha_ini, self.fecha_fin,
				 	self.combo_tipo_guia, self.serie, self.correl, self.razon, self.combo_registro, 
					self.tracto, self.acoplado,	self.cambio, self.conductor, 
					self.conductor_last, self.reemplazo, self.detalle,
					self.origen, self.destino, self.combo_status, self.factura, self.combo_descarga]
			
		self.eventos()
		self.llena_combos()
		self.cargar_valores_filtro()

		self.parent.parent.dialogos_abiertos.append(self)
		self.activa_color_focus()

	# .....................................................
	def keyPressEvent(self , event):
		wfocus = QApplication.focusWidget()
		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :
			if wfocus in self.listaw: 
				ix = self.listaw.index(wfocus)
				if ix != len(self.listaw)-1:
					self.listaw[ix+1].setFocus()	
				if wfocus.objectName() == 'bt_aplica':
					self.aplicar_filtro()

		if event.key()==Qt.Key_F2:
			if wfocus.objectName() == 'razon_adicional':
				self.abrir_proveedores()
		QDialog.keyPressEvent(self, event)

	def eventos(self):
		self.bt_aplica.clicked.connect(self.aplicar_filtro)
		self.bt_limpia.clicked.connect(self.limpiar_filtro)
		self.check_adi.stateChanged.connect(self.activar_datos_adicionales)

		combinacion_teclas(self, 'ctrl+F', self.aplicar_filtro)
		combinacion_teclas(self, 'ctrl+L', self.limpiar_filtro)
		self.iconos()
		self.rango_fechas()
	
	def iconos(self):
		self.bt_aplica.setIcon(QIcon(':/icons/check'))
		self.bt_limpia.setIcon(QIcon(':/icons/deleteFiltro'))

	def rango_fechas(self):
		fecha_actual(self, self.fecha_ini)
		fecha_inicio = self.fecha_ini.date().addDays(-45)
		self.fecha_ini.setDate(fecha_inicio)
		fecha_actual(self, self.fecha_fin)

	def activa_color_focus(self):
		for x in self.listaw:
			if type(x) == QLineEdit:
				if x.text() != "":
					valor_color = '#F9E79F'
				else:
					valor_color = ''
			if type(x) == QComboBox:
				if x.currentIndex() > 0:
					valor_color = '#F9E79F'
				else:
					valor_color = ''		

			if type(x) == QDateEdit:
				valor_color = ''		
			x.setStyleSheet(f'background : {valor_color}')

	def llena_combos(self):
		# lista = list(map(lambda x: x[0], rst_unidad))
		rst = self.consultas().consultas_empresa()
		l_empresa, = list(zip(*rst))

		nempresa = ('', )+ l_empresa
		self.combo_empresa.addItems(nempresa)
		self.combo_empresa.setCurrentIndex(-1)

	
		rst = self.consultas().lista_tipo_registros_filtro()
		lista_tipos,= list(zip(*rst))
		tipo_reg = ('',) + lista_tipos

		self.combo_registro.addItems(tipo_reg)
		self.combo_registro.setCurrentIndex(-1)		
		
		self.combo_status.addItems(['', 'Facturado', 'Pdte', 'Ft Provision'])
		self.combo_status.setCurrentIndex(-1)

		self.combo_descarga.addItems(['', 'Descargado', 'Sin Desc.'])
		self.combo_descarga.setCurrentIndex(-1)

	# ......................................
	def activar_datos_adicionales(self):
		if self.check_adi.isChecked():
			self.razon_adicional.setFocus()
		else:
			self.combo_tipo_adic.clear()
			self.razon_adicional.setText('')
			self.combo_tipo_adic.setEnabled(False)
		
	# ......................................
	def abrir_proveedores(self):
		ventana = uiProveedoresGeneral(self)
		ventana.proveedor_seleccionado.connect(self.asignar_proveedor)
		ventana.show()

	def asignar_proveedor(self, array):
		self.label_ruca.setText(str(array[0]))
		self.razon_adicional.setText(str(array[1]))

		rst = self.consultas().lista_array_tipo((self.label_ruca.text().strip(),))
		if not rst:
			self.combo_tipo_adic.clear()
			return

		items = []
		for x in rst:
			items.append(str(x[0]).title())

		self.combo_tipo_adic.clear()
		self.combo_tipo_adic.setEnabled(True)
		self.combo_tipo_adic.addItems(items)
		self.combo_tipo_adic.setCurrentIndex(-1)
		self.combo_tipo_adic.setFocus()

	# ......................................
	def aplicar_filtro(self):
		if valida_before_filtro(self, self.frame_4):
			return	
		
		self.modelo.resetea_rango_fechas()
		self.modelo.set_rango_fechas(self.fecha_ini.date())
		self.modelo.set_rango_fechas(self.fecha_fin.date())
		self.paginacion.valor_sgte = 0
		
		self.cargar_por_filtro()
		self.total_registros_filtro()

	def total_registros_filtro(self):
		param = self.param_filro.extraer_valores()
		count_rst = self.consultas().count_registros_filtro(param)
		if not count_rst:
			return

		self.modelo.set_count_registros(count_rst[0])
		self.modelo.set_total_registros(count_rst[1])

		self.barra_estado.calculo_total_registros(count_rst[0], count_rst[1])
		self.paginacion.resetea_paginacion()
		self.paginacion.cantidad_registros_consulta(count_rst)

	def cargar_por_filtro(self):
		param = self.param_filro.extraer_valores()
		param_original = param.copy()

		# ..............................................		
		rst = self.consultas().master_flete_filtro(param, self.paginacion.valor_sgte)
		self.parent.getTabla().setRowCount(0)

		if not rst:
			self.barra_estado.reinicia_valores()
			return
		# ..............................................
		self.parent.llena_tabla(rst)
		self.barra_estado.update_valores('0','uiMainMaster', True, param_original)
		self.close()
		self.parent.resetear_vista()
		
	def mensaje_tabla(self, cantidad):
		if cantidad > 199 :
			QMessageBox.information(self.parent, 'Informe', 'La consulta realizada es muy extensa.\n'
					'* Agregue mas parametros para una busqueda mas especifica.\n'
					'* Pero si desea visualizar todo el resultado haga la exportación\n'
					'  correspondiente')
		
	def limpiar_filtro(self):
		clear_form(self, self.frame_4)
		self.parent.cargar_tabla()
		self.parent.resetea_valores()

		self.combo_empresa.setFocus()
		self.activa_color_focus()
		self.rango_fechas()
		
	# ....................................
	# ....................................
	def recarga_fechas(self):
		datos_fechas = self.modelo.get_rango_fechas()
		self.fecha_ini.setDate(datos_fechas[0])
		self.fecha_fin.setDate(datos_fechas[1])

	def index_combo(self, dato):
		if dato == '':
			index = 0
		else:
			index = int(dato)
		return index

	def cargar_valores_filtro(self):
		dm = self.modelo.get_valores_filtro()
		dict_status = {'': '0', 'OK' : '1', 'NO':'2', 'OKP':'3'}
		dict_descarga = {'': '0', '0' : '1', '1':'2'}
		dic_tipo_guia = {'TRANSPORTISTA': 'Transp.', 'REMITENTE':'Remit.'}
	
		if dm:
			self.recarga_fechas()
			try:
				self.combo_empresa.setCurrentIndex(self.index_combo(dm['mf.empresa']))
			except:
				pass

			self.serie.setText(dm['gf1.gserie'])
			self.correl.setText(dm['gf1.gcorrel'])
			search_index_combo(self, self.combo_tipo_guia, dic_tipo_guia.get(dm['gf1.tipoguia']))

			self.razon.setText(dm['clientes.razonsocial'])
			# self.combo_registro.setCurrentIndex(self.index_combo(self.parent.indice_combo))
			search_index_combo(self, self.combo_registro, dm['mf.tipo_registro'])
			self.tracto.setText(dm['mf.tracto'])
			self.acoplado.setText(dm['mf.acoplado'])
			self.cambio.setText(dm['mf.cambio'])
			self.conductor.setText(dm['cd1.nombres'])
			self.conductor_last.setText(dm['cd1.apellidos'])
			self.reemplazo.setText(dm['cd2.nombres'])
			self.reemplazo_last.setText(dm['cd2.apellidos'])
			self.detalle.setText(dm['detalle'])
			self.origen.setText(dm['mf.pcarga'])
			self.destino.setText(dm['mf.pdescarga'])
			self.combo_status.setCurrentIndex(int(dict_status.get(dm['mf.st_ft'])))
			self.factura.setText(dm['mf.id_factura'])
			# self.combo_descarga.setCurrentIndex(int(dict_descarga.get(dm['mf.remit_requer'])))
	

