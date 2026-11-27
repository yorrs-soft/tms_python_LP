import os
import os.path
from datetime import datetime

from PyQt5 import uic
from PyQt5.QtGui import (QIcon, QValidator)
from PyQt5.QtCore import (Qt, pyqtSignal)
from PyQt5.QtWidgets import (QApplication, QMainWindow, QDialog, QMessageBox,
				 QAbstractItemView)

from generales.funcionesFormato import formatoTabla
from generales.toolsutils.auto_completado import autoCompletado
from generales.funcionesGenerales import (alerta, fecha_posterior, sinalerta, conectar_mayusculas,valida_campos_vacios,
							fecha_actual, combinacion_teclas, validatorNumero, valida_importe_numerico)

from Modulos.contentablas.contenido_fletes import contenidoFletes
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from Modulos.menu_herramientas.clientes_proveedores.call_nuevo_registro import callNuevoProveedor
from Modulos.menu_herramientas.conductores.lista_conductores import uiListaConductores
from Modulos.menu_herramientas.clientes_proveedores.proveedores_general import uiProveedoresGeneral 

from .functions_proceso import functionsProceso
from .lista_datos import generaArrayDatos
from .main_guias_asociadas import uiMainGuiasAsociadas
from ..consultas_fletes import sentenciasMasterFletes
from ..classDelegateMasterFlete import delegateAdicionales

qtCreatorFile = rtv("UI/operaciones/fletes/main_registro.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class NoValidationValidator(QValidator):
    def validate(self, input_text, pos):
        # Este validador siempre retorna Acceptable para evitar la validación
        return (QValidator.Acceptable, input_text, pos)

class uiMainRegistros(QDialog, ui_form):
	def __init__(self, tipo, parent= None):  
		QDialog.__init__(self, parent) 
		ui_form.__init__(self) 
		
		self.parent = parent
		self.tipo_registro = tipo

		self.setupUi(self)
		self.setWindowTitle("Registro Edicion Flete")		
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

		self.listaw = [self.combo_moneda, self.combo_empresa, self.fecha, self.rucr, self.razonr, self.check_requerido, 
					self.rucd, self.razond,	self.tracto, self.acoplado, self.cambio, self.licencia,
					self.lreemplazo, self.detalle, self.combo_tipo_reg, self.origen, self.destino, self.cant,
					self.tonelada, self.sub_total, self.estiba, self.desestiba,
					self.falso_flete, self.total, self.mfactura, self.bt_guias
			]

		self.consultas = sentenciasMasterFletes
		self.variable_ruta = False

		self.proceso = functionsProceso(self)
		self.datos = generaArrayDatos(self)
		self.tabla = contenidoFletes

		self.lista_adicionales = []
		self.lista_guias = []
		self.array_tipos = {}
		self.elementos_a_filtrar = []
		self.variable_datos_adicionales = '00'

		self.eventos()
		self.auto_completar_placas()
		self.llena_combo()
		self.valida_solo_numeros()
		self.label_tonelada.setVisible(False)
	
	def eventos(self):
		self.bt_guardar.clicked.connect(self.guardar_registro)	
		self.bt_guias.clicked.connect(self.asociar_guias)	
		self.rucr.editingFinished.connect(self.proceso.buscar_razon_social)	
		self.rucd.editingFinished.connect(self.proceso.buscar_razon_social)	

		self.tracto.textChanged.connect(self.valida_input)
		self.cambio.textChanged.connect(self.valida_input)
		self.acoplado.textChanged.connect(self.valida_input)
			
		self.tracto.editingFinished.connect(self.proceso.busca_licencia_cond)
		self.acoplado.editingFinished.connect(self.proceso.busca_tipo_unidad)
		
		self.origen.editingFinished.connect(self.proceso.buscar_precio_tonelada)
		self.destino.editingFinished.connect(self.proceso.buscar_precio_tonelada)

		self.sub_total.editingFinished.connect(self.proceso.calculo_totales)
		self.cant.editingFinished.connect(self.proceso.calculo_totales)
		self.estiba.editingFinished.connect(self.proceso.calculo_totales)
		self.desestiba.editingFinished.connect(self.proceso.calculo_totales)
		self.falso_flete.editingFinished.connect(self.proceso.calculo_totales)
		self.tonelada.textChanged.connect(self.proceso.calculo_totales)
		self.total.editingFinished.connect(self.proceso.calculo_por_total)

		self.check_normal.stateChanged.connect(self.proceso.update_form)
		self.check_requerido.stateChanged.connect(self.proceso.actualizar_ruc_dest)
		self.check_cambio.stateChanged.connect(self.proceso.cambiar_tracto)
		self.check_prov.stateChanged.connect(self.proceso.provision_flete)
		
		self.tabWidget.tabBarClicked.connect(self.hoja_adicionales)
		self.tabWidget.currentChanged.connect(self.hoja_adicionales)
		self.tabWidget.setTabEnabled(2, False)

		self.getTabla().setItemDelegateForColumn(2, delegateAdicionales(self))
		self.getTabla().itemChanged.connect(self.carga_lista_adicional)
		self.bt_search.clicked.connect(self.buscar_items_adicionales)

		self.combo_empresa.currentIndexChanged.connect(self.validate_guide_window)
		self.bt_coti.clicked.connect(self.provision_guias)

		self.iconos()
		self.mayusculas_enter()
		fecha_actual(self, self.fecha)

		if self.tipo_registro == 'NV':
			combinacion_teclas(self, 'ctrl+G', self.guardar_registro)

		combinacion_teclas(self, 'ctrl+M', self.asociar_guias)
		combinacion_teclas(self, 'ctrl+S', self.ventana_proveedores)
		combinacion_teclas(self, 'ctrl+W', self.posicion_Adicional)

		self.combo_moneda.setFocus()
		self.label_guia.setVisible(False)

		# .................................
		self.agregar_elementos_montos()
		self.install_event_filters()
		# .................................

		# self.fecha.setValidator(no_validation_validator)

	def agregar_elementos_montos(self):
		self.elementos_a_filtrar.append(self.sub_total)
		self.elementos_a_filtrar.append(self.estiba)
		self.elementos_a_filtrar.append(self.desestiba)
		self.elementos_a_filtrar.append(self.falso_flete)
		self.elementos_a_filtrar.append(self.total)
		self.elementos_a_filtrar.append(self.mfactura)

		# self.sub_total.editingFinished.connect(self.numero_valido)
		# self.estiba.editingFinished.connect(self.numero_valido)
		# self.desestiba.editingFinished.connect(self.numero_valido)
		# self.falso_flete.editingFinished.connect(self.numero_valido)
		# self.total.editingFinished.connect(self.numero_valido)
		elementos = [self.sub_total, self.estiba, self.desestiba, self.falso_flete,
		self.total, self.mfactura]

		for x in elementos:
			x.editingFinished.connect(self.numero_valido)
			# x.textChanged.connect(self.vacio_to_Cero)

	def install_event_filters(self):
		for elemento in self.elementos_a_filtrar:
			elemento.installEventFilter(self)

	def eventFilter(self, obj, event): 
		if obj in self.elementos_a_filtrar and event.type() == 8:
			valor = obj.text().replace(',', '')
			obj.setText(str(valor))
		return super().eventFilter(obj, event)

	def numero_valido(self):
		if valida_importe_numerico(self):
			self.bt_guardar.setEnabled(False)
		else:
			self.bt_guardar.setEnabled(True)

	def vacio_to_Cero(self, event):
		if event == '':
			self.sender().setText('0.00')

	def valida_solo_numeros(self):
		validatorNumero(self, self.rucr, "[1234567890]+")
		validatorNumero(self, self.rucd, "[1234567890]+")
		validatorNumero(self, self.sub_total, "[1234567890.-]+")
		validatorNumero(self, self.total, "[1234567890.-]+")
		validatorNumero(self, self.mfactura, "[1234567890.]+")
		validatorNumero(self, self.estiba, "[1234567890.-]+")
		validatorNumero(self, self.desestiba, "[1234567890.-]+")
		validatorNumero(self, self.falso_flete, "[1234567890.]+")
		validatorNumero(self, self.cant, "[1234567890.]+")

	def mayusculas_enter(self):
		lista_mayus = [self.conductor, self.reemplazo, self.detalle, self.origen,
					self.destino
		]
		for x in lista_mayus:
			conectar_mayusculas(x)
			# x.editingFinished.connect(lambda : texto_to_mayusculas(self))	

	def iconos(self):
		self.bt_guardar.setIcon(QIcon(":/icons/guardar"))
		self.bt_guias.setIcon(QIcon(":/icons/agrega"))
		self.bt_coti.setIcon(QIcon(":/icons/veros"))
		formatoTabla(self.getTabla(), (50, 120, 140), self)

	def posicion_Adicional(self):
		if self.tabWidget.isTabEnabled(2):
			self.tabWidget.setCurrentIndex(2)

	def get_id_flete(self):
		return self.parent.getCampo(0)

	# FUNCIONES  .......................................
	def keyPressEvent(self , event):
		wfocus = QApplication.focusWidget()

		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :
			if wfocus in self.listaw: 
				ix = self.listaw.index(wfocus)
				if ix != len(self.listaw)-1:
					self.listaw[ix+1].setFocus()	
				if wfocus.objectName() =="rucr":
					self.proceso.razon_social_vacia()
				if wfocus.objectName() =="bt_guias":
					self.asociar_guias()
				if wfocus.objectName() =="lreemplazo":
					self.tabWidget.setCurrentIndex(1)
				if wfocus.objectName() == 'destino':
					if self.check_normal.isChecked() :
						self.sub_total.setFocus()
		
		if event.key() == Qt.Key_F6:
			self.auto_completar_placas()
		
		if event.key() == Qt.Key_F2:
			if wfocus.objectName() in ['rucr', 'rucd']:
				self.abrir_proveedores(wfocus)

			self.ventana_conductores()

		QDialog.keyPressEvent(self, event)

	def valida_informacion_ruc(self, event):
		if event == 1:
			pass

	def getTabla(self):
		return self.tb_adicional

	def getFila(self):
		return self.getTabla().currentRow()

	def getRows(self):
		return self.getTabla().rowCount()

	def getCampo(self, columna):
		return self.getTabla().item(self.getFila(), columna).text().strip()

	# ................................................
	# ................................................
	def abrir_proveedores(self, wfocus):
		ventana = uiProveedoresGeneral(self)
		ventana.proveedor_seleccionado.connect(lambda x: self.asignar_proveedor(x, wfocus))
		ventana.show()

	def asignar_proveedor(self, array, wfocus):
		if wfocus.objectName() == 'rucr':
			self.rucr.setText(str(array[0]))
			self.razonr.setText(str(array[1]))
		else:
			self.rucd.setText(str(array[0]))
			self.razond.setText(str(array[1]))

	def llena_combo(self):
		self.combo_empresa.addItems(['Transcargo', 'Lotransa', 'Translogistic', 'Paucar Inter'])
		self.combo_empresa.setCurrentIndex(-1) 
		self.combo_moneda.addItems(['SOL', 'USD'])
		self.combo_moneda.setCurrentIndex(-1)

	def auto_completar_placas(self):
		complet = autoCompletado(self)
		rst = complet.generar_array_placas()

		complet.completar_qlines(rst[0], self.tracto)
		complet.completar_qlines(rst[0], self.cambio)
		complet.completar_qlines(rst[1], self.acoplado)

	def autocompleta_rutas(self):
		complet = autoCompletado(self)
		rst = complet.generar_array_rutas(self.rucr.text())

		complet.completar_qlines(rst[0], self.origen)
		complet.completar_qlines(rst[1], self.destino)

	def autoCompletado_vacio(self):
		complet = autoCompletado(self)
		rst = complet.lista_vacia()
		complet.completar_qlines(rst, self.origen)
		complet.completar_qlines(rst, self.destino)
	
	def valida_input(self):
		lista_no_placas = ['origen', 'destino']

		text = self.sender().text()
		completionModel = self.sender().completer().model()
	
		validInput = False
		for row in range(completionModel.rowCount()):
			index = completionModel.index(row, 0)
			if text == completionModel.data(index, Qt.DisplayRole):
				validInput = True
				break

		if not validInput:
			alerta(self, self.sender())
			if self.sender().objectName() not in  lista_no_placas:
				self.bt_guardar.setEnabled(False)
		else:
			sinalerta(self, self.sender())
			if self.sender().objectName() not in  lista_no_placas:
				self.bt_guardar.setEnabled(True)

	def validate_guide_window(self):
		if self.razonr.text() != "" and self.combo_empresa.currentIndex() > -1:
			self.bt_guias.setEnabled(True)

	# funciones pestañas .............................
	def search_lista_tipo(self):
		if self.combo_tipo_op.currentText() != "":
			if len(self.lista_adicionales) > 0:
				return
		# ...................................
		self.combo_tipo_op.setEnabled(False)
		self.bt_search.setEnabled(False)
		rst = self.consultas().lista_array_tipo((self.rucr.text(),))
		if not rst:
			return
		# items, tipo =  list(zip(*rst))
		items = []
		tipos = []
		for x in rst:
			items.append(x[0])
			tipos.append((x[0], x[1]))
		tipos = dict(tipos)

		if not items:
			return
		self.combo_tipo_op.clear()
		self.combo_tipo_op.setEnabled(True)
		self.bt_search.setEnabled(True)
		self.combo_tipo_op.addItems(items)
		self.combo_tipo_op.setCurrentIndex(-1)
		return True, tipos

	def hoja_adicionales(self, event):
		if event == 1:
			self.proceso.valida_datos_ruc()

		if event == 2:
			self.combo_tipo_op.setFocus()
			lista_tipos = self.search_lista_tipo()
			if len(self.lista_adicionales) > 0:
				return

			self.getTabla().setRowCount(0)
			
			if not lista_tipos:
				rst_adiciones = self.consultas().search_lista_adiciones((self.rucr.text(),))
				self.combo_no_aplica()
				
				if rst_adiciones:
					self.llena_tabla_adicionales(rst_adiciones)
			else:
				self.array_tipos = lista_tipos[1]
				self.combo_tipo_op.currentIndexChanged.connect(self.limpiar_tabla)	

	# .....................................
	def limpiar_tabla(self):
		self.getTabla().setRowCount(0)

	def combo_no_aplica(self):
		self.combo_tipo_op.clear()
		self.combo_tipo_op.addItems([''])
		self.combo_tipo_op.setCurrentIndex(0)		

	def llena_tabla_adicionales(self, rst):
		self.tabla().tabla_adicionales(self.getTabla(), rst, 0)
		self.getTabla().setEditTriggers(QAbstractItemView.CurrentChanged)
		self.getTabla().setCurrentItem(None)

	def buscar_items_adicionales(self):
		if self.combo_tipo_op.currentIndex() == -1:
			return
		param = self.rucr.text()
		tipo = self.array_tipos.get(self.combo_tipo_op.currentText())
		rst = self.consultas().lista_adiciones((param, tipo))

		self.getTabla().setRowCount(0)
		if not rst:
			return		
		self.llena_tabla_adicionales(rst)		

	def carga_lista_adicional(self, elemento):
		if self.getFila() == -1:
			return
		if len(self.lista_adicionales) > 0:
			self.lista_adicionales = []
		for x in range(self.getTabla().rowCount()):
			valor = self.getTabla().item(x,2).text().strip()
			self.lista_adicionales.append(valor)
			
	# ventanas varias ................................
	def asociar_guias(self):
		ventana = uiMainGuiasAsociadas(self)
		# if self.tipo_registro == 'ED':
		# 	ventana.formulario_edicion()
		ventana.show()

	def ventana_proveedores(self):
		qfocus = QApplication.focusWidget()
		if qfocus.objectName() == 'rucr' or qfocus.objectName() == 'rucd':
			ventana = callNuevoProveedor(self).inicia_new_supplier()
			ventana.ajustes_ventana(qfocus)

	def ventana_conductores(self):
		qfocus = QApplication.focusWidget()
		if qfocus.objectName() == 'licencia' or qfocus.objectName() == 'lreemplazo':
			ventana = uiListaConductores(self)
			ventana.signal_conductor.connect(lambda valor: self.asignar_conductor(qfocus, valor))
			ventana.show()

	def asignar_conductor(self, qfocus, valor):
		if qfocus.objectName() == 'licencia':
			self.licencia.setText(str(valor[0]))
			self.conductor.setText(str(valor[1]))
		else:
			self.lreemplazo.setText(str(valor[0]))
			self.reemplazo.setText(str(valor[1]))

	def provision_guias(self):
		self.lista_guias.append((
			'GUIA TRANSPORTISTA',	
			self.gserie.text(),
			self.gcorrel.text().zfill(8)
		))

		self.label_gt.setText('1')

	# Guardar Operacion ..............................
	# ................................................
	def valida_exist_ruta(self):
		if self.variable_ruta == False:
			QMessageBox.warning(self, 'Advertencia ', 'Inconsistencias encontradas : \n\n*'
						' Ruta Inexistente - Ingrese una que se encuentre en la Base de datos F5')
			return True

	def exist_conductor(self):
		# if self.conductor.text().strip() == '- -':
		if self.licencia.text().strip() == 'NO':
			QMessageBox.warning(self, 'Advertencia', 'Inconsistencias encontradas : \n\n*'
								'No se encontro ningun conductor asignado para esta carga')
			return True

	# ...........................................
	def valida_datos_before_save(self):
		if valida_campos_vacios(self, self.frame_2):
			return True
		if valida_campos_vacios(self, self.frame_10):
			return True
		if self.check_normal.isChecked() == True: 
			self.cant.setText('0')
			self.tonelada.setText('0')
		if valida_campos_vacios(self, self.frame_16):
			return True 
		if self.exist_conductor():
			return True
		if self.valida_guia_existe():
			return True

	def validate_rows_table(self):
		if self.variable_datos_adicionales == '01':
			if self.getRows() == 0:
				QMessageBox.warning(self, 'Advertencia','Proceso detenido :\n'
				'* El cliente tiene datos adicionales para agregar')
				self.tabWidget.setCurrentIndex(2)
				return True
		
			for x in range(0, self.getRows()):
				valor = self.getTabla().item(x, 2).text().strip()
				if valor == '':
					QMessageBox.warning(self, 'Advertencia', 'Campos vacios  : \n'
						'* Filas de Tabla no pueden quedar sin Información')
					return True
		return False

	def valida_placa_exist(self):
		valor = (self.tracto.text(), self.acoplado.text(), self.cambio.text())
		rst = self.consultas().exist_placa(valor)

		lista_placas = []
		if rst == []:
			QMessageBox.warning(self,'Advertencia' ,'Proceso detenido : \n'
				'Todas las placas ingresadas NO se encuentran en la Base de Datos\n'
				'Haga el Registro correspondiente')
			return

		valor_set = set(valor)
		lista_zip = list(zip(*rst))[0]
		for elemento in valor_set:
		    if elemento not in lista_zip:
		        lista_placas.append(elemento)
		texto = '\n'.join([('* Placa  :  ' + str(x)) for x in lista_placas ]) 
	
		if texto == '':
			return True
			
		QMessageBox.warning(self, 'Advertencia', 'Alguna de las placas ingresadas\n'
			'No se encuentran en la Base de Datos\n\n'
			f'{texto}')
		return 
	
	def valida_numeros_montos(self):
		elementos = [self.sub_total, self.estiba, self.desestiba, self.falso_flete, self.total]
		for x in elementos:
			try:
				numero = float(x.text().replace(',',''))
			except:
				QMessageBox.warning(self, 'Advertencia', 'Formato de numero es Incorrecto')
				x.setFocus()
				return True

	def guardar_registro(self):
		if not fecha_posterior(self, self.fecha): return
		if self.valida_numeros_montos(): return
		if self.valida_datos_before_save():	return
		if self.validate_rows_table(): return
		if not self.valida_placa_exist(): return
		# ------------------------------------------

		array = self.datos.array_registro_insert()
		asiento = array[1][0]
		adicionales =self.datos.arary_adicionales(array[1][0])
		# datos_tipo_registro = self.datos.array_tipo_registro(asiento)
		toneladas = self.array_toneladas(asiento)

		if not self.consultas().insertar_registro(array[0]):
			return
		if not self.consultas().save_adiciones(adicionales):
			return
		if not self.agregar_guias(asiento):
			return
		if self.check_tn.isChecked():
			if not self.consultas().inserta_toneladas(toneladas):
				return		
		# .............................
		self.guardar_guias_g10()
		# .............................
		
		self.datos.update_correl(int(array[1][1]))
		QMessageBox.information(self, 'Informe', 'Datos guardados Correctamente')
		self.update_tabla_master(asiento)
		
		self.close()

	def array_toneladas(self, asiento):
		value = [(
			asiento,
			self.cant.text().strip(),
			self.tonelada.text().strip(),
		)]
		return value

	def update_tabla_master(self, asiento):
		rst = self.datos.repaint_table(asiento)
		self.tabla().tablas_fletes_principal(self.parent.tablacm, rst, 0)
		self.parent.tablacm.setCurrentCell(0,0)
		self.parent.mostrar_contenido_visor()

	# ...........................
	def valida_guia_existe(self):
		if self.label_gt.text() == "0":
			QMessageBox.warning(self, 'Advertencia', 'Operacion cancelada : \n'
				'* Se necesita al menos una Guia Tranportista. ')
			return True

		l_guias = []
		for x in self.lista_guias:
			l_guias.append((
				x[0],
				x[1],
				x[2]
			))
		if len(l_guias) == 1:
			l_guias.append(('','',''))
		else:
			l_guias = l_guias

		empresa = str(self.combo_empresa.currentIndex()+1)
		ruc = self.rucr.text().strip()
		rucd = self.rucd.text().strip()

		rst = self.consultas().exist_guias_totales(tuple(l_guias),(empresa, ruc, rucd, empresa))
		if rst == []:
			return
	
		texto = '\n'.join([('* ' + str(x[0]) + ' :   ' + str(x[2].title() + '-' + str(x[3]) 
				+ '  -  ' + str(x[1]).title())) for x in rst ])
		QMessageBox.warning(self, 'Advertencia', 'Información Duplicada. '
							'\nLas Sgtes Guias ya se encuentran en la Base de Datos : \n\n'
							'---------------------------------------------------------\n'
							f'{texto}')
		return True

	def agregar_guias(self, asiento):
		value = [] 
		for x in self.lista_guias:
			value.append((
				asiento,
				x[0],
				x[1],
				x[2]
			))
		if self.consultas().insertar_guias(value):
			return True


	# edicion de registro .......................
	# ...........................................
	def valida_datos_before_edicion(self):
		if valida_campos_vacios(self, self.frame_2):
			return True
		if valida_campos_vacios(self, self.frame_10):
			return True
		if self.check_normal.isChecked() == True: 
			self.cant.setText('0')
			self.tonelada.setText('0')
		if valida_campos_vacios(self, self.frame_16):
			return True 
		if self.exist_conductor():
			return True

	def actualizar_registro(self):
		if self.valida_numeros_montos():
			return
		if self.valida_datos_before_edicion():
			return
		if not self.valida_placa_exist():
			return
		# ................................
		asiento = self.parent.getCampo(0)
		array = self.datos.array_registro_edicion(asiento)
		array_trigger = self.datos.array_trigger_edicion(asiento)
		toneladas = self.datos.array_toneladas_edicion(asiento)
		
		if not self.consultas().update_registro_flete(array):
			return
		if not self.consultas().delete_guias_para_edicion([(asiento,)]):
			return
		if not self.agregar_guias(asiento):
			return

		if self.check_tn.isChecked():
			if not self.consultas().update_toneladas(toneladas):
				return	
		# REGISTRO SIMULADO DE TRIGGER PARA EVENTO NO MANEJABLE:
		if not self.consultas().insert_trigger_edicion(array_trigger):
			return
		# .............................................

		QMessageBox.information(self, 'Informe', 'Datos guardados Correctamente')
		self.update_tabla_master_edicion(asiento)
		self.close()

	def update_tabla_master_edicion(self, asiento):
		array = self.datos.repaint_table(asiento)[0]
		self.parent.getTabla().item(self.parent.getFila(), 1).setText(str(array[1]))  #fecha
		self.parent.getTabla().item(self.parent.getFila(), 3).setText(' ' + str(array[3])) # razonsocial
		self.parent.getTabla().item(self.parent.getFila(), 4).setData(Qt.DisplayRole, str(array[4])) # guias
		self.parent.getTabla().item(self.parent.getFila(), 5).setText(' ' + str(array[5])) # placas
		self.parent.getTabla().item(self.parent.getFila(), 6).setText(' ' + str(array[6])) # ruta
		self.parent.getTabla().item(self.parent.getFila(), 7).setText(str(format(float(array[7]), '0,.2f')) + ' ') # flete
		self.parent.getTabla().item(self.parent.getFila(), 9).setText(str(array[9])) # empresa
		self.parent.getTabla().item(self.parent.getFila(), 11).setText(str(array[11])) # detalle
		self.parent.getTabla().resizeRowsToContents()
		self.parent.mostrar_contenido_visor()


	# -- implementacion para guardar Guias serie G010 ....
	def guardar_guias_g10(self):
		guia_especial = set()
		for x in self.lista_guias:
			if x[0] == 'GUIA TRANSPORTISTA':
				if x[1] == 'G010' or x[1][:2] == "00":
					guia_especial.add('OK')

		array_main, array_detalle = self.array_solo_guias_g010()

		if 'OK' in guia_especial:
			if not self.consultas().set_guias_electronicas(array_main):
				return
			if not self.consultas().set_guias_electronicas_detalle(array_detalle):
				return

	def array_solo_guias_g010(self):
		array_guias_g10 = []
		array_guias_detalle = []
		secuencia_actual = int(self.secuencia_guias_transportistas())

		for x in self.lista_guias:
			asiento = f"GETR-{str(secuencia_actual).zfill(8)}"
			if x[0] == 'GUIA TRANSPORTISTA':
				if x[1] == "G010" or x[1][:2] =="00" :
					
					array_guias_g10.append((
						asiento, 
						f"{x[1]}-{x[2].lstrip('0')}",
						datetime.strptime(self.fecha.text(), '%d/%m/%Y'),
						self.rucr.text().strip(),
						self.rucd.text().strip(),
						self.tracto.text(),
						f"{self.tracto.text()} / {self.acoplado.text()}",
						'OK',
						'OK',
						self.combo_empresa.currentIndex() + 1
					))

					array_guias_detalle.append((
						asiento,
						'01',
						self.origen.text(),
						self.destino.text(),
						self.tracto.text(),
						self.acoplado.text(),
						self.licencia.text()
					))
				secuencia_actual += 1
		self.actualiza_secuencia(secuencia_actual)		

		return array_guias_g10, array_guias_detalle

	def secuencia_guias_transportistas(self):
		rst = self.consultas().get_secuencia_actual(('guia_transp_sunat', ))
		return rst[1]

	def actualiza_secuencia(self, secuencia_actual):
		secuencia_up = secuencia_actual + 1
		if not self.consultas().set_update_secuencia([ (secuencia_up, 'guia_transp_sunat') ]):
			return True
		